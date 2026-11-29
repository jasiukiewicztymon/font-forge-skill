"""course.py — une linéale « de course » : formes tendues, rondes en superellipse, bouts à plat coupés en biais.

Dessin original. La charpente (hauteurs, largeurs de lettres, rondeur, bouts à plat) est RELEVÉE sur une police de
base libre avec analyse.py (fichier "base" du style) ; rien n'est copié d'un contour.

Le vocabulaire du style, en primitives :
  * RONDE = superellipse (un « squircle ») : haut et bas presque plats, virages serrés.
  * BRAS = toute courbe ouverte finit par un bras droit, à plat (c e s a r f t j g 2 3 5 6 9 C G S J).
  * COUPE DE VITESSE = tout bout LIBRE d'un trait horizontal est coupé en biais, toujours dans le même sens ( / ) :
    barres du E F L T Z, bras, traits d'union, points (des parallélogrammes). En version penchée, la coupe
    s'incline avec la lettre.
  * JONCTION PINCÉE = là où une arche ou une panse entre dans un fût, le trait s'amincit (léger piège à encre) :
    les jonctions restent claires en petit corps.
  * Le trait est uniforme partout ailleurs. La pente est appliquée au squelette avant la plume.
Deux réglages du même dessin : Texte (étroit, droit, jonctions bien pincées, l à pied) et Titre (large, penché).
"""
import json, math, os
from pen import (F, Sk, Stroke, Line, KC, add, sub, mul, cross, dot, unit, left, dist, line_x, super_arc,
                 oval_contour)
import glyphs as G0
from glyphs import Glyph, s_geometry, _diag_geom, COMPOSITES, angle_tangente
import variantes
import signes

lerp = lambda a, b, t: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
# Variantes de lettres : {lettre: {nom: description}}. La PREMIÈRE entrée est la forme par défaut de ces recettes ;
# le style en choisit une autre avec "variantes": {"a": "un-etage"} (python3 aide.py variantes <style>.json).
VARIANTES = {
    'a': {'deux-etages': "fût et épaule qui finit en bras à plat, petite panse à toit plat pincée dans le fût",
          'un-etage': "la panse et le fût du d, arrêté à la hauteur d'x (même rond carré pincé que b d p q)"},
    'g': {'simple': "la panse et le fût du q, qui finit sous la ligne par un crochet à plat",
          'deux-etages': "un œil en rond carré, une oreille qui est un bras à plat, un lien à gauche, une boucle fermée large et plate"},
    'y': {'queue-droite': "le trait de droite file tout droit jusqu'à la ligne des descendantes",
          'queue-courbe': "le trait de droite tourne à gauche sous la ligne : le crochet à plat du j"},
    'l': {'droit': "un fût nu, de la ligne de base à l'ascendante",
          'pied': "le fût tourne sur la ligne et finit par un bras à plat (ne se confond plus avec I ni avec 1)"},
    'I': {'baton': "un fût nu",
          'empattements': "le fût entre deux bras à plat, en haut et en bas (ne se confond plus avec l ni avec 1)"},
    '0': {'plein': "un rond carré", 'barre': "le rond carré, un peu élargi, traversé par une barre oblique cachée dans l'anneau à ses deux bouts",
          'pointe': "le rond carré avec un point (le parallélogramme du i) au centre"},
    '7': {'simple': "un bras et une diagonale", 'barre': "la diagonale porte un court bras à mi-hauteur"},
    't': {'crochet': "le fût tourne sur la ligne et repart vers la droite", 'droit': "un fût droit coupé net sur la ligne : une croix"},
    'R': {'jambe-droite': "une diagonale droite, de la panse au pied", 'jambe-courbe': "la jambe sort de la panse à l'horizontale, tourne et descend droit"},
    '4': {'ouvert': "la diagonale monte seule ; le fût, court, ne la touche pas", 'ferme': "la diagonale rejoint le haut d'un fût entier"},
    '1': {'drapeau': "un fût et un drapeau", 'pied': "le fût et le drapeau, posés sur un bras (ne se confond plus avec l)"},
}
# côtés ouverts que check.py mesure (g = gauche, d = droite) : une ouverture ne doit pas devenir une fente
OUVERTURES = {'a': 'gm', 'e': 'dm', 's': 'gdm', 'c': 'd', 'g': 'm', 'S': 'gdm', 'C': 'd', 'G': 'dm', 'two': 'g', 'three': 'gm',
              'five': 'gdm', 'six': 'dm', 'nine': 'gm'}
_BASES = {}


# LE TRAIT D'UNION SUIT CE QU'IL ACCOMPAGNE. Les tirets (- – —) et le moins sont centrés sur l'AXE DES CHIFFRES, le milieu
# de leur hauteur, avec + = × et le milieu de # : seul, entre deux chiffres ou entre deux capitales, un tiret se lit
# centré. Collé à une minuscule (peut-être, Jean-Luc), le trait d'union redescend au milieu des minuscules : hyphen.bdc,
# posé par build.py (APRES, feature calt) — le pendant de CONTEXTUELLES, qui regarde la lettre d'avant.
APRES = [('hyphen', 'a b c d e f g h i j k l m n o p q r s t u v w x y z oe', 'hyphen.bdc')]


class Ctx(G0.Ctx):
    def __init__(self, P, w, slant=0.0):
        super().__init__(P, w, slant)
        self.k = P.get('roundness', 0.72); self.kc = P.get('roundness_uc', self.k)
        self.wd = P.get('width', 1.0)                         # largeur des contre-formes, par rapport à la base
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), P['base'])
        self.base = _BASES.setdefault(path, json.load(open(path)))
        self.cdir = unit((math.tan(math.radians(P.get('cut_angle', 8.0)))+self.t, 1.0))   # coupe de vitesse
        self.joint = P.get('joint', 0.45)                     # largeur du trait au fond d'une jonction (x trait)
        self.jp = P.get('joint_p', 1.0)
        self.hw, self.hW = self.w/2/self.cos, self.W/2/self.cos   # demi-largeurs horizontales d'un fût
        self.l_tail = P.get('l_tail', False)
        self.gp = P.get('pont', (0.28, 12.0))[0]*self.w+P.get('pont', (0.28, 12.0))[1]   # largeur d'un pont de pochoir
        # le pont d'une ARCHE (n h m r) est plus étroit : large comme les autres, l'arche se détache trop et n se lit « ı ı »
        self.gj = P.get('pont_arche', (0.30, 14.0))[0]*self.w+P.get('pont_arche', (0.30, 14.0))[1]

    def wid(self, ch, ns=2.0):
        """Largeur d'encre d'une lettre : celle de la base, où les `ns` traits verticaux prennent notre épaisseur ;
        les contre-formes sont multipliées par `width` et cèdent un peu quand la graisse monte."""
        b = self.base; cap = ch.isupper() or ch.isdigit()
        pv = b['plume_V'] if cap else b['plume_v']; s = self.W if cap else self.w; d = self.dW if cap else self.dw
        plaque = 1.15 if ch.isdigit() else 1.0                # CHIFFRES DE PLAQUE : les contre-formes des chiffres, plus larges
        return ns*s+(b['lettres'][ch]['l']-ns*pv)*self.wd*plaque-0.5*max(ns-1, 0.5)*d

    def glyph(self, name, uni=None, case='lc', sb=('S', 'S'), ax=None, lref=None):
        g = CGlyph(self, name, uni, case, sb, ax, lref)
        self.glyphs[name] = g
        return g


class CGlyph(Glyph):
    cap = property(lambda self: self.case in ('uc', 'fig'))

    def cutat(self, p):
        """Coupe de vitesse passant par le point p (donné dans l'espace droit)."""
        return (self.f(p), self.C.cdir)

    def arm(self, x0, x1, y, w=None, free='r', hide=''):
        """Barre horizontale. `free` : bouts libres ('l', 'r', 'lr'), coupés en biais ; les autres sont coupés
        le long d'un fût ('v') — à cacher dans le trait qui les reçoit."""
        w = self.C.w if w is None else w
        return self.seg((x0, y), (x1, y), w, self.cutat((x0, y)) if 'l' in free else 'v',
                        self.cutat((x1, y)) if 'r' in free else 'v', hide)

    def ring(self, cx, cy, rx, ry, w, k, pochoir=True, pont=None, xp=None):
        """SIGNATURE « POCHOIR » : un anneau est ouvert par UN seul pont, large de gp (une fonction linéaire du trait),
        posé HORS DE L'AXE, en haut à droite (vers 1 h sur un cadran) : son milieu est à X_PONT du demi-axe à droite du
        centre, là où le toit commence à tourner. Les deux bords du pont sont parallèles : tous deux suivent la normale
        à la courbe au milieu du pont, ce qui les penche un peu vers la droite, comme les coupes de vitesse. Plus loin,
        dans le coin même du rond carré, le virage est trop serré en gras : la coupe oblique y faisait des cornes.
        pont='bas' pour une lettre retournée (6 = 9) : le pont revient en haut à droite après le retournement.
        xp = la place du pont pour une contre-forme SOUDÉE à droite (le fût du E de Œ, le e de œ, le fût du a de @), une
        constante par lettre (une place qui changerait avec la graisse ne s'interpolerait plus) : entre le pont et la
        soudure, il reste au moins un trait, pas un éclat. Œ : plus près de l'axe (0,15). œ et @ n'ont pas cette place
        à droite dès les graisses moyennes : leur pont passe en miroir, en haut à gauche (−0,45, vers 11 h)."""
        gp = self.C.gp
        if not pochoir: return super().ring(cx, cy, rx, ry, w, k)
        if pont == 'bas':                                            # lettre retournée (6 = 9) : bas gauche avant le retournement
            a_c = ang_x(cx, cy, rx, ry, k, cx-X_PONT*rx, 180.1, 269.9)
        else:
            xp = X_PONT if xp is None else xp
            a_c = ang_x(cx, cy, rx, ry, k, cx+xp*rx, 0.1, 89.9) if xp > 0 else ang_x(cx, cy, rx, ry, k, cx+xp*rx, 90.1, 179.9)
        Pc, T = ring_point(cx, cy, rx, ry, k, a_c)                  # milieu du pont et tangente (sens des angles croissants)
        N = (-T[1], T[0])                                            # la normale : la direction des deux bords
        E1, E0 = add(Pc, mul(T, gp/2)), sub(Pc, mul(T, gp/2))       # où chaque bord croise l'axe du trait
        a1 = ang_ligne(cx, cy, rx, ry, k, E1, N, a_c, a_c+80.0)     # le trait repart après le pont...
        a0 = ang_ligne(cx, cy, rx, ry, k, E0, N, a_c-80.0, a_c)     # ... fait le tour et revient avant lui
        # Une coupe imposée demande un bout DROIT : l'arc s'arrête avant chaque bord et finit par un segment tangent
        # jusqu'au bord. Le segment doit porter TOUTE la coupe : si les bords de l'arc (dedans et dehors) atteignent
        # déjà la ligne de coupe, ils la dépassent en écharde.
        # - Du côté du milieu du toit, le segment part toujours du sommet (90°, ou 270° pour une lettre retournée) : le
        #   toit est presque plat jusqu'au pont (moins de 4 u d'écart), et toutes les graisses ont ainsi les mêmes
        #   morceaux de courbe (le moteur coupe un arc à chaque quart de tour).
        # - De l'autre côté, l'arc recule juste assez (un angle trouvé par dichotomie, qui varie sans à-coup avec la
        #   graisse : la police s'interpole fidèlement) pour que ses deux bords restent du bon côté de la ligne.
        def marge(E, a_edge, sgn, dlt):
            keep = 1.0 if cross(N, sub(ring_point(cx, cy, rx, ry, k, a_edge+sgn*15.0)[0], E)) > 0 else -1.0
            Pq, Tq = ring_point(cx, cy, rx, ry, k, a_edge+sgn*dlt); Lq = (-Tq[1], Tq[0])
            return min(keep*cross(N, sub(add(Pq, mul(Lq, e*w/2)), E)) for e in (1, -1))-3.0

        def recul(E, a_edge, sgn):
            lo, hi = 2.0, 40.0
            if marge(E, a_edge, sgn, lo) >= 0: return a_edge+sgn*lo
            for _ in range(40):
                m = (lo+hi)/2
                if marge(E, a_edge, sgn, m) >= 0: hi = m
                else: lo = m
            return a_edge+sgn*hi
        sommet = 270.5 if pont == 'bas' else 90.5
        if a_c < sommet:                           # pont à droite du sommet : le bord 1 est du côté du sommet
            b1, b0 = sommet, recul(E0, a0, -1)
        else:                                      # pont à gauche du sommet (œ @) : c'est le bord 0
            b1, b0 = recul(E1, a1, 1), sommet-0.0
        P1, T1 = ring_point(cx, cy, rx, ry, k, b1); P0, T0 = ring_point(cx, cy, rx, ry, k, b0)
        S1 = sub(P1, mul(T1, cross(N, sub(P1, E1))/cross(N, T1)))
        S0 = sub(P0, mul(T0, cross(N, sub(P0, E0))/cross(N, T0)))
        sk = self.sk(); sk.move(*S1); sk.line(*P1); sk.arc(cx, cy, rx, ry, b1, b0+360.0, k); sk.line(*S0)
        fd = lambda P: (self.f(P), unit(sub(self.f(add(P, N)), self.f(P))))
        return self.stroke(sk, w, fd(S1), fd(S0))

    def spot(self, cx, cy, l, h):
        """Point : un parallélogramme (barre très courte, deux coupes de vitesse)."""
        return self.seg((cx-l/2, cy), (cx+l/2, cy), h, self.cutat((cx-l/2, cy)), self.cutat((cx+l/2, cy)))

    def path(self, items, w=None, t0=None, t1=None, c0=None, c1=None, hide=''):
        """Un trait d'un seul geste. items : ('M', x, y[, largeur]) départ, ('L', x, y[, largeur]) droite,
        ('A', cx, cy, rx, ry, a0, a1[, k[, options]]) arc d'ovale — dans l'ordre du tracé, espace droit.
        t0 / t1 = x où finit le BRAS du début / de la fin : le trait est prolongé tout droit jusque-là et reçoit
        une coupe de vitesse. Sinon c0 / c1 : 'h', 'v', (point, direction) ou rien (coupe perpendiculaire)."""
        C = self.C; w = C.w if w is None else w
        kd = C.kc if self.cap else C.k
        sk = self.sk(); cd = C.cdir
        need = lambda T: (w/2)*abs(dot(cd, T))/max(abs(cross(cd, T)), 0.25)+2.0
        kof = lambda it: it[7] if len(it) > 7 and it[7] else kd

        def reach(it, end, x):
            """Longueur du bras pour que son axe finisse en x (espace droit) ; au moins ce que la coupe demande."""
            Q = super_arc(it[1], it[2], it[3], it[4], kof(it), it[5], it[6])
            p, d = (Q[0][0], sub(Q[0][0], Q[0][1])) if end == 0 else (Q[-1][3], sub(Q[-1][3], Q[-1][2]))
            d = unit(d)
            return (x-p[0])/d[0] if abs(d[0]) > 0.2 else 0.0
        items = list(items)
        if items[0][0] == 'M':
            sk.move(*items[0][1:]); items = items[1:]
        elif t0 is not None:
            it = items[0]
            P = super_arc(it[1], it[2], it[3], it[4], kof(it), it[5], it[6])[0]
            p0, p1 = self.f(P[0]), self.f(P[1]); T = unit(sub(p0, p1))          # vers l'arrière
            start = add(p0, mul(T, max(need(T), reach(it, 0, t0))))
            sk.moveF(start).lineF(p0); c0 = (start, cd)
        for it in items:
            if it[0] == 'L': sk.line(*it[1:])
            else: sk.arc(it[1], it[2], it[3], it[4], it[5], it[6], kof(it), **(it[8] if len(it) > 8 else {}))
        if t1 is not None:
            s_ = sk.segs[-1]; T = unit(sub(s_[-1], s_[-2]))
            end = add(sk.cur, mul(T, max(need(T), reach(items[-1], 1, t1))))
            sk.lineF(end); c1 = (end, cd)
        return self.stroke(sk, w, c0, c1, hide)

    def taper(self, p0, p1, w0, w1, c0='perp', c1='perp'):
        """Trait droit dont la largeur passe de w0 à w1 (virgule, accents)."""
        a, b = self.f(p0), self.f(p1)
        ln = Line(a, b, w0, w1, self._cut(c0, a), self._cut(c1, b))
        self.lines.append(ln); self.skel.append(('L', a, b)); self.parts.append(('poly', ln.corners, []))
        return ln

    def zig_solve(self, pts, w, first='l', last='r', u=(1.0, 0.0)):
        """Géométrie d'une suite de diagonales à pointes partagées : (bouts, largeurs des plats)."""
        P = [self.f(q) for q in pts]; n = len(P); Fw = [w*1.1]*n
        for _ in range(12):
            geo = []
            for i in range(n-1):
                B = P[i] if i == 0 else add(P[i], mul(u, Fw[i]/2))
                T = P[i+1] if i == n-2 else sub(P[i+1], mul(u, Fw[i+1]/2))
                geo.append((B, first if i == 0 else 'r', T, last if i == n-2 else 'l'))
            es = [_diag_geom(B, a0, T, a1, w, u) for B, a0, T, a1 in geo]
            for j in range(1, n-1): Fw[j] = max(es[j-1][3], es[j][2])
        return geo, Fw


X_PONT = 0.45       # POCHOIR : le milieu du pont d'une contre-forme, à 0,45 du demi-axe à droite du centre (vers 1 h)


def ring_point(cx, cy, rx, ry, k, a):
    """Point du rond carré à l'angle a et sa tangente unitaire (dans le sens des angles croissants)."""
    Q = super_arc(cx, cy, rx, ry, k, a-10.0, a)[-1]
    return Q[3], unit(sub(Q[3], Q[2]))


def ang_ligne(cx, cy, rx, ry, k, P0, d, lo, hi):
    """Angle (entre lo et hi) où le rond carré croise la droite passant par P0 de direction d."""
    side = lambda a: cross(d, sub(ring_point(cx, cy, rx, ry, k, a)[0], P0))
    s_lo = side(lo)
    for _ in range(60):
        m = (lo+hi)/2
        if (side(m) > 0) == (s_lo > 0): lo = m
        else: hi = m
    return (lo+hi)/2


def ang_x(cx, cy, rx, ry, k, x, lo, hi):
    """Angle (entre lo et hi, degrés) où le rond carré passe à l'abscisse x : là où tombe une coupe du pochoir."""
    px = lambda a: super_arc(cx, cy, rx, ry, k, a-10.0, a)[-1][3][0]
    f_lo = px(lo)-x
    for _ in range(60):
        m = (lo+hi)/2
        if (px(m)-x > 0) == (f_lo > 0): lo = m
        else: hi = m
    return (lo+hi)/2


def tangent_angle(cx, cy, rx, ry, k, E, lo, hi):
    """Angle (entre lo et hi) où la tangente à l'ovale, parcouru dans le sens horaire, vise le point E."""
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


def build_glyphs(C):
    w, W, hw, hW = C.w, C.W, C.hw, C.hW
    X, CAP, ASC, DSC, ov, ovc = C.X, C.CAP, C.ASC, C.DSC, C.ov, C.ovc
    k, kc, dw, dW = C.k, C.kc, C.dw, C.dW
    G = C.glyph; wid = C.wid
    tc = math.tan(math.radians(C.P.get('cut_angle', 8.0)))    # avancée d'une coupe de vitesse, par unité de hauteur
    var = variantes.acces(C.P, VARIANTES, __name__)           # var('a') -> la forme choisie par le style (ou la forme par défaut)

    def JQ(side, s):
        """Largeurs d'un trait aux 4 cardinaux d'un ovale : uniforme, pincé du côté qui entre dans le fût."""
        d = {0: s, 90: s, 180: s, 270: s}; d[side] = C.joint*s
        return dict(wq=d, p=C.jp, oval=False)

    # ======================================================================== BAS DE CASSE
    top, bot = X+ov-w/2, -ov+w/2                              # axe du trait en haut et en bas d'une ronde
    cy = X/2; ry = (top-bot)/2
    dj = 0.10*w                                               # une jonction naît un peu à l'intérieur de l'axe du fût
    # --- approche. Le blanc d'un fût part de celui de la base, puis DIMINUE quand le trait grossit (sinon les gras
    # paraissent étirés) ; une ronde se serre plus qu'un fût, et de plus en plus en gras. Deux réglages par style,
    # donnés à la graisse la plus maigre et à la plus grasse : "sb_stem" (unités) et "sb_round" (part du fût).
    Lb = C.base['lettres']; ws = sorted(C.P['weights'].values()); tw = (w-ws[0])/(ws[-1]-ws[0])
    ap = C.base.get('approche', {})
    s0, s1 = C.P.get('sb_stem', [Lb['n']['g']*(0.55+0.45*C.wd)]*2); r0, r1 = C.P.get('sb_round', [0.62, 0.62])
    sbn = s0+(s1-s0)*tw; rr = r0+(r1-r0)*tw
    cap = ap['fut_cap']/ap['fut_bdc'] if ap else Lb['H']['g']/Lb['n']['g']         # capitales : rapport relevé sur la base
    C.sb_n = sbn
    C.sb = dict(lc_S=sbn, lc_R=sbn*rr, uc_S=sbn*cap, uc_R=sbn*cap*rr*1.04)

    # --- o : la ronde de référence.
    Wo = wid('o'); rx_o = (Wo-w)/2
    g = G('o', 0x6F, sb=('R', 'R'), ax=Wo/2); g.ring(Wo/2, cy, rx_o, ry, w, k)

    # --- n h m r u : fût + ARCHE. L'arche naît pincée dans le fût, tourne serré, redescend tout droit.
    Wn = wid('n'); ry_a = 0.44*X; cy_a = top-ry_a

    def arch(g, xs, xe, y_end=0.0, t1=None, pochoir=True):
        """Arche de l'axe du fût xs à l'axe du fût xe (ou, avec t1, un bras à plat jusqu'à x = t1)."""
        rx_ = (xe-xs-dj)/2
        # POCHOIR : l'arche ne part plus du fût. Elle commence par un toit droit, à un pont (gp) du bord du fût, coupé
        # parallèlement au fût (le pont reste ouvert à toutes les pentes), puis tourne et descend.
        x_p = xs+w/2+C.gj
        if not pochoir:                                        # l'arche qui naît d'une autre arche (2e du m) reste soudée
            return g.path([('A', xe-rx_, cy_a, rx_, ry_a, 180, 0, k, JQ(180, w)), ('L', xe, y_end)], c1='h', hide='0')
        if t1 is None:
            return g.path([('M', x_p, top), ('L', xe-rx_, top), ('A', xe-rx_, cy_a, rx_, ry_a, 90, 0, k), ('L', xe, y_end)],
                          c0='v', c1='h')
        return g.arm(x_p, t1, top, w, 'r')                     # r : le toit seul, un bras

    def n_like(g, ytop, Wtot=None):
        g.stem(w/2, 0, ytop, w); arch(g, w/2, Wn-w/2)
    g = G('n', 0x6E); n_like(g, X)
    g = G('h', 0x68); n_like(g, ASC)
    g = G('u', 0x75); g.pre = lambda q: (Wn-q[0], X-q[1])       # le u est un n retourné, SANS pont : avec son pont en
    g.stem(w/2, 0, X, w); arch(g, w/2, Wn-w/2, pochoir=False)     # bas à droite, il se lisait « ıı »

    Wm = wid('m', 3)
    g = G('m', 0x6D); g.stem(w/2, 0, X, w); arch(g, w/2, Wm/2); arch(g, Wm/2, Wm-w/2, pochoir=False)

    Wr = wid('r', 1)
    g = G('r', 0x72, sb=('S', 0.2)); g.stem(w/2, 0, X, w)
    xe_r = w/2+dj+2*0.62*(Wr-w/2-dj)                          # virage serré, puis bras à plat
    arch(g, w/2, xe_r, t1=Wr-0.5*w*tc)

    # --- b d p q g : fût + PANSE (un anneau pincé là où il traverse le fût).
    Wb = wid('b')

    def bowl(g, side, pont='haut'):
        """side = 180 : fût à gauche (b p) ; 0 : fût à droite (d q g)."""
        xl, xr = (w/2+dj, Wb-w/2) if side == 180 else (w/2, Wb-w/2-dj)
        cxb_, rxb_ = (xl+xr)/2, (xr-xl)/2
        # POCHOIR : UN pont, là où le fût continue (en haut pour b d, en bas pour p q g) : de ce côté, la panse finit
        # par un toit (ou un fond) droit, coupé parallèlement au fût à un pont de lui ; l'autre bout rejoint le fût sur
        # son axe. Deux ponts détachaient toute la panse : « d » se lisait « cl ».
        xs_ = w/2 if side == 180 else Wb-w/2                  # l'axe du fût
        cxb_ = (xs_+(Wb-w/2 if side == 180 else w/2))/2; rxb_ = abs(cxb_-xs_)
        xg_ = w+C.gp if side == 180 else Wb-w-C.gp
        sg_ = -1 if side == 180 else 1                         # sens du tour : horaire si le fût est à gauche
        if pont == 'haut':
            g.path([('M', xg_, top), ('L', cxb_, top), ('A', cxb_, cy, rxb_, ry, 90, 90+sg_*270, k)], w, c0='v')
        else:
            g.path([('A', cxb_, cy, rxb_, ry, 90-sg_*90, -90 if side == 180 else 270, k), ('L', xg_, bot)], w, c1='v')
    g = G('b', 0x62, sb=('S', 'R')); g.stem(w/2, 0, ASC, w); bowl(g, 180)
    g = G('p', 0x70, sb=('S', 'R')); g.stem(w/2, DSC, X, w); bowl(g, 180, 'bas')
    g = G('d', 0x64, sb=('R', 'S')); g.stem(Wb-w/2, 0, ASC, w); bowl(g, 0)
    g = G('q', 0x71, sb=('R', 'S')); g.stem(Wb-w/2, DSC, X, w); bowl(g, 0, 'bas')

    # --- g : deux formes, choisies par le style — "variantes": {"g": "deux-etages"} (voir VARIANTES en tête de fichier).
    if var('g') == 'deux-etages':
        # deux étages (la forme de la police de base) : un ŒIL en rond carré posé sur la hauteur d'x, dont le toit se
        # prolonge en OREILLE — un bras à plat, coupé en biais comme tous les bras ; une BOUCLE fermée, large et plate,
        # jusqu'aux descendantes ; un LIEN à gauche. Quatre traits à plat s'empilent : les trois blancs (œil, gorge,
        # boucle) cèdent chacun leur part quand le trait grossit, et le haut de la boucle remonte.
        Wg2 = wid('g')
        y_ob = 0.345*X+w/2                                    # axe du bas de l'œil : son bord bas reste à 0,345 X
        gorge = 92-0.75*dw                                    # le blanc entre l'œil et la boucle, de bout en bout
        y_bt = y_ob-w-gorge; y_bb = DSC-ov+w/2                # axes du haut et du bas de la boucle
        rx_oe = (0.85*Wg2-w)/2; cx_oe = 0.01*Wg2+w/2+rx_oe    # l'œil : 85 % de la largeur, calé à gauche
        rx_bg = (0.98*Wg2-w)/2; cx_bg = w/2+rx_bg             # la boucle : presque toute la largeur
        g = G('g', 0x67, sb=('R', 0.5), ax=cx_oe)
        g.ring(cx_oe, (top+y_ob)/2, rx_oe, (top-y_ob)/2, w, k)
        g.ring(cx_bg, (y_bt+y_bb)/2, rx_bg, (y_bt-y_bb)/2, w, k)
        # le lien : un demi-ovale, du point bas de l'œil au sommet de la boucle, tangent aux deux (bouts cachés). C'est
        # le virage le plus serré de l'alphabet : il est plus rond que les rondes (tension entre le cercle et le rond
        # carré), sinon son bord intérieur se replie en gras et la police ne s'interpole plus (écart de 2,1 à 2,5 u).
        y_ln = (y_ob+y_bt)/2; x_ln = 0.12*Wg2+w/2; k_ln = KC+0.3*(k-KC)     # x_ln : axe de son flanc gauche
        g.stroke(g.sk().arc(cx_oe, y_ln, cx_oe-x_ln, (y_ob-y_bt)/2, 90, 180, k_ln)
                 .arc(cx_bg, y_ln, cx_bg-x_ln, (y_ob-y_bt)/2, 180, 270, k_ln), w, hide='01')
        g.arm(cx_oe, Wg2-0.5*w*tc, top, w, 'r', hide='0')     # l'oreille : le toit de l'œil, prolongé à plat jusqu'au bord droit
        C.apertures['gorge du g'] = gorge
    else:
        # simple (défaut) : la panse et le fût du q ; le fût finit par un crochet à plat sous la panse.
        ry_g = 0.20*X+0.25*w; rx_g = 0.46*(Wb-w)
        g = G('g', 0x67, sb=('R', 'S')); bowl(g, 0, 'bas')
        g.path([('M', Wb-w/2, X), ('L', Wb-w/2, DSC+w/2+ry_g), ('A', Wb-w/2-rx_g, DSC+w/2+ry_g, rx_g, ry_g, 0, -90)],
               c0='h', t1=0.07*Wb+0.5*w*tc)

    # --- a : deux formes, choisies par le style — "variantes": {"a": "un-etage"} (voir VARIANTES en tête de fichier).
    if var('a') == 'un-etage':
        # un étage : la panse du d (le même rond carré, pincé là où il entre dans le fût) et son fût, arrêté à la
        # hauteur d'x et coupé à plat comme celui du q.
        g = G('a', 0x61, sb=('R', 'S'), ax=Wb/2)
        g.stem(Wb-w/2, 0, X, w); bowl(g, 0)
    else:
        # deux étages (défaut) : fût + épaule qui finit en bras à plat ; petite panse à toit plat, pincée dans le fût.
        Wa = 0.95*wid('a'); xax = Wa-w/2
        rx_s = 0.40*(Wa-w); ry_s = 0.30*X
        g = G('a', 0x61, sb=(0.7, 'S'))
        g.path([('A', xax-rx_s, top-ry_s, rx_s, ry_s, 90, 0), ('L', xax, 0)], t0=0.11*Wa-0.5*w*tc, c1='h')
        ybt = bot+0.52*(top-bot)                                  # toit de la panse : à 52 % du squelette, la place qu'il a au plus gras
        xl_a = w/2; xr_a = xax-dj
        cxa_, cya_, rxa_, rya_ = (xl_a+xr_a)/2, (ybt+bot)/2, (xr_a-xl_a)/2, (ybt-bot)/2
        xg_a = xax-w/2-C.gp                                       # POCHOIR : la petite panse s'arrête à un pont du fût
        a_t = ang_x(cxa_, cya_, rxa_, rya_, k, xg_a, 0.5, 90.0); a_b = ang_x(cxa_, cya_, rxa_, rya_, k, xg_a, 270.0, 359.5)
        g.path([('M', xg_a, ybt), ('L', xax-rxa_, ybt), ('A', xax-rxa_, cya_, rxa_, rya_, 90, 360, k)], w, c0='v')   # un seul pont : en haut
        C.apertures['gorge du a'] = (top-w/2)-(ybt+w/2)

    # --- c e : la ronde ouverte à droite, bras à plat.
    Wc = wid('c', 1); rx_c = 0.86*rx_o
    g = G('c', 0x63, sb=('R', 0.35), ax=w/2+rx_c)
    g.path([('A', w/2+rx_c, cy, rx_c, ry, 90, 270)], t0=Wc-0.5*w*tc, t1=Wc-0.5*w*tc)

    We = wid('e'); yb_e = 0.515*X-0.04*dw

    def e_shape(g, x0, name):
        xr = x0+We-w/2
        g.path([('M', xr, yb_e-w/2), ('L', xr, cy), ('A', x0+We/2, cy, (We-w)/2, ry, 0, 270)], c0='h',
               t1=x0+0.965*We-0.5*w*tc)
        g.bar(x0+w+C.gp, xr, yb_e, w, hide='1')                  # POCHOIR : la barre quitte le flanc gauche d'un pont
        C.apertures['bouche du '+name] = (yb_e-w/2)-(bot+w/2)
    g = G('e', 0x65, sb=('R', 0.6), ax=We/2); e_shape(g, 0.0, 'e')
    g = G('oe', 0x153, sb=('R', 0.6)); g.ring(Wo/2, cy, rx_o, ry, w, k, xp=-X_PONT); e_shape(g, Wo-w, 'œ')

    # --- s : deux demi-rondes reliées par une épine, bras à plat aux deux bouts.
    def s_shape(g, top_, bot_, Wtot, s, kk, tilt):
        rx_b = (Wtot-s)/2; cxs = Wtot/2
        ct, rx_t, ry_t, cb, ry_b = s_geometry(cxs, top_, bot_, rx_b, kk, 90, 0.95, 0.025, tilt)
        g.path([('A', ct[0], ct[1], rx_t, ry_t, 90, 270-tilt, kk), ('A', cb[0], cb[1], rx_b, ry_b, 90-tilt, -90, kk)], s,
               t0=0.955*Wtot-0.5*s*tc, t1=0.02*Wtot+0.5*s*tc)
        return cxs
    Ws = wid('s', 1)
    g = G('s', 0x73, sb=(0.6, 0.6)); g.ax = s_shape(g, top, bot, Ws, w, k, 34.0)

    # --- f t j l : fût + crochet à plat.
    Wf = wid('f', 1); xs_f = 0.27*Wf+w/2; ry_f = 0.17*X+0.2*w; rx_f = 0.44*(Wf-xs_f)
    g = G('f', 0x66, sb=(0.4, 0.1))
    g.path([('M', xs_f, 0), ('L', xs_f, ASC-w/2-ry_f), ('A', xs_f+rx_f, ASC-w/2-ry_f, rx_f, ry_f, 180, 90)], c0='h',
           t1=Wf-0.5*w*tc)
    g.arm(0.5*w*tc, 0.92*Wf, X-w/2, w, 'lr')

    Wt = wid('t', 1); xs_t = 0.25*Wt+w/2; y_t = X+0.6*(ASC-X); ry_t = 0.17*X+0.2*w; rx_t = 0.44*(Wt-xs_t)
    # --- t : deux formes — "variantes": {"t": "droit"}. Le biseau du haut et le bras ne changent pas.
    if var('t') == 'droit':
        g = G('t', 0x74, sb=(0.4, 0.4))
        g.path([('M', xs_t, y_t), ('L', xs_t, 0)], c0=(g.f((xs_t+hw, y_t)), unit((1.0, 0.42))), c1='h')
    else:
        g = G('t', 0x74, sb=(0.4, 0.25))
        g.path([('M', xs_t, y_t), ('L', xs_t, w/2+ry_t), ('A', xs_t+rx_t, w/2+ry_t, rx_t, ry_t, 180, 270)],
               c0=(g.f((xs_t+hw, y_t)), unit((1.0, 0.42))), t1=Wt-0.5*w*tc)       # haut du t : un biseau
    g.arm(0.5*w*tc, 0.94*Wt, X-w/2, w, 'lr')

    hd = 1.06*w+2; ld = 1.10*w+4; yd = ASC-hd/2                # point du i : un parallélogramme, posé sous l'ascendante
    for name, uni in (('i', 0x69), ('dotlessi', 0x131)):
        g = G(name, uni); g.stem(w/2, 0, X, w)
        if name == 'i': g.spot(w/2, yd, ld, hd)

    Wj = wid('j', 1)*0.95+0.3*w; xs_j = Wj-w/2; ry_j = 0.20*X+0.25*w; rx_j = 0.58*(Wj-w)
    g = G('j', 0x6A, sb=('S', 'S'), lref=Wj-w-0.25*(Wj-w))
    g.path([('M', xs_j, X), ('L', xs_j, DSC+w/2+ry_j), ('A', xs_j-rx_j, DSC+w/2+ry_j, rx_j, ry_j, 0, -90)], c0='h',
           t1=0.26*(Wj-w)+0.5*w*tc)                           # bras plus court : il ne mange pas l'espace devant le j
    g.spot(xs_j, yd, ld, hd)

    # --- l : deux formes — "variantes": {"l": "pied"} (l'ancien réglage "l_tail": true le choisit aussi).
    l_pied = C.l_tail or var('l') == 'pied'
    g = G('l', 0x6C, sb=('S', 0.3 if l_pied else 'S'))
    if l_pied:                                                # un pied : le l ne se confond ni avec I ni avec 1
        Wl = w+0.20*X; ry_l = 0.15*X+0.2*w
        g.path([('M', w/2, ASC), ('L', w/2, w/2+ry_l), ('A', w/2+0.62*(Wl-w/2), w/2+ry_l, 0.62*(Wl-w/2), ry_l, 180, 270)],
               c0='h', t1=Wl-0.5*w*tc)
    else: g.stem(w/2, 0, ASC, w)

    # --- k : fût ; bras né dans le fût ; jambe née sur le bras.
    def k_like(g, ytop_stem, ytop, s, Wk):
        hs = s/2/C.cos
        g.stem(s/2, 0, ytop_stem, s)
        e0, e1 = (s/2+hs+C.gp, 0.23*ytop), (Wk, ytop)         # POCHOIR : le bras part à un pont du fût
        arm = g.band(e0, e1, s, 'L', ('v', s/2+hs+C.gp), ('h', ytop))
        g.diag((Wk+0.03*(Wk-s), 0), 'r', lerp(e0, e1, 0.24), 'l', s, ct=arm.cline, hide='1')
    g = G('k', 0x6B, sb=('S', 0.2)); k_like(g, ASC, X, w, wid('k', 1))

    # --- v w y x z : diagonales, pointes à plat sur les repères.
    Wv = wid('v', 1)
    g = G('v', 0x76, sb=(0.25, 0.25)); g.zig([(0, X), (Wv/2, 0), (Wv, X)], w)
    Ww = wid('w', 1)+0.5*dw
    g = G('w', 0x77, sb=(0.25, 0.25)); g.zig([(0, X), (0.27*Ww, 0), (0.5*Ww, X), (0.73*Ww, 0), (Ww, X)], w)

    # --- y : deux formes, choisies par le style — "variantes": {"y": "queue-courbe"} (voir VARIANTES en tête de fichier).
    Wy = wid('y', 1)
    g = G('y', 0x79, sb=(0.25, 0.25))
    if var('y') == 'queue-courbe':
        # queue courbe : le trait de droite garde sa pente, puis tourne à gauche par le CROCHET DU J — le même rond
        # carré (mêmes rayons, même hauteur), le même bras à plat de même longueur, la même coupe en biais. Le crochet
        # part du point de son ovale où la tangente a la pente du trait : droite et courbe font un seul geste.
        cBq, cTq, _, _ = _diag_geom(g.f((0.17*Wy, DSC)), 'l', g.f((Wy, X)), 'r', w)
        axe_q = Line(cBq, cTq, w)                                          # le trait de droite du y à queue droite (espace final)
        droit = lambda q: (q[0]-(q[1]-C.pivot)*C.t, q[1])                  # le même point avant la pente (espace droit)
        hq = droit(cTq); uq = unit(sub(droit(cBq), hq))                    # haut de l'axe ; sens du tracé (vers le bas, à gauche)
        cy_q = DSC+w/2+ry_j
        a_q = angle_tangente(rx_j, ry_j, k, uq)
        T_q = super_arc(0.0, cy_q, rx_j, ry_j, k, 0, a_q)[-1][3]           # point de tangence, pour un ovale centré en x = 0
        xT_q = hq[0]+(T_q[1]-hq[1])*uq[0]/uq[1]; cx_q = xT_q-T_q[0]
        g.path([('M', hq[0], hq[1]), ('L', xT_q, T_q[1]), ('A', cx_q, cy_q, rx_j, ry_j, a_q, -90)], c0='h',
               t1=cx_q-(xs_j-rx_j-0.26*(Wj-w))+0.5*w*tc)                    # le bras : la longueur de celui du j
        # le trait de gauche naît au même endroit que dans la forme droite, mais il finit DANS le trait de droite, coupé
        # le long de son axe : les deux traits ne sont plus soudés (l'un est courbe), ils doivent se recouvrir.
        yj_q = 0.05*X
        g.diag(F((axe_q.xat(yj_q, 'w'), yj_q)), 'l', (0, X), 'l', w, cb=axe_q.cline, hide='0')
    else:
        # queue droite (défaut)
        R_ = g.diag((0.17*Wy, DSC), 'l', (Wy, X), 'r', w)                  # le trait de droite descend jusqu'à la descendante
        yj = 0.05*X
        g.diag(F((R_.xat(yj, 'w'), yj)), 'l', (0, X), 'l', w, cb=R_.side('w'))   # celui de gauche s'arrête contre lui

    Wx = wid('x', 1)
    g = G('x', 0x78, sb=(0.2, 0.2)); g.diag((0, 0), 'l', (Wx, X), 'r', w); g.diag((Wx, 0), 'r', (0, X), 'l', w)

    def z_like(g, Wz, ytop, s):
        """Barres dont le bout libre porte la coupe de vitesse ; l'autre bout suit le bord de la diagonale."""
        D = g.diag((0, 0), 'l', (Wz, ytop), 'r', s)
        g.seg((0.03*Wz, ytop-s/2), (Wz+40, ytop-s/2), s, g.cutat((0.03*Wz, ytop-s/2)), D.side('e'))
        g.seg((-40, s/2), (0.97*Wz, s/2), s, D.side('w'), g.cutat((0.97*Wz, s/2)))
    g = G('z', 0x7A, sb=(0.5, 0.5)); z_like(g, wid('z', 1), X, w)

    # ======================================================================== CAPITALES
    topc, botc = CAP+ovc-W/2, -ovc+W/2
    cyc = CAP/2; ryc = (topc-botc)/2
    yt, yb = CAP-W/2, W/2                                     # axe d'une barre posée sur la ligne de capitale / de base

    WO = wid('O'); rx_O = (WO-W)/2
    g = G('O', 0x4F, 'uc', ('R', 'R'), ax=WO/2); g.ring(WO/2, cyc, rx_O, ryc, W, kc)
    g = G('Q', 0x51, 'uc', ('R', 'R'), ax=WO/2); g.ring(WO/2, cyc, rx_O, ryc, W, kc)
    g.seg((WO/2+0.10*rx_O, botc), (WO/2+0.52*rx_O+0.4*W, DSC/2), 0.95*W, 'h', ('h', DSC/2), hide='0')

    WC = wid('C', 1); rx_C = 0.80*rx_O
    g = G('C', 0x43, 'uc', ('R', 0.35), ax=W/2+rx_C)
    g.path([('A', W/2+rx_C, cyc, rx_C, ryc, 90, 270)], W, t0=WC-0.5*W*tc, t1=WC-0.5*W*tc)

    WG = wid('G'); yG = 0.525*CAP                                # haut de la barre, juste au-dessus du milieu : la courbe finit à mi-hauteur
    # et un fût court monte jusqu'à la barre — la barre ne peut donc pas descendre sous le milieu (sa place dérive : voulu)
    g = G('G', 0x47, 'uc', ('R', 0.8), ax=WG/2)
    g.path([('A', WG/2, cyc, (WG-W)/2, ryc, 90, 360), ('L', WG-W/2, yG)], W, t0=0.955*WG-0.5*W*tc, c1='h')
    g.arm(0.50*WG, WG-W/2, yG-W/2, W, 'l', hide='1')

    WH = wid('H')
    g = G('H', 0x48, 'uc'); g.stem(W/2, 0, CAP, W); g.stem(WH-W/2, 0, CAP, W); g.bar(W+C.gp, WH-W/2, 0.5*CAP, W, hide='1')   # POCHOIR : un pont, la barre quitte le fût gauche
    # --- I : deux formes — "variantes": {"I": "empattements"}.
    if var('I') == 'empattements':
        WI = 0.26*CAP+1.3*W                                    # deux bras du trait des capitales (coupes de vitesse), le fût au milieu
        g = G('I', 0x49, 'uc', ax=WI/2); g.stem(WI/2, 0, CAP, W); g.arm(0, WI, CAP-W/2, W, 'lr'); g.arm(0, WI, W/2, W, 'lr')
    else:
        g = G('I', 0x49, 'uc'); g.stem(W/2, 0, CAP, W)

    WE = wid('E', 1); yE = 0.5*CAP
    for name, uni, arms in (('E', 0x45, 'tmb'), ('F', 0x46, 'tm'), ('L', 0x4C, 'b')):
        Wn_ = wid(name, 1)
        g = G(name, uni, 'uc', ('S', 0.4)); g.stem(W/2, 0, CAP, W)
        x_p = W+C.gp                                              # POCHOIR : UN pont par lettre — le bras du milieu de E et
        x_s = W/2                                                 # F ; les autres bras restent soudés au fût. Le L reste plein :
        if 't' in arms: g.arm(x_s, Wn_-0.5*W*tc, yt, W, 'r', hide='0')        # son pied détaché le faisait lire « I_ »
        if 'm' in arms: g.arm(x_p, 0.90*Wn_-0.5*W*tc, yE, W, 'r')
        if 'b' in arms: g.arm(x_s, Wn_-0.5*W*tc, yb, W, 'r', hide='0')
    xo = WO-W; We_ = xo+0.92*WE
    g = G('OE', 0x152, 'uc', ('R', 0.4)); g.ring(WO/2, cyc, rx_O, ryc, W, kc, xp=0.15)
    g.stem(xo+W/2, 0, CAP, W)
    for yy, xx in ((yt, We_), (yE, xo+0.82*WE), (yb, We_)): g.arm(xo+W/2, xx-0.5*W*tc, yy, W, 'r', hide='0')

    WT = wid('T', 1)
    g = G('T', 0x54, 'uc', (0.3, 0.3)); g.arm(0.5*W*tc, WT-0.5*W*tc, yt, W, 'lr'); g.stem(WT/2, 0, CAP-W-C.gp, W)   # POCHOIR
    g = G('Z', 0x5A, 'uc', (0.5, 0.5)); z_like(g, wid('Z', 1), CAP, W)

    # D P R B : fût + panse. Le trait part de l'axe du fût à plat, tourne, revient à plat.
    def cbowl(g, xr, y1, y0, rxb, kk=None, pont=True):
        """POCHOIR : un pont en haut de la panse (pont=True), là où le fût continue ; le bas entre dans le fût."""
        x0_ = W+C.gp if pont else W/2
        return g.path([('M', x0_, y1), ('L', xr-W/2-rxb, y1), ('A', xr-W/2-rxb, (y1+y0)/2, rxb, (y1-y0)/2, 90, -90, kk),
                       ('L', W/2, y0)], W, c0='v', c1='v', hide='1' if pont else '01')
    WD = wid('D')
    g = G('D', 0x44, 'uc', ('S', 'R')); g.stem(W/2, 0, CAP, W); cbowl(g, WD, yt, yb, 0.56*(WD-W))
    WP = wid('P'); ymP = 0.435*CAP-0.10*dW
    g = G('P', 0x50, 'uc', ('S', 0.5)); g.stem(W/2, 0, CAP, W); cbowl(g, WP, yt, ymP, 0.50*(WP-W))
    WR = wid('R'); ymR = 0.455*CAP-0.10*dW
    g = G('R', 0x52, 'uc', ('S', 0.3)); g.stem(W/2, 0, CAP, W); cbowl(g, 0.97*WR, yt, ymR, 0.50*(WR-W))
    if var('R') == 'jambe-courbe':                            # "variantes": {"R": "jambe-courbe"} : part de l'axe de la barre de la panse
        rl_ = 0.24*CAP; xl_ = WR-W/2-rl_
        g.path([('M', min(xl_-1, 0.40*WR), ymR), ('L', xl_, ymR), ('A', xl_, ymR-rl_, rl_, rl_, 90, 0), ('L', xl_+rl_, 0)], W, c1='h', hide='0')
    else:
        g.diag((WR, 0), 'r', (0.40*WR, ymR), 'l', W, ct=('h', ymR), hide='1')
    WB = wid('B'); ymB = 0.525*CAP
    g = G('B', 0x42, 'uc', ('S', 'R')); g.stem(W/2, 0, CAP, W)
    cbowl(g, 0.95*WB, yt, ymB, 0.46*(WB-W)); cbowl(g, WB, ymB, yb, 0.50*(WB-W), pont=False)   # B : un seul pont, en haut

    WU = wid('U'); ry_U = 0.38*CAP
    g = G('U', 0x55, 'uc')
    g.path([('M', W/2, CAP), ('L', W/2, botc+ry_U), ('A', WU/2, botc+ry_U, (WU-W)/2, ry_U, 180, 360), ('L', WU-W/2, CAP)], W,
           c0='h', c1='h')
    WJ = wid('J', 1)+0.25*W; ry_J = 0.20*CAP+0.2*W
    g = G('J', 0x4A, 'uc', (0.5, 'S'))
    g.path([('M', WJ-W/2, CAP), ('L', WJ-W/2, yb+ry_J), ('A', WJ-W/2-0.62*(WJ-W), yb+ry_J, 0.62*(WJ-W), ry_J, 0, -90)], W,
           c0='h', t1=0.5*W*tc)
    g = G('K', 0x4B, 'uc', ('S', 0.2)); k_like(g, CAP, CAP, W, wid('K', 1))

    # A V W M N X Y : diagonales.
    WA = wid('A', 1)
    g = G('A', 0x41, 'uc', (0.2, 0.2))
    L_ = g.zig([(0, 0), (WA/2, CAP), (WA, 0)], W); ybA = 0.27*CAP
    pA0, pA1 = F((L_[0].xat(ybA, 'e')+C.gp, ybA)), F((L_[1].xat(ybA, 'w')+0.5*W, ybA))   # POCHOIR : UN pont, la barre
    g.seg(pA0, pA1, W, (pA0, L_[0].d), (pA1, L_[1].d), hide='1')                         # quitte la jambe gauche, entre dans la droite
    WV = wid('V', 1)
    g = G('V', 0x56, 'uc', (0.2, 0.2)); g.zig([(0, CAP), (WV/2, 0), (WV, CAP)], W)
    WW = wid('W', 1)+0.6*dW
    g = G('W', 0x57, 'uc', (0.2, 0.2)); g.zig([(0, CAP), (0.265*WW, 0), (0.5*WW, CAP), (0.735*WW, 0), (WW, CAP)], W)

    def stems_zig(g, pts_of, n_it=8):
        """Diagonales entre deux fûts verticaux (M, N) : on cherche les pointes pour que les fûts soient d'aplomb."""
        a, b = W, W
        for _ in range(n_it):
            geo, Fw = g.zig_solve(pts_of(a, b), W)
            a, b = Fw[1], Fw[-2]
        return g.zig(pts_of(a, b), W)
    WM = wid('M', 2)+0.5*dW
    g = G('M', 0x4D, 'uc')
    stems_zig(g, lambda a, b: [(0, 0), (a/2, CAP), (WM/2, 0), (WM-b/2, CAP), (WM, 0)])
    WN = wid('N')
    g = G('N', 0x4E, 'uc')
    stems_zig(g, lambda a, b: [(0, 0), (a/2, CAP), (WN-b/2, 0), (WN, CAP)])

    WX = wid('X', 1)
    g = G('X', 0x58, 'uc', (0.2, 0.2)); g.diag((0, 0), 'l', (WX, CAP), 'r', W); g.diag((WX, 0), 'r', (0, CAP), 'l', W)

    # Y : deux bras posés sur les coins du fût ; chacun est coupé le long de l'axe (ils se recouvrent au milieu).
    WY = wid('Y', 1); yjY = 0.40*CAP; eps = 0.12*W
    g = G('Y', 0x59, 'uc', (0.15, 0.15))
    g.stem(WY/2, 0, yjY, W)
    g.diag((WY/2-hW, yjY), 'l', (0, CAP), 'l', W, cb=('v', WY/2+eps))
    g.diag((WY/2+hW, yjY), 'r', (WY, CAP), 'r', W, cb=('v', WY/2-eps))

    g = G('S', 0x53, 'uc', (0.6, 0.6)); g.ax = s_shape(g, topc, botc, wid('S', 1), W, kc, 33.0)

    # ======================================================================== CHIFFRES
    fig = lambda name, uni, sb=(0.75, 0.75), ax=None: G(name, uni, 'fig', sb, ax)
    W0 = wid('0')
    # --- 0 : trois formes — "variantes": {"0": "barre"} ou "pointe".
    if var('0') == 'barre':
        # barré : le rond s'élargit d'un demi-trait (la barre a le trait des chiffres), et la barre va d'un point de
        # l'AXE de l'anneau à son opposé, dans la diagonale de l'œil : ses deux bouts sont cachés.
        W0b = W0+0.5*W; rx0_ = (W0b-W)/2
        q0_ = signes.sur_rayon((W0b/2, cyc, rx0_, ryc), kc, (rx0_-W/2, ryc-W/2))
        g = fig('zero', 0x30, ('R', 'R'), W0b/2); g.ring(W0b/2, cyc, rx0_, ryc, W, kc)
        g.seg((W0b-q0_[0], 2*cyc-q0_[1]), q0_, W, hide='01')
    else:
        g = fig('zero', 0x30, ('R', 'R'), W0/2); g.ring(W0/2, cyc, (W0-W)/2, ryc, W, kc)
        if var('0') == 'pointe': g.spot(W0/2, cyc, 1.10*W+4, 1.06*W+2)

    # 1 : le haut est un seul biseau, du bout du drapeau au coin droit du fût.
    W1 = wid('1', 1)
    g = fig('one', 0x31, (0.9, 'S'))
    e0, e1 = (0.0, 0.70*CAP), (W1-W/2+hW, CAP)
    edge = (g.f(e0), unit(sub(g.f(e1), g.f(e0))))
    g.band(e0, e1, 0.92*W, 'R', 'perp', ('v', W1-W/2), hide='1')
    g.seg((W1-W/2, 0), (W1-W/2, CAP), W, 'h', edge)
    if var('1') == 'pied':                                    # "variantes": {"1": "pied"} : un bras sous le fût
        l1_ = 0.15*CAP+0.5*W; g.arm(W1-W/2-l1_, W1-W/2+l1_, W/2, W, 'lr')

    # 2 : bras à plat, virage, descente droite tangente au virage, base dont le bout gauche suit la descente.
    W2 = wid('2', 1); rx2 = 0.42*(W2-W); ry2 = 0.26*CAP; cx2 = W2-W/2-rx2; cy2 = topc-ry2
    E = (0.62*W, 0.0)
    for _ in range(3):
        a_t = tangent_angle(cx2, cy2, rx2, ry2, kc, E, -5.0, -88.0)
        Pt = super_arc(cx2, cy2, rx2, ry2, kc, 0, a_t)[-1][3]
        E = (0.5*W/abs(unit(sub(E, Pt))[1]), 0.0)             # le coin gauche du pied tombe en x = 0
    g = fig('two', 0x32)
    st = g.path([('A', cx2, cy2, rx2, ry2, 90, a_t), ('L', E[0], E[1])], W, t0=0.07*W2+0.5*W*tc, c1='h')
    west = (st.R[-1][1], unit(sub(st.R[-1][2], st.R[-1][1])))
    g.seg((E[0]-60, yb), (W2-0.5*W*tc, yb), W, west, g.cutat((W2-0.5*W*tc, yb)))

    # 3 : deux panses ouvertes à gauche, qui reviennent vers une barre de taille par un virage serré.
    W3 = wid('3', 1); yw = 0.53*CAP
    rxt = 0.40*(W3-W); rxb = 0.44*(W3-W); xr_t = 0.955*W3-W/2; xr_b = W3-W/2
    ryt = (topc-yw)/2; ryb = (yw-botc)/2
    rq = 0.14*W3+0.38*W; xj3 = xr_t-rq; rqb = xr_b-xj3; xs3 = 0.33*W3
    g = fig('three', 0x33)
    g.path([('A', xr_t-rxt, topc-ryt, rxt, ryt, 90, 0), ('A', xj3, topc-ryt, rq, ryt, 0, -90), ('L', xj3-0.4*(xj3-xs3), yw)], W,
           t0=0.08*W3+0.5*W*tc, hide='1')
    g.path([('M', xs3, yw), ('L', xj3, yw), ('A', xj3, botc+ryb, rqb, ryb, 90, 0), ('A', xr_b-rxb, botc+ryb, rxb, ryb, 0, -90)], W,
           c0=g.cutat((xs3, yw)), t1=0.03*W3+0.5*W*tc)

    # 4 : structure de la base — une diagonale qui monte jusqu'en haut, une barre, et un fût COURT qui traverse la
    #     barre. Pas de triangle fermé : rien ne se bouche quand la graisse monte.
    W4 = wid('4', 1); yb4 = 0.27*CAP
    g = fig('four', 0x34)
    if var('4') == 'ferme':                                   # "variantes": {"4": "ferme"} : la diagonale rejoint le haut d'un fût entier
        xf4 = 0.70*W4+0.35*W                                  # le fût recule quand la graisse monte : le triangle garde son blanc
        dgl = g.diag((0, yb4-W/2), 'l', (xf4+W/2, CAP), 'r', W)
        g.seg((-40, yb4), (W4+0.35*W-0.5*W*tc, yb4), W, dgl.side('w'), g.cutat((W4+0.35*W-0.5*W*tc, yb4)))
        g.stem(xf4, 0, CAP, W)
    else:
        dgl = g.diag((0, yb4-W/2), 'l', (0.47*W4+0.25*W, CAP), 'r', W)
        g.seg((-40, yb4), (W4-0.5*W*tc, yb4), W, dgl.side('w'), g.cutat((W4-0.5*W*tc, yb4)))
        g.stem(0.70*W4, 0, 0.57*CAP, W)

    # 5 : drapeau, petit fût, puis une panse OUVERTE à gauche qui naît au pied du fût et part à plat.
    W5 = wid('5', 1); xs5 = 0.10*W5+W/2
    xr5 = W5-W/2; rx5 = 0.46*(W5-W); cx5 = xr5-rx5
    cy5 = 0.305*CAP; ry5t = botc+0.53*(topc-botc)-cy5; ry5b = cy5-botc     # haut de la panse à 53 % du squelette (place du plus gras)
    a5 = tangent_slope(cx5, cy5, rx5, ry5t, kc, math.tan(math.radians(9.0)))
    P5 = super_arc(cx5, cy5, rx5, ry5t, kc, a5, 90)[0]; t5 = unit(sub(P5[1], P5[0]))
    J5 = sub(P5[0], mul(t5, (P5[0][0]-xs5)/t5[0])); L5 = sub(J5, mul(t5, 1.3*W+14))
    g = fig('five', 0x35)
    st = g.path([('M', L5[0], L5[1]), ('L', P5[0][0], P5[0][1]), ('A', cx5, cy5, rx5, ry5t, a5, 0),
                 ('A', cx5, cy5, rx5, ry5b, 0, -90)], W, c0=('v', xs5-hW), t1=0.04*W5+0.5*W*tc)
    under = (st.R[0][1], unit(sub(st.R[0][2], st.R[0][1])))
    g.seg((xs5, CAP), (xs5, J5[1]), W, 'h', under)
    g.arm(xs5, 0.93*W5-0.5*W*tc, yt, W, 'r', hide='0')

    # 9 : une ronde en haut ; son côté droit descend tout droit et finit en bras à plat. 6 = 9 retourné.
    W9 = wid('9')
    ry9 = 0.3025*(topc-yb)                # la ronde occupe 60,5 % du squelette à TOUTES les graisses : la place qu'elle a au plus gras
    cy9 = topc-ry9; ryh = 0.22*CAP+0.2*W; rxh = 0.50*(W9-W)

    def nine(g, pont=None):
        g.ring(W9/2, cy9, (W9-W)/2, ry9, W, kc, pont=pont)
        g.path([('M', W9-W/2, cy9), ('L', W9-W/2, yb+ryh), ('A', W9-W/2-rxh, yb+ryh, rxh, ryh, 0, -90)], W,
               t1=0.07*W9+0.5*W*tc, hide='0')
    g = fig('nine', 0x39, ('R', 'R')); nine(g)
    g = fig('six', 0x36, ('R', 'R')); g.pre = lambda q: (W9-q[0], CAP-q[1]); nine(g, 'bas')   # retourné : le pont revient en haut à droite

    # 7 : barre + diagonale ; le bout de la barre suit le bord de la diagonale.
    W7 = wid('7', 1)
    g = fig('seven', 0x37)
    dg = g.diag((0.22*W7, 0), 'l', (W7, CAP), 'r', W)
    g.seg((0.5*W*tc, yt), (W7+40, yt), W, g.cutat((0.5*W*tc, yt)), dg.side('e'))
    if var('7') == 'barre':                                   # "variantes": {"7": "barre"} : un court bras, centré sur la diagonale
        l7 = 0.19*CAP+0.5*W; x7 = 0.593*W7+0.04*W             # l'axe de la diagonale à cette hauteur (elle va de 0,22 W7 à W7)
        g.arm(x7-l7, x7+l7, 0.47*CAP, W, 'lr')

    # 8 : deux rondes, celle du haut plus petite.
    W8 = wid('8'); yw8 = 0.535*CAP
    g = fig('eight', 0x38, ('R', 'R'), W8/2)
    g.ring(W8/2, (topc+yw8)/2, 0.92*(W8-W)/2, (topc-yw8)/2, W, kc)
    g.ring(W8/2, (yw8+botc)/2, (W8-W)/2, (yw8-botc)/2, W, kc, pochoir=False)   # une seule coupure, en haut (comme le B)

    # ======================================================================== PONCTUATION
    pun = lambda name, uni, sb=(0.7, 0.7), ax=None: G(name, uni, 'punct', sb, ax)
    hp = 1.12*w+4; lp = 1.16*w+6                              # point : parallélogramme
    g = pun('period', 0x2E); g.spot(lp/2, hp/2, lp, hp)
    g = pun('colon', 0x3A); g.spot(lp/2, hp/2, lp, hp); g.spot(lp/2, X-hp/2, lp, hp)

    def comma(g, y0=0.0, rot=None):
        """Virgule : un trait en biais, large en haut, fin en bas."""
        g.pre = rot
        g.taper((0.62*lp, y0+hp), (0.18*lp, y0-0.20*X), 1.02*lp, 0.50*lp, 'h', 'h')
    half = lambda cx_, cy_: (lambda q: (2*cx_-q[0], 2*cy_-q[1]))
    yq = CAP-hp
    g = pun('comma', 0x2C); comma(g)
    g = pun('semicolon', 0x3B); comma(g); g.spot(0.62*lp, X-hp/2, lp, hp)
    g = pun('quoteright', 0x2019, (0.5, 0.5)); comma(g, yq)
    rq_ = half(0.4*lp, yq+hp/2-0.10*X)
    g = pun('quoteleft', 0x2018, (0.5, 0.5)); comma(g, yq, rq_)
    stq = 1.45*lp
    g = pun('quotedblright', 0x201D, (0.5, 0.5)); comma(g, yq); comma(g, yq, lambda q: (q[0]+stq, q[1]))
    g = pun('quotedblleft', 0x201C, (0.5, 0.5)); comma(g, yq, rq_); comma(g, yq, lambda q: (rq_(q)[0]+stq, rq_(q)[1]))
    g = pun('quotesingle', 0x27, (0.5, 0.5)); g.stem(0.5*w, 0.64*CAP, CAP, 0.95*w)
    g = pun('quotedbl', 0x22, (0.5, 0.5)); g.stem(0.5*w, 0.64*CAP, CAP, 0.95*w); g.stem(0.5*w+1.7*w, 0.64*CAP, CAP, 0.95*w)

    g = pun('exclam', 0x21, (0.9, 0.9)); g.stem(lp/2, hp+0.08*CAP, CAP, 1.04*w); g.spot(lp/2, hp/2, lp, hp)

    # ? : bras à plat, virage, puis une contre-courbe qui ramène le trait au milieu ; petit fût ; point.
    Wq = 0.80*wid('2', 1); rxq = 0.44*(Wq-w); xsq = 0.46*Wq
    ysb = hp+0.08*CAP; Hq = topc-(ysb+0.06*CAP)               # le fût s'arrête au-dessus du point ; la courbe se partage le reste
    ryq, ryb_, ryc_ = 0.42*Hq, 0.36*Hq, 0.22*Hq
    rb = (Wq-w/2-xsq)/2
    g = pun('question', 0x3F, (0.6, 0.6), ax=xsq)
    g.path([('A', Wq-w/2-rxq, topc-ryq, rxq, ryq, 90, 0), ('A', xsq+rb, topc-ryq, rb, ryb_, 0, -90),
            ('A', xsq+rb, topc-ryq-ryb_-ryc_, rb, ryc_, 90, 180), ('L', xsq, ysb)], w, t0=0.05*Wq+0.5*w*tc, c1='h')
    g.spot(xsq, hp/2, lp, hp)

    th = w                                                    # tirets, + = × : le trait des lettres
    # AXE DES CHIFFRES : le milieu de leur hauteur. Tirets, moins, + = × s'y centrent, comme # et % ; hyphen.bdc (APRES) est
    # le trait d'union collé à une minuscule, au milieu des minuscules.
    axe = 0.5*CAP
    g = pun('hyphen', 0x2D, (0.6, 0.6)); g.arm(0, 0.52*X, axe, th, 'lr')
    g = pun('hyphen.bdc', None, (0.6, 0.6)); g.arm(0, 0.52*X, 0.44*X, th, 'lr')
    g = pun('endash', 0x2013, (0.5, 0.5)); g.arm(0, 500, axe, th, 'lr')
    g = pun('emdash', 0x2014, (0.3, 0.3)); g.arm(0, 900, axe, th, 'lr')
    g = pun('periodcentered', 0xB7); g.spot(lp/2, 0.44*X, lp, hp)
    rdg = 0.105*CAP+0.25*w; wdg = 0.80*w                        # degré : un petit rond carré posé sous la hauteur des capitales
    g = pun('degree', 0xB0, (0.6, 1.1)); g.ring(rdg+wdg/2, CAP-rdg-wdg/2, rdg, rdg, wdg, k, pochoir=False)   # trop petit pour deux ponts
    g = pun('slash', 0x2F, (0.2, 0.2)); g.diag((0, 0.4*DSC), 'l', (0.40*X+0.6*w, ASC), 'r', w, ('h', 0.4*DSC), ('h', ASC))
    lpl = 0.80*X
    g = pun('minus', 0x2212, (0.6, 0.6)); g.arm(0, lpl, axe, th, 'lr')
    g = pun('plus', 0x2B, (0.6, 0.6)); g.bar(0, lpl, axe, th); g.stem(lpl/2, axe-lpl/2, axe+lpl/2, th)
    g = pun('equal', 0x3D, (0.6, 0.6)); g.arm(0, lpl, axe+0.5*th+0.07*X, th, 'lr'); g.arm(0, lpl, axe-0.5*th-0.07*X, th, 'lr')
    # --- × # % @ & : les signes des noms et des prix. UN SEUL TRAIT, celui des lettres (w), pour les cinq : quand la
    # graisse monte, c'est la largeur du signe et ses blancs qui s'adaptent. Les largeurs suivent celle du O (la police
    # peut être large) ; les traits horizontaux libres sont des bras (coupe de vitesse), comme ceux du signe =.
    sx_ = 0.36*lpl
    g = pun('multiply', 0xD7, (0.6, 0.6))
    g.seg((0, axe-sx_), (2*sx_, axe+sx_), w); g.seg((0, axe+sx_), (2*sx_, axe-sx_), w)
    # # : deux fûts penchés, deux bras ; la grille s'élargit avec la graisse, ses quatre blancs restent ouverts.
    pn_ = 0.17*CAP; en_ = 0.215*CAP+0.55*w
    Wn_ = 0.36*CAP+pn_+en_+1.1*w; xn_ = 0.5*(Wn_-pn_-en_)
    g = pun('numbersign', 0x23, (0.6, 0.6))
    for x_ in (xn_, xn_+en_): g.diag((x_, 0), 'c', (x_+pn_, CAP), 'c', w, ('h', 0.0), ('h', CAP))
    for y_ in (0.5*CAP-0.5*en_, 0.5*CAP+0.5*en_): g.arm(0, Wn_, y_, w, 'lr')
    # % : deux petits zéros en rond carré (hauts d'une demi-capitale, ils s'élargissent avec le trait) et une barre
    # oblique raide, dans le couloir entre eux.
    ryp_ = 0.25*CAP-0.5*w; rxp_ = 0.24*rx_O+0.34*w; lp_ = 2*rxp_+w
    dp_ = 0.26*CAP; Wp_ = 2*lp_+dp_+0.5*w-0.02*CAP
    g = pun('percent', 0x25, (0.6, 0.6))
    g.ring(0.5*lp_, CAP+ovc-w/2-ryp_, rxp_, ryp_, w, kc, pochoir=False)   # trop petits pour un pont large (comme le °)
    g.ring(Wp_-0.5*lp_, -ovc+w/2+ryp_, rxp_, ryp_, w, kc, pochoir=False)
    g.diag((0.5*(Wp_-dp_), 0), 'c', (0.5*(Wp_+dp_), CAP), 'c', w, ('h', 0.0), ('h', CAP))
    # @ : un a à un étage (anneau et fût), dont le fût tourne sous la lettre, remonte à droite et l'entoure d'un seul
    # geste ; comme toute courbe ouverte de cette base, il finit par un bras à plat. Ses trois blancs (à gauche du a,
    # dans son œil, sous son fût) sont écrits un par un.
    Wat = 1.24*WO+1.1*w; hat, bat = 0.97*CAP, 0.55*DSC
    cya = 0.5*(hat+bat); Rya = 0.5*(hat-bat)-w/2; Rxa = 0.5*Wat-w/2
    # Le blanc entre le fût du a et le grand tour se juge EN HAUT du fût, là où le tour se referme vers lui (il tombait à
    # 20 u au plus gras) : retour plus large, signe élargi d'autant, fût arrêté un quart de trait au-dessus de l'axe.
    r2x = 0.09*(WO-W)+0.62*w; xsa = Wat-w/2-2*r2x
    rya_ = 0.24*(hat-bat)-w/2; rxa_ = 0.5*(xsa-1.5*w-(0.30*(WO-W)-0.40*w))
    g = pun('at', 0x40, (0.6, 0.6))
    g.ring(xsa-rxa_, cya, rxa_, rya_, w, kc, xp=-X_PONT)
    g.path([('M', xsa, cya+rya_+0.25*w), ('L', xsa, cya), ('A', xsa+r2x, cya, r2x, 0.80*rya_, 180, 360, KC),
            ('A', 0.5*Wat, cya, Rxa, Rya, 0, 270, kc)], w, t1=0.5*Wat+0.42*Rxa, c0='h')
    # & : un seul geste (signes.py) — la jambe part du pied, entre tangente dans la boucle du haut, en sort par la
    # traverse qui la croise, fait la panse du bas et finit par un bras coupé d'équerre (une coupe de vitesse sur un
    # trait qui monte aussi raide ferait une pointe).
    He = CAP+2*ovc-w; y0e = -ovc+w/2
    rxb_e = 0.74*rx_O; rxt_e = 0.50*rx_O
    panse_e = (w/2+rxb_e, y0e+0.270*He, rxb_e, 0.270*He)
    boucle_e = (w/2+rxb_e+0.038*He, y0e+He-0.192*He, rxt_e, 0.192*He)
    pied_e = (w/2+2.60*rxb_e, 0.0)
    t1e, t2e, b1e = signes.esperluette(pied_e, boucle_e, panse_e, kc)
    g = pun('ampersand', 0x26, (0.6, 0.5))
    pb_, tb_ = signes.sur_ovale(panse_e, kc, -32.0, 1); lb_ = 0.24*He+0.22*w
    g.path([('M', pied_e[0], pied_e[1]), ('A',)+boucle_e+(t1e, t2e, kc), ('A',)+panse_e+(b1e, 328.0, kc),
            ('L', pb_[0]+lb_*tb_[0], pb_[1]+lb_*tb_[1])], w, c0='h')

    xE = 0.16*WC; rxE = 0.74*rx_O
    g = G('Euro', 0x20AC, 'fig', (0.5, 0.4))                  # € : un C et deux barres
    g.path([('A', xE+W/2+rxE, cyc, rxE, ryc, 90, 270)], W, t0=xE+0.94*WC-0.5*W*tc, t1=xE+0.94*WC-0.5*W*tc)
    for yy in (cyc+0.5*W+0.03*CAP, cyc-0.5*W-0.03*CAP): g.arm(0, xE+0.62*WC, yy, 0.80*W, 'lr')

    cyp = (ASC+0.6*DSC)/2; ryp = (ASC-0.6*DSC)/2/math.sin(math.radians(62)); rxp = 0.22*X+0.3*w
    g = pun('parenleft', 0x28, (0.6, 0.3)); g.stroke(g.sk().arc(rxp+w*0.5, cyp, rxp, ryp, 118, 242, KC), 0.92*w)
    g = pun('parenright', 0x29, (0.3, 0.6)); g.stroke(g.sk().arc(-w*0.5, cyp, rxp, ryp, 62, -62, KC), 0.92*w)

    wg = 0.50*w+14; hg = 0.50*X; dep = 0.27*X; ymg = 0.47*X; stepg = 0.26*X+0.9*wg
    def chevron(g, xtip, xopen):
        g.zig([(xopen, ymg+hg/2), (xtip, ymg), (xopen, ymg-hg/2)], wg, 'c', 'c', C.vdir)
    g = pun('guillemotleft', 0xAB, (0.5, 0.5)); chevron(g, 0, dep); chevron(g, stepg, stepg+dep)
    g = pun('guillemotright', 0xBB, (0.5, 0.5)); chevron(g, dep, 0); chevron(g, stepg+dep, stepg)
    g = pun('space', [0x20, 0xA0], None); g.width = 215*(0.5+0.5*C.wd)-0.12*(w-C.w0)   # l'espace suit la largeur du style et se serre un peu en gras

    # ======================================================================== ACCENTS
    def marks(sfx, base_y, sc):
        ok = sfx == ''
        ha = 0.24*X*sc; y0 = base_y+0.11*X; wa = (0.80*w+4)*sc
        g = G('acute'+sfx, 0xB4 if ok else None, 'mark'); g.diag((0, y0), 'l', (0.30*X*sc+0.5*wa, y0+ha), 'r', wa)
        g = G('grave'+sfx, 0x60 if ok else None, 'mark'); g.diag((0.30*X*sc+0.5*wa, y0), 'r', (0, y0+ha), 'l', wa)
        Wc_ = (0.44*X+1.3*wa)*sc
        g = G('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=Wc_/2); g.zig([(0, y0), (Wc_/2, y0+0.9*ha), (Wc_, y0)], 0.92*wa)
        hdi = (0.92*w+3)*sc; ldi = hdi*1.04; gap = 0.16*X*sc+0.55*ldi
        g = G('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=ldi+gap/2)
        g.spot(ldi/2, y0+hdi/2+0.02*X, ldi, hdi); g.spot(ldi/2+ldi+gap, y0+hdi/2+0.02*X, ldi, hdi)
    marks('', X, 1.0); marks('.case', CAP, 0.86)
    g = G('cedilla', 0xB8, 'mark', ax=0.0)
    g.taper((0.02*X, 10), (-0.08*X, -0.20*X), 0.86*w, 0.50*w, 'h', 'h')

    g = G('.notdef', None, 'uc'); g.stem(210, 0, CAP, 420)
    return C.glyphs
