"""analyse.py — lire la STRUCTURE d'une police de référence, puis vérifier que nos lettres ont la même.

À faire AVANT d'écrire la moindre recette quand un brief nomme une police (« Arial, mais en sérif ») :
on ne copie aucun contour, on relève comment chaque lettre est BÂTIE.

La structure d'une lettre est lue par balayage :
  * 15 lignes horizontales (de 6 % à 94 % de la hauteur) : combien de traits la ligne traverse, et où ;
  * 11 colonnes verticales (de 8 % à 92 % de la largeur) : idem.
Les positions sont exprimées en % du cadre de la lettre, donc indépendantes de la taille.
Pour comparer un sérif à pleins et déliés avec une linéale, on compare À PLUME ÉGALE : la lettre la plus fine
est épaissie (en hauteur et en largeur) jusqu'à l'épaisseur de l'autre, et nos ORNEMENTS (empattements, becs,
gouttes) sont retirés. Ce qui reste, c'est la charpente.

  python3 analyse.py REF.ttf "S s 5 M"                    fiche de structure de la référence (dessin en caractères + mesures)
  python3 analyse.py REF.ttf --proportions base.json      le relevé de proportions (hauteurs, plume, rondeur, largeurs)
  python3 analyse.py REF.ttf --compare style.json [trait] nos lettres ont-elles la structure de la référence ?
  python3 analyse.py REF.ttf --cote style.json out.png "S s 5" [trait]   référence (gris) et nos lettres côte à côte

Deux lettres ont « la même structure » si, ligne par ligne, on traverse le même nombre de traits aux mêmes
endroits. Un 5 dont la panse fait un rond complet a deux traits là où la référence n'en a qu'un : alerte.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import sys, json
from style import charger
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

TH = [0.06+i*0.88/14 for i in range(15)]           # lignes horizontales (bas -> haut)
TV = [0.08+i*0.84/10 for i in range(11)]           # colonnes (gauche -> droite)


class _Flat(BasePen):
    def __init__(self, gs, s, n=10):
        super().__init__(gs); self.polys = []; self.s = s; self.n = n

    def _moveTo(self, p): self.cur = [(p[0]*self.s, p[1]*self.s)]; self.polys.append(self.cur)
    def _lineTo(self, p): self.cur.append((p[0]*self.s, p[1]*self.s))

    def _curveToOne(self, a, b, c):
        p0 = self.cur[-1]; s = self.s; a, b, c = [(q[0]*s, q[1]*s) for q in (a, b, c)]
        for i in range(1, self.n+1):
            t = i/self.n; u = 1-t
            self.cur.append(tuple(u*u*u*p0[j]+3*u*u*t*a[j]+3*u*t*t*b[j]+t*t*t*c[j] for j in (0, 1)))


def ref_polys(path):
    """Les lettres de la référence, aplaties en polygones, ramenées à 1000 unités : {code unicode: polygones}."""
    f = TTFont(path); gs = f.getGlyphSet(); cm = f.getBestCmap(); s = 1000.0/f['head'].unitsPerEm
    out = {}
    for u, n in cm.items():
        pen = _Flat(gs, s); gs[n].draw(pen); out[u] = [p for p in pen.polys if len(p) > 2]
    return out


def _area(p): return sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(p, p[1:]+p[:1]))/2


def our_polys(P, w, ornements=False):
    """Nos lettres dessinées directement (sans compiler) : {code unicode: polygones}, {code: nom}."""
    import build as B
    from pen import flat
    C, gl = B.raw_master(P, w, 0.0)
    out, names = {}, {}
    for n, g in gl.items():
        u = (g.uni[0] if g.uni else None) if isinstance(g.uni, (list, tuple)) else g.uni
        if u is None or g.case == 'mark' or n == 'space': continue
        orn = set(getattr(g, 'orn', [])) if not ornements else set()      # la structure se lit SANS empattements, becs ni gouttes
        lines = [list(ln.corners) for ln in g.lines if id(ln) not in orn]
        out[u] = [p if _area(p) > 0 else p[::-1] for p in lines]+[flat(c, 10) for c in g.curves if id(c) not in orn]; names[u] = n
    return out, names


def runs(polys, v, axis=1):
    """Intervalles d'encre le long de la droite y = v (axis=1) ou x = v (axis=0). Règle du remplissage non nul :
    les traits qui se chevauchent comptent pour un seul."""
    a, b = (0, 1) if axis == 1 else (1, 0)
    xs = []
    for poly in polys:
        n = len(poly)
        for i in range(n):
            p, q = poly[i], poly[(i+1) % n]
            if (p[b] <= v) != (q[b] <= v):
                xs.append((p[a]+(v-p[b])*(q[a]-p[a])/(q[b]-p[b]), 1 if q[b] > p[b] else -1))
    xs.sort(); out = []; w = 0; start = None
    for x, s in xs:
        if w == 0: start = x
        w += s
        if w == 0 and x-start > 0.5:
            if out and start-out[-1][1] < 2.0: out[-1] = (out[-1][0], x)
            else: out.append((start, x))
    return out


def runs_d(polys, v, axis, d_perp=0.0, d_along=0.0):
    """Comme runs, pour la lettre ÉPAISSIE de d_perp (en travers de la droite) et d_along (le long)."""
    if d_perp <= 0 and d_along <= 0: return runs(polys, v, axis)
    n = max(1, int(2*d_perp/6.0)+1) if d_perp > 0 else 1
    rr = []
    for i in range(n+1 if d_perp > 0 else 1):
        vv = v-d_perp+2*d_perp*i/n if d_perp > 0 else v
        rr += [(a-d_along, b+d_along) for a, b in runs(polys, vv, axis)]
    rr.sort(); out = []
    for a, b in rr:
        if out and a <= out[-1][1]+2.0: out[-1] = (out[-1][0], max(out[-1][1], b))
        else: out.append((a, b))
    return out


def plume(polys):
    """Épaisseur de la plume, lue sur un o : (trait horizontal en bas, trait vertical à gauche)."""
    xs = [p[0] for poly in polys for p in poly]; ys = [p[1] for poly in polys for p in poly]
    col = runs(polys, (min(xs)+max(xs))/2, 0); row = runs(polys, (min(ys)+max(ys))/2, 1)
    return col[0][1]-col[0][0], row[0][1]-row[0][0]


def signature(polys, dh=0.0, dv=0.0):
    """La structure d'une lettre : cadre, traits traversés par chaque ligne et chaque colonne (en % du cadre).
    dh / dv : épaississement vertical / horizontal appliqué avant la lecture (comparaison à plume égale)."""
    ys = [p[1] for poly in polys for p in poly]; xs = [p[0] for poly in polys for p in poly]
    y0, y1 = min(ys)-dh, max(ys)+dh; h = y1-y0
    x0, x1 = min(xs)-dv, max(xs)+dv; w = x1-x0
    nx = lambda r: ((r[0]-x0)/w, (r[1]-x0)/w)
    ny = lambda r: ((r[0]-y0)/h, (r[1]-y0)/h)
    return dict(frame=(x0, y0, x1, y1), chasse=w/h,
                H=[[nx(r) for r in runs_d(polys, y0+t*h, 1, dh, dv)] for t in TH],
                V=[[ny(r) for r in runs_d(polys, x0+t*w, 0, dv, dh)] for t in TV])


def ouvertures(sig):
    """Où la lettre est ouverte sur ses côtés : pour le bord gauche et le bord droit, le plus grand vide entre
    deux traits (bas, haut, en % de la hauteur). C'est l'ouverture d'un c, d'un s, d'un 5, d'un a."""
    out = {}
    for name, col in (('gauche', sig['V'][0]), ('droite', sig['V'][-1])):
        gaps = [(b[0]-a[1], a[1], b[0]) for a, b in zip(col, col[1:])]
        if gaps:
            g = max(gaps); out[name] = (round(100*g[1]), round(100*g[2]))
    return out


def compare(a, b):
    """Écart de structure entre deux signatures : (lignes dont le nombre de traits diffère, décalage moyen
    des traits en % quand le nombre est le même, détail). Une différence qui disparaît en décalant d'une
    ligne n'est pas comptée (une jonction un peu plus haute ou plus basse n'est pas une autre structure)."""
    topo, pos, npos, detail = 0, 0.0, 0, []
    for key, ts, lab in (('H', TH, 'ligne'), ('V', TV, 'colonne')):
        A, Bq = a[key], b[key]
        for i, t in enumerate(ts):
            na, nb = len(A[i]), len(Bq[i])
            if na == nb:
                for ra, rb in zip(A[i], Bq[i]):
                    pos += abs((ra[0]+ra[1])/2-(rb[0]+rb[1])/2); npos += 1
            elif any(0 <= j < len(ts) and len(Bq[j]) == na for j in (i-1, i+1)) or \
                    any(0 <= j < len(ts) and len(A[j]) == nb for j in (i-1, i+1)):
                continue
            else:
                topo += 1; detail.append(f'{lab} à {round(100*t)} % : référence {na} trait(s), nous {nb}')
    return topo, (100*pos/npos if npos else 0.0), detail


def ascii_art(polys, cols=34, rows=17):
    x0, y0, x1, y1 = signature(polys)['frame']; X0, X1 = x0, x1; out = []
    for r in range(rows):
        y = y1-(r+0.5)*(y1-y0)/rows; rr = runs(polys, y)
        out.append(''.join('#' if any(a <= X0+(c+0.5)*(X1-X0)/cols <= b for a, b in rr) else '.' for c in range(cols)))
    return '\n'.join(out)


def fiche(u, polys):
    s = signature(polys); x0, y0, x1, y1 = s['frame']
    L = [f'=== {chr(u)}   cadre {x1-x0:.0f} x {y1-y0:.0f}   chasse (largeur / hauteur) {s["chasse"]:.2f}', ascii_art(polys)]
    L.append('traits traversés, ligne par ligne, du haut vers le bas (positions en % de la largeur) :')
    for t, rr in reversed(list(zip(TH, s['H']))):
        L.append(f'  {round(100*t):3d} %  {len(rr)}  '+'  '.join(f'{round(100*a)}-{round(100*b)}' for a, b in rr))
    o = ouvertures(s)
    if o: L.append('ouvertures (vide le plus grand sur le bord, de … % à … % de la hauteur) : '+', '.join(f'{k} {v[0]}→{v[1]}' for k, v in o.items()))
    return '\n'.join(L)


def cote(ref, ours, chars, out, scale=0.34):
    """Image : la référence en gris, notre lettre en noir, à la même échelle et sur la même ligne de base."""
    from PIL import Image, ImageDraw
    SS = 2; s = scale*SS; pad = 40
    items = []; x = pad
    for ch in chars:
        u = ord(ch)
        for src, col in ((ref, (150, 150, 150)), (ours, (15, 15, 15))):
            if u not in src: continue
            xs = [p[0] for poly in src[u] for p in poly]
            items.append((src[u], x-min(xs)*s, col)); x += (max(xs)-min(xs))*s+pad
        x += pad
    ally = [p[1] for it in items for poly in it[0] for p in poly]
    top, bot = max(ally), min(ally); Hh = int((top-bot)*s)+2*pad
    img = Image.new('RGB', (int(x), Hh), 'white'); d = ImageDraw.Draw(img)
    for polys, dx, col in items:
        for py in range(Hh):
            y = top-(py-pad)/s
            for a, b in runs(polys, y): d.line([(dx+a*s, py), (dx+b*s, py)], fill=col)
    img.resize((img.width//SS, img.height//SS), Image.LANCZOS).save(out)


def structure_report(ref, ours, names, seuil_topo=2, seuil_pos=11.0, assumes=None):
    """Compare chaque lettre à la référence, à plume égale. Renvoie (toutes les lignes, les alertes)."""
    (rh, rv), (oh, ov) = plume(ref[ord('o')]), plume(ours[ord('o')])
    d_o = (max(0.0, (rh-oh)/2), max(0.0, (rv-ov)/2)); d_r = (max(0.0, (oh-rh)/2), max(0.0, (ov-rv)/2))
    rows = []
    for u, polys in ours.items():
        if u not in ref or not ref[u] or not polys: continue
        t, p, det = compare(signature(ref[u], *d_r), signature(polys, *d_o))
        rows.append((t, p, names[u], chr(u), det))
    rows.sort(key=lambda r: (-r[0], -r[1]))
    assumes = assumes or {}
    alerts = [r for r in rows if (r[0] >= seuil_topo or r[1] > seuil_pos) and r[3] not in assumes]
    return rows, alerts


def rondeur(poly):
    """Rondeur d'un contour ovale : poignée k de la superellipse équivalente (0,552 = ellipse ; plus = plus carré)."""
    import math
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2; rx, ry = (max(xs)-min(xs))/2, (max(ys)-min(ys))/2
    d = [math.hypot((p[0]-cx)/rx, (p[1]-cy)/ry) for p in poly if abs(abs((p[0]-cx)/rx)-abs((p[1]-cy)/ry)) < 0.08]
    return (8*max(d)/math.sqrt(2)-4)/3 if d else None


def proportions(ref, path=None):
    """Le relevé de proportions d'une police : hauteurs, plume, rondeur, et pour chaque lettre sa largeur d'encre,
    ses blancs latéraux et sa chasse (unités sur 1000). C'est de là que partent les recettes d'un nouveau style."""
    def box(ch):
        ps = [p for poly in ref[ord(ch)] for p in poly]
        return min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)
    out = dict(xh=box('x')[3], cap=box('H')[3], asc=box('l')[3], dsc=box('p')[1], fig=box('7')[3],
               ov_o=box('o')[3]-box('x')[3], ov_O=box('O')[3]-box('H')[3])
    ph, pv = plume(ref[ord('o')]); out['plume_h'], out['plume_v'] = ph, pv
    PH, PV = plume(ref[ord('O')]); out['plume_H'], out['plume_V'] = PH, PV
    out['fut_l'] = box('l')[2]-box('l')[0]; out['fut_I'] = box('I')[2]-box('I')[0]
    for ch in 'oO0':
        ks = [rondeur(p) for p in sorted(ref[ord(ch)], key=lambda q: -len(q))][:2]
        out['k_'+ch] = max(k for k in ks if k is not None)
    adv = {}
    if path:
        f = TTFont(path); cm = f.getBestCmap(); s = 1000.0/f['head'].unitsPerEm
        adv = {u: f['hmtx'][n][0]*s for u, n in cm.items()}
    out['lettres'] = {}
    for u, polys in ref.items():
        if not polys or u > 0x2100 or not (chr(u).isalnum() or chr(u) in '.,;:!?-()«»\'"/€&'): continue
        ps = [p for poly in polys for p in poly]
        x0, x1 = min(p[0] for p in ps), max(p[0] for p in ps)
        out['lettres'][chr(u)] = dict(l=round(x1-x0), g=round(x0), d=round(adv.get(u, x1)-x1), ch=round(adv.get(u, 0)))
    if adv: out['approche'] = approche(ref, adv, out['xh'], out['cap'])
    return out


def side_white(polys, y0, y1, depth, step=6.0):
    """Blanc « optique » des deux côtés d'une lettre dans la bande y0..y1 : à chaque hauteur, la distance entre le
    bord extrême de la lettre et son encre, plafonnée à `depth` (un blanc qui s'enfonce dans une lettre ouverte ne
    compte que jusque-là). Renvoie (bord gauche, bord droit, blanc moyen à gauche, blanc moyen à droite)."""
    rows = []
    y = y0+step/2
    while y < y1:
        r = runs(polys, y, 1)
        rows.append((r[0][0], r[-1][1]) if r else None)
        y += step
    xs = [v for v in rows if v]
    if not xs: return None
    xl, xr = min(v[0] for v in xs), max(v[1] for v in xs)
    ml = sum(min(v[0]-xl, depth) if v else depth for v in rows)/len(rows)
    mr = sum(min(xr-v[1], depth) if v else depth for v in rows)/len(rows)
    return xl, xr, ml, mr


def approche(ref, adv, xh, cap):
    """La RÈGLE d'approche d'une police, relevée sur elle : approche d'un côté = approche d'un fût − blanc optique de
    ce côté. On cherche la profondeur limite (en part de la hauteur d'x) qui explique le mieux ses approches réelles."""
    rows = []
    for ch in 'nouilhmbdpqaecsrtfkvwxyzHOIEFLTPRBDCGSAVWXYZKMNUQ':
        if ord(ch) not in ref or ord(ch) not in adv: continue
        rows.append((ch, xh if ch.islower() else cap))
    S = {True: None, False: None}
    best = None
    for d100 in range(8, 25):
        depth = d100/100*xh; vals = []
        for ch, H in rows:
            xl, xr, ml, mr = side_white(ref[ord(ch)], 0, H, depth)
            vals += [(ch.islower(), xl+ml), (ch.islower(), adv[ord(ch)]-xr+mr)]
        lc = sorted(v for low, v in vals if low); uc = sorted(v for low, v in vals if not low)
        tl, tu = lc[len(lc)//2], uc[len(uc)//2]                 # approche optique type : médiane de tous les côtés
        err = sorted(abs(v-(tl if low else tu)) for low, v in vals)
        score = err[int(0.9*len(err))]
        if best is None or score < best[0]: best = (score, d100/100, tl, tu, err[len(err)//2])
    return dict(profondeur=best[1], fut_bdc=round(best[2], 1), fut_cap=round(best[3], 1),
                ecart_median=round(best[4], 1), ecart_90=round(best[0], 1))


def main(a):
    ref = ref_polys(a[1])
    if '--compare' in a:
        i = a.index('--compare'); P = charger(a[i+1])
        w = float(a[i+2]) if len(a) > i+2 else P['weights'][str(P['default_wght'])]
        ours, names = our_polys(P, w)
        assumes = P.get('reference_ecarts', {})          # écarts voulus : {lettre: raison}
        rows, alerts = structure_report(ref, ours, names, assumes=assumes)
        print(f'structure comparée à {a[1].split("/")[-1]} — trait {w:g}')
        print('lettre   lignes différentes   décalage moyen')
        for t, p, n, ch, det in rows:
            flag = '  <-- ALERTE' if (t, p, n, ch, det) in alerts else ''
            if ch in assumes and (t >= 2 or p > 11.0): flag = '  (écart voulu : '+assumes[ch]+')'
            print(f'  {ch}  {n:16s} {t:2d}        {p:5.1f} %{flag}')
            if 'ALERTE' in flag:
                for d_ in det[:4]: print('        '+d_)
        print(f'{len(alerts)} lettre(s) dont la structure s\'écarte de la référence, sur {len(rows)}.')
    elif '--proportions' in a:
        i = a.index('--proportions'); pr = proportions(ref, a[1])
        json.dump(pr, open(a[i+1], 'w'), indent=1, ensure_ascii=False)
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in pr.items() if k != 'lettres'})
    elif '--cote' in a:
        i = a.index('--cote'); P = charger(a[i+1])
        w = float(a[i+4]) if len(a) > i+4 else P['weights'][str(P['default_wght'])]
        ours, _ = our_polys(P, w, True); cote(ref, ours, a[i+3].replace(' ', ''), a[i+2])
    else:
        for ch in a[2].replace(' ', ''):
            print(fiche(ord(ch), ref[ord(ch)])); print()


if __name__ == '__main__':
    main(sys.argv)
