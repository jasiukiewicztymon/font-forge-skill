"""attachee.py — recettes de la base « attachée » : une ÉCRITURE ATTACHÉE (cursive) à la plume ronde (police : Sarment).

L'outil est celui d'une écriture scolaire moderne ou d'un peintre en lettres : une plume RONDE, au trait constant, dont
chaque bout est un demi-disque. Ce qui fait l'écriture attachée, ce n'est pas la forme des lettres, c'est la LIAISON :

  1. UNE SEULE DROITE DE LIAISON. Chaque minuscule entre et sort sur la même droite : à la hauteur `yj`, montant sous
     l'angle `liaison_angle` (espace droit, avant la pente). La frontière entre deux lettres coupe cette droite ; de part
     et d'autre, sur `Lj` unités, le trait de sortie de l'une et le trait d'entrée de l'autre sont DROITS et se recouvrent
     de 2 × `e` : le bout rond de chacun est caché dans l'autre, la jonction ne se voit pas, à toutes les graisses.
  2. LA LIAISON HAUTE. b o v w r sortent en haut, à la hauteur d'x (un pont à plat, `yh`). La lettre qui les suit prend
     sa forme « .haute » : son entrée part du pont au lieu de monter de la ligne. C'est la police qui la pose (APRES,
     feature calt). La lettre d'avant ne change pas : sans calt, b o v w r finissent proprement et la suivante garde son
     entrée basse — une coupure, jamais un trait qui en heurte un autre.
  3. LES CHASSES SONT DESSINÉES. Une minuscule commence à la frontière gauche (x = 0) et finit à la frontière droite :
     sa chasse est écrite dans la recette (`g.width`), et aucune paire de minuscules n'est crénée (LIEES) — le crénage
     déplacerait la liaison.

Le reste de la charte (une décision par point, tenue partout) :
  - bouts ronds partout (le demi-disque de la plume) ; aucune coupe droite ;
  - pente 13° (`inclinaison`), appliquée au squelette : les traits gardent leur épaisseur ;
  - haut des fûts : une POINTE arrondie (l'entrée monte, la plume redescend : deux traits qui se rejoignent en un point,
    le bout rond fait le dessus) ; les arches naissent DANS le fût ;
  - montantes (b f h k l) : une boucle qui recroise le fût ; jambages (f g j y) : une boucle qui revient croiser le fût
    sur la ligne, ou s'ouvre vers la droite (q) ;
  - rondes (a c d g o q) : l'entrée basse épouse la panse en haut à gauche, tangente ; le pont haut se pose sur son sommet ;
  - capitales : des romaines écrites à la même plume ronde, penchées ; elles ne se lient pas ;
  - point : un disque un peu plus large que le trait.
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
        super().__init__(P, w, slant+P.get('inclinaison', 13.0))
        w = self.w; X = self.X
        self.e = 5.0                                   # demi-recouvrement de deux liaisons, de part et d'autre de la frontière
        self.Lj = 16.0+0.5*w                           # longueur droite de chaque liaison (cache le bout rond de l'autre)
        self.al = P.get('liaison_angle', 68.0)         # angle de la liaison basse (espace droit)
        self.de = P.get('liaison_arrivee', 50.0)       # angle d'arrivée de l'entrée sur la pointe d'un fût
        self.u = vd(self.al)
        self.yb = -self.ov+w/2                         # squelette du bas d'une ronde, d'un virage sur la ligne
        self.top = X+self.ov-w/2                       # squelette du haut d'une ronde, d'une arche, du pont haut
        self.tc = X-w/2                                # squelette d'une pointe de fût (le bout rond touche la hauteur d'x)
        self.yh = 0.66*X+0.30*w                        # hauteur du pont : il descend du sommet et file sous la hauteur d'x
        self.dxp = 1.35*(self.top-self.yh)             # la descente du pont, du sommet à sa hauteur
        self.rb = 0.08*X+0.45*w                        # rayon du virage du bas, au pied d'un fût qui sort
        al = math.radians(self.al)
        self.yj = self.yb+self.rb*(1-math.cos(al))+self.Lj*math.sin(al)       # hauteur de la frontière de la liaison basse
        self.sout = self.rb*(1+math.sin(al))+self.Lj*math.cos(al)              # du dernier fût à la frontière droite
        S0 = (self.Lj*math.cos(al), self.yj+self.Lj*math.sin(al))
        mid = math.radians((self.al+self.de)/2)
        self.sin = S0[0]+(self.tc-S0[1])/math.tan(mid)                         # de la frontière gauche au premier fût
        self.pas = self.sout+self.sin                                          # le pas des fûts : dans une lettre et entre deux
        self.rh = 0.5*w+18.0                           # rayon du coin où le pont haut tourne dans un fût
        self.ah = 0.26*X+0.10*w                        # liaison haute : du point de jonction à la frontière droite
        self.S0 = S0                                   # fin de la partie droite d'une entrée basse
        self.rxo = 0.25*X+0.12*w                       # demi-largeur de la panse du o (squelette)
        # Une lettre « .haute » est dessinée plus à gauche que sa forme d'entrée basse (decale) : son premier trait se
        # place à `ecart_h` du bord droit du o qui précède (la plus large des lettres à pont), et son pont reste court.
        self.bord_o = self.rxo+w/2-self.Lj-self.ah     # bord droit du o, mesuré depuis sa frontière droite
        self.ecart_h = P.get('ecart_pont', 0.27)*X
        self.pont_min = -self.ah+self.Lj+self.dxp+self.rh+0.04*X   # le fût le plus à gauche où le pont peut tourner

    def decale(self, gauche, fut=None):
        """De combien dessiner plus à gauche le corps d'une lettre « .haute » dont le premier trait a son bord gauche en
        `gauche` (et, si c'est un fût où le pont tourne, son axe en `fut`)."""
        d = gauche-(self.bord_o+self.ecart_h)
        return d if fut is None else min(d, fut-self.pont_min)

    def glyph(self, name, uni=None, case='lc', sb=('S', 'S'), ax=None, lref=None):
        g = Plume(self, name, uni, case, sb, ax, lref)
        self.glyphs[name] = g
        return g


class Plume(G0.Glyph):
    """Une lettre écrite à la plume ronde. `dx` décale tout le dessin (le corps d'une lettre « .haute »)."""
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


# ----------------------------------------------------------------------------- les liaisons
# Trois façons d'entrer dans une lettre : 'bas' (la forme par défaut : de la droite de liaison basse), 'haut' (la forme
# « .haute » : du pont posé à la hauteur d'x par b o v w r), None (pas d'entrée). Une seule façon d'en sortir, propre à
# chaque lettre : basse (la droite de liaison) ou haute (le pont).
def depart_bas(g):
    """Le début d'une entrée basse : la partie droite de la liaison, de la frontière gauche (moins e) à S0. Les
    coordonnées sont celles de la frontière : elles ne suivent pas le décalage du corps (g.dx)."""
    C = g.C
    return g.chemin(-C.e*C.u[0]-g.dx, C.yj-C.e*C.u[1], C.al).droite(C.S0[0]-g.dx, C.S0[1])


def depart_haut(g, creux=None):
    """Le début d'une entrée haute : LE PONT. Il part du point de jonction (au sommet, à ah avant la frontière gauche),
    file à plat sur Lj, puis redescend en douceur de `creux` (par défaut jusqu'à sa hauteur yh, sous la hauteur d'x).
    C'est la lettre qui SUIT b o v w r qui le porte : en fin de mot, ces lettres n'ont qu'un court bout de pont."""
    C = g.C; x0 = -C.ah-g.dx; creux = C.top-C.yh if creux is None else creux
    ch = g.chemin(x0-C.e, C.top, 0).droite(x0+C.Lj, C.top)
    if creux > 0.5: ch.vers(x0+C.Lj+1.35*creux, C.top-creux, 0)
    return ch


def fut(g, ent, x, y=None, a=-90.0, arr=None):
    """Le haut d'une descente (un fût, ou une diagonale de direction a) qui passe par (x, y), et l'entrée qui y mène.
    'bas' : l'entrée monte jusqu'à la POINTE (x, y) et s'y arrête ; la descente repart du même point (le bout rond fait
    le dessus). 'haut' : le pont tourne dans la descente par un coin arrondi (rayon rh) : le fût commence plus bas, à la
    hauteur du pont. Rend le Chemin de la descente."""
    C = g.C; y = C.tc if y is None else y; arr = C.de if arr is None else arr
    if ent == 'haut':
        d = vd(a); V = add((x, y), mul(d, (C.yh-y)/d[1]))                 # la descente coupe la ligne du pont en V
        lt = C.rh*math.tan(math.radians(-a)/2)
        return depart_haut(g).droite(V[0]-lt, C.yh).vers(*add(V, mul(d, lt)), a)
    if ent == 'bas':
        g.trait(depart_bas(g).vers(x, y, arr))
    return g.chemin(x, y, a)


def pointe_haute(g, ent, x, y, arr):
    """L'entrée d'une lettre qui commence par une POINTE en haut (s, z) : de la droite de liaison basse, le trait monte
    jusqu'à (x, y) ; du pont, il file presque à plat jusqu'à elle. La lettre repart du même point."""
    if ent == 'bas': g.trait(depart_bas(g).vers(x, y, arr))
    elif ent == 'haut': g.trait(depart_haut(g, g.C.top-y).droite(x, y))


def sur_panse(cx, cy, rx, ry, k, th):
    """(point, direction du parcours HORAIRE) de l'anneau d'une panse à l'angle th (degrés) — lu sur le tracé."""
    P = super_arc(cx, cy, rx, ry, k, 90, th)[-1]
    return P[3], angle(sub(P[2], P[3]))


TH_PANSE = 125.0                                       # où l'entrée basse épouse une panse : près du sommet, à gauche


def x_panse(C, rx, ry, cy):
    """Le centre d'une panse dont l'entrée basse arrive en ligne presque droite (sans S) au point TH_PANSE."""
    M, a = sur_panse(0.0, cy, rx, ry, C.sq, TH_PANSE)
    corde = math.radians((C.al+a)/2)
    return C.S0[0]+(M[1]-C.S0[1])/math.tan(corde)-M[0]


TH_PANSE_H = 112.0                                     # où le pont épouse une panse : près du sommet, presque à plat


def panse(g, ent, cx, cy, rx, ry, anneau=True):
    """Une panse (anneau) et son entrée, qui l'épouse en haut à gauche, tangente : en montant de la droite de liaison
    ('bas'), ou en remontant du pont ('haut')."""
    C = g.C
    if ent == 'bas':
        M, a = sur_panse(cx, cy, rx, ry, C.sq, TH_PANSE)
        g.trait(depart_bas(g).vers(M[0], M[1], a))
    elif ent == 'haut':                                # le pont fléchit un peu (un dixième de x) et remonte sur la panse
        M, a = sur_panse(cx, cy, rx, ry, C.sq, TH_PANSE_H)
        g.trait(depart_haut(g, 0.10*C.X).vers(M[0], M[1], a))
    if anneau: g.rond(cx, cy, rx, ry)


def sortie_basse(ch, x):
    """Prolonge un geste qui DESCEND le long d'un fût en x : virage sur la ligne, puis la droite de liaison jusqu'à la
    frontière droite (et e au-delà). Rend la frontière droite W."""
    C = ch.g.C; al = math.radians(C.al)
    A = (x+C.rb*(1+math.sin(al)), C.yb+C.rb*(1-math.cos(al)))
    ch.droite(x, C.yb+C.rb).vers(x+C.rb, C.yb, 0).vers(*A, C.al)
    W = A[0]+C.Lj*C.u[0]
    ch.droite(W+C.e*C.u[0], C.yj+C.e*C.u[1])
    return W


def sortie_vers(ch, A_x):
    """Prolonge un geste jusqu'au début A de la droite de liaison (abscisse A_x), qu'il rejoint tangent. Rend W."""
    C = ch.g.C; A = (A_x, C.yj-C.Lj*C.u[1])
    W = A[0]+C.Lj*C.u[0]
    ch.vers(*A, C.al).droite(W+C.e*C.u[0], C.yj+C.e*C.u[1])
    return W


def sortie_du_bas(ch, xb):
    """Prolonge un geste qui arrive EN BAS, vers la droite, en (xb, yb) (le bas d'une panse ouverte : c, e) : il tourne
    vers la droite de liaison. Rend la frontière droite W."""
    C = ch.g.C
    return sortie_vers(ch, xb+C.rb*math.sin(math.radians(C.al)))


def sortie_bas_droite(ch, x):
    """Prolonge un geste qui arrive en bas, vers la droite (le bas d'une panse ouverte : e) : il file jusqu'à x, en bas à
    droite de la lettre, puis remonte sur la droite de liaison. La sortie part ainsi du bord droit de la lettre, pas de
    son milieu : sinon le flanc droit déborde de la chasse et touche la lettre qui suit. Rend W."""
    C = ch.g.C; Ay = C.yj-C.Lj*C.u[1]
    n = (x, C.yb+0.35*(Ay-C.yb))
    ch.vers(*n, 32)
    return sortie_vers(ch, n[0]+(Ay-n[1])/math.tan(math.radians(50)))


def sortie_haute_du_haut(ch, x):
    """La sortie haute. Le geste est au sommet (x, top), à plat vers la droite (sommet d'une panse, d'un bras, d'une
    remontée) : il file à plat sur Lj jusqu'au point de jonction, où la lettre suivante prend le pont. Rend la frontière
    droite W (le point de jonction est à ah avant elle)."""
    C = ch.g.C
    J = x+C.Lj
    ch.droite(J+C.e, C.top)
    return J+C.ah


def sortie_haute(ch, x):
    """Prolonge un geste qui MONTE en x : il tourne à droite au sommet, puis c'est le pont. Rend W."""
    C = ch.g.C; r = 0.55*C.w+8.0                       # plus grand qu'un demi-trait : le bord intérieur ne se replie pas
    ch.droite(x, C.top-r).vers(x+r, C.top, 0)
    return sortie_haute_du_haut(ch, x+r)


def descente_boucle(ch, xs, W):
    """Prolonge un fût qui DESCEND en xs sous la ligne : boucle vers la gauche (jambage de g j y), qui remonte croiser le
    fût sur la ligne et rejoint la droite de liaison, frontière en W."""
    C = ch.g.C; rl = 0.10*C.X+0.40*C.w; yd = C.DSC-C.ov+C.w/2
    ch.droite(xs, yd+rl).vers(xs-rl, yd, 180).vers(xs-2*rl, yd+1.25*rl, 90)
    ch.vers(xs+0.90*rl, -0.22*C.X, 18)
    return sortie_vers(ch, W-C.Lj*C.u[0])


def descente_droite(ch, xs):
    """Prolonge un fût qui DESCEND en xs sous la ligne : il tourne vers la droite (jambage du q, du f) et remonte,
    ouvert, jusqu'à la droite de liaison. Rend W."""
    C = ch.g.C; rr = 0.09*C.X+0.40*C.w; yd = C.DSC-C.ov+C.w/2
    ch.droite(xs, yd+rr).vers(xs+rr, yd, 0).vers(xs+2*rr, yd+1.3*rr, 90)
    return sortie_vers(ch, xs+2*rr+0.22*(C.yj-C.Lj*C.u[1]-yd-1.3*rr))


def x_boucle(C):
    """Le fût d'une lettre à boucle montante : assez loin pour que l'entrée le croise AU-DESSUS de la hauteur d'x (sinon
    elle traverserait la panse du b, l'arche du h, le bras du k)."""
    return C.S0[0]+(C.X+0.6*C.w-C.S0[1])/math.tan(math.radians(C.al))+0.04*C.X


def boucle_haute(g, ent, xs, lw):
    """L'entrée et la boucle d'une montante (b f h k l) : le trait monte à droite du fût, tourne en haut et redescend
    le fût en xs, qu'il recroise au-dessus de la hauteur d'x. Après un pont, le pont file à plat et monte dans la boucle.
    Rend le Chemin qui descend le fût (à prolonger)."""
    C = g.C; yr = 0.5*(C.X+C.ASC)+0.05*C.X
    ch = depart_bas(g) if ent == 'bas' else depart_haut(g, 0.0)
    return ch.vers(xs+lw, yr, 80).vers(xs+0.40*lw, C.ASC-C.w/2, 180).vers(xs, yr-0.05*C.X, -90)


def nouvelle(C, nom, ent, uni, ax, gauche, fut=None):
    """Le glyphe d'une minuscule dans sa forme d'entrée : 'x' (entrée basse) ou 'x.haute' (après un pont). Le corps
    d'une lettre « .haute » est le même, dessiné plus à gauche (g.dx, voir Ctx.decale) : sinon le pont serait long d'un
    pas entier. `gauche` : le bord gauche de son premier trait ; `fut` : l'axe du fût où tourne le pont, s'il y en a un."""
    g = C.glyph(nom+{'bas': '', 'haut': '.haute', None: '.debut'}[ent], uni if ent == 'bas' else None, 'lc', ax=ax)
    if ent == 'haut': g.dx = -C.decale(gauche, fut)
    elif ent is None: g.dx = -(gauche-0.10*C.X)          # début de mot : rien n'entre, la panse commence près du bord
    if ax is not None: g.ax = ax+g.dx
    return g


# ----------------------------------------------------------------------------- les minuscules
def minuscules(C, ent):
    """Toutes les minuscules dans une forme d'entrée. Le corps de chaque lettre est le même dans les deux formes, à la
    même place : seule l'entrée change, et la chasse avec elle n'a pas à bouger."""
    w, X, ASC, DSC = C.w, C.X, C.ASC, C.DSC
    p = C.pas; s0 = C.sin; yb = C.yb; top = C.top; tc = C.tc; yh = C.yh; al = C.al

    def G(nom, uni, ax, gauche, fut_=None):
        return nouvelle(C, nom, ent, uni, ax, gauche, fut_)
    dd = C.P.get('dot', 1.25)*w                                          # le point : un disque un peu plus large que le trait
    t_s = X+0.6*(ASC-X)                                                  # hauteur du t, et du haut du point du i et du j
    y_pt = t_s-dd/2
    y_br = 0.40*X                                                        # naissance des arches dans le fût
    rxo = C.rxo; ryo = (top-yb)/2; cyo = (top+yb)/2                      # la panse de référence (o)
    cxo = x_panse(C, rxo, ryo, cyo)
    rxa = 0.24*X+0.10*w; cxa = x_panse(C, rxa, ryo, cyo)                 # la panse de a d g q
    fg = s0-w/2                                                          # bord gauche du premier fût

    def arche(g, xa, xb):
        """Une arche née DANS le fût en xa (bout caché), qui redescend en xb. Rend le Chemin qui descend."""
        return g.chemin(xa, y_br, 90).vers(xa+0.52*(xb-xa), top, 0).vers(xb, top-0.50*(xb-xa), -90)

    def sortir(g, ch, quoi, *a):
        g.width = quoi(ch, *a)+g.dx; g.trait(ch)

    # --- i ı j : une pointe, un fût, la sortie (le jambage du j fait une boucle qui recroise le fût sur la ligne).
    for nom, uni in (('dotlessi', 0x131), ('i', 0x69)):
        g = G(nom, uni, s0, fg, s0)
        sortir(g, fut(g, ent, s0), sortie_basse, s0)
        if nom == 'i': g.point(s0, y_pt, dd)
    g = G('j', 0x6A, s0, fg, s0)
    sortir(g, fut(g, ent, s0), descente_boucle, s0, s0+C.sout)
    g.point(s0, y_pt, dd)

    # --- n m : une pointe, un fût jusqu'au pied, des arches nées dans le fût, la sortie.
    pm = 0.78*p
    for nom, uni, pas_ in (('n', 0x6E, [p]), ('m', 0x6D, [pm, pm])):
        g = G(nom, uni, s0+0.5*sum(pas_), fg, s0)
        g.trait(fut(g, ent, s0).droite(s0, w/2))
        x = s0
        for i, q in enumerate(pas_):
            ch = arche(g, x, x+q); x += q
            if i < len(pas_)-1: g.trait(ch.droite(x, w/2))
            else: sortir(g, ch, sortie_basse, x)

    # --- u : une pointe, un fût, le virage, la remontée jusqu'à la pointe du second fût (une liaison), le fût, la sortie.
    def remontee(ch, x0, x1, y1=tc, arr=C.de):
        """D'un fût qui descend en x0 à la pointe (x1, y1) : le virage du bas et la montée de la liaison."""
        a_ = math.radians(al); A = (x0+C.rb*(1+math.sin(a_)), yb+C.rb*(1-math.cos(a_)))
        return ch.droite(x0, yb+C.rb).vers(x0+C.rb, yb, 0).vers(*A, al).avance(2*C.Lj).vers(x1, y1, arr)
    g = G('u', 0x75, s0+0.5*p, fg, s0)
    g.trait(remontee(fut(g, ent, s0), s0, s0+p))
    sortir(g, g.chemin(s0+p, tc, -90), sortie_basse, s0+p)

    # --- y : le u dont le second fût descend sous la ligne et fait la boucle du j.
    g = G('y', 0x79, s0+0.5*p, fg, s0)
    g.trait(remontee(fut(g, ent, s0), s0, s0+p))
    sortir(g, g.chemin(s0+p, tc, -90), descente_boucle, s0+p, s0+p+C.sout)

    # --- p : une pointe, un fût jusqu'aux descendantes, l'arche du n (l'écriture attachée), la sortie.
    g = G('p', 0x70, s0+0.5*p, fg, s0)
    g.trait(fut(g, ent, s0).droite(s0, DSC+w/2))
    sortir(g, arche(g, s0, s0+p), sortie_basse, s0+p)

    # --- r : une pointe, un fût jusqu'au pied ; le bras naît dans le fût, monte au sommet et part à plat (sortie haute).
    g = G('r', 0x72, s0+0.2*p, fg, s0)
    g.trait(fut(g, ent, s0).droite(s0, w/2))
    rr = 0.30*p
    sortir(g, g.chemin(s0, y_br, 90).vers(s0+rr, top, 0), sortie_haute_du_haut, s0+rr)

    # --- v w : des descentes, des virages en bas ; la dernière remontée tourne au sommet et part à plat (sortie haute).
    rv = 0.14*p+0.25*w                                                   # rayon du virage en bas d'une descente de v, w

    def vee(ch, x0, y0, a0=-80.0):
        """Une descente qui part de (x0, y0) dans la direction a0, file droit puis tourne en bas par un virage de rayon
        rv (plus grand qu'un demi-trait : le bord intérieur ne se replie pas) et remonte. Rend (Chemin, x du bas)."""
        d = vd(a0); y1 = yb+rv; x1 = x0+(y1-y0)*d[0]/d[1]
        xb_ = x1+0.85*rv
        ch.droite(x1, y1).vers(xb_, yb, 0)
        return ch, xb_
    g = G('v', 0x76, s0+0.3*p, fg, s0)
    ch, xb_ = vee(fut(g, ent, s0, a=-80.0), s0, tc)
    xr = xb_+0.30*p
    sortir(g, ch.vers(xr, 0.48*X, 90), sortie_haute, xr)
    g = G('w', 0x77, s0+0.5*p, fg, s0)
    ch, xb_ = vee(fut(g, ent, s0, a=-80.0), s0, tc)
    xm = xb_+0.24*p; ym = 0.84*X-w/2
    g.trait(ch.vers(xm, ym, 80))
    ch, xb_ = vee(g.chemin(xm, ym, -82), xm, ym, -82.0)
    xr = xb_+0.26*p
    sortir(g, ch.vers(xr, 0.48*X, 90), sortie_haute, xr)

    # --- x : une pointe, une descente qui s'arrondit (la sortie), et la diagonale qui la croise.
    g = G('x', 0x78, s0+0.2*p, fg-0.06*p, s0)
    x2 = s0+0.42*p
    sortir(g, fut(g, ent, s0, a=-55.0).vers(x2, 0.40*X, -90), sortie_basse, x2)
    g.trait(g.chemin(s0-0.06*p, w/2+0.02*X, 62).droite(s0+0.50*p, tc))

    # --- z : une pointe en haut à gauche, la barre du haut, la diagonale, la barre du bas qui sort.
    xl, xr = s0-0.15*p, s0+0.42*p
    g = G('z', 0x7A, s0+0.15*p, xl-w/2)
    pointe_haute(g, ent, xl, tc, C.de)
    g.trait(g.chemin(xl, tc, 0).droite(xr, tc))
    g.trait(g.chemin(xr, tc, 0).droite(xl, w/2))
    sortir(g, g.chemin(xl, w/2, 0).droite(xl+0.25*p, w/2).vers(xl+0.45*p, yb, 0), sortie_du_bas, xl+0.45*p)

    # --- t : une pointe haute, le fût, la sortie ; la barre part du fût vers la droite (à gauche, elle fermerait un
    #     petit triangle avec l'entrée en gras).
    #     Après un pont, le pont entre dans le fût sous la barre.
    xt = C.S0[0]+(t_s-w/2-C.S0[1])/math.tan(math.radians((al+64)/2))
    g = G('t', 0x74, xt, xt-w/2)
    if ent == 'haut': g.trait(depart_haut(g).droite(xt, yh))
    elif ent == 'bas': g.trait(depart_bas(g).vers(xt, t_s-w/2, 64))
    sortir(g, g.chemin(xt, t_s-w/2, -90), sortie_basse, xt)
    g.trait(g.chemin(xt, tc, 0).droite(xt+0.36*p, tc))

    # --- o : la panse, l'entrée qui l'épouse, et le bout de pont qui part de son sommet (sortie haute).
    g = G('o', 0x6F, cxo, cxo-rxo-w/2)
    panse(g, ent, cxo, cyo, rxo, ryo)
    sortir(g, g.chemin(cxo, top, 0), sortie_haute_du_haut, cxo)

    # --- a d g q : la panse, puis un fût à droite : court (a), montant (d), en boucle à gauche (g), ouvert à droite (q).
    xsa = cxa+rxa
    for nom, uni, haut_, bas_ in (('a', 0x61, tc, 'sortie'), ('d', 0x64, ASC-w/2, 'sortie'), ('g', 0x67, tc, 'boucle'),
                                  ('q', 0x71, tc, 'droite')):
        g = G(nom, uni, cxa, cxa-rxa-w/2)
        panse(g, ent, cxa, cyo, rxa, ryo)
        ch = g.chemin(xsa, haut_, -90)
        if bas_ == 'sortie': sortir(g, ch, sortie_basse, xsa)
        elif bas_ == 'boucle': sortir(g, ch, descente_boucle, xsa, xsa+C.sout)
        else: sortir(g, ch, descente_droite, xsa)

    # --- c : la panse ouverte, qui commence en haut à droite et sort par le bas.
    rxc = 0.95*rxo; cxc = x_panse(C, rxc, ryo, cyo)
    g = G('c', 0x63, cxc, cxc-rxc-w/2)
    panse(g, ent, cxc, cyo, rxc, ryo, anneau=False)
    P0, a0 = sur_arc(cxc, cyo, rxc, ryo, C.sq, 0, 42)
    ch = g.chemin(P0[0], P0[1], a0+0.0).arc(cxc, cyo, rxc, ryo, 42, 290)
    sortir(g, ch, sortie_vers, ch.p[0]+(C.yj-C.Lj*C.u[1]-ch.p[1])/math.tan(math.radians(50)))

    # --- e : l'œil se ferme sur une pointe à gauche (où l'entrée basse arrive, où le pont plonge), la barre monte, la
    #     boucle, le bas, la sortie.
    def oeil(g, xl, ent_, y0=0.40*X+0.6*w):
        rxe = 0.21*X+0.10*w
        if ent_ == 'bas': g.trait(depart_bas(g).vers(xl, y0, 12))
        elif ent_ == 'haut': g.trait(depart_haut(g, 0.0).vers(xl, y0, -50))
        ch = g.chemin(xl, y0, 22).vers(xl+2*rxe, 0.5*(y0+top)+0.04*X, 90).vers(xl+1.05*rxe, top, 180)
        ch.vers(xl, y0, -90).vers(xl+0.85*rxe, yb, 0)
        sortir(g, ch, sortie_bas_droite, xl+1.40*rxe)
        return rxe
    xle = 0.20*X+0.6*w                                                   # l'entrée arrive presque à plat et file dans la barre
    g = G('e', 0x65, 0, xle-w/2)
    g.ax = xle+oeil(g, xle, ent)+g.dx

    # --- œ : la panse du o, et l'œil du e qui part de son flanc droit.
    g = G('oe', 0x153, cxo, cxo-rxo-w/2)
    panse(g, ent, cxo, cyo, rxo, ryo)
    oeil(g, cxo+rxo, None, cyo)

    # --- s : une pointe, le dos qui descend en s'arrondissant jusqu'au bas, le crochet qui remonte à gauche. La sortie
    #     part du bas du dos et file À PLAT sur la ligne, sous le virage du dos, avant de monter : elle reste dehors.
    xT = s0-0.34*p; bw = 0.26*X+0.12*w; rd = 0.42*bw
    g = G('s', 0x73, 0, xT-w/2)
    R = (xT+bw, 0.42*X); B = (xT+bw-rd, yb)
    pointe_haute(g, ent, xT, tc, C.de); ch = g.chemin(xT, tc, -30)
    ch.vers(*R, -90).vers(*B, 180).vers(xT+0.20*bw, yb+0.02*X, 170)
    g.trait(ch)
    g.ax = xT+0.5*bw+g.dx
    ch = g.chemin(*B, 0).droite(R[0]+0.15*bw, yb)
    sortir(g, ch, sortie_du_bas, R[0]+0.15*bw)

    # --- l b f h k : la boucle de la montante, le fût ; puis la sortie (l), la panse ouverte et le pont (b),
    #     le jambage ouvert (f), l'arche (h), la petite boucle et la jambe (k).
    xs = x_boucle(C); lw = 0.20*X+0.55*w; fb = xs-w/2
    g = G('l', 0x6C, xs, fb)
    sortir(g, boucle_haute(g, ent, xs, lw), sortie_basse, xs)
    g = G('b', 0x62, xs+0.3*p, fb)
    xr = xs+0.50*p
    ch = boucle_haute(g, ent, xs, lw).droite(xs, yb+C.rb).vers(xs+C.rb, yb, 0).vers(xr, 0.45*X, 90)
    sortir(g, ch, sortie_haute, xr)
    g = G('f', 0x66, xs, fb)
    sortir(g, boucle_haute(g, ent, xs, lw), descente_droite, xs)
    g = G('h', 0x68, xs+0.5*p, fb)
    g.trait(boucle_haute(g, ent, xs, lw).droite(xs, w/2))
    sortir(g, arche(g, xs, xs+p), sortie_basse, xs+p)
    g = G('k', 0x6B, xs+0.3*p, fb)
    g.trait(boucle_haute(g, ent, xs, lw).droite(xs, w/2))
    xk = xs+0.03*p; yk = 0.50*X-0.25*w                                       # le point où le bras se referme et où part la jambe
    g.trait(g.chemin(xk, yk, 50).vers(xs+0.38*p+0.45*w, 0.74*X, 90).vers(xs+0.18*p+0.25*w, top, 180).vers(xk, yk, -80))
    sortir(g, g.chemin(xk, yk, -38).vers(xs+0.50*p, 0.32*X, -90), sortie_basse, xs+0.50*p)


# ----------------------------------------------------------------------------- capitales, chiffres, signes
# Des romaines écrites à la même plume ronde, penchées comme les minuscules : mêmes bouts ronds, mêmes panses. Elles ne
# se lient pas (la minuscule qui suit garde son entrée, comme en début de mot). Deux traits qui se rejoignent en un
# point y font un angle net dedans et rond dehors : c'est ce que fait une plume ronde.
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
    minuscules(C, 'bas')
    minuscules(C, 'haut')
    minuscules(C, None)                                # formes sans entrée : on ne garde que celles de début de mot
    for n in [n for n in C.glyphs if n.endswith('.debut') and n[:-6] not in DEBUT]: del C.glyphs[n]
    capitales(C); chiffres(C); signes(C); accents(C)
    return C.glyphs


# ----------------------------------------------------------------------------- substitutions et liaisons (build.py)
HAUTES = 'b o v w r'                           # les lettres qui sortent EN HAUT ; celle qui les suit prend sa forme « .haute »
MINUSCULES = 'a b c d e f g h i j k l m n o p q r s t u v w x y z dotlessi oe'.split()
# DÉBUT DE MOT : dans le mot, a c d g o q reçoivent une liaison qui monte jusqu'au haut de leur panse ; au début du mot,
# rien n'y monte, et la panse commence seule (forme « .debut », posée par calt quand aucune lettre ne précède). Les
# autres lettres gardent leur attaque, comme dans l'écriture scolaire.
DEBUT = 'a c d g o q'.split()
_COMPO_BDC = [c for c in G0.COMPOSITES if c[2] in MINUSCULES]       # à á â ä ç é... : la lettre et son accent
COMPOSITES = (list(G0.COMPOSITES)+[(n+'.haute', None, b+'.haute', a) for n, u, b, a in _COMPO_BDC]
              + [(n+'.debut', None, b+'.debut', a) for n, u, b, a in _COMPO_BDC if b in DEBUT])
_BASE = {n: b for n, u, b, a in COMPOSITES}

# Après b o v w r (et leurs lettres accentuées, que build.py ajoute), chaque minuscule prend sa forme « .haute ».
_APRES_HAUT = ' '.join(HAUTES.split()+[h+'.haute' for h in HAUTES.split()]+[h+'.debut' for h in HAUTES.split() if h in DEBUT])
_TOUTES = MINUSCULES+[n+'.haute' for n in MINUSCULES]+[n+'.debut' for n in DEBUT]
APRES = ([(n, _APRES_HAUT, n+'.haute') for n in MINUSCULES]+[(n, _APRES_HAUT, n+'.haute') for n, u, b, a in _COMPO_BDC]
         # le trait d'union collé à une minuscule descend au milieu des minuscules (règle 27) : après toutes leurs formes
         +[('hyphen', ' '.join(_TOUTES), 'hyphen.bdc')])
DEBUT_DE_MOT = (' '.join(_TOUTES), [(n, n+'.debut') for n in DEBUT]+[(n, n+'.debut') for n, u, b, a in _COMPO_BDC if b in DEBUT])
MOTS_JOINTS = "bonjour ouvert mariage pâtisserie — on vous a vu, bravo"

# OUVERTURES (check.py) : où mesurer les côtés ouverts. Les minuscules portent leur entrée et leur sortie sur leurs bords
# (une colonne à 12 % ou 88 % de leur largeur tombe sur une liaison) : elles se mesurent au milieu, où se voient l'œil
# et la bouche du e, le ventre du c, du s, du a. Le g n'a pas de gorge (une panse et un jambage) : au milieu, la mesure
# tomberait dans le creux où le fût penché quitte la panse ; ses blancs fermés sont mesurés comme contre-formes.
OUVERTURES = {'a': 'm', 'e': 'm', 's': 'm', 'c': 'm', 'S': 'gdm', 'C': 'd', 'G': 'dm', 'two': 'g', 'three': 'gm',
              'five': 'gdm', 'six': 'dm', 'nine': 'gm'}


def forme(nom):
    """(entrée, sortie) d'un glyphe : entrée 'bas', 'haut' ou None (début de mot), sortie 'bas' ou 'haut', pour une
    minuscule ; (None, None) pour le reste."""
    b = _BASE.get(nom, nom)
    ent = 'haut' if b.endswith('.haute') else None if b.endswith('.debut') else 'bas'
    b0 = b.split('.')[0]
    if b0 not in MINUSCULES: return None, None
    return ent, ('haut' if b0 in HAUTES.split() else 'bas')


def LIEES(gauche, droite):
    """Vrai si les deux glyphes se LIENT : la sortie de l'un est l'entrée de l'autre, à la même hauteur. build.py ne les
    crène pas (la liaison bougerait), check.py ne les compte pas comme deux lettres qui se touchent."""
    s_ = forme(gauche)[1]
    return s_ is not None and s_ == forme(droite)[0]
