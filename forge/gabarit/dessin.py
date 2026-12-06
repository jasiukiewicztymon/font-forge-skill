"""dessin.py — d'une recette à une lettre posée : les deux passes, l'approche, les contours normalisés.

    glyphe('n', 400) -> dict(formes, cons, traces, aides, chasse, ...)

La graisse est la seule entrée : wght 100..900 -> épaisseur du fût T (20 à 166 unités sur 1000).
"""
import math
from functools import lru_cache
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
import pathops
from recettes import GLYPHES, Params, K, XH, CAP, ASC, DESC
from geo import _transforme
import lisse

UPM = 1000
GRAISSES = {100: 'Thin', 200: 'ExtraLight', 300: 'Light', 400: 'Regular', 500: 'Medium', 600: 'SemiBold',
            700: 'Bold', 800: 'ExtraBold', 900: 'Black'}


def T_de(wght):
    return 20+(wght-100)*146/800.0


def approche(cote, T):
    d = 42+0.30*T
    return {'d': d, 'r': 0.62*d, 'o': 0.42*d, 'v': 16+0.10*T, 'p': 0.85*d}[cote]


def _tr_records(lst, dx):
    out = []
    for kind, data in lst:
        if kind == 'ellipse':
            cx, cy, rx, ry = data; out.append((kind, (cx+dx, cy, rx, ry)))
        else: out.append((kind, [(x+dx, y) for x, y in data]))
    return out


@lru_cache(maxsize=None)
def glyphe(nom, wght):
    uni, f, (cg, cd) = GLYPHES[nom]
    T = T_de(wght)
    k1 = K(Params(T, False)); formes = f(k1, k1.P)
    k2 = K(Params(T, True)); traces = f(k2, k2.P)
    if traces is None:                                         # espace
        return dict(nom=nom, uni=uni, wght=wght, T=T, formes=None, traces=None, cons=[], aides=[],
                    chasse=round(240+0.35*T), contours=[], contours1=[], tags=None, lisse=True)
    x0, y0, x1, y1 = traces.bounds
    lsb, rsb = approche(cg, T), approche(cd, T)
    dx = lsb-x0
    traces = _transforme(traces, 1, 0, 0, 1, dx, 0)
    formes = _transforme(formes, 1, 0, 0, 1, dx, 0)
    fam = lisse.famille(nom)
    tags = None
    if fam and 'contours' in fam and wght in fam['contours']:
        cs = [[_seg_dessin(s, dx) for s in c] for c in fam['contours'][wght]]
        tags = fam['tags']; lisse_ok = not fam['casse']
    else:
        cs = contours(traces); lisse_ok = False
    return dict(nom=nom, uni=uni, wght=wght, T=T, formes=formes, traces=traces,
                cons=_tr_records(k1.cons, dx), aides=_tr_records(k2.aides, dx),
                chasse=round(lsb+(x1-x0)+rsb), contours=cs, contours1=contours(formes), tags=tags,
                lisse=lisse_ok)


def _seg_dessin(s, dx):
    """Segment de lisse.py ('L', a, b) / ('C', p0, p1, p2, p3) -> format de l'épreuve, décalé de dx."""
    m = lambda p: (p[0]+dx, p[1])
    return ('L', m(s[2])) if s[0] == 'L' else ('C', m(s[2]), m(s[3]), m(s[4]))


# ----------------------------------------------------------------------------- contours normalisés
def contours(path, arrondi=True):
    """Liste de contours ; chaque contour = liste de segments ('L', p) ou ('C', p1, p2, p3), départ implicite au
    dernier point. Normalisés pour que deux graisses aient le même ordre : départ au point « en bas à gauche »,
    sens fixé par pathops (extérieurs anti-horaires), contours triés."""
    rp = RecordingPen(); path.draw(rp)
    cs, cur = [], None
    for op, args in rp.value:
        if op == 'moveTo': cur = [('M', args[0])]
        elif op == 'lineTo': cur.append(('L', args[0]))
        elif op == 'curveTo': cur.append(('C',)+tuple(args))
        elif op == 'qCurveTo': raise ValueError('quadratique inattendue')
        elif op in ('closePath', 'endPath'):
            cs.append(_ferme(cur)); cur = None
    cs = [c for c in cs if len(c) >= 2]
    if arrondi: cs = [[(s[0],)+tuple((round(x), round(y)) for x, y in s[1:]) for s in c] for c in cs]
    cs = [_nettoie(c) for c in cs]
    cs = [c for c in cs if len(c) >= 2]
    cs = [_depart(c) for c in cs]
    def cle(c):
        xs = [p[0] for s in c for p in s[1:]]; ys = [p[1] for s in c for p in s[1:]]
        return (round((min(xs)+max(xs))/2/40), round((min(ys)+max(ys))/2/40))
    cs.sort(key=cle)
    return cs


def _ferme(c):
    """Contour fermé : liste de segments dont le dernier finit au point de départ."""
    start = c[0][1]; segs = c[1:]
    if segs and segs[-1][-1] != start: segs.append(('L', start))
    return segs


def _nettoie(c):
    out = []
    prev = c[-1][-1]
    for s in c:
        if s[0] == 'L' and s[1] == prev: continue
        if s[0] == 'C' and s[1] == prev and s[2] == s[3] == prev: continue
        out.append(s); prev = s[-1]
    return out


def _depart(c):
    """Fait commencer le contour au point d'arrivée le plus bas puis le plus à gauche (coordonnées relatives à la
    boîte du contour, pour rester stable d'une graisse à l'autre)."""
    pts = [s[-1] for s in c]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    w = max(1, max(xs)-min(xs)); h = max(1, max(ys)-min(ys))
    i = min(range(len(pts)), key=lambda j: ((pts[j][1]-min(ys))/h*3+(pts[j][0]-min(xs))/w, j))
    return c[i+1:]+c[:i+1]


def signature(cs):
    return [''.join(s[0] for s in c) for c in cs]


def path_d(cs, flip=True, dy=0.0):
    """Contours -> attribut d d'un SVG (y retourné)."""
    f = (lambda p: (p[0], -p[1]+dy)) if flip else (lambda p: p)
    out = []
    for c in cs:
        x, y = f(c[-1][-1]); out.append(f'M{x:.1f} {y:.1f}')
        for s in c:
            if s[0] == 'L': x, y = f(s[1]); out.append(f'L{x:.1f} {y:.1f}')
            else:
                (a, b), (cc, d), (e, g) = f(s[1]), f(s[2]), f(s[3])
                out.append(f'C{a:.1f} {b:.1f} {cc:.1f} {d:.1f} {e:.1f} {g:.1f}')
        out.append('Z')
    return ''.join(out)
