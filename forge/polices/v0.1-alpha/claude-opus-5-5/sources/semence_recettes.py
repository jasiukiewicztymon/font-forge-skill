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
from pen import (F, Sk, Stroke, Line, KC, add, sub, mul, cross, dot, unit, left, dist, line_x, bez, split, _contour, _rev,
                 super_arc, oval_contour)
import variantes
import signes

ROND = True     # signature : bouts ronds (voir Glyph.seg et Glyph.stroke)
# côtés ouverts que check.py mesure. Le a a un crochet à droite : la colonne « milieu » de la lettre tombe sur le bord
# de sa panse, plus dans sa gorge ; la gorge reste contrôlée par sa cote écrite (C.apertures['gorge du a']).
OUVERTURES = {'a': 'g', 'e': 'dm', 's': 'gdm', 'c': 'd', 'g': 'm', 'S': 'gdm', 'C': 'd', 'G': 'dm', 'two': 'g', 'three': 'gm',
              'five': 'gdm', 'six': 'dm', 'nine': 'gm'}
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
    def seg(self, p0, p1, w, c0='perp', c1='perp', hide='', rond='01'):
        a, b = self.f(p0), self.f(p1)
        o0, o1 = c0 == 'o', c1 == 'o'                         # 'o' : ce point EST le centre du bout rond (un coin partagé)
        cut0, cut1 = (None if o0 else self._cut(c0, a)), (None if o1 else self._cut(c1, b))
        ln = Line(a, b, w, None, cut0, cut1)                  # la géométrie du trait entier (pour les recettes qui s'y calent)
        caps = [a if o0 else None, b if o1 else None]
        if ROND:
            # SIGNATURE « BOUT ROND » : un bout libre de trait droit finit par la plume ronde elle-même. Le trait s'arrête
            # là où un disque de son diamètre touche la ligne de coupe, et le contour fait le tour de ce disque : le bord
            # visible reste sur le même repère, seuls les deux coins disparaissent.
            d = unit(sub(b, a)); cuts = [cut0, cut1]; ends = [a, b]
            for i, out in ((0, mul(d, -1)), (1, d)):
                if str(i) in hide or str(i) not in rond or caps[i] is not None: continue
                cs = cuts[i]
                if cs is None: E, s_ = ends[i], 1.0
                else:
                    E = line_x(ends[i], d, cs[0], cs[1]); s_ = abs(dot(out, left(unit(cs[1]))))
                    if E is None or s_ < 0.35: continue
                caps[i] = sub(E, mul(out, (w/2)/s_)); cuts[i] = None
        if caps[0] is None and caps[1] is None:
            self.lines.append(ln); self.skel.append(('L', a, b))
            R0, R1, L1, L0 = ln.corners
            self.parts.append(('poly', ln.corners, [e for k, e in (('0', (R0, L0)), ('1', (R1, L1))) if k in hide]))
            return ln
        a2 = caps[0] if caps[0] is not None else a; b2 = caps[1] if caps[1] is not None else b
        sk = Sk(); sk.moveF(a2).lineF(b2)
        st = Stroke(sk, w, cuts[0], cuts[1])
        self._capped(st, sk, w, caps[0] is not None, caps[1] is not None)
        self.curves += st.contours; self.skel.append(('L', a, b))
        self.parts.append(('curve', st.contours, [st.ends[int(k)] for k in hide]))
        return ln

    def _capped(self, st, sk, w, r0, r1):
        """Refait le contour du trait avec un demi-cercle à chaque bout rond (r0 : départ, r1 : fin)."""
        r = w/2; K_ = 0.5523*r

        def demi(ctr, u):                                    # demi-cercle anti-horaire, de ctr+u·r à ctr−u·r
            v = left(u); out = []
            for (uu, vv) in ((u, v), (v, mul(u, -1))):
                P0 = add(ctr, mul(uu, r)); P3 = add(ctr, mul(vv, r))
                out.append(('C', P0, add(P0, mul(vv, K_)), add(P3, mul(uu, K_)), P3))
            return out
        segs = list(st.R)
        if r1:
            s_ = sk.segs[-1]; d1 = unit(sub(s_[-1], s_[-2])); n1 = left(d1)
            segs += demi(s_[-1], mul(n1, -1))
        segs += [_rev(q) for q in reversed(st.L)]
        if r0:
            s_ = sk.segs[0]; d0 = unit(sub(s_[2], s_[1])) if s_[0] == 'L' else unit(sub(s_[2], s_[1])); n0 = left(d0)
            segs += demi(s_[1], n0)
        st.contours = [_contour(segs)]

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
        if ROND:
            # BOUTS RONDS : chaque pointe partagée est UN demi-cercle, centré à un demi-trait du repère, vers l'intérieur
            # de la lettre ; les deux traits partent de ce centre (coupe 'o'). Aux deux bouts libres, le centre est à un
            # demi-trait du coin donné : l'encre touche le repère et le coin comme avant.
            nu = left(unit(u)); C_ = []
            for i in range(n):
                nb = P[i+1] if i == 0 else P[i-1]
                sg_ = 1.0 if dot(nu, sub(nb, P[i])) > 0 else -1.0
                q = add(P[i], mul(nu, sg_*w/2))
                if i in (0, n-1):
                    q = add(q, mul(unit(u), {'l': w/2, 'r': -w/2, 'c': 0.0}[first if i == 0 else last]))
                C_.append(q)
            return [self.seg(F(C_[i]), F(C_[i+1]), w, 'o', 'o') for i in range(n-1)]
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

    def stroke(self, sk, w=None, c0=None, c1=None, hide='', rond='01'):
        w = self.C.w if w is None else w
        caps = [False, False]
        if ROND and not sk.closed and getattr(sk, 'ws', None) is None:
            # bout rond d'un trait courbe : une fin droite recule jusqu'à ce que le demi-cercle touche sa coupe ; une fin
            # courbe recule d'un demi-trait le long de sa courbe ; le contour fait le tour du demi-cercle.
            for i in (0, 1):
                if str(i) in hide or str(i) not in rond: continue
                idx = 0 if i == 0 else len(sk.segs)-1
                sg = sk.segs[idx]; cut = c0 if i == 0 else c1
                if cut == 'o': pass                           # le bout est déjà le centre du demi-cercle (coin partagé)
                elif sg[0] == 'L':
                    p_in, p_end = (sg[2], sg[1]) if i == 0 else (sg[1], sg[2])
                    d = unit(sub(p_end, p_in)); cs = self._cut(cut, p_end)
                    if cs is None: E, s_ = p_end, 1.0
                    else:
                        E = line_x(p_end, d, cs[0], cs[1]); s_ = abs(dot(d, left(unit(cs[1]))))
                        if E is None or s_ < 0.35: continue
                    ctr = sub(E, mul(d, (w/2)/s_))
                    if dot(sub(ctr, p_in), d) < 2.0:
                        raise ValueError('bout rond : segment droit plus court qu\'un demi-trait (%s) : rond=\'\' pour ce bout' % self.name)
                    sk.segs[idx] = ('L', ctr, sg[2]) if i == 0 else ('L', sg[1], ctr)
                else:
                    if cut is not None: continue
                    P = sg[1:]
                    if i == 0: P = P[::-1]
                    pts = [bez(P, j/40) for j in range(41)]
                    acc = 0.0; tcut = 0.0
                    for j in range(40, 0, -1):
                        acc += dist(pts[j], pts[j-1])
                        if acc >= w/2: tcut = (j-1)/40+(acc-w/2)/max(dist(pts[j], pts[j-1]), 1e-9)/40; break
                    A, _ = split(P, tcut)
                    if i == 0: A = A[::-1]
                    sk.segs[idx] = ('C',)+tuple(A)
                if i == 0: c0 = None
                else: c1 = None
                caps[i] = True
            sk.cur = sk.segs[-1][-1]
        st = Stroke(sk, w, None if sk.closed else self._cut(c0, sk.segs[0][1]),
                    None if sk.closed else self._cut(c1, sk.segs[-1][-1]))
        if caps[0] or caps[1]: self._capped(st, sk, w, caps[0], caps[1])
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

    # SIGNATURE « CROCHET » : un fût de DROITE qui finit sur la ligne de base (a d u) et le l tournent en crochet souple
    # vers la droite — le pied du t, même rayon, même angle d'arrêt (322°), même bout rond. q et g, dont le fût descend
    # sous la ligne, gardent leur fût droit.
    r_cr = 62-0.12*C.dw+w/2; cy_cr = bot+r_cr

    def crochet(g, x, ytop, monte=False):
        """Fût d'axe x de ytop à la ligne, qui tourne en crochet. monte=True : le même trait tracé de bas en haut
        (le crochet d'abord), rendu en squelette pour qu'il continue en épaule (a)."""
        a_ = math.radians(322); p0 = (x+r_cr+r_cr*math.cos(a_), cy_cr+r_cr*math.sin(a_))
        if monte:
            return g.sk().move(*p0).arc(x+r_cr, cy_cr, r_cr, r_cr, 322, 180).line(x, ytop)
        return g.stroke(g.sk().move(x, ytop).line(x, cy_cr).arc(x+r_cr, cy_cr, r_cr, r_cr, 180, 322), w, c0='h')

    # --- la panse de référence : o. Tout ce qui est rond en bas de casse en dérive.
    c_o = C.cnt(340, 1.3)
    rx_o = (c_o+w)/2; cx_o = rx_o+w/2
    g = G('o', 0x6F, sb=('R', 'R'), ax=cx_o); g.ring(cx_o, cy, rx_o, ry, w, sq)

    rx = (0.90*c_o+w)/2; cx = rx+w/2
    g = G('c', 0x63, sb=('R', 0.55), ax=cx)
    g.stroke(g.sk().arc(cx, cy, rx, ry, 40, 320, sq), w)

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
        st = g.stroke(g.sk().move(cx+rx, y_bb).line(cx+rx, cy).arc(cx, cy, rx, ry, 0, 360+a_t, sq), w, c0='h', rond='1')   # le départ est dans la barre : seule la fin est un bout libre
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
        sk = g.sk().move(xa, spring).arc((xa+xb)/2, spring, (xb-xa)/2, top-spring, 180, 0, sq).line(xb, 0)
        return g.stroke(sk, w, c1='h', hide='0')
    g = G('n', 0x6E, sb=('S', 0.92)); g.stem(x0, 0, X); arch(g, x0, x1)
    g = G('h', 0x68, sb=('S', 0.92)); g.stem(x0, 0, ASC); arch(g, x0, x1)
    c_m = 0.84*c_n; xm1 = x0+w+c_m; xm2 = xm1+w+c_m
    g = G('m', 0x6D, sb=('S', 0.92)); g.stem(x0, 0, X); arch(g, x0, xm1); arch(g, xm1, xm2)
    c_u = 0.96*c_n; xu1 = x0+w+c_u
    g = G('u', 0x75, sb=(0.92, 0.3))
    g.stroke(g.sk().move(x0, X).line(x0, spring_u).arc((x0+xu1)/2, spring_u, (xu1-x0)/2, spring_u-bot, 180, 360, sq),
             w, c0='h', hide='1')
    crochet(g, xu1, X)                                        # u : le crochet
    rxr = 0.90*rxn
    g = G('r', 0x72, sb=('S', 0.3)); g.stem(x0, 0, X)
    g.stroke(g.sk().move(x0, spring).arc(x0+rxr, spring, rxr, top-spring, 180, 42, sq), w, hide='0')

    # --- b d p q g : fût + panse de référence. Le bord de la panse est tangent au fût, côté intérieur.
    c_b = 0.95*c_o; rxb = (c_b+w)/2
    for name, uni, left_stem, y0_, y1_ in (('b', 0x62, True, 0, ASC), ('d', 0x64, False, 0, ASC),
                                           ('p', 0x70, True, DSC, X), ('q', 0x71, False, DSC, X)):
        if left_stem:
            xs = w/2; cxb = xs+rxb
            g = G(name, uni, sb=('S', 'R'), ax=cxb)
        else:
            cxb = rxb+w/2; xs = cxb+rxb
            g = G(name, uni, sb=('R', 0.3 if name == 'd' else 'S'), ax=cxb)
        g.ring(cxb, cy, rxb, ry, w, sq)
        if name == 'd': crochet(g, xs, y1_)                  # d : le crochet
        else: g.stem(xs, y0_, y1_)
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
        g.stroke(g.sk().move(xs, X).line(xs, yh).arc(xs-rh, yh, rh, ryh, 0, -152, sq), w, c0='h')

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
        g = G('a', 0x61, sb=(0.8, 0.3), ax=xs/2+w/4)
        g.ring(xs-rx_b, (ybt+bot)/2, rx_b, (ybt-bot)/2, w, sq)
        x_end = 0.9*w; a_end = 141-16*fw                       # l'épaule s'enroule un peu moins en gras (et moins que la base : son bout rond s'avance vers la panse)
        rx_s = (xs-x_end)/(1-math.cos(math.radians(a_end))); ry_s = 0.9*rx_s
        # un seul geste : le crochet, le fût, l'épaule
        st = g.stroke(crochet(g, xs, top-ry_s, monte=True).arc(xs-rx_s, top-ry_s, rx_s, ry_s, 0, a_end, sq), w)
        C.apertures['gorge du a'] = min(st.ends[1][0][1], st.ends[1][1][1])-(ybt+w/2)

    # --- s : petite panse, épine, grande panse — un seul geste.
    def s_shape(g, top_, bot_, c_bottom, ww, k):
        rx_b = (c_bottom+ww)/2; cx_b = rx_b+ww/2
        a_top = 34-22*fw
        ct, rx_t, ry_t, cb, ry_b = s_geometry(cx_b, top_, bot_, rx_b, k, a_top)
        sk = g.sk().arc(ct[0], ct[1], rx_t, ry_t, a_top, 270-16, k).arc(cb[0], cb[1], rx_b, ry_b, 90-16, -146-22*fw, k)
        g.stroke(sk, ww)
        return cx_b
    g = G('s', 0x73, sb=(0.6, 0.6)); g.ax = s_shape(g, top, bot, C.cnt(230, 1.2), w, sq)

    # --- f t j : fût + crochet (quart de cercle), d'un seul geste ; barre posée dessus.
    rin = 62-0.12*C.dw; r = rin+w/2
    xf = 0.55*w+30+w/2; cyf = ASC+ov-w/2-r
    g = G('f', 0x66, sb=(0.35, 0.22))
    g.stroke(g.sk().move(xf, 0).line(xf, cyf).arc(xf+r, cyf, r, r, 180, 40), w, c0='h')
    g.bar(0, xf+w/2+0.72*w+52, X-w/2)
    xt = 0.45*w+26+w/2; ttop = X+(ASC-X)*0.6; cyt = bot+r
    # --- t : deux formes — "variantes": {"t": "droit"}. La barre ne change pas.
    if var('t') == 'droit':
        g = G('t', 0x74, sb=(0.35, 0.35)); g.stem(xt, 0, ttop)
    else:
        g = G('t', 0x74, sb=(0.35, 0.3))
        g.stroke(g.sk().move(xt, ttop).line(xt, cyt).arc(xt+r, cyt, r, r, 180, 322), w, c0='h')
    g.bar(0, xt+w/2+0.66*w+48, X-w/2)
    dd = C.P.get('dot', 1.15)*w
    ydot = ASC-dd/2+ov*0.5
    xj = 2*r+0.1*w; cyj = DSC-ov+w/2+r
    g = G('j', 0x6A, lref=xj-w/2)
    g.stroke(g.sk().move(xj, X).line(xj, cyj).arc(xj-r, cyj, r, r, 0, -155), w, c0='h')
    g.dot(xj, ydot, dd/2)
    g = G('i', 0x69); g.stem(w/2, 0, X); g.dot(w/2, ydot, dd/2)
    g = G('dotlessi', 0x131); g.stem(w/2, 0, X)
    # --- l : deux formes — "variantes": {"l": "pied"}.
    if var('l') == 'pied':
        # le pied du t : même rayon, même angle d'arrêt, même coupe ; seul le fût monte jusqu'à l'ascendante
        g = G('l', 0x6C, sb=('S', 0.3)); g.stroke(g.sk().move(w/2, ASC).line(w/2, cyt).arc(w/2+r, cyt, r, r, 180, 322), w, c0='h')
    else:
        g = G('l', 0x6C, sb=('S', 0.3)); crochet(g, w/2, ASC)  # l : le crochet (il ne se confond plus avec I ni avec 1)

    # --- k : fût ; le bras part du fût ; la jambe part du bras (son bout est caché dans le bras).
    def k_like(g, ww, htop, Wk, y_low, y_leg, stem_top):
        st = g.stem(ww/2, 0, stem_top, ww)
        e0 = (st.xat(y_low, 'e'), y_low)                     # repère : le dessous du bras sort du fût ici
        arm = g.band(F(e0), (Wk, htop), ww, 'L', ((e0[0]-0.35*ww, y_low), vd), ('h', htop), hide='0')
        J = (arm.xat(y_leg), y_leg)
        g.diag((Wk+0.1*ww, 0), 'r', F(J), 'c', ww, ct=arm.cline, hide='1')
    g = G('k', 0x6B, sb=('S', 'D')); k_like(g, w, X, 255+1.1*w, 0.20*X, 0.47*X, ASC)

    # --- v w x y z : diagonales. Deux diagonales qui se rejoignent partagent le même bout (sommet plat d'un trait).
    Wv = 300+1.05*w
    g = G('v', 0x76, sb=('D', 'D'), ax=Wv/2)
    g.zig([(0, X), (Wv/2, 0), (Wv, X)], w)
    Ww = 2*(262+0.82*w)-1.0*w
    g = G('w', 0x77, sb=('D', 'D'), ax=Ww/2)
    a1 = Ww*0.27
    g.zig([(0, X), (a1, 0), (Ww/2, X), (Ww-a1, 0), (Ww, X)], w)
    Wx = 290+0.98*w
    g = G('x', 0x78, sb=('D', 'D'), ax=Wx/2)
    g.diag((0, 0), 'l', (Wx, X), 'r', w); g.diag((Wx, 0), 'r', (0, X), 'l', w)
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
        long_ = g.seg(F(p_dsc), F(rt.b), w, ('h', DSC), ('h', X))
        g.diag((Wv/2, 0), 'c', (0, X), 'l', w, cb=long_.cline, hide='0')
    Wz = 268+0.92*w
    g = G('z', 0x7A, sb=(0.5, 0.5))
    # coins : la diagonale et chaque barre finissent par le MÊME demi-cercle (coupe 'o' au croisement des axes)
    g.bar(0.03*Wz, 0.97*Wz-w/2, X-w/2, w, 'v', 'o'); g.bar(w/2, Wz, w/2, w, 'o', 'v')
    g.seg((w/2, w/2), (0.97*Wz-w/2, X-w/2), w, 'o', 'o')

    # --- œ : le o et le e partagent leur trait commun.
    g = G('oe', 0x153, sb=('R', 0.62))
    g.ring(cx_o, cy, rx_o, ry, w, sq); e_parts(g, 2*rx_o)

    # ======================================================================== CAPITALES
    topC, botC = CAP+ovc-W/2, -ovc+W/2
    cyC = CAP/2; ryC = (topC-botC)/2
    bar_uc = CAP*0.5+0.25*W                              # repère : ligne des barres (H, E, G)

    c_H = C.cnt(393, 1.1, True)
    xh2 = W+c_H+W/2
    g = G('H', 0x48, 'uc'); g.stem(W/2, 0, CAP, W); g.stem(xh2, 0, CAP, W); g.bar(W/2, xh2, bar_uc, W)
    # --- I : deux formes — "variantes": {"I": "empattements"}.
    if var('I') == 'empattements':
        WI = 0.26*CAP+1.3*W                                  # deux barres du trait des capitales, le fût au milieu
        g = G('I', 0x49, 'uc', ax=WI/2); g.stem(WI/2, 0, CAP, W); g.bar(0, WI, CAP-W/2, W); g.bar(0, WI, W/2, W)
    else:
        g = G('I', 0x49, 'uc'); g.stem(W/2, 0, CAP, W)

    def arm(c): return W+c+0.45*C.dW                     # les bras s'allongent quand ça grossit
    g = G('E', 0x45, 'uc', ('S', 0.42)); g.stem(W/2, 0, CAP, W)
    g.bar(W/2, arm(220), CAP-W/2, W, 'o'); g.bar(W/2, arm(195), bar_uc, W); g.bar(W/2, arm(240), W/2, W, 'o')   # coins : le bout rond du fût
    g = G('F', 0x46, 'uc', ('S', 0.36)); g.stem(W/2, 0, CAP, W)
    g.bar(W/2, arm(220), CAP-W/2, W, 'o'); g.bar(W/2, arm(195), bar_uc-0.3*W, W)
    g = G('L', 0x4C, 'uc', ('S', 0.2)); g.stem(W/2, 0, CAP, W); g.bar(W/2, arm(205), W/2, W, 'o')
    WT = 2*(0.31*CAP+0.3*C.dW)+W
    g = G('T', 0x54, 'uc', (0.2, 0.2), ax=WT/2); g.bar(0, WT, CAP-W/2, W); g.stem(WT/2, 0, CAP, W)

    # --- O C G Q : la panse capitale de référence.
    c_O = C.cnt(640, 1.3, True)
    rxO = (c_O+W)/2; cxO = rxO+W/2
    g = G('O', 0x4F, 'uc', ('R', 'R'), ax=cxO); g.ring(cxO, cyC, rxO, ryC, W, sqc)
    rx = (0.90*c_O+W)/2; cx = rx+W/2
    g = G('C', 0x43, 'uc', ('R', 0.5), ax=cx); g.stroke(g.sk().arc(cx, cyC, rx, ryC, 40, 320, sqc), W)
    # G : le C qui remonte tout droit jusqu'au dessus de la barre ; la barre est sur la ligne des barres.
    rx = (0.95*c_O+W)/2; cx = rx+W/2
    g = G('G', 0x47, 'uc', ('R', 0.88), ax=cx)
    # le coin de l'éperon : la courbe remonte jusqu'à l'axe de la barre, et les deux finissent par le même demi-cercle
    st = g.stroke(g.sk().arc(cx, cyC, rx, ryC, 40, 360, sqc).line(cx+rx, bar_uc), W, c1='o')
    g.seg((cx, bar_uc), (cx+rx, bar_uc), W, 'v', 'o')
    # Q : le O + une queue qui traverse la panse.
    g = G('Q', 0x51, 'uc', ('R', 'R'), ax=cxO); g.ring(cxO, cyC, rxO, ryC, W, sqc)
    a = math.radians(-58)
    g.seg((cxO+rxO*math.cos(a), cyC+ryC*math.sin(a)), (cxO+rxO*1.02, DSC/2), W, 'perp', ('h', DSC/2), hide='0')

    # --- D P R B : fût + panse d'un geste (barre, demi-ovale, barre). Les bouts entrent dans le fût.
    def bowl(g, stem, y_top, y_bot, c_in, kR, end_at_waist=False, coin_haut=True, coin_bas=True):
        """Panse de capitale. Un bout posé sur un COIN du fût (haut de B D P R, bas de B D) part du point où l'axe de
        la barre croise l'axe du fût, avec le même bout rond que le fût : les deux demi-cercles se confondent et le coin
        est rond. Un bout posé au milieu du fût (taille de B, bas de P R) reste caché dans le fût."""
        ryb = (y_top-y_bot)/2; cyb = (y_top+y_bot)/2
        R = kR*c_in+W/2
        xc = W+c_in+W/2-R
        x_t = stem.xat(y_top, 'c') if coin_haut else stem.xat(y_top, 'e')-OVH
        sk = g.sk().moveF((x_t, y_top)).line(xc, y_top).arc(xc, cyb, R, ryb, 90, -90, sqc)
        c0_, h0 = ('o', '') if coin_haut else ('v', '0')
        if end_at_waist:
            return g.stroke(sk, W, c0=c0_, hide=h0+'1'), xc, R
        x_b = stem.xat(y_bot, 'c') if coin_bas else stem.xat(y_bot, 'e')-OVH
        sk.lineF((x_b, y_bot))
        c1_, h1 = ('o', '') if coin_bas else ('v', '1')
        return g.stroke(sk, W, c0=c0_, c1=c1_, hide=h0+h1), xc, R
    g = G('D', 0x44, 'uc', ('S', 'R')); st = g.stem(W/2, 0, CAP, W)
    bowl(g, st, CAP-W/2, W/2, C.cnt(470, 1.1, True), 0.62)
    ybP = 0.40*CAP
    c_P = C.cnt(290, 0.77, True)+0.2*C.dW
    g = G('P', 0x50, 'uc', ('S', 0.85)); st = g.stem(W/2, 0, CAP, W)
    bowl(g, st, CAP-W/2, ybP+W/2, c_P, 0.56, coin_bas=False)
    # R : le P + une jambe ; le haut de la jambe est caché dans la barre basse de la panse.
    WR = W+c_P+W+0.25*W+25
    g = G('R', 0x52, 'uc', ('S', 'D')); st = g.stem(W/2, 0, CAP, W)
    _, xcP, RP = bowl(g, st, CAP-W/2, ybP+W/2, c_P, 0.56, coin_bas=False)
    if var('R') == 'jambe-courbe':
        # "variantes": {"R": "jambe-courbe"} : la jambe part de l'AXE de la barre de la panse (bout caché), tourne d'un
        # quart et descend droit jusqu'à la ligne
        rl_ = 0.24*CAP; xl_ = WR-W/2-rl_
        x0_ = min(xl_-1, xcP-0.05*RP)                         # le départ reste DANS la barre droite de la panse, avant qu'elle ne tourne
        g.stroke(g.sk().move(x0_, ybP+W/2).line(xl_, ybP+W/2).arc(xl_, ybP+W/2-rl_, rl_, rl_, 90, 0, sqc).line(xl_+rl_, 0), W, c1='h', hide='0')
    else:
        g.diag((WR, 0), 'r', (xcP-0.05*RP, ybP+W/2), 'c', W, hide='1')
    ymB = 0.53*CAP
    g = G('B', 0x42, 'uc', ('S', 0.55)); st = g.stem(W/2, 0, CAP, W)
    bowl(g, st, CAP-W/2, ymB, C.cnt(255, 0.77, True)+0.25*C.dW, 0.56, end_at_waist=True)
    bowl(g, st, ymB, W/2, C.cnt(290, 0.77, True)+0.25*C.dW, 0.56, coin_haut=False)

    # --- U J : fûts et demi-panse d'un seul geste.
    c_U = 0.95*c_H; x2 = W+c_U+W/2
    rxU = (x2-W/2)/2; cyU = botC+rxU
    g = G('U', 0x55, 'uc', (0.9, 0.9), ax=W/2+rxU)
    g.stroke(g.sk().move(W/2, CAP).line(W/2, cyU).arc(W/2+rxU, cyU, rxU, rxU, 180, 360, sqc).line(x2, CAP), W, c0='h', c1='h')
    rJ = (C.cnt(170, 0.6, True)+W)/2+W/2
    xsJ = 2*rJ-W/2
    g = G('J', 0x4A, 'uc', (0.35, 'S'))
    g.stroke(g.sk().move(xsJ, CAP).line(xsJ, botC+rJ).arc(xsJ-(rJ-W/2), botC+rJ, rJ-W/2, rJ, 0, -160, sqc), W, c0='h')
    g = G('S', 0x53, 'uc', (0.62, 0.62)); g.ax = s_shape(g, topC, botC, C.cnt(330, 1.1, True), W, sqc)

    # --- A V W M N X Y Z K : diagonales posées sur les repères ; les coins tombent pile sur ceux des fûts.
    WA = 0.80*CAP+0.7*W
    g = G('A', 0x41, 'uc', ('D', 'D'), ax=WA/2)
    dl, dr = g.zig([(0, 0), (WA/2, CAP), (WA, 0)], W)
    yA = 0.28*CAP+W/2                                    # repère : le dessous de la barre du A ne bouge pas
    g.seg(F((dl.xat(yA), yA)), F((dr.xat(yA), yA)), W, dl.cline, dr.cline, hide='01')
    WV = 0.95*WA
    g = G('V', 0x56, 'uc', ('D', 'D'), ax=WV/2)
    g.zig([(0, CAP), (WV/2, 0), (WV, CAP)], W)
    WW = 2*(0.60*CAP+0.6*W)-1.0*W
    g = G('W', 0x57, 'uc', ('D', 'D'), ax=WW/2)
    a1 = WW*0.27
    g.zig([(0, CAP), (a1, 0), (WW/2, CAP), (WW-a1, 0), (WW, CAP)], W)
    WM = 0.90*CAP+1.2*W
    g = G('M', 0x4D, 'uc')
    s1 = g.stem(W/2, 0, CAP, W); s2 = g.stem(WM-W/2, 0, CAP, W)
    g.zig([TL(s1), (WM/2, 0), TR(s2)], W)
    WN = 2*W+C.cnt(420, 1.1, True)
    g = G('N', 0x4E, 'uc')
    s1 = g.stem(W/2, 0, CAP, W); s2 = g.stem(WN-W/2, 0, CAP, W)
    g.seg((W/2, CAP-W/2), (WN-W/2, W/2), W, 'o', 'o')       # la diagonale part du bout rond d'un fût et finit dans celui de l'autre
    WX = 0.66*CAP+0.8*W
    g = G('X', 0x58, 'uc', ('D', 'D'), ax=WX/2)
    g.diag((0, 0), 'l', (WX, CAP), 'r', W); g.diag((WX, 0), 'r', (0, CAP), 'l', W)
    # Y : chaque bras est défini par son bord EXTÉRIEUR, qui tombe pile sur le bord du fût ;
    #     chaque bras est coupé le long du bord extérieur de l'autre : rien ne dépasse à la jonction.
    WY = 0.94*WA; yv = 0.44*CAP
    g = G('Y', 0x59, 'uc', ('D', 'D'), ax=WY/2)
    st = g.stem(WY/2, 0, yv+W*0.4, W, hide='1')
    jl, jr = (st.xat(yv, 'w'), yv), (st.xat(yv, 'e'), yv)
    tl, tr = g.f((0, CAP)), g.f((WY, CAP))
    g.band(F(tl), F(jl), W, 'L', ('h', CAP), (jr, sub(tr, jr)))
    g.band(F(jr), F(tr), W, 'L', (jl, sub(tl, jl)), ('h', CAP))
    WZ = 0.57*CAP+0.7*W
    g = G('Z', 0x5A, 'uc', (0.45, 0.45))
    g.bar(0.03*WZ, 0.97*WZ-W/2, CAP-W/2, W, 'v', 'o'); g.bar(W/2, WZ, W/2, W, 'o', 'v')
    g.seg((W/2, W/2), (0.97*WZ-W/2, CAP-W/2), W, 'o', 'o')
    g = G('K', 0x4B, 'uc', ('S', 'D')); k_like(g, W, CAP, 0.55*CAP+0.9*W, 0.20*CAP, 0.50*CAP, CAP)

    # --- Œ : le O et le E partagent le fût.
    rx = (0.80*c_O+W)/2; cx = rx+W/2; xs = cx+rx
    g = G('OE', 0x152, 'uc', ('R', 0.42))
    g.ring(cx, cyC, rx, ryC, W, sqc); g.stem(xs, 0, CAP, W)
    e_arm = lambda c: xs+W/2+c+0.45*C.dW
    g.bar(xs, e_arm(210), CAP-W/2, W); g.bar(xs, e_arm(185), bar_uc, W); g.bar(xs, e_arm(230), W/2, W)

    # ======================================================================== CHIFFRES
    fig = lambda name, uni, sb, ax=None: G(name, uni, 'fig', sb, ax)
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
    st = g.stem(x1+W/2, 0, CAP, W)
    g.seg((x1-165+0.2*W, 0.68*CAP), (x1+W/2, CAP-W/2), W, 'o', 'o')   # le drapeau finit dans le bout rond du fût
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
    # le coin du pied : la diagonale et la base finissent par le MÊME demi-cercle, centré sur le croisement de leurs axes
    st = g.stroke(g.sk().arc(cx2, cy2, rx2, ry2, 158, th, sqc).line(*foot), W, c1='o')
    g.seg((foot[0], W/2), (W2, W/2), W, 'o', 'v')

    # 3 : deux panses ; celle du haut finit cachée dans la barre de taille de celle du bas.
    W3 = 0.46*CAP+1.1*W
    tot = (CAP+2*ovc-W)/2
    ryl, ryu = 0.54*tot, 0.46*tot
    rxl = (W3-W)/2; rxu = 0.88*rxl
    cxl = W3/2+0.03*W3; y_w = botC+2*ryl
    g = fig('three', 0x33, (0.5, 'R'))
    g.stroke(g.sk().arc(cxl, y_w+ryu, rxu, ryu, 152, -90, sqc), W, hide='1')
    g.stroke(g.sk().move(cxl-0.20*rxl-0.5*W, y_w).line(cxl, y_w).arc(cxl, y_w-ryl, rxl, ryl, 90, -152, sqc), W, c0='v')   # la taille garde un demi-trait de plus : son bout rond y recule

    # 4 : fût, diagonale, barre — les coins de la diagonale tombent sur ceux du fût et de la barre.
    W4 = 0.55*CAP+1.15*W; xs4 = 0.74*W4; yb4 = 0.26*CAP-0.1*C.dW+W/2
    g = fig('four', 0x34, (0.2, 0.5))
    if var('4') == 'ouvert':                                  # "variantes": {"4": "ouvert"} : la diagonale monte seule, le fût s'arrête plus bas
        st = g.stem(xs4, 0, yb4+0.36*CAP, W)
        dg = g.diag((0, yb4-W/2), 'l', (xs4-W/2-0.07*CAP, CAP), 'r', W)
    else:
        st = g.stem(xs4, 0, CAP, W)
        dg = g.seg((W/2, yb4), (xs4, CAP-W/2), W, 'o', 'o')      # du coin de la barre au bout rond du fût
    g.seg((W/2, yb4), (W4, yb4), W, 'o', 'v')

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
    g.bar(xs5, 0.90*W5, CAP-W/2, W, 'o')                     # le coin du drapeau : le bout rond du fût
    g.stroke(g.sk().move(xs5, y_bt).line(cx5, y_bt).arc(cx5, cy5, rx5, ry5, 90, -150, sqc), W, c0='o')   # le coin de la taille, idem

    # 9 : UN geste — boucle, descente droite, crochet (les primitives du j et du g). 6 = le 9 retourné.
    W9 = 0.50*CAP+1.1*W
    # PROPORTIONS : boucle et crochet sont des parts de la hauteur du squelette, les mêmes à toutes les graisses (celles
    # du plus gras). Liée à la largeur (1,02 × le rayon), la boucle faisait 51 % du squelette en maigre et 62 % en gras.
    rx9 = (W9-W)/2; cx9 = W9/2; ry9 = 0.309*(topC-botC); cy9 = topC-ry9; xs9 = cx9+rx9
    rh9 = 1.011*rx9; ryh9 = 0.269*(topC-botC); yh9 = botC+ryh9

    def nine(g):
        g.stroke(g.sk().arc(cx9, cy9, rx9, ry9, 360, 0, sqc).line(xs9, yh9).arc(xs9-rh9, yh9, rh9, ryh9, 0, -148, sqc), W)
    g = fig('nine', 0x39, (0.6, 'R')); nine(g)
    g = fig('six', 0x36, ('R', 0.6)); g.pre = lambda p: (W9-p[0], CAP-p[1]); nine(g)

    W7 = 0.48*CAP+0.9*W
    g = fig('seven', 0x37, (0.5, 0.3))
    g.bar(0, W7-W/2, CAP-W/2, W, 'v', 'o'); g.seg((0.2*W7+W/2, W/2), (W7-W/2, CAP-W/2), W, 'o', 'o')   # le coin : un seul demi-cercle
    if var('7') == 'barre':                                  # "variantes": {"7": "barre"} : une courte barre, centrée sur la diagonale
        l7 = 0.19*CAP+0.5*W; x7 = 0.576*W7+0.04*W            # l'axe de la diagonale à cette hauteur (elle va de 0,2 W7 à W7)
        g.bar(x7-l7, x7+l7, 0.47*CAP, W)

    # 8 : deux boucles qui se touchent à la taille (elles partagent exactement un trait).
    W8 = 0.48*CAP+1.1*W
    rxl8 = (W8-W)/2; cyl8 = botC+ryl
    g = fig('eight', 0x38, ('R', 'R'), W8/2)
    g.ring(W8/2, cyl8, rxl8, ryl, W, sqc); g.ring(W8/2, cyl8+ryl+ryu, 0.86*rxl8, ryu, W, sqc)

    We = 0.50*CAP+1.0*W; rxe = (We-W)/2
    g = fig('euro', 0x20AC, (0.4, 0.5))
    g.stroke(g.sk().arc(We/2+0.06*We, cyC, rxe, ryC, 42, 318, sqc), W)
    for dy in (0.085*CAP+0.2*W, -0.085*CAP-0.2*W):
        g.bar(0, We/2+0.06*We+0.2*rxe, cyC+dy, 0.72*W)

    # ======================================================================== PONCTUATION
    pun = lambda name, uni, sb, ax=None: G(name, uni, 'punct', sb, ax)
    g = pun('period', 0x2E, (0.85, 0.85)); g.dot(dd/2, dd/2, dd/2, KC)

    def comma(g, dy=0.0, rot=None):
        """Point rond + queue en coin, tangente au point (la seule forme qui n'est pas un trait)."""
        g.pre = rot
        c, rr = (dd/2, dd/2+dy), dd/2
        tip_r, tip_l = (0.36*dd, -0.95*dd+dy), (0.10*dd, -0.95*dd+dy)
        v = sub(c, tip_r); L = math.hypot(*v); al = math.asin(rr/L); base = math.atan2(v[1], v[0])
        tx = (tip_r[0]+math.sqrt(L*L-rr*rr)*math.cos(base-al), tip_r[1]+math.sqrt(L*L-rr*rr)*math.sin(base-al))
        g.dot(c[0], c[1], rr, KC)
        g.poly([tip_l, tip_r, tx, (c[0]-0.15*dd, c[1])])
    half = lambda cx_, cy_: (lambda p: (2*cx_-p[0], 2*cy_-p[1]))
    g = pun('comma', 0x2C, (0.85, 0.85)); comma(g)
    g = pun('colon', 0x3A, (0.85, 0.85)); g.dot(dd/2, dd/2, dd/2, KC); g.dot(dd/2, X-dd/2, dd/2, KC)
    g = pun('semicolon', 0x3B, (0.85, 0.85)); comma(g); g.dot(dd/2, X-dd/2, dd/2, KC)
    g = pun('quoteright', 0x2019, (0.9, 0.9)); comma(g, CAP-dd)
    g = pun('quoteleft', 0x2018, (0.9, 0.9)); comma(g, CAP-dd, half(dd/2, CAP-0.975*dd))
    # guillemets anglais : deux virgules au pas de 1,32 point ; le point médian et le degré (un petit anneau sous la
    # hauteur des capitales, dont le rayon grandit avec la graisse pour que son œil reste ouvert).
    stq = 1.32*dd; rq_ = half(dd/2, CAP-0.975*dd)
    g = pun('quotedblright', 0x201D, (0.9, 0.9)); comma(g, CAP-dd); comma(g, CAP-dd, lambda q: (q[0]+stq, q[1]))
    g = pun('quotedblleft', 0x201C, (0.9, 0.9)); comma(g, CAP-dd, rq_); comma(g, CAP-dd, lambda q: (rq_(q)[0]+stq, rq_(q)[1]))
    g = pun('periodcentered', 0xB7, (0.85, 0.85)); g.dot(dd/2, 0.44*X, dd/2, KC)
    rdg = 0.105*CAP+0.25*w; wdg = 0.80*w
    g = pun('degree', 0xB0, (0.6, 0.9)); g.ring(rdg+wdg/2, CAP-rdg-wdg/2, rdg, rdg, wdg, sq)
    g = pun('quotesingle', 0x27, (1, 1)); g.stem(w/2, CAP-210, CAP)
    g = pun('quotedbl', 0x22, (1, 1)); g.stem(w/2, CAP-210, CAP); g.stem(w*2.2+34, CAP-210, CAP)
    g = pun('exclam', 0x21, (1, 1)); g.stem(dd/2, 1.7*dd, CAP); g.dot(dd/2, dd/2, dd/2, KC)
    # ? : crochet, petit virage inverse, descente — un seul geste.
    Wq = 0.44*CAP+0.5*w
    rq = (Wq-w)/2; ryq = 0.24*CAP-0.25*C.dw; r2 = 0.35*w+30   # petit virage plus serré en gras : la descente garde de quoi finir en bout rond
    xsq = Wq/2-0.15*rq; cq = (xsq+r2, CAP+ovc-w/2-ryq)
    g = pun('question', 0x3F, (0.6, 0.6))
    g.stroke(g.sk().arc(cq[0], cq[1], rq, ryq, 155, -90, sq).arc(cq[0], cq[1]-ryq-r2, r2, r2, 90, 180).line(xsq, 1.4*dd), w, c1='h')
    g.dot(xsq, dd/2, dd/2, KC)
    wd = w                                              # tirets, barre oblique, + = × : le trait des lettres
    Wh = 215+0.35*w
    # AXE DES CHIFFRES : le milieu de leur hauteur. Tirets, moins, + = × s'y centrent, comme # et % ; hyphen.bdc (APRES) est
    # le trait d'union collé à une minuscule, au milieu des minuscules.
    axe = 0.5*CAP
    g = pun('hyphen', 0x2D, (0.65, 0.65)); g.bar(0, Wh, axe, wd)
    g = pun('hyphen.bdc', None, (0.65, 0.65)); g.bar(0, Wh, X*0.5, wd)
    g = pun('endash', 0x2013, (0.45, 0.45)); g.bar(0, 500, axe, wd)
    g = pun('emdash', 0x2014, (0.3, 0.3)); g.bar(0, 940, axe, wd)
    ptop, pbot = CAP+70, DSC*0.62; pw = 170+0.4*w
    cyp = (ptop+pbot)/2; ryp = (ptop-pbot)/2-w/2; rxp = 1.6*pw-w/2
    g = pun('parenleft', 0x28, (1.0, 0.5)); g.stroke(g.sk().arc(1.6*pw, cyp, rxp, ryp, 118, 242), w)
    g = pun('parenright', 0x29, (0.5, 1.0)); g.stroke(g.sk().arc(-rxp*math.cos(math.radians(62)), cyp, rxp, ryp, -62, 62), w)
    g = pun('slash', 0x2F, (0.15, 0.15)); g.diag((0, -120), 'l', (300+0.3*w, CAP+40), 'r', wd)
    pwid = 430.0; pc = axe
    g = pun('minus', 0x2212, (0.8, 0.8)); g.bar(0, pwid, pc, wd)
    g = pun('plus', 0x2B, (0.8, 0.8)); g.bar(0, pwid, pc, wd); g.stem(pwid/2, pc-pwid/2, pc+pwid/2, wd)
    g = pun('equal', 0x3D, (0.8, 0.8)); g.bar(0, pwid, pc+48+0.45*w, wd); g.bar(0, pwid, pc-48-0.45*w, wd)
    # --- × # % @ & : les signes des noms et des prix. UN SEUL TRAIT, celui des lettres (w), pour les cinq : quand la
    # graisse monte, c'est la largeur du signe et ses blancs qui s'adaptent, jamais son épaisseur.
    sx = 0.36*pwid                                         # × : le + tourné d'un huitième de tour, bras un peu plus courts
    g = pun('multiply', 0xD7, (0.8, 0.8))
    g.seg((0, pc-sx), (2*sx, pc+sx), w); g.seg((0, pc+sx), (2*sx, pc-sx), w)
    # # : deux fûts penchés, deux barres ; les quatre blancs du milieu restent ouverts en gras (la grille s'élargit).
    pn = 0.17*CAP; en = 0.215*CAP+0.55*w                    # penchant des fûts, écart entre deux traits parallèles
    Wn = 0.36*CAP+pn+en+1.1*w; xn = 0.5*(Wn-pn-en)
    g = pun('numbersign', 0x23, (0.6, 0.6))
    for x_ in (xn, xn+en): g.diag((x_, 0), 'c', (x_+pn, CAP), 'c', w)
    for y_ in (0.5*CAP-0.5*en, 0.5*CAP+0.5*en): g.bar(0, Wn, y_, w)
    # % : deux petits zéros et une barre oblique qui passe entre eux sans les toucher. Les zéros s'élargissent avec le
    # trait (leur œil reste ouvert), le couloir de la barre aussi.
    ryp_ = 0.25*CAP-0.5*w; rxp_ = 0.105*CAP+0.34*w; lp_ = 2*rxp_+w    # lp_ : largeur d'un petit zéro (haut d'une demi-capitale)
    Wp = 2*lp_+0.12*CAP+0.7*w; dp_ = 0.50*CAP               # dp_ : de combien la barre penche
    g = pun('percent', 0x25, (0.6, 0.6))
    g.ring(0.5*lp_, CAP+ovc-w/2-ryp_, rxp_, ryp_, w, sqc); g.ring(Wp-0.5*lp_, -ovc+w/2+ryp_, rxp_, ryp_, w, sqc)
    g.diag((0.5*(Wp-dp_), 0), 'c', (0.5*(Wp+dp_), CAP), 'c', w)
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
    g.stroke(g.sk().move(xsa, cya+rya_+0.25*w).line(xsa, cya).arc(xsa+r2x, cya, r2x, 0.80*rya_, 180, 360)
             .arc(0.5*Wat, cya, Rxa, Rya, 0, 300, sqc), w, c0='h')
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
    g.stroke(g.sk().move(*pied_e).arc(*boucle_e, t1e, t2e, KC).arc(*panse_e, b1e, 328.0, KC)
             .line(pb_[0]+(0.24*He+0.22*w)*tb_[0], pb_[1]+(0.24*He+0.22*w)*tb_[1]), w, c0='h')
    # guillemets : deux chevrons ; chaque chevron = deux traits qui partagent leur pointe.
    hgt = 0.50*X+0.5*w; dep = 150+0.6*w; wg = 0.5*w+12; ym = X*0.5

    def chevron(g, x_apex, x_open):
        g.zig([(x_open, ym-hgt/2), (x_apex, ym), (x_open, ym+hgt/2)], wg, u=vd)
    step = 0.72*dep+0.6*w
    g = pun('guillemotleft', 0xAB, (0.5, 0.5)); chevron(g, 0, dep); chevron(g, step, step+dep)
    g = pun('guillemotright', 0xBB, (0.5, 0.5)); chevron(g, dep, 0); chevron(g, step+dep, step)
    g = pun('space', [0x20, 0xA0], None); g.width = 220+0.2*w

    # ======================================================================== ACCENTS
    wa = 9.3+0.53*w                                       # les accents suivent la graisse, un peu plus fins en gras
    def marks(sfx, base_y, scale, ok):
        ha = (0.25*X+0.22*w)*scale; y0 = base_y+46+0.2*w
        dxa = 0.78*ha
        g = G('acute'+sfx, 0xB4 if ok else None, 'mark'); g.diag((0, y0), 'l', (dxa, y0+ha), 'l', wa)
        g = G('grave'+sfx, 0x60 if ok else None, 'mark'); g.diag((dxa, y0), 'l', (0, y0+ha), 'l', wa)
        Wc = 230+1.7*wa; hc = 0.92*ha
        g = G('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=Wc/2)
        g.zig([(0, y0), (Wc/2, y0+hc), (Wc, y0)], wa)
        dm = 0.86*dd; gap = dm+40+0.25*w
        g = G('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=(dm+gap)/2)
        g.dot(dm/2, y0+dm/2, dm/2); g.dot(dm/2+gap, y0+dm/2, dm/2)
    marks('', X, 1.0, True); marks('.case', CAP, 0.78, False)
    # cédille : petite descente oblique puis boucle — un seul geste, le haut caché dans la lettre.
    rc = 30+0.22*w; a0 = math.radians(20)
    Pt_y = -30-0.05*w; L = (8-Pt_y)/math.cos(a0)
    Ptc = (L*math.sin(a0), Pt_y)
    g = G('cedilla', 0xB8, 'mark', ax=0.0)
    g.stroke(g.sk().move(0, 8).line(*Ptc).arc(Ptc[0]-rc*math.cos(a0), Ptc[1]-rc*math.sin(a0), rc, rc, 20, -165), wa)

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
