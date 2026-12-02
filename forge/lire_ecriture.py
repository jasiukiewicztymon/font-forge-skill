#!/usr/bin/env python3
"""lire_ecriture.py — lire les planches d'écriture remplies (gabarit_ecriture.py) : redresser, reconnaître, découper.

    python3 lire_ecriture.py scan1.jpg scan2.png ... [-p gabarit-ecriture.json] [-o dossier]

Pour chaque image (scan ou photo, dans n'importe quel ordre, même à l'envers) :
  1. trouve les quatre carrés noirs des coins — celui qui est évidé dit où est le haut ;
  2. redresse la page par l'homographie qui envoie ces quatre centres sur leurs places du plan (mm), à 10 px/mm ;
  3. lit le code de la page (les cinq petites cases du bas) ;
  4. découpe chaque case du plan, sans son étiquette, et n'en garde que l'ENCRE : les lignes bleu clair (et leur gris,
     si la page a été imprimée en noir et blanc) s'effacent ; l'encre noire ou bleu foncé reste.
Écrit dans le dossier : pages/page-<code>.png (la page redressée), cases/<id>.png (l'encre seule, noir sur blanc) et
releve.json (pour chaque case : son cadre en pixels, la position de ses lignes, la part d'encre — 0 : case vide).

Sans dépendance au-delà de numpy et Pillow. La suite — réduire chaque trait à sa ligne centrale, le mettre à l'échelle
de la police et superposer les essais — part de ces découpes.
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image

PX_MM = 10.0                                          # la résolution de la page redressée


def _gris(rgb):
    return rgb[..., 0]*0.299+rgb[..., 1]*0.587+rgb[..., 2]*0.114


def encre(rgb, bloc=40):
    """Le masque de l'encre : sombre, ou assez sombre sans être bleu clair (les lignes du gabarit sont bleu clair,
    lumineuses dans le canal bleu ; imprimées en gris, elles restent plus claires que l'encre). La luminosité est
    d'abord ramenée à celle du papier autour (le 95e centile par carré de `bloc` pixels) : une photo éclairée de
    travers a un papier plus sombre d'un côté."""
    L = _gris(rgb); h, w = L.shape
    hb, wb = h//bloc, w//bloc
    P = np.percentile(L[:hb*bloc, :wb*bloc].reshape(hb, bloc, wb, bloc), 95, axis=(1, 3))
    P = np.asarray(Image.fromarray(P.astype(np.float32)).resize((w, h), Image.BILINEAR), dtype=float)
    Ln = L/np.maximum(P, 0.15); bleute = (rgb[..., 2]-rgb[..., 0])/np.maximum(P, 0.15)
    return (Ln < 0.48) | ((Ln < 0.60) & (bleute < 0.22))


def _integrale(m):
    I = np.zeros((m.shape[0]+1, m.shape[1]+1)); I[1:, 1:] = m.cumsum(0).cumsum(1)
    return I


def _boite(I, y, x, s):
    """La somme du masque dans les carrés s×s de coins haut gauche (y, x) (tableaux d'indices)."""
    return I[y+s, x+s]-I[y, x+s]-I[y+s, x]+I[y, x]


def reperes(rgb, cote_mm=6.0, page_mm=(210.0, 297.0)):
    """Les centres (x, y) en pixels des quatre repères, dans l'ordre haut-g, haut-d, bas-g, bas-d de L'IMAGE, et pour
    chacun s'il est évidé. None si on n'en trouve pas quatre.

    Un repère est un carré PLEINEMENT sombre entouré de papier clair : on cherche, dans chaque coin de l'image, le plus
    grand carré surtout sombre (le repère évidé l'est aux deux tiers) dont la couronne (le carré deux fois plus grand autour) est surtout claire — le fond
    d'une photo (une table sombre) est sombre partout et ne passe pas."""
    h, w = rgb.shape[:2]
    f = max(1, int(round(max(h, w)/1400)))
    g = _gris(rgb)
    seuil = 0.55*float(np.percentile(g, 90))           # « sombre », relativement au papier
    petit = g[::f, ::f] < seuil
    I = _integrale(petit.astype(float))
    ph, pw = petit.shape
    s0 = min(pw/page_mm[0], ph/page_mm[1])*cote_mm      # le côté attendu si la page remplit l'image
    trouves = []
    for cy, cx in ((0, 0), (0, 1), (1, 0), (1, 1)):
        y0, y1 = (0, int(ph*0.30)) if cy == 0 else (int(ph*0.70), ph)
        x0, x1 = (0, int(pw*0.34)) if cx == 0 else (int(pw*0.66), pw)
        meilleur = None
        for k in (1.15, 1.0, 0.85, 0.7, 0.58, 0.48, 0.4, 0.33):
            s = max(4, int(round(s0*k*0.8)))             # (un carré un peu plus petit que le repère : il y tient en entier)
            m = s//2                                     # la couronne : s/2 de chaque côté
            ys = np.arange(max(y0, m), min(y1, ph-s-m)); xs = np.arange(max(x0, m), min(x1, pw-s-m))
            if len(ys) < 2 or len(xs) < 2: continue
            Y, X = np.meshgrid(ys, xs, indexing='ij')
            dedans = _boite(I, Y, X, s)/(s*s)
            tout = _boite(I, Y-m, X-m, s+2*m)
            couronne = (tout-dedans*s*s)/((s+2*m)**2-s*s)
            score = np.where((dedans >= 0.62) & (couronne <= 0.40), dedans-couronne, -1.0)   # (0,62 : le repère évidé)
            j = np.unravel_index(np.argmax(score), score.shape)
            if score[j] > 0 and (meilleur is None or s > meilleur[0]):
                meilleur = (s, Y[j]+s/2, X[j]+s/2)
        if meilleur is None: return None
        trouves.append(meilleur)
    out = []
    for s, yc, xc in trouves:                          # le centre exact, en pleine résolution : la boîte de la tache
        S = s*f; ycf, xcf = yc*f, xc*f
        r = int(S*0.85)
        ya, yb_, xa, xb_ = max(0, int(ycf-r)), min(h, int(ycf+r)), max(0, int(xcf-r)), min(w, int(xcf+r))
        mk = g[ya:yb_, xa:xb_] < seuil
        lig = np.where(mk.mean(1) > 0.35)[0]; col = np.where(mk.mean(0) > 0.35)[0]
        if not len(lig) or not len(col): return None
        cyf = ya+(lig[0]+lig[-1])/2; cxf = xa+(col[0]+col[-1])/2
        c = max(1, int((lig[-1]-lig[0])*0.10))
        evide = g[int(cyf)-c:int(cyf)+c+1, int(cxf)-c:int(cxf)+c+1].mean() > seuil
        out.append((float(cxf), float(cyf), bool(evide)))
    return out


def homographie(src, dst):
    """H (3×3) qui envoie les quatre points src sur dst."""
    A, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u*x, -u*y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v*x, -v*y]); b.append(v)
    h = np.linalg.solve(np.array(A, float), np.array(b, float))
    return np.append(h, 1.0).reshape(3, 3)


def redresser(rgb, plan):
    """La page redressée (float RGB, PX_MM px par mm) et son code, ou (None, raison)."""
    R = reperes(rgb, plan['cote_repere_mm'], plan['page_mm'])
    if R is None: return None, 'quatre repères introuvables'
    evides = [k for k, r in enumerate(R) if r[2]]
    if len(evides) != 1: return None, 'repère évidé ambigu (%d trouvés)' % len(evides)
    # le repère évidé est le haut-gauche de la PAGE : on tourne l'ordre des coins en conséquence
    tour = {0: [0, 1, 2, 3], 1: [1, 3, 0, 2], 3: [3, 2, 1, 0], 2: [2, 0, 3, 1]}[evides[0]]
    src = [plan['reperes_mm'][k] for k in range(4)]
    dst = [R[tour[k]][:2] for k in range(4)]
    H = homographie(src, dst)
    W, Hh = int(plan['page_mm'][0]*PX_MM), int(plan['page_mm'][1]*PX_MM)
    xs = (np.arange(W)+0.5)/PX_MM; ys = (np.arange(Hh)+0.5)/PX_MM
    X, Y = np.meshgrid(xs, ys)
    d = H[2, 0]*X+H[2, 1]*Y+H[2, 2]
    u = (H[0, 0]*X+H[0, 1]*Y+H[0, 2])/d-0.5; v = (H[1, 0]*X+H[1, 1]*Y+H[1, 2])/d-0.5
    u = np.clip(u, 0, rgb.shape[1]-1.001); v = np.clip(v, 0, rgb.shape[0]-1.001)
    u0 = u.astype(int); v0 = v.astype(int); fu = (u-u0)[..., None]; fv = (v-v0)[..., None]
    page = (rgb[v0, u0]*(1-fu)*(1-fv)+rgb[v0, u0+1]*fu*(1-fv)+rgb[v0+1, u0]*(1-fu)*fv+rgb[v0+1, u0+1]*fu*fv)
    C = plan['code']; g = _gris(page); code = 0
    for b_ in range(C['bits']):
        x = (C['x0_mm']+b_*C['pas_mm'])*PX_MM; y = C['y_mm']*PX_MM; r = C['cote_mm']*PX_MM*0.25
        code = code*2+int(g[int(y-r):int(y+r), int(x-r):int(x+r)].mean() < 0.5)
    return page, code


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('images', nargs='+')
    ap.add_argument('-p', '--plan', default='gabarit-ecriture.json')
    ap.add_argument('-o', '--sortie', default='releve')
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding='utf-8'))
    par_code = {p['code']: p for p in plan['pages']}
    for d in ('pages', 'cases'): os.makedirs(os.path.join(a.sortie, d), exist_ok=True)
    releve = {'plan': os.path.abspath(a.plan), 'px_par_mm': PX_MM, 'pages': {}, 'cases': {}}
    for chemin in a.images:
        rgb = np.asarray(Image.open(chemin).convert('RGB'), dtype=float)/255.0
        page, code = redresser(rgb, plan)
        if page is None: print('%s : %s' % (chemin, code)); continue
        if code not in par_code: print('%s : code de page %d inconnu' % (chemin, code)); continue
        Image.fromarray((page*255).astype(np.uint8)).save(os.path.join(a.sortie, 'pages', 'page-%d.png' % code))
        releve['pages'][code] = chemin
        m = encre(page)
        n_ecrites = 0
        for c in par_code[code]['cases']:
            x, y, w, h = c['cadre']
            haut = y+(c['etiquette'][3] if c['etiquette'] else 0.0)      # sans l'étiquette grise
            X0, Y0, X1, Y1 = int(x*PX_MM)+3, int(haut*PX_MM)+3, int((x+w)*PX_MM)-3, int((y+h)*PX_MM)-3
            cm = m[Y0:Y1, X0:X1]
            part = float(cm.mean())
            Image.fromarray(np.where(cm, 0, 255).astype(np.uint8)).save(os.path.join(a.sortie, 'cases', c['id']+'.png'))
            lignes = {k: round((v-haut)*PX_MM-3, 1) for k, v in c['lignes'].items()}
            releve['cases'][c['id']] = {'page': code, 'lire': c['lire'], 'cadre_px': [X0, Y0, X1, Y1],
                                        'hauteur_x_px': c['hauteur_x_mm']*PX_MM if c['hauteur_x_mm'] else None,
                                        'lignes_px': lignes, 'encre': round(part, 4)}
            n_ecrites += part > 0.002
        print('%s : page %d (%s), %d cases écrites sur %d' % (chemin, code, par_code[code]['titre'], n_ecrites,
                                                               len(par_code[code]['cases'])))
    with open(os.path.join(a.sortie, 'releve.json'), 'w', encoding='utf-8') as f:
        json.dump(releve, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
