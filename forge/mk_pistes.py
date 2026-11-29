"""mk_pistes.py — page de CHOIX des directions : met en mots les esquisses de pistes.py et les pose dans le gabarit.

    python3 mk_pistes.py pistes.json pistes_tpl.html sortie/index.html

Chaque mot est composé avec la règle optique (blanc moyen entre deux lettres, compté dans la bande de la ligne, plafonné),
puis exporté en SVG (un seul tracé, encre = currentColor). Tous les mots d'une même décision sont à la même échelle."""
import json, sys, os
import build as B, check as K

PISTES = {                       # piste : (mots, blanc visé entre capitales, entre minuscules, plancher)
    'c1': (('ASIE', 'neige'), 150.0, 128.0, 40.0),
    'c2': (('ASIE', 'neige'), 156.0, 132.0, 40.0),
    'a1': (('OASIS', 'jardin'), 128.0, 112.0, 30.0),
    'a2': (('OASIS', 'jardin'), 78.0, 58.0, 30.0),      # koufique : la ligne de base doit presque se toucher d'une lettre à l'autre
}


RETOUCHES = {('c1', 'AS'): 70.0, ('c2', 'AS'): 60.0}     # le pied du A passe sous la queue du S : la règle par hauteur ne le voit pas


def rdp(pts, eps):
    """Allège un polygone (Douglas-Peucker) : les SVG restent petits sans que la forme bouge de plus de eps."""
    if len(pts) < 3: return pts
    keep = [False]*len(pts); keep[0] = keep[-1] = True; stack = [(0, len(pts)-1)]
    while stack:
        a, b = stack.pop(); (x0, y0), (x1, y1) = pts[a], pts[b]
        dx, dy = x1-x0, y1-y0; L = (dx*dx+dy*dy) ** 0.5 or 1.0
        im, dm = -1, eps
        for i in range(a+1, b):
            d = abs((pts[i][0]-x0)*dy-(pts[i][1]-y0)*dx)/L
            if d > dm: im, dm = i, d
        if im >= 0: keep[im] = True; stack += [(a, im), (im, b)]
    return [p for p, k in zip(pts, keep) if k]


def profile(outs, ys):
    """Pour chaque hauteur : le bord gauche et le bord droit de l'encre."""
    L, R = {}, {}
    for poly in outs:
        n = len(poly)
        for i in range(n):
            (x0, y0), (x1, y1) = poly[i], poly[(i+1) % n]
            if y0 == y1: continue
            lo, hi = (y0, y1) if y0 < y1 else (y1, y0)
            for y in ys:
                if lo <= y < hi:
                    x = x0+(x1-x0)*(y-y0)/(y1-y0)
                    if y not in L or x < L[y]: L[y] = x
                    if y not in R or x > R[y]: R[y] = x
    return L, R


def advance(pa, pb, band, target, floor):
    """Distance entre deux lettres : le blanc moyen dans la bande (plafonné à 1,6 × la cible) vaut la cible ; et jamais
    moins que `floor` entre deux encres, à aucune hauteur."""
    (La, Ra), (Lb, Rb) = pa, pb; cap = 1.6*target
    def mean(d):
        s = 0.0
        for y in band:
            s += min(max(d+Lb[y]-Ra[y], 0.0), cap) if (y in Ra and y in Lb) else cap
        return s/len(band)
    lo, hi = -600.0, 1500.0
    for _ in range(40):
        m = 0.5*(lo+hi)
        if mean(m) < target: lo = m
        else: hi = m
    d = hi
    for y in set(Ra) & set(Lb): d = max(d, Ra[y]-Lb[y]+floor)
    return d


def main(a):
    P = json.load(open(a[1])); X, CAP, DSC = P['xh'], P['cap'], P['dsc']
    C, gl = B.raw_master(P, P['weights'][str(P['default_wght'])], 0.0)
    ys_all = [y+0.5 for y in range(int(DSC)-40, int(CAP)+120, 8)]
    words = {}
    for key, (ws, t_uc, t_lc, floor) in PISTES.items():
        for wi, word in enumerate(ws):
            upper = word.isupper(); top = CAP if upper else X; target = t_uc if upper else t_lc
            band = [y for y in ys_all if 0 < y < top]
            shapes = []
            for ch in word:
                outs, holes = K.union(B.contours_of(gl['%s_%s' % (key, ch)], {}), 16)
                shapes.append((outs, holes, profile(outs, ys_all)))
            x = 0.0; placed = []
            for i, (outs, holes, pr) in enumerate(shapes):
                if i: x += advance(shapes[i-1][2], pr, band, target, floor)+RETOUCHES.get((key, word[i-1:i+1]), 0.0)
                placed.append((x, outs, holes))
            x0 = min(p[0]+x for x, outs, _ in placed for o in outs for p in o)
            x1 = max(p[0]+x for x, outs, _ in placed for o in outs for p in o)
            words[(key, wi)] = dict(placed=placed, x0=x0, x1=x1, upper=upper, word=word)
    out = {}
    for group in (('c1', 'c2'), ('a1', 'a2')):
        Wmax = max(words[(k, wi)]['x1']-words[(k, wi)]['x0'] for k in group for wi in (0, 1))   # une seule échelle par décision
        for wi in (0, 1):
            for k in group:
                w = words[(k, wi)]; pad = 24.0
                ytop = (CAP+56) if w['upper'] else (CAP+96); ybot = -64 if w['upper'] else DSC-34
                d = []
                for x, outs, holes in w['placed']:
                    for poly in outs+holes:
                        m = max(range(len(poly)), key=lambda i: (poly[i][0]-poly[0][0])**2+(poly[i][1]-poly[0][1])**2)
                        pts = rdp(poly[:m+1], 0.35)+rdp(poly[m:]+[poly[0]], 0.35)[1:-1]   # polygone fermé : deux moitiés
                        d.append('M'+' '.join('%.1f %.1f' % (px+x-w['x0']+pad, ytop-py) for px, py in pts)+'Z')
                vw, vh = Wmax+2*pad, ytop-ybot
                guides = [0, CAP] if w['upper'] else [0, X]
                gl_svg = ''.join('<line class="guide" x1="0" x2="%.0f" y1="%.0f" y2="%.0f"/>' % (vw, ytop-gy, ytop-gy) for gy in guides)
                out['%s_%d' % (k, wi)] = ('<svg viewBox="0 0 %.0f %.0f" role="img" aria-label="%s">%s<path fill-rule="evenodd" d="%s"/></svg>'
                                           % (vw, vh, w['word'], gl_svg, ''.join(d)))
    html = open(a[2], encoding='utf-8').read()
    for k, v in out.items(): html = html.replace('<!--SVG:%s-->' % k, v)
    os.makedirs(os.path.dirname(a[3]), exist_ok=True)
    open(a[3], 'w', encoding='utf-8').write(html)
    print('page :', a[3], '%.0f ko' % (len(html.encode())/1024), '| mots :', {k: len(v)//1024 for k, v in out.items()})


main(sys.argv)
