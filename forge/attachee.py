"""attachee.py — recettes de la base « attachée » (police de démonstration : Liseron).

Une écriture attachée se construit en DEUX TEMPS : d'abord une police penchée normale, aux lettres détachées, validée
seule ; ensuite les raccords entre ses lettres, avec de petites adaptations si nécessaire.

  TEMPS 1 (ce module, aujourd'hui) : une ITALIQUE normale, monoligne, à la plume ronde, aux lettres DÉTACHÉES. Chaque
     minuscule est bonne seule et dans un mot sans liaison : ni attaque ni trait de liaison dessiné d'avance, des sorties
     naturelles et courtes, l'espacement et le crénage du moteur. Aucune variante contextuelle.
  TEMPS 2 (après validation des lettres) : un raccord pour chaque paire de minuscules, de la sortie de l'une à l'entrée
     de l'autre ; une petite variante d'entrée ou de sortie (calt) là où une paire ne se raccorde pas proprement. La
     lettre détachée validée doit rester reconnaissable dans le mot lié. Les outils sont prêts : liaisons.py (appelé par
     joints.py), LIEES et DEBUT_DE_MOT (build.py), la matrice des paires.

LA CHARTE (une décision par point, tenue sur toutes les lettres — règles 42 et 42 bis) :
  - l'outil : une plume RONDE, trait constant, chaque bout est un demi-disque ; aucune coupe droite ;
  - la pente : `inclinaison` (12°), appliquée au squelette — les traits gardent leur épaisseur ;
  - le haut des fûts : un bout rond, sans attaque (i j m n p r u v w y, et les montantes b d h k l) ;
  - les ARCHES (h m n r, la panse de b p) naissent DANS le fût, haut (`branche`), et en partent en biais : la branche
    de l'italique ; la panse de a d g q naît de même dans le fût de droite. Le u et le y sont le n retourné ;
  - le pied d'un fût qui FINIT la lettre (a d h i l m n t u) : la SORTIE, un court crochet qui tourne sur la ligne et
    remonte à 50° — le même partout ; le pied d'un fût suivi d'une arche (h m n p r, le premier fût) : un bout rond ;
  - les jambages (f g j y) : le même crochet, en miroir et un peu plus grand ; ceux de p et q : un bout rond ;
  - les courbes ouvertes (c e s, le haut du f, le bras du r) finissent sur un bout rond, la tangente à ~45° ;
  - les diagonales (k v w x z) : droites, bouts ronds ; deux diagonales partagent leur pointe (angle net dedans, rond
    dehors) ;
  - les rondes : le o est un anneau ; c e et les panses en dérivent (mêmes hauteurs, même dépassement) ;
  - le point : un disque un peu plus large que le trait (`dot`) ; virgule, guillemets, accents : la même plume ;
  - les capitales : des romaines écrites à la même plume, penchées de même.
"""
import math
import glyphs as G0
from glyphs import F
from pen import Sk, Stroke, KC, add, sub, mul, unit, left, dist, cross, dot, super_arc, oval_contour, _contour, _rev
import variantes

VARIANTES = {}


def vd(a):
    """Vecteur unitaire de direction a (degrés, 0 = droite, 90 = haut)."""
    r = math.radians(a)
    return (math.cos(r), math.sin(r))


def angle(v):
    return math.degrees(math.atan2(v[1], v[0]))


# ----------------------------------------------------------------------------- la plume ronde : bouts en demi-disque
def _demi_disque(A, B):
    """Demi-cercle de A à B (deux coins d'un bout de trait), bombé vers l'extérieur : deux quarts de cercle."""
    m = unit(sub(B, A)); r = dist(A, B)/2; o = (m[1], -m[0])               # o : vers l'extérieur du trait
    c = mul(add(A, B), 0.5); S = add(c, mul(o, r)); k = KC*r
    return [('C', A, add(A, mul(o, k)), sub(S, mul(m, k)), S), ('C', S, add(S, mul(m, k)), add(B, mul(o, k)), B)]


def capsule(st, bouts='01'):
    """Le contour d'un trait (pen.Stroke) dont les bouts nommés sont arrondis par la plume : un seul contour, le bord
    du trait, puis un demi-disque, l'autre bord, l'autre demi-disque. Même nombre de points à toutes les graisses."""
    segs = list(st.R)
    if '1' in bouts: segs += _demi_disque(st.R[-1][-1], st.L[-1][-1])
    segs += [_rev(s) for s in reversed(st.L)]
    if '0' in bouts: segs += _demi_disque(st.L[0][1], st.R[0][1])
    return _contour(segs)


class Chemin:
    """Un geste, dans l'espace droit : départ, droites, courbes tangentes aux directions données (cubiques d'Hermite).
    Les directions sont des angles en degrés. Une courbe dont les deux directions diffèrent de θ prend des poignées de
    longueur k × corde, k = 2 / (3 (1 + cos θ/2)) : c'est la cubique la plus proche d'un arc de cercle."""

    def __init__(self, g, x, y, a, l=None):
        self.g = g; self.sk = g.sk(); self.sk.move(x, y, l); self.p = (float(x), float(y)); self.d = vd(a)

    def droite(self, x, y):
        q = (float(x), float(y)); self.d = unit(sub(q, self.p)); self.sk.line(*q); self.p = q
        return self

    def avance(self, L):
        """Une droite de longueur L dans la direction courante."""
        return self.droite(*add(self.p, mul(self.d, L)))

    def vers(self, x, y, a, k=None, l=None):
        """Une courbe jusqu'à (x, y), où elle arrive dans la direction a. l : la largeur du trait à son bout (un trait dont
        le départ a reçu une largeur, comme la virgule)."""
        q = (float(x), float(y)); d1 = vd(a); L = dist(self.p, q)
        if k is None:
            th = math.acos(max(-1.0, min(1.0, dot(self.d, d1))))
            k = 2.0/(3.0*(1.0+math.cos(th/2)))
        self.sk.curve(add(self.p, mul(self.d, k*L)), sub(q, mul(d1, k*L)), q, l)
        self.p, self.d = q, d1
        return self

    def arc(self, cx, cy, rx, ry, a0, a1, k=None):
        """Un arc d'ovale (angles en degrés, sens donné par a0 -> a1), qui part du point courant."""
        k = self.g.C.sq if k is None else k
        self.sk.arc(cx, cy, rx, ry, a0, a1, k)
        P = super_arc(cx, cy, rx, ry, k, a0, a1)[-1]
        self.p, self.d = P[3], unit(sub(P[3], P[2]))
        return self


def sur_arc(cx, cy, rx, ry, k, a0, a1):
    """(point, direction en degrés) au bout a1 d'un arc d'ovale parcouru de a0 vers a1."""
    P = super_arc(cx, cy, rx, ry, k, a0, a1)[-1]
    return P[3], angle(sub(P[3], P[2]))


class Ctx(G0.Ctx):
    """Un master. La pente de dessin (`inclinaison`) s'ajoute à celle de l'axe : elle est appliquée au squelette."""

    def __init__(self, P, w, slant=0.0):
        super().__init__(P, w, slant+P.get('inclinaison', 12.0))
        w = self.w; X = self.X
        self.yb = -self.ov+w/2                         # squelette du bas d'une ronde, d'un crochet
        self.top = X+self.ov-w/2                       # squelette du haut d'une ronde, d'une arche
        self.tc = X-w/2                                # squelette du haut d'un fût (le bout rond touche la hauteur d'x)
        self.pn = P.get('pas_n', 0.50)*X+0.55*w        # le pas des fûts du n, d'axe à axe
        self.ybr = P.get('branche', 0.56)*X            # où l'arche naît dans le fût
        self.ybp = P.get('branche_panse', 0.62)*X      # où la panse de a d g q (b p) naît dans le fût
        self.rc = 0.10*X+0.35*w                        # rayon du crochet de sortie (plus grand qu'un demi-trait au plus gras)
        self.rd = 0.11*X+0.38*w                        # rayon du crochet d'un jambage (f g j y)
        # L'APPROCHE D'UN FÛT, minuscules et capitales, donnée aux deux graisses extrêmes (linéaire entre les deux). Les
        # deux se règlent à part : le fût d'une minuscule porte la sortie, qui avance déjà vers la voisine ; celui d'une
        # capitale n'a rien (sinon, au rapport fixe de sb_stem, les capitales se serrent : « HIJKLMN » se touche presque).
        ws = sorted(P['weights'].values()); f_ = (w-ws[0])/((ws[-1]-ws[0]) or 1.0)
        lc, uc = P.get('sb_stem', [56, 36]), P.get('sb_stem_uc', [100, 84])
        n_, u_ = lc[0]+(lc[1]-lc[0])*f_, uc[0]+(uc[1]-uc[0])*f_
        self.sb = dict(lc_S=n_, lc_R=0.60*n_, uc_S=u_, uc_R=0.70*u_)

    def glyph(self, name, uni=None, case='lc', sb=('S', 'S'), ax=None, lref=None):
        g = Plume(self, name, uni, case, sb, ax, lref)
        g.crochets = []                                # les crochets de sortie dessinés (squelette) : un seul dessin
        self.glyphs[name] = g
        return g

class Plume(G0.Glyph):
    """Une lettre écrite à la plume ronde. `dx` décale tout le dessin (pour une forme contextuelle, au temps 2)."""
    dx = 0.0

    def f(self, p):
        if isinstance(p, F): return (p[0], p[1])
        return self.C.tf((p[0]+self.dx, p[1]))

    def chemin(self, x, y, a, l=None):
        return Chemin(self, x, y, a, l)

    def trait(self, ch, bouts='01', w=None):
        """Épaissit un geste (Chemin) du trait de la plume ; ses bouts sont des demi-disques."""
        w = self.C.w if w is None else w
        try: st = Stroke(ch.sk, w)
        except ValueError as e:
            from pen import _frame
            segs = ch.sk.segs
            coude = next((i for i in range(len(segs)-1) if abs(cross(_frame(segs[i], 1)[1], _frame(segs[i+1], 0)[1])) > 0.035
                          or dot(_frame(segs[i], 1)[1], _frame(segs[i+1], 0)[1]) < 0), None)
            raise ValueError(f"{self.name} : {e} — coude après le segment {coude} de {len(segs)}"
                             + (f", en ({segs[coude][-1][0]:.0f}, {segs[coude][-1][1]:.0f})" if coude is not None else ''))
        c = capsule(st, bouts)
        self.curves.append(c); self.skel += list(ch.sk.segs); self.parts.append(('curve', [c], []))
        return st

    def rond(self, cx, cy, rx, ry, k=None):
        return self.ring(cx, cy, rx, ry, self.C.w, self.C.sq if k is None else k)

    def point(self, cx, cy, d):
        c = oval_contour(self.f((cx, cy)), d/2, KC)
        self.curves.append(c); self.parts.append(('curve', [c], []))



# ----------------------------------------------------------------------------- les gestes communs
def crochet(g, ch, x):
    """LA SORTIE : un fût qui descend en x tourne vers la droite sur la ligne et remonte un peu, à 50°. Court : c'est
    la fin naturelle du geste, pas un trait de liaison. Le même pour toutes les lettres (g.crochets le garde)."""
    C = g.C; r = C.rc
    ch.droite(x, C.yb+r).vers(x+r, C.yb, 0).vers(x+1.8*r, C.yb+0.62*r, 50)
    g.crochets.append(ch.sk.segs[-2:])
    return ch


def jambage(g, ch, x):
    """Le crochet d'un jambage (f g j y) : la sortie en miroir, un peu plus grande, sous la ligne."""
    C = g.C; r = C.rd; yd = C.DSC-C.ov+C.w/2
    return ch.droite(x, yd+r).vers(x-r, yd, 180).vers(x-1.7*r, yd+0.55*r, 130)


def arche(g, xa, xb):
    """Une arche qui naît DANS le fût en xa (à la branche ybr, en biais) et redescend en xb : le Chemin qui descend."""
    C = g.C; d = xb-xa
    return g.chemin(xa, C.ybr, 72).vers(xa+0.50*d, C.top, 0).vers(xb, C.top-0.48*d, -90)


def cuvette(g, xa, xb):
    """L'arche retournée (u, y) : le fût en xa descend, tourne en bas et remonte rentrer dans le fût en xb."""
    C = g.C; d = xb-xa
    return g.chemin(xa, C.tc, -90).droite(xa, C.yb+0.48*d).vers(xa+0.50*d, C.yb, 0).vers(xb, C.X-C.ybr, 72)


def panse_gauche(g, xs, d):
    """La panse de a d g q, à gauche du fût en xs : elle naît dans le fût (ybp), fait le tour et y rentre en bas."""
    C = g.C; cy = 0.5*(C.top+C.yb)
    return (g.chemin(xs, C.ybp, 108).vers(xs-0.52*d, C.top, 180).vers(xs-d, cy, -90).vers(xs-0.48*d, C.yb, 0)
            .vers(xs, C.X-C.ybp, 72))


# ----------------------------------------------------------------------------- les minuscules
def minuscules(C):
    w, X, ASC, DSC = C.w, C.X, C.ASC, C.DSC
    yb, top, tc, q = C.yb, C.top, C.tc, C.pn
    cy = 0.5*(top+yb); ry = 0.5*(top-yb)
    ya = ASC-w/2                                                         # haut d'une montante
    dd = C.P.get('dot', 1.25)*w                                          # le point : un disque un peu plus large que le trait
    t_s = X+0.6*(ASC-X)                                                  # hauteur du t et du haut du point (un repère)
    y_pt = t_s-dd/2                                                      # le point du i et du j
    x0 = w/2                                                             # l'axe du premier fût

    def G(nom, uni, ax): return C.glyph(nom, uni, 'lc', ax=ax)

    # --- i ı j l : un fût et sa sortie (j : son jambage).
    for nom, uni in (('dotlessi', 0x131), ('i', 0x69)):
        g = G(nom, uni, x0); g.trait(crochet(g, g.chemin(x0, tc, -90), x0))
        if nom == 'i': g.point(x0, y_pt, dd)
    xj = x0+1.2*C.rd
    g = G('j', 0x6A, xj); g.trait(jambage(g, g.chemin(xj, tc, -90), xj)); g.point(xj, y_pt, dd)
    g = G('l', 0x6C, x0); g.trait(crochet(g, g.chemin(x0, ya, -90), x0))

    # --- n m h : un fût jusqu'au pied, des arches nées dans le fût, la sortie.
    qm = 0.80*q
    for nom, uni, haut, pas_ in (('n', 0x6E, tc, [q]), ('m', 0x6D, tc, [qm, qm]), ('h', 0x68, ya, [q])):
        g = G(nom, uni, x0+0.5*sum(pas_))
        g.trait(g.chemin(x0, haut, -90).droite(x0, w/2))
        x = x0
        for i_, d in enumerate(pas_):
            ch = arche(g, x, x+d); x += d
            g.trait(ch.droite(x, w/2) if i_ < len(pas_)-1 else crochet(g, ch, x))

    # --- r : le fût, et le bras : le début d'une arche, qui s'arrête en retombant un peu.
    g = G('r', 0x72, x0+0.3*q)
    g.trait(g.chemin(x0, tc, -90).droite(x0, w/2))
    g.trait(g.chemin(x0, C.ybr, 72).vers(x0+0.50*q, top, 0).vers(x0+0.78*q, top-0.08*X, -38))

    # --- u y : l'arche retournée, le second fût et sa sortie (u) ou son jambage (y).
    g = G('u', 0x75, x0+0.5*q); g.trait(cuvette(g, x0, x0+q)); g.trait(crochet(g, g.chemin(x0+q, tc, -90), x0+q))
    g = G('y', 0x79, x0+0.5*q); g.trait(cuvette(g, x0, x0+q)); g.trait(jambage(g, g.chemin(x0+q, tc, -90), x0+q))

    # --- a d g q : la panse née dans le fût de droite ; le fût finit par la sortie (a d), un jambage (g), un bout rond (q).
    xs = x0+q
    for nom, uni, haut, bas in (('a', 0x61, tc, 'sortie'), ('d', 0x64, ya, 'sortie'), ('g', 0x67, tc, 'jambage'),
                                ('q', 0x71, tc, 'rond')):
        g = G(nom, uni, xs-0.45*q)
        g.trait(panse_gauche(g, xs, q))
        ch = g.chemin(xs, haut, -90)
        g.trait(crochet(g, ch, xs) if bas == 'sortie' else jambage(g, ch, xs) if bas == 'jambage' else ch.droite(xs, DSC+w/2))

    # --- b p : le fût ; la panse naît dans le fût comme une arche. b : le fût tourne en bas et remonte la panse.
    g = G('b', 0x62, x0+0.5*q)
    g.trait(g.chemin(x0, ya, -90).droite(x0, yb+0.48*q).vers(x0+0.52*q, yb, 0).vers(x0+q, cy, 90).vers(x0+0.48*q, top, 180)
            .vers(x0, C.ybp, -108))
    g = G('p', 0x70, x0+0.5*q)
    g.trait(g.chemin(x0, tc, -90).droite(x0, DSC+w/2))
    g.trait(g.chemin(x0, C.ybp, 72).vers(x0+0.52*q, top, 0).vers(x0+q, cy, -90).vers(x0+0.48*q, yb, 180)
            .vers(x0, X-C.ybp, 108))

    # --- o c e œ : l'anneau, et ce qui en dérive.
    rxo = 0.47*q; cxo = rxo+w/2
    g = G('o', 0x6F, cxo); g.rond(cxo, cy, rxo, ry)
    rxc = 0.92*rxo; cxc = rxc+w/2
    g = G('c', 0x63, cxc); g.trait(arc_trait(g, cxc, cy, rxc, ry, 46, 314))

    def oeil(g, xl, y0):
        """L'œil du e, d'un seul geste : de la gauche, la barre monte vers la droite et tourne dans la panse, qui passe
        par son départ, fait le bas et finit comme le c."""
        rxe = 0.92*rxo
        ch = g.chemin(xl, y0, 20).vers(xl+2*rxe, 0.5*(y0+top)+0.03*X, 90).vers(xl+rxe, top, 180).vers(xl, y0, -90)
        P1, a1 = sur_arc(xl+rxe, cy, rxe, ry, C.sq, 180, 314)
        g.trait(ch.vers(xl+rxe, yb, 0).vers(P1[0], P1[1], a1))
        return rxe
    ye = 0.42*X+0.30*w                                                   # la barre part assez haut pour garder l'œil ouvert en gras
    g = G('e', 0x65, 0)
    g.ax = x0+oeil(g, x0, ye)
    g = G('oe', 0x153, cxo)
    g.rond(cxo, cy, rxo, ry); oeil(g, cxo+rxo, ye)

    # --- s : un seul geste, symétrique par demi-tour ; ses bouts finissent comme ceux du c.
    bw = 0.70*q; xl_ = x0; xr_ = x0+bw; xm = 0.5*(xl_+xr_)
    g = G('s', 0x73, xm)
    g.trait(g.chemin(xr_-0.06*bw, top-0.15*X, 118).vers(xm, top, 180).vers(xl_+0.02*bw, 0.5*(top+cy), -90)
            .vers(xm, cy, -12).vers(xr_-0.02*bw, 0.5*(yb+cy), -90).vers(xm, yb, 180).vers(xl_+0.06*bw, yb+0.15*X, 118))

    # --- t : un fût (sans attaque) qui monte au repère du t, et sa sortie ; la barre à la hauteur d'x, plus longue à droite.
    xt = x0+0.14*X
    g = G('t', 0x74, xt)
    g.trait(crochet(g, g.chemin(xt, t_s-w/2, -90), xt))
    ligne(g, (xt-0.14*X, tc), (xt+0.24*X, tc))

    # --- f : l'italique à jambage — le haut tourne à droite, le bas à gauche (le même crochet, retourné) ; la barre.
    rf = C.rd; xf = x0+1.7*rf; yfa = ASC+C.ov-w/2; yfd = DSC-C.ov+w/2
    g = G('f', 0x66, xf)
    g.trait(g.chemin(xf+1.7*rf, yfa-0.55*rf, 130).vers(xf+rf, yfa, 180).vers(xf, yfa-rf, -90).droite(xf, yfd+rf)
            .vers(xf-rf, yfd, 180).vers(xf-1.7*rf, yfd+0.55*rf, 130))
    ligne(g, (xf-0.16*X, tc), (xf+0.26*X, tc))

    # --- k : le fût, le bras et la jambe (des diagonales : bouts ronds) ; la jambe part du bras.
    g = G('k', 0x6B, x0+0.3*q)
    g.trait(g.chemin(x0, ya, -90).droite(x0, w/2))
    A0, A1 = (x0, 0.30*X), (x0+0.80*q, tc)
    ligne(g, A0, A1)
    K = add(A0, mul(sub(A1, A0), 0.40))
    ligne(g, K, (x0+0.86*q, w/2))

    # --- v w x z : des diagonales.
    V = 0.92*q
    g = G('v', 0x76, x0+0.5*V); ligne(g, (x0, tc), (x0+0.5*V, yb)); ligne(g, (x0+0.5*V, yb), (x0+V, tc))
    Ww = 1.50*q; ym = 0.80*X-w/2
    g = G('w', 0x77, x0+0.5*Ww)
    pts = [(x0, tc), (x0+0.25*Ww, yb), (x0+0.5*Ww, ym), (x0+0.75*Ww, yb), (x0+Ww, tc)]
    for a_, b_ in zip(pts, pts[1:]): ligne(g, a_, b_)
    Xx = 0.86*q
    g = G('x', 0x78, x0+0.5*Xx); ligne(g, (x0, tc), (x0+Xx, w/2)); ligne(g, (x0, w/2), (x0+Xx, tc))
    Z = 0.80*q
    g = G('z', 0x7A, x0+0.5*Z)
    ligne(g, (x0, tc), (x0+Z, tc)); ligne(g, (x0+Z, tc), (x0, w/2)); ligne(g, (x0, w/2), (x0+Z, w/2))


# ----------------------------------------------------------------------------- capitales, chiffres, signes
# Des romaines écrites à la même plume ronde, penchées comme les minuscules : mêmes bouts ronds, mêmes panses. Deux
# traits qui se rejoignent en un point y font un angle net dedans et rond dehors : c'est ce que fait une plume ronde.
def ligne(g, p0, p1):
    """Un trait droit, bouts ronds."""
    g.trait(g.chemin(p0[0], p0[1], angle(sub(p1, p0))).droite(*p1))


def arc_trait(g, cx, cy, rx, ry, a0, a1, k=None):
    """Un Chemin qui commence par un arc d'ovale (de a0 vers a1) : à épaissir ou à prolonger."""
    k = g.C.sq if k is None else k
    P = super_arc(cx, cy, rx, ry, k, a0, a1)[0]
    return g.chemin(P[0][0], P[0][1], angle(sub(P[1], P[0]))).arc(cx, cy, rx, ry, a0, a1, k)


def capitales(C):
    w, H = C.w, C.CAP
    t, b = H-w/2, w/2                                                    # squelette d'un haut et d'un bas plats
    tO, bO = H+C.ovc-w/2, -C.ovc+w/2                                     # ... d'un haut et d'un bas ronds
    cy = 0.5*(tO+bO); ry = 0.5*(tO-bO); ym = 0.52*H; x0 = w/2
    sq = C.sqc

    def G(nom, uni, ax=None): return C.glyph(nom, uni, 'uc', ax=ax)

    def panse_droite(g, y0, y1, xd, ou=1.0):
        """Une panse à droite d'un fût (B D P R) : du fût, à plat, un demi-ovale, retour au fût."""
        r = 0.5*(y0-y1)
        g.trait(g.chemin(x0, y0, 0).droite(xd, y0).vers(xd+r*ou, 0.5*(y0+y1), -90).vers(xd, y1, 180).droite(x0, y1))

    WA = 0.60*H+0.6*w; g = G('A', 0x41, WA/2)
    ligne(g, (0, b), (WA/2, t)); ligne(g, (WA/2, t), (WA, b))
    yA = 0.30*H; f_ = (yA-b)/(t-b); ligne(g, (f_*WA/2, yA), (WA-f_*WA/2, yA))
    g = G('B', 0x42); ligne(g, (x0, b), (x0, t))
    panse_droite(g, t, ym, 0.25*H, 0.95); panse_droite(g, ym, b, 0.29*H, 1.0)
    rxO = 0.34*H+0.10*w; cxO = rxO+w/2
    g = G('C', 0x43, cxO); g.trait(arc_trait(g, cxO, cy, 0.94*rxO, ry, 48, 312, sq))
    g = G('D', 0x44); ligne(g, (x0, b), (x0, t))
    g.trait(g.chemin(x0, t, 0).droite(0.20*H, t).vers(0.62*H, 0.5*H, -90).vers(0.20*H, b, 180).droite(x0, b))
    WE = 0.40*H+0.5*w
    g = G('E', 0x45); ligne(g, (x0, b), (x0, t)); ligne(g, (x0, t), (WE, t)); ligne(g, (x0, ym), (0.86*WE, ym)); ligne(g, (x0, b), (WE, b))
    g = G('F', 0x46); ligne(g, (x0, b), (x0, t)); ligne(g, (x0, t), (WE, t)); ligne(g, (x0, ym), (0.86*WE, ym))
    g = G('G', 0x47, cxO)
    g.trait(arc_trait(g, cxO, cy, rxO, ry, 48, 360, sq))
    ligne(g, (cxO+rxO, cy), (cxO+0.30*rxO, cy))
    WH = 0.50*H+w
    g = G('H', 0x48, WH/2); ligne(g, (x0, b), (x0, t)); ligne(g, (WH-x0, b), (WH-x0, t)); ligne(g, (x0, ym), (WH-x0, ym))
    g = G('I', 0x49, x0); ligne(g, (x0, b), (x0, t))
    rJ = 0.16*H+0.2*w; xJ = 2*rJ+w/2
    g = G('J', 0x4A, xJ-rJ); g.trait(g.chemin(xJ, t, -90).droite(xJ, bO+rJ).vers(xJ-rJ, bO, 180).vers(xJ-2*rJ, bO+0.7*rJ, 100))
    WK = 0.44*H+0.6*w
    g = G('K', 0x4B); ligne(g, (x0, b), (x0, t)); ligne(g, (x0, 0.40*H), (WK, t)); ligne(g, (x0+0.36*(WK-x0), 0.40*H+0.36*(t-0.40*H)), (WK, b))
    g = G('L', 0x4C); ligne(g, (x0, b), (x0, t)); ligne(g, (x0, b), (0.90*WE, b))
    WM = 0.68*H+1.0*w
    g = G('M', 0x4D, WM/2); ligne(g, (x0, b), (x0, t)); ligne(g, (x0, t), (WM/2, b)); ligne(g, (WM/2, b), (WM-x0, t)); ligne(g, (WM-x0, t), (WM-x0, b))
    WN = 0.52*H+w
    g = G('N', 0x4E, WN/2); ligne(g, (x0, b), (x0, t)); ligne(g, (x0, t), (WN-x0, b)); ligne(g, (WN-x0, b), (WN-x0, t))
    g = G('O', 0x4F, cxO); g.rond(cxO, cy, rxO, ry, sq)
    yP = 0.42*H
    g = G('P', 0x50); ligne(g, (x0, b), (x0, t)); panse_droite(g, t, yP, 0.24*H)
    g = G('Q', 0x51, cxO); g.rond(cxO, cy, rxO, ry, sq); ligne(g, (cxO+0.25*rxO, 0.18*H), (cxO+1.10*rxO, C.DSC/2+w/2))
    g = G('R', 0x52); ligne(g, (x0, b), (x0, t)); panse_droite(g, t, yP, 0.24*H); ligne(g, (0.24*H, yP), (0.52*H+0.3*w, b))
    WS = 0.46*H+0.6*w
    g = G('S', 0x53, WS/2)
    g.trait(g.chemin(0.93*WS, 0.80*H, 110).vers(0.52*WS, tO, 180).vers(x0+0.02*WS, 0.74*H, -90).vers(0.50*WS, 0.51*H, -10)
            .vers(WS-x0, 0.25*H, -90).vers(0.48*WS, bO, 180).vers(0.03*WS, 0.20*H, 115))
    WT = 0.48*H+0.6*w
    g = G('T', 0x54, WT/2); ligne(g, (0, t), (WT, t)); ligne(g, (WT/2, t), (WT/2, b))
    rU = 0.24*H+0.25*w
    g = G('U', 0x55, x0+rU)
    g.trait(g.chemin(x0, t, -90).droite(x0, bO+rU).vers(x0+rU, bO, 0).vers(x0+2*rU, bO+rU, 90).droite(x0+2*rU, t))
    WV = 0.56*H+0.5*w
    g = G('V', 0x56, WV/2); ligne(g, (0, t), (WV/2, b)); ligne(g, (WV/2, b), (WV, t))
    WW = 0.90*H+0.8*w
    g = G('W', 0x57, WW/2)
    for a_, b_ in (((0, t), (0.25*WW, b)), ((0.25*WW, b), (0.5*WW, 0.78*H)), ((0.5*WW, 0.78*H), (0.75*WW, b)), ((0.75*WW, b), (WW, t))):
        ligne(g, a_, b_)
    WX = 0.52*H+0.6*w
    g = G('X', 0x58, WX/2); ligne(g, (0, b), (WX, t)); ligne(g, (0, t), (WX, b))
    WY = 0.54*H+0.6*w; yY = 0.44*H
    g = G('Y', 0x59, WY/2); ligne(g, (0, t), (WY/2, yY)); ligne(g, (WY, t), (WY/2, yY)); ligne(g, (WY/2, yY), (WY/2, b))
    WZ = 0.48*H+0.6*w
    g = G('Z', 0x5A, WZ/2); ligne(g, (0.04*WZ, t), (WZ, t)); ligne(g, (WZ, t), (0, b)); ligne(g, (0, b), (WZ, b))
    rxo = 0.30*H+0.1*w; xso = 2*rxo+w/2
    g = G('OE', 0x152, rxo+w/2)
    g.rond(rxo+w/2, cy, rxo, ry, sq); ligne(g, (xso, b), (xso, t))
    ligne(g, (xso, t), (xso+0.30*H, t)); ligne(g, (xso, ym), (xso+0.26*H, ym)); ligne(g, (xso, b), (xso+0.30*H, b))


def chiffres(C):
    w, H = C.w, C.CAP
    t, b = H-w/2, w/2
    tO, bO = H+C.ovc-w/2, -C.ovc+w/2
    sq = C.sqc

    def G(nom, uni, ax=None): return C.glyph(nom, uni, 'fig', ax=ax)
    Wf = 0.40*H+1.0*w                                                    # largeur commune des chiffres ronds
    r0 = 0.5*Wf-w/2
    g = G('zero', 0x30, Wf/2); g.rond(Wf/2, 0.5*(tO+bO), r0, 0.5*(tO-bO), sq)
    x1 = 0.20*H+w/2
    g = G('one', 0x31); ligne(g, (x1-0.20*H, 0.72*H), (x1, t)); ligne(g, (x1, t), (x1, b))
    g = G('two', 0x32, Wf/2)
    g.trait(g.chemin(0.06*Wf, 0.70*H, 72).vers(0.50*Wf, tO, 0).vers(Wf-w/2, 0.70*H, -90).vers(w/2, b, -128))
    ligne(g, (w/2, b), (Wf, b))
    g = G('three', 0x33, Wf/2)
    g.trait(g.chemin(0.06*Wf, 0.80*H, 65).vers(0.50*Wf, tO, 0).vers(0.90*Wf-w/2, 0.76*H, -90).vers(0.42*Wf, 0.53*H, 180))
    g.trait(g.chemin(0.42*Wf, 0.53*H, 0).vers(Wf-w/2, 0.27*H, -90).vers(0.50*Wf, bO, 180).vers(0.03*Wf, 0.20*H, 115))
    W4 = 0.46*H+w; x4 = 0.70*W4; y4 = 0.28*H
    g = G('four', 0x34); ligne(g, (x4, t), (w/2, y4)); ligne(g, (w/2, y4), (W4, y4)); ligne(g, (x4, t), (x4, b))
    g = G('five', 0x35, Wf/2)
    x5 = 0.16*Wf+w/2
    ligne(g, (x5, t), (0.95*Wf, t)); ligne(g, (x5, t), (x5-0.02*H, 0.56*H))
    g.trait(g.chemin(x5-0.02*H, 0.56*H, 20).vers(0.52*Wf, 0.60*H, 0).vers(Wf-w/2, 0.31*H, -90).vers(0.48*Wf, bO, 180).vers(0.03*Wf, 0.18*H, 115))
    ry6 = 0.30*H; cy6 = bO+ry6
    g = G('six', 0x36, Wf/2); g.rond(Wf/2, cy6, r0, ry6, sq)
    g.trait(g.chemin(w/2, cy6, 90).vers(0.55*Wf, tO, 0).vers(0.92*Wf, 0.88*H, -40))
    g = G('nine', 0x39, Wf/2); g.rond(Wf/2, tO-ry6, r0, ry6, sq)
    g.trait(g.chemin(Wf-w/2, tO-ry6, -90).vers(0.45*Wf, bO, 180).vers(0.08*Wf, 0.12*H, 140))
    g = G('seven', 0x37); ligne(g, (0.02*Wf, t), (Wf, t)); ligne(g, (Wf, t), (0.30*Wf, b))
    g = G('eight', 0x38, Wf/2)
    ryl = 0.27*H; ryu = 0.5*(tO-bO)-ryl
    g.rond(Wf/2, bO+ryl, r0, ryl, sq); g.rond(Wf/2, bO+2*ryl+ryu, 0.86*r0, ryu, sq)
    We = 0.44*H+w
    g = G('euro', 0x20AC, We/2)
    g.trait(arc_trait(g, 0.55*We, 0.5*(tO+bO), 0.5*We-w/2, 0.5*(tO-bO), 48, 312, sq))
    for y_ in (0.40*H, 0.60*H): ligne(g, (0.02*We, y_), (0.62*We, y_))


def signes(C):
    w, X, H, DSC = C.w, C.X, C.CAP, C.DSC
    dd = C.P.get('dot', 1.25)*w; r = dd/2
    axe = 0.5*H                                                          # l'axe des signes des chiffres (règle 27)

    def G(nom, uni, ax=None): return C.glyph(nom, uni, 'punct', ax=ax)

    def virgule(g, x, y, ouvrante=False):
        """La virgule PART DU POINT (règle 9 bis) : un seul trait, large comme le point à sa tête (le bout rond de la
        plume appuyée), qui s'affine en tournant d'une seule courbe vers le bas et la gauche. Ouvrante (‘ “) : la même,
        retournée, la tête en bas."""
        if ouvrante:
            g.trait(g.chemin(x, y, 120, dd).vers(x+0.70*r, y+2.1*r, 55, l=0.62*w))
        else:
            g.trait(g.chemin(x, y, -60, dd).vers(x-0.70*r, y-2.1*r, -125, l=0.62*w))
    g = G('period', 0x2E); g.point(r, r, dd)
    g = G('comma', 0x2C); virgule(g, r, r)
    g = G('colon', 0x3A); g.point(r, r, dd); g.point(r, X-r, dd)
    g = G('semicolon', 0x3B); virgule(g, r, r); g.point(r, X-r, dd)
    g = G('exclam', 0x21); ligne(g, (r, H-w/2), (r, 0.32*H)); g.point(r, r, dd)
    Wq = 0.34*H+0.6*w
    g = G('question', 0x3F)
    g.trait(g.chemin(0.04*Wq, 0.76*H, 70).vers(0.50*Wq, H+C.ovc-w/2, 0).vers(Wq-w/2, 0.74*H, -90).vers(0.50*Wq, 0.46*H, -120)
            .vers(0.42*Wq, 0.30*H, -90))
    g.point(0.42*Wq, r, dd)
    yq = H-r; yo = H-3.1*r
    g = G('quoteright', 0x2019); virgule(g, r, yq)
    g = G('quoteleft', 0x2018); virgule(g, r, yo, True)
    g = G('quotedblright', 0x201D); virgule(g, r, yq); virgule(g, 3.4*r, yq)
    g = G('quotedblleft', 0x201C); virgule(g, r, yo, True); virgule(g, 3.4*r, yo, True)
    g = G('quotesingle', 0x27); ligne(g, (w/2, H-w/2), (w/2, H-0.28*H))
    g = G('quotedbl', 0x22); ligne(g, (w/2, H-w/2), (w/2, H-0.28*H)); ligne(g, (2.4*w+30, H-w/2), (2.4*w+30, H-0.28*H))
    Wh = 0.26*H+0.3*w
    g = G('hyphen', 0x2D, Wh/2); ligne(g, (0, axe), (Wh, axe))
    g = G('hyphen.bdc', None, Wh/2); ligne(g, (0, 0.5*X), (Wh, 0.5*X))
    g = G('endash', 0x2013); ligne(g, (0, axe), (0.70*H, axe))
    g = G('emdash', 0x2014); ligne(g, (0, axe), (1.30*H, axe))
    pw = 0.54*H
    g = G('minus', 0x2212); ligne(g, (0, axe), (pw, axe))
    g = G('plus', 0x2B); ligne(g, (0, axe), (pw, axe)); ligne(g, (pw/2, axe-pw/2), (pw/2, axe+pw/2))
    de = 0.10*H+0.45*w
    g = G('equal', 0x3D); ligne(g, (0, axe+de), (pw, axe+de)); ligne(g, (0, axe-de), (pw, axe-de))
    sx = 0.36*pw
    g = G('multiply', 0xD7); ligne(g, (0, axe-sx), (2*sx, axe+sx)); ligne(g, (0, axe+sx), (2*sx, axe-sx))
    g = G('slash', 0x2F); ligne(g, (0, -0.12*H), (0.34*H, H+0.04*H))
    pt, pb = H+0.08*H, DSC*0.55; cyp = 0.5*(pt+pb); ryp = 0.5*(pt-pb)-w/2; rxp = 0.9*ryp
    g = G('parenleft', 0x28); g.trait(arc_trait(g, rxp+w/2, cyp, rxp, ryp, 118, 242, KC))
    g = G('parenright', 0x29); g.trait(arc_trait(g, -rxp*math.cos(math.radians(62))+w/2, cyp, rxp, ryp, 62, -62, KC))
    hg = 0.42*X+0.3*w; dg = 0.18*H+0.3*w; yg = 0.5*X; stg = 0.62*dg+1.2*w

    def chevron(g, xa, xo):
        ligne(g, (xo, yg+hg/2), (xa, yg)); ligne(g, (xa, yg), (xo, yg-hg/2))
    g = G('guillemotleft', 0xAB); chevron(g, w/2, w/2+dg); chevron(g, w/2+stg, w/2+stg+dg)
    g = G('guillemotright', 0xBB); chevron(g, w/2+dg, w/2); chevron(g, w/2+stg+dg, w/2+stg)
    rdg = 0.09*H+0.25*w
    g = G('degree', 0xB0); g.ring(rdg+w/2, H-rdg-w/2, rdg, rdg, 0.8*w, KC)
    g = G('periodcentered', 0xB7); g.point(r, 0.5*X, dd)
    pn = 0.14*H; en = 0.22*H+0.55*w; Wn = 0.34*H+pn+en+1.0*w; xn = 0.5*(Wn-pn-en)
    g = G('numbersign', 0x23, Wn/2)
    for x_ in (xn, xn+en): ligne(g, (x_, 0.5*w+0.02*H), (x_+pn, H-0.5*w-0.02*H))
    for y_ in (axe-0.5*en, axe+0.5*en): ligne(g, (0, y_), (Wn, y_))
    ryp_ = 0.22*H-0.5*w+0.25*w; rxp_ = 0.10*H+0.34*w; lp_ = 2*rxp_+w; Wp = 2*lp_+0.14*H+0.7*w
    g = G('percent', 0x25)
    g.ring(0.5*lp_, H+C.ovc-w/2-ryp_, rxp_, ryp_, w, C.sqc); g.ring(Wp-0.5*lp_, -C.ovc+w/2+ryp_, rxp_, ryp_, w, C.sqc)
    ligne(g, (0.5*(Wp-0.5*H), w/2), (0.5*(Wp+0.5*H), H-w/2))
    # @ : un a (anneau et fût), dont le fût tourne sous la lettre, remonte à droite et l'entoure d'un seul geste.
    Wat = 0.95*H+1.45*w; hat, bat = 0.97*H, 0.55*DSC
    cya = 0.5*(hat+bat); Rya = 0.5*(hat-bat)-w/2; Rxa = 0.5*Wat-w/2
    r2x = 0.078*H+0.68*w; xsa = Wat-w/2-2*r2x
    rya_ = 0.24*(hat-bat)-w/2; rxa_ = 0.5*(xsa-1.5*w-(0.22*H-0.5*w))
    g = G('at', 0x40, Wat/2)
    g.ring(xsa-rxa_, cya, rxa_, rya_, w, C.sqc)
    g.trait(g.chemin(xsa, cya+rya_+0.25*w, -90).droite(xsa, cya).arc(xsa+r2x, cya, r2x, 0.80*rya_, 180, 360, KC)
            .arc(0.5*Wat, cya, Rxa, Rya, 0, 300, C.sqc))
    # & : un seul geste (signes.py) — jambe, boucle du haut, traverse, panse du bas, bras.
    import signes as S_
    He = H+2*C.ovc-w; y0e = -C.ovc+w/2
    rxb_e = 0.262*He+0.13*w; rxt_e = 0.178*He+0.10*w
    panse_e = (w/2+rxb_e, y0e+0.270*He, rxb_e, 0.270*He)
    boucle_e = (w/2+rxb_e+0.038*He, y0e+He-0.192*He, rxt_e, 0.192*He)
    pied_e = (w/2+2.60*rxb_e, w/2)
    t1e, t2e, b1e = S_.esperluette(pied_e, boucle_e, panse_e, KC)
    pb_, tb_ = S_.sur_ovale(panse_e, KC, -32.0, 1)
    P1 = super_arc(boucle_e[0], boucle_e[1], boucle_e[2], boucle_e[3], KC, t1e, t2e)[0][0]
    g = G('ampersand', 0x26)
    g.trait(g.chemin(*pied_e, angle(sub(P1, pied_e))).arc(*boucle_e, t1e, t2e, KC).arc(*panse_e, b1e, 328.0, KC)
            .droite(pb_[0]+(0.24*He+0.22*w)*tb_[0], pb_[1]+(0.24*He+0.22*w)*tb_[1]))
    g = C.glyph('space', [0x20, 0xA0], 'punct', None); g.width = C.P.get('espace', 330)+0.2*w
    g = C.glyph('.notdef', None, 'uc'); g.stem(210, 0, H, 420)


def accents(C):
    """Les accents : de petits traits de la même plume (la graisse du texte), posés au-dessus de la hauteur d'x ; « .case »,
    au-dessus des capitales, un peu plus bas sur elles. Centrés sur x = 0 (ax = 0) : build.py les pose sur l'axe de la lettre."""
    w = C.w; dd = C.P.get('dot', 1.25)*w
    for sfx, base_y, k, ok in (('', C.X, 1.0, True), ('.case', C.CAP, 0.80, False)):
        y0 = base_y+0.10*C.X+0.5*w; ha = (0.20*C.X+0.2*w)*k
        g = C.glyph('acute'+sfx, 0xB4 if ok else None, 'mark', ax=0.0); ligne(g, (-0.30*ha, y0), (0.30*ha, y0+ha))
        g = C.glyph('grave'+sfx, 0x60 if ok else None, 'mark', ax=0.0); ligne(g, (0.30*ha, y0), (-0.30*ha, y0+ha))
        Wc = 0.26*C.X+1.2*w
        g = C.glyph('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=0.0)
        ligne(g, (-Wc/2, y0), (0, y0+0.9*ha)); ligne(g, (0, y0+0.9*ha), (Wc/2, y0))
        gap = 0.9*dd+0.10*C.X
        g = C.glyph('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=0.0)
        g.point(-gap/2, y0+0.45*dd, 0.92*dd); g.point(gap/2, y0+0.45*dd, 0.92*dd)
    rc = 0.06*C.X+0.25*w
    g = C.glyph('cedilla', 0xB8, 'mark', ax=0.0)
    g.trait(g.chemin(0.0, 0.0, -80).vers(0.6*rc, -0.10*C.X-rc, -90).vers(-0.4*rc, -0.10*C.X-2.2*rc, 200))



def build_glyphs(C):
    minuscules(C); capitales(C); chiffres(C); signes(C); accents(C)
    return C.glyphs


# ----------------------------------------------------------------------------- déclarations (build.py, check.py)
COMPOSITES = G0.COMPOSITES
# Le trait d'union collé à une minuscule descend au milieu des minuscules (règle 27), comme dans toutes les bases. C'est
# la seule substitution du temps 1 : aucune lettre n'a de variante contextuelle.
APRES = [('hyphen', 'a b c d e f g h i j k l m n o p q r s t u v w x y z oe', 'hyphen.bdc')]
