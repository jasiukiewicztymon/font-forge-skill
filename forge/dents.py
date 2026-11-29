"""dents.py — repérer une PETITE DENT au bout d'un trait : le bord s'est replié et le trait a été coupé en plein repli.

    python3 dents.py <style.json>              les dents de chaque master (glyphe, graisse, endroit) ; rien = propre
    python3 dents.py <style.json> "e 2 ?"      ces glyphes-là seulement

Ce que c'est. Le bord d'un trait est la trace du point de l'outil le plus avancé. Dans un virage plus serré que
l'outil, ou quand ce point court d'un bout de l'outil à l'autre (un bec plat qui passe son DÉLIÉ : la direction du
trait devient parallèle au bec), le bord repart en arrière et fait un repli. La forge remplace un repli entier par un
coin net. Mais si le trait COMMENCE ou FINIT au milieu du repli, il en reste un morceau : trois virages serrés dans un
mouchoir, dont un demi-tour. À l'œil : une petite imperfection au bout du trait, en gras surtout.

Remède, toujours le même : ne pas couper un trait dans son repli.
  - un trait de bec (calame, plume plate) s'arrête AU délié, ou franchement après (une vingtaine de degrés au plus gras) ;
    il part de même juste APRÈS son délié, jamais dix degrés avant ;
  - un trait à pleins et déliés ne finit pas dans un virage plus serré que sa demi-largeur.
Essaie deux ou trois angles de fin avec ce script : il dit lesquels sont propres, à TOUTES les graisses.

check.py lève l'alerte DENT avec la même mesure (aux graisses intermédiaires aussi) ; tests.py vérifie qu'elle attrape
un trait coupé dans son repli et qu'elle se tait sur les bases de la forge.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
from pen import flat

RAYON = 9.0          # trois coins dans un cercle de ce rayon (unités de la police)
COIN = 35.0          # un virage compte comme un coin au-delà de cet angle (degrés)
DEMI_TOUR = 120.0    # l'un des trois est un quasi demi-tour


def coins(q):
    """Les coins d'un contour aplati q : [(point, angle du virage en degrés)]."""
    out = []; m = len(q)
    for i in range(m):
        a, b, c = q[i-1], q[i], q[(i+1) % m]
        u = (b[0]-a[0], b[1]-a[1]); v = (c[0]-b[0], c[1]-b[1])
        if math.hypot(*u) < 0.5 or math.hypot(*v) < 0.5: continue
        t = math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0], u[0]*v[0]+u[1]*v[1]))
        if abs(t) > COIN: out.append((b, t))
    return out


def dent(contour):
    """L'endroit d'une dent sur un contour (courbes de Bézier de la forge), ou None."""
    cs = coins(flat(contour, 2))
    return next((p for p, t in cs if abs(t) > DEMI_TOUR
                 and sum(1 for p2, _ in cs if math.hypot(p2[0]-p[0], p2[1]-p[1]) < RAYON) >= 3), None)


def du_style(P, noms=None):
    """[(glyphe, épaisseur du fût, (x, y))] : les dents de chaque master droit du style."""
    import build as B
    out = []
    for w in sorted(P['weights'].values()):
        _, gl = B.raw_master(P, w, 0.0)
        for n, g in gl.items():
            if noms and n not in noms: continue
            for c in B.contours_of(g, {}):
                d = dent(c)
                if d: out.append((n, w, d)); break
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    from style import charger
    import build as B
    P = charger(a[0]); noms = None
    if len(a) > 1:
        _, gl = B.raw_master(P, sorted(P['weights'].values())[0], 0.0)
        code = {u: n for n, g in gl.items() for u in g.uni}
        noms = {code.get(ord(d), d) if len(d) == 1 else d for d in a[1].split()}
    res = du_style(P, noms)
    for n, w, d in res: print(f"  ⚠ DENT  {n:14s} fût de {w:g} u : bord replié puis coupé près de ({d[0]:.0f},{d[1]:.0f})")
    print(f"{P['family']} : " + (f"{len(res)} dent(s). Remède : ne pas couper le trait dans son repli (voir l'en-tête de dents.py)." if res else "aucune dent."))
    sys.exit(1 if res else 0)
