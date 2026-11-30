"""mesure.py <style.json> — les mesures de la relecture : panse du a, ±, +, ≤, <, virgule, zéro (aux fûts 52, 80, 124)."""
import sys, os
sys.path.insert(0, '.')
import style, build as B, check as K
from pen import flat
P = style.charger(sys.argv[1])
for w in (52, 80, 124):
    C, gl = B.raw_master(P, w, 0)
    def bb(n):
        pts = [p for c in B.contours_of(gl[n], {}) for p in flat(c, 10)]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        return min(xs), max(xs), min(ys), max(ys)
    outs, holes = K.union(B.contours_of(gl['a'], {}), 16)
    hh = [max(p[1] for p in h)-min(p[1] for p in h) for h in holes]
    print(f"fût {w}: contre-forme du a {max(hh):.0f} u de haut ; gorge {C.apertures.get('gorge du a', 0):.0f}")
    for n in ('plus', 'plusminus', 'less', 'lessequal', 'comma', 'zero'):
        x0, x1, y0, y1 = bb(n)
        print(f"   {n:10s} largeur {x1-x0:6.1f} ({x0:6.1f} à {x1:6.1f})  hauteur {y1-y0:6.1f} ({y0:6.1f} à {y1:6.1f})  morceaux {len(B.contours_of(gl[n], {}))}")
    # le + de ± : la branche verticale (2e capsule) et la barre (1re)
    for n in ('plus', 'plusminus'):
        cs = B.contours_of(gl[n], {})
        ext = []
        for c in cs[:2]:
            pts = flat(c, 10); xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            ext.append((round(max(xs)-min(xs)), round(max(ys)-min(ys))))
        print(f"   {n:10s} barre {ext[0][0]} u de long, branche verticale {ext[1][1]} u de haut")
    zc = B.contours_of(gl['ae'], {})
    print(f"   ae : bas de l'encre {min(p[1] for c in zc for p in flat(c, 10)):.1f}")
