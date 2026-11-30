"""opt_terminaisons.py — deux OPTIONS du moteur pour les bases à plume ronde (`sans`, `course`, `course-titre`) :
les BOUTS RONDS et les EMPATTEMENTS ÉGYPTIENS. Un réglage du style, pas une copie des recettes.

    "bouts": "plats"          (défaut) les bouts de la base : coupés droit, ou en biais dans la base course
    "bouts": "ronds"          la pointe ronde d'un stylo technique : le squelette est le chemin du CENTRE d'une pointe
                              de diamètre w. Tout bout libre finit en demi-cercle de rayon w/2 ; un bout posé sur un
                              repère le TOUCHE (le centre recule de w/2) ; deux traits qui finissent au même centre font
                              un angle extérieur rond et un angle intérieur vif ; une pointe (V, A, W, M, chevrons) est la
                              pointe qui tourne : les deux traits finissent au même centre, qui dépasse comme une ronde ;
                              le point est l'empreinte de la pointe (un disque de diamètre w) ; la virgule et les
                              guillemets sont un arc court de la même pointe, qui part de l'empreinte.
    "empattements": "aucun"   (défaut)
    "empattements": "egyptiens"
                              mécane : chaque fût ou diagonale d'une LETTRE ou d'un CHIFFRE qui finit libre sur un repère
                              (ligne de base, hauteur d'x, capitales, ascendantes, descendantes) y pose un empattement
                              rectangulaire, presque aussi épais que le fût, sans congé. Des deux côtés là où il y a de
                              la place ; en bas de casse, la tête d'un fût n'a qu'une attaque à gauche. Pas d'empattement
                              sur une pointe (deux traits qui finissent au même endroit : V, A, M, N, 1, 4), ni sur les
                              signes et la ponctuation (ils ne se posent pas sur la ligne comme une lettre).
    "empattements_epaisseur": 0.85      épaisseur, en part du fût (0,7 à 1,0)
    "empattements_debord": [55, 43]     débord vers l'extérieur, en unités, au plus maigre et au plus gras (linéaire
                                        entre les deux ; il raccourcit en gras, sinon deux empattements voisins écartent
                                        les lettres). Vers une contre-forme : 0,7 de ce débord. Capitales : × cap_ratio.
                                        Par défaut : 0,11 hauteur d'x au plus maigre ; au plus gras 0,08 hauteur d'x,
                                        mais jamais moins de 0,36 fût (plus court, l'approche fait un bond en gras).

La base course-titre (titrage très serré) prend les bouts ronds telle quelle ; avec les empattements, son approche doit
être reprise (APPROCHE au plus gras) : c'est le travail de la police, pas de l'option.
    "empattements_conge": 0             un congé entre le fût et l'empattement, en part du débord de son côté (0 = angle
                                        vif ; 0,4 à 0,6 = un congé léger ; il ne sort jamais de l'empattement)

Les deux options se combinent (des empattements tracés à la pointe ronde : bouts arrondis).

Comment c'est fait. Les recettes de la base ne changent pas : elles tracent leurs traits comme d'habitude, et chaque
appel est NOTÉ (le squelette, la coupe de chaque bout, les bouts cachés, les coins d'ancrage d'une diagonale, les pointes
partagées d'un zig). Après la recette, `finir` décide de chaque bout : un bout caché reste coupé (il est dans l'encre d'un
autre trait) ; un bout qui s'appuie contre un autre trait (de l'encre juste au-delà de sa coupe) reste coupé ; les autres
sont libres. Les décisions sont prises UNE fois, sur le master droit le plus gras, puis appliquées à tous les masters :
même structure de points partout (contrôle STRUCTURE). Toutes les cotes restent linéaires en w.

Deux crochets seulement dans le moteur : build.raw_master appelle `preparer(C)` avant la recette et `finir(C, glyphes)`
après. Sans les clés, ces deux fonctions ne font rien : la base donne exactement les mêmes contours qu'avant.
"""
import json, math, unicodedata, importlib
from pen import (F, Sk, Stroke, Line, KC, add, sub, mul, cross, dot, unit, left, dist, line_x, flat, oval_contour,
                 bez, split, _contour, _rev)

BOUTS = ('plats', 'ronds')
EMPATTEMENTS = ('aucun', 'egyptiens')
DELTA_VIRGULE = 74.0          # la virgule : un arc de cercle qui tourne de 74° de l'empreinte à son bout
SONDE = 2.0                   # un bout s'appuie contre un autre trait s'il y a de l'encre à 2 u au-delà de sa coupe
_CACHE = {}


class OptionInconnue(ValueError):
    pass


# ======================================================================== réglages
def options(P):
    """(bouts ronds ?, empattements égyptiens ?) ; une valeur inconnue arrête tout, avec les valeurs possibles."""
    b = P.get('bouts', 'plats'); e = P.get('empattements', 'aucun')
    if b not in BOUTS:
        raise OptionInconnue(f'"bouts": "{b}" inconnu. Valeurs possibles : ' + ', '.join(f'"{v}"' for v in BOUTS)
                             + ' (python3 aide.py reglages <style>.json)')
    if e not in EMPATTEMENTS:
        raise OptionInconnue(f'"empattements": "{e}" inconnu. Valeurs possibles : ' + ', '.join(f'"{v}"' for v in EMPATTEMENTS)
                             + ' (python3 aide.py reglages <style>.json)')
    return b == 'ronds', e == 'egyptiens'


def _debord(P, w, cap=False):
    """Débord d'un empattement vers l'extérieur, linéaire en w entre le plus maigre et le plus gras du style."""
    # par défaut : 0,11 x au plus maigre, 0,08 x au plus gras mais jamais moins de 0,36 fût. Plus court, le côté du fût
    # se lit comme un flanc plein (build.spacing, boîte de contact) et l'approche fait un bond au plus gras (APPROCHE)
    ws = sorted(P['weights'].values())
    a, b = P.get('empattements_debord', [0.11*P['xh'], max(0.08*P['xh'], 0.36*ws[-1])])
    t = (w-ws[0])/((ws[-1]-ws[0]) or 1.0)
    return (a+(b-a)*t)*(P.get('cap_ratio', 1.08) if cap else 1.0)


# ======================================================================== avant la recette : noter chaque trait
def preparer(C):
    """Crochet de build.raw_master, avant la recette. Sans option : rien."""
    ronds, egy = options(C.P)
    if not (ronds or egy): return
    C._term = dict(ronds=ronds, egy=egy)
    orig = C.glyph

    def glyph(*a, **k):
        g = orig(*a, **k); _equiper(g); return g
    C.glyph = glyph


def _equiper(g):
    """Remplace, pour CE glyphe, les gestes de la plume par des gestes qui tracent pareil et notent ce qu'ils font."""
    if type(g).__name__ not in ('Glyph', 'CGlyph'):
        raise OptionInconnue('les options "bouts" et "empattements" valent pour les bases à plume ronde (sans, course, '
                             f'course-titre) ; ces recettes dessinent avec un autre outil ({type(g).__name__})')
    g._rec = []; g._pend = None
    C = g.C
    pen = lambda: C.W if g.case in ('uc', 'fig') else C.w
    o_seg, o_stroke, o_dot, o_poly, o_diag, o_zig = g.seg, g.stroke, g.dot, g.poly, g.diag, g.zig

    def seg(p0, p1, w, c0='perp', c1='perp', hide=''):
        ln = o_seg(p0, p1, w, c0, c1, hide)
        anch, g._pend = g._pend, None
        g._rec.append(dict(k='seg', ln=ln, a=ln.a, b=ln.b, w=w, cut=[g._cut(c0, ln.a), g._cut(c1, ln.b)], hide=hide,
                           part=len(g.parts)-1, anch=anch, vtx=[None, None]))
        return ln

    def stroke(sk, w=None, c0=None, c1=None, hide=''):
        n_c = len(g.curves)
        st = o_stroke(sk, w, c0, c1, hide)
        cut = [None, None] if sk.closed else [g._cut(c0, sk.segs[0][1]), g._cut(c1, sk.segs[-1][-1])]
        g._rec.append(dict(k='stroke', st=st, sk=sk, w=C.w if w is None else w, cut=cut, hide=hide, closed=sk.closed,
                           part=len(g.parts)-1, cs=g.curves[n_c:]))
        return st

    def dot_(cx, cy, r, k=None):
        o_dot(cx, cy, r, k)
        g._rec.append(dict(k='dot', c=g.curves[-1], part=len(g.parts)-1, rond=_empreinte(g, (cx, cy), r, r, pen())))

    def poly(pts):
        ln = o_poly(pts)
        g._rec.append(dict(k='poly', ln=ln, part=len(g.parts)-1))
        return ln

    def diag(pb, ab, pt, at, w, cb=None, ct=None, hide='', u=(1.0, 0.0)):
        B, T = g.f(pb), g.f(pt)
        anch = [(B, ab, u) if cb is None else None, (T, at, u) if ct is None else None]
        g._pend = anch
        try: return o_diag(pb, ab, pt, at, w, cb, ct, hide, u)
        finally: g._pend = None

    def zig(pts, w, first='l', last='r', u=(1.0, 0.0)):
        n0 = len(g._rec); res = o_zig(pts, w, first, last, u)
        P = [g.f(p) for p in pts]; nouv = g._rec[n0:]
        ovs = {'lc': C.ov, 'uc': C.ovc, 'fig': C.ovc}.get(g.case, 0.0)
        for j, r in enumerate(nouv):
            for k, i in ((0, j), (1, j+1)):
                if 0 < i < len(P)-1:                                  # une pointe partagée par deux traits
                    n = left(unit(u))
                    if dot(n, sub(P[i-1], P[i])) < 0: n = mul(n, -1.0)
                    r['vtx'][k] = (P[i], n, ovs, j+n0, i)
        return res

    g.seg, g.stroke, g.dot, g.poly, g.diag, g.zig = seg, stroke, dot_, poly, diag, zig

    if type(g).__name__ == 'CGlyph':                                  # base course : le point et la virgule
        o_spot, o_taper = g.spot, g.taper

        def spot(cx, cy, l, h):
            ln = o_spot(cx, cy, l, h)
            r = g._rec[-1]; r['k'] = 'spot'; r['rond'] = _empreinte(g, (cx, cy), h/2, h/2, pen())
            return ln

        def taper(p0, p1, w0, w1, c0='perp', c1='perp'):
            ln = o_taper(p0, p1, w0, w1, c0, c1)
            r = dict(k='taper', ln=ln, a=ln.a, b=ln.b, w=w0, w1=w1, cut=[g._cut(c0, ln.a), g._cut(c1, ln.b)], hide='',
                     part=len(g.parts)-1, anch=None, vtx=[None, None])
            if g.case == 'punct':                                     # la virgule : l'empreinte touche le haut du trait
                S = g.f((p0[0], p0[1]-pen()/2)); E = g.f(p1)
                r['virgule'] = (S, add(E, mul(unit(sub(S, E)), pen()/2)))
            g._rec.append(r)
            return ln
        g.spot, g.taper = spot, taper


def _empreinte(g, c, r_bas, r_haut, pen):
    """Le centre (espace final) d'un point devenu l'empreinte de la pointe (rayon pen/2). Il garde ce qui le pose : son
    bas s'il est sur la ligne de base, son haut s'il touche un repère haut ; sinon son centre."""
    C = g.C; cx, cy = c; rp = pen/2
    hauts = (C.X, C.CAP, C.ASC, C.X+C.ov, C.CAP+C.ovc, C.ASC+C.ov, C.ASC+C.ov/2)
    if abs(cy-r_bas) < 1.0: cy = rp
    elif any(abs(cy+r_haut-h) < 1.5 for h in hauts): cy = cy+r_haut-rp
    return g.f((cx, cy)), rp


# ======================================================================== géométrie de la pointe ronde
def _cap(A, B, d):
    """Demi-cercle de A à B (diamétralement opposés), bombé dans la direction d : deux quarts de cercle."""
    M = mul(add(A, B), 0.5); r = dist(A, M)
    if r < 1e-9: return []
    e = mul(sub(A, M), 1.0/r); T = add(M, mul(d, r)); Bq = sub(M, mul(e, r))
    return [('C', A, add(A, mul(d, KC*r)), add(T, mul(e, KC*r)), T),
            ('C', T, sub(T, mul(e, KC*r)), add(Bq, mul(d, KC*r)), Bq)]


def _ancre(Bp, ab, u, w, autre):
    """Centre d'un bout ancré par un coin (diagonale, zig) : le demi-cercle touche le repère et son bord, le long du
    repère, tombe sur le coin donné ('l' gauche, 'r' droit, 'c' axe). Deux traits ancrés au même coin finissent donc au
    MÊME centre (le coin du stylo)."""
    sg = {'l': 1, 'c': 0, 'r': -1}[ab]; uu = unit(u); n = left(uu)
    if dot(n, sub(autre, Bp)) < 0: n = mul(n, -1.0)
    return add(add(Bp, mul(uu, sg*w/2)), mul(n, w/2))


def _dir_fin(seg, end):
    """Direction du squelette à un bout (end=1 : sortante à la fin ; end=0 : entrante au début)."""
    if seg[0] == 'L': return unit(sub(seg[2], seg[1]))
    if end == 1: return unit(sub(seg[4], seg[3])) if dist(seg[4], seg[3]) > 1e-6 else unit(sub(seg[4], seg[2]))
    return unit(sub(seg[2], seg[1])) if dist(seg[2], seg[1]) > 1e-6 else unit(sub(seg[3], seg[1]))


def _capsule(p0, p1, w, cut0, cut1, r0, r1):
    """Trait droit de p0 à p1 : un demi-cercle à chaque bout rond, la coupe ailleurs. -> (contour, Line)."""
    ln = Line(p0, p1, w, None, None if r0 else cut0, None if r1 else cut1)
    R0, R1, L1, L0 = ln.corners
    body = [('L', R0, R1)]
    if r1: body += _cap(R1, L1, ln.d)
    body.append(('L', L1, L0))
    if r0: body += _cap(L0, R0, (-ln.d[0], -ln.d[1]))
    return _contour(body), ln


def _arc(O, r, a0, a1, n=2):
    """Arc de cercle de a0 à a1 (radians, sens quelconque) en n cubiques."""
    out = []; da = (a1-a0)/n
    for i in range(n):
        s, e = a0+i*da, a0+(i+1)*da; h = 4.0/3.0*math.tan((e-s)/4.0)*r
        P0 = (O[0]+r*math.cos(s), O[1]+r*math.sin(s)); P3 = (O[0]+r*math.cos(e), O[1]+r*math.sin(e))
        out.append(('C', P0, (P0[0]-h*math.sin(s), P0[1]+h*math.cos(s)), (P3[0]+h*math.sin(e), P3[1]-h*math.cos(e)), P3))
    return out


def _coque(A, B, r0, r1):
    """Trait droit à la pointe ronde dont la largeur passe de 2 r0 à 2 r1 : l'enveloppe de deux cercles (cédille)."""
    d = unit(sub(B, A)); L = dist(A, B); n = left(d)
    s = max(-0.95, min(0.95, (r0-r1)/max(L, 1e-6))); c = math.sqrt(1-s*s)
    vR, vL = add(mul(n, -c), mul(d, s)), add(mul(n, c), mul(d, s))
    aR, aL = math.atan2(vR[1], vR[0]), math.atan2(vL[1], vL[0])
    span = (aL-aR) % (2*math.pi)
    R0, R1 = add(A, mul(vR, r0)), add(B, mul(vR, r1)); L1, L0 = add(B, mul(vL, r1)), add(A, mul(vL, r0))
    body = [('L', R0, R1)]+_arc(B, r1, aR, aR+span)+[('L', L1, L0)]+_arc(A, r0, aL, aL+(2*math.pi-span))
    return _contour(body)


def _longueurs(P, n=96):
    """Longueurs cumulées le long d'une cubique, de t = 0 à t = 1 (n pas)."""
    pts = [bez(P, i/n) for i in range(n+1)]; cum = [0.0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1]+dist(a, b))
    return cum


def _rogner(seg, s, fin):
    """La cubique `seg` raccourcie d'une longueur s, à sa fin (fin=True) ou à son début : le demi-cercle de la pointe
    prend la place de ce qui est retiré, la courbe garde son amplitude."""
    if s <= 1e-6: return seg
    P = seg[1:]; cum = _longueurs(P); n = len(cum)-1; L = cum[-1]
    cible = L-s if fin else s
    cible = max(1e-3, min(L-1e-3, cible))
    i = next(j for j in range(1, n+1) if cum[j] >= cible)
    t = ((i-1)+(cible-cum[i-1])/max(cum[i]-cum[i-1], 1e-9))/n
    A, B = split(P, t)
    return ('C',)+(A if fin else B)


def _virgule(S, E, w):
    """La virgule de la pointe ronde : UN arc de cercle régulier, de l'empreinte S à son bout E, qui tourne de 74° dans le
    sens des aiguilles d'une montre (il part vers le bas et finit vers la gauche), bouts ronds (le premier EST l'empreinte)."""
    ch = sub(E, S); L = math.hypot(*ch); dl = math.radians(DELTA_VIRGULE)
    R = L/(2*math.sin(dl/2)); a_ch = math.atan2(ch[1], ch[0])
    t0 = (math.cos(a_ch+dl/2), math.sin(a_ch+dl/2))              # tangente au départ
    O = add(S, mul((t0[1], -t0[0]), R))                             # le centre est à droite du sens du tracé
    a0 = math.atan2(S[1]-O[1], S[0]-O[0])
    sk = Sk(lambda p: p).moveF(S)
    for seg in _arc(O, R, a0, a0-dl):
        sk.curve(seg[2], seg[3], seg[4])
    return _contour_courbe(sk, list(sk.segs), w, [None, None], [True, True])


def _contour_courbe(sk, segs, w, cuts, ronds, ws=None, meta=None):
    """Contour d'un trait courbe dont le squelette est `segs` (bouts déjà placés) : demi-cercle aux bouts ronds, coupe
    ailleurs. -> (contour, Stroke)."""
    sk2 = Sk(sk.tf); sk2.__dict__.update(sk.__dict__); sk2.segs = segs
    if meta is not None: sk2.meta = meta
    if ws is not None: sk2.ws = ws
    st = Stroke(sk2, w, None if ronds[0] else cuts[0], None if ronds[1] else cuts[1])
    body = list(st.R)
    if ronds[1]: body += _cap(st.R[-1][-1], st.L[-1][-1], _dir_fin(segs[-1], 1))
    body += [_rev(x) for x in reversed(st.L)]
    if ronds[0]:
        d0 = _dir_fin(segs[0], 0); body += _cap(st.L[0][1], st.R[0][1], (-d0[0], -d0[1]))
    return _contour(body), st


# ======================================================================== lire un bout : où il est, ce qu'il touche
def _bout(r, k):
    """(coin droit, coin gauche, direction sortante) du bout k d'un trait noté, tel que la base l'a tracé."""
    if r['k'] in ('seg', 'taper', 'spot'):
        R0, R1, L1, L0 = r['ln'].corners; d = r['ln'].d
        return (R0, L0, mul(d, -1.0)) if k == 0 else (R1, L1, d)
    st = r['st']; segs = r['sk'].segs
    if k == 0:
        d = _dir_fin(segs[0], 0); return st.ends[0][0], st.ends[0][1], mul(d, -1.0)
    return st.ends[1][0], st.ends[1][1], _dir_fin(segs[-1], 1)


def _ligne_bout(r, k):
    """Le bout k d'un trait, s'il finit par un segment droit : (bout e, autre extrémité o du segment, coupe). Sinon None."""
    if r['k'] in ('seg', 'taper'):
        return (r['a'], r['b'], r['cut'][0]) if k == 0 else (r['b'], r['a'], r['cut'][1])
    s = r['sk'].segs[0 if k == 0 else -1]
    if s[0] != 'L': return None
    return (s[1], s[2], r['cut'][0]) if k == 0 else (s[2], s[1], r['cut'][1])


def _formes(r):
    """Les polygones de l'encre d'un trait noté (pour savoir si un point est dans l'encre)."""
    if r['k'] in ('seg', 'taper', 'spot', 'poly'): return [list(r['ln'].corners)]
    if r['k'] == 'dot': return [flat(r['c'], 8)]
    return [flat(c, 8) for c in r['cs']]


def _enroulement(p, polys):
    wn = 0
    for pts in polys:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]+pts[:1]):
            if y0 <= p[1]:
                if y1 > p[1] and (x1-x0)*(p[1]-y0)-(p[0]-x0)*(y1-y0) > 0: wn += 1
            elif y1 <= p[1] and (x1-x0)*(p[1]-y0)-(p[0]-x0)*(y1-y0) < 0: wn -= 1
    return wn


def _dans(p, autres):
    """Le point p est-il dans l'encre d'un des traits `autres` (listes de polygones) ?"""
    return any(_enroulement(p, polys) != 0 for polys in autres)


def _appuye(r, k, autres):
    """Un bout s'appuie contre un autre trait s'il y a de l'encre juste au-delà de sa coupe (au milieu, ou aux deux
    quarts) : il reste coupé. Sinon il est libre."""
    R, L, d = _bout(r, k)
    sondes = [add(add(R, mul(sub(L, R), f)), mul(d, SONDE)) for f in (0.5, 0.25, 0.75)]
    v = [_dans(q, autres) for q in sondes]
    return v[0] or (v[1] and v[2])


# ======================================================================== la géométrie d'un bout rond, à un master
def _horizontale(r, k, C):
    """Un fût (trait presque vertical) coupé en biais (le biseau du t, le haut du 1 de la base course) : le bout rond
    touche le repère que touchait le coin le plus haut (ou le plus bas) de la coupe, pas la ligne du biseau."""
    lb = _ligne_bout(r, k)
    if lb is None or lb[2] is None: return False
    e, o, cut = lb; d = unit(sub(e, o)); u = unit(cut[1])
    return (abs(cross(d, C.vdir)) < math.sin(math.radians(15.0)) and abs(u[1]) > 0.02
            and abs(cross(u, C.vdir)) > math.sin(math.radians(5.0)))


def _recul(r, k, f, w):
    """Pour un bout rond qui recule sur son trait (ni ancré, ni pointe) : (point X où la base coupait, direction
    sortante d, recul complet voulu, longueur disponible). Le centre de la pointe sera X − a·recul·d."""
    lb = _ligne_bout(r, k)
    if lb is not None:
        e, o, cut = lb; d = unit(sub(e, o))
        if f.get('h'):
            R, L, _ = _bout(r, k); y = max(R[1], L[1]) if d[1] > 0 else min(R[1], L[1])
            cut = ((0.0, y), (1.0, 0.0))
        if cut is None: X_, kk = e, 1.0
        else:
            u = unit(cut[1]); X_ = line_x(o, d, cut[0], u); kk = abs(cross(u, d))
            if X_ is None or kk < 1e-3: X_, kk = e, 1.0
        return X_, d, (w/2)/kk, dot(sub(X_, o), d)
    seg = r['sk'].segs[0 if k == 0 else -1]                             # une fin de courbe : on la raccourcit
    return None, None, w/2, _longueurs(seg[1:])[-1]


def _largeur_bout(r, k):
    if r['k'] == 'taper': return r['w'] if k == 0 else r['w1']
    if r['k'] == 'stroke':
        v = getattr(r['st'], 'w0' if k == 0 else 'w1', None)
        return r['w'] if v is None else v
    return r['w']


def _geometrie(g, fins):
    """Pour chaque trait noté qui a un bout rond ou un bout recalé : son nouveau squelette, à CE master. Renvoie
    ({trait: dict(p0, p1 | segs, cuts, ronds)}, {(trait, bout): centre d'un bout rond})."""
    rec = g._rec; geo = {}; centres = {}
    for i, r in enumerate(rec):
        fi = fins[i] if i < len(fins) else None
        if not fi or not any(e['r'] or e['s'] for e in fi): continue
        cuts = list(r['cut']); ronds = [fi[0]['r'], fi[1]['r']]
        if r['k'] in ('seg', 'taper'):
            p = [r['a'], r['b']]
            for k in (0, 1):
                if not ronds[k]: continue
                w = _largeur_bout(r, k)
                v = r.get('vtx', [None, None])[k]; an = (r.get('anch') or [None, None])[k]
                if v is not None:                                       # une pointe : le centre commun
                    Pv, nv, ovs, _, _ = v; p[k] = add(Pv, mul(nv, w/2-ovs))
                elif an is not None:                                    # un coin d'ancrage
                    p[k] = _ancre(an[0], an[1], an[2], w, r['b'] if k == 0 else r['a'])
                else:
                    X_, d, besoin, _ = _recul(r, k, fi[k], w); p[k] = sub(X_, mul(d, fi[k]['a']*besoin))
                centres[(i, k)] = p[k]
            geo[i] = dict(p=p, cuts=cuts, ronds=ronds)
        else:
            sk = r['sk']; segs = list(sk.segs); meta = list(sk.meta)
            ws = list(sk.ws) if getattr(sk, 'ws', None) is not None else None
            for k in (0, 1):
                if not ronds[k]: continue
                w = _largeur_bout(r, k); idx = 0 if k == 0 else -1
                X_, d, besoin, L = _recul(r, k, fi[k], w)
                if fi[k].get('x'):                                      # le segment droit est absorbé : le recul
                    if k == 0:                                          # continue dans la courbe qui le suit
                        segs, meta = segs[1:], meta[1:]; ws = ws[1:] if ws else ws
                    else:
                        segs, meta = segs[:-1], meta[:-1]; ws = ws[:-1] if ws else ws
                    segs[idx] = _rogner(segs[idx], max(0.0, besoin-L), k == 1)
                    c = segs[idx][1] if k == 0 else segs[idx][4]
                elif X_ is not None:
                    c = sub(X_, mul(d, fi[k]['a']*besoin))
                    segs[idx] = ('L', c, segs[idx][2]) if k == 0 else ('L', segs[idx][1], c)
                else:
                    segs[idx] = _rogner(segs[idx], fi[k]['a']*besoin, k == 1)
                    c = segs[idx][1] if k == 0 else segs[idx][4]
                centres[(i, k)] = c
            geo[i] = dict(segs=segs, cuts=cuts, ronds=ronds, ws=ws, meta=meta)
    # un bout coupé qui s'appuie au CENTRE d'un bout devenu rond y est prolongé : coin du stylo (dehors rond, dedans vif)
    for i, r in enumerate(rec):
        fi = fins[i] if i < len(fins) else None
        if not fi or i not in geo: continue
        for k in (0, 1):
            s = fi[k]['s']
            if not s or s not in centres: continue
            lb = _ligne_bout(r, k); e, o, _ = lb; d = unit(sub(e, o))
            c = centres[s]; q = add(o, mul(d, dot(sub(c, o), d)))       # le centre, projeté sur l'axe du trait
            if fi[k].get('x'): continue
            G_ = geo[i]
            if 'p' in G_: G_['p'][k] = q
            else:
                idx = 0 if k == 0 else -1; sg = G_['segs'][idx]
                G_['segs'][idx] = ('L', q, sg[2]) if k == 0 else ('L', sg[1], q)
            G_['cuts'][k] = None
    return geo, centres


# ======================================================================== les décisions, prises une fois par style
def _cle(P):
    return json.dumps(P, sort_keys=True, default=str)


def _decisions(C):
    """{glyphe: {'fins': [[bout0, bout1] par trait noté], 'dalles': [...]}}, calculé sur le master droit le plus gras."""
    key = _cle(C.P)
    if key not in _CACHE:
        P = C.P; R = importlib.import_module(P.get('recipes', 'glyphs'))
        Cr = R.Ctx(P, max(P['weights'].values()), 0.0); preparer(Cr); glr = R.build_glyphs(Cr)
        Cl = R.Ctx(P, min(P['weights'].values()), 0.0); preparer(Cl); gll = R.build_glyphs(Cl)   # pour les longueurs
        _CACHE[key] = {n: _decider(Cr, g, gll.get(n)) for n, g in glr.items() if getattr(g, '_rec', None)}
    return _CACHE[key]


def _decider(C, g, g_maigre=None):
    """Chaque bout : rond ou coupé ('r'), la part du recul que le trait permet ('a'), le recul qui passe dans la courbe
    voisine quand le segment droit est trop court ('x'), le repère horizontal d'un fût coupé en biais ('h'), le bout
    rond au centre duquel un bout coupé se prolonge ('s'). Sur le master de référence ; les longueurs disponibles sont
    lues aussi au plus maigre (un segment peut être assez long en gras et trop court en maigre)."""
    rec = g._rec
    rec_m = g_maigre._rec if g_maigre is not None and len(getattr(g_maigre, '_rec', [])) == len(rec) else rec
    formes = [_formes(r) for r in rec]
    autres = lambda i: [f for j, f in enumerate(formes) if j != i]
    libres = []
    for i, r in enumerate(rec):
        if r['k'] not in ('seg', 'stroke', 'taper') or r.get('closed'):
            libres.append(None); continue
        libres.append([str(k) not in r['hide'] and not _appuye(r, k, autres(i)) for k in (0, 1)])
    # une pointe partagée ne s'arrondit que si ses deux traits y sont libres
    for i, r in enumerate(rec):
        for k in (0, 1):
            v = r.get('vtx', [None, None])[k] if libres[i] else None
            if v is None: continue
            j = v[3]-1 if k == 0 else v[3]+1; kk = 1 if k == 0 else 0
            if not (0 <= j < len(rec) and libres[j] and libres[j][kk]): libres[i][k] = False
    fins = []
    for i, r in enumerate(rec):
        if libres[i] is None: fins.append(None); continue
        fi = [dict(r=libres[i][k], a=1.0, h=False, s=None, x=False) for k in (0, 1)]
        rm = rec_m[i]; recule = []
        for k in (0, 1):
            if not fi[k]['r']: continue
            if r['k'] != 'stroke' and (r.get('vtx', [None, None])[k] is not None or (r.get('anch') or [None, None])[k] is not None):
                continue
            fi[k]['h'] = _horizontale(r, k, C)
            recule.append((k, _recul(r, k, fi[k], _largeur_bout(r, k)), _recul(rm, k, fi[k], _largeur_bout(rm, k))))
        # le demi-cercle tient dans le trait : sinon le recul est réduit d'une même part à toutes les graisses (une
        # proportion fixe, la plus petite des deux graisses extrêmes : le dessin reste linéaire en w) ; un segment droit
        # toujours trop court est absorbé, et le recul continue dans la courbe qui le suit (départ du e)
        if r['k'] in ('seg', 'taper') and len(recule) == 2:
            rap = []
            for j_ in (1, 2):
                X0, X1 = recule[0][j_][0], recule[1][j_][0]
                rap.append(dist(X0, X1)/max(recule[0][j_][2]+recule[1][j_][2], 1e-6))
            for k, *_ in recule: fi[k]['a'] = min(1.0, 0.85*min(rap))
        else:
            for k, (X_, d, b_g, L_g), (_, _, b_m, L_m) in recule:
                rap = (L_g/max(b_g, 1e-6), L_m/max(b_m, 1e-6))
                segs = r['sk'].segs if r['k'] == 'stroke' else None
                voisin = segs and len(segs) > 1 and X_ is not None and segs[1 if k == 0 else -2][0] == 'C'
                if voisin and max(rap) < 0.9: fi[k]['x'] = True
                else: fi[k]['a'] = min(1.0, 0.85*min(rap))
        fins.append(fi)
    # les bouts coupés posés au centre d'un bout rond (barre du E au coin du fût, panse du B, barre du e, bas du 2)
    _, centres = _geometrie(g, fins)
    for i, r in enumerate(rec):
        if fins[i] is None: continue
        for k in (0, 1):
            if fins[i][k]['r']: continue
            lb = _ligne_bout(r, k)
            if lb is None: continue
            e, o, _ = lb; d = unit(sub(e, o)); w = _largeur_bout(r, k)
            best = None
            for (j, kk), c in centres.items():
                if j == i or w > _largeur_bout(rec[j], kk)+1.0: continue
                ecart = abs(cross(d, sub(c, o))); loin = dist(c, e)
                if ecart < 1.5+0.06*w and loin < 1.2*w and dot(sub(c, o), d) > 1.0 and (best is None or loin < best[0]):
                    best = (loin, (j, kk))
            if best: fins[i][k]['s'] = best[1]
    return dict(fins=fins, dalles=_dalles(C, g, rec, formes, libres) if getattr(C, '_term', {}).get('egy') else [])


# ======================================================================== après la recette
def finir(C, gl):
    """Crochet de build.raw_master, après la recette : applique les décisions à ce master. Sans option : rien."""
    t = getattr(C, '_term', None)
    if not t: return gl
    dec = _decisions(C)
    for n, g in gl.items():
        if not getattr(g, '_rec', None) or n not in dec: continue
        d = dec[n]
        # l'étendue de la lettre telle que la base la trace (sans bouts ronds ni empattements) : check.py y place ses
        # colonnes de mesure des ouvertures (une dalle au pied ou un coin arrondi ne déplacent pas la bouche d'un a)
        xs = [p[0] for ln in g.lines for p in ln.corners]+[p[0] for c in g.curves for p in flat(c, 8)]
        if xs: g.corps_x = (min(xs), max(xs))
        if t['ronds']: _arrondir(g, d['fins'])
        if t['egy'] and d['dalles']:
            # les dalles sont des ornements (g.orn) : la structure se compare à la référence sans elles
            n_l, n_c = len(g.lines), len(g.curves)
            _poser_dalles(g, d['dalles'], t['ronds'])
            g.orn = list(getattr(g, 'orn', []))+[id(x) for x in g.lines[n_l:]+g.curves[n_c:]]
    return gl


def _remplacer_ligne(g, ln, contour, part, ends):
    """Un trait droit de la base (polygone soudé) devient un contour courbe."""
    g.lines = [x for x in g.lines if x is not ln]
    g.curves.append(contour); g.parts[part] = ('curve', [contour], ends)


def _arrondir(g, fins):
    C = g.C; rec = g._rec
    pen = C.W if g.case in ('uc', 'fig') else C.w
    geo, centres = _geometrie(g, fins)
    # les bouts libres, arrondis : check.py lit l'équilibre d'une ronde (6, 9) sans le demi-cercle au bout de son bras
    g.bouts_libres = [(c, _largeur_bout(rec[i], k)/2) for (i, k), c in centres.items() if fins[i][k]['r']]
    dernier_point = None
    for i, r in enumerate(rec):
        k_ = r['k']
        if k_ == 'dot':                                       # le point : l'empreinte de la pointe
            c, rp = r['rond']; ct = oval_contour(c, rp, KC)
            g.curves = [ct if x is r['c'] else x for x in g.curves]; g.parts[r['part']] = ('curve', [ct], [])
            dernier_point = c; continue
        if k_ == 'spot':
            c, rp = r['rond']; ct = oval_contour(c, rp, KC)
            _remplacer_ligne(g, r['ln'], ct, r['part'], []); dernier_point = c; continue
        if k_ == 'poly':                                      # la queue d'une virgule : un arc de la pointe
            if dernier_point is None: continue
            pts = r['ln'].corners; tip = mul(add(pts[0], pts[1]), 0.5)
            E = add(tip, mul(unit(sub(dernier_point, tip)), pen/2))
            ct, _ = _virgule(dernier_point, E, pen)
            _remplacer_ligne(g, r['ln'], ct, r['part'], []); continue
        if k_ == 'taper' and r.get('virgule'):               # son départ rond EST l'empreinte
            S, E = r['virgule']
            ct, _ = _virgule(S, E, pen)
            _remplacer_ligne(g, r['ln'], ct, r['part'], []); continue
        if i not in geo: continue
        G_ = geo[i]
        if k_ == 'taper':
            p0, p1 = G_['p']
            if G_['ronds'][0] and G_['ronds'][1]:
                _remplacer_ligne(g, r['ln'], _coque(p0, p1, r['w']/2, r['w1']/2), r['part'], [])
            else:
                ln = Line(p0, p1, r['w'], r['w1'], None if G_['ronds'][0] else G_['cuts'][0], None if G_['ronds'][1] else G_['cuts'][1])
                R0, R1, L1, L0 = ln.corners; body = [('L', R0, R1)]
                if G_['ronds'][1]: body += _cap(R1, L1, ln.d)
                body.append(('L', L1, L0))
                if G_['ronds'][0]: body += _cap(L0, R0, (-ln.d[0], -ln.d[1]))
                _remplacer_ligne(g, r['ln'], _contour(body), r['part'], [])
            continue
        if k_ == 'seg':
            ct, ln = _capsule(G_['p'][0], G_['p'][1], r['w'], G_['cuts'][0], G_['cuts'][1], G_['ronds'][0], G_['ronds'][1])
            R0, R1, L1, L0 = ln.corners
            hid = [e for k, e in (('0', (R0, L0)), ('1', (R1, L1))) if k in r['hide']]
            _remplacer_ligne(g, r['ln'], ct, r['part'], hid); continue
        if k_ == 'stroke':
            ct, st = _contour_courbe(r['sk'], G_['segs'], r['w'], G_['cuts'], G_['ronds'], G_.get('ws'), G_.get('meta'))
            vieux = r['cs']
            g.curves = [x for x in g.curves if not any(x is v for v in vieux)]+[ct]
            g.parts[r['part']] = ('curve', [ct], [st.ends[int(k)] for k in r['hide']])


# ======================================================================== empattements égyptiens
def _lettre(g):
    u = g.uni[0] if g.uni else None
    if u is None: return g.name in ('dotlessi', 'dotlessj')
    return unicodedata.category(chr(u))[0] == 'L' or unicodedata.category(chr(u)) == 'Nd'


def _bords(r, k, y):
    """x des deux bords du trait (ouest, est) à la hauteur y, près du bout k (espace final)."""
    if r['k'] == 'seg':
        ln = r['ln']; xs = [p[0]+(y-p[1])*d[0]/d[1] for p, d in (ln.rline, ln.lline)]
    else:
        st = r['st']; s1, s2 = (st.R[0], st.L[0]) if k == 0 else (st.R[-1], st.L[-1])
        xs = []
        for s in (s1, s2):
            p, d = s[1], sub(s[2], s[1]); xs.append(p[0]+(y-p[1])*d[0]/d[1])
    return min(xs), max(xs)


def _dalles(C, g, rec, formes, bouts):
    """Les empattements d'un glyphe, décidés sur le master de référence : [(trait, bout, repère, haut ?, côtés)].
    côtés = {'g': 'dehors' | 'dedans', 'd': ...}."""
    if not _lettre(g) or g.case not in ('lc', 'uc', 'fig'): return []
    P = C.P; reps = (0.0, C.X, C.CAP, C.ASC, C.DSC)
    cand = []
    for i, r in enumerate(rec):
        if r['k'] not in ('seg', 'stroke') or r.get('closed') or not bouts[i]: continue
        for k in (0, 1):
            if not bouts[i][k] or r.get('vtx', [None, None])[k] is not None: continue
            cut = r['cut'][k]
            if cut is None or abs(unit(cut[1])[1]) > 1e-3: continue          # coupé à l'horizontale…
            y = cut[0][1]
            if min(abs(y-v) for v in reps) > 1.0: continue                   # … sur un repère
            if r['k'] == 'stroke':
                sg = r['sk'].segs[0 if k == 0 else -1]
                if sg[0] != 'L': continue
            R_, L_, d = _bout(r, k)
            if abs(d[1]) < 0.5: continue                                     # un trait presque couché ne se pose pas
            fut = abs(cross(d, C.vdir)) < math.sin(math.radians(8.0))
            x0, x1 = min(R_[0], L_[0]), max(R_[0], L_[0])
            cand.append(dict(i=i, k=k, y=min(reps, key=lambda v: abs(y-v)), haut=d[1] > 0, fut=fut, x0=x0, x1=x1))
    # une pointe : deux bouts posés au même endroit du même repère (N, M, 1, 4) n'ont pas d'empattement
    pointe = set()
    for a in range(len(cand)):
        for b in range(a+1, len(cand)):
            A, B = cand[a], cand[b]
            if A['i'] != B['i'] and abs(A['y']-B['y']) < 1.0 and A['x0'] < B['x1']-1.0 and B['x0'] < A['x1']-1.0:
                pointe |= {a, b}
    w = C.W if g.case in ('uc', 'fig') else C.w
    ep = P.get('empattements_epaisseur', 0.85)*w
    ws = sorted(P['weights'].values())
    e_test = _debord(P, ws[0], g.case in ('uc', 'fig'))+0.35*w                # le plus long débord, plus du blanc
    out = []
    for a, cd in enumerate(cand):
        if a in pointe: continue
        r = rec[cd['i']]; k = cd['k']
        cotes = ['g'] if (g.case == 'lc' and cd['fut'] and cd['haut'] and cd['y'] > 1.0) else ['g', 'd']
        sens = -1.0 if cd['haut'] else 1.0                                   # vers l'intérieur de la lettre
        ym = cd['y']+sens*ep/2
        xw, xe = _bords(r, k, ym)
        autres = [f for j, f in enumerate(formes) if j != cd['i']]
        autres_pts = [p for j, f in enumerate(formes) if j != cd['i'] for poly in f for p in poly]
        cotes_ok = {}
        for c in cotes:
            s = -1.0 if c == 'g' else 1.0; xb = xw if c == 'g' else xe
            libre = True
            for ix in range(1, 8):
                for iy in range(0, 5):
                    q = (xb+s*e_test*ix/7.0, cd['y']+sens*(0.5+(ep+0.2*w)*iy/4.0))
                    if _dans(q, autres): libre = False; break
                if not libre: break
            if not libre: continue
            # dedans : la lettre continue de ce côté (une contre-forme est en face) ; dehors : rien au-delà
            loin = [p[0] for p in autres_pts]
            dedans = bool(loin) and ((min(loin) < xb-w) if c == 'g' else (max(loin) > xb+w))
            cotes_ok[c] = 'dedans' if dedans else 'dehors'
        # un congé n'a la place que dans un angle droit ou obtus : dans l'angle aigu d'une diagonale (le dedans du A, du
        # K, du Y), il tiendrait en quelques unités et ferait une dent (DENT) ou un trou minuscule (MORCEAUX)
        _, _, d_ = _bout(r, k); dedans_trait = unit(mul(d_, -1.0))
        conges = {c for c in cotes_ok if dedans_trait[0]*(-1.0 if c == 'g' else 1.0) < math.cos(math.radians(80.0))}
        if cotes_ok: out.append((cd['i'], k, cd['y'], cd['haut'], cotes_ok, conges))
    # deux empattements qui se font face dans la même lettre (k, x, A) gardent un blanc ; sinon le côté de chacun saute
    e_in = 0.7*_debord(P, C.w, g.case in ('uc', 'fig'))
    for a in range(len(out)):
        for b in range(len(out)):
            if a == b or abs(out[a][2]-out[b][2]) > 1.0: continue
            ia, ka, ya, ha, ca, _ = out[a]; ib, kb, yb, hb, cb, _ = out[b]
            if 'd' not in ca or 'g' not in cb: continue
            ym = ya+(-1.0 if ha else 1.0)*ep/2
            _, xea = _bords(rec[ia], ka, ym); xwb, _ = _bords(rec[ib], kb, ym)
            if xea < xwb and (xwb-e_in)-(xea+e_in) < 0.5*w:
                ca.pop('d', None); cb.pop('g', None)
    return [d for d in out if d[4]]


def _poser_dalles(g, dalles, ronds):
    C = g.C; P = C.P
    cap = g.case in ('uc', 'fig')
    for i, k, y, haut, cotes, conges in dalles:
        r = g._rec[i]; w = r['w']
        ep = P.get('empattements_epaisseur', 0.85)*w
        e_out = _debord(P, C.w, cap); e = {'dehors': e_out, 'dedans': 0.7*e_out}
        sens = -1.0 if haut else 1.0
        ym = y+sens*ep/2
        xw, xe = _bords(r, k, ym)
        xl = xw-e[cotes['g']] if 'g' in cotes else None
        xr = xe+e[cotes['d']] if 'd' in cotes else None
        # un côté sans empattement : la dalle s'arrête au ras du bord du trait (coupée le long de ce bord)
        if r['k'] == 'seg':
            bord_w, bord_e = sorted((r['ln'].rline, r['ln'].lline), key=lambda L_: L_[0][0]+(ym-L_[0][1])*L_[1][0]/L_[1][1])
        else:
            st = r['st']; s1, s2 = (st.R[0], st.L[0]) if k == 0 else (st.R[-1], st.L[-1])
            l1, l2 = (s1[1], unit(sub(s1[2], s1[1]))), (s2[1], unit(sub(s2[2], s2[1])))
            bord_w, bord_e = sorted((l1, l2), key=lambda L_: L_[0][0]+(ym-L_[0][1])*L_[1][0]/L_[1][1])
        a = (xl if xl is not None else xw, ym); b = (xr if xr is not None else xe, ym)
        cut_a = (a, C.vdir) if xl is not None else bord_w
        cut_b = (b, C.vdir) if xr is not None else bord_e
        if ronds:                                     # à la pointe ronde : le bout libre est un demi-cercle qui tient
            a_ = (a[0]+ep/2, ym) if xl is not None else a     # dans la longueur du débord
            b_ = (b[0]-ep/2, ym) if xr is not None else b
            ct, ln = _capsule(a_, b_, ep, cut_a, cut_b, xl is not None, xr is not None)
            g.curves.append(ct); g.parts.append(('curve', [ct], []))
        else:
            ln = Line(a, b, ep, None, cut_a, cut_b)
            g.lines.append(ln); g.parts.append(('poly', ln.corners, []))
        kc = P.get('empattements_conge', 0.0)
        if kc > 0:
            face = y+sens*ep                                                 # la face intérieure de l'empattement
            for c, bord in (('g', bord_w), ('d', bord_e)):
                if c not in cotes or c not in conges: continue
                Cc = line_x(bord[0], bord[1], (0.0, face), (1.0, 0.0))
                if Cc is None: continue
                us = (-1.0 if c == 'g' else 1.0, 0.0)                         # le long de la face, vers le bout
                # le congé tient dans ce qui reste de l'empattement SUR SA FACE : au pied d'une diagonale, la face est
                # plus loin du milieu de la dalle, le trait s'y est déjà écarté (Y, K, R : un crochet pendait au bout)
                bout = a if c == 'g' else b
                x_bout = bout[0]+(face-bout[1])*C.vdir[0]/C.vdir[1]
                cg = kc*max(0.0, (x_bout-Cc[0])*us[0])
                ub = unit(bord[1]); ub = ub if dot(ub, (0.0, sens)) > 0 else mul(ub, -1.0)   # le long du bord, vers l'intérieur
                A = add(Cc, mul(us, cg)); B_ = add(Cc, mul(ub, cg))
                # le congé RECOUVRE le fût et l'empattement de 2 u (bord à bord, un trou minuscule s'ouvrait entre deux
                # masters penchés : alerte MORCEAUX) ; son seul bord visible est la courbe de A à B
                dans_fut, dans_dalle = mul(us, -2.0), (0.0, -2.0*sens)
                Q0 = add(A, dans_dalle); Q1 = add(B_, dans_fut); Q2 = add(add(Cc, dans_fut), dans_dalle)
                courbe = ('C', A, add(A, mul(sub(Cc, A), KC)), add(B_, mul(sub(Cc, B_), KC)), B_)
                ct = _contour([('L', Q0, A), courbe, ('L', B_, Q1), ('L', Q1, Q2), ('L', Q2, Q0)])
                pts = flat(ct, 8)
                if sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1])) < 0:
                    ct = _contour([('L', Q0, Q2), ('L', Q2, Q1), ('L', Q1, B_), _rev(courbe), ('L', A, Q0)])
                g.curves.append(ct); g.parts.append(('curve', [ct], []))
