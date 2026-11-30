"""calque_recettes.py — les recettes de Calque : la pointe ronde d'un stylo technique qui suit un squelette.

Copie des recettes de la base « sans » (glyphs.py), redessinée pour la police du projet font-forge-skill
(fiche DA et charte : cadrage/FICHE.md). Ce qui change par rapport à la base :
  1. L'OUTIL : le squelette est le chemin du CENTRE d'une pointe ronde de diamètre w. Tout bout libre finit en
     demi-cercle ; posé sur un repère, ce demi-cercle le touche (le centre recule de w/2). Deux traits qui finissent
     au même centre font un angle extérieur arrondi du rayon de la pointe, et un angle intérieur vif. (Glyph.seg,
     Glyph.stroke, _cap, _capsule.)
  2. LE SECOND PASSAGE : une arche ou une panse part de l'AXE du fût en biais (angle A_N), sans tangence ni congé.
  3. L'EMPREINTE : le point est le disque de la pointe ; virgule, apostrophe, guillemets anglais sont un trait court
     de la même pointe ; tout signe a le trait des lettres et des bouts ronds.
  4. Des squelettes humanistes : ovales (0,57), o plus large que n, ouvertures larges, a à deux étages, g à un étage,
     l à queue, I à barres, 1 à drapeau, 0 étroit pointé.
Toutes les cotes restent des fonctions linéaires de l'épaisseur du trait (les angles aussi, quand ils bougent).
"""
import math
from pen import (F, Sk, Stroke, Line, KC, add, sub, mul, cross, dot, unit, left, dist, line_x,
                 super_arc, oval_contour, _contour, _rev)
import variantes
import signes

OVH = 10.0      # recouvrement d'un bout caché quand il affleure un repère (unités)

VARIANTES = {}   # Calque n'offre pas de formes au choix : chaque lettre a la forme décidée dans la fiche DA (cadrage/FICHE.md)

# coins d'un fût (tracé de bas en haut) : bas-droite, haut-droite, haut-gauche, bas-gauche
BR = lambda st: F(st.corners[0])
TR = lambda st: F(st.corners[1])
TL = lambda st: F(st.corners[2])
BL = lambda st: F(st.corners[3])


# HAUTEURS DES SIGNES (réponses de la personne, charte de la fiche DA, ligne « hauteurs des signes ») :
# - les trois tirets - – — sur le repère du milieu des minuscules (X/2), une seule hauteur partout, sans forme relevée ;
# - les signes mathématiques + − = × ÷ ± < > ≤ ≥ ≈ ≠ ~ sur un seul axe BAS, 0,55 X (près des minuscules) ;
# - les flèches au centre des capitales ; le point médian sur X/2 ; parenthèses, guillemets anglais, astérisque en place.

# CHIFFRES PROPORTIONNELS À LA DEMANDE : les chiffres par défaut sont alignés et tabulaires (colonnes de tests, versions,
# mesures) ; le texte courant peut demander les mêmes dessins à chasse proportionnelle (« 42 règles », « 1908 »).
FONCTIONS = {"pnum": [(c, c+".pnum") for c in ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")]}



# ======================================================================== LA POINTE RONDE (Calque)
# L'outil de Calque est la pointe ronde d'un stylo technique qui suit un squelette. Le squelette est le chemin du CENTRE
# de la pointe ; l'encre est ce chemin épaissi d'un disque de diamètre w. D'où, pour TOUS les caractères :
#   - un bout libre est un demi-cercle de rayon w/2 (jamais une coupe) ;
#   - un bout posé sur un repère (ligne de base, hauteur d'x…) : le centre de la pointe recule le long de l'axe pour que
#     le demi-cercle TOUCHE le repère (la coupe demandée devient une tangente) ;
#   - un angle extérieur (deux traits qui finissent au même centre) est arrondi du rayon de la pointe, un angle
#     intérieur reste vif : le second trait se pose sur le premier comme un second passage, sans congé ajouté.
# Un bout CACHÉ (hide) reste coupé : il est dans l'encre d'un autre trait.

def _cap(A, B, d):
    """Demi-cercle de A à B (diamétralement opposés), bombé dans la direction d : deux quarts de cercle."""
    M = mul(add(A, B), 0.5); r = dist(A, M)
    if r < 1e-9: return []
    e = mul(sub(A, M), 1.0/r); T = add(M, mul(d, r)); Bq = sub(M, mul(e, r))
    return [('C', A, add(A, mul(d, KC*r)), add(T, mul(e, KC*r)), T),
            ('C', T, sub(T, mul(e, KC*r)), add(Bq, mul(d, KC*r)), Bq)]


def _capsule(c, d, r0, r1):
    """Contour d'un trait droit : ses deux bords, et un demi-cercle à chaque bout rond (r0, r1)."""
    R0, R1, L1, L0 = c
    body = [('L', R0, R1)]
    if r1: body += _cap(R1, L1, d)
    body.append(('L', L1, L0))
    if r0: body += _cap(L0, R0, (-d[0], -d[1]))
    return _contour(body)


def _dir_fin(seg, end):
    """Direction du squelette à un bout (end=1 : sortante à la fin ; end=0 : entrante au début)."""
    if seg[0] == 'L': return unit(sub(seg[2], seg[1]))
    if end == 1: return unit(sub(seg[4], seg[3])) if dist(seg[4], seg[3]) > 1e-6 else unit(sub(seg[4], seg[2]))
    return unit(sub(seg[2], seg[1])) if dist(seg[2], seg[1]) > 1e-6 else unit(sub(seg[3], seg[1]))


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
    def _centre(self, e, o, spec, w):
        """Bout rond : le centre de la pointe. e = le bout demandé, o = l'autre bout (espace final). Coupe 'perp' : le
        centre est le bout (le demi-cercle dépasse de w/2). Coupe sur un repère ou le long d'une ligne : le centre
        recule sur l'axe jusqu'à ce que le demi-cercle soit TANGENT à cette ligne."""
        cut = self._cut(spec, e)
        if cut is None: return e
        d = unit(sub(e, o)); u = unit(cut[1])
        X_ = line_x(o, d, cut[0], u)
        k = abs(cross(u, d))
        if X_ is None or k < 1e-6: return e
        c = sub(X_, mul(d, (w/2)/k))
        if dot(sub(c, o), d) <= 1.0:
            if self.C.P.get('_tolerant'): return e
            raise ValueError(f'pointe ronde ({self.name}) : le trait est trop court pour reculer son bout jusqu\'au repère')
        return c

    def seg(self, p0, p1, w, c0='perp', c1='perp', hide='', rond=None):
        """Trait droit à la pointe ronde. rond : les bouts qui finissent en demi-cercle (par défaut : ceux qui ne sont
        pas cachés)."""
        a, b = self.f(p0), self.f(p1)
        rond = ''.join(k for k in '01' if k not in hide) if rond is None else rond
        a2 = self._centre(a, b, c0, w) if '0' in rond else a
        b2 = self._centre(b, a, c1, w) if '1' in rond else b
        ln = Line(a2, b2, w, None, None if '0' in rond else self._cut(c0, a), None if '1' in rond else self._cut(c1, b))
        ct = _capsule(ln.corners, ln.d, '0' in rond, '1' in rond)
        self.curves.append(ct); self.skel.append(('L', a2, b2))
        R0, R1, L1, L0 = ln.corners
        self.parts.append(('curve', [ct], [e for k, e in (('0', (R0, L0)), ('1', (R1, L1))) if k in hide]))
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

    def stroke(self, sk, w=None, c0=None, c1=None, hide='', rond=None):
        """Trait courbe à la pointe ronde : les bouts non cachés finissent en demi-cercle (voir _centre)."""
        w = self.C.w if w is None else w
        if sk.closed:
            st = Stroke(sk, w)
            self.curves += st.contours; self.skel += list(sk.segs)
            self.parts.append(('curve', st.contours, []))
            return st
        rond = ''.join(k for k in '01' if k not in hide) if rond is None else rond
        segs = sk.segs
        cut0 = self._cut(c0, segs[0][1]); cut1 = self._cut(c1, segs[-1][-1])
        if '0' in rond and cut0 is not None:
            if segs[0][0] != 'L': raise ValueError('coupe sur repère : le trait doit finir par un segment droit')
            segs[0] = ('L', self._centre(segs[0][1], segs[0][2], c0, w), segs[0][2])
        if '1' in rond and cut1 is not None:
            if segs[-1][0] != 'L': raise ValueError('coupe sur repère : le trait doit finir par un segment droit')
            segs[-1] = ('L', segs[-1][1], self._centre(segs[-1][2], segs[-1][1], c1, w))
        st = Stroke(sk, w, None if '0' in rond else cut0, None if '1' in rond else cut1)
        body = list(st.R)
        if '1' in rond: body += _cap(st.R[-1][-1], st.L[-1][-1], _dir_fin(segs[-1], 1))
        body += [_rev(x) for x in reversed(st.L)]
        if '0' in rond:
            d0 = _dir_fin(segs[0], 0); body += _cap(st.L[0][1], st.R[0][1], (-d0[0], -d0[1]))
        st.contours = [_contour(body)]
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
    # Le squelette est le chemin du CENTRE de la pointe (rayon r_ = w/2). Une ronde dépasse les repères de ov : le centre
    # de la pointe passe à top / bot ; un fût s'arrête au centre r_ sous le repère (son demi-cercle touche la ligne).
    r_ = w/2
    top, bot = X+ov-r_, -ov+r_
    cy = X/2; ry = (top-bot)/2

    def fxy(a, k):
        """Le point de l'ovale unité (tension k) à l'angle paramétrique a."""
        return super_arc(0.0, 0.0, 1.0, 1.0, k, a, a+0.5)[0][0]

    def ang_y(k, v, lo=0.0, hi=89.0):
        """L'angle (entre lo et hi) où l'ovale unité passe à la hauteur v (entre -1 et 1)."""
        for _ in range(50):
            m = (lo+hi)/2
            if fxy(m, k)[1] < v: lo = m
            else: hi = m
        return (lo+hi)/2

    def ang_x(k, u, lo=0.0, hi=89.5):
        """L'angle (entre lo et hi, quart haut-droit) où l'ovale unité passe à l'abscisse u (entre 0 et 1)."""
        for _ in range(50):
            m = (lo+hi)/2
            if fxy(m, k)[0] > u: lo = m
            else: hi = m
        return (lo+hi)/2

    def empreinte(g, cx_, cy_, ww=None):
        """Le point : l'empreinte de la pointe, un disque de diamètre w (ni plus, ni moins)."""
        g.dot(cx_, cy_, (w if ww is None else ww)/2, KC)

    # --- la panse de référence : o. Un ovale (0,57), jamais un cercle.
    c_o = C.cnt(338, 1.25)
    rx_o = (c_o+w)/2; cx_o = rx_o+r_
    g = G('o', 0x6F, sb=('R', 'R'), ax=cx_o); g.ring(cx_o, cy, rx_o, ry, w, sq)

    # --- c : la fin des courbes ouvertes. Le demi-cercle de la pointe prolonge la courbe ; l'arc s'arrête à A_C degrés
    #     de l'horizontale, en haut comme en bas (règle 7) : l'ouverture reste large.
    A_C = 50.0
    rx = (0.90*c_o+w)/2; cx = rx+r_
    g = G('c', 0x63, sb=('R', 0.55), ax=cx)
    g.stroke(g.sk().arc(cx, cy, rx, ry, A_C, 360-A_C, sq), w)

    # --- e : la barre, puis le tour de la panse qui part du bout droit de la barre et finit comme le bas du c.
    A_E = A_C-6.0

    def e_parts(g, x_off):
        rx = (0.94*c_o+w)/2; cx = x_off+rx+r_
        yb = 0.555*X-0.30*C.dw                                # axe de la barre (elle descend un peu en gras : l'œil reste ouvert)
        a_s = ang_y(sq, (yb-cy)/ry, -40.0, 40.0)              # là où l'ovale passe à la hauteur de la barre, à droite
        st = g.stroke(g.sk().arc(cx, cy, rx, ry, a_s, 360-A_E, sq), w, hide='0')
        p_d = (cx+rx*fxy(a_s, sq)[0], cy+ry*fxy(a_s, sq)[1])
        p_g = (cx+rx*fxy(180-a_s, sq)[0], cy+ry*fxy(180-a_s, sq)[1])
        g.seg(p_g, p_d, w, hide='0')                          # bout gauche caché dans la panse, bout droit rond sur son axe
        C.apertures['bouche du e'] = (yb-r_)-(cy+ry*fxy(-A_E, sq)[1]+r_)   # du dessous de la barre au haut du bout rond
        return cx
    g = G('e', 0x65, sb=('R', 0.7)); g.ax = e_parts(g, 0)

    # --- n h m u r : fûts + arches. L'ARCHE PART DU FÛT EN BIAIS (signature 3, « second passage ») : son bout est posé sur
    #     l'axe du fût, à l'angle A_N d'un ovale plus large que la lettre, et la fourche garde un angle vif.
    c_n = C.cnt(286, 1.1)
    x0 = r_; x1 = x0+w+c_n
    A_N = 142.0
    fxN, fyN = fxy(A_N, sq)
    ryN = 0.98*(x1-x0)/(1-fxN)                        # l'épaule : un ovale presque aussi haut que large

    def arch(g, xa, xb, a1=0.0, y1=0.0, k=1.0):
        """Arche du n : de l'axe du fût xa (bout caché, angle A_N) par-dessus l'épaule jusqu'au fût droit xb, qui
        descend jusqu'à y1 (bout rond tangent à la ligne). a1 > 0 : l'arche s'arrête là (bras du r)."""
        rx_ = k*(xb-xa)/(1-fxN); cx_ = xa-rx_*fxN; cy_ = top-ryN
        sk = g.sk().arc(cx_, cy_, rx_, ryN, A_N, a1, sq)
        if a1 == 0.0:
            sk.line(cx_+rx_, y1)
            return g.stroke(sk, w, c1='h', hide='0')
        return g.stroke(sk, w, hide='0')

    def arch_u(g, xa, xb):
        """Le n retourné : du haut du fût gauche, par le bas, jusqu'à l'axe du fût droit xb (bout caché)."""
        rx_ = (xb-xa)/(1-fxN); cx_ = xa+rx_; cy_ = bot+ryN
        return g.stroke(g.sk().move(xa, X).line(xa, cy_).arc(cx_, cy_, rx_, ryN, 180, 180+A_N, sq), w, c0='h', hide='1')
    g = G('n', 0x6E, sb=('S', 0.92)); g.stem(x0, 0, X); arch(g, x0, x1)
    g = G('h', 0x68, sb=('S', 0.92)); g.stem(x0, 0, ASC); arch(g, x0, x1)
    c_m = 0.86*c_n; xm1 = x0+w+c_m; xm2 = xm1+w+c_m
    g = G('m', 0x6D, sb=('S', 0.92)); g.stem(x0, 0, X); arch(g, x0, xm1)
    # la seconde arche part de l'AXE de la première, sur son épaule (au même angle que la première part du fût) : le
    # fût du milieu n'est droit que sous l'épaule, c'est donc là, en biais, que se pose le second passage.
    rx1_ = (xm1-x0)/(1-fxN); cx1_ = x0-rx1_*fxN; x_s2 = cx1_+rx1_*fxy(180-A_N, sq)[0]
    rx2_ = (xm2-x_s2)/(1-fxN); cx2_ = x_s2-rx2_*fxN
    g.stroke(g.sk().arc(cx2_, top-ryN, rx2_, ryN, A_N, 0, sq).line(xm2, 0), w, c1='h', hide='0')
    c_u = 0.96*c_n; xu1 = x0+w+c_u
    g = G('u', 0x75, sb=(0.92, 'S')); arch_u(g, x0, xu1); g.stem(xu1, 0, X)
    # r : l'arche du n, un peu plus étroite, arrêtée haut : son bras ne va pas chercher la lettre suivante (rn ≠ m).
    A_R = 50.0
    g = G('r', 0x72, sb=('S', 0.3)); g.stem(x0, 0, X); arch(g, x0, x1, A_R, k=0.86)

    # --- b d p q : fût + panse. La panse part du fût EN BIAIS, en haut et en bas, au même angle que l'arche du n.
    c_b = 0.96*c_o
    A_P = 180.0-A_N; fxP = fxy(A_P, sq)[0]

    def panse(g, xs, droite):
        """Panse accrochée au fût d'axe xs : à gauche du fût (d q, droite=False) ou à droite (b p)."""
        rxb_ = (w+c_b)/(1+fxP)
        if droite:
            cxb_ = xs+rxb_*fxP
            return g.stroke(g.sk().arc(cxb_, cy, rxb_, ry, 180-A_P, A_P-180, sq), w, hide='01'), cxb_
        cxb_ = xs-rxb_*fxP
        return g.stroke(g.sk().arc(cxb_, cy, rxb_, ry, A_P, 360-A_P, sq), w, hide='01'), cxb_
    rxb = (c_b+w)/2
    for name, uni, left_stem, y0_, y1_ in (('b', 0x62, True, 0, ASC), ('d', 0x64, False, 0, ASC),
                                           ('p', 0x70, True, DSC, X), ('q', 0x71, False, DSC, X)):
        if left_stem:
            g = G(name, uni, sb=('S', 'R')); g.stem(r_, y0_, y1_); _, g.ax = panse(g, r_, True)
        else:
            xs = r_+w+c_b
            g = G(name, uni, sb=('R', 'S')); g.stem(xs, y0_, y1_); _, g.ax = panse(g, xs, False)

    # --- g : un étage, ouvert — la panse et le fût du q ; le fût finit sous la ligne par un crochet qui s'arrête tôt.
    xs_g = r_+w+c_b
    g = G('g', 0x67, sb=('R', 'S'))
    _, g.ax = panse(g, xs_g, False)
    rh = (xs_g-0.15*w)/2; yh = 0.02*X; ryh = yh-(DSC-ov+r_)
    g.stroke(g.sk().move(xs_g, X).line(xs_g, yh).arc(xs_g-rh, yh, rh, ryh, 0, -146, sq), w, c0='h')

    # --- a : deux étages. Fût + épaule d'un geste (l'épaule finit comme le haut du c). La panse est celle du d en plus
    #     petit : elle part du fût en biais, au même angle, en haut et en bas (second passage).
    c_ab = C.cnt(232, 0.7)                                      # la panse se resserre moins en gras (sa contre-forme reste ouverte)
    xs = r_+w+c_ab+0.10*w
    # axe du haut de la panse : il MONTE avec la graisse — en gras la jonction haute remonte sur le fût et la
    # contre-forme garde 70 % de sa hauteur du Regular (elle tombait à 58 % : une fente).
    ybt = 0.512*X+0.345*C.dw
    rx_ab = (xs-r_)/(1+fxP); cx_ab = xs-rx_ab*fxP
    cy_ab = (ybt+bot)/2; ry_ab = (ybt-bot)/2
    g = G('a', 0x61, sb=(0.8, 'S'), ax=cx_ab+0.1*w)
    g.stroke(g.sk().arc(cx_ab, cy_ab, rx_ab, ry_ab, A_P, 360-A_P, sq), w, hide='01')
    # L'épaule finit comme le haut du c (le demi-cercle prolonge la courbe), plus haut en gras : la gorge, du haut de la
    # panse au bas du bout rond, est une cote mesurée (règle 13 bis). Angle linéaire en w.
    rx_s = 0.5*(xs-r_)+0.05*w; ry_s = 0.36*X; cy_s = top-ry_s
    a_sh = 146.0-0.500*(w-52)                                   # l'épaule finit plus haut en gras : la gorge reste ouverte
    g.stroke(g.sk().move(xs, 0).line(xs, cy_s).arc(xs-rx_s, cy_s, rx_s, ry_s, 0, a_sh, sq), w, c0='h')
    C.apertures['gorge du a'] = (cy_s+ry_s*fxy(a_sh, sq)[1]-r_)-(ybt+r_)

    # --- s : petite panse, épine, grande panse — un seul geste (bouts ronds).
    def s_shape(g, top_, bot_, c_bottom, ww, k):
        rx_b = (c_bottom+ww)/2; cx_b = rx_b+ww/2
        a_top = 40-14*fw
        ct, rx_t, ry_t, cb, ry_b = s_geometry(cx_b, top_, bot_, rx_b, k, a_top)
        sk = g.sk().arc(ct[0], ct[1], rx_t, ry_t, a_top, 270-16, k).arc(cb[0], cb[1], rx_b, ry_b, 90-16, -140-14*fw, k)
        g.stroke(sk, ww)
        return cx_b
    g = G('s', 0x73, sb=(0.6, 0.6)); g.ax = s_shape(g, top, bot, C.cnt(232, 1.2), w, sq)

    # --- f t j l : fût + crochet (quart d'ovale fini par le demi-cercle) ; barre posée dessus, à la hauteur d'x.
    rin = 64-0.10*C.dw; r = rin+r_
    # f (le f du logo) : le crochet d'un geste avec le fût, plus large que haut, qui finit en pointant vers la droite ;
    # la barre dépasse franchement des deux côtés. À 24 px, crochet et barre se lisent séparés.
    rf = 1.12*r; xf = 0.45*w+44+r_; cyf = ASC+ov-r_-rf
    g = G('f', 0x66, sb=(0.35, 0.22))
    g.stroke(g.sk().move(xf, 0).line(xf, cyf).arc(xf+1.30*rf, cyf, 1.30*rf, rf, 180, 60), w, c0='h')
    g.bar(0, xf+r_+0.62*w+72, X-r_, hide='')
    xt = 0.40*w+26+r_; ttop = X+(ASC-X)*0.6; cyt = bot+r
    g = G('t', 0x74, sb=(0.35, 0.3))
    g.stroke(g.sk().move(xt, ttop).line(xt, cyt).arc(xt+r, cyt, r, r, 180, 318), w, c0='h')
    g.bar(0, xt+r_+0.60*w+50, X-r_)
    dd = w                                             # le diamètre du point : celui de la pointe
    ydot = ASC+0.5*ov-r_
    xj = 2*r+0.1*w; cyj = DSC-ov+r_+r
    g = G('j', 0x6A, lref=xj-r_)
    g.stroke(g.sk().move(xj, X).line(xj, cyj).arc(xj-r, cyj, r, r, 0, -150), w, c0='h')
    empreinte(g, xj, ydot)
    g = G('i', 0x69); g.stem(r_, 0, X); empreinte(g, r_, ydot)
    g = G('dotlessi', 0x131); g.stem(r_, 0, X)
    # l à queue (signature 5) : le crochet du t, au pied d'un fût d'ascendante — il ne se confond ni avec I ni avec 1.
    # La queue est plus courte que le pied du t et remonte plus tôt : un crochet, pas une barre (sinon « le » se lit « Le »).
    rl = 44+0.40*w; cyl = bot+rl
    g = G('l', 0x6C, sb=('S', 0.45))
    g.stroke(g.sk().move(r_, ASC).line(r_, cyl).arc(r_+rl, cyl, rl, rl, 180, 296), w, c0='h')

    # --- k : fût ; le bras part de l'axe du fût ; la jambe part de l'axe du bras (second passage).
    def k_like(g, ww, htop, Wk, y_arm, f_leg, stem_top):
        g.stem(ww/2, 0, stem_top, ww)
        arm = g.seg((ww/2, y_arm), (Wk-ww/2, htop-ww/2), ww, hide='0')
        J = add(arm.a, mul(sub(arm.b, arm.a), f_leg))
        g.seg(F(J), (Wk-ww/2+0.04*Wk, ww/2), ww, hide='0')
    g = G('k', 0x6B, sb=('S', 'D')); k_like(g, w, X, 250+1.1*w, 0.28*X, 0.36, ASC)

    # --- v w x y z : diagonales. Une pointe est la pointe qui tourne : les deux traits finissent au MÊME centre
    #     (dehors un demi-cercle, dedans un angle vif).
    Wv = 300+1.05*w
    g = G('v', 0x76, sb=('D', 'D'), ax=Wv/2)
    g.seg((r_, X-r_), (Wv/2, r_), w); g.seg((Wv/2, r_), (Wv-r_, X-r_), w)
    Ww = 2*(262+0.82*w)-1.0*w; a1 = Ww*0.26
    g = G('w', 0x77, sb=('D', 'D'), ax=Ww/2)
    pts = [(r_, X-r_), (a1, r_), (Ww/2, X-r_), (Ww-a1, r_), (Ww-r_, X-r_)]
    for p_, q_ in zip(pts, pts[1:]): g.seg(p_, q_, w)
    Wx = 290+0.98*w
    g = G('x', 0x78, sb=('D', 'D'), ax=Wx/2)
    g.seg((r_, r_), (Wx-r_, X-r_), w); g.seg((Wx-r_, r_), (r_, X-r_), w)
    # y : la branche droite du v file droit jusqu'aux descendantes ; la gauche finit sur son axe.
    g = G('y', 0x79, sb=('D', 'D'), ax=Wv/2)
    dy_ = unit(sub((Wv/2, r_), (Wv-r_, X-r_)))
    yb_y = DSC+r_; xb_y = Wv-r_+dy_[0]*(yb_y-(X-r_))/dy_[1]
    g.seg((Wv-r_, X-r_), (xb_y, yb_y), w); g.seg((r_, X-r_), (Wv/2, r_), w, hide='1')
    Wz = 268+0.92*w
    g = G('z', 0x7A, sb=(0.5, 0.5))
    g.seg((r_, X-r_), (Wz-r_, X-r_), w); g.seg((Wz-r_, X-r_), (r_, r_), w); g.seg((r_, r_), (Wz-r_, r_), w)

    # --- œ : le o et le e partagent leur trait commun.
    g = G('oe', 0x153, sb=('R', 0.62))
    g.ring(cx_o, cy, rx_o, ry, w, sq); e_parts(g, 2*rx_o)

    # --- æ : le a (fût, épaule, panse) et un e dont le côté gauche est le fût du a. Le haut et le bas du e sont un même
    #     ovale, coupé par le fût : ils partent du fût en biais au même angle que l'arche du n (second passage).
    g = G('ae', 0xE6, sb=(0.8, 0.7), ax=xs)
    g.stroke(g.sk().arc(cx_ab, cy_ab, rx_ab, ry_ab, A_P, 360-A_P, sq), w, hide='01')
    # dans æ le fût n'a pas de pied : il part du point où la panse du a revient sur son axe (bout rond centré là,
    # qui couvre le bout caché de la panse) ; sous lui, les deux panses se rejoignent sans téton sur la ligne de base.
    y_ja = cy_ab-ry_ab*fxy(A_P, sq)[1]
    g.stroke(g.sk().move(xs, y_ja).line(xs, cy_s).arc(xs-rx_s, cy_s, rx_s, ry_s, 0, a_sh, sq), w)
    # le haut du e part de l'AXE de l'épaule du a (là où elle passe à la hauteur du départ), le bas de l'axe du fût
    rx_ae = 0.96*(0.94*c_o+w)/(1-fxN)
    y_st = cy+ry*fyN
    th_ = ang_y(sq, (y_st-cy_s)/ry_s, 0.0, 89.5)                    # angle de l'épaule (côté fût) à cette hauteur
    x_st = xs-rx_s+rx_s*fxy(th_, sq)[0]
    cx_ae = x_st-rx_ae*fxN
    b_ae = 180.0+ang_x(sq, (cx_ae-xs)/rx_ae)                        # le bas de l'ovale repasse sur l'axe du fût
    yb_ae = 0.555*X-0.30*C.dw
    a_s_ae = ang_y(sq, (yb_ae-cy)/ry, -40.0, 40.0)
    g.stroke(g.sk().arc(cx_ae, cy, rx_ae, ry, A_N, a_s_ae, sq), w, hide='01')
    g.stroke(g.sk().arc(cx_ae, cy, rx_ae, ry, b_ae, 360-A_E, sq), w, hide='0')
    g.seg((xs, yb_ae), (cx_ae+rx_ae*fxy(a_s_ae, sq)[0], yb_ae), w, hide='0')

    # ======================================================================== CAPITALES
    # La même pointe (cap_ratio 1 : W = w). Les fûts finissent au centre rC sous le repère ; les angles extérieurs sont
    # le demi-cercle de la pointe (deux traits qui finissent au même centre) ; les pointes des diagonales dépassent
    # comme les rondes (ovc), les bouts de fûts non.
    rC = W/2
    topC, botC = CAP+ovc-rC, -ovc+rC
    cyC = CAP/2; ryC = (topC-botC)/2
    bar_uc = CAP*0.5+0.25*W                              # repère : ligne des barres (H, E, G)

    c_H = C.cnt(400, 1.1, True)
    xh2 = W+c_H+W/2
    g = G('H', 0x48, 'uc'); g.stem(rC, 0, CAP, W); g.stem(xh2, 0, CAP, W); g.bar(rC, xh2, bar_uc, W, hide='01')
    # I à barres (signature 5) : deux barres à bouts ronds, le fût au milieu — ni l ni 1.
    WI = 0.26*CAP+1.3*W
    g = G('I', 0x49, 'uc', ax=WI/2); g.seg((WI/2, rC), (WI/2, CAP-rC), W, hide='01'); g.bar(0, WI, CAP-rC, W); g.bar(0, WI, rC, W)

    def arm(c): return W+c+0.45*C.dW                     # les bras s'allongent quand ça grossit
    # E F L : les barres partent de l'AXE du fût (bout caché) : au coin, le bout rond du fût fait l'angle extérieur.
    g = G('E', 0x45, 'uc', ('S', 0.42)); g.sb_adj = (0.0, 0.30); g.stem(rC, 0, CAP, W)
    g.bar(rC, arm(225), CAP-rC, W, hide='0'); g.bar(rC, arm(200), bar_uc, W, hide='0'); g.bar(rC, arm(240), rC, W, hide='0')
    g = G('F', 0x46, 'uc', ('S', 0.36)); g.sb_adj = (0.0, 0.30); g.stem(rC, 0, CAP, W)
    g.bar(rC, arm(225), CAP-rC, W, hide='0'); g.bar(rC, arm(200), bar_uc-0.3*W, W, hide='0')
    # L : bras long (0,53 capitale) — en petit corps, un L court se lit comme le l à queue.
    g = G('L', 0x4C, 'uc', ('S', 0.2)); g.sb_adj = (0.0, 0.25); g.stem(rC, 0, CAP, W); g.bar(rC, arm(262), rC, W, hide='0')
    WT = 2*(0.31*CAP+0.3*C.dW)+W
    g = G('T', 0x54, 'uc', (0.2, 0.2), ax=WT/2); g.bar(0, WT, CAP-rC, W); g.seg((WT/2, 0), (WT/2, CAP-rC), W, 'h', hide='1')

    # --- O C G Q : la panse capitale de référence — un ovale, pas un cercle.
    c_O = C.cnt(540, 1.3, True)
    rxO = (c_O+W)/2; cxO = rxO+rC
    g = G('O', 0x4F, 'uc', ('R', 'R'), ax=cxO); g.ring(cxO, cyC, rxO, ryC, W, sqc)
    A_CC = 46.0                                           # fin des courbes ouvertes des capitales (comme le c, un peu moins ouverte)
    rx = (0.90*c_O+W)/2; cx = rx+rC
    g = G('C', 0x43, 'uc', ('R', 0.5), ax=cx); g.stroke(g.sk().arc(cx, cyC, rx, ryC, A_CC, 360-A_CC, sqc), W)
    # G : le C qui remonte tout droit jusqu'à la ligne des barres ; la barre finit au même centre (coin du stylo).
    rx = (0.95*c_O+W)/2; cx = rx+rC
    g = G('G', 0x47, 'uc', ('R', 0.88), ax=cx)
    # le bas droit est un quart d'ovale plus bas (même largeur, même tangente au point bas) : la courbe devient verticale
    # bien sous la barre, et la barre se pose sur un fût droit (angle intérieur vif, pas une fente).
    ryG2 = 0.38*(topC-botC)
    g.stroke(g.sk().arc(cx, cyC, rx, ryC, A_CC, 270, sqc).arc(cx, botC+ryG2, rx, ryG2, 270, 360, sqc).line(cx+rx, bar_uc), W)
    g.seg((cx+0.08*rx, bar_uc), (cx+rx, bar_uc), W)
    # Q : le O + une queue droite qui traverse la panse, bout rond sur la demi-descendante.
    g = G('Q', 0x51, 'uc', ('R', 'R'), ax=cxO); g.ring(cxO, cyC, rxO, ryC, W, sqc)
    a = math.radians(-60)
    g.seg((cxO+rxO*0.30*math.cos(a), cyC+ryC*0.62*math.sin(a)), (cxO+rxO*1.04, DSC/2), W, 'perp', ('h', DSC/2))

    # --- D P R B : fût + panse d'un geste (barre, demi-ovale, barre), partie de l'axe du fût.
    def bowl(g, y_top, y_bot, c_in, kR, end_at_waist=False):
        ryb = (y_top-y_bot)/2; cyb = (y_top+y_bot)/2
        R = kR*c_in+W/2
        xc = W+c_in+W/2-R
        # au coin du haut, le bout de la panse est au centre du bout rond du fût : l'angle extérieur est le demi-cercle
        # de la pointe ; en bas, elle revient se poser sur l'axe du fût (bout caché).
        sk = g.sk().move(rC, y_top).line(xc, y_top).arc(xc, cyb, R, ryb, 90, -90, sqc)
        if end_at_waist:
            return g.stroke(sk, W, hide='01'), xc, R
        sk.line(rC, y_bot)
        return g.stroke(sk, W, hide='01'), xc, R
    g = G('D', 0x44, 'uc', ('S', 'R')); g.stem(rC, 0, CAP, W)
    bowl(g, CAP-rC, rC, C.cnt(480, 1.1, True), 0.64)
    ybP = 0.42*CAP
    c_P = C.cnt(300, 0.77, True)+0.2*C.dW
    g = G('P', 0x50, 'uc', ('S', 0.85)); g.stem(rC, 0, CAP, W)
    bowl(g, CAP-rC, ybP+rC, c_P, 0.58)
    # R : le P + une jambe droite qui part de l'axe de la barre basse de la panse (second passage).
    WR = W+c_P+W+0.25*W+40
    g = G('R', 0x52, 'uc', ('S', 'D')); g.stem(rC, 0, CAP, W)
    _, xcP, RP = bowl(g, CAP-rC, ybP+rC, c_P, 0.58)
    g.seg((xcP-0.10*RP, ybP+rC), (WR-rC, rC), W, hide='0')
    ymB = 0.54*CAP
    g = G('B', 0x42, 'uc', ('S', 0.55)); g.stem(rC, 0, CAP, W)
    bowl(g, CAP-rC, ymB, C.cnt(262, 0.77, True)+0.25*C.dW, 0.58, end_at_waist=True)
    bowl(g, ymB, rC, C.cnt(300, 0.77, True)+0.25*C.dW, 0.58)

    # --- U J : fûts et demi-panse d'un seul geste.
    c_U = 0.95*c_H; x2 = W+c_U+W/2
    rxU = (x2-W/2)/2; cyU = botC+1.05*rxU
    g = G('U', 0x55, 'uc', (0.9, 0.9), ax=W/2+rxU)
    g.stroke(g.sk().move(W/2, CAP).line(W/2, cyU).arc(W/2+rxU, cyU, rxU, 1.05*rxU, 180, 360, sqc).line(x2, CAP), W, c0='h', c1='h')
    rJ = (C.cnt(180, 0.6, True)+W)/2+W/2
    xsJ = 2*rJ-W/2+0.1*W
    g = G('J', 0x4A, 'uc', (0.35, 'S'))
    g.stroke(g.sk().move(xsJ, CAP).line(xsJ, botC+rJ).arc(xsJ-(rJ-W/2), botC+rJ, rJ-W/2, rJ, 0, -150, sqc), W, c0='h')
    g = G('S', 0x53, 'uc', (0.62, 0.62)); g.ax = s_shape(g, topC, botC, C.cnt(330, 1.1, True), W, sqc)

    # --- A V W M N X Y Z K : les centres de la pointe. Une pointe (A V W M) est la pointe qui tourne : les deux traits
    #     finissent au même centre, qui dépasse comme une ronde (ovc).
    WA = 0.80*CAP+0.7*W
    g = G('A', 0x41, 'uc', ('D', 'D'), ax=WA/2)
    pa = (WA/2, CAP+ovc-rC)
    dl = g.seg((rC, rC), pa, W); dr = g.seg(pa, (WA-rC, rC), W)
    yA = 0.27*CAP+rC                                     # axe de la barre
    g.seg(F((dl.xat(yA), yA)), F((dr.xat(yA), yA)), W, hide='01')
    WV = 0.95*WA
    g = G('V', 0x56, 'uc', ('D', 'D'), ax=WV/2)
    pv = (WV/2, -ovc+rC)
    g.seg((rC, CAP-rC), pv, W); g.seg(pv, (WV-rC, CAP-rC), W)
    WW = 2*(0.60*CAP+0.6*W)-1.0*W
    g = G('W', 0x57, 'uc', ('D', 'D'), ax=WW/2)
    a1 = WW*0.27
    pts = [(rC, CAP-rC), (a1, -ovc+rC), (WW/2, CAP-rC), (WW-a1, -ovc+rC), (WW-rC, CAP-rC)]
    for p_, q_ in zip(pts, pts[1:]): g.seg(p_, q_, W)
    WM = 0.92*CAP+1.2*W
    g = G('M', 0x4D, 'uc')
    g.stem(rC, 0, CAP, W); g.stem(WM-rC, 0, CAP, W)
    pm = (WM/2, -ovc+rC)
    g.seg((rC, CAP-rC), pm, W); g.seg(pm, (WM-rC, CAP-rC), W)
    WN = 2*W+C.cnt(430, 1.1, True)
    g = G('N', 0x4E, 'uc')
    g.stem(rC, 0, CAP, W); g.stem(WN-rC, 0, CAP, W); g.seg((rC, CAP-rC), (WN-rC, rC), W)
    WX = 0.66*CAP+0.8*W
    g = G('X', 0x58, 'uc', ('D', 'D'), ax=WX/2)
    g.seg((rC, rC), (WX-rC, CAP-rC), W); g.seg((WX-rC, rC), (rC, CAP-rC), W)
    # Y : les deux bras et le fût finissent au même centre (la fourche).
    WY = 0.94*WA; yv = 0.42*CAP
    g = G('Y', 0x59, 'uc', ('D', 'D'), ax=WY/2)
    pj = (WY/2, yv)
    g.seg((rC, CAP-rC), pj, W); g.seg((WY-rC, CAP-rC), pj, W); g.seg(pj, (WY/2, rC), W)
    WZ = 0.57*CAP+0.7*W
    g = G('Z', 0x5A, 'uc', (0.45, 0.45))
    g.seg((0.03*WZ+rC, CAP-rC), (WZ-rC, CAP-rC), W); g.seg((WZ-rC, CAP-rC), (rC, rC), W); g.seg((rC, rC), (WZ-rC, rC), W)
    g = G('K', 0x4B, 'uc', ('S', 'D')); k_like(g, W, CAP, 0.56*CAP+0.9*W, 0.34*CAP, 0.30, CAP)

    # --- Æ : la jambe gauche du A monte jusqu'au coin du E ; le fût, la barre du haut et la jambe finissent au même
    #     centre (coin du stylo) ; la barre du A va de la jambe au fût.
    xJ = 0.60*CAP+0.7*W
    g = G('AE', 0xC6, 'uc', ('D', 0.42)); g.sb_adj = (0.0, 0.30)
    dAE = g.seg((rC, rC), (xJ, CAP-rC), W); g.seg((xJ, rC), (xJ, CAP-rC), W)
    g.bar(xJ, xJ+arm(205), CAP-rC, W, hide='0'); g.bar(xJ, xJ+arm(180), bar_uc, W, hide='0'); g.bar(xJ, xJ+arm(220), rC, W, hide='0')
    yAE = 0.27*CAP+rC
    g.seg(F((dAE.xat(yAE), yAE)), (xJ, yAE), W, hide='01')

    # --- Œ : le O et le E partagent le fût.
    rx = (0.80*c_O+W)/2; cx = rx+rC; xs = cx+rx
    g = G('OE', 0x152, 'uc', ('R', 0.42)); g.sb_adj = (0.0, 0.30)
    g.ring(cx, cyC, rx, ryC, W, sqc); g.stem(xs, 0, CAP, W)
    e_arm = lambda c: xs+W/2+c+0.45*C.dW
    g.bar(xs, e_arm(215), CAP-rC, W, hide='0'); g.bar(xs, e_arm(190), bar_uc, W, hide='0'); g.bar(xs, e_arm(230), rC, W, hide='0')

    # ======================================================================== CHIFFRES
    # Alignés (hauteur des capitales) et tabulaires (même chasse, réglé par le style). La même pointe que les lettres.
    # Les chiffres se dessinent deux fois : par défaut (alignés, tabulaires : "tabular_figures") et en .pnum, les mêmes
    # dessins à chasse proportionnelle, que le texte courant demande (CSS : font-variant-numeric: proportional-nums).
    def chiffres(sfx):
        fig = lambda name, uni, sb, ax=None: G(name+sfx, uni if not sfx else None, 'fig', sb, ax)
        # 0 : plus étroit que O (les deux tiers de sa largeur) — c'est sa largeur seule qui le sépare du O (signature 5).
        W0 = 0.52*CAP+1.0*W
        g = fig('zero', 0x30, ('R', 'R'), W0/2); g.ring(W0/2, cyC, (W0-W)/2, ryC, W, sqc)

        # 1 : le fût, et un drapeau droit qui part du centre de son bout haut (coin du stylo) et descend vers la gauche.
        x1 = 140+0.4*W
        g = fig('one', 0x31, (0.7, 1.3))
        xs1 = x1+rC
        g.stem(xs1, 0, CAP, W)
        g.seg((xs1-0.30*CAP+0.1*W, CAP-0.255*CAP-0.3*W), (xs1, CAP-rC), W)

        # 2 : boucle, droite TANGENTE à la boucle jusqu'au centre du pied (coin du stylo), puis la base.
        W2 = 0.45*CAP+1.1*W
        rx2 = (W2-W)/2; cx2 = W2/2; ry2 = 0.25*(topC-botC); cy2 = topC-ry2
        pied2 = (rC, rC)

        def miss(th):
            P_ = super_arc(cx2, cy2, rx2, ry2, sqc, 158, th)[-1]
            T = unit(sub(P_[3], P_[2]))
            return cross(T, sub(pied2, P_[3])), P_[3]
        lo, hi = -75.0, 20.0
        for _ in range(50):
            m = (lo+hi)/2
            if miss(m)[0] > 0: lo = m
            else: hi = m
        th = (lo+hi)/2
        g = fig('two', 0x32, (0.55, 0.55))
        g.stroke(g.sk().arc(cx2, cy2, rx2, ry2, 158, th, sqc).line(*pied2), W)
        g.seg(pied2, (W2-rC, rC), W)

        # 3 : deux panses ; celle du haut finit cachée dans la taille de celle du bas, qui part à gauche d'un bout rond.
        W3 = 0.46*CAP+1.1*W
        tot = (CAP+2*ovc-W)/2
        ryl, ryu = 0.54*tot, 0.46*tot
        rxl = (W3-W)/2; rxu = 0.88*rxl
        cxl = W3/2+0.03*W3; y_w = botC+2*ryl
        g = fig('three', 0x33, (0.5, 'R'))
        g.stroke(g.sk().arc(cxl, y_w+ryu, rxu, ryu, 150, -90, sqc), W, hide='1')
        g.stroke(g.sk().move(cxl-0.36*rxl, y_w).line(cxl, y_w).arc(cxl, y_w-ryl, rxl, ryl, 90, -150, sqc), W)

        # 4 : fût, diagonale, barre. La diagonale part du coin gauche de la barre et rejoint le haut du fût : deux coins du
        #     stylo (en bas à gauche, en haut).
        W4 = 0.56*CAP+1.15*W; xs4 = 0.72*W4; yb4 = 0.27*CAP-0.1*C.dW+rC
        g = fig('four', 0x34, (0.2, 0.5))
        g.stem(xs4, 0, CAP, W)
        g.seg((rC, yb4), (xs4, CAP-rC), W)
        g.seg((rC, yb4), (W4-rC, yb4), W)

        # 5 : barre, fût court, puis une GRANDE panse qui porte le chiffre ; deux coins du stylo (haut et bas du fût).
        W5 = 0.48*CAP+1.1*W
        xs5 = rC+0.04*W5
        # PROPORTIONS : la panse fait 59 % de la hauteur du squelette ; le reste est le COU (règle 13 bis).
        cx5 = 0.47*W5; rx5 = W5-rC-cx5; ry5 = 0.2964*(CAP-rC-botC); cy5 = botC+ry5; y_bt = cy5+ry5
        g = fig('five', 0x35, (0.55, 'R'))
        g.seg((xs5, y_bt), (xs5, CAP-rC), W)
        g.bar(xs5, 0.90*W5, CAP-rC, W, hide='0')
        g.stroke(g.sk().move(xs5, y_bt).line(cx5, y_bt).arc(cx5, cy5, rx5, ry5, 90, -146, sqc), W)

        # 9 : UN geste — boucle, descente droite, crochet. 6 = le 9 retourné.
        W9 = 0.50*CAP+1.1*W
        rx9 = (W9-W)/2; cx9 = W9/2; ry9 = 0.309*(topC-botC); cy9 = topC-ry9; xs9 = cx9+rx9
        rh9 = 1.011*rx9; ryh9 = 0.269*(topC-botC); yh9 = botC+ryh9

        def nine(g):
            g.stroke(g.sk().arc(cx9, cy9, rx9, ry9, 360, 0, sqc).line(xs9, yh9).arc(xs9-rh9, yh9, rh9, ryh9, 0, -144, sqc), W)
        g = fig('nine', 0x39, (0.6, 'R')); nine(g)
        g = fig('six', 0x36, ('R', 0.6)); g.pre = lambda p: (W9-p[0], CAP-p[1]); nine(g)

        # 7 : barre et diagonale qui finissent au même centre (coin du stylo en haut à droite).
        W7 = 0.48*CAP+0.9*W
        g = fig('seven', 0x37, (0.5, 0.3))
        g.seg((0, CAP-rC), (W7-rC, CAP-rC), W, c0='v'); g.seg((W7-rC, CAP-rC), (0.22*W7+rC, rC), W)

        # 8 : deux boucles qui se touchent à la taille.
        W8 = 0.48*CAP+1.1*W
        rxl8 = (W8-W)/2; cyl8 = botC+ryl
        g = fig('eight', 0x38, ('R', 'R'), W8/2)
        g.ring(W8/2, cyl8, rxl8, ryl, W, sqc); g.ring(W8/2, cyl8+ryl+ryu, 0.86*rxl8, ryu, W, sqc)
    for sfx_ in ('', '.pnum'): chiffres(sfx_)
    fig = lambda name, uni, sb, ax=None: G(name, uni, 'fig', sb, ax)

    # € : le C des chiffres et deux barres du trait des lettres ; le signe s'élargit avec la graisse.
    We = 0.50*CAP+1.3*W; rxe = (We-W)/2
    g = fig('euro', 0x20AC, (0.4, 0.5))
    g.stroke(g.sk().arc(We/2+0.06*We, cyC, rxe, ryC, 44, 316, sqc), W)
    for dy in (0.085*CAP+0.45*W, -0.085*CAP-0.45*W):
        g.bar(0, We/2+0.06*We+0.15*rxe, cyC+dy, W, hide='')

    # ======================================================================== PONCTUATION ET SIGNES
    # Règle 42 bis : un point est un bout de trait sans longueur (l'EMPREINTE de la pointe, diamètre w) ; une virgule,
    # une apostrophe, un guillemet anglais sont un trait court de la même pointe qui part de l'empreinte ; un tiret, un
    # +, une flèche sont des traits à bouts ronds. Tout a le trait des lettres (w).
    pun = lambda name, uni, sb, ax=None: G(name, uni, 'punct', sb, ax)
    g = pun('period', 0x2E, (0.85, 0.85)); empreinte(g, r_, r_)

    # LA VIRGULE : un seul arc de cercle, régulier d'un bout à l'autre (pas de partie droite, pas de coude) : il part de
    # l'empreinte un peu vers la droite et tourne de 74° jusqu'à son bout rond, en bas à gauche. Lv : la descente, de
    # centre à centre. La même forme pour ; ’ ‘ “ ” (règle 42).
    Lv = 0.17*X+0.75*w
    AV0, AV1 = 12.0, -62.0
    s0, c0_ = math.sin(math.radians(AV0)), math.cos(math.radians(AV0))
    s1, c1_ = math.sin(math.radians(-AV1)), math.cos(math.radians(-AV1))
    Rv = Lv/(s0+s1)
    kv = (c0_-c1_+1.0-c0_)*Rv/Lv                            # largeur du trait (de centre à centre), en parts de Lv

    def virgule(g, yc, x_ref=0.0, haut=False):
        """La virgule, son empreinte (centre en yc) en haut ; haut=True : la même tournée d'un demi-tour (guillemet
        ouvrant), l'empreinte en bas. x_ref : le bord gauche de l'encre. Renvoie le x du centre de l'empreinte."""
        if haut:
            xd = x_ref+r_+(1.0-c0_)*Rv
            cxv, cyv = xd+Rv*c0_, yc+Rv*s0
            g.stroke(g.sk().arc(cxv, cyv, Rv, Rv, 180+AV0, 180+AV1, KC), w)
            return xd
        xd = x_ref+r_+(c0_-c1_)*Rv
        cxv, cyv = xd-Rv*c0_, yc-Rv*s0
        g.stroke(g.sk().arc(cxv, cyv, Rv, Rv, AV0, AV1, KC), w)
        return xd
    g = pun('comma', 0x2C, (0.85, 0.85)); xcv = virgule(g, r_)
    # : et ; — le point du haut pose son BAS juste au-dessus du repère du milieu (X/2 + 12 u), à toutes les graisses (il
    # grandit vers le haut) ; demande de la personne : « les point du haut de ; et : devrait être placé juste au dessus de
    # ce repère ». Le point bas du : et la virgule du ; restent sur la ligne de base.
    y_pt = X/2+12+r_
    g = pun('colon', 0x3A, (0.85, 0.85)); empreinte(g, r_, r_); empreinte(g, r_, y_pt)
    g = pun('semicolon', 0x3B, (0.85, 0.85)); virgule(g, r_); empreinte(g, xcv, y_pt)
    yq = CAP-r_                                            # guillemets anglais et apostrophe : l'empreinte touche la capitale
    stq = w+kv*Lv+46+0.3*w                                 # pas entre les deux traits d'un guillemet double
    g = pun('quoteright', 0x2019, (0.9, 0.9)); virgule(g, yq)
    g = pun('quoteleft', 0x2018, (0.9, 0.9)); virgule(g, yq-Lv, haut=True)
    g = pun('quotedblright', 0x201D, (0.9, 0.9)); virgule(g, yq); virgule(g, yq, stq)
    g = pun('quotedblleft', 0x201C, (0.9, 0.9)); virgule(g, yq-Lv, haut=True); virgule(g, yq-Lv, stq, haut=True)
    g = pun('periodcentered', 0xB7, (0.85, 0.85)); empreinte(g, r_, X/2)
    pas3 = 2.0*w+0.18*X                                    # points de suspension : trois empreintes
    g = pun('ellipsis', 0x2026, (0.85, 0.85))
    for k_ in range(3): empreinte(g, r_+k_*pas3, r_)
    # ° : un anneau de la même pointe (forme fermée, sans bout : la seule exception de la règle 42 bis) ; il grandit avec
    # le trait pour que son œil reste ouvert.
    rdg = 0.10*CAP+0.40*w
    g = pun('degree', 0xB0, (0.6, 0.9)); g.ring(rdg+r_, CAP-rdg-r_, rdg, rdg, w, sq)
    hq_ = 0.27*CAP
    g = pun('quotesingle', 0x27, (1, 1)); g.stem(r_, CAP-hq_, CAP)
    g = pun('quotedbl', 0x22, (1, 1)); g.stem(r_, CAP-hq_, CAP); g.stem(r_+w+56+0.4*w, CAP-hq_, CAP)
    y_ex = 1.6*w+34                                        # bas du trait du ! et du ? : un blanc franc au-dessus du point
    g = pun('exclam', 0x21, (1, 1)); g.stem(r_, y_ex, CAP); empreinte(g, r_, r_)
    # ? : crochet, petit virage inverse, descente — un seul geste, et l'empreinte dessous.
    Wq = 0.44*CAP+0.5*w
    Tq = CAP+ovc-r_; Hq = Tq-(y_ex+r_)                     # hauteur du squelette, du haut du crochet au bas du trait
    rq = (Wq-w)/2; ryq = 0.30*Hq; r2 = 0.12*Hq+0.3*w
    xsq = Wq/2-0.15*rq; cq = (xsq+r2, Tq-ryq)
    g = pun('question', 0x3F, (0.6, 0.6))
    g.stroke(g.sk().arc(cq[0], cq[1], rq, ryq, 150, -90, sq).arc(cq[0], cq[1]-ryq-r2, r2, r2, 90, 180).line(xsq, y_ex), w, c1='h')
    empreinte(g, xsq, r_)
    Wh = 215+0.35*w
    # LES TROIS TIRETS sur le repère du milieu des minuscules (X/2) : « Q2 — Les tirets – et — : a (les trois au milieu des
    # minuscules) ». L'axe des capitales (0,5 CAP) ne sert plus qu'aux flèches.
    axe = 0.5*CAP
    g = pun('hyphen', 0x2D, (0.85, 0.85)); g.bar(0, Wh, X*0.5)
    g = pun('endash', 0x2013, (0.45, 0.45)); g.bar(0, 500, X*0.5)
    g = pun('emdash', 0x2014, (0.3, 0.3)); g.bar(0, 940, X*0.5)
    # _ : sous la ligne de base et plus long que le trait d'union : ils ne se confondent pas.
    Wu = 470+0.4*w
    g = pun('underscore', 0x5F, (0.1, 0.1)); g.bar(0, Wu, -95-r_)
    ptop, pbot = CAP+70, DSC*0.62; pw = 170+0.4*w
    cyp = (ptop+pbot)/2; ryp = (ptop-pbot)/2-r_; rxp = 1.6*pw-r_
    g = pun('parenleft', 0x28, (1.0, 0.5)); g.stroke(g.sk().arc(1.6*pw, cyp, rxp, ryp, 118, 242), w)
    g = pun('parenright', 0x29, (0.5, 1.0)); g.stroke(g.sk().arc(-rxp*math.cos(math.radians(62)), cyp, rxp, ryp, -62, 62), w)
    # [ ] : un fût et deux bras ; coins du stylo.
    bk = 120+0.5*w
    g = pun('bracketleft', 0x5B, (1.0, 0.5))
    g.seg((r_+bk, ptop-r_), (r_, ptop-r_), w); g.seg((r_, ptop-r_), (r_, pbot+r_), w); g.seg((r_, pbot+r_), (r_+bk, pbot+r_), w)
    g = pun('bracketright', 0x5D, (0.5, 1.0))
    g.seg((r_, ptop-r_), (r_+bk, ptop-r_), w); g.seg((r_+bk, ptop-r_), (r_+bk, pbot+r_), w); g.seg((r_+bk, pbot+r_), (r_, pbot+r_), w)
    # { } : deux traits qui finissent au même centre, à la pointe du milieu (coin du stylo) ; crochets en quart d'ovale.
    rb_ = 62+0.35*w; ym_ = (ptop+pbot)/2

    def accolade(g, s_):
        xv = r_+rb_ if s_ > 0 else r_+rb_                  # axe du fût de l'accolade (avant miroir)
        g.pre = None if s_ > 0 else (lambda p: (2*(r_+rb_)-p[0], p[1]))
        g.stroke(g.sk().arc(xv+rb_, ptop-r_-rb_, rb_, rb_, 90, 180).line(xv, ym_+rb_).arc(xv-rb_, ym_+rb_, rb_, rb_, 0, -90), w)
        g.stroke(g.sk().arc(xv+rb_, pbot+r_+rb_, rb_, rb_, 270, 180).line(xv, ym_-rb_).arc(xv-rb_, ym_-rb_, rb_, rb_, 0, 90), w)
    g = pun('braceleft', 0x7B, (0.8, 0.5)); accolade(g, 1)
    g = pun('braceright', 0x7D, (0.5, 0.8)); accolade(g, -1)
    g = pun('slash', 0x2F, (0.15, 0.15)); g.seg((r_, -120+r_), (300+0.3*w-r_, CAP+40-r_), w)
    g = pun('backslash', 0x5C, (0.15, 0.15)); g.seg((r_, CAP+40-r_), (300+0.3*w-r_, -120+r_), w)
    g = pun('bar', 0x7C, (1.0, 1.0)); g.seg((r_, pbot+r_), (r_, ptop-r_), w)
    # L'AXE DES SIGNES MATHÉMATIQUES : 0,55 X (292 u), près des minuscules — « Q1 — L'axe de + − = < > × ÷ ± : c (près des
    # minuscules) ». Un seul axe pour + − = × ÷ ± < > ≤ ≥ ≈ ≠ ~, à toutes les graisses.
    pwid = 370+0.8*w; pc = 0.55*X                          # les signes s'élargissent avec le trait (règle 1 bis)
    g = pun('minus', 0x2212, (0.8, 0.8)); g.bar(0, pwid, pc)
    g = pun('plus', 0x2B, (0.8, 0.8)); g.bar(0, pwid, pc); g.stem(pwid/2, pc-pwid/2, pc+pwid/2, w)
    ecq = 48+0.45*w                                        # demi-écart des deux barres du =
    g = pun('equal', 0x3D, (0.8, 0.8)); g.bar(0, pwid, pc+ecq); g.bar(0, pwid, pc-ecq)
    # ≠ : le = barré d'un trait de la même pointe
    g = pun('notequal', 0x2260, (0.8, 0.8)); g.bar(0, pwid, pc+ecq); g.bar(0, pwid, pc-ecq)
    g.seg((pwid/2-0.20*pwid, pc-0.42*pwid+r_), (pwid/2+0.20*pwid, pc+0.42*pwid-r_), w)
    # ÷ : le moins et deux empreintes
    dvd = 0.5*w+60+0.5*w
    g = pun('divide', 0xF7, (0.8, 0.8)); g.bar(0, pwid, pc); empreinte(g, pwid/2, pc+dvd); empreinte(g, pwid/2, pc-dvd)
    # ± : le + du signe plus, réduit mais CARRÉ (deux branches de même longueur), et le − de même largeur dessous ;
    # l'ensemble est centré sur l'axe des signes. Un signe composé garde les proportions du signe qu'il
    # contient.
    # Sur l'axe bas (292 u), le ± et ≤ ≥ sont réduits à 0,70 dans leur ensemble (le + reste carré, le − de sa largeur,
    # le chevron garde les proportions du <) : à 0,86 ils passaient sous la ligne de base en gras (−18 et −24 u).
    kpm = 0.70; spm = kpm*pwid; gpm = 0.45*w+36                # côté du +, blanc entre le + et le −
    Hpm = spm+gpm+w; xpm = (pwid-spm)/2
    g = pun('plusminus', 0xB1, (0.8, 0.8))
    ypm = pc+Hpm/2-spm/2                                       # centre du +
    g.bar(xpm, xpm+spm, ypm); g.stem(pwid/2, ypm-spm/2, ypm+spm/2, w); g.bar(xpm, xpm+spm, pc-Hpm/2+r_)
    sx = 0.36*pwid                                         # × : le + tourné d'un huitième de tour, bras plus courts
    g = pun('multiply', 0xD7, (0.8, 0.8))
    g.seg((r_, pc-sx+r_), (2*sx-r_, pc+sx-r_), w); g.seg((r_, pc+sx-r_), (2*sx-r_, pc-sx+r_), w)
    # < > ≤ ≥ : des chevrons à pointe ronde (la pointe qui tourne), sur l'axe des signes.
    hch = 0.36*pwid

    def chevron(g, x_pt, x_bt, yc_, h_):
        pt = (x_pt, yc_); g.seg((x_bt, yc_+h_), pt, w); g.seg(pt, (x_bt, yc_-h_), w)
    g = pun('less', 0x3C, (0.8, 0.8)); chevron(g, r_, pwid-r_, pc, hch)
    g = pun('greater', 0x3E, (0.8, 0.8)); chevron(g, pwid-r_, r_, pc, hch)
    # ≤ ≥ : le chevron de < réduit en gardant ses proportions, une barre de même largeur dessous, l'ensemble centré sur
    # l'axe des signes.
    kle = 0.70; sple = kle*(pwid-w); hle = kle*hch            # largeur et demi-hauteur du chevron, de centre à centre
    Hle = 2*hle+w+gpm+w; xle = (pwid-sple-w)/2
    yle = pc+Hle/2-hle-r_                                     # axe (pointe) du chevron
    g = pun('lessequal', 0x2264, (0.8, 0.8)); chevron(g, xle+r_, xle+r_+sple, yle, hle); g.bar(xle, xle+sple+w, pc-Hle/2+r_)
    g = pun('greaterequal', 0x2265, (0.8, 0.8)); chevron(g, xle+r_+sple, xle+r_, yle, hle); g.bar(xle, xle+sple+w, pc-Hle/2+r_)
    # ~ ≈ : une onde, deux demi-ovales d'un seul geste (bouts ronds).
    def onde(g, y_):
        """Une onde : le haut d'un ovale puis le bas du suivant, raccordés à mi-pente (jamais à la verticale)."""
        a_ = (1.1*pwid-w)/3.464; b_ = 0.10*pwid+0.30*w
        x1_ = r_+0.866*a_
        g.stroke(g.sk().arc(x1_, y_-b_/2, a_, b_, 150, 30, KC).arc(x1_+1.732*a_, y_+b_/2, a_, b_, 210, 330, KC), w)
    g = pun('asciitilde', 0x7E, (0.8, 0.8)); onde(g, pc)
    g = pun('approxequal', 0x2248, (0.8, 0.8)); onde(g, pc+ecq+0.06*pwid+0.1*w); onde(g, pc-ecq-0.06*pwid-0.1*w)
    # ^ : un chevron vers le haut, plus grand que l'accent
    Wci = 0.62*pwid+0.4*w
    g = pun('asciicircum', 0x5E, (0.7, 0.7)); g.seg((r_, 0.46*CAP+r_), (Wci/2, CAP-r_), w); g.seg((Wci/2, CAP-r_), (Wci-r_, 0.46*CAP+r_), w)
    # * : cinq branches qui partent du même centre, en haut de la ligne
    Ra = 0.17*CAP+0.25*w; ca = (Ra*math.cos(math.radians(18))+r_, CAP-r_-Ra)
    g = pun('asterisk', 0x2A, (0.7, 0.7))
    for k_ in range(5):
        an = math.radians(90+72*k_)
        g.seg(ca, (ca[0]+Ra*math.cos(an), ca[1]+Ra*math.sin(an)), w)
    # # : deux fûts penchés, deux barres ; les blancs du milieu restent ouverts en gras.
    pn = 0.17*CAP; en = 0.215*CAP+0.55*w
    Wn = 0.36*CAP+pn+en+1.1*w; xn = 0.5*(Wn-pn-en)
    g = pun('numbersign', 0x23, (0.6, 0.6))
    for x_ in (xn, xn+en): g.seg((x_, r_), (x_+pn, CAP-r_), w)
    for y_ in (0.5*CAP-0.5*en, 0.5*CAP+0.5*en): g.bar(0, Wn, y_)
    # % : deux petits zéros et une barre oblique qui passe entre eux.
    ryp_ = 0.25*CAP-0.5*w; rxp_ = 0.105*CAP+0.34*w; lp_ = 2*rxp_+w
    Wp = 2*lp_+0.12*CAP+0.7*w; dp_ = 0.50*CAP
    g = pun('percent', 0x25, (0.6, 0.6))
    g.ring(0.5*lp_, CAP+ovc-r_-ryp_, rxp_, ryp_, w, sqc); g.ring(Wp-0.5*lp_, -ovc+r_+ryp_, rxp_, ryp_, w, sqc)
    g.seg((0.5*(Wp-dp_), r_), (0.5*(Wp+dp_), CAP-r_), w)
    # @ : un a à un étage dont le fût tourne sous la lettre et l'entoure d'un seul geste (bout rond).
    Wat = 0.975*CAP+1.43*w; hat, bat = 0.97*CAP, 0.55*DSC
    cya = 0.5*(hat+bat); Rya = 0.5*(hat-bat)-r_; Rxa = 0.5*Wat-r_
    r2x = 0.078*CAP+0.68*w; xsa = Wat-r_-2*r2x
    rya_ = 0.24*(hat-bat)-r_; rxa_ = 0.5*(xsa-1.5*w-(0.22*CAP-0.5*w))
    g = pun('at', 0x40, (0.6, 0.6))
    g.ring(xsa-rxa_, cya, rxa_, rya_, w, sqc)
    g.stroke(g.sk().move(xsa, cya+rya_+0.25*w).line(xsa, cya).arc(xsa+r2x, cya, r2x, 0.80*rya_, 180, 360)
             .arc(0.5*Wat, cya, Rxa, Rya, 0, 300, sqc), w, c0='h')
    # & : un seul geste (signes.py) ; bouts ronds.
    He = CAP+2*ovc-w; y0e = -ovc+r_
    rxb_e = 0.262*He+0.13*w; rxt_e = 0.178*He+0.10*w
    panse_e = (r_+rxb_e, y0e+0.270*He, rxb_e, 0.270*He)
    boucle_e = (r_+rxb_e+0.038*He, y0e+He-0.192*He, rxt_e, 0.192*He)
    pied_e = (r_+2.60*rxb_e, 0.0)
    t1e, t2e, b1e = signes.esperluette(pied_e, boucle_e, panse_e, KC)
    pb_, tb_ = signes.sur_ovale(panse_e, KC, -32.0, 1)
    g = pun('ampersand', 0x26, (0.6, 0.5))
    g.stroke(g.sk().move(*pied_e).arc(*boucle_e, t1e, t2e, KC).arc(*panse_e, b1e, 328.0, KC)
             .line(pb_[0]+(0.22*He+0.22*w)*tb_[0], pb_[1]+(0.22*He+0.22*w)*tb_[1]), w, c0='h')
    # $ : un S des chiffres, et deux courts traits de la pointe qui sortent en haut et en bas.
    g = pun('dollar', 0x24, (0.6, 0.6))
    cxd = s_shape(g, topC-0.05*CAP, botC+0.05*CAP, C.cnt(250, 1.1), w, sqc)
    g.seg((cxd+0.06*w, topC-0.05*CAP), (cxd+0.06*w, CAP+0.07*CAP-r_), w)
    g.seg((cxd-0.04*w, botC+0.05*CAP), (cxd-0.04*w, -0.07*CAP+r_), w)
    # guillemets : deux chevrons ; chaque chevron = deux traits de la pointe qui finissent au même centre.
    dep = 100+0.45*w; ym = X*0.5                          # chevrons à 45° : deux bras parallèles restent séparés

    def guillemet(g, x_apex, x_open):
        chevron(g, x_apex, x_open, ym, dep)
    step = 2.19*w+42
    g = pun('guillemotleft', 0xAB, (0.5, 0.5)); guillemet(g, r_, r_+dep); guillemet(g, r_+step, r_+step+dep)
    g = pun('guillemotright', 0xBB, (0.5, 0.5)); guillemet(g, r_+dep, r_); guillemet(g, r_+step+dep, r_+step)
    # flèches : le fût et deux traits de tête finissent au même centre, la pointe (coin du stylo).
    La = 640+0.3*w; ta = 0.36*CAP*0.62; aa = math.radians(42)

    def fleche(g, x0_, y0_, dx_, dy_):
        tip = (x0_+dx_*(La-w), y0_+dy_*(La-w)); g.seg((x0_, y0_), tip, w)
        for s_ in (1, -1):
            c_, s2 = math.cos(aa), s_*math.sin(aa)
            ux, uy = -(dx_*c_-dy_*s2), -(dx_*s2+dy_*c_)
            g.seg(tip, (tip[0]+ta*ux, tip[1]+ta*uy), w)
    g = pun('arrowright', 0x2192, (0.6, 0.6)); fleche(g, r_, axe, 1, 0)
    g = pun('arrowleft', 0x2190, (0.6, 0.6)); fleche(g, La-r_, axe, -1, 0)
    xva = ta*math.sin(aa)+r_; ya0 = axe-(La-w)/2
    g = pun('arrowup', 0x2191, (0.6, 0.6)); fleche(g, xva, ya0, 0, 1)
    g = pun('arrowdown', 0x2193, (0.6, 0.6)); fleche(g, xva, ya0+La-w, 0, -1)
    # ✓ ✗ : la coche, deux traits qui finissent au même centre (la pointe en bas) ; la croix, deux traits qui se croisent.
    Wck = 0.78*CAP+0.6*w
    g = pun('checkmark', 0x2713, (0.6, 0.6))
    pck = (0.36*Wck, 0.06*CAP+r_)
    g.seg((r_, 0.46*CAP), pck, w); g.seg(pck, (Wck-r_, CAP-r_), w)
    # ✗ : la croix de vérification, de la taille de la coche. Un trait droit et un trait en arc tendu (le geste d'une
    #     croix tracée vite, dessiné une fois, pas une irrégularité) : elle ne se lit ni X (deux droites, toute la
    #     capitale) ni × (petit, sur l'axe).
    hbx = 0.84*CAP; Wbx = 0.70*CAP+0.3*w; ybx = 0.06*CAP
    g = pun('ballotx', 0x2717, (0.6, 0.6))
    g.seg((r_+0.06*Wbx, ybx+hbx-r_), (Wbx-r_, ybx+r_), w)
    p0x, p1x = (Wbx-r_, ybx+hbx-r_), (r_, ybx+r_)
    ch_ = sub(p1x, p0x); Lx_ = math.hypot(*ch_); nx_ = (-ch_[1]/Lx_, ch_[0]/Lx_)           # normale à la corde
    fl_ = 0.06*Lx_                                                                         # flèche de l'arc
    R_ = (Lx_*Lx_/4+fl_*fl_)/(2*fl_); cxx = add(mul(add(p0x, p1x), 0.5), mul(nx_, fl_-R_))
    a0x = math.degrees(math.atan2(p0x[1]-cxx[1], p0x[0]-cxx[0])); a1x = math.degrees(math.atan2(p1x[1]-cxx[1], p1x[0]-cxx[0]))
    dax = (a1x-a0x+180.0) % 360.0-180.0                                                    # le petit arc
    g.stroke(g.sk().arc(cxx[0], cxx[1], R_, R_, a0x, a0x+dax, KC), w)
    g = pun('space', [0x20, 0xA0], None); g.width = 220+0.2*w
    g = pun('uni202F', 0x202F, None); g.width = 110+0.1*w          # espace fine insécable (« … ? »)

    # ======================================================================== ACCENTS
    # Des traits courts de la même pointe (bouts ronds) ; le tréma, deux empreintes.
    wa = w

    def marks(sfx, base_y, scale, ok):
        """Les accents, donnés par le chemin du CENTRE de la pointe : la longueur du trait ne dépend pas de la graisse,
        c'est la boîte de l'accent qui grandit avec le trait (sinon, en gras, un aigu redevient un point)."""
        y0 = base_y+40+0.25*w                                  # bas de l'encre de l'accent
        La = (150+0.10*w)*scale; aa_ = math.radians(52)       # aigu et grave : longueur du trait, pente
        dx_, dy_ = La*math.cos(aa_), La*math.sin(aa_)
        g = G('acute'+sfx, 0xB4 if ok else None, 'mark'); g.seg((r_, y0+r_), (r_+dx_, y0+r_+dy_), wa)
        g = G('grave'+sfx, 0x60 if ok else None, 'mark'); g.seg((r_+dx_, y0+r_), (r_, y0+r_+dy_), wa)
        hx_, hy_ = (120+0.20*w)*scale, (92+0.06*w)*scale     # circonflexe : demi-largeur et hauteur, de centre à centre
        g = G('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=r_+hx_)
        pcf = (r_+hx_, y0+r_+hy_); g.seg((r_, y0+r_), pcf, wa); g.seg(pcf, (r_+2*hx_, y0+r_), wa)
        gap = w+44+0.30*w
        g = G('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=(w+gap)/2)
        empreinte(g, r_, y0+r_); empreinte(g, r_+gap, y0+r_)
    marks('', X, 1.0, True); marks('.case', CAP, 0.78, False)
    # cédille : petite descente oblique puis boucle — un seul geste, le haut caché dans la lettre ; ses rayons grandissent
    # avec le trait (le crochet reste un crochet en gras).
    rc = 26+0.62*w; a0 = math.radians(20)
    Pt_y = -20-0.30*w; L = (8-Pt_y)/math.cos(a0)
    Ptc = (L*math.sin(a0), Pt_y)
    g = G('cedilla', 0xB8, 'mark', ax=0.0)
    g.stroke(g.sk().move(0, 8).line(*Ptc).arc(Ptc[0]-rc*math.cos(a0), Ptc[1]-rc*math.sin(a0), rc, rc, 20, -150), wa)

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
