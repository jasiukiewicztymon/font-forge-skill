"""gothique.py — recettes de la base GOTHIQUE : la lettre brisée (une textura modernisée), à la plume plate.

L'outil est celui du calame (gestes.Nib) — un bec plat tenu à angle fixe (40° par défaut), qui ne tourne jamais —, aux
coins vifs (BecCarre, plus bas). Ce qui fait la gothique, c'est la façon de le conduire :
  * des FÛTS verticaux, serrés ; chaque fût commence par le LOSANGE de tête (le bec descend un instant en travers de
    lui-même, vers le bas à droite, puis tombe) et finit par le losange de pied (le même geste, en bas) ;
  * des courbes BRISÉES en OGIVE : un arrondi devient deux pans qui se rejoignent en pointe — un délié « / » qui monte
    exactement dans l'angle du bec (le plus fin possible) et un plein « \\ » qui descend. Le haut et le bas du o,
    l'épaule du n, la cuve du u, le crochet du j : la même ogive partout ;
  * les diagonales : « \\ » pleines, « / » déliées, sans rien régler ;
  * le POINT est le carré du bec posé sur la pointe (i, j, ponctuation, tréma) : le losange de tête sans fût.

Chaque trait est UN geste, écrit comme le scribe l'écrit (le u en deux traits, le o en un seul) : une ligne brisée de
traits DROITS, et le bec posé à chaque coin (`brisee`). Tout est polygone : le moteur soude les traits d'une lettre en
un seul contour, et les coins restent nets. Les courbes ne servent qu'à la virgule et à la cédille.

w = épaisseur d'un fût vertical ; la largeur du bec s'en déduit. Les cotes sont données par les bords VISIBLES (haut
d'un losange, bas d'un pied, pointe d'une ogive) : les fonctions retirent ce que le bec ajoute.
"""
import math
import gestes
from gestes import Nib
from pen import unit, sub, add, mul, dot, left
from glyphs import COMPOSITES, _Poly  # noqa (le compilateur lit la liste dans glyphs)
import variantes

# Variantes de lettres : {lettre: {nom: description}}. La PREMIÈRE entrée est la forme par défaut de ces recettes ;
# le style en choisit une autre avec "variantes": {"a": "..."} (python3 aide.py variantes <style>.json).
VARIANTES = {}

# LE TRAIT D'UNION SUIT CE QU'IL ACCOMPAGNE : centré sur l'axe des chiffres, il redescend au milieu des minuscules
# quand il suit une minuscule (hyphen.bdc, posé par build.py — voir roseau.py, glyphs.py).
APRES = [('hyphen', 'a b c d e f g h i j k l m n o p q r s t u v w x y z oe', 'hyphen.bdc')]


class BecCarre(Nib):
    """Le bec de la gothique : le même bec plat que le calame (largeur 2a, épaisseur 2b, angle fixe), mais aux coins
    vifs. Son bord est un SUPER-OVALE |x/a|^p + |y/b|^p = 1 : p = 2 redonne l'ellipse du calame (gestes.Nib), dont les
    flancs sont des arcs — le raccord d'un délié et d'un fût y devient un quart d'ovale, mou ; p = 6 (réglage
    "nib_coins") donne un bec presque rectangulaire, qui laisse aux brisures leur angle net. Seul `sup` (et `half`)
    change : la plume (gestes.NibStroke) et les traits droits ne lisent que lui."""

    def __init__(self, a, b, deg, p=6.0):
        super().__init__(a, b, deg); self.p = float(p); self.q = self.p/(self.p-1.0)

    def _h(self, x, y):
        q = self.q; return (abs(self.a*x)**q+abs(self.b*y)**q)**(1.0/q)

    def sup(self, n):
        """Point du bec le plus avancé dans la direction n : le gradient de la fonction d'appui du super-ovale."""
        x, y = dot(n, self.v), dot(n, self.u); h = self._h(x, y); q = self.q
        sg = lambda t: 1.0 if t >= 0 else -1.0
        gx = self.a*(abs(self.a*x)/h)**(q-1.0)*sg(x); gy = self.b*(abs(self.b*y)/h)**(q-1.0)*sg(y)
        return add(mul(self.v, gx), mul(self.u, gy))

    def half(self, d):
        n = left(unit(d)); return self._h(dot(n, self.v), dot(n, self.u))


class Ctx(gestes.Ctx):
    def __init__(self, P, w, slant=0.0):
        super().__init__(P, w, slant)
        th = P.get('nib_angle', 40.0); flat = P.get('nib_flat', 0.30); p = P.get('nib_coins', 6.0)
        c, s = math.cos(math.radians(th)), math.sin(math.radians(th)); q = p/(p-1.0)
        a = (self.w/2)/((c**q+(flat*s)**q)**(1.0/q))          # demi-largeur du bec pour qu'un fût fasse w
        self.nib = BecCarre(a, flat*a, th, p); self.S = 2*a
        self.vx, self.vy = self.nib.sup((1.0, 0.0))            # fût : demi-épaisseur, et montée de sa taille en biais
        self.hx, self.hy = self.nib.sup((0.0, 1.0))            # point le plus haut du bec posé (avancée, hauteur)


def build_glyphs(C):
    P = C.P; X, CAP, ASC, DSC = C.X, C.CAP, C.ASC, C.DSC
    w, S, nib = C.w, C.S, C.nib
    vx, vy, hx, hy = C.vx, C.vy, C.hx, C.hy
    ov, ovc = C.ov, C.ovc
    G = C.glyph
    dw = w-C.w0
    variantes.acces(C.P, VARIANTES, __name__)                  # vérifie la clé "variantes" du style (aucune variante encore)
    th = math.radians(nib.deg); cth, sth = math.cos(th), math.sin(th)
    Dg = (sth, -cth)                                           # le plein « \ » : en travers du bec, vers le bas à droite
    ht = nib.a*sth                                             # hauteur de la pointe du bec au-dessus de son centre
    tv = math.tan(th)                                          # pente du délié (dans l'angle du bec)
    ap = math.radians(P.get('brisure', 36.0)); tp = math.tan(ap)   # pente du plein d'une ogive
    Ld = P.get('losange', 0.55)*S                              # le losange : le bec avance de Ld en travers de lui-même
    petit = BecCarre(0.62*nib.a, 0.62*nib.b, nib.deg, nib.p)               # le bec tenu plus léger : °, guillemets, barres du €
    C.sb = dict(lc_S=50-0.40*dw, lc_R=32-0.3*dw, uc_S=60-0.40*dw, uc_R=38-0.3*dw)

    # ------------------------------------------------------------------ les traits
    # Un geste de plume le long d'une ligne brisée est UN polygone, le contour exact de la trace du bec : en avançant,
    # le bord droit ; au bout, la taille du bec ; en revenant, le bord gauche ; au départ, la taille du bec. À chaque
    # coin, du côté EXTÉRIEUR du virage, le bord suit le bec lui-même (le super-ovale, d'une taille à l'autre) : un angle
    # net quand les deux traits partent des deux pointes du bec (le haut d'une ogive), un pan coupé le long du bec quand
    # ils partent de ses deux côtés (le coin d'une barre et d'un fût, au 5) ; du côté INTÉRIEUR, le croisement des deux
    # bords. Aucun sommet n'est partagé entre deux polygones : le moteur soude les gestes d'une lettre en un contour
    # (build.learn_welds), la même soudure à toutes les graisses. Un geste ne repasse jamais sur lui-même (la soudure
    # ne sait pas lire un polygone qui se croise) : celui qui revient dans son propre fût (b d g q e 6 9 B D &) est
    # écrit en deux morceaux qui se recouvrent, coupés au milieu d'un trait droit.
    def arc_du_bec(sa, sb, nb):
        """Le bord du bec, de son point sa à son point sb, en tournant dans le sens direct : lu sur une grille FIXE de
        32 directions (celles qui tombent dans l'arc, à distance de ses bouts), puis élagué à l'échelle du bec — le nombre
        de points ne dépend que des directions des traits, le même à toutes les graisses, et deux points ne s'entassent
        jamais (arrondis, deux sommets se confondraient dans un master)."""
        e = 2.0/nb.p
        par = lambda s: math.atan2(math.copysign(abs(dot(s, nb.u)/nb.b)**(nb.p/2.0), dot(s, nb.u)),
                                   math.copysign(abs(dot(s, nb.v)/nb.a)**(nb.p/2.0), dot(s, nb.v)))
        t1 = par(sa); dt = (par(sb)-t1) % (2*math.pi); arc = []
        for i_ in range(32):
            u_ = (i_*2*math.pi/32-t1) % (2*math.pi)
            if 0.06 < u_ < dt-0.06:
                c_, s_ = math.cos(t1+u_), math.sin(t1+u_)
                arc.append((u_, add(mul(nb.v, nb.a*math.copysign(abs(c_)**e, c_)), mul(nb.u, nb.b*math.copysign(abs(s_)**e, s_)))))
        net = []
        for _, p in sorted(arc):
            if math.hypot(*sub(p, net[-1] if net else sa)) > 0.07*nb.a and math.hypot(*sub(p, sb)) > 0.07*nb.a: net.append(p)
        return net

    def croise(p, d, q, e):
        """Croisement de la droite (p, d) et de la droite (q, e)."""
        den = d[0]*e[1]-d[1]*e[0]; t = ((q[0]-p[0])*e[1]-(q[1]-p[1])*e[0])/den
        return add(p, mul(d, t))

    def contour_geste(Q, nb):
        """Le polygone (sens direct) de la trace du bec le long de la ligne brisée ouverte Q (points de l'espace final)."""
        m = len(Q)-1; D = [unit(sub(Q[k+1], Q[k])) for k in range(m)]
        Lf = [nb.sup(left(d)) for d in D]; Rt = [mul(s, -1) for s in Lf]
        droit, gauche_ = [add(Q[0], Rt[0])], []
        for k in range(1, m):
            d1, d2 = D[k-1], D[k]; cr = d1[0]*d2[1]-d1[1]*d2[0]
            if abs(cr) < 1e-9 and dot(d1, d2) > 0: continue
            if cr > 0:                                         # virage à gauche : la droite est l'extérieur
                droit += [add(Q[k], p) for p in [Rt[k-1]]+arc_du_bec(Rt[k-1], Rt[k], nb)+[Rt[k]]]
                gauche_.append(croise(add(Q[k], Lf[k-1]), d1, add(Q[k], Lf[k]), d2))
            else:                                              # virage à droite : la gauche est l'extérieur
                droit.append(croise(add(Q[k], Rt[k-1]), d1, add(Q[k], Rt[k]), d2))
                gauche_.append([add(Q[k], p) for p in [Lf[k]]+arc_du_bec(Lf[k], Lf[k-1], nb)+[Lf[k-1]]])
        droit += [add(Q[m], Rt[m-1]), add(Q[m], Lf[m-1])]
        pts = list(droit)
        for x in reversed(gauche_): pts += x if isinstance(x, list) else [x]
        pts.append(add(Q[0], Lf[0]))
        return pts

    def brisee(g, pts, ferme=False, hide='', nb=None):
        """UN geste de plume le long d'une ligne brisée (voir plus haut). ferme : un anneau [pointe du haut, flanc
        gauche haut, flanc gauche bas, pointe du bas, flanc droit bas, flanc droit haut] — écrit en deux moitiés qui se
        recouvrent sur ses deux flancs verticaux (un polygone qui se refermerait sur lui-même ne se souderait pas)."""
        nb = nb or nib
        if ferme:
            n = len(pts); k1, k2 = 1, 1+n//2
            q = lambda k: pts[k % n]
            brisee(g, [mi(q(k1), q(k1+1))]+[q(k) for k in range(k1+1, k2+1)]+[mi(q(k2), q(k2+1), 0.65)], nb=nb)
            brisee(g, [mi(q(k2), q(k2+1))]+[q(k) for k in range(k2+1, k1+n+1)]+[mi(q(k1), q(k1+1), 0.65)], nb=nb)
            return
        Q = [g.f(p) for p in pts]
        c = contour_geste(Q, nb); g.lines.append(_Poly(c))
        for a_, b_ in zip(Q, Q[1:]): g.skel.append(('L', a_, b_))
        d0, d1_ = unit(sub(Q[1], Q[0])), unit(sub(Q[-1], Q[-2])); s0, s1_ = nb.sup(left(d0)), nb.sup(left(d1_))
        bouts = ([(sub(Q[0], s0), add(Q[0], s0))] if '0' in hide else [])+([(sub(Q[-1], s1_), add(Q[-1], s1_))] if '1' in hide else [])
        g.parts.append(('poly', c, bouts))

    def mi(p, q, k=0.5):
        """Un point du trait de p à q (au milieu par défaut) : là où l'on coupe un geste qui revient sur lui-même."""
        return (p[0]+k*(q[0]-p[0]), p[1]+k*(q[1]-p[1]))

    def trait(g, p0, p1, hide='', nb=None):
        brisee(g, [p0, p1], hide=hide, nb=nb)

    def bord_y(prev, J, nxt, haut, nb=None):
        """Écart vertical entre le nœud J d'un coin et le haut (ou le bas) de l'empreinte du bec qui le fait."""
        return (nb or nib).sup((0.0, 1.0))[1]*(1 if haut else -1)

    def cale(prev, x, nxt, y, haut, nb=None):
        """Le nœud d'abscisse x dont le coin a son bord visible en y."""
        return (x, y-bord_y(prev, None, nxt, haut, nb))

    def vise(cibles, nb=None):
        """Les nœuds d'une ligne brisée dont on donne, pour chacun, l'abscisse et le bord VISIBLE en haut ('h') ou en
        bas ('b') — ou None : le nœud est donné tel quel. Un bout libre est coupé par le bec : son bord visible dépend
        de la direction du trait, qui dépend des nœuds ; quelques passes suffisent."""
        nb = nb or nib; J = [(x, y) for x, y, _ in cibles]
        for _ in range(6):
            K_ = list(J)
            for i_, (x, y, s_) in enumerate(cibles):
                if s_ is None: continue
                if i_ in (0, len(J)-1):
                    o_ = J[1] if i_ == 0 else J[-2]; e_ = abs(nb.sup(left(unit(sub(J[i_], o_))))[1])
                    K_[i_] = (x, y-e_ if s_ == 'h' else y+e_)
                else:
                    K_[i_] = (x, y-bord_y(J[i_-1], J[i_], J[i_+1], s_ == 'h', nb))
            J = K_
        return J

    DH, DP = (cth, sth), (math.cos(ap), -math.sin(ap))         # délié qui monte, plein qui descend
    dyh, dyb = hy, -hy                                         # le coin d'une ogive : l'empreinte du bec, au-dessus (au-dessous) du nœud

    def oh(x1, x2, ytop, xm=None):
        """Haut brisé (ogive) entre deux axes : délié de x1 jusqu'à la pointe (bord visible ytop), plein jusqu'à x2.
        Rend (nœud sur x1, pointe, nœud sur x2)."""
        xm = (x1+x2)/2 if xm is None else xm; T = (xm, ytop-dyh)
        return (x1, T[1]-(xm-x1)*tv), T, (x2, T[1]-(x2-xm)*tp)

    def ob(x1, x2, ybot, xm=None):
        """Bas brisé : plein de x1 jusqu'à la pointe (bord visible ybot), délié jusqu'à x2 (le haut retourné)."""
        xm = (x1+x2)/2 if xm is None else xm; T = (xm, ybot-dyb)
        return (x1, T[1]+(xm-x1)*tp), T, (x2, T[1]+(x2-xm)*tv)

    def tete(x, ytop):
        """Losange de tête d'un fût d'axe x (son sommet en ytop) : [départ, nœud sur l'axe]."""
        A = (x-Ld*Dg[0], ytop-ht); return [A, (x, A[1]-Ld*cth)]

    def pied(x, ybot):
        """Losange de pied (son bas en ybot) : [nœud sur l'axe, fin]."""
        E = (x+Ld*Dg[0], ybot+ht); return [(x, E[1]+Ld*cth), E]

    def tete_libre(p):
        """Le losange posé AVANT un nœud p : un délié qui part d'un bout libre commence par une tête (a, T, 2, ?)."""
        return (p[0]-Ld*Dg[0], p[1]-Ld*Dg[1])

    def fut(g, x, ytop, ybot, hide=''):
        brisee(g, tete(x, ytop)+pied(x, ybot), hide=hide)

    Lp = P.get('point', 0.90)*S                                # le point : le bec avance de presque sa largeur (un carré sur la pointe)

    def point(g, cx, ytop, k=1.0):
        """Le point : le losange du bec seul, centré sur cx, son sommet en ytop — le geste de la tête des fûts, sans fût."""
        L = k*Lp; A = (cx-0.5*L*Dg[0], ytop-ht); trait(g, A, add(A, mul(Dg, L)))

    def h_point(k=1.0): return k*Lp*cth+2*ht                   # hauteur d'un point
    def l_point(k=1.0): return k*Lp*sth+2*nib.a*cth            # largeur d'un point

    def epine(g, x, ytop):
        """L'épine des capitales : un losange posé contre le flanc gauche du fût, à mi-hauteur (bout caché dans le fût)."""
        A, B = tete(x, ytop); trait(g, A, B, hide='1')

    def ronde(g, x1, x2, yt, yb):
        P1, T, P2 = oh(x1, x2, yt); b1, B, b2 = ob(x1, x2, yb)
        brisee(g, [T, P1, b1, B, b2, P2], ferme=True)
        return P1, T, P2, b1, B, b2

    # ======================================================================== BAS DE CASSE
    cn = 108-0.55*dw                    # contre-forme du n (blanc entre deux fûts) : elle cède un peu au gras
    Wn = 2*w+cn                         # largeur d'encre du n
    x1 = vx; x2 = Wn-vx; x3 = x2+w+cn
    Wo = Wn+8; xo2 = Wo-vx
    yt, yb = X+ov, -ov

    g = G('o', 0x6F); ronde(g, x1, xo2, yt, yb); g.ax = Wo/2
    # n m r : le fût qui porte une épaule n'a PAS de losange de tête ; l'épaule naît de son coin, comme le haut du o.
    # Le n s'écrit d'un seul geste : un pied, le fût, l'ogive, le second fût, un pied. C'est ce qui le sépare du u en
    # petit corps : en haut, le n a UNE pointe ; le u, deux têtes (avec une tête au premier fût, le n se lisait u).
    pied_ = lambda x: pied(x, yb)[::-1]                            # le pied, parcouru de bas en haut
    p1, T, p2 = oh(x1, x2, yt)
    g = G('n', 0x6E); brisee(g, pied_(x1)+[p1, T, p2]+pied(x2, yb)); g.ax = Wn/2
    g = G('m', 0x6D); brisee(g, pied_(x1)+[p1, T, p2]+pied(x2, yb))
    p1, T, p2 = oh(x2, x3, yt); brisee(g, [p1, T, p2]+pied(x3, yb), hide='0')
    g = G('h', 0x68); fut(g, x1, ASC+ov, yb)
    p1, T, p2 = oh(x1, x2, yt); brisee(g, [p1, T, p2]+pied(x2, yb), hide='0')
    g = G('u', 0x75)
    b1, B, b2 = ob(x1, x2, yb); brisee(g, tete(x1, yt)+[b1, B, b2], hide='1'); fut(g, x2, yt, yb); g.ax = Wn/2
    for nm, un in (('i', 0x69), ('dotlessi', 0x131)):
        g = G(nm, un); fut(g, x1, yt, yb); g.ax = x1
        if nm == 'i': point(g, x1, ASC)
    g = G('l', 0x6C); fut(g, x1, ASC+ov, yb)

    Po1, To, Po2 = oh(x1, xo2, yt); bo1, Bo, bo2 = ob(x1, xo2, yb)    # le o, que b d p q g reprennent
    g = G('b', 0x62); brisee(g, tete(x1, ASC+ov)+[bo1, Bo, bo2, Po2, To, mi(To, Po1)]); brisee(g, [mi(To, Po1, 0.25), Po1], hide='1')
    g = G('d', 0x64); brisee(g, tete(xo2, ASC+ov)+[bo2, Bo, bo1, Po1, To, mi(To, Po2)]); brisee(g, [mi(To, Po2, 0.25), Po2], hide='1')
    g = G('p', 0x70); fut(g, x1, yt, DSC); brisee(g, [Po1, To, Po2, bo2, Bo, bo1], hide='01')
    g = G('q', 0x71); brisee(g, [mi(bo2, Bo), Bo, bo1, Po1, To, Po2]+pied(xo2, DSC)); brisee(g, [bo2, mi(bo2, Bo, 0.75)], hide='0')
    for n_ in 'bdpq': C.glyphs[n_].ax = Wo/2
    # g : le o, et le fût de droite qui descend dans le crochet (le bas d'une ogive, ouvert à gauche)
    g = G('g', 0x67); c1, Bc, c2 = ob(x1, xo2, DSC-ov)
    brisee(g, [mi(bo2, Bo), Bo, bo1, Po1, To, Po2, c2, Bc, c1]); brisee(g, [bo2, mi(bo2, Bo, 0.75)], hide='0'); g.ax = Wo/2
    # j : un fût qui descend dans le même crochet
    xj = x2-x1+vx; c1, Bc, c2 = ob(x1, xj, DSC-ov)
    g = G('j', 0x6A); brisee(g, tete(xj, yt)+[c2, Bc, c1]); point(g, xj, ASC); g.ax = xj

    # c, e : le o ouvert à droite ; l'œil du e est fermé par un délié qui descend vers la gauche, dans l'angle du bec
    Wc = Wo-0.12*cn; xc2 = Wc-vx
    p1, T, p2 = oh(x1, xc2, yt); q1, Bq, q2 = ob(x1, xc2, yb)
    # la sortie (le délié qui remonte de la pointe du bas) file 0,4 fût au-delà de l'axe : sa taille arrive au bord du fût
    # d'en face à toute graisse — sinon, en gras, le bas du c et du e « s'arrête trop tôt » (règle 29)
    sortie = lambda p: (p[0]+0.40*w, p[1]+0.40*w*tv)
    g = G('c', 0x63); brisee(g, [p2, T, p1, q1, Bq, sortie(q2)]); g.ax = Wc/2
    ye = 0.62*X; pe = (xo2, ye)
    qe = (x1, ye-(xo2-x1)*tv)
    g = G('e', 0x65); brisee(g, [mi(qe, pe), pe, Po2, To, Po1, bo1, Bo, sortie(bo2)]); brisee(g, [qe, mi(qe, pe, 0.75)], hide='0'); g.ax = Wo/2

    # a : le haut du o (le délié part d'un losange libre), le fût à droite, une panse brisée en bas à gauche
    p1, T, p2 = oh(x1, x2, yt)
    g = G('a', 0x61); brisee(g, [tete_libre(p1), p1, T, p2]+pied(x2, yb))
    ya = 0.60*X; q1 = (x1, ya-(x2-x1)*tv); r1, Br, r2 = ob(x1, x2, yb)
    brisee(g, [(x2, ya), q1, r1, Br, r2], hide='01'); g.ax = Wn/2

    # r : le n sans son second fût ; f : le fût monte et tourne en ogive ; t : fût court
    Wr = 0.80*Wn; xr2 = Wr-vx
    g = G('r', 0x72); p1, T, p2 = oh(x1, xr2, yt); brisee(g, pied_(x1)+[p1, T, p2])
    lb, rb = vx+0.18*cn, vx+0.55*cn                            # barre du f et du t : elle dépasse du fût des deux côtés, à toute graisse
    g = G('f', 0x66); p1, T, p2 = oh(x1, xr2, ASC+ov); brisee(g, [p2, T, p1]+pied(x1, yb))
    trait(g, (x1-lb, X-hy), (x1+rb, X-hy))
    g = G('t', 0x74); fut(g, x1, X+(ASC-X)*0.6, yb); trait(g, (x1-lb, X-hy), (x1+rb, X-hy))

    # k : fût, bras (un délié qui monte jusqu'à une pointe, puis un plein court), jambe pleine « \ »
    g = G('k', 0x6B); fut(g, x1, ASC+ov, yb)
    # la pointe du bras reste à distance du fût à toute graisse (sinon le bec posé y touche le fût en gras seulement)
    Pk = (x1, 0.40*X); xk = x1+0.93*w+0.48*cn; fk = lambda J: (J[0]+0.36*cn+0.30*w, J[1]-(0.36*cn+0.30*w)*tp)
    Tk = cale(Pk, xk, fk, yt, True); brisee(g, [Pk, Tk, fk(Tk)], hide='0')
    brisee(g, vise([(x1, 0.40*X, None), (x2+0.30*cn, 0.0, 'b')]), hide='0')

    # v w y : le second fût s'arrête à mi-hauteur ; le délié remonte de la pointe jusqu'à lui (le u qui s'ouvre)
    yv = 0.46*X

    def jonction_v(xa, xb):
        """Le fût de gauche (tête), le plein jusqu'à la pointe du bas, le délié qui remonte jusqu'au fût de droite."""
        xv = xa+0.38*(xb-xa); pa = lambda J: (xa, J[1]+(xv-xa)*tp)
        Tv = cale(pa, xv, (xb, yv), yb, False)
        return tete(xa, yt)+[pa(Tv), Tv, (xb, yv)]
    fin_v = lambda xb: [tete(xb, yt)[1], tete(xb, yt)[0]]        # remonter le fût de droite jusqu'à sa tête
    g = G('v', 0x76); brisee(g, jonction_v(x1, x2)+fin_v(x2))
    g = G('w', 0x77); brisee(g, jonction_v(x1, x2), hide='1'); brisee(g, jonction_v(x2, x3)+fin_v(x3))
    g = G('y', 0x79); brisee(g, jonction_v(x1, x2), hide='1'); c1, Bc, c2 = ob(x1, x2, DSC-ov)
    brisee(g, tete(x2, yt)+[c2, Bc, c1])

    # x : un plein « \ » et un délié « / » ; z : deux barres et une diagonale
    Wx = Wn+0.2*cn
    g = G('x', 0x78); brisee(g, vise([(vx, yt, 'h'), (Wx-vx, yb, 'b')])); brisee(g, vise([(vx+0.05*cn, 0.0, 'b'), (Wx-vx-0.05*cn, X, 'h')]))
    Wz = Wn
    g = G('z', 0x7A); z0, z1, z2, z3 = (hx, X-hy), (Wz-hx, X-hy), (hx, hy), (Wz-hx, hy)
    brisee(g, [z0, z1, z2, z3])

    # s : le haut gauche du o, une épine pleine « \ », le bas droit du o
    Ws = Wn; xs2 = Ws-vx; p1, T, p2 = oh(x1, xs2, yt); q1, Bq, q2 = ob(x1, xs2, yb)
    g = G('s', 0x73); brisee(g, [p2, T, p1, (x1, 0.64*X), (xs2, 0.36*X), q2, Bq, q1])

    # œ : le o et le e, qui partagent un fût
    g = G('oe', 0x153); _, _, Po2_, _, _, bo2_ = ronde(g, x1, xo2, yt, yb); xe = xo2-x1
    Te = (xo2+0.5*xe, yt-hy); Be = (xo2+0.5*xe, yb+hy); pe2 = (xo2+xe, ye)
    P1e = Po2_; P2e = (xo2+xe, Te[1]-0.5*xe*tp)                     # le e naît aux coins mêmes du o (même géométrie à toute graisse)
    b1e = bo2_; b2e = (xo2+xe, Be[1]+0.5*xe*tv)
    brisee(g, [(xo2, ye-xe*tv), pe2, P2e, Te, P1e], hide='01'); brisee(g, [b1e, Be, sortie(b2e)], hide='0')

    # ======================================================================== CAPITALES
    # Les minuscules, en plus large et plus haut, avec les mêmes traits ; une seule parure : l'ÉPINE, un losange posé
    # contre le flanc gauche du fût principal, à mi-hauteur. N'en ont pas : les capitales sans fût vertical à gauche
    # (A M N V W X Y Z S), et les anneaux fermés O Q Œ — leur flanc est un trait de l'anneau, et l'anneau garde partout
    # l'épaisseur du bec (contrôle PLUME).
    H = CAP; Yt, Yb = H+ovc, -ovc
    ck = 196-0.70*dw                    # contre-forme d'une capitale
    yep = 0.60*H                        # haut de l'épine

    WO = 2*w+ck+40; xO2 = WO-vx
    g = G('O', 0x4F, 'uc'); ronde(g, x1, xO2, Yt, Yb); g.ax = WO/2
    g = G('Q', 0x51, 'uc'); _, _, _, _, Bq, _ = ronde(g, x1, xO2, Yt, Yb); g.ax = WO/2
    q0 = (Bq[0]-0.25*S, Bq[1]+0.25*S*tp)                         # la queue part DANS le plein du bas, pas de sa pointe
    brisee(g, vise([(q0[0], q0[1], None), (xO2+0.12*ck, DSC/2, 'b')]), hide='0')
    WC = WO-0.14*ck; xC2 = WC-vx
    P1c, Tc, P2c = oh(x1, xC2, Yt); b1c, Bc_, b2c = ob(x1, xC2, Yb)
    g = G('C', 0x43, 'uc'); brisee(g, [P2c, Tc, P1c, b1c, Bc_, b2c]); epine(g, x1, yep); g.ax = WC/2
    g = G('G', 0x47, 'uc'); g.ax = WC/2
    brisee(g, [P2c, Tc, P1c, b1c, Bc_, b2c, (xC2, 0.50*H-hy), (xC2-0.30*ck, 0.50*H-hy)]); epine(g, x1, yep)   # barre du G = barre du E
    WE = WC-0.08*ck; xE2 = WE-vx
    P1e, Te, P2e = oh(x1, xE2, Yt); b1e, Be, b2e = ob(x1, xE2, Yb)
    g = G('E', 0x45, 'uc'); brisee(g, [P2e, Te, P1e, b1e, Be, b2e]); epine(g, x1, yep); g.ax = WE/2
    trait(g, (x1, 0.50*H-hy), (x1+0.62*(xE2-x1), 0.50*H-hy), hide='0')
    g = G('F', 0x46, 'uc'); brisee(g, [P2e, Te, P1e]+pied(x1, Yb)); epine(g, x1, yep)
    trait(g, (x1, 0.50*H-hy), (x1+0.62*(xE2-x1), 0.50*H-hy), hide='0')
    g = G('L', 0x4C, 'uc'); brisee(g, tete(x1, Yt)+[b1e, Be, b2e]); epine(g, x1, yep)

    WD = WO; xD2 = WD-vx
    P1d, Td, P2d = oh(x1, xD2, Yt); b1d, Bd, b2d = ob(x1, xD2, Yb)
    g = G('D', 0x44, 'uc'); brisee(g, tete(x1, Yt)+[b1d, Bd, b2d, P2d, Td, mi(Td, P1d)]); brisee(g, [mi(Td, P1d, 0.25), P1d], hide='1')
    epine(g, x1, yep)   # le fût tourne dans la panse : pas de pied
    # B : la panse du bas est celle du D ; la panse du haut se ferme par un délié qui descend jusqu'à la pointe de celle
    # du bas, dans le prolongement de son délié — la taille du B est UN trait fin, comme la barre de l'œil du e
    WB = WO-0.10*ck; xB2 = WB-vx; xBu = xB2-0.12*ck; yw = 0.54*H; xw = 0.5*(x1+xB2)
    T1 = oh(x1, xBu, Yt)[1]; Tl = (xw, yw)
    Pu1, Pu2 = (x1, T1[1]-(T1[0]-x1)*tv), (xBu, T1[1]-(xBu-T1[0])*tp); bu2 = (xBu, yw+(xBu-xw)*tv)
    Pl1, Pl2 = (x1, yw-(xw-x1)*tv), (xB2, yw-(xB2-xw)*tp)
    bl1, Bl, bl2 = ob(x1, xB2, Yb)
    g = G('B', 0x42, 'uc'); brisee(g, tete(x1, Yt)+[bl1, Bl, bl2, Pl2, Tl, mi(Tl, Pl1)]); brisee(g, [mi(Tl, Pl1, 0.25), Pl1], hide='1')
    brisee(g, [Pu1, T1, Pu2, bu2, Tl], hide='01'); epine(g, x1, yep)
    WP = WB; xP2 = xBu+0.04*ck; yr = 0.42*H; xrr = 0.5*(x1+xP2)
    T1p = oh(x1, xP2, Yt)[1]; Pp1, Pp2 = (x1, T1p[1]-(T1p[0]-x1)*tv), (xP2, T1p[1]-(xP2-T1p[0])*tp)
    Bp = (xrr, yr); bp1, bp2 = (x1, yr+(xrr-x1)*tp), (xP2, yr+(xP2-xrr)*tv)
    for nm, un in (('P', 0x50), ('R', 0x52)):
        g = G(nm, un, 'uc'); fut(g, x1, Yt, Yb); brisee(g, [Pp1, T1p, Pp2, bp2, Bp, bp1], hide='01'); epine(g, x1, yep)
    brisee(g, vise([(Bp[0], Bp[1], None), (xP2+0.12*ck, 0.0, 'b')]), hide='0')                  # la jambe du R : un plein qui part de la pointe de la panse

    WH = 2*w+ck; xH2 = WH-vx
    g = G('H', 0x48, 'uc'); fut(g, x1, Yt, Yb); fut(g, xH2, Yt, Yb); epine(g, x1, yep)
    trait(g, (x1, 0.48*H-hy), (xH2, 0.48*H-hy), hide='01')
    g = G('I', 0x49, 'uc'); fut(g, x1, Yt, Yb); epine(g, x1, yep); g.ax = x1
    xJ = 0.80*cn+x1; c1, Bj, c2 = ob(xJ-(x2-x1), xJ, DSC-ov)
    g = G('J', 0x4A, 'uc'); brisee(g, tete(xJ, Yt)+[c2, Bj, c1]); epine(g, xJ, yep); g.ax = xJ
    WK = WH-0.10*ck; xK2 = WK-vx
    g = G('K', 0x4B, 'uc'); fut(g, x1, Yt, Yb); epine(g, x1, yep)
    TK = (x1+0.60*(xK2-x1), Yt-hy); PK = (x1, 0.40*H)
    brisee(g, [PK, TK, (xK2+0.05*ck, TK[1]-0.40*(xK2-x1)*tp)], hide='0')
    brisee(g, vise([(x1, 0.40*H, None), (xK2+0.10*ck, 0.0, 'b')]), hide='0')
    g = G('U', 0x55, 'uc'); b1u, Bu, b2u = ob(x1, xH2, Yb)
    brisee(g, tete(x1, Yt)+[b1u, Bu, b2u], hide='1'); fut(g, xH2, Yt, Yb); epine(g, x1, yep); g.ax = WH/2

    # M N : deux fûts et des diagonales ; le V du M s'arrête au-dessus de la ligne
    WM = 2*w+1.55*ck; xM2 = WM-vx; tl, tr = tete(x1, Yt), tete(xM2, Yt)
    g = G('M', 0x4D, 'uc'); brisee(g, tl+pied(x1, Yb)); brisee(g, tr+pied(xM2, Yb))
    dans = lambda p: (p[0], p[1]-0.35*S)                         # un bout caché pris dans le fût, sous le coin de sa tête
    VM = (0.5*(x1+xM2), 0.30*H); brisee(g, [dans(tl[1]), VM, dans(tr[1])], hide='01'); epine(g, x1, yep)
    WN = WH+0.08*ck; xN2 = WN-vx; tl, tr = tete(x1, Yt), tete(xN2, Yt); pl, pr = pied(x1, Yb), pied(xN2, Yb)
    g = G('N', 0x4E, 'uc'); brisee(g, tl+pl); brisee(g, tr+pr); trait(g, dans(tl[1]), (pr[0][0], pr[0][1]+0.35*S), hide='01'); epine(g, x1, yep)

    # A V W X Y : un plein « \ », un délié « / »
    WA = WO+0.10*ck; xa_ = 0.5*WA
    g = G('A', 0x41, 'uc'); g.ax = xa_
    qa0, TA, qa1 = vise([(hx+0.02*ck, 0.0, 'b'), (xa_, Yt, 'h'), (WA-hx-0.02*ck, 0.0, 'b')]); brisee(g, [qa0, TA, qa1])
    yA = 0.30*H; f_ = lambda q: q[0]+(yA-q[1])/(TA[1]-q[1])*(TA[0]-q[0])
    trait(g, (f_(qa0), yA-hy), (f_(qa1), yA-hy), hide='01')
    WV = WA; xv_ = 0.5*WV
    g = G('V', 0x56, 'uc'); g.ax = xv_; brisee(g, vise([(hx+0.02*ck, H, 'h'), (xv_, Yb, 'b'), (WV-hx-0.02*ck, H, 'h')]))
    WW = 1.55*WV
    g = G('W', 0x57, 'uc'); wx = [hx+0.02*ck, 0.27*WW, 0.50*WW, 0.73*WW, WW-hx-0.02*ck]
    brisee(g, vise(list(zip(wx, [H, Yb, 0.80*H, Yb, H], 'hbhbh'))))
    WX = WA-0.05*ck
    g = G('X', 0x58, 'uc'); brisee(g, vise([(hx, H, 'h'), (WX-hx, 0.0, 'b')])); brisee(g, vise([(hx+0.06*ck, 0.0, 'b'), (WX-hx-0.06*ck, H, 'h')]))
    WY = WA-0.04*ck; xy_ = 0.5*WY; Py = (xy_, 0.44*H)
    g = G('Y', 0x59, 'uc'); brisee(g, vise([(hx, H, 'h'), (xy_, Py[1], None), (WY-hx, H, 'h')])); g.ax = xy_
    brisee(g, [Py]+pied(xy_, Yb), hide='0')
    WZ = WH
    g = G('Z', 0x5A, 'uc'); Z0, Z1, Z2, Z3 = (hx, H-hy), (WZ-hx, H-hy), (hx, hy), (WZ-hx, hy)
    brisee(g, [Z0, Z1, Z2, Z3])

    # S, T : le s, le toit d'ogive du T
    WS = WH-0.06*ck; xS2 = WS-vx; p1, Ts, p2 = oh(x1, xS2, Yt); q1, Bs, q2 = ob(x1, xS2, Yb)
    g = G('S', 0x53, 'uc'); brisee(g, [p2, Ts, p1, (x1, 0.66*H), (xS2, 0.34*H), q2, Bs, q1])
    WT = WH+0.42*ck; xt_ = 0.5*WT; p1, Tt, p2 = oh(hx+0.25*S, WT-hx, Yt, xt_)
    kT = 0.6*(0.5*(WH+0.12*ck)-hx)/(xt_-hx)                     # un T spacieux : le toit s'élargit sans tomber plus bas (il ne
    p1, p2 = (p1[0], Tt[1]-(Tt[1]-p1[1])*kT), (p2[0], Tt[1]-(Tt[1]-p2[1])*kT)   # devient pas une flèche)
    g = G('T', 0x54, 'uc'); brisee(g, [tete_libre(p1), p1, Tt, p2]); fut_t = [Tt]+pied(xt_, Yb)
    brisee(g, fut_t, hide='0'); epine(g, xt_, yep); g.ax = xt_

    # Œ : le O et le E, qui partagent un fût
    g = G('OE', 0x152, 'uc'); _, _, PO2_, _, _, bO2_ = ronde(g, x1, xO2, Yt, Yb); xe_ = xE2-x1
    hO_ = 0.5*(xO2-x1); Te = (xO2+hO_*tp/tv, Yt-hy); Be = (xO2+hO_*tv/tp, Yb+hy)   # pentes fixes : délié dans l'angle du bec, plein de l'ogive
    P1e = PO2_; P2e = (xO2+xe_, Te[1]-(xO2+xe_-Te[0])*tp)
    b1e = bO2_; b2e = (xO2+xe_, Be[1]+(xO2+xe_-Be[0])*tv)
    brisee(g, [P2e, Te, P1e], hide='1'); brisee(g, [b1e, Be, b2e], hide='0')
    trait(g, (xO2, 0.50*H-hy), (xO2+0.62*xe_, 0.50*H-hy), hide='0')

    # ======================================================================== CHIFFRES (hauteur des capitales)
    fig = lambda name, uni: G(name, uni, 'fig')
    WF = 2*w+0.62*ck+20; xF2 = WF-vx
    P1f, Tf, P2f = oh(x1, xF2, Yt); b1f, Bf, b2f = ob(x1, xF2, Yb)
    g = fig('zero', 0x30); ronde(g, x1, xF2, Yt, Yb); g.ax = WF/2
    g = fig('one', 0x31); x1_ = 0.62*WF; g.ax = x1_
    A1 = (x1_-Ld*Dg[0], Yt-hy); t1 = [A1, (x1_, A1[1]-Ld*cth)]
    brisee(g, [(A1[0]-0.30*WF, A1[1]-0.30*WF*tv)]+t1+pied(x1_, Yb))
    # 2 : le haut du o, un fût court, une diagonale raide jusqu'au pied, une base à plat
    g = fig('two', 0x32); y2 = 0.58*H
    brisee(g, [tete_libre(P1f), P1f, Tf, P2f, (xF2, y2), (x1, hy), (WF-hx+0.02*ck, hy)])
    # 3 : deux moitiés droites de o ; au milieu, un délié qui descend vers la gauche puis un plein qui repart
    g = fig('three', 0x33); ym3 = 0.55*H; xm3 = x1+0.10*(xF2-x1); t3 = 1.0              # le plein du milieu descend à 45°
    brisee(g, [tete_libre(P1f), P1f, Tf, P2f, (xF2, ym3+(xF2-xm3)*tv), (xm3, ym3), (xF2, ym3-(xF2-xm3)*t3), b2f, Bf, b1f])
    # 4 : un fût, une diagonale en délié, une barre
    g = fig('four', 0x34); x4 = 0.68*WF; t4 = tete(x4, Yt); y4 = 0.30*H
    brisee(g, t4+pied(x4, Yb)); brisee(g, [t4[1], (x1, y4), (WF-hx+0.04*ck, y4)], hide='0')
    # 5 : une barre, un fût court, le bas du 3
    g = fig('five', 0x35); y5 = 0.56*H; p1, T5, p2 = oh(x1, xF2, y5+hy+0.02*H)
    brisee(g, [(xF2, H-hy), (x1, H-hy), p1, T5, p2, b2f, Bf, b1f])
    # 6 et 9 : le haut du c et une ronde basse ; le 9 est le 6 retourné
    def six(g):
        y6 = 0.62*H; p1, T6, p2 = oh(x1, xF2, y6)
        brisee(g, [P2f, Tf, P1f, b1f, Bf, b2f, p2, T6, mi(T6, p1)]); brisee(g, [mi(T6, p1, 0.25), p1], hide='1')
    g = fig('six', 0x36); six(g); g.ax = WF/2
    g = fig('nine', 0x39); g.pre = lambda p: (WF-p[0], H-p[1]); six(g); g.ax = WF/2
    g = fig('seven', 0x37); x7 = 0.30*WF
    brisee(g, vise([(hx, H-hy, None), (xF2, H-hy, None), (x7, 0.0, 'b')])); g.ax = WF/2
    # 8 : deux rondes dont les pointes se rejoignent à la taille
    g = fig('eight', 0x38); y8 = 0.55*H; xc8 = WF/2; xu1, xu2 = x1+0.05*ck, xF2-0.05*ck
    Tu = oh(xu1, xu2, Yt)[1]
    brisee(g, [Tu, (xu1, Tu[1]-(xc8-xu1)*tv), (xu1, y8+(xc8-xu1)*tp), (xc8, y8), (xu2, y8+(xu2-xc8)*tv),
              (xu2, Tu[1]-(xu2-xc8)*tp)], ferme=True)
    brisee(g, [(xc8, y8), (x1, y8-(xc8-x1)*tv), b1f, Bf, b2f, (xF2, y8-(xF2-xc8)*tp)], ferme=True); g.ax = WF/2

    # ======================================================================== PONCTUATION ET SIGNES
    pun = lambda name, uni, sb=(0.6, 0.6): G(name, uni, 'pun', sb)
    hp, lp = h_point(), l_point(); cxp = 0.5*lp
    axe = 0.5*H                                                # l'axe des chiffres : tirets, + − = × s'y centrent

    def virgule(g, cx, ytop, flip=False):
        """Le point qui continue : le losange, puis le bec descend et tourne vers la gauche, en une seule courbe."""
        A = (cx-0.5*Lp*Dg[0], ytop-ht); B = add(A, mul(Dg, Lp)); E = (B[0]-0.30*S, B[1]-1.05*S)
        pts = [(A, Dg), (B, Dg), (E, (-0.42, -1.0), 0.45)]
        if flip:                                                # ‘ “ : la même virgule retournée, son point en bas
            c = (cx, ytop-0.5*(ytop-(E[1]-ht))); rot = lambda p: add(c, sub(c, p))
            pts = [(rot(E), (-0.42, -1.0), 0.45), (rot(B), Dg), (rot(A), Dg)]
        g.pl(pts)

    g = pun('period', 0x2E); point(g, cxp, hp)
    g = pun('colon', 0x3A); point(g, cxp, hp); point(g, cxp, X)
    g = pun('comma', 0x2C); virgule(g, cxp, hp)
    g = pun('semicolon', 0x3B); virgule(g, cxp, hp); point(g, cxp, X)
    g = pun('quoteright', 0x2019, (0.4, 0.4)); virgule(g, cxp, H)
    # ‘ “ : la virgule retournée ; son haut se cale sur la capitale, comme celui de ’ ” (le bout de sa queue n'est pas un repère)
    g = pun('quoteleft', 0x2018, (0.4, 0.4)); g.cale(lambda dy: virgule(g, cxp, H+dy, True), H, 'max')
    g = pun('quotedblright', 0x201D, (0.4, 0.4)); virgule(g, cxp, H); virgule(g, cxp+1.15*lp, H)
    g = pun('quotedblleft', 0x201C, (0.4, 0.4))
    g.cale(lambda dy: (virgule(g, cxp, H+dy, True), virgule(g, cxp+1.15*lp, H+dy, True)), H, 'max')
    g = pun('quotesingle', 0x27, (0.4, 0.4)); brisee(g, tete(cxp, H)+[(cxp, 0.68*H)])
    g = pun('quotedbl', 0x22, (0.4, 0.4))
    for dx_ in (0, 0.9*lp+0.12*X): brisee(g, tete(cxp+dx_, H)+[(cxp+dx_, 0.68*H)])
    g = pun('exclam', 0x21, (0.7, 0.7)); brisee(g, tete(cxp, Yt)+[(cxp, 0.30*H+vy)]); point(g, cxp, hp)
    Wq = 0.92*WF; xq2 = Wq-vx; xq = 0.48*Wq; p1, Tq, p2 = oh(x1, xq2, Yt)
    g = pun('question', 0x3F, (0.6, 0.6)); yq = 0.66*H
    brisee(g, [tete_libre(p1), p1, Tq, p2, (xq2, yq), (xq, yq-(xq2-xq)*tv), (xq, 0.30*H+vy)])
    point(g, xq, hp)
    for nm, un, L_, y_ in (('hyphen', 0x2D, 0.46*X, axe), ('hyphen.bdc', None, 0.46*X, 0.5*X), ('endash', 0x2013, X, axe),
                           ('emdash', 0x2014, 1.7*X, axe)):
        g = pun(nm, un, (0.5, 0.5)); trait(g, (hx, y_), (L_-hx, y_))
    g = pun('periodcentered', 0xB7); point(g, cxp, 0.5*X+0.5*hp)
    # ° : un petit o brisé, au bec léger (au plein trait, son œil se boucherait)
    g = pun('degree', 0xB0, (0.5, 0.5)); rd = 0.10*H+0.45*S; pd = petit.sup((0.0, 1.0)); pv = petit.sup((1.0, 0.0))
    xd1, xd2 = pv[0], 2*rd-pv[0]; hd = rd-pv[0]; Td = (rd, H-pd[1]); Bd = (rd, H-2*rd+pd[1])   # le o brisé, en petit
    brisee(g, [Td, (xd1, Td[1]-hd*tv), (xd1, Bd[1]+hd*tp), Bd, (xd2, Bd[1]+hd*tv), (xd2, Td[1]-hd*tp)], ferme=True, nb=petit)
    g = pun('slash', 0x2F, (0.3, 0.3)); trait(g, (hx, 0.45*DSC+hy), (0.50*X-hx, ASC-hy))
    Wpl = 0.84*X
    g = pun('minus', 0x2212); trait(g, (hx, axe), (Wpl-hx, axe))
    g = pun('plus', 0x2B); trait(g, (hx, axe), (Wpl-hx, axe)); trait(g, (Wpl/2, axe+Wpl/2-vy), (Wpl/2, axe-Wpl/2+vy))
    g = pun('equal', 0x3D)
    for y_ in (axe-0.12*H, axe+0.12*H): trait(g, (hx, y_), (Wpl-hx, y_))
    sx_ = 0.34*Wpl
    g = pun('multiply', 0xD7); trait(g, (0, axe+sx_), (2*sx_, axe-sx_)); trait(g, (0, axe-sx_), (2*sx_, axe+sx_))
    # # : deux fûts penchés, deux barres ; l'écart entre les barres compte leur épaisseur (une horizontale est un plein)
    pn_ = 0.15*H; en_ = 0.15*H+2.2*hy; Wn_ = 0.34*H+pn_+en_+2*vx; xn_ = 0.5*(Wn_-pn_-en_)
    g = pun('numbersign', 0x23, (0.5, 0.5))
    for x_ in (xn_, xn_+en_): trait(g, (x_, vy), (x_+pn_, H-vy))
    for y_ in (axe-0.5*en_, axe+0.5*en_): trait(g, (hx, y_), (Wn_-hx, y_))
    # % : deux petites rondes (leur œil garde sa largeur à toutes les graisses) et une barre oblique dans le couloir
    lz_ = 2*w+0.10*H; dz_ = 0.26*H; Wz_ = 2*lz_+dz_-0.02*H
    g = pun('percent', 0x25, (0.5, 0.5))
    ronde(g, x1, lz_-vx, Yt, 0.48*H); ronde(g, Wz_-lz_+vx, Wz_-vx, 0.52*H, Yb)
    trait(g, (0.5*(Wz_-dz_), hy), (0.5*(Wz_+dz_), H-hy))
    # @ : un a à un étage (la petite ronde et son fût) ; le fût descend sous la ronde, repart en délié et entoure la
    # lettre d'une grande ronde brisée, ouverte en bas à droite
    Wat = 0.90*H+1.2*w; hat, bat = 0.97*H, 0.50*DSC
    xo1_, xo2_ = vx, Wat-vx; xi2 = 0.66*Wat; xi1 = xi2-(0.30*H+0.3*w); yi1, yi2 = 0.18*H, 0.68*H
    g = pun('at', 0x40, (0.5, 0.5))
    ronde(g, xi1, xi2, yi2, yi1)
    Ro1, RoT, Ro2 = oh(xo1_, xo2_, hat); ro1, RoB, ro2 = ob(xo1_, xo2_, bat)
    yr = yi1-0.04*H; pr = (xo2_, yr+(xo2_-xi2)*tv)
    brisee(g, [(xi2, 0.5*(yi1+yi2)), (xi2, yr), pr, Ro2, RoT, Ro1, ro1, RoB, (RoB[0]+0.20*Wat, RoB[1]+0.20*Wat*tv)], hide='0')
    # & : une boucle brisée en haut ; une jambe pleine de la boucle au pied ; la panse du bas prolonge le délié de la
    # boucle, tourne en ogive et remonte en délié jusqu'à la jambe ; un bras à plat, comme la barre du t, croise la jambe
    WE_ = WO+0.10*ck; ye_ = 0.58*H; xl1, xl2 = x1+0.08*ck, 0.50*WE_+0.6*w   # la boucle s’élargit avec le trait : son œil reste ouvert
    g = pun('ampersand', 0x26, (0.5, 0.4))
    L1, LT, L2 = oh(xl1, xl2, Yt); l1, LB, l2 = ob(xl1, xl2, ye_)
    pj = (WE_-hx-0.04*ck, ht)
    # UN geste : la jambe monte du pied jusqu'à la pointe basse de la boucle, fait la boucle, et le délié de la boucle
    # revient finir dans cette pointe (le bec y est posé entre la jambe et la boucle : rien ne dépasse)
    brisee(g, [pj, LB, l1, L1, LT, L2, l2, mi(l2, LB)]); brisee(g, [mi(l2, LB, 0.25), LB], hide='1')
    jx = lambda y: LB[0]+(y-LB[1])*(pj[0]-LB[0])/(pj[1]-LB[1])      # l'axe de la jambe à la hauteur y
    q1e, Bqe, _ = ob(x1, 0.80*WE_, Yb, 0.36*WE_)
    s_ = (jx(Bqe[1])-Bqe[0])/(cth-sth*(pj[0]-LB[0])/(pj[1]-LB[1]))  # le délié de sortie rencontre l'axe de la jambe
    brisee(g, [LB, (x1, LB[1]-(LB[0]-x1)*tv), q1e, Bqe, add(Bqe, mul(DH, s_))], hide='01')
    ya_ = 0.44*H-hy; trait(g, (jx(ya_), ya_), (jx(ya_)+0.9*w+0.12*WE_, ya_), hide="0")   # le bras sort de la jambe vers la droite
    # € : le C, deux barres légères
    g = G('Euro', 0x20AC, 'fig'); brisee(g, [P2c, Tc, P1c, b1c, Bc_, b2c]); g.ax = WC/2
    hp_ = petit.sup((0.0, 1.0))
    for y_ in (0.58*H, 0.42*H): trait(g, (-0.10*ck, y_), (0.55*WC, y_), nb=petit)
    # parenthèses brisées : un délié, un fût, un plein — et l'inverse
    yp1, yp2 = ASC, 0.55*DSC; xpl, xpr = vx, vx+0.20*H
    g = pun('parenleft', 0x28, (0.5, 0.3))
    brisee(g, [(xpr, yp1-ht), (xpl, yp1-ht-(xpr-xpl)*tv), (xpl, yp2+ht+(xpr-xpl)*tp), (xpr, yp2+ht)])
    g = pun('parenright', 0x29, (0.3, 0.5))
    brisee(g, [(xpl, yp1-ht), (xpr, yp1-ht-(xpr-xpl)*tp), (xpr, yp2+ht+(xpr-xpl)*tv), (xpl, yp2+ht)])
    # guillemets : chevrons au bec léger
    hg = 0.30*X; dxg = 0.34*X; yg = 0.50*X; ps = petit.sup((0.0, 1.0))

    def chevron(g, x_apex, x_open):
        V_ = (x_apex, yg); dy_ = abs(x_open-x_apex)*hg/dxg                  # des bras de pente fixe
        brisee(g, [(x_open, yg+dy_), V_, (x_open, yg-dy_)], nb=petit)
    step = 0.40*X
    g = pun('guillemotleft', 0xAB, (0.5, 0.5)); chevron(g, 0, dxg); chevron(g, step, step+dxg)
    g = pun('guillemotright', 0xBB, (0.5, 0.5)); chevron(g, dxg, 0); chevron(g, step+dxg, step)
    # L'espace : les lettres de la gothique sont serrées ; le blanc visible entre deux mots reste un peu plus de deux
    # fois le blanc entre deux fûts. Il se serre en gras.
    g = pun('space', [0x20, 0xA0], None); g.width = 262-0.55*w

    # ======================================================================== ACCENTS
    def accent(g, p, deg, h, haut):
        """Trait d'accent de direction FIXE deg, partant du nœud p, de hauteur visible h : rend le nœud d'arrivée."""
        d = (math.cos(math.radians(deg)), math.sin(math.radians(deg))); e = abs(nib.sup(left(d))[1])
        q = add(p, mul(d, (h-2*e)/abs(d[1]))); trait(g, p, q); return q

    def marks(sfx, base_y, sc, ok):
        ha = 0.24*X*sc; y0 = base_y+0.08*X
        # aigu : un délié redressé (70°) ; grave : un plein (60°, le losange étiré) — le bec fait le grave plus lourd.
        # Leurs directions sont fixes : un trait qui passerait par la direction du bec d'une graisse à l'autre changerait
        # de bord (la police ne s'interpolerait plus).
        da = (math.cos(math.radians(70)), math.sin(math.radians(70))); ea = abs(nib.sup(left(da))[1])
        g = G('acute'+sfx, 0xB4 if ok else None, 'mark'); accent(g, (0, y0+ea), 70, ha, True)
        dg_ = (math.cos(math.radians(-60)), math.sin(math.radians(-60))); eg = abs(nib.sup(left(dg_))[1])
        g = G('grave'+sfx, 0x60 if ok else None, 'mark'); accent(g, (0, y0+ha-eg), -60, ha, False)
        # circonflexe : une petite ogive, aux pans redressés (60° et 55°), le bec posé à la pointe
        hc = 0.62*ha+0.9*S; Tc_ = (0.0, y0+hc-hy); d1c, d2c = math.radians(62), math.radians(-42)
        e1 = abs(nib.sup(left((math.cos(d1c), math.sin(d1c))))[1]); e2 = abs(nib.sup(left((math.cos(d2c), math.sin(d2c))))[1])
        L1, L2 = (Tc_[1]-y0-e1)/math.sin(d1c), (Tc_[1]-y0-e2)/-math.sin(d2c)
        g = G('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=0.0)
        brisee(g, [(-L1*math.cos(d1c), Tc_[1]-L1*math.sin(d1c)), Tc_, (L2*math.cos(d2c), Tc_[1]+L2*math.sin(d2c))])
        kd = 0.80; gap = l_point(kd)+0.06*X
        g = G('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=0.5*gap)
        point(g, 0, y0+h_point(kd), kd); point(g, gap, y0+h_point(kd), kd)
    marks('', X, 1.0, True); marks('.case', CAP, 0.86, False)
    g = G('cedilla', 0xB8, 'mark', ax=0.0)                    # cédille : une petite virgule accrochée sous la lettre
    g.pl([((0.0, 0.03*X), (0.0, -1.0)), ((-0.07*X, -0.15*X), (-0.6, -1.0), 0.5)])

    g = G('.notdef', None, 'uc'); g.poly([(0, 0), (420, 0), (420, CAP), (0, CAP)])
    return C.glyphs
