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
        st = g.stroke(g.sk().move(cx+rx, y_bb).line(cx+rx, cy).arc(cx, cy, rx, ry, 0, 360+a_t, sq), w, c0='h')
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
    global WAIST_Y; WAIST_Y = spring                  # GESTE : le fût est le plus fin à la naissance de l'arche

    # GESTE : l'arche naît du fût à la largeur que le fût a à cette hauteur, puis se referme à w en 50 degrés.
    # Les fûts (jambes) s'arrêtent à la naissance de l'arche (spring + concavité cachée dessous) : pas de marche.
    ccw = GESTE_CC*w
    def arch(g, xa, xb, H):
        ws = w*GESTE_MID
        law = lambda a: w*(GESTE_MID + (1-GESTE_MID)*abs(math.sin(math.radians(a)))**GESTE_EXP)
        dl = 0.4*w                                           # l'arche prolonge le fût sous la naissance : la coupe reste cachée dans le fût
        sk = g.sk().move(xa, spring-dl, ws).line(xa, spring, ws).arc((xa+xb)/2, spring, (xb-xa)/2, top-spring, 180, 0, sq, wf=law).line(xb, spring-dl, ws)
        return g.stroke(sk, w)
    g = G('n', 0x6E, sb=('S', 0.92)); g.stem(x0, 0, spring, base=0, H=X, top_flat=True); arch(g, x0, x1, X); g.stem(x1, 0, spring, base=0, H=X, top_flat=True)
    g = G('h', 0x68, sb=('S', 0.92)); g.stem(x0, 0, ASC, base=0, H=ASC); arch(g, x0, x1, ASC); g.stem(x1, 0, spring, base=0, H=ASC, top_flat=True)
    c_m = 0.84*c_n; xm1 = x0+w+c_m; xm2 = xm1+w+c_m
    g = G('m', 0x6D, sb=('S', 0.92)); g.stem(x0, 0, spring, base=0, H=X, top_flat=True); arch(g, x0, xm1, X); arch(g, xm1, xm2, X)
    g.stem(xm1, 0, spring, base=0, H=X, top_flat=True); g.stem(xm2, 0, spring, base=0, H=X, top_flat=True)
    c_u = 0.96*c_n; xu1 = x0+w+c_u
    g = G('u', 0x75, sb=(0.92, 'S'))
    wsu = w*GESTE_MID
    law_u = lambda a: w*(GESTE_MID + (1-GESTE_MID)*abs(math.sin(math.radians(a)))**GESTE_EXP)
    g.stem(x0, spring_u, X, wy=spring_u, bot_flat=True)
    g.stroke(g.sk().move(x0, spring_u+0.4*w, wsu).line(x0, spring_u, wsu).arc((x0+xu1)/2, spring_u, (xu1-x0)/2, spring_u-bot, 180, 360, sq, wf=law_u).line(xu1, spring_u+0.4*w, wsu), w)
    g.stem(xu1, spring_u, X, wy=spring_u, bot_flat=True)
    rxr = 0.90*rxn
    wsr = w*GESTE_MID
    g = G('r', 0x72, sb=('S', 0.3)); g.stem(x0, 0, X, base=0, H=X)
    g.stroke(g.sk().move(x0, spring-0.4*w, wsr).line(x0, spring, wsr).arc(x0+rxr, spring, rxr, top-spring, 180, 42, sq, wf=lambda a: w*(GESTE_MID+(1-GESTE_MID)*abs(math.sin(math.radians(a)))**GESTE_EXP)), w)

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
        g.ring(cxb, cy, rxb, ry, w, sq); g.stem(xs, y0_, y1_)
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
        g = G('a', 0x61, sb=(0.8, 'S'), ax=xs/2+w/4)
        g.ring(xs-rx_b, (ybt+bot)/2, rx_b, (ybt-bot)/2, w, sq)
        x_end = 0.9*w; a_end = 150-14*fw                       # l'épaule s'enroule un peu moins en gras
        rx_s = (xs-x_end)/(1-math.cos(math.radians(a_end))); ry_s = 0.9*rx_s
        st = g.stroke(g.sk().move(xs, 0).line(xs, top-ry_s).arc(xs-rx_s, top-ry_s, rx_s, ry_s, 0, a_end, sq), w, c0='h')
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

    # --- ß (eszett) : le fût du l jusqu'à l'ascendante ; une boucle haute refermée sur le fût (à la manière du 3) ;
    # une panse basse, dont le haut est le bas de la boucle, et la barre de base qui rejoint le fût.
    yb_ = 0.5*X                                                     # hauteur du col (entre les deux boucles)
    rxu_ = 0.30*X; ryu_ = (X-w/2-yb_)/2; cxu_ = w/2+rxu_; cyu_ = yb_+ryu_      # la ligne du trait tombe sur les repères
    rxl_ = 0.36*X; ryl_ = (yb_-w/2)/2;   cxl_ = cxu_;   cyl_ = w/2+ryl_
    g = G('germandbls', 0xDF, sb=('S', 'S'))
    g.stem(w/2, 0, ASC)
    # boucle haute OUVERTE côté fût (elle part à 150°, pas du fût) : le ß ne se lit pas comme un b
    g.stroke(g.sk().move(cxu_-rxu_, cyu_).arc(cxu_, cyu_, rxu_, ryu_, 180, 90, sq).arc(cxu_, cyu_, rxu_, ryu_, 90, 0, sq).arc(cxu_, cyu_, rxu_, ryu_, 0, -60, sq), w)
    # panse basse : la barre du col part du fût à mi-hauteur, puis la panse, puis la barre de base rejoint le fût
    g.stroke(g.sk().move(w/2, yb_).line(cxl_, yb_).arc(cxl_, cyl_, rxl_, ryl_, 90, -90, sq).line(w/2, w/2), w, c1='h')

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
        g = G('l', 0x6C); g.stem(w/2, 0, ASC)

    # --- k : fût ; le bras part du fût ; la jambe part du bras (son bout est caché dans le bras).
    def k_like(g, ww, htop, Wk, y_low, y_leg, stem_top):
        st = g.stem(ww/2, 0, stem_top, ww)
        B_ = g.f((ww/2, y_low)); T_ = g.f((Wk, htop))
        arm = g.diag((ww/2, y_low), 'c', (Wk, htop), 'c', ww, cb=(B_, left(unit(sub(T_, B_)))), hide='0')
        J = (arm.xat(y_leg), y_leg)
        g.diag((Wk+0.1*ww, 0), 'r', F(J), 'c', ww, ct=arm.cline, hide='1')
    g = G('k', 0x6B, sb=('S', 'D')); k_like(g, w, X, 255+1.1*w, 0.42*X, 0.47*X, ASC)

    # --- v w x y z : diagonales. Deux diagonales qui se rejoignent partagent le même bout (sommet plat d'un trait).
    Wv = 300+1.10*w
    g = G('v', 0x76, sb=('D', 'D'), ax=Wv/2)
    g.zig([(0, X), (Wv/2, 0), (Wv, X)], w)
    Ww = 2*(262+0.82*w)-1.0*w
    g = G('w', 0x77, sb=('D', 'D'), ax=Ww/2)
    a1 = Ww*0.30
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
    g.bar(0.03*Wz, 0.97*Wz, X-w/2); g.bar(0, Wz, w/2)
    g.diag((0, 0), 'l', (0.97*Wz, X), 'r', w)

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
    g.bar(W/2, arm(220), CAP-W/2, W); g.bar(W/2, arm(195), bar_uc, W); g.bar(W/2, arm(240), W/2, W)
    g = G('F', 0x46, 'uc', ('S', 0.36)); g.stem(W/2, 0, CAP, W)
    g.bar(W/2, arm(220), CAP-W/2, W); g.bar(W/2, arm(195), bar_uc-0.3*W, W)
    g = G('L', 0x4C, 'uc', ('S', 0.2)); g.stem(W/2, 0, CAP, W); g.bar(W/2, arm(205), W/2, W)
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
    bar_g = bar_uc-8                                       # la barre du G descend de 8 u : la contre-forme du bas garde 20 u
    st = g.stroke(g.sk().arc(cx, cyC, rx, ryC, 40, 360, sqc).line(cx+rx, bar_g+W/2), W, c1='h')
    inner = st.ends[1][1]
    g.seg((cx, bar_g), (cx+rx, bar_g), W, 'v', ((inner[0]+OVH, inner[1]), vd), hide='1')
    # Q : le O + une queue qui traverse la panse.
    g = G('Q', 0x51, 'uc', ('R', 'R'), ax=cxO); g.ring(cxO, cyC, rxO, ryC, W, sqc)
    a = math.radians(-58)
    g.seg((cxO+0.88*rxO*math.cos(a), cyC+0.88*ryC*math.sin(a)), (cxO+rxO*1.02, DSC), W, 'perp', ('h', DSC), hide='0')

    # --- D P R B : fût + panse d'un geste (barre, demi-ovale, barre). Les bouts entrent dans le fût.
    def bowl(g, stem, y_top, y_bot, c_in, kR, end_at_waist=False):
        ryb = (y_top-y_bot)/2; cyb = (y_top+y_bot)/2
        R = kR*c_in+W/2
        xc = W+c_in+W/2-R
        sk = g.sk().moveF((stem.xat(y_top, 'e')-0.5, y_top)).line(xc, y_top).arc(xc, cyb, R, ryb, 90, -90, sqc)
        if end_at_waist:
            return g.stroke(sk, W, c0='v', hide='01'), xc, R
        xe_ = min(stem.xat(y_bot-W/2, 'e'), stem.xat(y_bot+W/2, 'e')) - 1.0   # le bord le plus étroit de la barre (les deux coins)
        sk.lineF((xe_, y_bot))
        return g.stroke(sk, W, c0='v', c1='v', hide='01'), xc, R
    g = G('D', 0x44, 'uc', ('S', 'R')); st = g.stem(W/2, 0, CAP, W)
    bowl(g, st, CAP-W/2, W/2, C.cnt(470, 1.1, True), 0.62)
    ybP = 0.40*CAP
    c_P = C.cnt(290, 0.77, True)+0.2*C.dW
    g = G('P', 0x50, 'uc', ('S', 0.85)); st = g.stem(W/2, 0, CAP, W)
    bowl(g, st, CAP-W/2, ybP+W/2, c_P, 0.56)
    # R : le P + une jambe ; le haut de la jambe est caché dans la barre basse de la panse.
    WR = W+c_P+W+0.25*W+25
    g = G('R', 0x52, 'uc', ('S', 'D')); st = g.stem(W/2, 0, CAP, W)
    _, xcP, RP = bowl(g, st, CAP-W/2, ybP+W/2, c_P, 0.56)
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
    bowl(g, st, ymB, W/2, C.cnt(290, 0.77, True)+0.25*C.dW, 0.56)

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
    # jambages légèrement écartés (inscriptions romaines) : le pied de chaque fût sort de 12 u vers l'extérieur ;
    # le pied reste sur la ligne de base, le sommet sur la capitale. Diagonales partant du bord intérieur des fûts.
    SPL = 12.0
    s1 = g.seg(F((W/2-SPL, 0)), F((W/2, CAP)), W, 'h', 'h')
    s2 = g.seg(F((WM-W/2+SPL, 0)), F((WM-W/2, CAP)), W, 'h', 'h')
    g.zig([TR(s1), (WM/2, 0), TL(s2)], W)
    WN = 2*W+C.cnt(420, 1.1, True)
    g = G('N', 0x4E, 'uc')
    s1 = g.stem(W/2, 0, CAP, W); s2 = g.stem(WN-W/2, 0, CAP, W)
    g.diag(BR(s2), 'c', TL(s1), 'c', W)
    WX = 0.66*CAP+0.8*W
    g = G('X', 0x58, 'uc', ('D', 'D'), ax=WX/2)
    g.diag((0, 0), 'l', (WX, CAP), 'r', W); g.diag((WX, 0), 'r', (0, CAP), 'l', W)
    # Y : chaque bras est défini par son bord EXTÉRIEUR, qui tombe pile sur le bord du fût ;
    #     chaque bras est coupé le long du bord extérieur de l'autre : rien ne dépasse à la jonction.
    WY = 1.00*WA; yv = 0.44*CAP
    g = G('Y', 0x59, 'uc', ('D', 'D'), ax=WY/2)
    st = g.stem(WY/2, 0, yv+W*0.4, W, hide='1')
    jl, jr = (st.xat(yv, 'w'), yv), (st.xat(yv, 'e'), yv)
    tl, tr = g.f((0, CAP)), g.f((WY, CAP))
    # le coin extérieur du bras tombe sur la capitale (sans cela, la pente de son bord le fait dépasser de quelques unités)
    _nl = mul(left(unit(sub(jl, tl))), W/2); _nr = mul(left(unit(sub(tr, jr))), W/2)
    tl2 = (tl[0], tl[1]-_nl[1]); tr2 = (tr[0], tr[1]-_nr[1])
    g.band(F(tl2), F(jl), W, 'L', ('h', CAP), (jr, sub(tr, jr)))
    g.band(F(jr), F(tr2), W, 'L', (jl, sub(tl, jl)), ('h', CAP))
    WZ = 0.57*CAP+0.7*W
    g = G('Z', 0x5A, 'uc', (0.45, 0.45))
    g.bar(0.03*WZ, 0.97*WZ, CAP-W/2, W); g.bar(0, WZ, W/2, W)
    g.diag((0, 0), 'l', (0.97*WZ, CAP), 'r', W)
    g = G('K', 0x4B, 'uc', ('S', 'D')); k_like(g, W, CAP, 0.55*CAP+0.9*W, 0.30*CAP, 0.50*CAP, CAP)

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
    g.diag((x1-165-0.3*W, 0.68*CAP), 'l', TR(st), 'r', W, cb='perp')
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
    st = g.stroke(g.sk().arc(cx2, cy2, rx2, ry2, 158, th, sqc).line(*foot), W, c1=('h', W-OVH), hide='1')
    west = (st.R[-1][1], sub(st.R[-1][2], st.R[-1][1]))
    g.seg((0, W/2), (W2, W/2), W, west, 'v')

    # 3 : deux panses ; celle du haut finit cachée dans la barre de taille de celle du bas.
    W3 = 0.46*CAP+1.1*W
    tot = (CAP+2*ovc-W)/2
    ryl, ryu = 0.54*tot, 0.46*tot
    rxl = (W3-W)/2; rxu = 0.88*rxl
    cxl = W3/2+0.03*W3; y_w = botC+2*ryl
    g = fig('three', 0x33, (0.5, 'R'))
    g.stroke(g.sk().arc(cxl, y_w+ryu, rxu, ryu, 152, -90, sqc), W, hide='1')
    g.stroke(g.sk().move(cxl-0.30*rxl, y_w).line(cxl, y_w).arc(cxl, y_w-ryl, rxl, ryl, 90, -152, sqc), W, c0='v')

    # 4 : fût, diagonale, barre — les coins de la diagonale tombent sur ceux du fût et de la barre.
    W4 = 0.55*CAP+1.15*W; xs4 = 0.74*W4; yb4 = 0.30*CAP-0.1*C.dW+W/2
    g = fig('four', 0x34, (0.2, 0.5))
    if var('4') == 'ouvert':                                  # "variantes": {"4": "ouvert"} : la diagonale monte seule, le fût s'arrête plus bas
        st = g.stem(xs4, 0, yb4+0.36*CAP, W)
        dg = g.diag((0, yb4-W/2), 'l', (xs4-W/2-0.07*CAP, CAP), 'r', W)
    else:
        st = g.stem(xs4, 0, CAP, W)
        dg = g.diag((0, yb4-W/2), 'l', TR(st), 'r', W)
    g.seg((0, yb4), (W4, yb4), W, dg.side('w'), 'v')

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
    g.bar(xs5, 0.90*W5, CAP-W/2, W)
    g.stroke(g.sk().moveF((min(st.xat(y_bt-W/2, 'e'), st.xat(y_bt+W/2, 'e'))-1.0, y_bt)).line(cx5, y_bt).arc(cx5, cy5, rx5, ry5, 90, -150, sqc), W, c0='v', hide='0')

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
    g.bar(0, W7, CAP-W/2, W); g.diag((0.2*W7, 0), 'l', (W7, CAP), 'r', W)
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
    rq = (Wq-w)/2; ryq = 0.24*CAP-0.25*C.dw; r2 = 0.5*w+26
    xsq = Wq/2-0.15*rq; cq = (xsq+r2, CAP+ovc-w/2-ryq)
    g = pun('question', 0x3F, (0.6, 0.6))
    g.stroke(g.sk().arc(cq[0], cq[1], rq, ryq, 155, -90, sq).arc(cq[0], cq[1]-ryq-r2, r2, r2, 90, 180).line(xsq, 1.5*dd), w, c1='h')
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
        # aigu : un parallélogramme net, épaisseur perpendiculaire = wa, un seul morceau (pas de bout en biais)
        Lg = math.hypot(dxa, ha); thh = wa*Lg/ha
        g = G('acute'+sfx, 0xB4 if ok else None, 'mark')
        g.poly([(0, y0), (thh, y0), (dxa+thh, y0+ha), (dxa, y0+ha)])
        g = G('grave'+sfx, 0x60 if ok else None, 'mark'); g.diag((dxa, y0), 'l', (0, y0+ha), 'l', wa)
        Wc = 230+1.7*wa; hc = 0.92*ha
        # circonflexe : un seul V plein, les deux branches jointes à la pointe (un morceau)
        Lc = math.hypot(Wc/2, hc); thc = wa*Lc/hc
        g = G('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=Wc/2)
        g.poly([(0, y0), (Wc/2, y0+hc), (Wc, y0), (Wc-thc, y0), (Wc/2, y0+hc-(Wc/2-thc)*hc/(Wc/2)), (thc, y0)])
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


# ----------------------------------------------------------------------------------------------------------------------
# GESTE « ciseau de tailleur de pierre » (esquisse, cadrage Valmont) : le fût est plus fin au milieu et s'évase aux
# bouts ; les bouts sont coupés net, légèrement concaves ; diagonales à largeur variable, pointes coupées à plat.
# Paramètres : GESTE_MID = largeur au milieu / largeur aux bouts ; GESTE_CC = concavité des coupes (part du trait) ;
# GESTE_EXP = forme de l'évasement (2 = doux, 4 = resserré vers le milieu).
# ----------------------------------------------------------------------------------------------------------------------
import os as _os
GESTE_MID = float(_os.environ.get('GESTE_MID', '0.84'))
GESTE_CC = float(_os.environ.get('GESTE_CC', '0.05'))
GESTE_EXP = float(_os.environ.get('GESTE_EXP', '3.0'))
_seg_ordinaire = Glyph.seg
WAIST_Y = 300.0                                             # taille (absolue) du point le plus fin des fûts ; fixée par les recettes


def _profil(t):
    """Demi-largeur relative au point t (0 bas, 1 haut) : 1 aux bouts, GESTE_MID au milieu."""
    return GESTE_MID + (1.0 - GESTE_MID) * abs(2*t - 1) ** GESTE_EXP


def _prof_abs(self, y, wy):
    """Épaisseur relative le long d'un fût : MID à la taille wy (la plus fine), pleine en bas et au-delà de l'x-height."""
    X = self.C.X
    d = (wy-y)/wy if y <= wy else (y-wy)/(X-wy)
    d = min(1.0, max(0.0, d))
    return GESTE_MID + (1.0-GESTE_MID)*d**GESTE_EXP


def _stem_geste(self, x, y0, y1, w=None, at='c', hide='', base=None, H=None, top_flat=False, bot_flat=False, wy=None):
    """Fût évasé : largeur = w * profil(t), t = (y - base) / H (le profil se lit sur toute la hauteur du fût, base 0)."""
    w = self.C.w if w is None else w
    off = {'c': 0, 'l': 1, 'r': -1}[at]*(w/2)
    xc = x + off
    base = y0 if base is None else base; H = (y1-y0) if H is None else H
    wy = WAIST_Y if wy is None else wy
    prof = lambda y: _prof_abs(self, y, wy)
    he = w/2; cc = GESTE_CC*w; N = 12
    cb = 0.0 if bot_flat else cc; ct = 0.0 if top_flat else cc
    pts = []
    hb = he*prof(y0); ht = he*prof(y1)                         # demi-largeur aux bouts (le fût y a sa largeur locale)
    for k in range(5):                                       # coupe du bas, gauche -> droite, légèrement rentrante
        s = k/4; pts.append((xc-hb+2*hb*s, y0+cb*(1-(2*s-1)**2)))
    for k in range(1, N+1):                                  # flanc droit, montant
        y = y0+(y1-y0)*k/N; pts.append((xc+he*prof(y), y))
    for k in range(4, -1, -1):                               # coupe du haut, droite -> gauche
        s = k/4; pts.append((xc-ht+2*ht*s, y1-ct*(1-(2*s-1)**2)))
    for k in range(N-1, 0, -1):                              # flanc gauche, descendant
        y = y0+(y1-y0)*k/N; pts.append((xc-he*prof(y), y))
    full = self.poly(pts)                                    # le trait dessiné (contour complet)
    f_ = self.f((x, y0)); g_ = self.f((x, y1))
    def xat(y, which='c', _xc=xc+0.0, _he=he, prof_=prof):          # compatibilité : les recettes lisent le bord du fût
        h = _he*prof_(y)
        return _xc-h if which == 'w' else (_xc+h if which == 'e' else _xc)
    # repères pour les recettes : coins [BD, HD, HG, BG] (comme Line.corners) et bord lu à une hauteur
    ln = _Poly([self.f((xc+he, y0)), self.f((xc+he, y1)), self.f((xc-he, y1)), self.f((xc-he, y0))])
    ln.xat = xat
    return ln


def _seg_geste(self, p0, p1, w, c0='perp', c1='perp', hide=''):
    a, b = self.f(p0), self.f(p1)
    if abs(a[1]-b[1]) < 1e-9:                                # les barres horizontales restent d'épaisseur constante
        return _seg_ordinaire(self, p0, p1, w, c0, c1, hide)
    ln0 = Line(a, b, w, None, self._cut(c0, a), self._cut(c1, b))   # bouts (coupes) et repère, comme avant
    R0, R1, L1, L0 = ln0.corners
    d = unit(sub(b, a)); n = left(d); N = 8
    right, lft = [], []
    for k in range(1, N):                                    # bords intérieurs : demi-largeur qui suit le profil
        t = k/N; P = add(a, mul(sub(b, a), t)); h = w/2*_profil(t)
        right.append(add(P, mul(n, -h))); lft.append(add(P, mul(n, h)))
    pts = [R0] + right + [R1, L1] + lft[::-1] + [L0]
    full = _Poly(pts)                                        # points déjà dans l'espace final
    self.lines.append(full); self.parts.append(('poly', full.corners, []))
    return ln0                                               # repères (corners, xat) du trait uniforme


Glyph.stem = _stem_geste
Glyph.seg = _seg_geste

_dot_ordinaire = Glyph.dot
def _dot_geste(self, cx, cy, r, k=None):
    """Point : rond (base), carré ou losange (esquisse, GESTE_POINT)."""
    forme = _os.environ.get('GESTE_POINT', 'rond')
    if forme == 'rond': return _dot_ordinaire(self, cx, cy, r, k)
    if forme == 'carre': pts = [(cx-r, cy-r), (cx+r, cy-r), (cx+r, cy+r), (cx-r, cy+r)]
    else: q = 1.18*r; pts = [(cx, cy-q), (cx+q, cy), (cx, cy+q), (cx-q, cy)]
    ln = _Poly([self.f(p) for p in pts]); self.lines.append(ln); self.parts.append(('poly', ln.corners, []))
    return ln
Glyph.dot = _dot_geste


# ---------------------------------------------------------------- coupe CONCAVE des fins de courbes ouvertes (charte, règle 42)
# Les fûts ont une coupe concave (GESTE_CC du trait) ; les fins des courbes ouvertes (c e s r f t y 2 3 5 6 9 C G J S a g j)
# la reçoivent aussi : le point du milieu de la coupe rentre de GESTE_CC × trait dans le trait. Les bouts CACHÉS
# (hide) ne changent pas : ils sont dans l'encre d'un autre trait, et une coupe concave les y exposerait.
from pen import Stroke as _StrokeC, _contour as _contour_c, _rev as _rev_c
def _concave_ctrl(A, B, inward, depth):
    """Points de contrôle (identiques) d'une cubique A->B dont le milieu rentre de `depth` dans le trait."""
    mid = mul(add(A, B), 0.5)
    return add(mid, mul(inward, depth*4.0/3.0))   # milieu de la cubique = mid + inward*depth

def _stroke_concave(self, sk, w=None, c0=None, c1=None, hide=''):
    w = self.C.w if w is None else w
    if sk.closed:
        return _stroke_ord_curve(self, sk, w, c0, c1, hide)
    st = _StrokeC(sk, w, self._cut(c0, sk.segs[0][1]), self._cut(c1, sk.segs[-1][-1]))
    R, L = list(st.R), list(st.L)
    depth = GESTE_CC*w
    def inward_start():
        s0 = sk.segs[0]; return unit(sub(s0[2], s0[1]) if s0[0] == 'L' else sub(s0[2], s0[1]))
    def inward_end():
        sl = sk.segs[-1]; return unit(sub(sl[1], sl[-1]) if sl[0] == 'L' else sub(sl[2], sl[4]))
    head, tail = [], []
    if c0 is None and '0' not in hide:
        A, B = R[0][1], L[0][1]; P_ = _concave_ctrl(A, B, inward_start(), depth)
        tail = [('C', B, P_, P_, A)]
    mid_end = []
    if c1 is None and '1' not in hide:
        A, B = R[-1][-1], L[-1][-1]; P_ = _concave_ctrl(A, B, inward_end(), depth)
        mid_end = [('C', A, P_, P_, B)]
    segs = R + mid_end + [_rev_c(x) for x in reversed(L)] + tail
    st.contours = [_contour_c(segs)]
    st.ends = [(R[0][1], L[0][1]), (R[-1][-1], L[-1][-1])]
    self.curves += st.contours; self.skel += list(sk.segs)
    self.parts.append(('curve', st.contours, [st.ends[int(k)] for k in hide]))
    return st
_stroke_ord_curve = Glyph.stroke
Glyph.stroke = _stroke_concave


# ---------------------------------------------------------------- courbes fermées : O, o, C... (esquisse)
# Une courbe suit la même règle que le fût : le trait est le plus fin sur les flancs (là où il est vertical, comme un
# fût) et plein en haut et en bas (là où il est horizontal). Le O n'a pas de bout : c'est la seule façon de tenir la règle.
_O_LARGE = float(_os.environ.get('GESTE_OLARGE', '1.0'))   # O « à l'ancienne » : plus large, trait inchangé
def _ring_geste(self, cx, cy, rx, ry, w, k):
    if self.name == 'O': rx = rx*_O_LARGE
    # décision (relance) : les rondes fermées gardent un trait CONSTANT (règle 2) ; l'évasement reste sur les fûts et les diagonales
    return self.stroke(self.sk().arc(cx, cy, rx, ry, 0, 360, k).close(), w)
Glyph.ring = _ring_geste


# ---------------------------------------------------------------- largeurs (esquisse de proportions à l'ancienne)
_SX = {}
for _pair in _os.environ.get('GESTE_SX', '').split(','):
    if ':' in _pair:
        _k, _v = _pair.split(':'); _SX[_k.strip()] = float(_v)
_f_ordinaire = Glyph.f
def _f_geste(self, p):
    q = _f_ordinaire(self, p)
    sx = _SX.get(self.name, 1.0)
    if sx != 1.0 and not isinstance(p, F): return (q[0]*sx, q[1])
    return q
Glyph.f = _f_geste


# ---------------------------------------------------------------- signes manquants : flèche → et é (esquisse)
_build_geste_orig = build_glyphs
def build_glyphs(C):
    gl = _build_geste_orig(C)
    X_, CAP_, w_ = C.X, C.CAP, C.w
    W_ = 0.95*CAP_; ym = X_/2; hh = X_/2; sh = 0.80*w_; hd = 0.55*W_
    def _fleche(nom, uni, flip):
        g = C.glyph(nom, uni, 'uc')                          # flèche : fût court + pointe coupée net, même loi
        m = (lambda x, y: (W_-x, y)) if flip == 'h' else (lambda x, y: (x, y))
        pts1 = [(0, ym-sh/2), (hd, ym-sh/2), (hd, ym+sh/2), (0, ym+sh/2)]
        pts2 = [(hd, ym-hh), (W_, ym), (hd, ym+hh)]
        if flip == 'h': pts1 = [m(x, y) for x, y in pts1]; pts2 = [m(x, y) for x, y in pts2]
        g.poly(pts1); g.poly(pts2); gl[nom] = g
        return g
    _fleche('arrowright', 0x2192, None)
    _fleche('arrowleft', 0x2190, 'h')
    # flèches verticales : même dessin, tourné d'un quart de tour (fût vertical, pointe en haut ou en bas)
    for nom, uni, sens in (('arrowup', 0x2191, 1), ('arrowdown', 0x2193, -1)):
        g = C.glyph(nom, uni, 'uc'); H_ = X_; cx_ = CAP_*0.36
        fut = [(cx_-sh/2, 0), (cx_+sh/2, 0), (cx_+sh/2, H_*0.62), (cx_-sh/2, H_*0.62)]
        tete = [(cx_-hh*0.62, H_*0.62), (cx_, H_), (cx_+hh*0.62, H_*0.62)]
        if sens < 0: fut = [(x, H_-y) for x, y in fut]; tete = [(x, H_-y) for x, y in tete]
        g.poly(fut); g.poly(tete); gl[nom] = g
    e = C.glyphs['e']
    ge = C.glyph('eacute', 0xE9, 'lc')                      # é : le e, puis un accent parallélogramme (78 % du fût)
    ge.lines = list(e.lines); ge.curves = list(e.curves); ge.parts = list(e.parts)
    xs = []
    for ln in e.lines: xs += [p[0] for p in ln.corners]
    for c in e.curves:
        xs += [q[0] for q in _pts_of(c)]
    cx = (min(xs)+max(xs))/2; ta = 0.78*w_; dxs = 0.14*CAP_; yt = CAP_; yb = yt-0.20*CAP_
    xa0 = cx-(dxs+ta)/2
    ge.poly([(xa0, yb), (xa0+ta, yb), (xa0+dxs+ta, yt), (xa0+dxs, yt)])
    gl['eacute'] = ge
    # chiffres elzéviriens (onum) : les chiffres à hauteur d'x, les descendants sous la ligne. Esquisse mécanique :
    # chaque chiffre est ramené à la hauteur d'x (et les descendants décalés), son trait n'est pas redessiné.
    def _map(obj, fn):
        if isinstance(obj, tuple) and len(obj) == 2 and all(isinstance(v, (int, float)) for v in obj): return fn(obj)
        if isinstance(obj, tuple): return tuple(_map(v, fn) for v in obj)
        if isinstance(obj, list): return [_map(v, fn) for v in obj]
        return obj
    for d in ('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'):
        src = gl[d] if d in gl else C.glyphs[d]
        # hauteurs réelles (mode d'emploi : guides/10, « une forme à la demande ») :
        #   zero one two : ligne de base -> hauteur d'x ; three four five seven nine : hauteur d'x -> descendante ;
        #   six eight : ligne de base -> ascendante.
        # chaque chiffre est ramené EXACTEMENT sur ses deux repères (son bas et son haut mesurés, débordements compris)
        ASC_, DSC_ = C.ASC, C.P['dsc']
        ys_ = [p_[1] for ln in src.lines for p_ in ln.corners] + [q_[1] for c in src.curves for q_ in _pts_of(c)]
        y0_, y1_ = min(ys_), max(ys_)
        if d in ('three', 'four', 'five', 'seven', 'nine'): t0_, t1_ = DSC_, X_
        elif d in ('six', 'eight'): t0_, t1_ = 0.0, ASC_
        else: t0_, t1_ = 0.0, X_
        fn = (lambda p, y0_=y0_, y1_=y1_, t0_=t0_, t1_=t1_: (p[0], t0_ + (p[1]-y0_)*(t1_-t0_)/(y1_-y0_)))
        go = C.glyph(d+'.onum', None, 'lc')
        go.lines = [_Poly(_map(ln.corners, fn)) for ln in src.lines]
        go.curves = [_map(c, fn) for c in src.curves]
        go.parts = []
        gl[d+'.onum'] = go
    return gl

def _pts_of(obj):
    """Tous les points (x, y) contenus dans une structure de contour (listes et tuples imbriqués)."""
    if isinstance(obj, tuple) and len(obj) == 2 and all(isinstance(v, (int, float)) for v in obj):
        return [obj]
    out = []
    if isinstance(obj, (list, tuple)):
        for v in obj: out += _pts_of(v)
    return out

FONCTIONS = {"onum": [(c, c+".onum") for c in ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")]}
