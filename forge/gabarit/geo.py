"""geo.py — les primitives géométriques et leurs opérations (tout est vectoriel).

Une lettre de Gabarit se dessine en deux passes avec la MÊME recette :
  passe 1 « formes »  : rien que des primitives pures (rectangles, carrés, triangles, cercles, barres = rectangles
                        tournés), épaisseur unique, aucune correction. Chaque primitive posée est enregistrée comme
                        TRAIT DE CONSTRUCTION.
  passe 2 « tracés »  : on repasse par-dessus en s'appuyant sur ces traits : dépassements, galbe tendu des courbes,
                        horizontales plus fines que les verticales, coins triangulaires aux jonctions, sommets
                        aplatis. Ce sont les contours qui partent dans la police.
La graisse (passe 3) n'est que la valeur de l'épaisseur T donnée aux deux passes.

Les chemins sont des pathops.Path (courbes de Bézier cubiques) ; les opérations booléennes sont celles de Skia.
"""
import math
import pathops
from pathops import PathOp

KAPPA = 0.5522847498          # la tangente exacte d'un quart de cercle en Bézier cubique


# ----------------------------------------------------------------------------- registre des bords
# Chaque primitive posée inscrit ses BORDS : ('L', p0, p1) pour un côté droit, ('E', [4 cubiques]) pour une
# ellipse. Le lissage (lisse.py) reconnaît sur quels bords passe chaque morceau du contour fusionné, puis REJOUE
# la même suite de bords à chaque graisse : les contours ont alors les mêmes points à toutes les graisses.
REG = None


def reg_debut():
    global REG
    REG = []
    return REG


def reg_transforme(depuis, m, jusqua=None):
    a, b, c, d, e, f = m
    tp = lambda p: (a*p[0]+c*p[1]+e, b*p[0]+d*p[1]+f)
    if REG is None: return
    for i in range(depuis, len(REG) if jusqua is None else jusqua):
        el = REG[i]
        if el[0] == 'L': REG[i] = ('L', tp(el[1]), tp(el[2]))
        else: REG[i] = ('E', [tuple(tp(p) for p in q) for q in el[1]])


def reg_marque():
    return len(REG) if REG is not None else 0


# ----------------------------------------------------------------------------- chemins élémentaires
def _path():
    p = pathops.Path()
    return p, p.getPen()


def poly(pts):
    p, pen = _path()
    pts = list(pts)
    if _aire(pts) < 0: pts = pts[::-1]           # toujours dans le sens trigonométrique
    if REG is not None:
        for i in range(len(pts)): REG.append(('L', tuple(pts[i]), tuple(pts[(i+1) % len(pts)])))
    pen.moveTo(pts[0])
    for q in pts[1:]: pen.lineTo(q)
    pen.closePath()
    return p


def _aire(pts):
    return sum(x0*y1-x1*y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:]+pts[:1]))/2


def rect(x0, y0, x1, y1):
    x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
    return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def ellipse(cx, cy, rx, ry, k=KAPPA):
    """Ellipse en 4 quarts ; k = longueur relative des poignées (KAPPA = cercle exact, plus grand = galbe tendu)."""
    p, pen = _path()
    hx, hy = rx*k, ry*k
    if REG is not None:
        REG.append(('E', [((cx+rx, cy), (cx+rx, cy+hy), (cx+hx, cy+ry), (cx, cy+ry)),
                          ((cx, cy+ry), (cx-hx, cy+ry), (cx-rx, cy+hy), (cx-rx, cy)),
                          ((cx-rx, cy), (cx-rx, cy-hy), (cx-hx, cy-ry), (cx, cy-ry)),
                          ((cx, cy-ry), (cx+hx, cy-ry), (cx+rx, cy-hy), (cx+rx, cy))]))
    pen.moveTo((cx+rx, cy))
    pen.curveTo((cx+rx, cy+hy), (cx+hx, cy+ry), (cx, cy+ry))
    pen.curveTo((cx-hx, cy+ry), (cx-rx, cy+hy), (cx-rx, cy))
    pen.curveTo((cx-rx, cy-hy), (cx-hx, cy-ry), (cx, cy-ry))
    pen.curveTo((cx+hx, cy-ry), (cx+rx, cy-hy), (cx+rx, cy))
    pen.closePath()
    return p


def barre(a, b, ep, prolonge=0.0):
    """Rectangle tourné d'épaisseur ep (perpendiculaire) dont l'axe va de a à b (prolongé de part et d'autre)."""
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1-x0, y1-y0); ux, uy = (x1-x0)/L, (y1-y0)/L
    x0, y0, x1, y1 = x0-ux*prolonge, y0-uy*prolonge, x1+ux*prolonge, y1+uy*prolonge
    nx, ny = -uy*ep/2, ux*ep/2
    return poly([(x0+nx, y0+ny), (x1+nx, y1+ny), (x1-nx, y1-ny), (x0-nx, y0-ny)])


def coin_barre(a, b, ep):
    """Les 4 sommets de la barre (pour l'enregistrer comme construction)."""
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1-x0, y1-y0); ux, uy = (x1-x0)/L, (y1-y0)/L
    nx, ny = -uy*ep/2, ux*ep/2
    return [(x0+nx, y0+ny), (x1+nx, y1+ny), (x1-nx, y1-ny), (x0-nx, y0-ny)]


# ----------------------------------------------------------------------------- booléens
def U(*ps):
    ps = [p for p in ps if p is not None]
    out = ps[0]
    for q in ps[1:]: out = pathops.op(out, q, PathOp.UNION, fix_winding=True)
    return out


def D(a, *bs):
    out = a
    for b in bs:
        if b is not None: out = pathops.op(out, b, PathOp.DIFFERENCE, fix_winding=True)
    return out


def I(a, b):
    return pathops.op(a, b, PathOp.INTERSECTION, fix_winding=True)


def deplace(p, dx, dy=0.0):
    return _transforme(p, 1, 0, 0, 1, dx, dy)


def _transforme(p, a, b, c, d, e, f):
    q, pen = _path()
    from fontTools.pens.transformPen import TransformPen
    p.draw(TransformPen(pen, (a, b, c, d, e, f)))
    return q


def miroir_x(p, axe):
    """Symétrie gauche-droite autour de x = axe."""
    return _reoriente(_transforme(p, -1, 0, 0, 1, 2*axe, 0))


def miroir_y(p, axe):
    return _reoriente(_transforme(p, 1, 0, 0, -1, 0, 2*axe))


def tourne180(p, cx, cy):
    return _transforme(p, -1, 0, 0, -1, 2*cx, 2*cy)


def _reoriente(p):
    return pathops.op(p, pathops.Path(), PathOp.UNION, fix_winding=True)


GRAND = 5000.0
def demi_plan(cote, v):
    """Un très grand rectangle : 'haut' = y >= v, 'bas' = y <= v, 'droite' = x >= v, 'gauche' = x <= v."""
    G = GRAND
    return {'haut': rect(-G, v, G, G), 'bas': rect(-G, -G, G, v),
            'droite': rect(v, -G, G, G), 'gauche': rect(-G, -G, v, G)}[cote]


# ----------------------------------------------------------------------------- intersections (pour poser les tracés)
def x_sur_ellipse(cx, cy, rx, ry, y, cote=1):
    """Abscisse du point de l'ellipse à la hauteur y (cote = +1 à droite, -1 à gauche)."""
    t = max(0.0, 1-((y-cy)/ry)**2)
    return cx+cote*rx*math.sqrt(t)


def y_sur_ellipse(cx, cy, rx, ry, x, cote=1):
    t = max(0.0, 1-((x-cx)/rx)**2)
    return cy+cote*ry*math.sqrt(t)
