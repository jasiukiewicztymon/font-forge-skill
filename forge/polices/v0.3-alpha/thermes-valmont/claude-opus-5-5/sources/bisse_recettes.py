"""glyphs.py — les lettres, écrites comme des GESTES.

Processus de création (le même pour chaque lettre) :
  1. REPÈRES : ligne de base, hauteur d'x, capitales, ascendantes, descendantes, dépassement des rondes,
     naissance des arches, ligne des barres. Tout se pose sur un repère.
  2. SQUELETTE : la lettre est une suite de traits ; chaque trait est une ligne de construction faite de
     primitives partagées (fût, barre, diagonale, panse, arche = demi-panse, crochet = quart de panse).
  3. PLUME : chaque trait est épaissi de la même valeur partout (trait constant). La graisse de la
     famille n'est que cette valeur ; les contre-formes (le blanc) fixent où va le squelette.
  4. JONCTIONS : un trait qui en rejoint un autre finit CACHÉ dans l'encre de l'autre, coupé le long
     d'un repère ou du bord de l'autre trait. Rien ne dépasse, rien ne flotte.
  5. PENTE : elle s'applique au squelette (étape 2), avant la plume.

Toutes les positions sont des fonctions LINÉAIRES (ou presque) de l'épaisseur du trait : c'est ce qui
rend les graisses intermédiaires exactes.
"""
import math
from pen import (F, Sk, Stroke, Line, KC, add, sub, mul, cross, dot, unit, left, dist, line_x,
                 super_arc, oval_contour)
import variantes
import signes

OVH = 10.0      # recouvrement d'un bout caché quand il affleure un repère (unités)

# Variantes de lettres : {lettre: {nom: description}}. La PREMIÈRE entrée est la forme par défaut de ces recettes ;
# le style en choisit une autre avec "variantes": {"a": "un-etage"} (python3 aide.py variantes <style>.json).
VARIANTES = {
    'a': {'deux-etages': "fût et épaule d'un seul geste, petite panse tangente au fût",
          'un-etage': "la panse et le fût du d, arrêté à la hauteur d'x (même anneau que b d p q)"},
    'g': {'simple': "la panse et le fût du q, qui finit sous la ligne par un grand crochet",
          'deux-etages': "un œil posé sur la hauteur d'x, une boucle fermée sous la ligne, un lien à gauche, une oreille à plat"},
    'y': {'queue-droite': "la branche droite du v file tout droit sous la ligne",
          'queue-courbe': "la branche droite tourne à gauche sous la ligne : le crochet du j"},
    'l': {'droit': "un fût nu, de la ligne de base à l'ascendante",
          'pied': "le fût tourne sur la ligne et repart vers la droite : le pied du t (ne se confond plus avec I)"},
    'I': {'baton': "un fût nu",
          'empattements': "le fût entre deux barres, en haut et en bas (ne se confond plus avec l ni avec 1)"},
    '0': {'plein': "un ovale", 'barre': "l'ovale, un peu élargi, traversé par une barre oblique cachée dans l'anneau à ses deux bouts",
          'pointe': "l'ovale avec un point au centre"},
    '7': {'simple': "une barre et une diagonale", 'barre': "la diagonale porte une courte barre à mi-hauteur"},
    't': {'crochet': "le fût tourne sur la ligne et repart vers la droite", 'droit': "un fût droit coupé net sur la ligne : une croix"},
    'R': {'jambe-droite': "une diagonale droite, de la panse au pied", 'jambe-courbe': "la jambe sort de la panse à l'horizontale, tourne et descend droit"},
    '4': {'ferme': "la diagonale rejoint le haut du fût", 'ouvert': "la diagonale monte seule ; le fût, plus court, ne la touche pas"},
    '1': {'drapeau': "un fût et un drapeau", 'pied': "le fût et le drapeau, posés sur une barre (ne se confond plus avec l)"},
}

# coins d'un fût (tracé de bas en haut) : bas-droite, haut-droite, haut-gauche, bas-gauche
BR = lambda st: F(st.corners[0])
TR = lambda st: F(st.corners[1])
TL = lambda st: F(st.corners[2])
BL = lambda st: F(st.corners[3])


# LE TRAIT D'UNION SUIT CE QU'IL ACCOMPAGNE. Les tirets (- – —) et le moins sont centrés sur l'AXE DES CHIFFRES, le milieu
# de leur hauteur, avec + = × et le milieu de # : seul, entre deux chiffres ou entre deux capitales, un tiret se lit
# centré. Collé à une minuscule (peut-être, Jean-Luc), le trait d'union redescend au milieu des minuscules : hyphen.bdc,
# posé par build.py (APRES, feature calt) — le pendant de CONTEXTUELLES, qui regarde la lettre d'avant.
APRES = [('hyphen', 'a b c d e f g h i j k l m n o p q r s t u v w x y z oe', 'hyphen.bdc')]


class Ctx:
    """Un master : épaisseur du trait w (bas de casse), pente (degrés, + = penché à droite), repères."""

    def __init__(self, P, w, slant=0.0):
        self.P = P
        self.w = float(w); self.W = self.w*P.get('cap_ratio', 1.08)
        self.X, self.CAP, self.ASC, self.DSC = P['xh'], P['cap'], P['asc'], P['dsc']
        self.ov, self.ovc = P['ov']*self.X, P['ov']*self.CAP
        self.sq, self.sqc = P.get('squareness', 0.58), P.get('squareness_uc', 0.555)
        self.slant = slant
        self.t = math.tan(math.radians(slant)); self.pivot = self.X/2
        self.vdir = unit((self.t, 1.0)); self.cos = self.vdir[1]
        self.w0 = P.get('w_ref', 58.0)
        self.dw = self.w-self.w0; self.dW = self.dw*P.get('cap_ratio', 1.08)
        self.fw = self.dw/68.0                      # 0 au Light de référence, 1 vers le gras
        self.taper = P.get('taper', 0.0)            # amincissement aux jonctions (pièges à encre) — 0 = trait pur
        self.glyphs = {}
        self.apertures = {}                         # ouvertures mesurées (limite de graisse)

    def tf(self, p): return (p[0]+(p[1]-self.pivot)*self.t, p[1])

    def cnt(self, c0, k=1.1, cap=False):
        """Contre-forme : vaut c0 à la graisse de référence, rétrécit de k par unité de trait."""
        return c0-k*(self.dW if cap else self.dw)

    def vline(self, x, y=None):
        return (self.tf((x, self.pivot if y is None else y)), self.vdir)

    def glyph(self, name, uni=None, case='lc', sb=('S', 'S'), ax=None, lref=None):
        g = Glyph(self, name, uni, case, sb, ax, lref)
        self.glyphs[name] = g
        return g


class Glyph:
    def __init__(self, C, name, uni, case, sb, ax, lref):
        self.C = C; self.name = name
        self.uni = uni if isinstance(uni, list) else ([uni] if uni else [])
        self.case, self.sb, self.ax, self.lref = case, sb, ax, lref
        self.lines = []          # traits droits -> polygones soudés
        self.curves = []         # contours des traits courbes (se chevauchent)
        self.parts = []          # pour le contrôle : (contours | polygone, bouts cachés)
        self.skel = []           # lignes de construction (pour la planche)
        self.pre = None          # transformation avant la pente (ex. rotation de 180° : 6 = 9 retourné)
        self.width = None

    # ---------------------------------------------------------------- points et coupes
    def f(self, p):
        if isinstance(p, F): return (p[0], p[1])
        if self.pre: p = self.pre(p)
        return self.C.tf(p)

    def _cut(self, spec, end):
        if spec is None or spec == 'perp': return None
        if spec == 'h': return (end, (1.0, 0.0))
        if spec == 'v': return (end, self.C.vdir)
        if isinstance(spec[0], str):
            if spec[0] == 'h': return ((0.0, spec[1]), (1.0, 0.0))
            return self.C.vline(spec[1])
        return spec

    # ---------------------------------------------------------------- traits droits
    def seg(self, p0, p1, w, c0='perp', c1='perp', hide=''):
        a, b = self.f(p0), self.f(p1)
        ln = Line(a, b, w, None, self._cut(c0, a), self._cut(c1, b))
        self.lines.append(ln); self.skel.append(('L', a, b))
        R0, R1, L1, L0 = ln.corners
        self.parts.append(('poly', ln.corners, [e for k, e in (('0', (R0, L0)), ('1', (R1, L1))) if k in hide]))
        return ln

    def stem(self, x, y0, y1, w=None, at='c', hide=''):
        """Fût : vertical dans l'espace droit, coupé à l'horizontale. at = 'c' axe, 'l'/'r' bord gauche/droit en x."""
        w = self.C.w if w is None else w
        off = {'c': 0, 'l': 1, 'r': -1}[at]*(w/2)/self.C.cos
        a, b = self.f((x, y0)), self.f((x, y1))
        return self.seg(F((a[0]+off, a[1])), F((b[0]+off, b[1])), w, 'h', 'h', hide)

    def bar(self, x0, x1, y, w=None, c0='v', c1='v', hide=''):
        w = self.C.w if w is None else w
        return self.seg((x0, y), (x1, y), w, c0, c1, hide)

    def diag(self, pb, ab, pt, at, w, cb=None, ct=None, hide='', u=(1.0, 0.0)):
        """Diagonale entre deux repères. ab/at = 'l', 'c', 'r' : le point donné est le coin gauche, l'axe ou
        le coin droit du bout (coupé le long de u : horizontal par défaut). cb/ct : autre coupe (bout caché)."""
        B, T = self.f(pb), self.f(pt)
        cB, cT, eb, et = _diag_geom(B, ab, T, at, w, u)
        ln = self.seg(F(cB), F(cT), w, cb if cb is not None else (B, u), ct if ct is not None else (T, u), hide)
        return ln

    def zig(self, pts, w, first='l', last='r', u=(1.0, 0.0)):
        """Suite de diagonales qui PARTAGENT leurs pointes (V, A, W, M, chevron...). pts = axes des pointes.
        Chaque pointe est un plat : sa largeur est celle du plus large des deux traits qui s'y rejoignent ;
        le bord extérieur de chaque trait tombe sur un bout du plat -> aucun coin ne dépasse, même penché."""
        P = [self.f(p) for p in pts]; n = len(P)
        Fw = [w*1.1]*n
        for _ in range(10):
            geo = []
            for i in range(n-1):
                B = P[i] if i == 0 else add(P[i], mul(u, Fw[i]/2))
                T = P[i+1] if i == n-2 else sub(P[i+1], mul(u, Fw[i+1]/2))
                geo.append((B, first if i == 0 else 'r', T, last if i == n-2 else 'l'))
            es = [_diag_geom(B, a0, T, a1, w, u) for B, a0, T, a1 in geo]
            for j in range(1, n-1):
                Fw[j] = max(es[j-1][3], es[j][2])
        return [self.diag(F(B), a0, F(T), a1, w, u=u) for B, a0, T, a1 in geo]

    def band(self, e0, e1, w, side, c0='perp', c1='perp', hide=''):
        """Trait droit défini par un de ses BORDS (e0 -> e1) ; l'encre est du côté `side` ('L'/'R') du sens du tracé."""
        a, b = self.f(e0), self.f(e1)
        n = mul(left(unit(sub(b, a))), (1 if side == 'L' else -1)*w/2)
        return self.seg(F(add(a, n)), F(add(b, n)), w, c0, c1, hide)

    def poly(self, pts):
        """Polygone libre (sens anti-horaire), pour les rares formes qui ne sont pas un trait (virgule)."""
        ln = _Poly([self.f(p) for p in pts])
        self.lines.append(ln); self.parts.append(('poly', ln.corners, []))
        return ln

    # ---------------------------------------------------------------- traits courbes
    def sk(self):
        return Sk(self.f)

    def stroke(self, sk, w=None, c0=None, c1=None, hide=''):
        w = self.C.w if w is None else w
        st = Stroke(sk, w, None if sk.closed else self._cut(c0, sk.segs[0][1]),
                    None if sk.closed else self._cut(c1, sk.segs[-1][-1]))
        self.curves += st.contours; self.skel += list(sk.segs)
        self.parts.append(('curve', st.contours, [st.ends[int(k)] for k in hide]))
        return st

    def ring(self, cx, cy, rx, ry, w, k):
        return self.stroke(self.sk().arc(cx, cy, rx, ry, 0, 360, k).close(), w)

    def dot(self, cx, cy, r, k=None):
        c = oval_contour(self.f((cx, cy)), r, self.C.sq if k is None else k)
        self.curves.append(c); self.parts.append(('curve', [c], []))


class _Poly:
    def __init__(self, corners): self.corners = corners


def s_geometry(cx_b, top, bot, rx_b, k, a_top, r=0.92, shift=0.06, tilt=16.0):
    """S : petite panse en haut, grande en bas, reliées par une ÉPINE droite tangente aux deux.
    On cherche la hauteur des panses pour laquelle l'épine est exactement tangente (un seul geste lisse)."""
    H = top-bot

    def geo(ry_b):
        ry_t, rx_t = r*ry_b, r*rx_b
        ct, cb = (cx_b+shift*rx_b, top-ry_t), (cx_b, bot+ry_b)
        At = super_arc(ct[0], ct[1], rx_t, ry_t, k, a_top, 270-tilt)[-1]
        Ab = super_arc(cb[0], cb[1], rx_b, ry_b, k, 90-tilt, 0)[0]
        T = unit(sub(At[3], At[2]))
        return cross(T, sub(Ab[0], At[3])), ct, cb, rx_t, ry_t
    lo, hi = 0.15*H, 0.40*H
    for _ in range(50):
        m = (lo+hi)/2
        if geo(m)[0] < 0: lo = m
        else: hi = m
    ry_b = (lo+hi)/2
    _, ct, cb, rx_t, ry_t = geo(ry_b)
    return ct, rx_t, ry_t, cb, ry_b


def x_sur_ovale(cx, cy, rx, ry, k, y):
    """x du point de l'ovale, dans son quart haut-droit, qui est à la hauteur y. Lecture exacte (dichotomie sur l'angle) :
    sert à faire partir un trait droit de l'AXE d'un anneau (oreille du g à deux étages)."""
    lo, hi = 0.0, 90.0
    for _ in range(50):
        m = (lo+hi)/2
        if super_arc(cx, cy, rx, ry, k, 0, m)[-1][3][1] < y: lo = m
        else: hi = m
    return super_arc(cx, cy, rx, ry, k, 0, (lo+hi)/2)[-1][3][0]


def angle_tangente(rx, ry, k, d, lo=-89.0, hi=-1.0):
    """Angle (entre -90° et 0°) où l'ovale, parcouru dans le sens horaire depuis 0°, va dans la direction d (vers le
    bas et la gauche). C'est là qu'un trait droit de direction d devient un crochet sans faire de coude (queue du y)."""
    for _ in range(50):
        m = (lo+hi)/2
        P = super_arc(0.0, 0.0, rx, ry, k, 0, m)[-1]
        if cross(unit(sub(P[3], P[2])), d) > 0: lo = m
        else: hi = m
    return (lo+hi)/2


# ======================================================================== LE GESTE DU CISEAU (Thermes de Valmont)
# « Le trait est plus fin au milieu du fût et s'évase légèrement aux extrémités, comme une entaille. Les terminaisons
# sont coupées net, légèrement concaves. Pas d'empattements ajoutés : c'est le trait lui-même qui s'ouvre. »
# Un trait du ciseau s'évase vers chacun de ses bouts LIBRES et y est coupé en creux ; un bout qui entre dans un autre
# trait (le haut du fût du T sous sa barre, la pointe du V) reste droit : le geste ne fabrique ni congé ni encoche aux
# jonctions. Réglages lus dans le style (une esquisse = les mêmes recettes, d'autres réglages) :
#   "evase"       : de combien chaque bord s'ouvre au bout libre, en part du demi-trait (0 = trait droit)
#   "evase0"      : la même ouverture, en unités, ajoutée (l'évasement reste visible dans les graisses maigres)
#   "evase_long"  : la longueur de l'évasement, en traits ; "continu" : le fût entier se creuse, du milieu aux bouts
#   "evase_forme" : "courbe" (l'évasement naît tangent au fût : un congé) ou "pans" (un pan droit, un chanfrein)
#   "creux"       : la profondeur de la coupe concave, en part de la largeur du bout
# Tout est linéaire en w (règle 24) : ouverture e·w/2 + e0, longueur lg·w, creux k·largeur.
from pen import _contour, _rev, width_law


class SkC(Sk):
    """Squelette de Bisse : CONTRASTE FAIBLE DES RONDES. Un arc tracé sans largeur s'amincit en haut et en bas (le haut
    et le bas d'une ronde valent "contraste_rondes" × le trait, 0,9 : à l'œil, la main du ciseau, pas la plume) ; une
    droite prend la largeur de sa direction (horizontale : le haut d'une panse ; verticale : le fût) ; les fûts, barres
    et diagonales du ciseau (_trait_c) ne passent pas par ici et gardent le plein trait."""

    def __init__(self, tf, wref=None, c=1.0):
        super().__init__(tf); self.wref = wref; self.c = c

    def actif(self): return bool(self.wref) and self.c < 1

    def _wq(self): return {0: self.wref, 90: self.c*self.wref, 180: self.wref, 270: self.c*self.wref}

    def largeur(self, a):
        """Largeur du trait à l'angle a d'un arc (la loi des rondes) ; None si le contraste n'est pas actif."""
        return width_law(a, self._wq(), 2.0) if self.actif() else None

    def _direction(self, x, y):
        q = self.tf((x, y)); dx, dy = q[0]-self.cur[0], q[1]-self.cur[1]; n = dx*dx+dy*dy
        return self.wref*(1-(1-self.c)*(dx*dx/n if n > 0 else 0.0))

    def move(self, x, y, w=None):
        if w is None and self.actif(): w = self.wref
        return super().move(x, y, w)

    def line(self, x, y, w=None):
        if w is None and self.actif() and self.ws is not None:
            w = self._direction(x, y)
            if not self.segs: self.ws[0] = w; self.wc = w         # premier trait : son départ a la même largeur
        return super().line(x, y, w)

    def arc(self, cx, cy, rx, ry, a0, a1, k=KC, wq=None, p=2.0, w1=None, oval=False, k_in=None, wf=None):
        if wq is None and wf is None:
            if not self.actif():
                return super().arc(cx, cy, rx, ry, a0, a1, k, w1=w1, k_in=k_in)
            if self.ws is None and self.cur is not None: self.ws = [self.wref]*(len(self.segs)+1); self.wc = self.wref
            return super().arc(cx, cy, rx, ry, a0, a1, k, wq=self._wq(), p=2.0, oval=oval, k_in=k_in)
        return super().arc(cx, cy, rx, ry, a0, a1, k, wq, p, w1, oval, k_in, wf)


def _sk_c(g, wref=None):
    c = g.C.P.get('contraste_rondes', 1.0)
    if wref is None: wref = getattr(g, 'wref', None)
    if wref is None:
        wref = g.C.W if g.case in ('uc', 'fig') else (g.C.w if g.case in ('lc', 'punct') else None)
    return SkC(g.f, wref, c if wref else 1.0)


def _ring_c(g, cx, cy, rx, ry, w, k):
    """Anneau à contraste faible : un ovale dans un ovale, plus fin en haut et en bas."""
    sk = _sk_c(g, w)
    if sk.actif(): sk.arc(cx, cy, rx, ry, 0, 360, k, wq=sk._wq(), oval=True)
    else: sk.arc(cx, cy, rx, ry, 0, 360, k)
    return g.stroke(sk.close(), w)


def _band_c(g, e0, e1, w, side, c0, c1, libre='', hide=''):
    """Comme band (un trait défini par un de ses BORDS), en trait du ciseau."""
    a, b = g.f(e0), g.f(e1)
    nb = mul(left(unit(sub(b, a))), (1 if side == 'L' else -1)*w/2)
    A, B = add(a, nb), add(b, nb)
    return _trait_c(g, A, B, w, g._cut(c0, A) or (A, left(unit(sub(B, A)))), g._cut(c1, B) or (B, left(unit(sub(B, A)))),
                    libre, hide)


def ev_reg(C):
    P = C.P
    return (P.get('evase', 0.0), P.get('evase0', 0.0), P.get('evase_long', 1.6), P.get('evase_forme', 'courbe'),
            P.get('creux', 0.0))


def _creux(P, Q, inw, k):
    """Coupe de P à Q, creusée de k × |PQ| vers l'intérieur du trait (inw) en son milieu ; k = 0 : coupe droite."""
    if k <= 0: return ('L', P, Q)
    dep = k*dist(P, Q)/0.75                                     # une cubique symétrique monte des 3/4 de sa flèche
    a = add(add(P, mul(sub(Q, P), 1/3)), mul(inw, dep)); b = add(add(P, mul(sub(Q, P), 2/3)), mul(inw, dep))
    return ('C', P, a, b, Q)


def _trait_c(g, A, B, w, cutA, cutB, libre='01', hide='', ext=(0, 0)):
    """Trait droit du ciseau de A à B (espace final), coupé le long de cutA / cutB = (point, direction).
    ext = (bout A, bout B) : 0 = les deux bords s'évasent ; -1 / +1 = seul le bord côté x négatif / positif (le pied du
    d s'évase vers la droite seulement : vers la panse, l'évasement ferait un éperon sous la courbe)."""
    e, e0, lg, forme, creux = ev_reg(g.C)
    d = unit(sub(B, A)); n = left(d)
    fl = e*w/2+e0 if (e or e0) else 0.0
    la, lb = '0' in libre and fl > 0, '1' in libre and fl > 0
    hA, hB = w/2+(fl if la else 0.0), w/2+(fl if lb else 0.0)
    NA, NB = left(unit(cutA[1])), left(unit(cutB[1]))
    if dot(NA, d) < 0: NA = mul(NA, -1)                          # vers l'intérieur du trait
    if dot(NB, d) > 0: NB = mul(NB, -1)
    cotes = {}
    for sg in (-1, 1):                                           # -1 : bord droit (sens du tracé), +1 : bord gauche
        nn = n[0] if abs(n[0]) >= abs(n[1]) else n[1]            # fût : côté gauche / droit ; barre : dessus / dessous
        cote = 1 if nn*sg > 0 else -1
        la_ = la and ext[0] in (0, cote); lb_ = lb and ext[1] in (0, cote)
        hA, hB = w/2+(fl if la_ else 0.0), w/2+(fl if lb_ else 0.0)
        pt = lambda s, h, sg=sg: add(add(A, mul(d, s)), mul(n, sg*h))
        sA = -(dot(NA, sub(A, cutA[0]))+sg*hA*dot(NA, n))/dot(NA, d)      # le bord touche la coupe ici
        sB = -(dot(NB, sub(A, cutB[0]))+sg*hB*dot(NB, n))/dot(NB, d)
        span = sB-sA
        Lf = span/2 if lg == 'continu' else min(lg*w, 0.5*span)
        segs = []; cur = pt(sA, hA)
        if la_:
            q = pt(sA+Lf, w/2)
            segs.append(('L', cur, q) if forme == 'pans' else ('C', cur, pt(sA+Lf/3, w/2+fl/3), pt(sA+2*Lf/3, w/2), q))
            cur = q
        fin = pt(sB-Lf, w/2) if lb_ else pt(sB, hB)
        if not (la_ and lb_ and lg == 'continu'): segs.append(('L', cur, fin)); cur = fin
        if lb_:
            q = pt(sB, hB)
            segs.append(('L', cur, q) if forme == 'pans' else ('C', cur, pt(sB-2*Lf/3, w/2), pt(sB-Lf/3, w/2+fl/3), q))
        cotes[sg] = segs
    R, L = cotes[-1], cotes[1]
    RA, RB, LA, LB = R[0][1], R[-1][-1], L[0][1], L[-1][-1]
    bout_B = _creux(RB, LB, NB, creux) if lb else ('L', RB, LB)
    bout_A = _creux(LA, RA, NA, creux) if la else ('L', LA, RA)
    cont = _contour(R+[bout_B]+[_rev(s) for s in reversed(L)]+[bout_A])
    g.curves.append(cont); g.skel.append(('L', A, B))
    g.parts.append(('curve', [cont], [e_ for k, e_ in (('0', (RA, LA)), ('1', (RB, LB))) if k in hide]))
    return Line(A, B, w, None, cutA, cutB)                       # la géométrie du trait droit, pour les jonctions


def _fut(g, x, y0, y1, w=None, libre='01', hide='', ext=(0, 0)):
    """Fût du ciseau, vertical dans l'espace droit, coupé à l'horizontale ; libre : ses bouts qui s'évasent."""
    w = g.C.w if w is None else w
    A, B = g.f((x, y0)), g.f((x, y1))
    return _trait_c(g, A, B, w, (A, (1.0, 0.0)), (B, (1.0, 0.0)), libre, hide, ext)


def _bras(g, x0, x1, y, w=None, libre='1', hide='', ext=(0, 0)):
    """Barre ou bras du ciseau, coupé à la verticale ; libre : ses bouts qui s'évasent (le bras d'un E : '1').
    ext : -1 = le bout ne s'évase que vers le bas, +1 = vers le haut. Un bras posé sur une ligne (le haut du E et du T
    sur la capitale, le pied du L sur la ligne de base) garde ce bord droit : il s'évase vers l'intérieur de la lettre."""
    w = g.C.w if w is None else w
    A, B = g.f((x0, y)), g.f((x1, y))
    return _trait_c(g, A, B, w, (A, g.C.vdir), (B, g.C.vdir), libre, hide, ext)


def _diag_c(g, pb, ab, pt_, at, w, libre='', u=(1.0, 0.0), hide='', cb=None, ct=None):
    """Diagonale du ciseau entre deux repères (mêmes ancrages que diag) ; ses bouts libres s'évasent.
    cb='perp' : le bout de départ est coupé en travers du trait (le drapeau du 1)."""
    B_, T_ = g.f(pb), g.f(pt_)
    cB, cT, _, _ = _diag_geom(B_, ab, T_, at, w, u)
    cutB = (cB, left(unit(sub(cT, cB)))) if cb == 'perp' else (cb if cb is not None else (B_, u))
    cutT = (cT, left(unit(sub(cT, cB)))) if ct == 'perp' else (ct if ct is not None else (T_, u))
    return _trait_c(g, cB, cT, w, cutB, cutT, libre, hide)


def _zig_c(g, pts, w, libre, first='l', last='r', u=(1.0, 0.0), perp=False):
    """Comme zig (les diagonales partagent leurs pointes, coupées à plat) ; libre : un code par diagonale.
    perp : les bouts LIBRES du premier et du dernier trait sont coupés en travers (un chevron : coupés le long de u,
    parallèles à la pointe, ils feraient des coins aigus — des barbelures)."""
    P = [g.f(p) for p in pts]; n = len(P)
    Fw = [w*1.1]*n
    for _ in range(10):
        geo = []
        for i in range(n-1):
            B = P[i] if i == 0 else add(P[i], mul(u, Fw[i]/2))
            T = P[i+1] if i == n-2 else sub(P[i+1], mul(u, Fw[i+1]/2))
            geo.append((B, first if i == 0 else 'r', T, last if i == n-2 else 'l'))
        es = [_diag_geom(B, a0, T, a1, w, u) for B, a0, T, a1 in geo]
        for j in range(1, n-1):
            Fw[j] = max(es[j-1][3], es[j][2])
    out = []
    for i, ((B, a0, T, a1), lib) in enumerate(zip(geo, libre)):
        cb_ = 'perp' if perp and i == 0 and '0' in lib else None
        ct_ = 'perp' if perp and i == len(geo)-1 and '1' in lib else None
        out.append(_diag_c(g, F(B), a0, F(T), a1, w, lib, u, cb=cb_, ct=ct_))
    return out


def _une_cubique(cx, cy, rx, ry, k, a, b):
    """L'arc de a à b (≤ 60°) en UNE cubique (espace droit) : même nombre de points à toutes les graisses, quel que
    soit le quart d'ovale où tombe l'évasement (sinon la police ne s'interpole plus : contrôle FIDÉLITÉ)."""
    Q = super_arc(cx, cy, rx, ry, k, a, b)
    P0, P3 = Q[0][0], Q[-1][3]
    t0, t1 = unit(sub(Q[0][1], Q[0][0])), unit(sub(Q[-1][3], Q[-1][2]))
    th = math.acos(max(-1.0, min(1.0, dot(t0, t1))))
    L = dist(P0, P3)/2/max(math.sin(th/2), 1e-6)*4/3*math.tan(th/4) if th > 1e-6 else dist(P0, P3)/3
    return P0, add(P0, mul(t0, L)), sub(P3, mul(t1, L)), P3


def arc_c(g, sk, cx, cy, rx, ry, a0, a1, k, w, debut=False, fin=False):
    """Arc d'un trait du ciseau : il s'évase vers son début et/ou sa fin quand ce bout est libre. L'évasement couvre
    un angle FIXE ("evase_angle", 28° par défaut ; 50° pour un fût creusé) : sa longueur suit le rayon, donc le trait."""
    e, e0, lg, forme, creux = ev_reg(g.C)
    # sur une courbe, l'évasement entre aussi dans la contre-forme : plus doux que sur un fût
    fl = 0.7*(e*w/2+e0) if (e or e0) else 0.0
    loi_w = (lambda a: sk.largeur(a)) if isinstance(sk, SkC) and sk.actif() else (lambda a: w)
    if fl <= 0 or not (debut or fin):
        if sk.ws is None and sk.cur is not None: sk.ws = [w]*(len(sk.segs)+1); sk.wc = w
        return sk.arc(cx, cy, rx, ry, a0, a1, k)
    sgn = 1 if a1 >= a0 else -1
    phi = g.C.P.get('evase_angle', 50.0 if lg == 'continu' else 28.0)
    a_d = a0+sgn*phi if debut else a0
    a_f = a1-sgn*phi if fin else a1
    if debut:
        P0, c1, c2, P3 = _une_cubique(cx, cy, rx, ry, k, a0, a_d)
        if sk.cur is None: sk.move(*P0, w=loi_w(a0)+2*fl)
        elif sk.ws is None: sk.ws = [w]*(len(sk.segs)+1); sk.wc = w
        sk.curve(c1, c2, P3, loi_w(a_d))
    elif sk.ws is None:
        if sk.cur is None: sk.move(*super_arc(cx, cy, rx, ry, k, a0, a0+sgn)[0][0], w=loi_w(a0))
        else: sk.ws = [w]*(len(sk.segs)+1); sk.wc = w
    sk.arc(cx, cy, rx, ry, a_d, a_f, k)
    if fin:
        P0, c1, c2, P3 = _une_cubique(cx, cy, rx, ry, k, a_f, a1)
        sk.curve(c1, c2, P3, loi_w(a1)+2*fl)
    return sk


def _courbe_c(g, sk, w=None, c0=None, c1=None, libre='', hide=''):
    """Trait courbe du ciseau : comme stroke, mais un bout libre est coupé en creux (l'évasement est dans sk)."""
    w = g.C.w if w is None else w
    e, e0, lg, forme, creux = ev_reg(g.C)
    if sk.ws is None: sk.ws = [w]*(len(sk.segs)+1); sk.wc = w
    st = Stroke(sk, w, None if sk.closed else g._cut(c0, sk.segs[0][1]), None if sk.closed else g._cut(c1, sk.segs[-1][-1]))
    R, L = st.R, st.L
    RA, LA, RB, LB = R[0][1], L[0][1], R[-1][-1], L[-1][-1]
    s0, s1 = sk.segs[0], sk.segs[-1]
    tA, tB = unit(sub(s0[2], s0[1])), unit(sub(s1[-1], s1[-2]))
    kk = creux if (e or e0) else 0.0
    bout_B = _creux(RB, LB, mul(tB, -1), kk) if '1' in libre else ('L', RB, LB)
    bout_A = _creux(LA, RA, tA, kk) if '0' in libre else ('L', LA, RA)
    cont = _contour(R+[bout_B]+[_rev(s) for s in reversed(L)]+[bout_A])
    g.curves.append(cont); g.skel += list(sk.segs)
    g.parts.append(('curve', [cont], [st.ends[int(k)] for k in hide]))
    return st


# Les chiffres elzéviriens, à la demande (CSS font-variant-numeric: oldstyle-nums) : build.py écrit la fonction onum.
FONCTIONS = {"onum": [(c, c+".onum") for c in ("zero", "one", "two", "three", "four",
                                               "five", "six", "seven", "eight", "nine")]}


def ligne_c(g, sk, x, y, w):
    """Une droite qui finit par un bout LIBRE du ciseau : elle file à plein trait, puis s'évase sur sa fin (une cubique
    droite dont la largeur passe en douceur au bout évasé). Le bout se coupe ensuite en travers, en creux (courbe_c)."""
    e, e0, lg, forme, creux = ev_reg(g.C)
    fl = e*w/2+e0 if (e or e0) else 0.0
    q0 = sk.cur; q1 = g.f((x, y)); d = unit(sub(q1, q0)); L = dist(q0, q1)
    Lf = (L/2 if lg == 'continu' else min(lg*w, 0.6*L))
    m = sub(q1, mul(d, Lf))
    sk.lineF(m, w) if sk.ws is not None else sk.lineF(m)
    if sk.ws is None: sk.ws = [w]*(len(sk.segs)+1); sk.wc = w
    sk._add(('C', m, add(m, mul(d, Lf/3)), add(m, mul(d, 2*Lf/3)), q1), w+2*fl)
    return sk


def depart_c(g, x0, y0, x1, y1, w, pans=False):
    """Un trait qui COMMENCE par un bout libre du ciseau sur une droite (la taille du 3 et du ß) : évasé au départ, il
    rejoint le plein trait par une cubique droite, puis file jusqu'à (x1, y1). Rend le squelette, à poursuivre."""
    e, e0, lg, forme, creux = ev_reg(g.C)
    fl = e*w/2+e0 if (e or e0) else 0.0
    sk = g.sk(); q0, q1 = g.f((x0, y0)), g.f((x1, y1)); d = unit(sub(q1, q0)); L = dist(q0, q1)
    Lf = min((L/2 if lg == 'continu' else lg*w), 0.6*L)
    m = add(q0, mul(d, Lf))
    sk.moveF(q0); sk.ws = [w+2*fl]; sk.wc = w+2*fl
    if pans: sk.lineF(m, w)                                   # un départ droit : le bout peut alors se couper sur un repère
    else: sk._add(('C', q0, add(q0, mul(d, Lf/3)), add(q0, mul(d, 2*Lf/3)), m), w)
    sk.lineF(q1, w)
    return sk


def onglet(g, x0, x1, y, w, cutA, cutB, libre, ext):
    """Barre du ciseau dont un bout est coupé le long d'un bord (point, direction) : la jonction en onglet du z."""
    A, B = g.f((x0, y)), g.f((x1, y))
    return _trait_c(g, A, B, w, cutA or (A, g.C.vdir), cutB or (B, g.C.vdir), libre, '', ext)


def prof_point(g):
    """Le creux d'un côté de point, de virgule, d'apostrophe : celui de la coupe d'un bout libre (creux × la largeur
    du bout évasé, w + 2 fl) — proportionné au trait, le même partout."""
    e, e0, lg, forme, creux = ev_reg(g.C); w = g.C.w
    return creux*(w+2*(e*w/2+e0)) if (e or e0) else 0.0


def _poly_creux(g, pts, profs):
    """Polygone du ciseau (sens anti-horaire) : le côté i est creusé de profs[i] unités vers l'intérieur, en son
    milieu (le léger creux des coupes) ; 0 : côté droit."""
    Q = [g.f(p) for p in pts]; n = len(Q)
    cg = (sum(q[0] for q in Q)/n, sum(q[1] for q in Q)/n)
    segs = []
    for i in range(n):
        P0, P1 = Q[i], Q[(i+1) % n]
        nrm = left(unit(sub(P1, P0)))
        if dot(nrm, sub(cg, mul(add(P0, P1), 0.5))) < 0: nrm = mul(nrm, -1)
        segs.append(_creux(P0, P1, nrm, profs[i]/dist(P0, P1)) if profs[i] > 0 else ('L', P0, P1))
    cont = _contour(segs)
    g.curves.append(cont); g.parts.append(('curve', [cont], []))


def point(g, cx, cy, dd, cale='centre'):
    """Le point (i j ä ö ü . : · ! ?), selon le style — "point" : "rond" | "losange" | "triangle" (l'interponct des
    inscriptions romaines, pointe en bas, coupée à plat comme celles du A et du V). Même haut et même bas que le rond."""
    f = g.C.P.get('point', 'rond')
    # un losange ou un triangle pèse moins qu'un rond de même hauteur : on les élargit (même encre, à l'œil)
    if f == 'losange':
        # le losange choisi (Q5 : B), un peu plus haut que le rond : il s'aligne par le HAUT sur le point du i et du
        # j, par le BAS sur la ligne (. : ! ?), par son centre ailleurs (·)
        a, b = 0.74*dd, 0.58*dd
        cy = cy+{'haut': dd/2-b, 'bas': b-dd/2, 'centre': 0.0}[cale]
        # RETOUR (« des arrondis vers l'intérieur … dans le plus … mais pas dans le point ») : le point est taillé du
        # même geste que les bouts de trait — chaque côté du losange creusé du creux des coupes
        _poly_creux(g, [(cx-a, cy), (cx, cy-b), (cx+a, cy), (cx, cy+b)], [prof_point(g)]*4)
    elif f == 'triangle':
        a, t, h = 0.80*dd, 0.10*dd, 0.56*dd
        g.poly([(cx-a, cy+h), (cx-t, cy-h), (cx+t, cy-h), (cx+a, cy+h)])
    else:
        g.dot(cx, cy, dd/2, KC)


Glyph.fut, Glyph.bras, Glyph.diag_c, Glyph.zig_c, Glyph.courbe_c = _fut, _bras, _diag_c, _zig_c, _courbe_c
Glyph.sk = lambda self: _sk_c(self)
Glyph.ring = _ring_c
Glyph.band_c = _band_c


def build_glyphs(C):
    w, W = C.w, C.W
    X, CAP, ASC, DSC, ov, ovc = C.X, C.CAP, C.ASC, C.DSC, C.ov, C.ovc
    sq, sqc, fw = C.sq, C.sqc, C.fw
    G = C.glyph
    vd = C.vdir
    var = variantes.acces(C.P, VARIANTES, __name__)          # var('a') -> la forme choisie par le style (ou la forme par défaut)

    # ======================================================================== BAS DE CASSE
    top, bot = X+ov-w/2, -ov+w/2            # squelette des rondes : dépassent les repères de `ov`
    cy = X/2; ry = (top-bot)/2

    # --- la panse de référence : o. Tout ce qui est rond en bas de casse en dérive.
    c_o = C.cnt(340, 1.3)
    rx_o = (c_o+w)/2; cx_o = rx_o+w/2
    g = G('o', 0x6F, sb=('R', 'R'), ax=cx_o); g.ring(cx_o, cy, rx_o, ry, w, sq)

    rx = (0.90*c_o+w)/2; cx = rx+w/2
    g = G('c', 0x63, sb=('R', 0.55), ax=cx)
    sk = g.sk(); arc_c(g, sk, cx, cy, rx, ry, 40, 320, sq, w, debut=True, fin=True); g.courbe_c(sk, w, libre='01')

    # --- e : UN geste (montée droite, tour de la panse, terminaison) + la barre.
    #     Le bas de la barre et le départ du trait sont sur le même repère : coin net, sans raccord.
    def e_parts(g, x_off):
        rx = (0.94*c_o+w)/2; cx = x_off+rx+w/2
        y_bb = cy-4-0.52*(w-24)                       # repère : dessous de la barre (descend quand ça grossit)
        yb = y_bb+w/2
        # LA COURBE DU BAS A LA MÊME AMPLITUDE À TOUTES LES GRAISSES (35° à 40° sous l'horizontale, comme le c) : si la bouche
        # s'ouvrait davantage en gras, le bas du e s'arrêterait trop tôt et la lettre perdrait son retour. Le blanc de la
        # bouche se gagne ailleurs : la barre descend moins vite. Loi droite en w : une loi coudée ne s'interpole pas.
        a_t = -(35+0.05*(w-24))
        sk = g.sk().move(cx+rx, y_bb, w).line(cx+rx, cy, w); arc_c(g, sk, cx, cy, rx, ry, 0, 360+a_t, sq, w, fin=True)
        st = g.courbe_c(sk, w, c0='h', libre='1')
        inner = st.ends[0][1]
        g.seg((cx-rx, yb), (cx+rx, yb), w, 'v', ((inner[0]+OVH, inner[1]), vd), hide='01')
        C.apertures['bouche du e'] = y_bb-max(st.ends[1][0][1], st.ends[1][1][1])
        return cx
    g = G('e', 0x65, sb=('R', 0.7)); g.ax = e_parts(g, 0)

    # --- n h m u r : fûts + arches. L'arche est une demi-panse née DANS le fût (même épaisseur).
    c_n = C.cnt(262, 1.1)
    x0 = w/2; x1 = x0+w+c_n
    rxn = (x1-x0)/2
    spring = top-1.15*rxn                              # repère : naissance des arches
    spring_u = bot+1.15*rxn                            # son symétrique pour le u

    def arch(g, xa, xb):
        # CISEAU : l'arche finit DANS la jambe ; la jambe est un fût du ciseau, évasé au pied
        sk = g.sk().move(xa, spring).arc((xa+xb)/2, spring, (xb-xa)/2, top-spring, 180, 0, sq).line(xb, spring-0.4*w)
        g.stroke(sk, w, hide='01')
        return g.fut(xb, 0, spring, libre='0', hide='1')
    g = G('n', 0x6E, sb=('S', 0.92)); g.fut(x0, 0, X); arch(g, x0, x1)
    g = G('h', 0x68, sb=('S', 0.92)); g.fut(x0, 0, ASC); arch(g, x0, x1)
    c_m = 0.84*c_n; xm1 = x0+w+c_m; xm2 = xm1+w+c_m
    g = G('m', 0x6D, sb=('S', 0.92)); g.fut(x0, 0, X); arch(g, x0, xm1); arch(g, xm1, xm2)
    c_u = 0.96*c_n; xu1 = x0+w+c_u
    g = G('u', 0x75, sb=(0.92, 'S'))
    g.fut(x0, spring_u, X, libre='1', hide='0')
    g.stroke(g.sk().move(x0, spring_u+0.4*w).line(x0, spring_u).arc((x0+xu1)/2, spring_u, (xu1-x0)/2, spring_u-bot, 180, 360, sq),
             w, hide='01')
    g.fut(xu1, 0, X)
    rxr = 0.90*rxn
    g = G('r', 0x72, sb=('S', 0.3)); g.fut(x0, 0, X)
    sk = g.sk().move(x0, spring, w); arc_c(g, sk, x0+rxr, spring, rxr, top-spring, 180, 42, sq, w, fin=True)
    g.courbe_c(sk, w, libre='1', hide='0')

    # --- b d p q g : fût + panse de référence. Le bord de la panse est tangent au fût, côté intérieur.
    c_b = 0.95*c_o; rxb = (c_b+w)/2
    for name, uni, left_stem, y0_, y1_ in (('b', 0x62, True, 0, ASC), ('d', 0x64, False, 0, ASC),
                                           ('p', 0x70, True, DSC, X), ('q', 0x71, False, DSC, X)):
        if left_stem:
            xs = w/2; cxb = xs+rxb
            g = G(name, uni, sb=('S', 'R'), ax=cxb)
        else:
            cxb = rxb+w/2; xs = cxb+rxb
            g = G(name, uni, sb=('R', 'S'), ax=cxb)
        # le bout du fût qui touche la panse ne s'évase que vers l'extérieur (b : pied à gauche ; d : pied à droite ;
        # p : tête à gauche ; q : tête à droite)
        ext_ = {'b': (-1, 0), 'd': (1, 0), 'p': (0, -1), 'q': (0, 1)}[name]
        g.ring(cxb, cy, rxb, ry, w, sq); g.fut(xs, y0_, y1_, ext=ext_)
    # --- g : deux formes, choisies par le style — "variantes": {"g": "deux-etages"} (voir VARIANTES en tête de fichier).
    if var('g') == 'deux-etages':
        # deux étages : un ŒIL (petit anneau) posé sur la hauteur d'x, une BOUCLE (anneau large) qui descend jusqu'aux
        # descendantes, un LIEN à gauche et une OREILLE à plat. Quatre traits horizontaux s'empilent entre la ligne des
        # descendantes et la hauteur d'x : les trois blancs (œil, gorge, boucle) cèdent chacun leur part quand le trait
        # grossit, et le haut de la boucle remonte au-dessus de la ligne de base.
        y_ob = 0.34*X+w/2                                      # axe du bas de l'œil : son bord bas reste à 0,34 X
        gorge = C.cnt(82, 0.52)                                # le blanc entre l'œil et la boucle (100 u en maigre, 50 en gras)
        y_bt = y_ob-w-gorge; y_bb = DSC-ov+w/2                 # axes du haut et du bas de la boucle
        rx_bg = (C.cnt(326, 1.7)+w)/2; cx_bg = rx_bg+w/2       # la boucle : large comme le o en maigre, elle se resserre en gras
        rx_oe = (0.80*c_b+w)/2; cx_oe = w/2+rx_oe+0.60*(rx_bg-rx_oe)   # l'œil, plus étroit, un peu à gauche de l'axe de la boucle
        cy_oe = (top+y_ob)/2; ry_oe = (top-y_ob)/2
        g = G('g', 0x67, sb=('R', 0.8), ax=cx_oe)
        g.ring(cx_oe, cy_oe, rx_oe, ry_oe, w, sq)
        g.ring(cx_bg, (y_bt+y_bb)/2, rx_bg, (y_bt-y_bb)/2, w, sq)
        # le lien : un demi-ovale qui part du point bas de l'œil et arrive au sommet de la boucle, tangent aux deux
        # (deux quarts de même hauteur, un centre sur chaque axe) ; ses deux bouts sont cachés dans les anneaux.
        y_ln = (y_ob+y_bt)/2; ry_ln = (y_ob-y_bt)/2; rx_ln = 0.60*rx_oe
        g.stroke(g.sk().arc(cx_oe, y_ln, rx_ln, ry_ln, 90, 180, sq).arc(cx_bg, y_ln, rx_ln+cx_bg-cx_oe, ry_ln, 180, 270, sq),
                 w, hide='01')
        # l'oreille : une barre dont le haut est sur la hauteur d'x ; elle part de l'axe de l'œil (là où il passe à la
        # hauteur de son axe à elle) et va jusqu'à la largeur du o. En gras elle dépasse la boucle : c'est elle qui
        # tient la lettre suivante à distance, et le crochet d'un j ou d'un y passe sous elle sans toucher la boucle.
        g.bar(x_sur_ovale(cx_oe, cy_oe, rx_oe, ry_oe, sq, X-w/2), 2*rx_o+w, X-w/2, hide='0')
        C.apertures['gorge du g'] = gorge
    else:
        # simple (défaut) : la panse et le fût du q ; le fût finit par un grand crochet sous la panse.
        cxg = rxb+w/2; xs = cxg+rxb
        g = G('g', 0x67, sb=('R', 'S'), ax=cxg)
        g.ring(cxg, cy, rxb, ry, w, sq)
        rh = (xs-0.3*w)/2; yh = -0.02*X; ryh = yh-(DSC-ov+w/2)
        g.fut(xs, yh, X, libre='1', hide='0', ext=(0, 1))
        sk = g.sk().move(xs, yh+0.4*w, w).line(xs, yh, w); arc_c(g, sk, xs-rh, yh, rh, ryh, 0, -152, sq, w, fin=True)
        g.courbe_c(sk, w, libre='1', hide='0')

    # --- a : deux formes, choisies par le style — "variantes": {"a": "un-etage"} (voir VARIANTES en tête de fichier).
    if var('a') == 'un-etage':
        # un étage : la panse et le fût du d — le même anneau, tangent au fût côté intérieur — avec le fût arrêté à la
        # hauteur d'x comme celui du q. Même largeur que b d p q : la lettre entre dans leur famille.
        cxa = rxb+w/2; xsa = cxa+rxb
        g = G('a', 0x61, sb=('R', 'S'), ax=cxa)
        g.ring(cxa, cy, rxb, ry, w, sq); g.stem(xsa, 0, X)
    else:
        # deux étages (défaut) : fût + épaule d'UN geste, puis une petite panse tangente au fût (comme le d, en plus petit).
        c_ab = C.cnt(200, 1.3)
        xs = w+c_ab+w/2
        rx_b = (c_ab+w)/2; ybt = 0.60*X+0.3*C.dw-w/2            # le haut de la panse monte un peu en gras (garde la contre-forme)
        g = G('a', 0x61, sb=(0.8, 'S'), ax=xs/2+w/4)
        g.ring(xs-rx_b, (ybt+bot)/2, rx_b, (ybt-bot)/2, w, sq)
        x_end = 0.9*w; a_end = 150-14*fw                       # l'épaule s'enroule un peu moins en gras
        rx_s = (xs-x_end)/(1-math.cos(math.radians(a_end))); ry_s = 0.9*rx_s
        g.fut(xs, 0, top-ry_s, libre='0', hide='1', ext=(1, 0))
        sk = g.sk().move(xs, top-ry_s-0.4*w, w).line(xs, top-ry_s, w)
        arc_c(g, sk, xs-rx_s, top-ry_s, rx_s, ry_s, 0, a_end, sq, w, fin=True)
        st = g.courbe_c(sk, w, libre='1', hide='0')
        C.apertures['gorge du a'] = min(st.ends[1][0][1], st.ends[1][1][1])-(ybt+w/2)

    # --- s : petite panse, épine, grande panse — un seul geste.
    def s_shape(g, top_, bot_, c_bottom, ww, k):
        rx_b = (c_bottom+ww)/2; cx_b = rx_b+ww/2
        a_top = 34-22*fw
        ct, rx_t, ry_t, cb, ry_b = s_geometry(cx_b, top_, bot_, rx_b, k, a_top)
        sk = g.sk(); arc_c(g, sk, ct[0], ct[1], rx_t, ry_t, a_top, 270-16, k, ww, debut=True)
        arc_c(g, sk, cb[0], cb[1], rx_b, ry_b, 90-16, -146-22*fw, k, ww, fin=True)
        g.courbe_c(sk, ww, libre='01')
        return cx_b
    g = G('s', 0x73, sb=(0.6, 0.6)); g.ax = s_shape(g, top, bot, C.cnt(230, 1.2), w, sq)

    # --- ß (Eszett) : un fût du ciseau (pied évasé), une arche qui passe à l'ascendante et redescend en petite panse,
    #     finie DANS la grande panse ; la grande panse est celle du 3 (taille, rond, bout bas évasé en creux).
    #     (En Suisse on écrit « ss » ; le ß est là pour les textes d'Allemagne et d'Autriche.)
    xss = w/2; top_ss = ASC+ov-w/2; y_ws = 0.58*X+0.2*C.dw          # y_ws : la taille, où les deux panses se rejoignent
    rxu_ss = 0.5*(0.74*c_o+w); rxl_ss = 0.5*(0.80*c_o+w)
    ryu_ss = (top_ss-y_ws)/2; cyu_ss = (top_ss+y_ws)/2
    # le bout évasé de la grande panse passe sous elle, près du bas : la panse remonte d'autant (mesuré : 1,6 u en
    # maigre, 2,5 u en gras), pour que le point le plus bas reste sur le dépassement des rondes
    ryl_ss = (y_ws-bot-(0.08+0.028*w))/2; cxl_ss = xss+rxu_ss       # même axe pour les deux panses, comme le 3
    g = G('germandbls', 0xDF, sb=('S', 'R'))
    g.fut(xss, 0, cyu_ss, libre='0', hide='1')
    g.stroke(g.sk().move(xss, cyu_ss-0.4*w).line(xss, cyu_ss).arc(xss+rxu_ss, cyu_ss, rxu_ss, ryu_ss, 180, -90, sq), w, hide='01')
    sk = depart_c(g, cxl_ss-0.30*rxl_ss, y_ws, cxl_ss, y_ws, w)        # la taille, comme celle du 3 : un petit bout libre
    arc_c(g, sk, cxl_ss, y_ws-ryl_ss, rxl_ss, ryl_ss, 90, -108, sq, w, fin=True)     # finit avant le fût : un ß, pas un B
    g.courbe_c(sk, w, libre='01')

    # --- f t j : fût + crochet (quart de cercle), d'un seul geste ; barre posée dessus.
    rin = 62-0.12*C.dw; r = rin+w/2
    xf = 0.55*w+30+w/2; cyf = ASC+ov-w/2-r
    g = G('f', 0x66, sb=(0.35, 0.22))
    g.fut(xf, 0, cyf, libre='0', hide='1')                              # CISEAU : pied évasé ; crochet évasé en creux
    sk = g.sk().move(xf, cyf-0.4*w, w).line(xf, cyf, w); arc_c(g, sk, xf+r, cyf, r, r, 180, 40, sq, w, fin=True)
    g.courbe_c(sk, w, libre='1', hide='0')
    g.bras(0, xf+w/2+0.72*w+52, X-w/2, libre='01', ext=(-1, -1))      # la barre pend sous la hauteur d'x : évasée vers le bas
    xt = 0.45*w+26+w/2; ttop = X+(ASC-X)*0.6; cyt = bot+r
    # --- t : deux formes — "variantes": {"t": "droit"}. La barre ne change pas.
    if var('t') == 'droit':
        g = G('t', 0x74, sb=(0.35, 0.35)); g.stem(xt, 0, ttop)
    else:
        g = G('t', 0x74, sb=(0.35, 0.3))
        g.fut(xt, cyt, ttop, libre='1', hide='0')
        sk = g.sk().move(xt, cyt+0.4*w, w).line(xt, cyt, w); arc_c(g, sk, xt+r, cyt, r, r, 180, 322, sq, w, fin=True)
        g.courbe_c(sk, w, libre='1', hide='0')
    g.bras(0, xt+w/2+0.66*w+48, X-w/2, libre='01', ext=(-1, -1))
    dd = C.P.get('dot', 1.15)*w
    ydot = ASC-dd/2+ov*0.5
    xj = 2*r+0.1*w; cyj = DSC-ov+w/2+r
    g = G('j', 0x6A, lref=xj-w/2)
    g.fut(xj, cyj, X, libre='1', hide='0')
    sk = g.sk().move(xj, cyj+0.4*w, w).line(xj, cyj, w); arc_c(g, sk, xj-r, cyj, r, r, 0, -155, sq, w, fin=True)
    g.courbe_c(sk, w, libre='1', hide='0')
    point(g, xj, ydot, dd, 'haut')
    g = G('i', 0x69); g.fut(w/2, 0, X); point(g, w/2, ydot, dd, 'haut')
    g = G('dotlessi', 0x131); g.fut(w/2, 0, X)
    # --- l : deux formes — "variantes": {"l": "pied"}.
    if var('l') == 'pied':
        # le pied du t : même rayon, même angle d'arrêt, même coupe ; seul le fût monte jusqu'à l'ascendante
        # CISEAU : le fût du ciseau (tête évasée) et le crochet du t (même rayon, même arrêt, bout évasé en creux)
        g = G('l', 0x6C, sb=('S', 0.3)); g.fut(w/2, cyt, ASC, libre='1', hide='0')
        sk = g.sk().move(w/2, cyt+0.4*w, w).line(w/2, cyt, w); arc_c(g, sk, w/2+r, cyt, r, r, 180, 322, sq, w, fin=True)
        g.courbe_c(sk, w, libre='1', hide='0')
    else:
        g = G('l', 0x6C); g.fut(w/2, 0, ASC)

    # --- k : fût ; le bras part du fût ; la jambe part du bras (son bout est caché dans le bras).
    def k_like(g, ww, htop, Wk, y_low, y_leg, stem_top):
        st = g.fut(ww/2, 0, stem_top, ww)
        e0 = (st.xat(y_low, 'e'), y_low)                     # repère : le dessous du bras sort du fût ici
        a_, b_ = g.f(F(e0)), g.f((Wk, htop)); nb = mul(left(unit(sub(b_, a_))), ww/2)   # le bras, défini par son bord
        A_, B_ = add(a_, nb), add(b_, nb)
        arm = _trait_c(g, A_, B_, ww, ((e0[0]-0.35*ww, y_low), vd), g._cut(('h', htop), B_), '1', hide='0')
        J = (arm.xat(y_leg), y_leg)
        g.diag_c((Wk+0.1*ww, 0), 'r', F(J), 'c', ww, '0', ct=arm.cline, hide='1')
    g = G('k', 0x6B, sb=('S', 'D')); k_like(g, w, X, 255+1.1*w, 0.20*X, 0.47*X, ASC)

    # --- v w x y z : diagonales. Deux diagonales qui se rejoignent partagent le même bout (sommet plat d'un trait).
    Wv = 300+1.05*w
    g = G('v', 0x76, sb=('D', 'D'), ax=Wv/2)
    g.zig_c([(0, X), (Wv/2, 0), (Wv, X)], w, ['0', '1'])
    Ww = 2*(262+0.82*w)-1.0*w
    g = G('w', 0x77, sb=('D', 'D'), ax=Ww/2)
    a1 = Ww*0.27
    g.zig_c([(0, X), (a1, 0), (Ww/2, X), (Ww-a1, 0), (Ww, X)], w, ['0', '', '', '1'])
    Wx = 290+0.98*w
    g = G('x', 0x78, sb=('D', 'D'), ax=Wx/2)
    g.diag_c((0, 0), 'l', (Wx, X), 'r', w, '01'); g.diag_c((Wx, 0), 'r', (0, X), 'l', w, '01')
    # --- y : deux formes, choisies par le style — "variantes": {"y": "queue-courbe"} (voir VARIANTES en tête de fichier).
    if var('y') == 'queue-courbe':
        # queue courbe : la branche droite du v descend sous la ligne puis tourne à gauche par le CROCHET DU J — même
        # rayon, même hauteur de centre, même angle d'arrêt, même coupe en travers. Le crochet part du point de son
        # cercle où la tangente a la pente de la branche : la droite et l'arc font un seul geste, sans coude.
        g = G('y', 0x79, sb=('D', 'D'), ax=Wv/2)
        cBq, cTq, _, _ = _diag_geom(g.f((Wv/2, 0)), 'c', g.f((Wv, X)), 'r', w)
        axe_q = Line(cBq, cTq, w)                                           # axe de la branche droite du v (espace final)
        droit = lambda q: (q[0]-(q[1]-C.pivot)*C.t, q[1])                   # le même point avant la pente (espace droit)
        hq, bq = droit(cTq), droit(cBq)
        uq = unit(sub(bq, hq))                                              # sens du tracé : vers le bas, à gauche
        phq = math.atan2(-uq[0], -uq[1])                                    # angle de la branche avec la verticale
        yTq = cyj-r*math.sin(phq); xTq = hq[0]+(yTq-hq[1])*uq[0]/uq[1]      # point de tangence, sur l'axe de la branche
        g.stroke(g.sk().move(*hq).line(xTq, yTq).arc(xTq-r*math.cos(phq), cyj, r, r, -math.degrees(phq), -155), w, c0='h')
        g.diag((Wv/2, 0), 'c', (0, X), 'l', w, cb=axe_q.cline, hide='0')
    else:
        # queue droite (défaut) : la branche droite du v file tout droit jusqu'à la ligne des descendantes.
        g = G('y', 0x79, sb=('D', 'D'), ax=Wv/2)
        cB, cT, _, _ = _diag_geom(g.f((Wv/2, 0)), 'c', g.f((Wv, X)), 'r', w)
        rt = Line(cB, cT, w)                                                    # axe de la branche droite du v
        p_dsc = (rt.xat(DSC), DSC)
        Pd, Pt = g.f(F(p_dsc)), g.f(F(rt.b))
        long_ = _trait_c(g, Pd, Pt, w, g._cut(('h', DSC), Pd), g._cut(('h', X), Pt), '01')
        g.diag_c((Wv/2, 0), 'c', (0, X), 'l', w, '1', cb=long_.cline, hide='0')
    Wz = 268+0.92*w
    g = G('z', 0x7A, sb=(0.5, 0.5))
    # JONCTION EN ONGLET (retour de la personne : « il y a pas de lien entre les barres horizontales et la diagonale
    # dans les coins ») : le bout de la barre est coupé le long du bord EXTÉRIEUR de la diagonale — une seule arête dans
    # le coin, sans fente ni décrochement. La même jonction pour Z, 7 (et le 2, dont la base l'avait déjà).
    dg = g.diag((0, 0), 'l', (0.97*Wz, X), 'r', w)
    onglet(g, 0.03*Wz, 0.97*Wz, X-w/2, w, None, dg.rline, '0', (-1, 0))
    onglet(g, 0, Wz, w/2, w, dg.lline, None, '1', (0, 1))

    # --- œ : le o et le e partagent leur trait commun.
    g = G('oe', 0x153, sb=('R', 0.62))
    g.ring(cx_o, cy, rx_o, ry, w, sq); e_parts(g, 2*rx_o)

    # ======================================================================== CAPITALES
    topC, botC = CAP+ovc-W/2, -ovc+W/2
    cyC = CAP/2; ryC = (topC-botC)/2
    # PROPORTIONS DES CAPITALES — "capitales" : "romaines" (les largeurs des inscriptions : O rond, A V M N larges, L E F
    # S B P R étroits ; celles de la base), "regulieres" (largeurs voisines), "adoucies" (à mi-chemin). Esquisse du tour 1.
    kc = {'romaines': 1.0, 'adoucies': 0.5, 'regulieres': 0.0}[C.P.get('capitales', 'romaines')]
    rv = lambda romaine, reguliere: reguliere+kc*(romaine-reguliere)
    bar_uc = CAP*0.5+0.25*W                              # repère : ligne des barres (H, E, G)

    c_H = C.cnt(393, 1.1, True)
    xh2 = W+c_H+W/2
    g = G('H', 0x48, 'uc'); g.fut(W/2, 0, CAP, W); g.fut(xh2, 0, CAP, W); g.bar(W/2, xh2, bar_uc, W)
    # --- I : deux formes — "variantes": {"I": "empattements"}.
    if var('I') == 'empattements':
        WI = 0.26*CAP+1.3*W                                  # deux barres du trait des capitales, le fût au milieu
        g = G('I', 0x49, 'uc', ax=WI/2); g.stem(WI/2, 0, CAP, W); g.bar(0, WI, CAP-W/2, W); g.bar(0, WI, W/2, W)
    else:
        g = G('I', 0x49, 'uc'); g.fut(W/2, 0, CAP, W)

    def arm(c): return W+c+0.45*C.dW                     # les bras s'allongent quand ça grossit
    g = G('E', 0x45, 'uc', ('S', 0.42)); g.stem(W/2, 0, CAP, W)
    g.bras(W/2, arm(rv(220, 285)), CAP-W/2, W, ext=(0, -1)); g.bras(W/2, arm(rv(195, 255)), bar_uc, W)
    g.bras(W/2, arm(rv(240, 300)), W/2, W, ext=(0, 1))
    g = G('F', 0x46, 'uc', ('S', 0.36)); g.fut(W/2, 0, CAP, W, libre='0')
    g.bras(W/2, arm(rv(220, 285)), CAP-W/2, W, ext=(0, -1)); g.bras(W/2, arm(rv(195, 255)), bar_uc-0.3*W, W)
    g = G('L', 0x4C, 'uc', ('S', 0.2)); g.fut(W/2, 0, CAP, W, libre='1'); g.bras(W/2, arm(rv(205, 275)), W/2, W, ext=(0, 1))
    WT = 2*(rv(0.31, 0.34)*CAP+0.3*C.dW)+W
    g = G('T', 0x54, 'uc', (0.2, 0.2), ax=WT/2); g.bras(0, WT, CAP-W/2, W, libre='01', ext=(-1, -1)); g.fut(WT/2, 0, CAP, W, libre='0')

    # --- O C G Q : la panse capitale de référence.
    c_O = C.cnt(rv(640, 480), 1.3, True)
    rxO = (c_O+W)/2; cxO = rxO+W/2
    g = G('O', 0x4F, 'uc', ('R', 'R'), ax=cxO); g.ring(cxO, cyC, rxO, ryC, W, sqc)
    rx = (0.90*c_O+W)/2; cx = rx+W/2
    g = G('C', 0x43, 'uc', ('R', 0.5), ax=cx)
    sk = g.sk(); arc_c(g, sk, cx, cyC, rx, ryC, 40, 320, sqc, W, debut=True, fin=True); g.courbe_c(sk, W, libre='01')
    # G : le C qui remonte tout droit jusqu'au dessus de la barre ; la barre est sur la ligne des barres.
    rx = (0.95*c_O+W)/2; cx = rx+W/2
    g = G('G', 0x47, 'uc', ('R', 0.88), ax=cx)
    sk = g.sk(); arc_c(g, sk, cx, cyC, rx, ryC, 40, 360, sqc, W, debut=True); sk.line(cx+rx, bar_uc+W/2)
    st = g.courbe_c(sk, W, c1='h', libre='0')
    inner = st.ends[1][1]
    Ag, Bg = g.f((cx, bar_uc)), g.f((cx+rx, bar_uc))
    _trait_c(g, Ag, Bg, W, (Ag, vd), ((inner[0]+OVH, inner[1]), vd), '0', hide='1')     # la barre du G : bout gauche libre
    # Q : le O + une queue qui traverse la panse.
    g = G('Q', 0x51, 'uc', ('R', 'R'), ax=cxO); g.ring(cxO, cyC, rxO, ryC, W, sqc)
    a = math.radians(-58)
    # la queue file vers la droite et sous la ligne, comme celle des inscriptions (plus couchée que celle de la base) :
    # son bout évasé ne fait pas une forme de point au pied droit (contrôle FAUX POINT)
    Aq, Bq = g.f((cxO+rxO*math.cos(a), cyC+ryC*math.sin(a))), g.f((cxO+rxO*1.18, 0.22*DSC))
    _trait_c(g, Aq, Bq, W, (Aq, left(unit(sub(Bq, Aq)))), g._cut(('h', DSC/2), Bq), '1', hide='0')   # la queue : bout libre

    # --- D P R B : fût + panse d'un geste (barre, demi-ovale, barre). Les bouts entrent dans le fût.
    def bowl(g, stem, y_top, y_bot, c_in, kR, end_at_waist=False):
        ryb = (y_top-y_bot)/2; cyb = (y_top+y_bot)/2
        R = kR*c_in+W/2
        xc = W+c_in+W/2-R
        sk = g.sk().moveF((stem.xat(y_top, 'e')-OVH, y_top)).line(xc, y_top).arc(xc, cyb, R, ryb, 90, -90, sqc)
        if end_at_waist:
            return g.stroke(sk, W, c0='v', hide='01'), xc, R
        sk.lineF((stem.xat(y_bot, 'e')-OVH, y_bot))
        return g.stroke(sk, W, c0='v', c1='v', hide='01'), xc, R
    g = G('D', 0x44, 'uc', ('S', 'R')); st = g.stem(W/2, 0, CAP, W)
    bowl(g, st, CAP-W/2, W/2, C.cnt(470, 1.1, True), 0.62)
    ybP = 0.40*CAP
    c_P = C.cnt(rv(290, 345), 0.77, True)+0.2*C.dW
    g = G('P', 0x50, 'uc', ('S', 0.85)); st = g.fut(W/2, 0, CAP, W, libre='0')
    bowl(g, st, CAP-W/2, ybP+W/2, c_P, 0.56)
    # R : le P + une jambe ; le haut de la jambe est caché dans la barre basse de la panse.
    WR = W+c_P+W+0.25*W+25
    g = G('R', 0x52, 'uc', ('S', 'D')); st = g.fut(W/2, 0, CAP, W, libre='0')
    _, xcP, RP = bowl(g, st, CAP-W/2, ybP+W/2, c_P, 0.56)
    if var('R') == 'jambe-courbe':
        # "variantes": {"R": "jambe-courbe"} : la jambe part de l'AXE de la barre de la panse (bout caché), tourne d'un
        # quart et descend droit jusqu'à la ligne
        rl_ = 0.24*CAP; xl_ = WR-W/2-rl_
        x0_ = min(xl_-1, xcP-0.05*RP)                         # le départ reste DANS la barre droite de la panse, avant qu'elle ne tourne
        g.stroke(g.sk().move(x0_, ybP+W/2).line(xl_, ybP+W/2).arc(xl_, ybP+W/2-rl_, rl_, rl_, 90, 0, sqc).line(xl_+rl_, 0), W, c1='h', hide='0')
    else:
        g.diag_c((WR, 0), 'r', (xcP-0.05*RP, ybP+W/2), 'c', W, '0', hide='1')
    ymB = 0.53*CAP
    g = G('B', 0x42, 'uc', ('S', 0.55)); st = g.stem(W/2, 0, CAP, W)
    bowl(g, st, CAP-W/2, ymB, C.cnt(rv(255, 305), 0.77, True)+0.25*C.dW, 0.56, end_at_waist=True)
    bowl(g, st, ymB, W/2, C.cnt(rv(290, 345), 0.77, True)+0.25*C.dW, 0.56)

    # --- U J : fûts et demi-panse d'un seul geste.
    c_U = 0.95*c_H; x2 = W+c_U+W/2
    rxU = (x2-W/2)/2; cyU = botC+rxU
    g = G('U', 0x55, 'uc', (0.9, 0.9), ax=W/2+rxU)
    g.fut(W/2, cyU, CAP, W, libre='1', hide='0'); g.fut(x2, cyU, CAP, W, libre='1', hide='0')
    g.stroke(g.sk().move(W/2, cyU+0.4*W).line(W/2, cyU).arc(W/2+rxU, cyU, rxU, rxU, 180, 360, sqc).line(x2, cyU+0.4*W), W, hide='01')
    rJ = (C.cnt(170, 0.6, True)+W)/2+W/2
    xsJ = 2*rJ-W/2
    g = G('J', 0x4A, 'uc', (0.35, 'S'))
    g.fut(xsJ, botC+rJ, CAP, W, libre='1', hide='0')
    sk = g.sk().move(xsJ, botC+rJ+0.4*W, W).line(xsJ, botC+rJ, W)
    arc_c(g, sk, xsJ-(rJ-W/2), botC+rJ, rJ-W/2, rJ, 0, -160, sqc, W, fin=True); g.courbe_c(sk, W, libre='1', hide='0')
    g = G('S', 0x53, 'uc', (0.62, 0.62)); g.ax = s_shape(g, topC, botC, C.cnt(rv(330, 400), 1.1, True), W, sqc)

    # --- A V W M N X Y Z K : diagonales posées sur les repères ; les coins tombent pile sur ceux des fûts.
    WA = rv(0.80, 0.68)*CAP+0.7*W
    g = G('A', 0x41, 'uc', ('D', 'D'), ax=WA/2)
    dl, dr = g.zig_c([(0, 0), (WA/2, CAP), (WA, 0)], W, ['0', '1'])
    yA = 0.28*CAP+W/2                                    # repère : le dessous de la barre du A ne bouge pas
    g.seg(F((dl.xat(yA), yA)), F((dr.xat(yA), yA)), W, dl.cline, dr.cline, hide='01')
    WV = 0.95*WA
    g = G('V', 0x56, 'uc', ('D', 'D'), ax=WV/2)
    g.zig_c([(0, CAP), (WV/2, 0), (WV, CAP)], W, ['0', '1'])
    WW = 2*(0.60*CAP+0.6*W)-1.0*W
    g = G('W', 0x57, 'uc', ('D', 'D'), ax=WW/2)
    a1 = WW*0.27
    g.zig_c([(0, CAP), (a1, 0), (WW/2, CAP), (WW-a1, 0), (WW, CAP)], W, ['0', '', '', '1'])
    WM = rv(0.92, 0.76)*CAP+1.2*W
    g = G('M', 0x4D, 'uc')
    # CISEAU : jambages légèrement écartés (inscriptions romaines) ; les pointes du haut et du milieu coupées à plat
    sp = 0.045*CAP                                      # l'écart d'une jambe, du pied à la pointe
    g.diag_c((0, 0), 'l', (sp, CAP), 'l', W, '0'); g.diag_c((WM, 0), 'r', (WM-sp, CAP), 'r', W, '0')
    g.zig([(sp, CAP), (WM/2, 0), (WM-sp, CAP)], W)
    WN = 2*W+C.cnt(rv(420, 395), 1.1, True)
    g = G('N', 0x4E, 'uc')
    s1 = g.fut(W/2, 0, CAP, W, libre='0'); s2 = g.fut(WN-W/2, 0, CAP, W, libre='1')
    g.diag(BR(s2), 'r', TL(s1), 'l', W)
    WX = 0.66*CAP+0.8*W
    g = G('X', 0x58, 'uc', ('D', 'D'), ax=WX/2)
    g.diag_c((0, 0), 'l', (WX, CAP), 'r', W, '01'); g.diag_c((WX, 0), 'r', (0, CAP), 'l', W, '01')
    # Y : chaque bras est défini par son bord EXTÉRIEUR, qui tombe pile sur le bord du fût ;
    #     chaque bras est coupé le long du bord extérieur de l'autre : rien ne dépasse à la jonction.
    WY = 0.94*WA; yv = 0.44*CAP
    g = G('Y', 0x59, 'uc', ('D', 'D'), ax=WY/2)
    st = g.fut(WY/2, 0, yv+W*0.4, W, libre='0', hide='1')
    jl, jr = (st.xat(yv, 'w'), yv), (st.xat(yv, 'e'), yv)
    tl, tr = g.f((0, CAP)), g.f((WY, CAP))
    g.band_c(F(tl), F(jl), W, 'L', ('h', CAP), (jr, sub(tr, jr)), libre='0')
    g.band_c(F(jr), F(tr), W, 'L', (jl, sub(tl, jl)), ('h', CAP), libre='1')
    WZ = 0.57*CAP+0.7*W
    g = G('Z', 0x5A, 'uc', (0.45, 0.45))
    dg = g.diag((0, 0), 'l', (0.97*WZ, CAP), 'r', W)                  # jonctions en onglet, comme le z
    onglet(g, 0.03*WZ, 0.97*WZ, CAP-W/2, W, None, dg.rline, '0', (-1, 0))
    onglet(g, 0, WZ, W/2, W, dg.lline, None, '1', (0, 1))
    g = G('K', 0x4B, 'uc', ('S', 'D')); k_like(g, W, CAP, 0.55*CAP+0.9*W, 0.20*CAP, 0.50*CAP, CAP)

    # --- Œ : le O et le E partagent le fût.
    rx = (0.80*c_O+W)/2; cx = rx+W/2; xs = cx+rx
    g = G('OE', 0x152, 'uc', ('R', 0.42))
    g.ring(cx, cyC, rx, ryC, W, sqc); g.stem(xs, 0, CAP, W)
    e_arm = lambda c: xs+W/2+c+0.45*C.dW
    g.bras(xs, e_arm(210), CAP-W/2, W, ext=(0, -1)); g.bras(xs, e_arm(185), bar_uc, W); g.bras(xs, e_arm(230), W/2, W, ext=(0, 1))

    # ======================================================================== CHIFFRES
    # CHIFFRES — dessinés par une fonction de leur hauteur, pour servir deux fois : les chiffres ALIGNÉS (par défaut,
    # hauteur des capitales, trait des capitales) et les ELZÉVIRIENS (fonction onum, voir FONCTIONS : 0 1 2 sur la
    # hauteur d'x, 6 8 montants, 3 4 5 7 9 descendants ; trait du bas de casse, ils vivent dans le texte).
    def chiffres(CAP, W, sfx='', decale=None, ovf=ovc):
        topC, botC = CAP+ovf-W/2, -ovf+W/2
        cyC = CAP/2; ryC = (topC-botC)/2

        def fig(name, uni, sb, ax=None):
            g = G(name+sfx, None if sfx else uni, 'fig', sb, ax)
            g.wref = W                                       # le contraste des rondes suit le trait de ces chiffres
            if decale and name in decale:
                g.pre = lambda p, dy=decale[name]: (p[0], p[1]+dy)
            return g
        W0 = 0.52*CAP+1.0*W
        # --- 0 : trois formes — "variantes": {"0": "barre"} ou "pointe".
        if var('0') == 'barre':
            # barré : l'ovale s'élargit d'un demi-trait (la barre a le trait des chiffres, il lui faut sa place), et la barre
            # va d'un point de l'AXE de l'anneau à son opposé, dans la diagonale de l'œil : ses deux bouts sont cachés.
            W0b = W0+0.5*W; rx0_ = (W0b-W)/2
            q0_ = signes.sur_rayon((W0b/2, cyC, rx0_, ryC), sqc, (rx0_-W/2, ryC-W/2))
            g = fig('zero', 0x30, ('R', 'R'), W0b/2); g.ring(W0b/2, cyC, rx0_, ryC, W, sqc)
            g.seg((W0b-q0_[0], 2*cyC-q0_[1]), q0_, W, hide='01')
        else:
            g = fig('zero', 0x30, ('R', 'R'), W0/2); g.ring(W0/2, cyC, (W0-W)/2, ryC, W, sqc)
            if var('0') == 'pointe': g.dot(W0/2, cyC, 0.5*C.P.get('dot', 1.15)*W)

        # 1 : drapeau + fût ; le coin du drapeau tombe sur le coin du fût.
        x1 = 140+0.4*W
        g = fig('one', 0x31, (0.7, 1.3))
        st = g.fut(x1+W/2, 0, CAP, W, libre='0')
        g.diag_c((x1-165-0.3*W, 0.68*CAP), 'l', TR(st), 'r', W, '0', cb='perp')
        if var('1') == 'pied':                                    # "variantes": {"1": "pied"} : une barre sous le fût
            l1_ = 0.15*CAP+0.5*W; g.bar(x1+W/2-l1_, x1+W/2+l1_, W/2, W)

        # 2 : boucle, puis une droite TANGENTE à la boucle jusqu'au pied, puis la base.
        W2 = 0.45*CAP+1.1*W
        # PROPORTIONS : la boucle fait un quart de la hauteur du SQUELETTE (topC-botC), à toutes les graisses. La diagonale —
        # le trait qui relie la boucle à la base — est alors raide (56°) et la courbe finit haut, à 60 % de la capitale :
        # un 2 se lit à sa diagonale, pas à sa boucle. Écrite en parts de la capitale avec un terme de graisse
        # (0,27 + 0,04 fw), la boucle valait 25 % du squelette en maigre et 36 % en gras : en gras la courbe descendait à
        # 39 % de la capitale, la diagonale se couchait à 48° et le chiffre tournait trop tôt.
        rx2 = (W2-W)/2; cx2 = W2/2; ry2 = 0.25*(topC-botC); cy2 = topC-ry2

        def miss(th):
            P_ = super_arc(cx2, cy2, rx2, ry2, sqc, 158, th)[-1]
            T = unit(sub(P_[3], P_[2]))
            return cross(T, sub((0.0, 0.0), P_[3]))+W/2, P_[3], T      # le bord ouest de la droite doit passer par (0, 0)
        lo, hi = -75.0, 20.0
        for _ in range(50):
            m = (lo+hi)/2
            if miss(m)[0] > 0: lo = m
            else: hi = m
        th = (lo+hi)/2
        _, Pe, Te = miss(th)
        foot = add(Pe, mul(Te, (Pe[1]-W/2)/(-Te[1])))
        g = fig('two', 0x32, (0.55, 0.55))
        sk = g.sk(); arc_c(g, sk, cx2, cy2, rx2, ry2, 158, th, sqc, W, debut=True); sk.line(*foot)
        st = g.courbe_c(sk, W, c1=('h', W-OVH), libre='0', hide='1')
        west = (st.R[-1][1], sub(st.R[-1][2], st.R[-1][1]))
        A2, B2 = g.f((0, W/2)), g.f((W2, W/2)); _trait_c(g, A2, B2, W, west, (B2, vd), '1', ext=(0, 1))

        # 3 : deux panses ; celle du haut finit cachée dans la barre de taille de celle du bas.
        W3 = 0.46*CAP+1.1*W
        tot = (CAP+2*ovf-W)/2
        ryl, ryu = 0.54*tot, 0.46*tot
        rxl = (W3-W)/2; rxu = 0.88*rxl
        cxl = W3/2+0.03*W3; y_w = botC+2*ryl
        g = fig('three', 0x33, (0.5, 'R'))
        sk = g.sk(); arc_c(g, sk, cxl, y_w+ryu, rxu, ryu, 152, -90, sqc, W, debut=True); g.courbe_c(sk, W, libre='0', hide='1')
        sk = depart_c(g, cxl-0.30*rxl, y_w, cxl, y_w, W); arc_c(g, sk, cxl, y_w-ryl, rxl, ryl, 90, -152, sqc, W, fin=True)
        g.courbe_c(sk, W, libre='01')                              # la taille du 3 : un petit bout libre, évasé

        # 4 : fût, diagonale, barre — les coins de la diagonale tombent sur ceux du fût et de la barre.
        W4 = 0.55*CAP+1.15*W; xs4 = 0.74*W4; yb4 = 0.26*CAP-0.1*C.dW+W/2
        g = fig('four', 0x34, (0.2, 0.5))
        if var('4') == 'ouvert':                                  # "variantes": {"4": "ouvert"} : la diagonale monte seule, le fût s'arrête plus bas
            st = g.stem(xs4, 0, yb4+0.36*CAP, W)
            dg = g.diag((0, yb4-W/2), 'l', (xs4-W/2-0.07*CAP, CAP), 'r', W)
        else:
            st = g.fut(xs4, 0, CAP, W, libre='0')
            dg = g.diag((0, yb4-W/2), 'l', TR(st), 'r', W)
        A4, B4 = g.f((0, yb4)), g.f((W4, yb4)); _trait_c(g, A4, B4, W, dg.side('w'), (B4, vd), '1')

        # 5 : barre, fût court, puis une GRANDE panse qui porte le chiffre.
        W5 = 0.48*CAP+1.1*W
        xs5 = W/2+0.04*W5
        # PROPORTIONS : la panse fait 59 % de la hauteur du squelette (de l'axe du drapeau à l'axe du bas), à toutes les
        # graisses ; le reste est le COU — le fût court et le blanc entre le drapeau et la panse. Avec une panse de hauteur
        # fixe (0,31 capitale), le cou valait 280 − 2 traits : 20 u de blanc au plus gras, le fût disparaissait et le drapeau
        # se posait sur la panse. Le blanc du cou vaut maintenant 108 u au plus gras, 255 en maigre.
        cx5 = 0.47*W5; rx5 = W5-W/2-cx5; ry5 = 0.2964*(CAP-W/2-botC); cy5 = botC+ry5; y_bt = cy5+ry5
        g = fig('five', 0x35, (0.55, 'R'))
        st = g.stem(xs5, y_bt-W/2, CAP, W)
        g.bras(xs5, 0.90*W5, CAP-W/2, W, libre='1', ext=(0, -1))
        sk = g.sk().move(xs5+W/2-OVH, y_bt).line(cx5, y_bt)                 # (pas de pente : le bord du fût est en xs5+W/2)
        arc_c(g, sk, cx5, cy5, rx5, ry5, 90, -150, sqc, W, fin=True); g.courbe_c(sk, W, c0='v', libre='1', hide='0')

        # 9 : UN geste — boucle, descente droite, crochet (les primitives du j et du g). 6 = le 9 retourné.
        W9 = 0.50*CAP+1.1*W
        # PROPORTIONS : boucle et crochet sont des parts de la hauteur du squelette, les mêmes à toutes les graisses (celles
        # du plus gras). Liée à la largeur (1,02 × le rayon), la boucle faisait 51 % du squelette en maigre et 62 % en gras.
        rx9 = (W9-W)/2; cx9 = W9/2; ry9 = 0.309*(topC-botC); cy9 = topC-ry9; xs9 = cx9+rx9
        rh9 = 1.011*rx9; ryh9 = 0.269*(topC-botC); yh9 = botC+ryh9

        def nine(g):
            sk = g.sk(); sk.arc(cx9, cy9, rx9, ry9, 360, 0, sqc); sk.line(xs9, yh9)
            arc_c(g, sk, xs9-rh9, yh9, rh9, ryh9, 0, -148, sqc, W, fin=True); g.courbe_c(sk, W, libre='1')
        g = fig('nine', 0x39, (0.6, 'R')); nine(g)
        g = fig('six', 0x36, ('R', 0.6)); g.pre = lambda p: (W9-p[0], CAP-p[1]); nine(g)

        W7 = 0.48*CAP+0.9*W
        g = fig('seven', 0x37, (0.5, 0.3))
        dg7 = g.diag_c((0.2*W7, 0), 'l', (W7, CAP), 'r', W, '0')          # jonction en onglet, comme le z
        onglet(g, 0, W7, CAP-W/2, W, None, dg7.rline, '0', (-1, 0))
        if var('7') == 'barre':                                  # "variantes": {"7": "barre"} : une courte barre, centrée sur la diagonale
            l7 = 0.19*CAP+0.5*W; x7 = 0.576*W7+0.04*W            # l'axe de la diagonale à cette hauteur (elle va de 0,2 W7 à W7)
            g.bar(x7-l7, x7+l7, 0.47*CAP, W)

        # 8 : deux boucles qui se touchent à la taille (elles partagent exactement un trait).
        W8 = 0.48*CAP+1.1*W
        rxl8 = (W8-W)/2; cyl8 = botC+ryl
        g = fig('eight', 0x38, ('R', 'R'), W8/2)
        g.ring(W8/2, cyl8, rxl8, ryl, W, sqc); g.ring(W8/2, cyl8+ryl+ryu, 0.86*rxl8, ryu, W, sqc)


    chiffres(CAP, W)
    # ELZÉVIRIENS, posés sur les repères du bas de casse (dépassement des minuscules) : 0 1 2 de la ligne à la hauteur
    # d'x ; 6 8 montent jusqu'aux capitales ; 3 4 5 7 9 ont le haut sur la hauteur d'x et descendent jusqu'aux
    # descendantes (la descente du g et du p).
    NOMS = ('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')
    PASSES = (('.onum_p', X, None, ('zero', 'one', 'two')), ('.onum_a', CAP+ovc-ov, None, ('six', 'eight')),
              ('.onum_d', X-DSC, {n: DSC for n in NOMS}, ('three', 'four', 'five', 'seven', 'nine')))
    for sfx_, H_, dec_, garde_ in PASSES:
        chiffres(H_, w, sfx_, dec_, ov)
        for n in NOMS:
            g = C.glyphs.pop(n+sfx_)
            if n in garde_: g.name = n+'.onum'; C.glyphs[n+'.onum'] = g

    We = 0.50*CAP+1.0*W; rxe = (We-W)/2
    g = G('euro', 0x20AC, 'fig', (0.4, 0.5))
    sk = g.sk(); arc_c(g, sk, We/2+0.06*We, cyC, rxe, ryC, 42, 318, sqc, W, debut=True, fin=True); g.courbe_c(sk, W, libre='01')
    for dy in (0.085*CAP+0.2*W, -0.085*CAP-0.2*W):
        g.bras(0, We/2+0.06*We+0.2*rxe, cyC+dy, 0.72*W, libre='0')

    # ======================================================================== PONCTUATION
    pun = lambda name, uni, sb, ax=None: G(name, uni, 'punct', sb, ax)
    g = pun('period', 0x2E, (0.85, 0.85)); point(g, dd/2, dd/2, dd, 'bas')

    def comma(g, dy=0.0, rot=None):
        """Point rond + queue en coin, tangente au point (la seule forme qui n'est pas un trait)."""
        g.pre = rot
        if C.P.get('point', 'rond') == 'losange':
            # LA VIRGULE PART DU POINT : le losange du point, dont la pointe basse file en coin vers la gauche, coupée à
            # plat (jamais aiguë). Même haut, même largeur que le point.
            a_, b_ = 0.74*dd, 0.58*dd; cx_ = dd/2
            cy_ = (dy+dd-b_) if dy > 0 else b_          # virgule : le losange posé sur la ligne ; apostrophes : sous la capitale
            yq = cy_-b_-0.95*dd                         # la pointe de la queue, coupée à plat
            # la tête du point (ses deux côtés hauts creusés), une queue aux flancs creusés du même creux, et sa
            # coupe : le creux d'un bout libre (creux × sa largeur)
            pp = prof_point(g); kq = ev_reg(C)[4]*0.22*dd
            _poly_creux(g, [(cx_-a_, cy_), (cx_-0.52*dd, yq), (cx_-0.30*dd, yq), (cx_+a_, cy_), (cx_, cy_+b_)],
                        [pp, kq, pp, pp, pp])
            return
        c, rr = (dd/2, dd/2+dy), dd/2
        tip_r, tip_l = (0.36*dd, -0.95*dd+dy), (0.10*dd, -0.95*dd+dy)
        v = sub(c, tip_r); L = math.hypot(*v); al = math.asin(rr/L); base = math.atan2(v[1], v[0])
        tx = (tip_r[0]+math.sqrt(L*L-rr*rr)*math.cos(base-al), tip_r[1]+math.sqrt(L*L-rr*rr)*math.sin(base-al))
        g.dot(c[0], c[1], rr, KC)
        g.poly([tip_l, tip_r, tx, (c[0]-0.15*dd, c[1])])
    half = lambda cx_, cy_: (lambda p: (2*cx_-p[0], 2*cy_-p[1]))
    g = pun('comma', 0x2C, (0.85, 0.85)); comma(g)
    g = pun('colon', 0x3A, (0.85, 0.85)); point(g, dd/2, dd/2, dd, 'bas'); point(g, dd/2, X-dd/2, dd, 'haut')
    g = pun('semicolon', 0x3B, (0.85, 0.85)); comma(g); point(g, dd/2, X-dd/2, dd, 'haut')
    g = pun('quoteright', 0x2019, (0.9, 0.9)); comma(g, CAP-dd)
    g = pun('quoteleft', 0x2018, (0.9, 0.9)); comma(g, CAP-dd, half(dd/2, CAP-0.975*dd))
    # guillemets anglais : deux virgules au pas de 1,32 point ; le point médian et le degré (un petit anneau sous la
    # hauteur des capitales, dont le rayon grandit avec la graisse pour que son œil reste ouvert).
    stq = (1.95 if C.P.get('point', 'rond') == 'losange' else 1.32)*dd; rq_ = half(dd/2, CAP-0.975*dd)
    g = pun('quotedblright', 0x201D, (0.9, 0.9)); comma(g, CAP-dd); comma(g, CAP-dd, lambda q: (q[0]+stq, q[1]))
    g = pun('quotedblleft', 0x201C, (0.9, 0.9)); comma(g, CAP-dd, rq_); comma(g, CAP-dd, lambda q: (rq_(q)[0]+stq, rq_(q)[1]))
    g = pun('periodcentered', 0xB7, (0.85, 0.85)); point(g, dd/2, 0.44*X, dd)
    rdg = 0.122*CAP+0.22*w; wdg = 0.80*w                  # le ° de la signalétique : plus grand, œil bien ouvert
    g = pun('degree', 0xB0, (0.6, 0.9)); g.ring(rdg+wdg/2, CAP-rdg-wdg/2, rdg, rdg, wdg, sq)
    g = pun('quotesingle', 0x27, (1, 1)); g.fut(w/2, CAP-210, CAP)
    g = pun('quotedbl', 0x22, (1, 1)); g.fut(w/2, CAP-210, CAP); g.fut(w*2.2+34, CAP-210, CAP)
    g = pun('exclam', 0x21, (1, 1)); g.fut(dd/2, 1.7*dd, CAP); point(g, dd/2, dd/2, dd, 'bas')
    # ? : crochet, petit virage inverse, descente — un seul geste.
    Wq = 0.44*CAP+0.5*w
    rq = (Wq-w)/2; ryq = 0.24*CAP-0.25*C.dw; r2 = 0.5*w+26
    xsq = Wq/2-0.15*rq; cq = (xsq+r2, CAP+ovc-w/2-ryq)
    g = pun('question', 0x3F, (0.6, 0.6))
    sk = g.sk(); arc_c(g, sk, cq[0], cq[1], rq, ryq, 155, -90, sq, w, debut=True); sk.arc(cq[0], cq[1]-ryq-r2, r2, r2, 90, 180)
    ligne_c(g, sk, xsq, 1.5*dd, w); g.courbe_c(sk, w, libre='01')
    point(g, xsq, dd/2, dd, 'bas')
    wd = w                                              # tirets, barre oblique, + = × : le trait des lettres
    Wh = 215+0.35*w
    # AXE DES CHIFFRES : le milieu de leur hauteur. Tirets, moins, + = × s'y centrent, comme # et % ; hyphen.bdc (APRES) est
    # le trait d'union collé à une minuscule, au milieu des minuscules.
    axe = 0.5*CAP
    g = pun('hyphen', 0x2D, (0.65, 0.65)); g.bras(0, Wh, axe, wd, libre='01')
    g = pun('hyphen.bdc', None, (0.65, 0.65)); g.bras(0, Wh, X*0.5, wd, libre='01')
    g = pun('endash', 0x2013, (0.45, 0.45)); g.bras(0, 500, axe, wd, libre='01')
    g = pun('emdash', 0x2014, (0.3, 0.3)); g.bras(0, 940, axe, wd, libre='01')

    # --- FLÈCHES de la signalétique (← → ↑ ↓) : un fût du ciseau (sa queue s'évase) et une tête, centrés sur l'axe des
    #     chiffres comme les tirets. "fleche" : "chevron" (deux traits du ciseau, pointe coupée à plat comme le A et le V),
    #     "pleine" (tête triangulaire, pointe coupée à plat), "vive" (tête triangulaire, pointe aiguë : le pictogramme).
    fstyle = C.P.get('fleche', 'chevron')
    Lfl = 0.96*CAP+0.6*W; hh = 0.29*CAP+0.25*W          # une flèche de signalétique : large comme un M, tête des 2/3 de la capitale

    def fleche(g, rot):
        rp = lambda p: F(rot(p)); rv = lambda v: sub(rot(v), rot((0.0, 0.0)))
        V_ = (0.0, 1.0)
        if fstyle == 'chevron-pointe':
            # RÉPONSE Q4 : « chevron, pointe à plat — mais avec une pointe au bout ». Les deux bras du ciseau se rejoignent
            # en VRAIE pointe : chacun est coupé le long de l'axe de la flèche, leurs bords extérieurs se rencontrent sur
            # l'axe, à Lfl. Écart de la charte (seule pointe vive de la police) : une flèche doit pointer.
            s45 = math.sqrt(0.5)
            T = (Lfl-(W/2)/s45, axe); Pt, Pb = (T[0]-hh, axe+hh), (T[0]-hh, axe-hh)
            dt, db = unit(sub(rot(T), rot(Pt))), unit(sub(rot(Pb), rot(T)))
            _trait_c(g, rot(Pt), rot(T), W, (rot(Pt), left(dt)), (rot(T), rv((1.0, 0.0))), '0')
            _trait_c(g, rot(T), rot(Pb), W, (rot(T), rv((1.0, 0.0))), (rot(Pb), left(db)), '1')
            xq = Lfl-0.95*W
        elif fstyle == 'chevron':
            T = (Lfl, axe); Pt, Pb = (Lfl-hh, axe+hh), (Lfl-hh, axe-hh)
            # les bras sont coupés en travers (une coupe parallèle à la pointe ferait des coins aigus : des barbelures)
            dt, db = unit(sub(rot(T), rot(Pt))), unit(sub(rot(Pb), rot(T)))
            _trait_c(g, rot(Pt), rot(T), W, (rot(Pt), left(dt)), (rot(T), rv(V_)), '0')
            _trait_c(g, rot(T), rot(Pb), W, (rot(T), rv(V_)), (rot(Pb), left(db)), '1')
            xq = Lfl-0.35*W
        else:
            hl = 1.15*hh; tf = 0.0 if fstyle == 'vive' else 0.95*W
            pts = [(Lfl-hl, axe+hh), (Lfl-hl, axe-hh)] + ([(Lfl, axe)] if tf == 0 else [(Lfl, axe-tf/2), (Lfl, axe+tf/2)])
            g.poly([rp(p) for p in pts])
            xq = Lfl-hl+0.5*W
        A_, B_ = rot((0.0, axe)), rot((xq, axe))
        _trait_c(g, A_, B_, W, (A_, rv(V_)), (B_, rv(V_)), '0')
    g = pun('arrowright', 0x2192, (0.7, 0.7)); fleche(g, lambda p: p)
    g = pun('arrowleft', 0x2190, (0.7, 0.7)); fleche(g, lambda p: (Lfl-p[0], 2*axe-p[1]))
    g = pun('arrowup', 0x2191, (0.7, 0.7)); fleche(g, lambda p: (hh-(p[1]-axe), axe+(p[0]-Lfl/2)))
    g = pun('arrowdown', 0x2193, (0.7, 0.7)); fleche(g, lambda p: (hh+(p[1]-axe), axe-(p[0]-Lfl/2)))
    ptop, pbot = CAP+70, DSC*0.62; pw = 170+0.4*w
    cyp = (ptop+pbot)/2; ryp = (ptop-pbot)/2-w/2; rxp = 1.6*pw-w/2
    g = pun('parenleft', 0x28, (1.0, 0.5))
    sk = g.sk(); arc_c(g, sk, 1.6*pw, cyp, rxp, ryp, 118, 242, KC, w, debut=True, fin=True); g.courbe_c(sk, w, libre='01')
    g = pun('parenright', 0x29, (0.5, 1.0))
    sk = g.sk(); arc_c(g, sk, -rxp*math.cos(math.radians(62)), cyp, rxp, ryp, -62, 62, KC, w, debut=True, fin=True)
    g.courbe_c(sk, w, libre='01')
    g = pun('slash', 0x2F, (0.15, 0.15)); g.diag_c((0, -120), 'l', (300+0.3*w, CAP+40), 'r', wd, '01')
    pwid = 430.0; pc = axe
    g = pun('minus', 0x2212, (0.8, 0.8)); g.bras(0, pwid, pc, wd, libre='01')
    g = pun('plus', 0x2B, (0.8, 0.8)); g.bras(0, pwid, pc, wd, libre='01'); g.fut(pwid/2, pc-pwid/2, pc+pwid/2, wd)
    g = pun('equal', 0x3D, (0.8, 0.8)); g.bras(0, pwid, pc+48+0.45*w, wd, libre='01'); g.bras(0, pwid, pc-48-0.45*w, wd, libre='01')
    # --- × # % @ & : les signes des noms et des prix. UN SEUL TRAIT, celui des lettres (w), pour les cinq : quand la
    # graisse monte, c'est la largeur du signe et ses blancs qui s'adaptent, jamais son épaisseur.
    sx = 0.36*pwid                                         # × : le + tourné d'un huitième de tour, bras un peu plus courts
    g = pun('multiply', 0xD7, (0.8, 0.8))
    for p0_, p1_ in (((0, pc-sx), (2*sx, pc+sx)), ((0, pc+sx), (2*sx, pc-sx))):
        a_, b_ = g.f(p0_), g.f(p1_); n_ = left(unit(sub(b_, a_)))
        _trait_c(g, a_, b_, w, (a_, n_), (b_, n_), '01')
    # # : deux fûts penchés, deux barres ; les quatre blancs du milieu restent ouverts en gras (la grille s'élargit).
    pn = 0.17*CAP; en = 0.215*CAP+0.55*w                    # penchant des fûts, écart entre deux traits parallèles
    Wn = 0.36*CAP+pn+en+1.1*w; xn = 0.5*(Wn-pn-en)
    g = pun('numbersign', 0x23, (0.6, 0.6))
    for x_ in (xn, xn+en): g.diag_c((x_, 0), 'c', (x_+pn, CAP), 'c', w, '01')
    for y_ in (0.5*CAP-0.5*en, 0.5*CAP+0.5*en): g.bras(0, Wn, y_, w, libre='01')
    # % : deux petits zéros et une barre oblique qui passe entre eux sans les toucher. Les zéros s'élargissent avec le
    # trait (leur œil reste ouvert), le couloir de la barre aussi.
    ryp_ = 0.25*CAP-0.5*w; rxp_ = 0.105*CAP+0.34*w; lp_ = 2*rxp_+w    # lp_ : largeur d'un petit zéro (haut d'une demi-capitale)
    Wp = 2*lp_+0.12*CAP+0.7*w; dp_ = 0.50*CAP               # dp_ : de combien la barre penche
    g = pun('percent', 0x25, (0.6, 0.6))
    g.ring(0.5*lp_, CAP+ovc-w/2-ryp_, rxp_, ryp_, w, sqc); g.ring(Wp-0.5*lp_, -ovc+w/2+ryp_, rxp_, ryp_, w, sqc)
    g.diag_c((0.5*(Wp-dp_), 0), 'c', (0.5*(Wp+dp_), CAP), 'c', w, '01')
    # @ : un a à un étage (anneau et fût), dont le fût tourne sous la lettre, remonte à droite et l'entoure d'un seul
    # geste, ouvert en bas à droite. Sept traits se suivent dans la largeur : c'est elle qui grandit avec la graisse,
    # et les trois blancs (à gauche du a, dans son œil, sous son fût) sont écrits un par un.
    Wat = 0.975*CAP+1.43*w; hat, bat = 0.97*CAP, 0.55*DSC
    cya = 0.5*(hat+bat); Rya = 0.5*(hat-bat)-w/2; Rxa = 0.5*Wat-w/2
    # Le blanc entre le fût du a et le grand tour se juge EN HAUT du fût, là où le tour se referme vers lui : il y
    # tombait à 21 u au plus gras (94 à mi-hauteur), « trop proche de la barre verticale du a ». Le retour est plus
    # large (r2x), le signe s'élargit d'autant, et le fût s'arrête un quart de trait au-dessus de l'axe de la panse.
    r2x = 0.078*CAP+0.68*w; xsa = Wat-w/2-2*r2x             # le fût du a ; r2x : demi-largeur du retour sous la lettre
    rya_ = 0.24*(hat-bat)-w/2; rxa_ = 0.5*(xsa-1.5*w-(0.22*CAP-0.5*w))
    g = pun('at', 0x40, (0.6, 0.6))
    g.ring(xsa-rxa_, cya, rxa_, rya_, w, sqc)
    sk = depart_c(g, xsa, cya+rya_+0.25*w, xsa, cya, w, pans=True)    # la tête du fût du a : un bout libre aussi
    sk.arc(xsa+r2x, cya, r2x, 0.80*rya_, 180, 360)
    arc_c(g, sk, 0.5*Wat, cya, Rxa, Rya, 0, 300, sqc, w, fin=True); g.courbe_c(sk, w, c0='h', libre='01')
    # & : un seul geste (signes.py) — la jambe part du pied, entre tangente dans la boucle du haut, en sort par la
    # traverse qui la croise, fait la panse du bas et finit par le bras. Les hauteurs suivent le squelette, les
    # largeurs grandissent un peu avec la graisse (les deux contre-formes restent ouvertes).
    He = CAP+2*ovc-w; y0e = -ovc+w/2
    rxb_e = 0.262*He+0.13*w; rxt_e = 0.178*He+0.10*w
    panse_e = (w/2+rxb_e, y0e+0.270*He, rxb_e, 0.270*He)
    boucle_e = (w/2+rxb_e+0.038*He, y0e+He-0.192*He, rxt_e, 0.192*He)
    pied_e = (w/2+2.60*rxb_e, 0.0)
    t1e, t2e, b1e = signes.esperluette(pied_e, boucle_e, panse_e, KC)
    pb_, tb_ = signes.sur_ovale(panse_e, KC, -32.0, 1)
    g = pun('ampersand', 0x26, (0.6, 0.5))
    d0e = super_arc(*boucle_e, KC, t1e, t2e)[0][0]          # le départ de la boucle, où arrive la jambe
    sk = depart_c(g, pied_e[0], pied_e[1], d0e[0], d0e[1], w, pans=True)   # la jambe : son pied s'évase (départ droit,
    sk.arc(*boucle_e, t1e, t2e, KC).arc(*panse_e, b1e, 328.0, KC)          # pour garder la coupe sur la ligne)
    ligne_c(g, sk, pb_[0]+(0.24*He+0.22*w)*tb_[0], pb_[1]+(0.24*He+0.22*w)*tb_[1], w)
    g.courbe_c(sk, w, c0='h', libre='01')                   # le pied et le bras : deux bouts libres, évasés en creux
    # guillemets : deux chevrons ; chaque chevron = deux traits qui partagent leur pointe.
    hgt = 0.50*X+0.5*w; dep = 150+0.6*w; wg = 0.5*w+12; ym = X*0.5

    def chevron(g, x_apex, x_open):
        # chaque bras du chevron : un trait du ciseau, évasé et coupé en creux à son bout libre ; la pointe intérieure
        # reste à plat, comme celle du A
        g.zig_c([(x_open, ym-hgt/2), (x_apex, ym), (x_open, ym+hgt/2)], wg, ['0', '1'], u=vd, perp=True)
    step = 0.72*dep+0.6*w
    g = pun('guillemotleft', 0xAB, (0.5, 0.5)); chevron(g, 0, dep); chevron(g, step, step+dep)
    g = pun('guillemotright', 0xBB, (0.5, 0.5)); chevron(g, dep, 0); chevron(g, step+dep, step)
    g = pun('guilsinglleft', 0x2039, (0.5, 0.5)); chevron(g, 0, dep)
    g = pun('guilsinglright', 0x203A, (0.5, 0.5)); chevron(g, dep, 0)
    # --- les signes ASCII qui manquaient, du même geste : \ | [ ] < > * _ ^
    g = pun('backslash', 0x5C, (0.15, 0.15)); g.diag_c((300+0.3*w, -120), 'r', (0, CAP+40), 'l', wd, '01')
    g = pun('bar', 0x7C, (1.0, 1.0)); g.fut(w/2, pbot, ptop, w)
    lb_ = 0.20*CAP+0.6*w                                     # crochets : un fût joint, deux bras évasés vers l'intérieur
    g = pun('bracketleft', 0x5B, (1.0, 0.5)); g.fut(w/2, pbot, ptop, w, libre='')
    g.bras(w/2, w/2+lb_, ptop-w/2, w, libre='1', ext=(0, -1)); g.bras(w/2, w/2+lb_, pbot+w/2, w, libre='1', ext=(0, 1))
    g = pun('bracketright', 0x5D, (0.5, 1.0)); g.fut(lb_+w/2, pbot, ptop, w, libre='')
    g.bras(0, lb_+w/2, ptop-w/2, w, libre='0', ext=(-1, -1)); g.bras(0, lb_+w/2, pbot+w/2, w, libre='0', ext=(1, 1))
    hl_ = 0.36*pwid; ll_ = 0.80*pwid                         # < > : le chevron des guillemets, au trait des signes, sur l'axe
    g = pun('less', 0x3C, (0.8, 0.8)); g.zig_c([(ll_, pc-hl_), (0, pc), (ll_, pc+hl_)], wd, ['0', '1'], u=vd, perp=True)
    g = pun('greater', 0x3E, (0.8, 0.8)); g.zig_c([(0, pc-hl_), (ll_, pc), (0, pc+hl_)], wd, ['0', '1'], u=vd, perp=True)
    ra_ = 0.17*CAP+0.2*w; ca_ = (ra_, CAP-ra_)               # * : trois traits qui se croisent, six bouts évasés
    g = pun('asterisk', 0x2A, (0.6, 0.6))
    for ang_ in (90, 30, -30):
        d_ = (math.cos(math.radians(ang_)), math.sin(math.radians(ang_)))
        a_, b_ = g.f(sub(ca_, mul(d_, ra_))), g.f(add(ca_, mul(d_, ra_))); n_ = left(unit(sub(b_, a_)))
        _trait_c(g, a_, b_, 0.86*w, (a_, n_), (b_, n_), '01')
    g = pun('underscore', 0x5F, (0.1, 0.1)); g.bras(0, 520, DSC*0.55, w, libre='01')
    g = pun('asciicircum', 0x5E, (0.6, 0.6)); g.zig_c([(0, 0.52*CAP), (0.21*CAP+0.5*w, CAP), (0.42*CAP+w, 0.52*CAP)], w, ['0', '1'])
    g = pun('space', [0x20, 0xA0], None); g.width = 220+0.2*w

    # ======================================================================== ACCENTS
    wa = 9.3+0.53*w                                       # les accents suivent la graisse, un peu plus fins en gras
    def marks(sfx, base_y, scale, ok):
        ha = (0.25*X+0.22*w)*scale; y0 = base_y+46+0.2*w
        dxa = 0.78*ha
        g = G('acute'+sfx, 0xB4 if ok else None, 'mark'); g.diag_c((0, y0), 'l', (dxa, y0+ha), 'l', wa, '01')
        g = G('grave'+sfx, 0x60 if ok else None, 'mark'); g.diag_c((dxa, y0), 'l', (0, y0+ha), 'l', wa, '01')
        Wc = 230+1.7*wa; hc = 0.92*ha
        g = G('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=Wc/2)
        g.zig_c([(0, y0), (Wc/2, y0+hc), (Wc, y0)], wa, ['0', '1'])
        dm = 0.86*dd; gap = dm+40+0.25*w
        g = G('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=(dm+gap)/2)
        point(g, dm/2, y0+dm/2, dm, 'bas'); point(g, dm/2+gap, y0+dm/2, dm, 'bas')
    marks('', X, 1.0, True); marks('.case', CAP, 0.78, False)
    # cédille : petite descente oblique puis boucle — un seul geste, le haut caché dans la lettre.
    rc = 30+0.22*w; a0 = math.radians(20)
    Pt_y = -30-0.05*w; L = (8-Pt_y)/math.cos(a0)
    Ptc = (L*math.sin(a0), Pt_y)
    g = G('cedilla', 0xB8, 'mark', ax=0.0)
    sk = g.sk().move(0, 8, wa).line(*Ptc, wa)
    arc_c(g, sk, Ptc[0]-rc*math.cos(a0), Ptc[1]-rc*math.sin(a0), rc, rc, 20, -165, KC, wa, fin=True); g.courbe_c(sk, wa, libre='1')

    g = G('.notdef', None, 'uc'); g.stem(210, 0, CAP, 420)
    return C.glyphs


def _diag_geom(B, ab, T, at, w, u=(1.0, 0.0)):
    """Axe d'une diagonale ancrée par ses coins : (début, fin, largeur du bout au début, à la fin), espace final."""
    sg = {'l': 1, 'c': 0, 'r': -1}
    cB, cT = B, T
    eb = et = w
    for _ in range(30):
        d = unit(sub(cT, cB))
        eb = et = w/abs(cross(d, u))
        cB = add(B, mul(u, sg[ab]*eb/2)); cT = add(T, mul(u, sg[at]*et/2))
    return cB, cT, eb, et


COMPOSITES = [
    ('agrave', 0xE0, 'a', 'grave'), ('aacute', 0xE1, 'a', 'acute'), ('acircumflex', 0xE2, 'a', 'circumflex'),
    ('adieresis', 0xE4, 'a', 'dieresis'), ('ccedilla', 0xE7, 'c', 'cedilla'), ('egrave', 0xE8, 'e', 'grave'),
    ('eacute', 0xE9, 'e', 'acute'), ('ecircumflex', 0xEA, 'e', 'circumflex'), ('edieresis', 0xEB, 'e', 'dieresis'),
    ('igrave', 0xEC, 'dotlessi', 'grave'), ('iacute', 0xED, 'dotlessi', 'acute'), ('icircumflex', 0xEE, 'dotlessi', 'circumflex'),
    ('idieresis', 0xEF, 'dotlessi', 'dieresis'), ('oacute', 0xF3, 'o', 'acute'), ('ocircumflex', 0xF4, 'o', 'circumflex'),
    ('odieresis', 0xF6, 'o', 'dieresis'), ('ugrave', 0xF9, 'u', 'grave'), ('uacute', 0xFA, 'u', 'acute'),
    ('ucircumflex', 0xFB, 'u', 'circumflex'), ('udieresis', 0xFC, 'u', 'dieresis'), ('ydieresis', 0xFF, 'y', 'dieresis'),
    ('Agrave', 0xC0, 'A', 'grave.case'), ('Aacute', 0xC1, 'A', 'acute.case'), ('Acircumflex', 0xC2, 'A', 'circumflex.case'),
    ('Adieresis', 0xC4, 'A', 'dieresis.case'), ('Ccedilla', 0xC7, 'C', 'cedilla'), ('Egrave', 0xC8, 'E', 'grave.case'),
    ('Eacute', 0xC9, 'E', 'acute.case'), ('Ecircumflex', 0xCA, 'E', 'circumflex.case'), ('Edieresis', 0xCB, 'E', 'dieresis.case'),
    ('Igrave', 0xCC, 'I', 'grave.case'), ('Iacute', 0xCD, 'I', 'acute.case'), ('Icircumflex', 0xCE, 'I', 'circumflex.case'),
    ('Idieresis', 0xCF, 'I', 'dieresis.case'), ('Oacute', 0xD3, 'O', 'acute.case'), ('Ocircumflex', 0xD4, 'O', 'circumflex.case'),
    ('Odieresis', 0xD6, 'O', 'dieresis.case'), ('Ugrave', 0xD9, 'U', 'grave.case'), ('Uacute', 0xDA, 'U', 'acute.case'),
    ('Ucircumflex', 0xDB, 'U', 'circumflex.case'), ('Udieresis', 0xDC, 'U', 'dieresis.case'), ('Ydieresis', 0x178, 'Y', 'dieresis.case')]
