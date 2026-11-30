"""serif.py — un sérif à fort contraste (pleins et déliés), dessiné avec le même moteur à traits.

Ce qui change par rapport à glyphs.py (linéale à trait constant) :
  * LA PLUME A DEUX LARGEURS : S (plein : traits descendants, côtés des rondes) et H (délié : traits montants,
    horizontales, haut et bas des rondes). Chaque nœud du squelette porte sa largeur ; entre deux nœuds la
    largeur suit une loi unique (pen.width_law). Une lettre = « où est le plein, où est le délié ».
  * EMPATTEMENTS : de simples traits droits, épais comme un délié, posés sur les repères au bout des fûts.
  * GOUTTES : un cercle tangent au bord extérieur du trait, qui avale son extrémité (a c f g j r y 2 3 5 6 9 ?).
  * BECS : petit trait vertical au bout d'un délié DROIT (E F L T Z, base du 2, drapeau du 5 et du 7).
  * PLEIN INTERROMPU : au bout d'un délié COURBE de capitale (C G S €), le trait s'épaissit vers l'intérieur et
    s'arrête net ; le bord extérieur reste l'ovale lui-même, donc le bout est toujours aligné sur la courbe.
  * Les pièces d'ornement (empattements, becs, gouttes) sont marquées : analyse.py compare la CHARPENTE des lettres
    à celle de la police de référence, sans elles.
Le squelette et les proportions restent ceux d'une linéale grotesque : mêmes hauteurs, mêmes largeurs de
lettres, a à deux étages, g simple, R à jambe droite, G à barre, 1 à drapeau.
Graisse : seul S change (H presque pas) ; les contre-formes cèdent un peu, les lettres s'élargissent.
"""
import math
from pen import (F, Sk, Stroke, Line, KC, add, sub, mul, cross, dot, unit, left, dist, line_x, super_arc,
                 oval_contour, width_law, bez)
import glyphs as G0
from glyphs import Glyph, s_geometry, _diag_geom, COMPOSITES, angle_tangente
import variantes
import signes

lerp = lambda a, b, t: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)

# Variantes de lettres : {lettre: {nom: description}}. La PREMIÈRE entrée est la forme par défaut de ces recettes ;
# le style en choisit une autre avec "variantes": {"a": "un-etage"} (python3 aide.py variantes <style>.json).
# Ouvertures que check.py mesure (contrôle CONTRE-FORME). Ici seulement AU MILIEU de la lettre ('m' : le blanc entre deux
# traits superposés — cou du 5, bouche du e, gorge du a) : près des bords, une goutte ou un bec est toujours à quelques
# unités de son propre délié, et ce n'est pas une ouverture qui se ferme (les gouttes ont leur contrôle, GOUTTE).
OUVERTURES = {'a': 'm', 'e': 'm', 's': 'm', 'g': 'm', 'S': 'm', 'G': 'm', 'three': 'm', 'five': 'm', 'six': 'm', 'nine': 'm'}

VARIANTES = {
    'a': {'deux-etages': "fût et épaule à goutte, petite panse en bas (plein à gauche)",
          'un-etage': "la panse et le fût du d, arrêté à la hauteur d'x : empattement au pied, tête nue comme le q"},
    'g': {'simple': "la panse du d et un fût qui finit sous la ligne par un crochet en délié, goutte au bout",
          'deux-etages': "un œil à deux pleins, une oreille en délié à goutte, un lien en délié et une cuvette ouverte à gauche : plein à droite, goutte au bout"},
    'y': {'queue-droite': "le délié file tout droit sous la ligne et finit en goutte",
          'queue-courbe': "le délié tourne à gauche sous la ligne : le crochet du j, sa goutte au bout"},
    '0': {'plein': "un ovale à deux pleins", 'barre': "l'ovale traversé par un délié oblique, caché dans l'anneau à ses deux bouts",
          'pointe': "l'ovale avec le point de la police au centre"},
    '7': {'simple': "une barre en délié et une diagonale", 'barre': "la diagonale porte une courte barre en délié à mi-hauteur"},
    't': {'crochet': "le fût tourne sur la ligne et repart vers la droite", 'droit': "un fût droit coupé net sur la ligne, sans empattement : une croix (avec un empattement, il se lirait f)"},
    'R': {'jambe-droite': "une diagonale droite, de la panse au pied, sur un empattement", 'queue': "la même jambe, sans empattement : elle finit par une queue en délié qui file à droite et se relève"},
    '4': {'ferme': "la diagonale rejoint le haut du fût", 'ouvert': "la diagonale monte seule ; le fût, plus court, ne la touche pas"},
    '1': {'drapeau': "un fût et un drapeau droit, en délié", 'bec': "le drapeau est un bec : un trait courbe, large au fût, fin à la pointe, qui tient au fût par un congé (un élargissement, pas un crochet posé à côté)"},
}


# LE TRAIT D'UNION SUIT CE QU'IL ACCOMPAGNE. Les tirets (- – —) et le moins sont centrés sur l'AXE DES CHIFFRES, le milieu
# de leur hauteur, avec + = × et le milieu de # : seul, entre deux chiffres ou entre deux capitales, un tiret se lit
# centré. Collé à une minuscule (peut-être, Jean-Luc), le trait d'union redescend au milieu des minuscules : hyphen.bdc,
# posé par build.py (APRES, feature calt) — le pendant de CONTEXTUELLES, qui regarde la lettre d'avant.
APRES = [('hyphen', 'a b c d e f g h i j k l m n o p q r s t u v w x y z oe', 'hyphen.bdc')]


class Ctx(G0.Ctx):
    def __init__(self, P, w, slant=0.0):
        super().__init__(P, w, slant)
        self.S, self.SC = self.w, self.W
        self.H = P.get('hair0', 11.0)+P.get('hair_k', 0.055)*self.S
        self.HC = self.H*P.get('hair_cap', 1.06)
        self.dS = self.S-P.get('w_ref', 88.0)
        self.sl = P.get('serif0', 30.0)+P.get('serif_k', 0.18)*self.S        # débord d'un empattement
        self.slc = self.sl*1.18
        self.st, self.stc = self.H, self.HC                                  # épaisseur d'un empattement
        self.br = P.get('ball0', 14.0)+P.get('ball_k', 0.40)*self.S          # rayon d'une goutte
        self.p = P.get('stress', 2.0)
        self.k = P.get('roundness', KC)
        self.kc = P.get('roundness_uc', self.k)
        self.serif_out = {'lc': self.sl, 'uc': self.slc, 'fig': self.slc}

    def cnt(self, c0, k=0.45, cap=False):
        return c0-k*self.dS*(self.P.get('cap_ratio', 1.08) if cap else 1.0)

    def glyph(self, name, uni=None, case='lc', sb=('S', 'S'), ax=None, lref=None):
        g = SGlyph(self, name, uni, case, sb, ax, lref)
        self.glyphs[name] = g
        return g


class SGlyph(Glyph):
    cap = property(lambda self: self.case in ('uc', 'fig'))

    def _orn(self, part):
        """Marque une pièce comme ORNEMENT (empattement, bec, goutte) : analyse.py compare la structure sans eux."""
        self.__dict__.setdefault('orn', []).append(id(part)); self.__dict__.setdefault('_keep', []).append(part)
        return part

    # ---------------------------------------------------------------- empattements
    # INTAILLE — signature 1 : l'empattement est un COIN DE BURIN, raccordé par un CONGÉ (version 2).
    # Plein contre son trait, il s'amincit jusqu'au délié au bout (une coupe verticale de la hauteur du délié). Son flanc
    # est une courbe creuse tangente aux deux : elle quitte le bout à l'horizontale (le dessus de l'empattement) et arrive
    # TANGENTE AU BORD DE SON TRAIT — fût droit ou diagonale, du côté ouvert comme du côté où la diagonale surplombe
    # (règles 38-39 : l'empattement part du trait qu'il termine, et le raccord est une courbe). Version 1 : un flanc qui
    # partait du bout en biais (un « coin » plat) et, sous une diagonale en surplomb, un petit bloc à arrivée verticale,
    # posé à côté du trait (« il ne rejoint pas le trait original, il est détaché » — pied droit du A).
    # Hauteur contre le trait : t + COIN_H × trait + COIN_HD × fût de la police. Sur un plein, la même qu'en version 1
    # (t + 0,7 fût) ; sur un DÉLIÉ, le pied s'évase quand même, avec de la verticalité et un peu d'épaisseur, sans gonfler
    # le coin (règle 39 ; version 1 : un fil plat sur les déliés du A, du M, du N, du U).
    # Le coin dépasse le débord de la base d'une longueur CONSTANTE (COIN_L × serif0) : un facteur faisait grandir le blanc
    # entre deux fûts avec la graisse (alerte APPROCHE). Cotes linéaires du trait, même nombre de points partout.
    COIN_L, COIN_H, COIN_HD, COIN_T1, COIN_T2, COIN_N = 0.45, 0.35, 0.35, 0.45, 0.60, 14

    def serif(self, x0, x1, y, sides='lr', up=True, L=None, t=None, Ll=None, Lr=None, edges=None, wfut=None):
        """Empattement en coin d'un fût dont les bords sont x0..x1 (ou edges = (bord gauche, bord droit) : y -> x),
        posé sur le repère y (up : au-dessus du repère). wfut : épaisseur du fût en travers (défaut x1-x0)."""
        C = self.C
        L = (C.slc if self.cap else C.sl) if L is None else L
        t = (C.stc if self.cap else C.st) if t is None else t
        w = (x1-x0) if wfut is None else wfut
        Sf = C.SC if self.cap else C.S                                     # le fût de la police (pas celui de ce trait)
        fl, fr = edges if edges else ((lambda yy: x0), (lambda yy: x1))
        sg = 1 if up else -1; h = t+self.COIN_H*w+self.COIN_HD*Sf; ext = 0.25*w
        for side in 'lr':
            if side not in sides: continue
            edge, dx = (fl, -1) if side == 'l' else (fr, 1)
            xs = edge(y)
            Ls = L if (Ll if side == 'l' else Lr) is None else (Ll if side == 'l' else Lr)
            xt = xs+dx*(Ls+self.COIN_L*C.P.get('serif0', 30.0))
            P2 = (xt, y+sg*t); P3 = (edge(y+sg*h), y+sg*h); K = (edge(y+sg*t), y+sg*t)   # K : l'angle trait / dessus
            c1 = add(P2, mul(sub(K, P2), self.COIN_T1))                   # départ à l'horizontale (vers l'angle)
            c2 = add(P3, mul(sub(K, P3), self.COIN_T2))                   # arrivée le long du bord du trait : tangente
            flanc = [bez((P2, c1, c2, P3), i/self.COIN_N) for i in range(self.COIN_N+1)]
            pts = [(xs-dx*ext, y), (xt, y)]+flanc+[(P3[0]-dx*ext, P3[1])]      # l'intérieur est caché dans le trait
            a = sum(pts[i][0]*pts[(i+1) % len(pts)][1]-pts[(i+1) % len(pts)][0]*pts[i][1] for i in range(len(pts)))
            if a < 0: pts = pts[::-1]                                            # Glyph.poly : sens anti-horaire
            self._orn(self.poly(pts))

    def vstem(self, x, y0, y1, w, foot='', head='', L=None):
        """Fût (bord gauche en x) et ses empattements : foot / head = '', 'l', 'r' ou 'lr'."""
        st = self.stem(x, y0, y1, w, at='l')
        if foot: self.serif(x, x+w, y0, foot, True, L)
        if head: self.serif(x, x+w, y1, head, False, L)
        return st

    def dserif(self, ln, end, sides='lr', L=None):
        """Empattement au bout d'une diagonale (bout coupé à l'horizontale sur un repère)."""
        pts = (ln.corners[0], ln.corners[3]) if end == 0 else (ln.corners[1], ln.corners[2])
        other = ln.b if end == 0 else ln.a
        x0, x1 = sorted(q[0] for q in pts); y = pts[0][1]
        wf = (x1-x0)*abs(ln.d[1])                       # épaisseur du trait en travers (la coupe est horizontale)
        return self.serif(x0, x1, y, sides, up=(y < other[1]), L=L,
                          edges=(lambda yy: ln.xat(yy, 'w'), lambda yy: ln.xat(yy, 'e')), wfut=wf)

    def abeak(self, x, y, dirn, length, side='r', t=None, mid=False):
        """Bec au bout d'un délié horizontal : son bord extérieur est en x ; il part du bord extérieur du délié (y) et va
        vers l'intérieur de la lettre (dirn = -1 descend, +1 monte). mid : bec centré sur la barre (bras du milieu du E).
        INTAILLE — le bec est aussi un COIN DE BURIN (prolongement de la signature 1 aux barres, et par elles au 2, 5, 7) :
        bord extérieur droit, plein contre la barre (délié du bec + 0,30 fût), flanc intérieur en CONGÉ (tangent au bout
        du bec et à la barre), bout arrêté au délié du bec. Bec du milieu : deux coins, plein au centre."""
        C = self.C
        t = (C.HC+0.06*C.SC if self.cap else C.H+0.05*C.S) if t is None else t
        tb = C.HC if self.cap else C.H                                     # épaisseur de la barre (un délié)
        wb = t+0.30*(C.SC if self.cap else C.S)
        s = -1 if side == 'r' else 1                                       # côté intérieur de la lettre
        def coin(y_ext, d, lg):
            y_tip, y_b = y_ext+d*lg, y_ext+d*tb
            Pt, Pb, K = (x+s*t, y_tip), (x+s*wb, y_b), (x+s*t, y_b)
            # version 2 : un CONGÉ, comme le coin — il part du bout parallèle au bord extérieur et arrive tangent à la
            # barre (règles 38, 40 : le bec tient à sa barre par une courbe tangente aux deux)
            c1, c2 = add(Pt, mul(sub(K, Pt), 0.45)), add(Pb, mul(sub(K, Pb), 0.60))
            pts = [(x, y_ext), (x, y_tip)]+[bez((Pt, c1, c2, Pb), i/10) for i in range(11)]+[(x+s*wb, y_ext)]
            a = sum(pts[i][0]*pts[(i+1) % len(pts)][1]-pts[(i+1) % len(pts)][0]*pts[i][1] for i in range(len(pts)))
            if a < 0: pts = pts[::-1]
            self._orn(self.poly(pts))
        if mid:
            yc = y+dirn*length/2
            for d in (1, -1): coin(yc-d*tb/2, d, length/2+tb/2)
        else:
            coin(y, dirn, length)

    def conge(self, Cn, d1, d2, r=None, n=10):
        """INTAILLE v2 — règle 38 : un CONGÉ dans l'angle intérieur Cn où se rencontrent deux bords (d1, d2 : leurs
        directions en partant de l'angle). Une courbe tangente aux deux (Bézier quadratique, sommet de contrôle dans
        l'angle) comble le coin : la lettre plus tendre sans la ramollir (le 5, le 2 — retour de la personne —, et par
        la même fonction le 7, Z, z). Rayon linéaire du trait."""
        C = self.C
        if r is None:
            r = 0.03*(C.CAP if self.cap else C.X)+0.25*(C.SC if self.cap else C.S)
        A, B = add(Cn, mul(unit(d1), r)), add(Cn, mul(unit(d2), r))
        Ci = sub(Cn, mul(unit(add(unit(d1), unit(d2))), 2.0))          # un peu dans l'encre : pas de liseré
        pts = [Ci, A]+[((1-u)**2*A[0]+2*(1-u)*u*Cn[0]+u*u*B[0], (1-u)**2*A[1]+2*(1-u)*u*Cn[1]+u*u*B[1])
                       for u in (i/n for i in range(1, n))]+[B]
        a = sum(pts[i][0]*pts[(i+1) % len(pts)][1]-pts[(i+1) % len(pts)][0]*pts[i][1] for i in range(len(pts)))
        self.poly(pts if a > 0 else pts[::-1])

    def ball(self, st, end, outer, r=None):
        """Goutte : cercle TANGENT au bord extérieur du trait, là où il finit (outer = 'R' / 'L' dans le sens du tracé).
        Le centre se place sur la perpendiculaire au BORD lui-même — pas sur la coupe du bout du trait : au bout d'un
        arc d'ovale, la coupe n'est pas d'équerre avec le bord (jusqu'à 15°), et la goutte faisait alors un petit
        angle avec la courbe, comme posée à côté. Ainsi le bord de la courbe devient le bord de la goutte, sans cassure."""
        R_, L_ = st.ends[end]; Po, Pi = (R_, L_) if outer == 'R' else (L_, R_)
        r = self.C.br if r is None else r
        seg = (st.R if outer == 'R' else st.L)[-1 if end == 1 else 0]
        if seg[0] == 'L': T = unit(sub(seg[2], seg[1]))
        else:
            a, b = (seg[3], seg[4]) if end == 1 else (seg[1], seg[2])
            if dist(a, b) < 1e-6: a, b = (seg[2], seg[4]) if end == 1 else (seg[1], seg[3])
            T = unit(sub(b, a))
        n = (-T[1], T[0])
        if dot(n, sub(Pi, Po)) < 0: n = (T[1], -T[0])
        c = add(Po, mul(n, r))
        cc = oval_contour(c, r, KC); self.curves.append(cc); self.parts.append(('curve', [cc], []))
        self._orn(cc)
        if not hasattr(self, 'balls'): self.balls = []
        self.balls.append(dict(Po=Po, Pi=Pi, T=T, c=c, r=r))    # pour le contrôle GOUTTE (check.py)
        return c

    # ---------------------------------------------------------------- traits droits à deux largeurs
    def taper(self, p0, p1, w0, w1, c0='perp', c1='perp', hide=''):
        """Trait droit dont la largeur passe de w0 à w1."""
        a, b = self.f(p0), self.f(p1)
        ln = Line(a, b, w0, w1, self._cut(c0, a), self._cut(c1, b))
        self.lines.append(ln); self.skel.append(('L', a, b))
        R0, R1, L1, L0 = ln.corners
        self.parts.append(('poly', ln.corners, [e for k_, e in (('0', (R0, L0)), ('1', (R1, L1))) if k_ in hide]))
        return ln

    def zig_solve(self, pts, ws, first='l', last='r', u=(1.0, 0.0)):
        """Suite de diagonales de largeurs différentes qui partagent leurs pointes (voir Glyph.zig)."""
        P = [self.f(q) for q in pts]; n = len(P)
        Fw = [max(ws)*1.1]*n
        for _ in range(12):
            geo = []
            for i in range(n-1):
                B = P[i] if i == 0 else add(P[i], mul(u, Fw[i]/2))
                T = P[i+1] if i == n-2 else sub(P[i+1], mul(u, Fw[i+1]/2))
                geo.append((B, first if i == 0 else 'r', T, last if i == n-2 else 'l'))
            es = [_diag_geom(B, a0, T, a1, ws[i], u) for i, (B, a0, T, a1) in enumerate(geo)]
            for j in range(1, n-1): Fw[j] = max(es[j-1][3], es[j][2])
        return geo, Fw

    def zigw(self, pts, ws, first='l', last='r', u=(1.0, 0.0)):
        geo, Fw = self.zig_solve(pts, ws, first, last, u)
        return [self.diag(F(B), a0, F(T), a1, ws[i], u=u) for i, (B, a0, T, a1) in enumerate(geo)]

    def zigp(self, pts, ws, first='l', last='r'):
        """INTAILLE — signature 4 : diagonales qui se rejoignent en VRAIE POINTE (« pointe basse très aiguë », « fond
        pointu »). zigw fait de chaque sommet un plat ; ici, à chaque sommet intérieur pts[j], le BORD GAUCHE du trait
        d'avant et le BORD DROIT du trait d'après passent par pts[j] (c'est la pointe), et chaque trait est coupé le long
        du bord extérieur de son voisin : rien ne dépasse, pas de plat. Les bouts extrêmes s'ancrent comme dans zigw."""
        P = [self.f(q) for q in pts]; n = len(P)
        geo = [(P[i], first if i == 0 else 'r', P[i+1], last if i == n-2 else 'l') for i in range(n-1)]
        dirs = []
        for i, (B, a0, T, a1) in enumerate(geo):
            cB, cT, _, _ = _diag_geom(B, a0, T, a1, ws[i], (1.0, 0.0)); dirs.append(unit(sub(cT, cB)))
        return [self.diag(F(B), a0, F(T), a1, ws[i], cb=(B, dirs[i-1]) if i > 0 else None,
                          ct=(T, dirs[i+1]) if i < n-2 else None) for i, (B, a0, T, a1) in enumerate(geo)]


def tangent_angle(cx, cy, rx, ry, k, E, lo, hi):
    """Angle (entre lo et hi, sens horaire depuis 0°) où la tangente à l'ovale vise le point E."""
    def f(a):
        P = super_arc(cx, cy, rx, ry, k, 0, a)[-1]
        return cross(unit(sub(P[3], P[2])), sub(E, P[3]))
    s0 = f(lo)
    for _ in range(50):
        m = (lo+hi)/2
        if (f(m) > 0) == (s0 > 0): lo = m
        else: hi = m
    return (lo+hi)/2


def tangent_slope(cx, cy, rx, ry, k, slope, lo=91.0, hi=150.0):
    """Angle (entre 90° et 180°) où l'ovale, parcouru vers la droite, monte encore avec la pente donnée."""
    def f(a):
        P = super_arc(cx, cy, rx, ry, k, a, 90)[0]
        d = sub(P[1], P[0]); return d[1]/d[0]-slope
    for _ in range(50):
        m = (lo+hi)/2
        if f(m) < 0: lo = m
        else: hi = m
    return (lo+hi)/2


def dist_ovale(c, f, cx, cy, rx, ry, k, a0, a1):
    """Plus petite distance du point c (espace final) à un arc d'ovale donné dans l'espace droit (f l'envoie dans
    l'espace final). Sert à mesurer le blanc entre une goutte et le bord d'une panse voisine."""
    return min(dist(c, f(bez(P, i/24.0))) for P in super_arc(cx, cy, rx, ry, k, a0, a1) for i in range(25))


def build_glyphs(C):
    S, SC, H, HC = C.S, C.SC, C.H, C.HC
    X, CAP, ASC, DSC, ov, ovc = C.X, C.CAP, C.ASC, C.DSC, C.ov, C.ovc
    k, kc, p, sl, slc, br, dS = C.k, C.kc, C.p, C.sl, C.slc, C.br, C.dS
    G = C.glyph; cnt = C.cnt
    fS = dS/84.0                                              # 0 au Regular, 1 au plus gras
    var = variantes.acces(C.P, VARIANTES, __name__)           # var('a') -> la forme choisie par le style (ou la forme par défaut)

    def Q(r=None, t=None, l=None, b=None, h=H):
        """Largeurs aux quatre cardinaux d'un ovale : délié partout sauf là où on demande un plein."""
        return {0: h if r is None else r, 90: h if t is None else t, 180: h if l is None else l, 270: h if b is None else b}

    # ======================================================================== BAS DE CASSE
    top, bot = X+ov-H/2, -ov+H/2                              # squelette des rondes (délié en haut et en bas)
    cy = X/2; ry = (top-bot)/2
    tb = H+0.05*S                                             # épaisseur d'un bec

    # --- o : la panse de référence. Pleins à gauche et à droite, déliés en haut et en bas.
    # INTAILLE v2 — signature 3 étendue au bas de casse : « compas : non, les courbes ne sont pas des cercles purs ».
    # Le o de la base était presque rond (largeur/hauteur 0,99) : un ovale vertical léger (≈ 0,90), moins serré que les
    # capitales. c e œ suivent par c_o ; b d p q (et a, g) par c_b ; s par sa largeur.
    c_o = cnt(252); Wo = c_o+2*S; rx_o = (Wo-S)/2
    g = G('o', 0x6F, sb=('R', 'R'), ax=Wo/2)
    g.stroke(g.sk().arc(Wo/2, cy, rx_o, ry, 0, 360, k, Q(r=S, l=S), p).close())

    # --- c e : la panse ouverte. Goutte en haut du c ; le e se referme sur sa barre (un délié).
    rx_c = 0.93*rx_o; cx_c = S/2+rx_c
    g = G('c', 0x63, sb=('R', 0.45), ax=cx_c)
    st = g.stroke(g.sk().arc(cx_c, cy, rx_c, ry, 42, 329, k, Q(l=S), p), hide='0')
    r_c = 0.36*S+16
    cb_ = g.ball(st, 0, 'R', r_c)
    C.apertures['bouche du c'] = (cb_[1]-r_c)-(st.ends[1][0][1]+H)

    rx_e = rx_o; w_e = H+0.24*(S-H)                           # épaule droite du e : un demi-plein

    def e_shape(g, x0, name):
        cxe = x0+S/2+rx_e; xr_ = cxe+rx_e
        sk = (g.sk().move(xr_, cy-H, w_e).line(xr_, cy, w_e).arc(cxe, cy, rx_e, ry, 0, 270, k, Q(r=w_e, l=S), p)
              .arc(cxe, cy, rx_e, ry, 270, 327, k, Q(), p))
        st = g.stroke(sk, None, 'h', None)
        g.bar(x0+S*0.5, xr_+w_e/2, cy-H/2, H)
        C.apertures['bouche du '+name] = (cy-H)-max(st.ends[1][0][1], st.ends[1][1][1])
        return cxe
    g = G('e', 0x65, sb=('R', 0.6)); g.ax = e_shape(g, 0.0, 'e')
    g = G('oe', 0x153, sb=('R', 0.6))                         # œ : le plein droit du o est le plein gauche du e
    g.stroke(g.sk().arc(Wo/2, cy, rx_o, ry, 0, 360, k, Q(r=S, l=S), p).close()); e_shape(g, Wo-S, 'œ')

    # --- n h m r u : le fût et l'ARCHE. L'arche naît en délié sur l'axe du fût, passe en haut en délié,
    #     et redescend en plein. Même arche partout.
    ry_a = 0.40*X; cy_a = top-ry_a
    c_n = cnt(249); Wn = 2*S+c_n
    # INTAILLE : le coin de burin grandit avec le fût (haut de t + 0,7 × fût) et l'approche optique le compte comme de
    # l'encre au bord : avec la formule de la base, le blanc entre deux fûts remontait en gras (alerte APPROCHE). Formule
    # LINÉAIRE (la base avait un max(), un coude à 88 u, entre deux de mes masters) qui serre doucement en gras.
    C.sb_n = 0.30*c_n+12-0.08*dS                              # blanc latéral d'un fût (mesuré au fût, pas à l'empattement)

    def arch(g, x_from, x_to, y_bot=0.0):
        rx_ = (x_to-x_from)/2
        sk = g.sk().arc(x_from+rx_, cy_a, rx_, ry_a, 180, 0, k, Q(r=S), p).line(x_to, y_bot, S)
        return g.stroke(sk, None, None, 'h', hide='0')

    for name, uni, yt in (('n', 0x6E, X), ('h', 0x68, ASC)):
        g = G(name, uni)
        g.vstem(0, 0, yt, S, 'lr', 'l'); arch(g, S/2, Wn-S/2); g.serif(Wn-S, Wn, 0, 'lr')

    c_m = cnt(226, 0.40)
    g = G('m', 0x6D)
    g.vstem(0, 0, X, S, 'lr', 'l')
    for i in (1, 2):
        xe = i*(S+c_m)+S/2
        arch(g, xe-S-c_m, xe); g.serif(xe-S/2, xe+S/2, 0, 'lr')

    rx_r = 0.60*(c_n+S)/2+0.42*dS                             # le bras s'allonge en gras : la goutte reste loin du fût
    g = G('r', 0x72, sb=('S', 0.25))
    g.vstem(0, 0, X, S, 'lr', 'l')
    st = g.stroke(g.sk().arc(S/2+rx_r, cy_a, rx_r, ry_a, 180, 36, k, Q(), p), hide='01')
    cr_ = g.ball(st, 1, 'L', 0.95*br)
    C.apertures['bras du r'] = cr_[0]-0.95*br-S

    cy_u = bot+ry_a; rx_u = (Wn-S)/2
    g = G('u', 0x75)
    sk = g.sk().move(S/2, X, S).line(S/2, cy_u, S).arc(S/2+rx_u, cy_u, rx_u, ry_a, 180, 360, k, Q(l=S), p)
    g.stroke(sk, None, 'h', None, hide='1')
    g.serif(0, S, X, 'l', up=False)
    g.vstem(Wn-S, 0, X, S, 'r', 'l')

    # --- b d p q g : le fût et la PANSE (l'anneau du o, dont le côté caché dans le fût reste un délié).
    c_b = cnt(238); Wb = 2*S+c_b; rx_b = (Wb-S)/2; cx_b = S/2+rx_b

    def bowl_r(g): g.stroke(g.sk().arc(cx_b, cy, rx_b, ry, 0, 360, k, Q(r=S), p).close())     # plein à droite
    def bowl_l(g): g.stroke(g.sk().arc(cx_b, cy, rx_b, ry, 0, 360, k, Q(l=S), p).close())     # plein à gauche

    g = G('b', 0x62, sb=('S', 'R')); g.vstem(0, 0, ASC, S, '', 'l'); bowl_r(g)
    g = G('p', 0x70, sb=('S', 'R')); g.vstem(0, DSC, X, S, 'lr', 'l'); bowl_r(g)
    g = G('d', 0x64, sb=('R', 'S')); g.vstem(Wb-S, 0, ASC, S, 'r', 'l'); bowl_l(g)
    g = G('q', 0x71, sb=('R', 'S')); g.vstem(Wb-S, DSC, X, S, 'lr', ''); bowl_l(g)

    # --- g : deux formes, choisies par le style — "variantes": {"g": "deux-etages"} (voir VARIANTES en tête de fichier).
    ry_g = 0.25*X; cy_g = DSC+H/2+ry_g                        # le crochet sous la ligne : même hauteur dans les deux formes
    if var('g') == 'deux-etages':
        # deux étages, en trois traits :
        #   1. l'ŒIL : un petit o (deux pleins, déliés en haut et en bas), posé sur la hauteur d'x ;
        #   2. l'OREILLE : le bras du r en petit — un délié né sur l'axe de l'œil, en haut à droite, qui culmine sur la
        #      hauteur d'x et finit en goutte ; elle s'allonge en gras pour que la goutte reste loin de l'œil ;
        #   3. le LIEN et la CUVETTE d'un seul geste : un délié né dans le bas gauche de l'œil descend, tourne à droite,
        #      puis devient le crochet du g simple (même hauteur, plein à droite, délié en bas, même goutte au bout).
        # La cuvette reste ouverte à gauche : rien ne peut se boucher sous l'œil, à aucune graisse.
        Se = 0.90*S                                           # les pleins de l'œil, un peu plus légers que ceux du o
        rx_oe = (0.74*c_o+Se)/2; cx_oe = 0.03*Wb+Se/2+rx_oe
        y_ob = 0.36*X+H/2; cy_oe = (top+y_ob)/2; ry_oe = (top-y_ob)/2      # le bas de l'œil reste à 0,36 X
        g = G('g', 0x67, sb=('R', 0.6), ax=cx_oe)
        g.stroke(g.sk().arc(cx_oe, cy_oe, rx_oe, ry_oe, 0, 360, k, Q(r=Se, l=Se), p).close())
        P_or = super_arc(cx_oe, cy_oe, rx_oe, ry_oe, k, 0, 55.0)[-1][3]    # départ de l'oreille : sur l'axe de l'œil, en haut à droite
        rx_or = 24+0.63*S; r_or = 0.20*S+14                   # l'oreille s'allonge en gras : sa goutte reste loin de l'œil
        st = g.stroke(g.sk().arc(P_or[0]+rx_or, P_or[1], rx_or, top-P_or[1], 180, 36, k, Q(), p), hide='01')
        c_or = g.ball(st, 1, 'L', r_or)
        C.apertures['oreille du g'] = dist_ovale(c_or, g.f, cx_oe, cy_oe, rx_oe+Se/2, ry_oe+H/2, k, 0, 90)-r_or
        xd_oe = cx_oe+rx_oe+Se/2                              # bord droit de l'œil
        xr_cv = xd_oe+0.5*(c_or[0]+r_or-xd_oe)                # bord droit de la cuvette : à mi-chemin entre l'œil et le bout de l'oreille
        xl_cv = 0.03*Wb+H/2                                   # son axe à gauche : celui du crochet du g simple
        cx_cv = (xl_cv+xr_cv-S/2)/2; rx_cv = (xr_cv-S/2-xl_cv)/2
        P_ln = super_arc(cx_oe, cy_oe, rx_oe, ry_oe, k, 180, 228.0)[-1][3]  # départ du lien : sur l'axe de l'œil, en bas à gauche
        sk = (g.sk().arc(cx_cv, P_ln[1], cx_cv-P_ln[0], P_ln[1]-(cy_g+ry_g), 180, 270, k, Q(), p)
              .arc(cx_cv, cy_g, rx_cv, ry_g, 90, -152, k, Q(r=S), p))
        st = g.stroke(sk, hide='01')
        g.ball(st, 1, 'L', 0.92*br)
    else:
        # simple (défaut) : la panse du d ; le fût descend sous la ligne et finit par un crochet en délié, goutte au bout.
        rx_g = (Wb-S/2-0.03*Wb-H/2)/2
        g = G('g', 0x67, sb=('R', 1.0))
        bowl_l(g)
        sk = g.sk().move(Wb-S/2, X, S).line(Wb-S/2, cy_g, S).arc(Wb-S/2-rx_g, cy_g, rx_g, ry_g, 0, -152, k, Q(r=S), p)
        st = g.stroke(sk, None, 'h', None, hide='1')
        g.ball(st, 1, 'L', 0.92*br)

    # --- a : deux formes, choisies par le style — "variantes": {"a": "un-etage"} (voir VARIANTES en tête de fichier).
    if var('a') == 'un-etage':
        # un étage : la panse du d (plein à gauche, délié caché dans le fût) et son fût, arrêté à la hauteur d'x. Le
        # pied porte l'empattement du d, à droite ; la tête est nue, comme celle du q : un empattement de tête
        # tomberait dans le délié de la panse.
        g = G('a', 0x61, sb=('R', 'S'), ax=Wb/2)
        g.vstem(Wb-S, 0, X, S, 'r', ''); bowl_l(g)
    else:
        # deux étages (défaut) : fût + épaule (goutte au départ) ; petite panse en bas, plein à gauche.
        c_a = cnt(228, 0.42); Sb = 0.95*S
        xs = Sb+c_a; Wa = xs+S; xax = xs+S/2
        ry_s = 0.29*X; xl_s = 0.13*Wa; rx_s = (xax-xl_s)/2
        r_a = 0.32*S+15
        g = G('a', 0x61, sb=('R', 'S'))
        sk = g.sk().arc(xl_s+rx_s, top-ry_s, rx_s, ry_s, 150, 0, k, Q(r=S), p).line(xax, 0, S)
        st = g.stroke(sk, None, None, 'h', hide='0')
        ca = g.ball(st, 0, 'L', r_a)
        g.serif(xs, Wa, 0, 'r', L=0.85*sl)
        ybt = 0.585*X-0.20*dS                                     # haut de la panse : descend un peu en gras
        rx_ab = (xax-Sb/2)/2
        g.stroke(g.sk().arc(Sb/2+rx_ab, (ybt+bot)/2, rx_ab, (ybt-bot)/2, 0, 360, k, Q(l=Sb), p).close())
        C.apertures['gorge du a'] = (ca[1]-r_a)-(ybt+H/2)

    # --- s : petite panse, épine, grande panse — un seul geste, plein sur l'épine.
    #     Les bouts vont aussi loin que dans la référence et restent SUR la courbe :
    #     capitale -> « plein interrompu » (le bord extérieur est l'ovale lui-même, le trait s'épaissit vers
    #     l'intérieur et s'arrête net) ; bas de casse -> goutte, comme a c f g j r y.
    def s_shape(g, top_, bot_, Wtot, Ss, Hs, kk, a_end, tilt, flare=None, ball=None):
        Wm = 0.60*Ss                                          # demi-plein là où les panses tournent
        fl = Hs if flare is None else flare
        rx_bt = (Wtot-Wm)/2; cxs = Wtot/2
        ct, rx_t, ry_t, cb, ry_bb = s_geometry(cxs, top_, bot_, rx_bt, kk, a_end, 0.93, 0.04, tilt)
        sk = (g.sk().arc(ct[0], ct[1], rx_t, ry_t, a_end, 270-tilt, kk, {0: fl, 90: Hs, 180: Wm, 270: Ss}, p)
              .arc(cb[0], cb[1], rx_bt, ry_bb, 90-tilt, a_end-180, kk, {90: Ss, 0: Wm, 270: Hs, 180: fl}, p))
        st = g.stroke(sk, hide='01' if ball else '')
        if ball: g.ball(st, 0, 'R', ball); g.ball(st, 1, 'L', ball)
        return cxs
    g = G('s', 0x73, sb=(0.55, 0.55)); g.ax = s_shape(g, top, bot, 330+0.72*S, 0.98*S, H, k, 34.0, 17.0, ball=0.27*S+14)

    # --- f t j : fût + crochet d'un seul geste (plein dans le fût, délié dans le crochet, goutte au bout).
    rx_f = 78+0.30*S; ry_f = 0.21*X; cy_f = ASC+ov/2-H/2-ry_f
    r_f = 0.26*S+22
    g = G('f', 0x66, sb=(0.45, 0.10))
    sk = g.sk().move(S/2, 0, S).line(S/2, cy_f, S).arc(S/2+rx_f, cy_f, rx_f, ry_f, 180, 36, k, Q(l=S), p)
    st = g.stroke(sk, None, 'h', None, hide='1')
    g.ball(st, 1, 'L', r_f)
    g.serif(0, S, 0, 'lr')
    g.bar(-0.8*sl, S/2+1.55*rx_f, X-H/2, H)

    y_t = X+0.6*(ASC-X); rx_t = 66+0.36*S; ry_t = 0.22*X
    # --- t : deux formes — "variantes": {"t": "droit"}. Le biseau du haut et la barre ne changent pas.
    if var('t') == 'droit':
        g = G('t', 0x74, sb=(0.45, 0.45))
        # PAS D'EMPATTEMENT AU PIED (règle 41, reprise de la base serif corrigée) : posé sur le coin du f, le t droit ne se
        # distinguait plus du f que par sa tête (« Nofes »). Coupé net sur la ligne, c'est une croix.
        g.stroke(g.sk().move(S/2, y_t, S).line(S/2, 0, S), None, (g.f((S, y_t)), unit((S, 0.42*(y_t-X)))), 'h')
    else:
        g = G('t', 0x74, sb=(0.45, 0.35))
        sk = (g.sk().move(S/2, y_t, S).line(S/2, bot+ry_t, S).arc(S/2+rx_t, bot+ry_t, rx_t, ry_t, 180, 270, k, Q(l=S), p)
              .arc(S/2+rx_t, bot+ry_t, rx_t, ry_t, 270, 320, k, Q(), p))
        g.stroke(sk, None, (g.f((S, y_t)), unit((S, 0.42*(y_t-X)))), None)
    g.bar(-0.8*sl, S/2+1.6*rx_t, X-H/2, H)

    rd = 0.36*S+26; yd = ASC+0.25*max(0.0, dS)-rd             # point du i : rond, il monte un peu en gras
    for name, uni in (('i', 0x69), ('dotlessi', 0x131)):
        g = G(name, uni); g.vstem(0, 0, X, S, 'lr', 'l')
        if name == 'i': g.dot(S/2, yd, rd, KC); g.free = 'top'
    g = G('l', 0x6C); g.vstem(0, 0, ASC, S, 'lr', 'l')

    rx_j = 0.20*X+0.25*S; ry_j = 0.24*X; cy_j = DSC+H/2+ry_j
    g = G('j', 0x6A, sb=('S', 1.0), lref=-sl)
    sk = g.sk().move(S/2, X, S).line(S/2, cy_j, S).arc(S/2-rx_j, cy_j, rx_j, ry_j, 0, -146, k, Q(r=S), p)
    st = g.stroke(sk, None, 'h', None, hide='1')
    g.ball(st, 1, 'L', 0.92*br); g.serif(0, S, X, 'l', up=False); g.dot(S/2, yd, rd, KC); g.free = 'top'

    # --- k : fût ; bras en délié jusqu'à la hauteur d'x ; jambe en plein, née sur le bras.
    def k_like(g, top_stem, y_top, Ss, Hs, c_k, L):
        g.vstem(0, 0, top_stem, Ss, 'lr', 'l' if top_stem > y_top or not g.cap else 'lr')
        a0, a1 = (Ss, 0.33*y_top), (Ss+0.84*c_k, y_top)
        arm = g.diag(a0, 'c', a1, 'c', Hs, cb=('v', Ss/2), hide='0')
        g.dserif(arm, 1, L=L)
        leg = g.diag((Ss+c_k+0.16*Ss, 0), 'r', lerp(a0, a1, 0.17), 'l', 0.97*Ss, ct=arm.cline, hide='1')   # le bord gauche de la jambe naît sur le bras
        g.dserif(leg, 0, L=L)
    g = G('k', 0x6B, sb=('S', 0.3)); k_like(g, ASC, X, S, H, cnt(285, -0.30), 0.8*sl)

    # --- v w y x z : diagonales. Trait qui DESCEND = plein ; trait qui MONTE = délié. Empattements en haut.
    Sd = 0.97*S
    # INTAILLE — signature 4 : les POINTES des diagonales passent sous la ligne (et le sommet du A au-dessus de la
    # capitale) jusqu'à la ligne de dépassement des rondes — comme le bas du O — pour paraître aussi basses que les
    # pieds : V W v w, le fond du M, le sommet du A. (Premier essai à 0,03 × la hauteur : hors repère, alerte REPÈRE.)
    dVl, dVc = ov, ovc
    Wv = 396+1.05*S
    g = G('v', 0x76, sb=(0.3, 0.3))
    L_ = g.zigp([(0, X), (Wv/2+0.06*S, -dVl), (Wv, X)], [Sd, H])
    g.dserif(L_[0], 0, L=0.8*sl); g.dserif(L_[1], 1, L=0.8*sl)

    def w_points(g, Wt, Ht, thick, thin, xa, dv=0.0):
        """Pointes d'un W (plein, délié, plein, délié) : la pointe du milieu est décalée pour que les deux contre-formes
        du haut aient la même largeur ; la deuxième pointe du bas suit, pour que les deux pleins restent parallèles.
        (Avec la pointe au milieu de la lettre, le blanc de droite était plus large de « plein − délié ».)"""
        xm, xb, hh = 0.5*Wt, xa+0.5*Wt, 1.05*thin
        for _ in range(10):
            pts = [(0, Ht), (xa, -dv), (xm, Ht), (xb, -dv), (Wt, Ht)]
            geo, Fw = g.zig_solve(pts, [thick, thin, thick, thin])
            hh = thin*math.hypot((Wt-hh)-(xb+Fw[3]/2-hh), Ht)/Ht           # largeur horizontale du dernier délié
            xm = 0.5*Wt+(Fw[2]-hh)/2; xb = xa+(Wt-hh)/2
        return [(0, Ht), (xa, -dv), (xm, Ht), (xb, -dv), (Wt, Ht)]

    Ww = 560+1.9*S
    g = G('w', 0x77, sb=(0.3, 0.3))
    L_ = g.zigp(w_points(g, Ww, X, Sd, H, 0.265*Ww+0.03*S, dVl), [Sd, H, Sd, H])
    g.dserif(L_[0], 0, L=0.8*sl); g.dserif(L_[3], 1, L=0.8*sl)

    # y : un v dont la pointe touche la ligne de base ; le délié continue en queue et finit en goutte.
    Wy = Wv; xa = Wy/2+0.06*S
    Fy = Sd*1.1; yv = 0.2*X
    for _ in range(6):
        ang = math.atan2(X-yv, xa-Fy/2); Fy = Sd/math.sin(ang); yv = Fy*X/Wy
    g = G('y', 0x79, sb=(0.3, 0.3))
    xr0, xl0 = xa+Fy/2, xa-Fy/2
    dthin = unit((Wy-xr0, X-yv))
    # deux formes, choisies par le style — "variantes": {"y": "queue-courbe"} (voir VARIANTES en tête de fichier).
    if var('y') == 'queue-courbe':
        # queue courbe : le délié descend sous la ligne puis tourne à gauche par le CROCHET DU J — le même ovale (mêmes
        # rayons, même hauteur de centre), le même angle d'arrêt, la même goutte. Le crochet part du point de l'ovale où
        # la tangente a la pente du délié : droite et courbe font un seul geste, d'un bout à l'autre en délié.
        a_q = angle_tangente(rx_j, ry_j, k, (-dthin[0], -dthin[1]))
        T_q = super_arc(0.0, cy_j, rx_j, ry_j, k, 0, a_q)[-1][3]            # le point de tangence, pour un ovale centré en x = 0
        axe_q = add((Wy, X), mul(left(dthin), H/2))                         # un point de l'axe du délié (son bord droit passe par (Wy, X))
        x_axe = lambda y: axe_q[0]+(y-axe_q[1])*dthin[0]/dthin[1]
        sk = (g.sk().move(x_axe(X), X, H).line(x_axe(T_q[1]), T_q[1], H)
              .arc(x_axe(T_q[1])-T_q[0], cy_j, rx_j, ry_j, a_q, -146, k, Q(), p))
        st = g.stroke(sk, None, 'h', None, hide='1')
        g.ball(st, 1, 'L', 0.92*br)
        thick = g.diag((xl0, yv), 'l', (0, X), 'l', Sd, cb=(g.f((xr0, yv)), dthin))
        # INTAILLE v2 — règle 39 : le coin du délié suit les BORDS du délié (une diagonale), pas des verticales : avec des
        # bords verticaux, il se détachait du trait (un liseré blanc entre le coin et le bras, vu en 700).
        sh = lambda yy: (yy-X)*dthin[0]/dthin[1]
        g.dserif(thick, 1, L=0.8*sl)
        g.serif(Wy-H/dthin[1], Wy, X, 'lr', up=False, L=0.8*sl, wfut=H,
                edges=(lambda yy: Wy-H/dthin[1]+sh(yy), lambda yy: Wy+sh(yy)))
    else:
        # queue droite (défaut) : le délié file tout droit jusqu'à la ligne des descendantes ; goutte posée dessus.
        r_y = 0.88*br
        y_tail = DSC+r_y*(1-dthin[0])                             # la goutte se pose sur la ligne des descendantes
        e0 = (xr0+(y_tail-yv)*dthin[0]/dthin[1], y_tail)
        thin = g.band(e0, (Wy, X), H, 'L', 'perp', ('h', X))
        thick = g.diag((xl0, yv), 'l', (0, X), 'l', Sd, cb=(g.f(e0), dthin))
        g.dserif(thick, 1, L=0.8*sl); g.dserif(thin, 1, L=0.8*sl)
        cyb = add(g.f(e0), mul(left(dthin), r_y))
        cc = oval_contour(cyb, r_y, KC); g.curves.append(cc); g.parts.append(('curve', [cc], []))

    Wx = 372+1.15*S
    g = G('x', 0x78, sb=(0.3, 0.3))
    a_ = g.diag((Wx, 0), 'r', (0.03*Wx, X), 'l', Sd); b_ = g.diag((0, 0), 'l', (0.96*Wx, X), 'r', H)
    for ln in (a_, b_): g.dserif(ln, 0, L=0.8*sl); g.dserif(ln, 1, L=0.8*sl)

    Wz = 326+0.95*S
    g = G('z', 0x7A, sb=(0.6, 0.6))
    g.bar(0, Wz, X-H/2, H); g.bar(0, 1.03*Wz, H/2, H)
    dz = g.diag((0, 0), 'l', (Wz, X), 'r', 0.94*S)
    Cz = (dz.xat(X-H, 'w'), X-H); g.conge(Cz, (-1, 0), sub((dz.xat(0, 'w'), 0), Cz))      # angle du haut
    Cz = (dz.xat(H, 'e'), H); g.conge(Cz, (1, 0), sub((dz.xat(X, 'e'), X), Cz))           # angle du bas
    g.abeak(0, X, -1, 0.21*X, 'l'); g.abeak(1.03*Wz, 0, +1, 0.24*X, 'r')

    # ======================================================================== CAPITALES
    topc, botc = CAP+ovc-HC/2, -ovc+HC/2
    cyc = CAP/2; ryc = (topc-botc)/2
    tbc = HC+0.06*SC
    ccap = lambda c0, kk=0.45: cnt(c0, kk, True)

    def QC(r=None, t=None, l=None, b=None): return Q(r, t, l, b, HC)

    # INTAILLE — signature 3 : CAPITALES RESSERRÉES autour d'un O ovale vertical (« jamais un cercle »). Le O de la base
    # (chasses d'Arial) avait une encre de 0,92 × sa hauteur : il passe à 0,78 ; C G Q Œ D le suivent ; H N U A V R P B
    # K X Y W perdent ≈ 10 %, M ≈ 15 %, T Z un peu ; E F L S I J, déjà étroits, ne bougent pas. Rythme régulier de
    # didone. Les formules gardent leur dépendance au trait (même pente), seule la constante change.
    c_O = ccap(390); WO = c_O+2*SC; rx_O = (WO-SC)/2
    g = G('O', 0x4F, 'uc', ('R', 'R'), ax=WO/2)
    g.stroke(g.sk().arc(WO/2, cyc, rx_O, ryc, 0, 360, kc, QC(r=SC, l=SC), p).close())

    g = G('Q', 0x51, 'uc', ('R', 'R'), ax=WO/2)
    g.stroke(g.sk().arc(WO/2, cyc, rx_O, ryc, 0, 360, kc, QC(r=SC, l=SC), p).close())
    g.taper((WO/2+0.10*rx_O, 0.17*CAP), (WO/2+1.02*rx_O, DSC/2), 1.2*HC, 0.66*SC, 'perp', ('h', DSC/2))

    rx_C = 0.93*rx_O; cx_C = SC/2+rx_C
    g = G('C', 0x43, 'uc', ('R', 0.45), ax=cx_C)
    flC = 0.30*SC+1.2*HC                                       # épaisseur du plein interrompu au bout d'un délié courbe
    g.stroke(g.sk().arc(cx_C, cyc, rx_C, ryc, 26, 270, kc, QC(r=flC, l=SC), p).arc(cx_C, cyc, rx_C, ryc, 270, 331, kc, QC(r=0.6*flC), p))

    # G : le C, dont le bas remonte en plein dans un fût court coiffé d'une barre.
    rx_G = 0.95*rx_O; cx_G = SC/2+rx_G; ry2 = 0.29*CAP; rx2 = 0.80*rx_G; yG = 0.45*CAP
    g = G('G', 0x47, 'uc', ('R', 0.75), ax=cx_G)
    sk = (g.sk().arc(cx_G, cyc, rx_G, ryc, 28, 270, kc, QC(r=flC, l=SC), p)
          .arc(cx_G, botc+ry2, rx2, ry2, 270, 360, kc, QC(r=SC), p).line(cx_G+rx2, yG, SC))
    st = g.stroke(sk, None, None, 'h')
    g.bar(cx_G+rx2-SC/2-0.48*rx_G, cx_G+rx2+SC/2+0.55*slc, yG-HC/2, HC)

    # H I : fûts, barre en délié.
    c_H = ccap(306); WH = c_H+2*SC
    g = G('H', 0x48, 'uc')
    g.vstem(0, 0, CAP, SC, 'lr', 'lr'); g.vstem(WH-SC, 0, CAP, SC, 'lr', 'lr'); g.bar(SC/2, WH-SC/2, 0.52*CAP, HC)
    g = G('I', 0x49, 'uc'); g.vstem(0, 0, CAP, SC, 'lr', 'lr')

    # E F L T Z : bras en délié, finis par un bec.
    WE = 395+0.62*SC; yE = 0.52*CAP
    for name, uni, arms in (('E', 0x45, 'tmb'), ('F', 0x46, 'tm'), ('L', 0x4C, 'b')):
        Wn_ = {'E': WE, 'F': 0.95*WE, 'L': 0.94*WE}[name]
        g = G(name, uni, 'uc', ('S', 0.55))
        g.vstem(0, 0, CAP, SC, 'l' if 'b' in arms else 'lr', 'l' if 't' in arms else 'lr')
        if 't' in arms: g.bar(SC/2, Wn_, CAP-HC/2, HC); g.abeak(Wn_, CAP, -1, 0.25*CAP, 'r')
        if 'm' in arms:
            xm = 0.80*Wn_
            g.bar(SC/2, xm, yE, HC); g.abeak(xm, yE-0.085*CAP, +1, 0.17*CAP, 'r', mid=True)
        if 'b' in arms:
            xb = Wn_*(1.04 if name == 'E' else 1.0)
            g.bar(SC/2, xb, HC/2, HC); g.abeak(xb, 0, +1, 0.27*CAP, 'r')

    g = G('OE', 0x152, 'uc', ('R', 0.55))                     # Œ : le fût du E remplace le plein droit du O
    g.stroke(g.sk().arc(WO/2, cyc, rx_O, ryc, 0, 360, kc, QC(r=SC, l=SC), p).close())
    xe = WO-SC; We_ = xe+0.80*WE
    g.stem(xe, 0, CAP, SC, at='l')
    g.bar(xe+SC/2, We_, CAP-HC/2, HC); g.abeak(We_, CAP, -1, 0.25*CAP, 'r')
    g.bar(xe+SC/2, xe+0.52*WE, yE, HC); g.abeak(xe+0.52*WE, yE-0.085*CAP, +1, 0.17*CAP, 'r', mid=True)
    g.bar(xe+SC/2, 1.03*We_, HC/2, HC); g.abeak(1.03*We_, 0, +1, 0.27*CAP, 'r')

    WT = 470+0.62*SC
    g = G('T', 0x54, 'uc', (0.55, 0.55))
    g.vstem(WT/2-SC/2, 0, CAP, SC, 'lr', ''); g.bar(0, WT, CAP-HC/2, HC)
    g.abeak(0, CAP, -1, 0.25*CAP, 'l'); g.abeak(WT, CAP, -1, 0.25*CAP, 'r')

    WZ = 445+0.75*SC
    g = G('Z', 0x5A, 'uc', (0.6, 0.6))
    g.bar(0.03*WZ, WZ, CAP-HC/2, HC); g.bar(0, 1.03*WZ, HC/2, HC)
    dZ = g.diag((0, 0), 'l', (WZ, CAP), 'r', 0.96*SC)
    CZ = (dZ.xat(CAP-HC, 'w'), CAP-HC); g.conge(CZ, (-1, 0), sub((dZ.xat(0, 'w'), 0), CZ))
    CZ = (dZ.xat(HC, 'e'), HC); g.conge(CZ, (1, 0), sub((dZ.xat(CAP, 'e'), CAP), CZ))
    g.abeak(0.03*WZ, CAP, -1, 0.23*CAP, 'l'); g.abeak(1.03*WZ, 0, +1, 0.26*CAP, 'r')

    # D P R B : fût + panse. Le délié part de l'axe du fût à l'horizontale, tourne en plein, revient en délié.
    def bowl(g, xa, xr_, y1, y0, wr):
        yt, yb = y1-HC/2, y0+HC/2
        sk = (g.sk().move(SC/2, yt, HC).line(xa, yt, HC)
              .arc(xa, (yt+yb)/2, xr_-wr/2-xa, (yt-yb)/2, 90, -90, kc, QC(r=wr), p).line(SC/2, yb, HC))
        return g.stroke(sk, None, 'v', 'v', hide='01')

    c_D = ccap(310); WD = 2*SC+c_D
    g = G('D', 0x44, 'uc', ('S', 'R')); g.vstem(0, 0, CAP, SC, 'l', 'l'); bowl(g, SC+0.20*c_D, WD, CAP, 0, SC)

    c_P = ccap(285); WP = 2*SC+c_P; yP = 0.455*CAP
    g = G('P', 0x50, 'uc', ('S', 0.6)); g.vstem(0, 0, CAP, SC, 'lr', 'l'); bowl(g, SC+0.34*c_P, WP, CAP, yP, 0.98*SC)

    g = G('R', 0x52, 'uc', ('S', 0.3)); g.vstem(0, 0, CAP, SC, 'lr', 'l')
    xlR = SC+0.08*c_P; xaR = xlR+1.02*SC                      # la jambe naît sur le délié, à droite du fût
    bowl(g, xaR, WP, CAP, yP, 0.98*SC)
    # --- R : deux pieds — "variantes": {"R": "queue"}. La jambe et sa naissance sur le délié de la panse ne changent pas :
    # un joint se dessine une fois. Seul le pied change : un empattement, ou une queue en délié qui part de SOUS la jambe
    # (bout caché), file sur la ligne et se relève — le pied des didones.
    leg = g.diag((WP+0.30*SC, 0), 'r', (xlR, yP+HC/2), 'l', 0.94*SC, ct=('h', yP+HC/2), hide='1')
    if var('R') == 'queue':
        xq_ = WP+0.30*SC+0.02*CAP; rxq_ = 0.09*CAP+0.08*SC; ryq_ = 0.11*CAP
        g.stroke(g.sk().move(WP-0.30*SC, HC/2, HC).line(xq_, HC/2, HC)
                 .arc(xq_, HC/2+ryq_, rxq_, ryq_, 270, 340, kc, None, p, wf=lambda a_: HC*(1.0+0.6*max(0.0, min(1.0, ((a_ % 360)-270)/70.0)))), hide='0')
    else:
        g.dserif(leg, 0, L=0.8*slc)

    ymB = 0.53*CAP; c_B = ccap(290); WB = 2*SC+c_B
    g = G('B', 0x42, 'uc', ('S', 'R')); g.vstem(0, 0, CAP, SC, 'l', 'l')
    bowl(g, SC+0.36*c_B, 0.95*WB, CAP, ymB-HC/2, 0.93*SC); bowl(g, SC+0.36*c_B, WB, ymB+HC/2, 0, SC)

    # U J
    c_U = ccap(328); xrU = SC+c_U+HC/2; ry_U = 0.36*CAP; rx_U = (xrU-SC/2)/2
    g = G('U', 0x55, 'uc')
    sk = (g.sk().move(SC/2, CAP, SC).line(SC/2, botc+ry_U, SC)
          .arc(SC/2+rx_U, botc+ry_U, rx_U, ry_U, 180, 270, kc, QC(l=SC), p)
          .arc(SC/2+rx_U, botc+ry_U, rx_U, ry_U, 270, 360, kc, QC(), p).line(xrU, CAP, HC))
    g.stroke(sk, None, 'h', 'h')
    g.serif(0, SC, CAP, 'lr', up=False); g.serif(xrU-HC/2, xrU+HC/2, CAP, 'lr', up=False)

    rx_J = 0.24*CAP+0.25*SC; ry_J = 0.26*CAP
    g = G('J', 0x4A, 'uc', (0.6, 'S'))
    sk = (g.sk().move(0, CAP, SC).line(0, botc+ry_J, SC)
          .arc(-rx_J, botc+ry_J, rx_J, ry_J, 0, -150, kc, QC(r=SC), p))
    st = g.stroke(sk, None, 'h', None, hide='1')
    g.ball(st, 1, 'L', 0.98*br*1.05); g.serif(-SC/2, SC/2, CAP, 'lr', up=False)

    g = G('K', 0x4B, 'uc', ('S', 0.3)); k_like(g, CAP, CAP, SC, HC, ccap(340, -0.20), 0.8*slc)

    # A V W M N X Y : diagonales. Descendant = plein, montant = délié.
    SD = 0.98*SC
    WA = 515+0.78*SC
    g = G('A', 0x41, 'uc', (0.3, 0.3))
    L_ = g.zigp([(0, 0), (WA/2-0.05*SC, CAP+dVc), (WA, 0)], [HC, SD])
    yb_ = 0.34*CAP
    g.bar(L_[0].xat(yb_, 'c'), L_[1].xat(yb_, 'c'), yb_, HC)
    g.dserif(L_[0], 0, L=0.8*slc); g.dserif(L_[1], 1, L=0.8*slc)

    g = G('V', 0x56, 'uc', (0.3, 0.3))
    L_ = g.zigp([(0, CAP), (WA/2+0.05*SC, -dVc), (WA, CAP)], [SD, HC])
    g.dserif(L_[0], 0, L=0.8*slc); g.dserif(L_[1], 1, L=0.8*slc)

    WW = 700+1.7*SC
    g = G('W', 0x57, 'uc', (0.3, 0.3))
    L_ = g.zigp(w_points(g, WW, CAP, SD, HC, 0.27*WW+0.03*SC, dVc), [SD, HC, SD, HC])
    g.dserif(L_[0], 0, L=0.8*slc); g.dserif(L_[3], 1, L=0.8*slc)

    # M : délié, plein, délié, plein. Deux jambes presque droites — une ouverture légère vers le bas, LA MÊME à toutes
    #     les graisses (posée en dur : avant, elle sortait d'un calcul de pointes partagées et s'inversait en gras, les
    #     pieds rentraient). Le V descend jusqu'à la ligne de base et sa pointe est CENTRÉE entre les bords intérieurs
    #     des deux jambes : les deux contre-formes ont la même base à toutes les graisses (avant, celle de droite
    #     disparaissait en gras parce que la pointe restait au milieu de la lettre, pas au milieu du blanc).
    # INTAILLE — signature 4 : le M INVERSÉ de la personne — « des jambages extérieurs fins et des diagonales pleines,
    # avec un fond pointu ». Deux jambes presque droites en DÉLIÉ ; entre elles un V PLEIN (deux diagonales pleines qui
    # partent des coins du haut des jambes et partagent leur pointe, sous la ligne). Symétrique : les deux contre-formes
    # ont la même base à toutes les graisses (règle 14), mesurées sur les bords réels pour le contrôle ÉQUILIBRE.
    # Resserré (signature 3) : 540 au lieu de 660.
    WM = 540+0.95*SC; eM = 0.030*CAP
    g = G('M', 0x4D, 'uc', (0.45, 0.45))
    lgL = g.diag((0, 0), 'l', (eM, CAP), 'l', HC)
    lgR = g.diag((WM, 0), 'r', (WM-eM, CAP), 'r', HC)
    Vm = g.zigp([(eM, CAP), (WM/2, -dVc), (WM-eM, CAP)], [SD, SD])
    C.M_blancs = (Vm[0].xat(0, 'w')-lgL.xat(0, 'e'), lgR.xat(0, 'w')-Vm[1].xat(0, 'e'))   # contrôle ÉQUILIBRE
    g.dserif(lgL, 0, L=0.8*slc); g.dserif(lgR, 0, L=0.8*slc)
    g.dserif(lgL, 1, 'l', L=0.8*slc); g.dserif(lgR, 1, 'r', L=0.8*slc)

    # N : fûts en délié, diagonale en plein.
    WN = ccap(306)+2*SC
    g = G('N', 0x4E, 'uc')
    x1, x2 = SC, WN-SC
    for _ in range(8):
        geo, Fw = g.zig_solve([(0, 0), (x1, CAP), (x2, 0), (WN, CAP)], [HC, SD, HC])
        x1, x2 = Fw[1]/2, WN-Fw[2]/2
    L_ = g.zigw([(0, 0), (x1, CAP), (x2, 0), (WN, CAP)], [HC, SD, HC])
    g.serif(0, HC, 0, 'lr'); g.serif(0, HC, CAP, 'l', up=False); g.serif(WN-HC, WN, CAP, 'lr', up=False)

    WX = 450+1.15*SC
    g = G('X', 0x58, 'uc', (0.3, 0.3))
    a_ = g.diag((WX, 0), 'r', (0.03*WX, CAP), 'l', SD); b_ = g.diag((0, 0), 'l', (0.96*WX, CAP), 'r', HC)
    for ln in (a_, b_): g.dserif(ln, 0, L=0.8*slc); g.dserif(ln, 1, L=0.8*slc)

    # Y : bras gauche en plein qui devient le fût ; bras droit en délié, né sur le coin du fût.
    WY = 490+0.8*SC; yj = 0.40*CAP; xsY = WY/2-SC/2+0.03*SC
    g = G('Y', 0x59, 'uc', (0.3, 0.3))
    A_ = (xsY, yj-0.10*CAP)                                   # coin où le bord bas du bras rejoint le fût
    cB, cT, _, _ = _diag_geom(g.f(A_), 'l', g.f((0, CAP)), 'l', SD)
    upper = Line(cB, cT, SD).side('e')                        # bord haut-droit du bras : le fût s'y arrête
    ycorner = upper[0][1]+(xsY+SC-upper[0][0])*upper[1][1]/upper[1][0]     # coin haut-droit du fût
    armL = g.diag(A_, 'l', (0, CAP), 'l', SD, cb=(g.f(A_), unit(sub((xsY+SC, ycorner), A_))))
    g.seg((xsY+SC/2, 0), (xsY+SC/2, yj), SC, 'h', upper)
    armR = g.diag((xsY+SC, ycorner), 'r', (WY, CAP), 'r', HC, cb=armL.cline, hide='0')
    g.dserif(armL, 1, L=0.8*slc); g.dserif(armR, 1, L=0.8*slc); g.serif(xsY, xsY+SC, 0, 'lr')

    g = G('S', 0x53, 'uc', (0.55, 0.55)); g.ax = s_shape(g, topc, botc, 470+0.95*SC, SC, HC, kc, 22.0, 21.0, flare=0.30*SC+1.2*HC)

    # ======================================================================== CHIFFRES
    SF, HF = SC, HC
    fig = lambda name, uni, sb=(0.75, 0.75), ax=None: G(name, uni, 'fig', sb, ax)

    c_0 = ccap(292); W0 = c_0+2*SF
    # --- 0 : trois formes — "variantes": {"0": "barre"} ou "pointe". L'ovale ne change pas.
    g = fig('zero', 0x30, ('R', 'R'), W0/2)
    g.stroke(g.sk().arc(W0/2, cyc, (W0-SF)/2, ryc, 0, 360, kc, QC(r=SF, l=SF), p).close())
    if var('0') == 'barre':
        # un délié « / » (ce qui monte est un délié), d'un point de l'AXE de l'anneau à son opposé : bouts cachés
        o0_ = (W0/2, cyc, (W0-SF)/2, ryc); q0_ = signes.sur_rayon(o0_, kc, (o0_[2]-SF/2, ryc-HF/2))
        g.seg((W0-q0_[0], 2*cyc-q0_[1]), q0_, 1.7*HF, hide='01')
    elif var('0') == 'pointe':
        g.dot(W0/2, cyc, 0.40*S+24, KC)

    x1_ = 0.36*W0
    g = fig('one', 0x31)
    # INTAILLE v2 — règle 41 : avec le bec COURT voulu par la personne, la tête du 1 a la forme de celle du l (un coin à
    # gauche) : contrôle CONFUSION « le 1 a la silhouette du l ». Ils se distinguent au PIED : le 1 à bec est coupé net
    # sur la ligne (comme le t droit), le l garde ses coins. Le 1 à drapeau garde son pied.
    g.vstem(x1_, 0, CAP, SF, '' if var('1') == 'bec' else 'lr', '')
    if var('1') == 'bec':
        # INTAILLE v2 : recette de la base serif corrigée (règle 40, retour de la personne : « le chapeau du 1 à gauche,
        # beaucoup plus court et complètement lié à la base verticale, sans trou entre les deux »).
        # "variantes": {"1": "bec"} : le drapeau n'est plus un délié droit mais un trait COURBE qui s'épaissit — fin à la
        # pointe, large là où il entre dans le fût. Une forme de triangle, arrondie : elle tient mieux en petit corps
        # qu'un délié, et le 1 ne se lit plus comme un l coiffé.
        wj_ = 0.62*SF+0.6*HF; rxh_ = 0.17*W0+0.6*wj_; ryh_ = 0.12*CAP      # court : un bec, pas un drapeau (retour de l'auteur)
        # le bec part de sa pointe presque à plat et se REDRESSE jusqu'à entrer dans le fût à la verticale, par le haut :
        # le dessus est creux, comme un trait d'attaque écrit — pas un chapeau bombé
        cxh_ = x1_+wj_/2-rxh_
        g.stroke(g.sk().arc(cxh_, CAP, rxh_, ryh_, 280, 360, KC, Q(r=wj_, b=1.3*HF, h=HF), p))    # presque un quart d'ovale : bien rond
        # LE BEC TIENT AU FÛT. Sous le bec, un congé comble le creux qu'il laissait contre le fût : une courbe tangente
        # au flanc du fût (en bas) et au bec (en haut), comme le raccord d'un empattement. Le bec n'est plus un crochet
        # posé à côté du fût mais un élargissement du fût qui file en pointe (retour de l'auteur : « pas obligatoirement
        # détaché de la base… juste un petit élargissement »).
        xL_ = x1_; yS_ = CAP-0.21*CAP                            # flanc gauche du fût (vstem part de x1_) ; où le congé le quitte
        a_t_ = math.radians(297.0)                                # où il rejoint le bec (sur son squelette : dans l'encre)
        T_ = (cxh_+rxh_*math.cos(a_t_), CAP+ryh_*math.sin(a_t_))
        tx_, ty_ = -rxh_*math.sin(a_t_), ryh_*math.cos(a_t_)      # tangente du bec en T (vers le fût)
        # la tangente du bec, prolongée, coupe la verticale du flanc : c'est le sommet du congé (une courbe de Bézier
        # quadratique tangente aux deux)
        yK_ = T_[1]+(xL_-T_[0])*ty_/tx_
        K_ = (xL_, min(yK_, CAP-0.06*CAP))
        pts_ = [(xL_+0.35*SF, yS_), (xL_, yS_)]
        for i in range(1, 9):
            u = i/9.0
            pts_.append(((1-u)**2*xL_+2*u*(1-u)*K_[0]+u*u*T_[0], (1-u)**2*yS_+2*u*(1-u)*K_[1]+u*u*T_[1]))
        pts_ += [T_, (x1_+0.35*SF, CAP-0.04*CAP)]
        aire_ = sum(pts_[i][0]*pts_[(i+1) % len(pts_)][1]-pts_[(i+1) % len(pts_)][0]*pts_[i][1] for i in range(len(pts_)))
        g.poly(pts_ if aire_ > 0 else pts_[::-1])                  # sens anti-horaire
    else:
        g.band((x1_-0.30*W0, 0.80*CAP), (x1_+SF/2, CAP), 1.15*HF, 'R', 'perp', ('v', x1_+SF/2), hide='1')

    # 2 : goutte, tour en délié puis en plein, descente qui s'affine jusqu'à la base, base en délié + bec.
    W2 = 392+0.75*SF; Sx = 0.95*SF
    rx2_ = (0.95*W2-Sx)/2; cx2 = 0.02*W2+Sx/2+rx2_; ry2_ = 0.27*CAP; cy2 = topc-ry2_
    E = (-0.02*W2+1.2*HF, 0.0)                                # pied de la descente : la base commence ici
    a_t = tangent_angle(cx2, cy2, rx2_, ry2_, kc, E, -8.0, -85.0)
    g = fig('two', 0x32)
    wq2 = QC(r=Sx, b=0.55*Sx)
    sk = g.sk().arc(cx2, cy2, rx2_, ry2_, 152, a_t, kc, wq2, p).line(E[0], E[1], 1.5*HF)
    st = g.stroke(sk, None, None, 'h', hide='0')
    g.ball(st, 0, 'L', 0.95*br)
    west = (st.R[-1][1], unit(sub(st.R[-1][2], st.R[-1][1])))
    xb2 = 1.05*W2                                             # la base dépasse la boucle à droite
    g.seg((E[0]-60, HF/2), (xb2, HF/2), HF, west, 'v')
    g.abeak(xb2, 0, +1, 0.24*CAP, 'r')
    # INTAILLE v2 : congé dans l'angle où la descente rejoint la base (bord intérieur de la descente / dessus de la base)
    assert st.L[-1][0] == 'L'
    pL, dL = st.L[-1][2], unit(sub(st.L[-1][2], st.L[-1][1]))
    C2 = add(pL, mul(dL, (HF-pL[1])/dL[1])); g.conge(C2, mul(dL, -1.0), (1, 0))

    # 3 : structure de la référence — deux panses ouvertes à gauche qui REVIENNENT vers une barre de taille par
    #     un quart de tour serré ; la barre (un délié) va du tiers gauche jusqu'à ce retour. Gouttes aux deux bouts.
    W3 = 380+0.78*SF; yw = 0.535*CAP
    rxt = (0.90*W3-0.9*SF)/2; cxt = 0.04*W3+rxt+0.2*SF; ryt = (topc-yw)/2
    rxb = (W3-SF)/2; cxb3 = SF/2+rxb; ryb = (yw-botc)/2
    rq3 = 0.16*W3+0.35*SF; xj3 = cxt+rxt-rq3; rq3b = cxb3+rxb-xj3   # les deux retours arrivent au même point de la barre
    xs3 = 0.36*W3                                                   # bout gauche de la barre de taille
    g = fig('three', 0x33)
    sk = (g.sk().arc(cxt, topc-ryt, rxt, ryt, 150, 0, kc, QC(r=0.9*SF), p)
          .arc(xj3, topc-ryt, rq3, ryt, 0, -90, kc, QC(r=0.9*SF), p).line(xj3-0.5*(xj3-xs3), yw, HF))
    st = g.stroke(sk, hide='01'); g.ball(st, 0, 'L', 0.9*br)
    sk = (g.sk().move(xs3, yw, HF).line(xj3, yw, HF).arc(xj3, botc+ryb, rq3b, ryb, 90, 0, kc, QC(r=SF), p)
          .arc(cxb3, botc+ryb, rxb, ryb, 0, -150, kc, QC(r=SF), p))
    st = g.stroke(sk, hide='1'); g.ball(st, 1, 'L', 0.95*br)

    # 4 : diagonale et barre en délié, fût en plein dont le haut suit la diagonale.
    W4 = 380+0.9*SF; xs4 = 0.62*W4; yb4 = 0.27*CAP
    g = fig('four', 0x34)
    if var('4') == 'ouvert':                                  # "variantes": {"4": "ouvert"} : la diagonale monte seule, le fût s'arrête plus bas
        e0, e1 = (0.0, yb4-HF/2), (xs4-0.04*CAP, CAP)
        d4 = g.band(e0, e1, 1.1*HF, 'R', ('h', yb4-HF/2), ('h', CAP))
        edge = (g.f(e0), unit(sub(g.f(e1), g.f(e0))))
        g.seg((xs4+SF/2, 0), (xs4+SF/2, yb4+0.40*CAP), SF, 'h', 'h')
    else:
        e0, e1 = (0.0, yb4-HF/2), (xs4+SF, CAP)
        d4 = g.band(e0, e1, 1.1*HF, 'R', ('h', yb4-HF/2), ('v', xs4+SF))
        edge = (g.f(e0), unit(sub(g.f(e1), g.f(e0))))
        g.seg((xs4+SF/2, 0), (xs4+SF/2, CAP), SF, 'h', edge)
    g.seg((-40, yb4), (W4+0.10*SF, yb4), HF, edge, 'v')
    g.serif(xs4, xs4+SF, 0, 'lr', L=0.75*slc)

    # 5 : structure lue sur la référence. Drapeau ; petit fût ; puis une panse OUVERTE à gauche : elle naît au
    #     pied du fût (à mi-hauteur), part à plat vers la droite, tourne en plein et revient mourir en bas à gauche.
    #     Il n'y a PAS de côté gauche : ce n'est pas un rond posé sous un fût.
    W5 = 380+0.85*SF
    xr5 = W5-SF/2; xl5 = 0.02*W5+HF/2; rx5 = (xr5-xl5)/2; cx5 = xl5+rx5
    cy5 = 0.315*CAP; ry5t = 0.625*CAP-HF/2-cy5; ry5b = cy5-botc        # haut de la panse à 62 % ; ventre à 31 %
    xs5 = 0.10*W5+HF/2                                           # axe du petit fût
    a5 = tangent_slope(cx5, cy5, rx5, ry5t, kc, math.tan(math.radians(13.0)))   # là où la panse monte encore de 13°
    P5 = super_arc(cx5, cy5, rx5, ry5t, kc, a5, 90)[0]
    t5 = unit(sub(P5[1], P5[0]))
    J5 = sub(P5[0], mul(t5, (P5[0][0]-xs5)/t5[0]))              # le départ, à plat, rejoint l'axe du fût
    L5 = sub(J5, mul(t5, 2.2*HF+12))
    g = fig('five', 0x35)
    sk = (g.sk().move(L5[0], L5[1], HF).line(P5[0][0], P5[0][1], HF).arc(cx5, cy5, rx5, ry5t, a5, 0, kc, QC(r=SF), p)
          .arc(cx5, cy5, rx5, ry5b, 0, -147, kc, QC(r=SF), p))
    st = g.stroke(sk, None, ('v', J5[0]-HF/2), None, hide='1')
    g.ball(st, 1, 'L', 0.95*br)
    under = (st.R[0][1], unit(sub(st.R[0][2], st.R[0][1])))    # bord inférieur du départ de la panse : le fût s'y arrête
    g.seg((J5[0], CAP), (J5[0], J5[1]), HF, 'h', under)
    g.bar(J5[0]-HF/2, 0.95*W5, CAP-HF/2, HF); g.abeak(0.95*W5, CAP, -1, 0.20*CAP, 'r')
    g.conge((J5[0]+HF/2, CAP-HF), (0, -1), (1, 0))                # INTAILLE v2 : congé où la barre rencontre le fût

    # 9 : panse en haut (deux pleins), le plein de droite descend et finit en crochet + goutte. 6 = 9 retourné.
    W9 = c_0+2*SF+0.02*W0; rx9 = (W9-SF)/2; ry9 = 0.31*CAP; cy9 = topc-ry9
    ryh = 0.30*CAP; rxh = rx9                                 # le crochet tourne sous la panse, sur le même axe

    def nine(g):
        g.stroke(g.sk().arc(W9/2, cy9, rx9, ry9, 0, 360, kc, QC(r=SF, l=SF), p).close())
        sk = (g.sk().move(W9-SF/2, cy9, SF).line(W9-SF/2, botc+ryh, SF)
              .arc(W9-SF/2-rxh, botc+ryh, rxh, ryh, 0, -148, kc, QC(r=SF), p))
        st = g.stroke(sk, None, 'h', None, hide='01')
        g.ball(st, 1, 'L', 0.95*br)
    g = fig('nine', 0x39, ('R', 'R')); nine(g)
    g = fig('six', 0x36, ('R', 'R')); g.pre = lambda q: (W9-q[0], CAP-q[1]); nine(g)

    # 7 : barre en délié + bec ; diagonale qui grossit en descendant.
    W7 = 392+0.7*SF
    g = fig('seven', 0x37)
    dg = g.taper((0.36*W7, 0), (W7-0.9*HF, CAP), 0.95*SF, 1.3*HF, 'h', 'h')
    g.seg((0, CAP-HF/2), (W7+40, CAP-HF/2), HF, 'v', dg.side('e'))
    g.abeak(0, CAP, -1, 0.22*CAP, 'l')
    C7 = (dg.xat(CAP-HF, 'w'), CAP-HF); g.conge(C7, (-1, 0), sub((dg.xat(0, 'w'), 0), C7))   # INTAILLE v2 : congé barre / diagonale
    if var('7') == 'barre':                                   # "variantes": {"7": "barre"} : une courte barre en délié, centrée sur la diagonale
        x7 = 0.36*W7+0.47*(0.64*W7-0.9*HF); l7 = 0.17*CAP+0.3*SF
        g.bar(x7-l7, x7+l7, 0.47*CAP, 1.7*HF)

    # 8 : deux anneaux qui partagent leur délié à la taille.
    W8 = c_0+2*SF; yw8 = 0.535*CAP
    g = fig('eight', 0x38, ('R', 'R'), W8/2)
    g.stroke(g.sk().arc(W8/2, (topc+yw8)/2, 0.90*(W8-SF)/2, (topc-yw8)/2, 0, 360, kc, QC(r=0.92*SF, l=0.92*SF), p).close())
    g.stroke(g.sk().arc(W8/2, (yw8+botc)/2, (W8-SF)/2, (yw8-botc)/2, 0, 360, kc, QC(r=SF, l=SF), p).close())

    # ======================================================================== PONCTUATION
    pun = lambda name, uni, sb=(0.8, 0.8), ax=None: G(name, uni, 'punct', sb, ax)
    rp = 0.40*S+24; dd = 2*rp
    g = pun('period', 0x2E); g.dot(rp, rp-4, rp, KC)
    g = pun('colon', 0x3A); g.dot(rp, rp-4, rp, KC); g.dot(rp, X-rp, rp, KC)

    def comma(g, dy=0.0, rot=None):
        """Point rond + queue en coin, tangente au point."""
        g.pre = rot
        c, rr = (rp, rp-4+dy), rp
        tip_r, tip_l = (0.30*dd, -0.98*dd+dy), (0.14*dd, -0.98*dd+dy)
        v = sub(c, tip_r); L = math.hypot(*v); al = math.asin(rr/L); base = math.atan2(v[1], v[0])
        tx = (tip_r[0]+math.sqrt(L*L-rr*rr)*math.cos(base-al), tip_r[1]+math.sqrt(L*L-rr*rr)*math.sin(base-al))
        g.dot(c[0], c[1], rr, KC)
        g.poly([tip_l, tip_r, tx, (c[0]-0.15*dd, c[1])])
    half = lambda cx_, cy_: (lambda q: (2*cx_-q[0], 2*cy_-q[1]))
    yq = CAP-dd+4
    g = pun('comma', 0x2C); comma(g)
    g = pun('semicolon', 0x3B); comma(g); g.dot(rp, X-rp, rp, KC)
    g = pun('quoteright', 0x2019, (0.6, 0.6)); comma(g, yq)
    g = pun('quoteleft', 0x2018, (0.6, 0.6)); comma(g, yq, half(rp, yq+rp-4-0.45*dd))
    stepq = dd+0.5*rp
    g = pun('quotedblright', 0x201D, (0.6, 0.6)); comma(g, yq)
    g.pre = lambda q: (q[0]+stepq, q[1]); comma(g, yq, g.pre)
    g = pun('quotedblleft', 0x201C, (0.6, 0.6)); r1 = half(rp, yq+rp-4-0.45*dd); comma(g, yq, r1)
    comma(g, yq, lambda q: (r1(q)[0]+stepq, r1(q)[1]))
    wq_ = 0.75*S+10
    g = pun('quotesingle', 0x27, (0.6, 0.6)); g.taper((wq_/2, CAP), (wq_/2, 0.62*CAP), wq_, 1.2*H, 'h', 'h')
    g = pun('quotedbl', 0x22, (0.6, 0.6))
    for i in (0, 1): g.taper((wq_/2+i*1.7*wq_, CAP), (wq_/2+i*1.7*wq_, 0.62*CAP), wq_, 1.2*H, 'h', 'h')

    g = pun('exclam', 0x21, (1.0, 1.0)); g.taper((rp, CAP), (rp, 0.30*CAP), 1.08*SC, 1.3*H, 'h', 'h'); g.dot(rp, rp-4, rp, KC)

    # ? : goutte, tour en délié puis en plein, contre-courbe en délié, petit fût ; point.
    Wq = 300+0.7*S; rxq = (Wq-0.9*S)/2; ryq = 0.245*CAP; cxq = 0.9*S/2+rxq*0.98; cyq = topc-ryq
    ry2q = 0.07*CAP; rx2q = 0.16*rxq
    g = pun('question', 0x3F, (0.7, 0.7), ax=cxq-rx2q)
    sk = (g.sk().arc(cxq, cyq, rxq, ryq, 150, -90, k, QC(r=0.92*SC), p)
          .arc(cxq, cyq-ryq-ry2q, rx2q, ry2q, 90, 180, k, QC(), p).line(cxq-rx2q, 0.27*CAP, HC))
    st = g.stroke(sk, None, None, 'h', hide='0'); g.ball(st, 0, 'L', 0.92*br)
    g.dot(cxq-rx2q, rp-4, rp, KC)

    th = 0.40*S+8
    # AXE DES CHIFFRES : le milieu de leur hauteur. Tirets, moins, + = × s'y centrent, comme # et % ; hyphen.bdc (APRES) est
    # le trait d'union collé à une minuscule, au milieu des minuscules.
    axe = 0.5*CAP
    g = pun('hyphen', 0x2D, (0.7, 0.7)); g.bar(0, 0.50*X, axe, th)
    g = pun('hyphen.bdc', None, (0.7, 0.7)); g.bar(0, 0.50*X, 0.44*X, th)
    g = pun('endash', 0x2013, (0.5, 0.5)); g.bar(0, 500, axe, th)
    g = pun('emdash', 0x2014, (0.3, 0.3)); g.bar(0, 900, axe, th)

    g = pun('periodcentered', 0xB7); g.dot(rp, 0.44*X, rp, KC)
    rdg = 0.105*CAP+0.10*S; wdg = 1.6*H                           # degré : un anneau fin (le trait du + et du tiret)
    g = pun('degree', 0xB0, (0.6, 0.9)); g.ring(rdg+wdg/2, CAP-rdg-wdg/2, rdg, rdg, wdg, k)
    g = pun('slash', 0x2F, (0.3, 0.3)); g.diag((0, 0.4*DSC), 'l', (0.42*X+0.3*S, ASC), 'r', 0.30*S+8, ('h', 0.4*DSC), ('h', ASC))
    # Le trait des signes : celui du trait d'union (0,4 plein + 8), pour les tirets, + = × et les barres du #. Ils
    # étaient dessinés avec un délié (1,6 à 1,7 délié : 35 u au plus gras, pour des pleins de 186) et disparaissaient à
    # côté des lettres grasses. Un signe fait d'horizontales n'a pas de plein à lui : il lui faut un trait qui grossit
    # avec la graisse, le même pour tous.
    lp = 0.74*X; tp = th
    g = pun('minus', 0x2212, (0.7, 0.7)); g.bar(0, lp, axe, tp)
    g = pun('plus', 0x2B, (0.7, 0.7)); g.bar(0, lp, axe, tp); g.stem(lp/2-tp/2, axe-lp/2, axe+lp/2, tp, at='l')
    g = pun('equal', 0x3D, (0.7, 0.7)); g.bar(0, lp, axe+0.13*X, tp); g.bar(0, lp, axe-0.13*X, tp)
    # --- × # % @ & : les signes des noms et des prix, avec la plume de la police — plein sur ce qui descend et sur
    # les flancs des rondes, délié sur ce qui monte et sur les horizontales. Les pleins des cinq signes sont ceux des
    # capitales (SC), leurs déliés aussi : quand la graisse monte, ce sont les largeurs qui s'adaptent.
    sx_ = 0.36*lp
    g = pun('multiply', 0xD7, (0.7, 0.7))                       # × : le + tourné, même trait
    g.seg((0, axe-sx_), (2*sx_, axe+sx_), tp); g.seg((0, axe+sx_), (2*sx_, axe-sx_), tp)
    # # : deux fûts penchés en plein, deux barres dans le trait du signe =.
    pn_ = 0.15*CAP; en_ = 0.30*CAP+0.30*SC                    # fûts écartés comme ceux de la référence
    Wn_ = 0.26*CAP+pn_+en_+1.1*SC; xn_ = 0.5*(Wn_-pn_-en_)
    g = pun('numbersign', 0x23, (0.6, 0.6))
    for x_ in (xn_, xn_+en_): g.diag((x_, 0), 'c', (x_+pn_, CAP), 'c', SC, ('h', 0.0), ('h', CAP))
    for y_ in (0.5*CAP-0.5*en_, 0.5*CAP+0.5*en_): g.bar(0, Wn_, y_, tp)
    # % : deux petits zéros hauts (pleins sur les flancs, ils s'élargissent avec la graisse) et une barre oblique en
    # délié — le trait de la barre oblique —, dans le couloir entre eux.
    ryp_ = 0.275*CAP-HC/2; rxp_ = 0.085*CAP+0.33*S; lp_ = 2*rxp_+SC
    dp_ = 0.26*CAP; Wp_ = 2*lp_+dp_-0.02*CAP
    g = pun('percent', 0x25, (0.6, 0.6))
    for cx_, cy_ in ((0.5*lp_, CAP+ovc-HC/2-ryp_), (Wp_-0.5*lp_, -ovc+HC/2+ryp_)):
        g.stroke(g.sk().arc(cx_, cy_, rxp_, ryp_, 0, 360, kc, QC(r=SC, l=SC), p).close())
    g.diag((0.5*(Wp_-dp_), 0), 'c', (0.5*(Wp_+dp_), CAP), 'c', 0.30*S+8, ('h', 0.0), ('h', CAP))
    # @ : un a à un étage (panse à plein gauche, fût), dont le fût tourne sous la lettre en délié, remonte à droite et
    # l'entoure d'un seul geste : pleins sur les deux flancs, déliés en haut et en bas. Quatre pleins se suivent dans
    # la largeur : c'est elle qui grandit avec la graisse.
    Wat = 0.87*CAP+2.45*S; hat, bat = 0.97*CAP, 0.55*DSC
    cya = 0.5*(hat+bat); Rya = 0.5*(hat-bat)-HC/2
    xla, xra = SC/2, Wat-SC/2                                  # axes des deux flancs du grand tour
    # Le blanc entre le fût du a et le grand tour se juge EN HAUT du fût, là où le tour se referme vers lui (il tombait à
    # 9 u au plus gras) : retour plus large, signe élargi d'autant, fût arrêté un quart de plein sous le haut de la panse.
    r2x = 0.070*CAP+0.58*S; xsa = xra-2*r2x                    # le fût du a ; r2x : demi-largeur du retour sous la lettre
    rya_ = 0.255*(hat-bat)-HC/2; rxa_ = 0.5*(xsa-1.5*SC-(0.19*CAP-0.35*S))
    g = pun('at', 0x40, (0.6, 0.6))
    g.stroke(g.sk().arc(xsa-rxa_, cya, rxa_, rya_, 0, 360, kc, QC(l=SC), p).close())
    g.stroke(g.sk().move(xsa, cya+rya_+HC/2-0.25*SC, SC).line(xsa, cya, SC)
             .arc(xsa+r2x, cya, r2x, 0.80*rya_, 180, 360, kc, QC(l=SC, r=SC), p)
             .arc(0.5*(xla+xra), cya, 0.5*(xra-xla), Rya, 0, 300, kc, QC(r=SC, l=SC), p), None, 'h', None)
    # & : un seul geste (signes.py). La jambe, qui descend vers la droite, est le plein ; elle entre tangente dans la
    # boucle du haut (plein à gauche, délié en haut et à droite), dont sort la traverse en délié ; la panse du bas a
    # son plein à gauche ; le bras monte en délié et finit par un plein interrompu, comme les courbes des capitales.
    He = topc-botc
    rxb_e = 0.60*rx_O+0.10*SC; rxt_e = 0.40*rx_O+0.05*SC       # les panses s'élargissent avec le plein (sinon son bord se replie)
    panse_e = (SC/2+rxb_e, botc+0.270*He, rxb_e, 0.270*He)
    boucle_e = (SC/2+rxb_e+0.06*He, topc-0.192*He, rxt_e, 0.192*He)
    pied_e = (SC/2+2.42*rxb_e+0.30*SC, 0.0)                  # le pied s'écarte quand la jambe grossit : le bras reste visible
    t1e, t2e, b1e = signes.esperluette(pied_e, boucle_e, panse_e, kc)
    pb_, tb_ = signes.sur_ovale(panse_e, kc, -32.0, 1); lb_ = 0.25*He+0.55*SC
    g = pun('ampersand', 0x26, (0.6, 0.5))
    g.stroke(g.sk().move(pied_e[0], pied_e[1], SC)
             .arc(*boucle_e, t1e, 90.0, kc, {180: 0.92*SC, 270: SC, 90: HC, 0: HC}, p)
             .arc(*boucle_e, 90.0, t2e, kc, {90: HC, 0: 1.5*HC, 270: 1.5*HC, 180: HC}, p)
             .arc(*panse_e, b1e, 328.0, kc, {90: 1.5*HC, 180: 0.94*SC, 270: HC, 0: 2.0*HC}, p)
             .line(pb_[0]+lb_*tb_[0], pb_[1]+lb_*tb_[1], flC), None, 'h', None)
    g = G('Euro', 0x20AC, 'fig', (0.5, 0.45))                 # € : un C étroit et deux barres en délié
    rxE = 0.80*rx_C; cxE = 0.22*rx_C+SC/2+rxE
    g.stroke(g.sk().arc(cxE, cyc, rxE, ryc, 30, 270, kc, QC(r=flC, l=SC), p).arc(cxE, cyc, rxE, ryc, 270, 328, kc, QC(r=0.6*flC), p))
    for yy in (0.57*CAP, 0.43*CAP): g.bar(0, cxE+0.30*rxE, yy, 1.25*HC)

    cyp = (ASC+0.55*DSC)/2; ryp = (ASC-0.55*DSC)/2/math.sin(math.radians(64)); rxp = 0.20*X+0.5*S
    g = pun('parenleft', 0x28, (0.7, 0.4)); g.stroke(g.sk().arc(rxp+S*0.4, cyp, rxp, ryp, 116, 244, k, Q(l=0.8*S), p))
    g = pun('parenright', 0x29, (0.4, 0.7)); g.stroke(g.sk().arc(-S*0.4, cyp, rxp, ryp, 64, -64, k, Q(r=0.8*S), p))

    wg = 0.22*S+10; hg = 0.46*X; dep = 0.26*X; ymg = 0.47*X; stepg = 0.26*X+0.6*wg
    vd = (0.0, 1.0)
    def chevron(g, xtip, xopen):
        g.zigw([(xopen, ymg+hg/2), (xtip, ymg), (xopen, ymg-hg/2)], [wg, wg], 'c', 'c', vd)
    g = pun('guillemotleft', 0xAB, (0.6, 0.6)); chevron(g, 0, dep); chevron(g, stepg, stepg+dep)
    g = pun('guillemotright', 0xBB, (0.6, 0.6)); chevron(g, dep, 0); chevron(g, stepg+dep, stepg)
    g = pun('space', [0x20, 0xA0], None); g.width = 200+0.25*S

    # ======================================================================== ACCENTS
    # INTAILLE — signature 2 : l'accent est un COUP DE BURIN, un triangle effilé COUCHÉ (34°), plein en haut, pointe vers
    # la lettre (choix « B » de la personne). Le plein vaut 0,8 fût (règle 12 : aigu et grave 0,78) et NE se réduit PAS
    # sur les capitales : seule la hauteur se réduit (sc). La pointe s'arrête au délié (1,25 H) : presque une pointe dans
    # le Titre, une petite coupe dans le Texte. Grave : le même en miroir. Circonflexe : deux triangles pleins au sommet,
    # coupés à la VERTICALE sur l'axe : ils se joignent en pointe (coupés à l'horizontale, à 34°, ils faisaient un
    # long toit plat en gras), au même angle. Tréma et cédille : ceux de la base (point rond choisi).
    ANG_ACC = math.radians(34.0)

    def marks(sfx, base_y, sc, ok):
        ha = 0.25*X*sc; y0 = base_y+0.115*X; wt, wn = 0.80*S, 1.25*H
        dxa = ha/math.tan(ANG_ACC)
        g = G('acute'+sfx, 0xB4 if ok else None, 'mark'); g.taper((0, y0), (dxa, y0+ha), wn, wt)
        g = G('grave'+sfx, 0x60 if ok else None, 'mark'); g.taper((dxa, y0), (0, y0+ha), wn, wt)
        wc = 0.65*S; hc = 0.9*ha; Wc = 2*hc/math.tan(ANG_ACC)
        g = G('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=Wc/2)
        g.taper((0, y0), (Wc/2, y0+hc), wn, wc, c1='v'); g.taper((Wc, y0), (Wc/2, y0+hc), wn, wc, c1='v')
        rdi = (0.30*S+17)*sc; gap = 0.20*X*sc+0.5*rdi
        g = G('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=rdi+gap/2+rdi*0)
        g.dot(rdi, y0+rdi+0.03*X, rdi, KC); g.dot(rdi+gap+rdi, y0+rdi+0.03*X, rdi, KC)
        g.ax = rdi+(gap+rdi)/2
    marks('', X, 1.0, True); marks('.case', CAP, 0.86, False)
    g = G('cedilla', 0xB8, 'mark', ax=0.0)
    rxc, ryc_ = 0.11*X+0.2*S, 0.085*X
    g.seg((0, 6), (0, -0.05*X), H, 'h', 'h')
    g.stroke(g.sk().arc(-0.02*X, -0.05*X-ryc_+H/2, rxc, ryc_, 100, -125, k, Q(r=0.5*S+4), p))

    g = G('.notdef', None, 'uc'); g.stem(0, 0, CAP, 420, at='l')
    return C.glyphs
