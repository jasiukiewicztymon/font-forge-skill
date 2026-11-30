"""opt_pochoir.py — l'option POCHOIR du moteur : des PONTS coupés dans les traits, pour que les contre-formes ne tombent pas.

Une OPTION, pas une base : elle se pose sur n'importe quel style dont les lettres sont faites de traits (sans, course,
course-titre, serif…), sans toucher aux recettes. Dans le style :

    "pochoir": true                                        les réglages par défaut
    "pochoir": {"largeur": [0.45, 22], "garder": {"degree": "la raison"}}

    largeur   le blanc d'un pont (la largeur du jour), en unités : a × trait + b (le trait de la lettre : celui des
              capitales pour une capitale ou un chiffre ; le plein pour une base à contraste). Il suit la graisse et reste
              un blanc franc au plus gras. Par défaut 0,45 × trait + 22.
    garder    (facultatif) {"glyphe": "la raison"} : des lettres qu'on laisse entières, exprès (FORME les attend alors
              comme sans pochoir).

    python3 opt_pochoir.py <style.json>                 les ponts, glyphe par glyphe : quel trait s'arrête devant lequel
    python3 opt_pochoir.py <style.json> --planche out_<nom>/pochoir.png
                                                        toute la famille en 400 et 700, et « POCHOIR CARGO 2048 »,
                                                        « pochoir débarqué », « SALOON »

Sans la clé "pochoir", ce module n'est jamais appelé : les contours sont ceux d'avant, au point près (empreinte.py).

LA RÈGLE — dans un pochoir, une règle unique place les ponts : ici, AVANT CHAQUE INTERSECTION DROITE (le pochoir
classique, celui de la police Stencil et des plaques de caisse : la photo de référence de la personne). Ses mots : « regarde
cette photo tu dois choisir une règle par exemple ici c'est avant toute intersections ». Deux règles passent AVANT elle,
données ensuite : « on ne coupe pas les courbes » et « un hashtag doit ressembler à un hashtag ».
  1. ON NE COUPE JAMAIS UNE COURBE. Aucun pont au milieu d'une courbe ni au bout d'une courbe ouverte : les bouts de
     C G S J 2 3 5 6 9 & restent à leur courbe. Un anneau tout en courbe (o O 0 Q °, les boucles du 8, les zéros de %)
     n'est pas coupé : sa contre-forme reste fermée. Seule exception : une PANSE qui arrive sur un fût ou le longe (b d p
     q B D P R, l'épaule du n h m) s'en sépare — le jour suit le fût, la courbe reste entière.
  2. UN PONT, SEULEMENT LÀ OÙ UN TRAIT S'ARRÊTE DEVANT UN TRAIT DROIT (un fût, une diagonale, une barre). L'un reste
     ENTIER (le trait continu), l'autre s'arrête juste avant de le toucher. Le trait continu : le PLEIN sur une base à
     contraste, puis le FÛT (droit et vertical) — ces deux-là l'emportent toujours, même quand c'est eux qui arrivent (le
     fût du T monte dans la barre) ; sinon, le trait qui ARRIVE s'arrête (la jambe du K) ; sinon (une pointe, un
     croisement), le plus vertical continue, puis la diagonale DESCENDANTE (de haut à gauche vers bas à droite). Dans un
     croisement, le trait qui s'arrête est coupé des deux côtés (son bout de l'autre côté, s'il est trop court, est ôté).
  3. LE JOUR LONGE LE BORD DU TRAIT CONTINU : la coupe est parallèle à ce bord (verticale le long d'un fût, oblique le
     long d'une diagonale), et sa largeur est constante (a × trait + b).
  4. AUCUN MORCEAU QUI NE TIENT À RIEN : après la coupe, pas de pièce d'encre ramassée plus petite qu'un point et demi.
     Un pont qui en laisserait une n'est pas posé (le trait reste attaché) : la barre du T et du t, l'x en gras, un trait
     trop court pour s'arrêter deux fois (il s'arrête devant le fût et reste attaché à l'autre : le 4, le #).
  5. LES SIGNES GARDENT LEUR FORME (# + × € = % @ & « » …) : UNE coupure au plus, d'un seul côté du croisement, ou aucune.
  Les empattements et les becs restent à leur trait ; les points, les virgules, les guillemets et les accents restent
  pleins. La commande liste, lettre par lettre, les ponts posés et ceux qui ne l'ont pas été (et pourquoi).

COMMENT. Chaque trait d'une lettre est retrouvé depuis ses contours (son axe, sa largeur). Sur un master de référence
(graisse moyenne, droit), on cherche où l'axe d'un trait entre dans l'encre d'un autre : ce sont les intersections. Pour
chacune, le pont est une BANDE qui longe le bord du trait continu (ancre : un point de ce bord), large du jour plus
l'épaisseur du trait continu (le bout caché du trait qui s'arrête y disparaît aussi) ; seul le trait qui s'arrête est
coupé, le long du bord de la bande. Sur chaque master, les ancres redonnent les bandes ; chaque coupe garde sa FENÊTRE de
segments (mêmes points à toutes les graisses : la police s'interpole) ; tout est vérifié sur les masters extrêmes (plus
maigre, plus gras, penché, mi-pente) avant d'être gardé.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import copy, json, math
from pen import bez, dbez, split, add, sub, mul, dot, cross, unit, dist, flat, poly_contour, weld_learn, weld_apply, weld_ok

DEFAUT = dict(largeur=(0.45, 22.0))
_DECISIONS = {}          # style (json) -> ({glyphe: [pont, ...]}, {glyphe: morceaux après les ponts}) : une fois par processus


class Echec(Exception):
    """Un pont ne se coupe pas proprement sur ce master (nombre de croisements impair, bout de trait dans le pont…)."""


# ----------------------------------------------------------------------------- réglages
def reglages(P):
    """Les réglages de l'option : {'a', 'b', 'garder', 'contraste'} ; None si le style n'a pas de pochoir."""
    v = P.get('pochoir')
    if not v: return None
    d = dict(DEFAUT)
    if isinstance(v, dict):
        inconnues = set(v)-{'largeur', 'garder'}
        if inconnues: raise ValueError(f"\"pochoir\" : réglage inconnu {', '.join(sorted(inconnues))} — réglages possibles : largeur, garder")
        d.update(v)
    a, b = d['largeur']
    return dict(a=float(a), b=float(b), garder=dict(d.get('garder', {})),
                contraste=bool(P.get('contrast') or P.get('recipes') == 'serif'))


def _ww(C, g): return C.W if g.case in ('uc', 'fig') else C.w


def largeur(P, C, g):
    """Le blanc d'un pont dans la lettre g, sur le master C : a × trait + b (trait des capitales pour capitales et chiffres)."""
    r = reglages(P)
    return r['a']*_ww(C, g)+r['b']


def formes(P, FORME):
    """La table FORME de check.py vue par un pochoir : plus AUCUNE contre-forme fermée (sinon elle tomberait du pochoir),
    et le nombre de morceaux que donnent les ponts (mesuré sur le master de référence ; MORCEAUX vérifie qu'il ne change
    pas d'une graisse à l'autre) — sauf pour les lettres que le style garde entières."""
    r = reglages(P)
    if not r: return FORME
    decider(P); meta = _DECISIONS[_cle(P)][1]
    return {n: (m, h) if n in r['garder'] or n not in meta else ({meta[n][0]}, {meta[n][1]}) for n, (m, h) in FORME.items()}


# ----------------------------------------------------------------------------- géométrie des contours
def _explicite(contour):
    """Contour (départ, [('l', p) | ('c', c1, c2, p)]) -> segments explicites [('L', p0, p1) | ('C', p0, c1, c2, p3)]."""
    start, items = contour; cur = start; out = []
    for it in items:
        if it[0] == 'l': out.append(('L', cur, it[1])); cur = it[1]
        else: out.append(('C', cur, it[1], it[2], it[3])); cur = it[3]
    if dist(cur, start) > 1e-7: out.append(('L', cur, start))
    return out


def _poly(corners):
    n = len(corners)
    return [('L', corners[i], corners[(i+1) % n]) for i in range(n)]


def _pt(s, t):
    return (s[1][0]+(s[2][0]-s[1][0])*t, s[1][1]+(s[2][1]-s[1][1])*t) if s[0] == 'L' else bez(s[1:], t)


def _der(s, t):
    d = sub(s[2], s[1]) if s[0] == 'L' else dbez(s[1:], t)
    if math.hypot(*d) < 1e-9: d = sub(s[-1], s[1])
    return d


def _sous(s, t0, t1):
    """Le morceau [t0, t1] d'un segment (toujours UN segment, même très court : la structure ne change pas)."""
    if s[0] == 'L': return ('L', _pt(s, t0), _pt(s, t1))
    Q = s[1:]
    if t1 < 1.0: Q = split(Q, t1)[0]
    if t0 > 0.0: Q = split(Q, t0/t1)[1] if t1 > 1e-12 else (Q[0],)*4
    return ('C',)+tuple(Q)


def _croisements(s, A, d, fin=False):
    """Paramètres t dans [0, 1[ (fin=True : [0, 1]) où le segment s traverse la droite (A, d) (d unitaire)."""
    h = lambda p: cross(d, sub(p, A))
    hi = 1.0+1e-9 if fin else 1.0
    if s[0] == 'L':
        h0, h1 = h(s[1]), h(s[2])
        if ((h0 > 0) == (h1 > 0) and h1 != 0) or h0 == h1: return []
        t = h0/(h0-h1)
        return [min(t, 1.0)] if 0.0 <= t < hi else []
    p0, p1, p2, p3 = (h(q) for q in s[1:])
    if max(p0, p1, p2, p3) < 0 or min(p0, p1, p2, p3) > 0: return []
    coef = [-p0+3*p1-3*p2+p3, 3*p0-6*p1+3*p2, -3*p0+3*p1, p0]
    import numpy as np
    out = []
    for r in np.roots(coef) if any(abs(c) > 1e-12 for c in coef[:3]) else []:
        if abs(r.imag) > 1e-6: continue
        t = float(r.real)
        if not -1e-6 <= t <= 1+1e-6: continue
        for _ in range(4):                                     # Newton : la racine exacte, pas celle de numpy à 1e-8 près
            u = 1-t; f = u**3*p0+3*u*u*t*p1+3*u*t*t*p2+t**3*p3
            df = 3*(u*u*(p1-p0)+2*u*t*(p2-p1)+t*t*(p3-p2))
            if abs(df) < 1e-12: break
            t = min(1.0, max(0.0, t-f/df))
        if 0.0 <= t < hi and all(abs(t-q) > 1e-7 for q in out): out.append(min(t, 1.0))
    return sorted(out)


def _aplat(contours, n=12):
    return [flat((cs[0][1], [('l', s[2]) if s[0] == 'L' else ('c', s[2], s[3], s[4]) for s in cs]), n) for cs in contours if cs]


def _enroulement(p, polys):
    wn = 0
    for pts in polys:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]+pts[:1]):
            if y0 <= p[1]:
                if y1 > p[1] and (x1-x0)*(p[1]-y0)-(p[0]-x0)*(y1-y0) > 0: wn += 1
            elif y1 <= p[1] and (x1-x0)*(p[1]-y0)-(p[0]-x0)*(y1-y0) < 0: wn -= 1
    return wn


def _aire(pts):
    return sum(pts[i][0]*pts[(i+1) % len(pts)][1]-pts[(i+1) % len(pts)][0]*pts[i][1] for i in range(len(pts)))/2


def _union(polys):
    """(morceaux, contre-formes fermées) d'un ensemble de contours qui se chevauchent (règle « non nul »)."""
    import pathops
    from fontTools.pens.recordingPen import RecordingPen
    path = pathops.Path()
    for pts in polys:
        if len(pts) < 3: continue
        path.moveTo(*pts[0])
        for p in pts[1:]: path.lineTo(*p)
        path.close()
    path.fillType = pathops.FillType.WINDING
    res = pathops.simplify(path, fix_winding=True)
    rec = RecordingPen(); res.draw(rec)
    conts, cur = [], []
    for op, args in rec.value:
        if op in ('moveTo', 'lineTo'): cur.append(args[0])
        elif op in ('closePath', 'endPath'):
            if len(cur) > 2: conts.append(cur)
            cur = []
    if not conts: return [], []
    sg = 1 if _aire(max(conts, key=lambda c: abs(_aire(c)))) > 0 else -1
    return [c for c in conts if _aire(c)*sg > 0], [c for c in conts if _aire(c)*sg < 0]


# ----------------------------------------------------------------------------- les traits d'une lettre
def _pieces(g):
    """Une entrée par pièce de g.parts : [genre, [contours explicites], bouts cachés]."""
    out = []
    for kind, shape, ends in g.parts:
        if kind == 'poly': cs = [_poly(shape if _aire(shape) > 0 else shape[::-1])]     # sens anti-horaire, comme build.py
        else: cs = [_explicite(c) for c in shape]
        out.append([kind, cs, list(ends)])
    return out


def _ancre(pieces, a):
    k, ci, j, t = a
    return _pt(pieces[k][1][ci][j], t)


def _rayon(pieces, A, d, s_min=1e-6):
    """Tous les croisements de la demi-droite (A, d) avec les contours des traits : [(s, (k, ci, j, t))] triés."""
    out = []
    for k, (_, cs, _) in enumerate(pieces):
        for ci, segs in enumerate(cs):
            for j, s in enumerate(segs):
                for t in _croisements(s, A, d):
                    sv = dot(sub(_pt(s, t), A), d)
                    if sv > s_min: out.append((sv, (k, ci, j, t)))
    return sorted(out)


# ----------------------------------------------------------------------------- la bande d'un pont
def _bande(T, U, gap, nv=None, m0=0.0, m1=0.0):
    """La bande d'un pont : son axe passe par U et suit nv (par défaut T -> U) ; ses deux bords sont parallèles à l'axe, à
    ±gap/2. T ne donne que sa longueur. m0 / m1 : de combien la bande dépasse à ses deux bouts (pour reconnaître les
    morceaux de trait qui sont dans le pont)."""
    nv = unit(sub(U, T)) if nv is None else nv; tv = (-nv[1], nv[0])
    L = dot(sub(U, T), nv); T = sub(U, mul(nv, L))
    return dict(T=T, nv=nv, tv=tv, L=L, gap=gap, m0=m0, m1=m1, bords=[(add(T, mul(tv, sg*gap/2)), nv) for sg in (-1, 1)])


def _tangente(pieces, a):
    k, ci, j, t = a
    return unit(_der(pieces[k][1][ci][j], t))


def _marge(ww): return 0.25*ww+8.0


def _bande_du_pont(pieces, p, gap, ww, pente=0.0):
    """La bande d'un pont sur un master : elle LONGE le bord du trait continu (son ancre p['appui'] est un
    point de ce bord, sa direction la tangente du bord en ce point) ; elle va de ce bord, côté du trait qui s'arrête, à un
    jour de distance (le blanc visible), et s'enfonce dans le trait continu de p['prof'] traits (le bout caché du trait
    qui s'arrête y disparaît ; dans un croisement, elle ressort d'un jour de l'autre côté). Sa longueur couvre le trait qui
    s'arrête (p['v0'] à p['v1'], le long du bord, depuis l'ancre).
    """
    g = gap*p.get('f', 1.0); m = _marge(ww)
    A = _ancre(pieces, p['appui']); dA = _tangente(pieces, p['appui'])
    tv = (-dA[1]*p['cote'], dA[0]*p['cote'])                   # vers le trait qui s'arrête
    lo, hi = -p['prof']*ww, g; v0, v1 = p['v0'], p['v1']
    if p.get('avale'):                                         # le bout de l'autre côté, ôté jusqu'au bout, à chaque master
        ds = [-dot(sub(q, A), tv) for poly in _aplat(pieces[p['arrete']][1], 16) for q in poly
              if v0-m <= dot(sub(q, A), dA) <= v1+m]
        lo = min(lo, -max(ds, default=0.0)-1.0)
    C0 = add(A, mul(tv, (lo+hi)/2))
    return _bande(add(C0, mul(dA, v0)), add(C0, mul(dA, v1)), hi-lo, dA, m, m)


def _dans(B, p, marge=None):
    """Le point p est-il dans la bande B ? (marge=0 : dans le pont lui-même, sans ses dépassements)"""
    q = sub(p, B['T']); u, v = dot(q, B['tv']), dot(q, B['nv'])
    m0, m1 = (B['m0'], B['m1']) if marge is None else (marge, marge)
    return abs(u) < B['gap']/2 and -m0 <= v <= B['L']+m1


# ----------------------------------------------------------------------------- couper un trait le long d'une bande
def _degen(s, p):
    """Un segment réduit à un point (même genre que s) : il garde sa place dans le contour quand la coupe a glissé au
    segment voisin, pour que la lettre ait les mêmes points à toutes les graisses."""
    return ('L', p, p) if s[0] == 'L' else ('C', p, p, p, p)


def _trouver(segs, j0, nw, A, d, u_ref, deborder=False):
    """Le croisement du bord (A, d) avec le contour, cherché dans sa FENÊTRE (nw segments à partir du n° j0), le plus près
    de la position de référence u_ref (rang dans la fenêtre + paramètre). Rend (rang, t) ou None."""
    best = None
    for r in range(nw):
        for t in _croisements(segs[(j0+r) % len(segs)], A, d, fin=True):
            if best is None or abs(r+t-u_ref) < abs(best[0]+best[1]-u_ref): best = (r, t)
    if best is None and deborder:                      # un peu hors de la fenêtre (entre deux masters de test) : le premier ou
        for r, lo, hi in ((0, -DEBORD, 0.0), (nw-1, 1.0, 1.0+DEBORD)):   # le dernier segment, prolongé d'un rien
            s = segs[(j0+r) % len(segs)]; h = lambda q: cross(d, sub(q, A))
            if s[0] == 'L':
                h0, h1 = h(s[1]), h(s[2]); ts = [h0/(h0-h1)] if abs(h0-h1) > 1e-12 else []
            else:
                import numpy as np
                p0, p1, p2, p3 = (h(q) for q in s[1:])
                ts = [float(x.real) for x in np.roots([-p0+3*p1-3*p2+p3, 3*p0-6*p1+3*p2, -3*p0+3*p1, p0]) if abs(x.imag) < 1e-6]
            for t in ts:
                if lo <= t <= hi and (best is None or abs(r+t-u_ref) < abs(best[0]+best[1]-u_ref)): best = (r, t)
    return best


DEBORD = 0.15           # de combien une coupe peut sortir de sa fenêtre entre deux masters de test (en paramètre de segment)


def _morceaux(segs, j0, nw, ua, ub):
    """Le contour de la position ua à ub dans une fenêtre de nw segments (position = rang du segment + paramètre), en nw
    cubiques de même longueur de paramètre, posées sur le contour : extrémités sur le tracé, tangentes du tracé, poignées
    d'un tiers de la corde (jamais au-delà du croisement des tangentes). Quand la coupe glisse d'un segment au suivant (d'une graisse à l'autre), ces morceaux
    glissent avec elle sans à-coup : la police interpolée reste le dessin (contrôle FIDÉLITÉ)."""
    n = len(segs)

    def ev(u):
        r = min(int(u), nw-1); seg = segs[(j0+r) % n]
        return _pt(seg, u-r), unit(_der(seg, u-r))
    us = [ua+(ub-ua)*i/nw for i in range(nw+1)]
    out = []
    for a, b in zip(us, us[1:]):
        (Pa, Ta), (Pb, Tb) = ev(a), ev(b); la = lb = L = dist(Pa, Pb)/3
        den = cross(Ta, Tb); ch = sub(Pb, Pa)                   # une poignée ne dépasse pas le croisement des tangentes
        if abs(den) > 1e-6:                                     # (comme pen._handles : sinon le bord fait une pointe)
            xa, xb = cross(ch, Tb)/den, cross(Ta, ch)/den
            if xa > 0 and xb > 0: la, lb = min(L, xa), min(L, xb)
        out.append(('C', Pa, add(Pa, mul(Ta, la)), sub(Pb, mul(Tb, lb)), Pb))
    return out


def _couper_trait(contours, X, bandes):
    """Coupe les contours d'UN trait par une ou plusieurs bandes. X = les croisements de ses bords avec ceux des bandes :
    dict(ci, j0, nw, r, t, p, cle, s) — contour, fenêtre (n° du premier segment, nombre de segments), rang du segment
    traversé dans la fenêtre, paramètre, point, (bande, bord), position le long du bord. Les arcs hors des bandes sont
    gardés ; deux bouts voisins sur un même bord sont reliés par une coupe droite le long de ce bord.
    LA STRUCTURE NE DÉPEND PAS DE L'ENDROIT EXACT DE LA COUPE : un arc qui part d'un croisement prend toujours autant de
    morceaux que sa fenêtre a de segments — recoupés en cubiques posées sur le tracé quand le bord est lisse (_morceaux),
    sinon les segments eux-mêmes, réduits à un point avant la coupe — et un arc qui y arrive aussi."""
    dedans = lambda p: any(_dans(B, p) for B in bandes)
    arcs, gardes = [], []
    for ci, segs in enumerate(contours):
        n = len(segs)
        ids = sorted((i for i, x in enumerate(X) if x['ci'] == ci), key=lambda i: ((X[i]['j0']+X[i]['r']) % n, X[i]['t']))
        if not ids:
            if any(dedans(_pt(s, 0.5)) for s in segs): raise Echec('un contour entier est dans le pont')
            gardes.append(segs); continue
        for a_, b_ in zip(ids, ids[1:]+ids[:1]):
            A_, B_ = X[a_], X[b_]
            ja, jb = (A_['j0']+A_['r']) % n, (B_['j0']+B_['r']) % n
            if ja == jb and B_['t'] > A_['t']: m = _sous(segs[ja], A_['t'], B_['t'])       # un point du VRAI arc, pour
            elif ja == jb: m = segs[(ja+n//2) % n]                                             # savoir s'il est dans la bande
            else:
                k = (jb-ja) % n
                m = segs[(ja+k//2) % n] if k >= 2 else _sous(segs[jb], 0.0, B_['t'])
            if dedans(_pt(m, 0.5)): continue
            d_ = (B_['j0']-A_['j0']) % n
            if d_ == 0 and len(ids) > 1 and (A_['r'], A_['t']) < (B_['r'], B_['t']):
                # deux coupes dans la même fenêtre (un trait coupé à ses deux bouts sur le même segment : la barre du H) :
                # l'arc gardé entre elles, toujours en autant de morceaux que la fenêtre a de segments
                if A_['nw'] != B_['nw']: raise Echec('deux coupes dans des fenêtres qui se recouvrent')
                nw, j0a = A_['nw'], A_['j0']; sg = lambda j: segs[j % n]
                if nw > 1 and A_['lisse'] and B_['lisse']: arc = _morceaux(segs, j0a, nw, A_['r']+A_['t'], B_['r']+B_['t'])
                else:
                    arc = []
                    for i in range(nw):
                        if i < A_['r']: arc.append(_degen(sg(j0a+i), A_['p']))
                        elif i == A_['r'] == B_['r']: arc.append(_sous(sg(j0a+i), A_['t'], B_['t']))
                        elif i == A_['r']: arc.append(_sous(sg(j0a+i), A_['t'], 1.0))
                        elif i < B_['r']: arc.append(sg(j0a+i))
                        elif i == B_['r']: arc.append(_sous(sg(j0a+i), 0.0, B_['t']))
                        else: arc.append(_degen(sg(j0a+i), B_['p']))
                arcs.append((a_, b_, arc)); continue
            if d_ == 0: d_ = n
            mil = d_-A_['nw']
            if mil < 0: raise Echec('fenêtres de coupe qui se recouvrent')
            j0a, j0b = A_['j0'], B_['j0']
            sg = lambda j: segs[j % n]
            # départ : la fenêtre du croisement A, de la coupe à la fin de la fenêtre ; arrivée : la fenêtre de B, du début
            # à la coupe. Toujours autant de morceaux que la fenêtre a de segments.
            if A_['nw'] == 1: arc = [_sous(sg(j0a), A_['t'], 1.0)]
            elif A_['lisse']: arc = _morceaux(segs, j0a, A_['nw'], A_['r']+A_['t'], A_['nw'])
            else:
                arc = [_degen(sg(j0a+i), A_['p']) for i in range(A_['r'])]+[_sous(sg(j0a+A_['r']), A_['t'], 1.0)]
                arc += [sg(j0a+i) for i in range(A_['r']+1, A_['nw'])]
            arc += [sg(j0a+A_['nw']+i) for i in range(mil)]
            if B_['nw'] == 1: arc.append(_sous(sg(j0b), 0.0, B_['t']))
            elif B_['lisse']: arc += _morceaux(segs, j0b, B_['nw'], 0.0, B_['r']+B_['t'])
            else:
                arc += [sg(j0b+i) for i in range(B_['r'])]+[_sous(sg(j0b+B_['r']), 0.0, B_['t'])]
                arc += [_degen(sg(j0b+i), B_['p']) for i in range(B_['r']+1, B_['nw'])]
            arcs.append((a_, b_, arc))
    paire = {}
    for cle in sorted({x['cle'] for x in X}):                   # sur chaque bord, les croisements vont par deux : la coupe
        ids = sorted((i for i, x in enumerate(X) if x['cle'] == cle), key=lambda i: X[i]['s'])
        if len(ids) % 2: raise Echec('nombre impair de croisements sur un bord du pont')
        for u, v in zip(ids[::2], ids[1::2]): paire[u] = v; paire[v] = u
    part = {a_: (a_, b_, arc) for a_, b_, arc in arcs}
    vus = set(); out = []
    for a0, _, _ in arcs:
        if a0 in vus: continue
        segs = []; a_ = a0
        for _ in range(len(arcs)+1):
            if a_ not in part: raise Echec('coupe sans suite (un bout de trait finit dans le pont)')
            vus.add(a_); _, b_, arc = part[a_]
            segs += arc; nxt = paire.get(b_)
            if nxt is None: raise Echec('croisement sans partenaire')
            segs.append(('L', X[b_]['p'], X[nxt]['p']))
            a_ = nxt
            if a_ == a0: break
        else: raise Echec('coupe qui ne se referme pas')
        out.append(segs)
    return gardes+out


def _appliquer_ponts(pieces, ponts, gap, ww, mesure=None, pente=0.0, deborder=False):
    """Coupe les pièces (en place) par tous les ponts d'une lettre. Les ancres sont lues sur les contours d'origine ; chaque
    trait est coupé une seule fois, par toutes ses bandes ensemble. Rend les traits touchés ; Echec si un pont ne se coupe
    pas proprement. mesure (dict) reçoit 'rasant' : le plus petit sinus de l'angle entre un bord du pont et le bord du
    trait qu'il coupe (une coupe RASANTE glisse beaucoup d'une graisse à l'autre : la police ne s'interpole plus)."""
    bandes = [_bande_du_pont(pieces, p, gap, ww, pente) for p in ponts]
    par_trait = {}
    for bi, (p, B) in enumerate(zip(ponts, bandes)):
        for k, lst in p['traits'].items():
            for c in lst:
                segs = pieces[k][1][c['ci']]; A, d = B['bords'][c['bord']]
                f = _trouver(segs, c['j0'], c['nw'], A, d, c['u'], deborder)
                if f is None: raise Echec('la coupe sort de sa fenêtre')
                sq = segs[(c['j0']+f[0]) % len(segs)]; q = _pt(sq, f[1])
                if mesure is not None: mesure['rasant'] = min(mesure.get('rasant', 1.0), abs(cross(unit(_der(sq, f[1])), d)))
                par_trait.setdefault(k, []).append(dict(ci=c['ci'], j0=c['j0'], nw=c['nw'], lisse=c.get('lisse', False), r=f[0], t=f[1], p=q, cle=(bi, c['bord']),
                                                        s=dot(sub(q, A), d)))
    # un trait n'est coupé que par SES bandes (la bande d'un pont d'intersection passe aussi dans le trait continu, qu'elle
    # ne touche pas)
    siennes = {k: [B for p, B in zip(ponts, bandes) if k in p['traits']] for k in par_trait}
    nouv = {k: _couper_trait(pieces[k][1], X, siennes[k]) for k, X in par_trait.items()}
    for k, cs in nouv.items(): pieces[k][1] = cs
    # les bouts cachés que la coupe découvre (le haut du fût du T, du Y : le trait qui les cachait s'arrête avant) ne sont
    # plus cachés ; ce sont des bouts visibles, voulus (BOUT CACHÉ ne les cherche plus dans l'encre)
    for pc in pieces: pc[2] = [e for e in pc[2] if not any(_dans(B, mul(add(e[0], e[1]), 0.5), 0.0) for B in bandes)]
    return set(nouv)


def _recomposer(g, pieces, touches):
    """Remet les pièces coupées dans la lettre : g.parts, g.lines (polygones soudés par build.py), g.curves."""
    if not touches: return
    parts, lines, curves = [], [], []
    old_lines = {id(ln.corners): ln for ln in g.lines}
    for k, ((kind, shape, ends), (_, cs, ends2)) in enumerate(zip(g.parts, pieces)):
        if k not in touches:
            parts.append((kind, shape, ends2))                 # ses bouts cachés, moins ceux que la coupe a découverts
            if kind == 'poly': lines.append(old_lines[id(shape)])
            else: curves += list(shape)
            continue
        if kind == 'poly':
            for segs in cs:
                m = _Morceau([s[1] for s in segs])
                lines.append(m); parts.append(('poly', m.corners, [e for e in ends2 if _sur(e, m.corners)]))
        else:
            new = [(segs[0][1], [('l', s[2]) if s[0] == 'L' else ('c', s[2], s[3], s[4]) for s in segs]) for segs in cs]
            curves += new; parts.append(('curve', new, ends2))
    g.parts[:] = parts; g.lines[:] = lines; g.curves[:] = curves


def _sur(e, corners):
    """Le bout caché e appartient-il à ce morceau de trait droit ? (ses deux coins sont des coins du morceau)"""
    return all(min(dist(q, c) for c in corners) < 1e-6 for q in e)


class _Morceau:
    """Un morceau de trait droit après la coupe d'un pont : un polygone (build.py le soude avec les autres traits droits)."""
    def __init__(self, corners): self.corners = corners


# ----------------------------------------------------------------------------- décider les ponts (une fois par style)
def _cle(P): return json.dumps(P, sort_keys=True, default=str)


def _masters_de_test(P):
    """(contexte, glyphes) sans pochoir : la référence (graisse moyenne, droite), puis les extrêmes, droits, penchés et à
    mi-pente (là où check.py mesure la FIDÉLITÉ entre deux masters de pente)."""
    import importlib
    R = importlib.import_module(P.get('recipes', 'glyphs'))
    ws = sorted(P['weights'].values()); sm = float(P.get('slant_max', 0))
    pts = [((ws[0]+ws[-1])/2, 0.0), (ws[0], 0.0), (ws[-1], 0.0)]+([(ws[0], sm), (ws[-1], sm), (ws[0], sm/2), (ws[-1], sm/2)] if sm else [])
    pts.append(((ws[0]+ws[-1])/2+3.7, sm/2+0.7 if sm else 0.0))      # en dernier : celui où build.py apprend ses soudures
    out = []
    for w, s in pts:
        C = R.Ctx(P, w, s); out.append((C, R.build_glyphs(C)))
    return out


REDUIT = (1.0, 0.8, 0.65, 0.5)          # un pont se rétrécit (facteur fixe pour la lettre) quand il ne tient pas en pleine largeur
FENETRE = 3             # une coupe peut glisser sur trois segments voisins d'une graisse à l'autre (sa fenêtre)
RASANT = 0.30           # un bord de pont coupe un trait sous au moins 17° (sinus 0,30)
PAS = 8                 # échantillons de l'axe d'un trait par segment
# les points, virgules, apostrophes et guillemets restent PLEINS (un point est un bout de trait sans longueur)
PLEINS = set('period comma colon semicolon exclam question periodcentered quotesingle quotedbl quoteleft quoteright '
             'quotedblleft quotedblright guillemotleft guillemotright'.split())


# ---- l'axe d'un trait, retrouvé depuis ses contours
def _axe(piece):
    """L'axe d'un trait : dict(n, ferme, f) où f(u) -> (point, tangente, demi-largeur), u de 0 à n ; None pour ce qui
    n'est pas un trait (un point, une goutte, un polygone libre). Un trait droit est un quadrilatère ; un trait courbe
    ouvert est un contour « bord droit, bout, bord gauche à l'envers, bout » ; un anneau, deux contours (dehors, dedans)."""
    kind, cs, _ = piece
    if kind == 'poly':
        c = [s[1] for s in cs[0]]
        if len(c) != 4: return None
        if dist(c[0], c[1]) < dist(c[1], c[2]): c = c[1:]+c[:1]           # c0 -> c1 : un des longs côtés
        a0, a1 = mul(add(c[0], c[3]), 0.5), mul(add(c[1], c[2]), 0.5); hw = 0.5*dist(c[0], c[3]); T = unit(sub(a1, a0))
        return dict(n=1, ferme=False, droit=True, f=lambda u: (add(a0, mul(sub(a1, a0), u)), T, hw))
    if len(cs) == 1:
        segs = cs[0]; N = len(segs); n = (N-2)//2
        if N % 2 or n < 1 or segs[n][0] != 'L' or segs[N-1][0] != 'L': return None
        if any(segs[i][0] != segs[N-2-i][0] for i in range(n)): return None
        R, L = segs[:n], [segs[N-2-i] for i in range(n)]
    elif len(cs) == 2 and len(cs[0]) == len(cs[1]):
        n = len(cs[0]); R, L = cs[0], [cs[1][n-1-i] for i in range(n)]
        if any(R[i][0] != L[i][0] for i in range(n)): return None
    else: return None

    def f(u):
        i = min(int(u), n-1) if u < n else n-1; t = u-i
        r, l = _pt(R[i], t), _pt(L[i], 1.0-t)
        T = unit(sub(_der(R[i], t), _der(L[i], 1.0-t)))
        return mul(add(r, l), 0.5), T, 0.5*dist(r, l)
    return dict(n=n, ferme=len(cs) == 2, droit=False, f=f, R=R)


def _droit_en(ax, u):
    """L'axe est-il droit autour de u ? (un trait droit, ou un segment droit d'un trait courbe : le fût du a, du d…)"""
    if ax['droit']: return True
    i = min(int(u), ax['n']-1)
    return ax['R'][i][0] == 'L'


def _rangs(ax, u, contraste):
    """Ce qui fait d'un trait le trait CONTINU d'une intersection : (plein, fût, verticalité, descendante)."""
    P, T, hw = ax['f'](u)
    v = abs(T[1]); fut = _droit_en(ax, u) and v > 0.97
    return dict(ep=2*hw, fut=fut, v=v, desc=T[0]*T[1] < -0.05)


def _principal(ra, rk, contraste, fort=False):
    """True si le trait a est le trait continu face à k : le plein (base à contraste), puis le fût, puis le plus vertical,
    puis la diagonale descendante ; à égalité, None (on prend alors le premier dessiné). fort : seulement le plein et le
    fût (ce qui l'emporte même sur un trait qui arrive)."""
    if contraste and abs(ra['ep']-rk['ep']) > 0.15*max(ra['ep'], rk['ep']): return ra['ep'] > rk['ep']
    if ra['fut'] != rk['fut']: return ra['fut']
    if fort: return None
    if abs(ra['v']-rk['v']) > 0.1: return ra['v'] > rk['v']
    if ra['desc'] != rk['desc']: return ra['desc']
    return None


def _passages(ax, poly_k):
    """Les passages de l'axe d'un trait dans l'encre d'un autre : [(u_premier, u_dernier, bout)], bout = le passage
    contient un bout du trait (il y ARRIVE)."""
    n = ax['n']; hw = ax['f'](n/2)[2]                # un échantillon au moins tous les quarts de trait
    N = max(n*PAS, int(_longueur(ax, 0.0, n, 4*n)/max(2.0, hw/2)))
    us = [n*i/N for i in range(N+(0 if ax['ferme'] else 1))]
    if not ax['ferme']: us[0], us[-1] = 1e-3, n-1e-3      # un bout posé SUR le bord d'un autre trait y entre
    dans = [_enroulement(ax['f'](u)[0], poly_k) != 0 for u in us]
    if not any(dans): return []
    runs = []; i = 0; m = len(us)
    while i < m:
        if dans[i]:
            j = i
            while j+1 < m and dans[j+1]: j += 1
            runs.append([i, j]); i = j+1
        else: i += 1
    if ax['ferme'] and len(runs) > 1 and runs[0][0] == 0 and runs[-1][1] == m-1:   # un anneau : le passage fait le tour
        runs[0][0] = runs[-1][0]-m; runs.pop()
    if not ax['ferme']: us[0], us[-1] = 0.0, float(n)
    return [(us[a % m] if a >= 0 else us[a]-n, us[b], not ax['ferme'] and (a == 0 or b == m-1)) for a, b in runs]


def _frontiere(ax, u_out, u_in, poly_k):
    """Le point où l'axe entre dans l'encre de l'autre trait, entre u_out (dehors) et u_in (dedans), par dichotomie."""
    n = ax['n']; g = lambda u: ax['f'](u % n if ax['ferme'] else min(max(u, 0.0), n))[0]
    for _ in range(30):
        m = (u_out+u_in)/2
        if _enroulement(g(m), poly_k): u_in = m
        else: u_out = m
    return (u_out+u_in)/2, g((u_out+u_in)/2)


def _intersections(pieces, axes, contraste, ornements):
    """Les intersections d'une lettre : [(s, p, genre, passage)] — s s'arrête devant p, genre 'arrive' (s y arrive : on
    coupe d'un côté) ou 'croise' (s traverse p ou le longe : on coupe des deux côtés)."""
    K = len(pieces); polys = [_aplat(cs, 16) for _, cs, _ in pieces]
    pas_ = {}
    for a in range(K):
        if axes[a] is None or a in ornements: continue
        for k in range(K):
            if k == a or k in ornements: continue
            for run in _passages(axes[a], polys[k]): pas_.setdefault((a, k), []).append(run)
    out = []; vus = set()
    for (a, k), runs in sorted(pas_.items()):
        for run in runs:
            if ((a, k), run) in vus: continue
            vus.add(((a, k), run))
            ua = (run[0]+run[1])/2; Pa = axes[a]['f'](ua % axes[a]['n'] if axes[a]['ferme'] else ua)[0]
            # le passage de k dans a au même endroit (s'il existe)
            rk = None
            for r2 in pas_.get((k, a), []):
                uk = (r2[0]+r2[1])/2; Pk = axes[k]['f'](uk % axes[k]['n'] if axes[k]['ferme'] else uk)[0]
                if dist(Pa, Pk) < 2.5*(axes[a]['f'](ua % axes[a]['n'] if axes[a]['ferme'] else ua)[2]+axes[k]['f'](uk % axes[k]['n'] if axes[k]['ferme'] else uk)[2])+4:
                    rk = r2; vus.add(((k, a), r2)); break
            courbe_a = not _droit_en(axes[a], min(max(ua % axes[a]['n'] if axes[a]['ferme'] else ua, 0), axes[a]['n']-1e-9))
            courbe_k = axes[k] is None or (rk is not None and not _droit_en(axes[k], min(max((rk[0]+rk[1])/2 % axes[k]['n'] if axes[k]['ferme'] else (rk[0]+rk[1])/2, 0), axes[k]['n']-1e-9)))
            if courbe_a and courbe_k and axes[k] is not None: continue      # deux courbes qui se touchent : pas de pont
            fin_a, fin_k = run[2], (rk[2] if rk else False)
            # le trait CONTINU : le plein, puis le fût l'emportent toujours, même quand c'est eux qui arrivent (le fût du T
            # monte jusque dans la barre : la barre s'arrête des deux côtés) ; sinon le trait qui arrive s'arrête ; sinon le
            # plus vertical, puis la descendante continuent ; à égalité, le premier dessiné
            pr = fort = None
            if axes[k] is not None and rk is not None:
                u_k = (rk[0]+rk[1])/2
                ra_ = _rangs(axes[a], min(max(run[0], 0), axes[a]['n']-1e-9) if not axes[a]['ferme'] else run[0] % axes[a]['n'], contraste)
                rk_ = _rangs(axes[k], min(max(u_k, 0), axes[k]['n']-1e-9) if not axes[k]['ferme'] else u_k % axes[k]['n'], contraste)
                pr, fort = _principal(ra_, rk_, contraste), _principal(ra_, rk_, contraste, True)
            if fort is not None: s = k if fort else a
            elif fin_a and not fin_k: s = a
            elif fin_k and not fin_a: s = k
            elif pr is not None: s = k if pr else a
            elif axes[k] is None: s = a
            else: s = k if a > k else a
            if s == a: cand = (a, k, 'arrive' if fin_a else 'croise', run)
            elif rk is not None: cand = (k, a, 'arrive' if fin_k else 'croise', rk)
            else: continue
            if _coupable(axes, *cand, run if s == a else rk, rk if s == a else run, contraste): out.append(cand)
    # les ponts devant les traits les plus continus d'abord (le fût, puis le plus vertical) : quand un trait ne peut pas
    # s'arrêter deux fois (le bout qui resterait serait trop court), il s'arrête devant le fût et reste attaché à l'autre
    def rang(i):
        s, p, _, run = i; ax = axes[p]
        if ax is None: return (1, 0.0)
        Ps = axes[s]['f'](min(max((run[0]+run[1])/2, 0.0), axes[s]['n']-1e-9) if not axes[s]['ferme'] else ((run[0]+run[1])/2) % axes[s]['n'])[0]
        u = min(((dist(ax['f'](ax['n']*j/64)[0], Ps), ax['n']*j/64) for j in range(65 if not ax['ferme'] else 64)))[1]
        ra = _rangs(ax, min(u, ax['n']-1e-9), contraste)
        return (-ra['ep'] if contraste else 0.0, 0 if ra['fut'] else 1, -ra['v'])
    return sorted(out, key=rang)


def _u_en(ax, run):
    u = (run[0]+run[1])/2
    return u % ax['n'] if ax['ferme'] else min(max(u, 0.0), ax['n']-1e-9)


def _coupable(axes, s, p, genre, _run, run_s, run_p, contraste):
    """ON NE COUPE JAMAIS UNE COURBE. Un pont ne se pose qu'où un trait s'arrête devant un trait DROIT (un fût, une
    diagonale, une barre) ; le trait qui s'arrête est droit lui aussi, ou bien c'est une PANSE qui arrive sur un fût (b d p
    q B D P R, l'épaule du n) ou le longe : le jour suit alors le fût et la courbe reste entière. Deux courbes qui se
    touchent, une barre qui arrive sur une courbe (le e), une courbe qui en traverse une autre ou traverse un trait (le $,
    le €) : pas de pont."""
    ax_s, ax_p = axes[s], axes[p]
    if ax_s is None or ax_p is None: return False
    u_s = _u_en(ax_s, run_s)
    if run_p is not None: u_p = _u_en(ax_p, run_p)
    else:                                                   # l'axe de p ne passe pas dans s : son point le plus proche
        Ps = ax_s['f'](u_s)[0]; N = 64*ax_p['n']
        u_p = min((dist(ax_p['f'](ax_p['n']*j/N)[0], Ps), ax_p['n']*j/N) for j in range(N+1))[1]
        u_p = min(u_p, ax_p['n']-1e-9)
    if not _droit_en(ax_p, u_p): return False
    if _droit_en(ax_s, u_s): return True
    if not _rangs(ax_p, u_p, contraste)['fut']: return False
    if genre == 'arrive': return True
    return abs(cross(ax_s['f'](u_s)[1], ax_p['f'](u_p)[1])) < 0.5          # une panse qui longe le fût (sous 30°)


def _epaisseur(pieces, k, P0, d):
    """L'épaisseur du trait k depuis le point P0 de son bord, dans la direction d (vers l'intérieur)."""
    polys = _aplat(pieces[k][1], 16)
    hits = [s for s, _ in _rayon([pieces[k]], add(P0, mul(d, -0.5)), d, 0.5)]
    for s in hits:
        if _enroulement(add(P0, mul(d, s+0.1)), polys) == 0: return s
    return hits[-1] if hits else 0.0


def _longueur(ax, u0, u1, n=12):
    return sum(dist(ax['f'](u0+(u1-u0)*i/n)[0], ax['f'](u0+(u1-u0)*(i+1)/n)[0]) for i in range(n))


def _viser_jonction(pieces, axes, s, p, genre, run, gap, ww, avale=False, un_cote=False):
    """Le pont d'une intersection : la bande qui longe le bord du trait continu p, côté du trait s qui s'arrête. None si
    l'axe de s ne trouve pas le bord de p. Quand s TRAVERSE p (genre 'croise'), on garde son plus long côté : la bande
    s'appuie de ce côté-là, et l'autre côté est coupé à un jour de p ou, avec avale=True (un bout trop court pour tenir
    à toutes les graisses), ôté tout entier."""
    ax = axes[s]; n = ax['n']; polys_p = _aplat(pieces[p][1], 16)
    u0, u1, fin = run
    ev = lambda u: ax['f'](u % n if ax['ferme'] else min(max(u, 0.0), n))
    if ax['ferme']: u_out, u_in = u0-1.0/PAS, u0
    elif genre == 'croise' and _longueur(ax, 0.0, u0) < _longueur(ax, u1, n): u_out, u_in = u1+1.0/PAS, u1
    elif genre == 'croise' or u0 > 0: u_out, u_in = u0-1.0/PAS, u0        # s entre dans p par son début...
    else: u_out, u_in = u1+1.0/PAS, u1                                     # ... ou par sa fin (son début est caché dans p)
    ub, Pb = _frontiere(ax, u_out, u_in, polys_p)
    a_ = _proche([pieces[i] if i == p else ['poly', [], []] for i in range(len(pieces))], Pb)
    if a_ is None: return None
    appui = a_[1]; A = _ancre(pieces, appui); dA = _tangente(pieces, appui)
    cote = 1 if cross(dA, sub(ev(u_out)[0], A)) > 0 else -1            # le côté de s qui reste
    tv = (-dA[1]*cote, dA[0]*cote)
    ep = _epaisseur(pieces, p, A, (-tv[0], -tv[1]))
    if ep <= 0: return None
    prof = ep+1.0+(gap if genre == 'croise' else 0.0)
    if un_cote: prof = 0.5*ep               # un SIGNE : coupé d'un seul côté, l'autre côté reste attaché au trait continu
    # la longueur : l'encre de s à moins d'un jour de p (ou dans p), d'un seul tenant depuis le passage, projetée le long
    # du bord ; avec avale, tout ce qui est au-delà du bord (le bout de l'autre côté)
    pas_ = 1.0/(4*PAS); um = (u0+u1)/2
    if avale:
        cote_u = 1 if u_out < u_in else -1                             # le sens des u vers le bout à ôter (loin de u_out)
        prof = max([-dot(sub(ev(u)[0], A), tv)+ev(u)[2] for u in (um+cote_u*pas_*i for i in range(int(n/pas_)+2))
                    if 0 <= u <= n]+[prof-gap])+1.0
    vs = []
    for sens in (-1, 1):
        u = um
        while (ax['ferme'] and abs(u-um) < n) or (not ax['ferme'] and 0 <= u <= n):
            Pu, Tu, hw = ev(u); q = sub(Pu, A); hu = dot(q, tv)
            if not -prof-hw <= hu <= gap+hw: break
            vs += [dot(q, dA)-hw, dot(q, dA)+hw]; u += sens*pas_
    if not vs: return None
    return dict(mode='jonction', appui=appui, cote=cote, prof=prof/ww, v0=min(vs)-0.25*ww, v1=max(vs)+0.25*ww,
                arrete=s, continu=p, genre=genre, avale=avale, un_cote=un_cote)


def _proche(pieces, p, sauf=()):
    """Le point de contour le plus proche de p : (distance, (k, ci, j, t), genre du segment)."""
    best = None
    for k, (_, cs, _) in enumerate(pieces):
        if k in sauf: continue
        for ci, segs in enumerate(cs):
            for j, s in enumerate(segs):
                if s[0] == 'L':
                    ab = sub(s[2], s[1]); L2 = dot(ab, ab)
                    t = max(0.0, min(1.0, dot(sub(p, s[1]), ab)/L2)) if L2 > 1e-12 else 0.0
                    cand = [(dist(p, _pt(s, t)), t)]
                else:
                    cand = [(dist(p, _pt(s, i/24)), i/24) for i in range(25)]
                    d0, t0 = min(cand)
                    lo, hi = max(0.0, t0-1/24), min(1.0, t0+1/24)
                    for _ in range(20):                         # affinage
                        m1, m2 = lo+(hi-lo)/3, hi-(hi-lo)/3
                        if dist(p, _pt(s, m1)) < dist(p, _pt(s, m2)): hi = m2
                        else: lo = m1
                    cand = [(dist(p, _pt(s, (lo+hi)/2)), (lo+hi)/2)]
                d, t = cand[0]
                if best is None or d < best[0]: best = (d, (k, ci, j, t), s[0])
    return best


def _designer_trait(pieces, v, s, gap, ww):
    """Les croisements des bords de la bande du pont v avec les contours du trait s (contour, bord, segment, paramètre),
    pris dans la longueur de la bande. None si un bord croise s un nombre impair de fois, ou si rien n'est coupé."""
    B = _bande_du_pont(pieces, v, gap, ww)
    lst = []
    for b, (A, d) in enumerate(B['bords']):
        nb = 0
        for ci, segs in enumerate(pieces[s][1]):
            for j, sg in enumerate(segs):
                for t in _croisements(sg, A, d):
                    if -B['m0'] <= dot(sub(_pt(sg, t), A), d) <= B['L']+B['m1']:
                        lst.append(dict(ci=ci, bord=b, j=j, tr=t, j0=j, nw=1, u=t)); nb += 1
        if nb % 2: return None
    return lst or None


def _fenetres(P, masters, n, v, pieces_ref):
    """Règle la FENÊTRE de chaque croisement du pont v : les segments où la coupe tombe, du plus maigre au plus gras,
    droit et penché. Rend None si c'est bon, sinon la raison."""
    vus = {}
    for C, gl in masters:
        g = gl[n]; pieces = _pieces(g)
        B = _bande_du_pont(pieces, v, largeur(P, C, g), _ww(C, g), C.t)
        for k, lst in v['traits'].items():
            for i, c in enumerate(lst):
                segs = pieces[k][1][c['ci']]; A, d = B['bords'][c['bord']]
                f = _trouver(segs, c['j']-FENETRE+1, 2*FENETRE-1, A, d, FENETRE-1+c['tr'])
                if f is None: return 'la coupe sort des segments voisins'
                vus.setdefault((k, i), set()).add(f[0]-FENETRE+1)
    for (k, i), rs in vus.items():
        c = v['traits'][k][i]; lo, hi = min(rs), max(rs)
        if hi-lo >= FENETRE: return f"la coupe traverse plus de {FENETRE} segments d'une graisse à l'autre"
        if hi > lo and pieces_ref[k][0] == 'poly': return "la coupe passe un coin d'une graisse à l'autre (la police ne s'interpolerait plus)"
        nseg = len(pieces_ref[k][1][c['ci']])
        c['j0'] = (c['j']+lo) % nseg; c['nw'] = hi-lo+1; c['u'] = c['tr']-lo
        segs = pieces_ref[k][1][c['ci']]                # une fenêtre sans coin (bord lisse) se recoupe en cubiques posées sur
        c['lisse'] = all(segs[(c['j0']+r) % nseg][0] == 'C' and abs(cross(unit(_der(segs[(c['j0']+r) % nseg], 1.0)),   # le tracé
                                                                         unit(_der(segs[(c['j0']+r+1) % nseg], 0.0)))) < 0.03
                         for r in range(c['nw']-1)) and all(segs[(c['j0']+r) % nseg][0] == 'C' for r in range(c['nw']))
    return None


def _signature(pieces):
    return [[s[0] for s in segs] for _, cs, _ in pieces for segs in cs]


def _chemin(polys):
    import pathops
    path = pathops.Path()
    for pts in polys:
        if len(pts) < 3: continue
        path.moveTo(*pts[0])
        for p in pts[1:]: path.lineTo(*p)
        path.close()
    path.fillType = pathops.FillType.WINDING
    return path


def _commune(a, b, zone, seul=False):
    """L'aire commune à deux encres (listes de polygones) dans une zone (un polygone) ; seul=True : l'aire de a seule
    dans la zone."""
    import pathops
    from fontTools.pens.recordingPen import RecordingPen
    ab = _chemin(a) if seul else pathops.op(_chemin(a), _chemin(b), pathops.PathOp.INTERSECTION, fix_winding=True)
    res = pathops.op(ab, _chemin([zone]), pathops.PathOp.INTERSECTION, fix_winding=True)
    rec = RecordingPen(); res.draw(rec); tot, cur = 0.0, []
    for op, args in rec.value:
        if op in ('moveTo', 'lineTo'): cur.append(args[0])
        elif op in ('qCurveTo', 'curveTo'): cur.append(args[-1])
        elif op in ('closePath', 'endPath'):
            if len(cur) > 2: tot += _aire(cur)
            cur = []
    return abs(tot)


MIETTE = 1.5            # une pièce d'encre ramassée fait au moins un point et demi
RAMASSE = 0.35          # « ramassé » : aire > 0,35 × étendue² (un carré : 1 ; un disque : 0,79 ; un bras long et fin : 0,2)


def _taille(poly):
    """(aire, étendue) d'un morceau d'encre : l'étendue est le plus grand côté de sa boîte."""
    xs = [q[0] for q in poly]; ys = [q[1] for q in poly]
    return abs(_aire(poly)), max(max(xs)-min(xs), max(ys)-min(ys))


def _point(gl, ww):
    """(aire, étendue) du point (le glyphe period) sur ce master ; à défaut, d'un carré d'un trait."""
    g = gl.get('period')
    outs = _union([q for _, cs, _ in _pieces(g) for q in _aplat(cs)])[0] if g is not None and g.parts else []
    if not outs: return ww*ww, ww
    return max((_taille(o) for o in outs), key=lambda t: t[0])


def _miettes(outs, avant, gl, ww):
    """Les morceaux d'encre qui ne tiennent à rien, des « points » : moins d'aire qu'un point et demi, et ramassés comme un
    point (aussi large que long) ou pas plus étendus qu'un point. Le bras d'un E didone, long et fin, n'est pas une
    miette ; un bout de barre gros comme un point, si. Un morceau que la lettre avait déjà avant la coupe (le point du i)
    n'en est pas une."""
    ap, lp = _point(gl, ww)
    deja = [_taille(o) for o in _union([q for _, cs, _ in avant for q in _aplat(cs)])[0]]
    return [t for t in (_taille(o) for o in outs) if t[0] < MIETTE*ap and (t[0] > RAMASSE*t[1]**2 or t[1] < lp)
            and not any(abs(t[0]-d[0]) < 0.02*d[0]+1 for d in deja)]


def _encre(cs):
    return abs(sum(_aire(q) for q in _aplat(cs)))


def _suivants(pieces, axes, v, s, p, orn, g, ww):
    """Les autres traits droits que le pont v doit arrêter avec s : ceux qui passent dans son jour, ou dont un bout caché
    est dans la bande (il ressortirait une fois s coupé). Allonge la bande pour qu'elle les couvre."""
    A = _ancre(pieces, v['appui']); dA = _tangente(pieces, v['appui']); tv = (-dA[1]*v['cote'], dA[0]*v['cote'])
    prof = v['prof']*ww; out = []
    for q in range(len(pieces)):
        if q in (s, p) or q in orn or axes[q] is None or not axes[q]['droit']: continue
        B = _bande_du_pont(pieces, v, g/v.get('f', 1.0), ww)
        cache = any(_dans(B, mul(add(e[0], e[1]), 0.5)) for e in pieces[q][2])
        if not cache and _commune(_aplat(pieces[q][1]), [], _jour(pieces, v, g/v.get('f', 1.0), ww), seul=True) <= 1.0: continue
        ax = axes[q]; vs = []
        for i in range(8*PAS+1):
            Pu, _, hw = ax['f'](i/(8*PAS)); hu = dot(sub(Pu, A), tv)
            if -prof-hw <= hu <= g+hw: vs += [dot(sub(Pu, A), dA)-hw, dot(sub(Pu, A), dA)+hw]
        if vs: v['v0'] = min(v['v0'], min(vs)-0.25*ww); v['v1'] = max(v['v1'], max(vs)+0.25*ww)
        out.append(q)
    return out


def _jour(pieces, p, gap, ww):
    """Le JOUR d'un pont (le blanc visible) : entre le bord du trait continu et un jour plus loin, sur la longueur du pont."""
    A = _ancre(pieces, p['appui']); dA = _tangente(pieces, p['appui']); tv = (-dA[1]*p['cote'], dA[0]*p['cote'])
    g = gap*p.get('f', 1.0)
    return [add(add(A, mul(dA, v)), mul(tv, u)) for v, u in ((p['v0'], 0.5), (p['v1'], 0.5), (p['v1'], g-0.5), (p['v0'], g-0.5))]


def _zone(B, m):
    """La bande B élargie de m de tous côtés (un polygone) : le voisinage d'un pont."""
    T, nv, tv = B['T'], B['nv'], B['tv']; h = B['gap']/2+m
    a, b = -B['m0']-m, B['L']+B['m1']+m
    return [add(add(T, mul(nv, v)), mul(tv, u)) for v, u in ((a, -h), (b, -h), (b, h), (a, h))]


def _essai(P, masters, n, ponts):
    """Les ponts tiennent-ils sur tous les masters de test ? Même structure partout ; autant de morceaux et de
    contre-formes partout (le master de référence fait foi) ; chaque pont d'intersection SÉPARE le trait qui s'arrête du
    trait continu (plus d'encre commune près du pont), sauf la coupure d'un seul côté d'un signe ; pas de coupe rasante ;
    pas de miette d'encre. Rend None si oui, sinon la raison."""
    sig = None; compte = None; soudure = None
    for C, gl in masters[-1:]+masters[:-1]:                         # la soudure s'apprend sur le dernier, comme build.py
        g = gl[n]; pieces = _pieces(g); gap = largeur(P, C, g); ww = _ww(C, g)
        bandes = [_bande_du_pont(pieces, p, gap, ww, C.t) for p in ponts]
        avant = _pieces(g); mes = {}
        try: touches = _appliquer_ponts(pieces, ponts, gap, ww, mes, C.t)
        except Echec as e: return str(e)
        # la soudure des traits droits (build.py) garde la même topologie partout : apprise ici sur la référence
        g2 = copy.copy(g); g2.parts, g2.lines, g2.curves = list(g.parts), list(g.lines), list(g.curves)
        _recomposer(g2, [[k_, list(cs), list(e)] for k_, cs, e in pieces], touches)
        lignes = [ln.corners for ln in g2.lines]
        if lignes:
            if soudure is None: soudure = (len(lignes), weld_learn(lignes))
            try: bon = soudure[1] is not None and len(lignes) == soudure[0] and weld_ok(weld_apply(soudure[1], lignes), lignes)
            except (IndexError, ValueError): bon = False
            if not bon: return 'la soudure des traits droits change de forme selon la graisse'
        if mes.get('rasant', 1.0) < RASANT: return f"coupe rasante (le bord du pont et le trait font {math.degrees(math.asin(mes['rasant'])):.0f}°)"
        polys = [p for _, cs, _ in pieces for p in _aplat(cs)]
        for k, pc in enumerate(pieces):                     # un bout caché reste caché (sauf ceux que la coupe a découverts)
            autres = [q for j, o in enumerate(pieces) if j != k for q in _aplat(o[1])]
            for a_, b_ in pc[2]:
                m_ = mul(add(a_, b_), 0.5)
                if any(_enroulement(q, autres) == 0 for q in (add(a_, mul(unit(sub(m_, a_)), 1.5)), m_, add(b_, mul(unit(sub(m_, b_)), 1.5)))):
                    return 'un bout caché ressort de l\'encre'
        for k in {k for p in ponts for k in p['traits']}:              # un trait coupé ne disparaît pas
            if not pieces[k][1] or _encre(pieces[k][1]) < 0.2*_encre(avant[k][1]): return 'un trait disparaît'
        for p, B in zip(ponts, bandes):
            if p.get('mode') != 'jonction' or p.get('un_cote'): continue
            if _commune(_aplat(pieces[p['arrete']][1]), _aplat(pieces[p['continu']][1]), _zone(B, _marge(ww))) > 1.0:
                return 'le trait qui s\'arrête touche encore le trait continu'
        outs, holes = _union(polys)
        if compte is None: compte = (len(outs), len(holes))
        elif (len(outs), len(holes)) != compte:
            return f'{len(outs)} morceaux et {len(holes)} contre-formes ici, {compte[0]} et {compte[1]} au master de référence'
        # aucun morceau qui ne tient à rien : pas de pièce plus petite qu'un point et demi (MIETTE)
        if _miettes(outs, avant, gl, ww): return "une miette d'encre (un morceau plus petit qu'un point et demi)"
        s_ = _signature(pieces)
        if sig is None: sig = s_
        elif s_ != sig: return 'structure différente selon la graisse ou la pente'
    return None


def _ornements(g, pieces):
    """Les pièces qui ne se coupent pas et ne coupent rien : les EMPATTEMENTS et les BECS (ornements posés au bout d'un
    trait) : ils font partie du trait qu'ils terminent, et un bec détaché serait un morceau qui ne tient à rien."""
    orn = set(getattr(g, 'orn', []))
    out = set()
    for k, ((kind, shape, _), pc) in enumerate(zip(g.parts, pieces)):
        if kind == 'poly':
            ln = next((ln for ln in g.lines if ln.corners is shape), None)
            if ln is not None and id(ln) in orn: out.add(k)
    return out


def _une_lettre(P, r, masters, n):
    """Les ponts d'une lettre, un par intersection droite. Rend (ponts, écarts, (morceaux, contre-formes) après) ; ponts
    vide si la lettre n'a rien à couper."""
    C0, gl0 = masters[0]; g = gl0[n]
    pieces = _pieces(g); ww = _ww(C0, g); gap = largeur(P, C0, g)
    orn = _ornements(g, pieces); axes = [_axe(pc) for pc in pieces]
    ponts, ecarts = [], []
    inters = _intersections(pieces, axes, r['contraste'], orn)
    # les intersections : pour chacune, ses variantes de la meilleure à la moins bonne (pleine largeur, puis plus étroite ;
    # pour un croisement, l'autre côté coupé à un jour, puis ôté ; pour un SIGNE, un seul côté) ; la première de chacune,
    # toutes vérifiées d'un coup, puis, si besoin, une par une
    signe = _signe(n)

    def variantes(s, p, genre, run):
        for f in REDUIT:
            if signe and genre == 'croise': modes = (dict(un_cote=True),)
            elif genre == 'croise' and not axes[s]['ferme']: modes = (dict(), dict(avale=True))
            else: modes = (dict(),)
            for m in modes:
                v = _viser_jonction(pieces, axes, s, p, genre, run, gap*f, ww, **m)
                if v is None: continue
                v['f'] = f
                # un autre trait droit qui passe dans le jour, ou dont le bout caché est dans le pont (la jambe du k,
                # attachée au bras qui s'arrête), s'arrête avec lui : rien ne traverse le jour que le trait continu
                autres = _suivants(pieces, axes, v, s, p, orn, gap*f, ww)
                tr = _designer_trait(pieces, v, s, gap, ww)
                if not tr: continue
                v['traits'] = {s: tr}
                for q in autres:
                    tq = _designer_trait(pieces, v, q, gap, ww)
                    if not tq: break
                    v['traits'][q] = tq
                else:
                    if _fenetres(P, masters, n, v, pieces): continue
                    yield v
    cands = []
    for s, p, genre, run in inters:
        gen = variantes(s, p, genre, run); v = next(gen, None)
        if v is None: ecarts.append(f'trait {s} devant le trait {p} ({genre}) : pas de coupe nette'); continue
        if cands:                       # déjà séparés par les ponts d'avant (les deux bras du Y, coupés devant le fût)
            pc = _pieces(g)
            try:
                _appliquer_ponts(pc, [c for c, _ in cands], gap, ww)
                if _commune(_aplat(pc[s][1]), _aplat(pc[p][1]), _zone(_bande_du_pont(pieces, v, gap, ww), _marge(ww))) < 1.0:
                    continue
            except Echec: pass
        cands.append((v, gen))
    if signe:                           # un signe garde sa forme : UNE coupure au plus, la première qui tient
        for v, gen in cands:
            while v is not None and _essai(P, masters, n, [v]) is not None: v = next(gen, None)
            if v is not None: ponts = [v]; break
    elif cands and _essai(P, masters, n, [v for v, _ in cands]) is None: ponts = [v for v, _ in cands]
    else:
        for v, gen in cands:
            s, p, genre = v['arrete'], v['continu'], v['genre']
            pb = _essai(P, masters, n, ponts+[v]); pb0 = pb
            while pb is not None:
                v = next(gen, None)
                if v is None: break
                pb = _essai(P, masters, n, ponts+[v])
            if pb is None: ponts.append(v)
            else: ecarts.append(f"trait {s} devant le trait {p} ({genre}) : {pb0}")
    # les contre-formes que rien n'ouvre (un anneau tout en courbe : o, 0, °, les boucles du 8) restent fermées : on ne
    # coupe pas les courbes
    pc = _pieces(g)
    if ponts:
        try: _appliquer_ponts(pc, ponts, gap, ww)
        except Echec: pass
    outs, holes = _union([q for _, cs, _ in pc for q in _aplat(cs)])
    return ponts, ecarts, (len(outs), len(holes))


def _signe(n):
    """Un SIGNE (ni lettre ni chiffre : # + × % @ & € …) garde sa forme : une coupure au plus."""
    import unicodedata
    from fontTools import agl
    c = agl.toUnicode(n)
    return bool(c) and len(c) == 1 and unicodedata.category(c)[0] not in 'LN'


def decider(P):
    """{glyphe: [pont, ...]} pour ce style (une fois par processus : cache). Un pont : le trait qui s'arrête ('arrete'), le
    trait continu ('continu'), 'genre' ('arrive' ou 'croise'), son ancre sur le bord du trait continu ('appui', 'cote'),
    sa profondeur et sa longueur, sa largeur ('f' × le jour) ; 'avale' (le bout d'en face ôté), 'un_cote' (un signe)."""
    key = _cle(P)
    if key in _DECISIONS: return _DECISIONS[key][0]
    r = reglages(P)
    if not r: return {}
    masters = _masters_de_test(P)
    dec, meta, ecarts = {}, {}, {}
    for n, g in masters[0][1].items():
        if n in r['garder'] or n in PLEINS or not g.parts or g.case == 'mark': continue
        ponts, ec, forme = _une_lettre(P, r, masters, n)
        if ponts: dec[n] = ponts; meta[n] = forme
        if ec: ecarts[n] = ec
    _DECISIONS[key] = (dec, meta, ecarts)
    return dec


# ----------------------------------------------------------------------------- le crochet appelé par build.raw_master
def appliquer(P, C, gl):
    """Coupe les ponts dans les lettres d'un master (appelé par build.raw_master quand le style a "pochoir")."""
    dec = decider(P)
    for n, ponts in dec.items():
        g = gl.get(n)
        if g is None or not ponts: continue
        pieces = _pieces(g)
        try: touches = _appliquer_ponts(pieces, ponts, largeur(P, C, g), _ww(C, g), pente=C.t, deborder=True)
        except Echec as e:                             # la lettre reste entière sur ce master : FORME et MORCEAUX le diront
            C.__dict__.setdefault('pochoir_echecs', []).append((n, str(e))); continue
        # la lettre sans ses ponts, pour les mesures qui portent sur le DESSIN et que les ponts fausseraient (REPÈRE : un pont
        # peut ôter le haut d'une panse ou d'un bras, qui n'est plus sur son repère ; la lettre, elle, l'est toujours)
        g.sans_ponts = list(g.curves)+[poly_contour(ln.corners if _aire(ln.corners) > 0 else ln.corners[::-1]) for ln in g.lines]
        _recomposer(g, pieces, touches)
    return gl


# ----------------------------------------------------------------------------- la commande
def rapport(P):
    """Lignes de texte : la règle, les ponts de chaque glyphe, et les écarts."""
    r = reglages(P); dec = decider(P); _, meta, ecarts = _DECISIONS[_cle(P)]; out = []
    ws = sorted(P['weights'].values())
    out.append(f"pochoir : un pont AVANT CHAQUE INTERSECTION DROITE — jour de {r['a']:g} × trait + {r['b']:g} u "
               f"(de {r['a']*ws[0]+r['b']:.0f} u au plus maigre à {r['a']*ws[-1]+r['b']:.0f} u au plus gras, bas de casse) ; "
               "trait continu : " + ("le plein, puis " if r['contraste'] else '') + "le fût, sinon le trait qui arrive s'arrête, "
               "sinon le plus vertical, puis la diagonale descendante continuent ; jamais dans une courbe (une panse se "
               "sépare du fût) ; aucun morceau plus petit qu'un point et demi ; un signe : une coupure au plus")
    if r['garder']: out.append('gardées entières : ' + ' ; '.join(f'{n} ({v})' for n, v in r['garder'].items()))
    for n, ponts in sorted(dec.items()):
        etroits = sum(1 for p in ponts if p['f'] < 1)
        quoi = ', '.join(f"{p['arrete']}→{p['continu']}" + (' (un côté)' if p.get('un_cote') else ' (bout ôté)' if p.get('avale') else '')
                         for p in ponts)
        out.append(f"  {n:16s} {len(ponts)} pont(s) [{quoi}] : {meta[n][0]} morceau(x), {meta[n][1]} contre-forme(s) fermée(s)"
                   + (f", {etroits} pont(s) rétréci(s)" if etroits else ''))
    out.append(f"{sum(len(p) for p in dec.values())} ponts sur {len(dec)} glyphes.")
    if ecarts: out.append("Intersections laissées entières (le pont aurait cassé la lettre ; la lettre reste ainsi à toutes les "
                          "graisses) :\n  " + '\n  '.join(f"{n} : {' ; '.join(e)}" for n, e in sorted(ecarts.items())))
    return out


LIGNES = ("abcdefghijklmnopqrstuvwxyz", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "0123456789 & @ % # + × ° ç", "POCHOIR CARGO 2048",
          "pochoir débarqué", "SALOON")


def planche(P, sortie, graisses=(400, 700), lignes=LIGNES):
    """Toute la famille, puis des mots, aux graisses demandées (les deux plus proches de 400 et 700 parmi les masters).
    Rien n'est construit : les lettres sont tirées des recettes, ponts compris."""
    from PIL import Image
    from PIL import ImageDraw
    from planche_variantes import Fonte, ecrire, SS, NOIR, GRIS, FILET
    if not reglages(P): P = dict(P, pochoir=True)
    cles = sorted(P['weights'], key=float)
    wg = list(dict.fromkeys(min(cles, key=lambda k: abs(float(k)-g)) for g in graisses))
    decider(P)
    Pr = dict(P, weights={k: P['weights'][k] for k in wg}, default_wght=int(wg[0]), slant_max=0)
    _DECISIONS[_cle(Pr)] = _DECISIONS[_cle(P)]                 # les ponts de la police entière, posés sur ces seules graisses
    F = Fonte(Pr)
    s_txt, marge, h_ligne = 0.10, 50, 112
    larg = max(F.ligne(int(w), t)[1] for w in wg for t in lignes)
    Wp = int(2*marge+60+larg*s_txt); Hp = 90+len(lignes)*len(wg)*h_ligne+20
    img = Image.new('RGB', (Wp*SS, Hp*SS), 'white'); d = ImageDraw.Draw(img)
    titre = f"{P['family']} — pochoir : un pont avant chaque intersection"
    ecrire(d, F, int(wg[0]), titre, marge*SS, 50*SS, 20*SS/P['cap'], NOIR)
    d.line([(marge*SS, 64*SS), ((Wp-marge)*SS, 64*SS)], fill=FILET, width=SS)
    y = 70
    for t in lignes:
        for w in wg:
            y += h_ligne
            ecrire(d, F, int(wg[0]), w, marge*SS, (y-8)*SS, 11*SS/P['cap'], GRIS)
            ecrire(d, F, int(w), t, (marge+60)*SS, (y-22)*SS, s_txt*SS, NOIR)
    img = img.resize((Wp, Hp), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(sortie)) or '.', exist_ok=True); img.save(sortie)
    print(f"planche du pochoir -> {sortie}  ({Wp} × {Hp} px ; graisses {', '.join(wg)})")


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    from style import charger
    P = charger(sys.argv[1])
    if '--planche' in sys.argv:
        planche(P, sys.argv[sys.argv.index('--planche')+1]); sys.exit(0)
    if not reglages(P): sys.exit(f"{sys.argv[1]} n'a pas de clé \"pochoir\" : rien à couper.")
    print('\n'.join(rapport(P)))
