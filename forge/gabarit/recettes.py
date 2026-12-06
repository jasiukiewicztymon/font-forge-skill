"""recettes.py — l'alphabet de Gabarit, lettre par lettre, en primitives géométriques.

Chaque recette est appelée deux fois avec la même épaisseur T :
  P.fin = False  -> passe 1, les FORMES : primitives pures, enregistrées comme traits de construction ;
  P.fin = True   -> passe 2, les TRACÉS : on s'appuie sur ces traits et on corrige comme un dessinateur.
Ce qui change d'une passe à l'autre est entièrement dans Params : dépassements (os), horizontales plus fines (H),
diagonales un peu plus fines (Dg), galbe tendu des courbes (k), points plus gros (pt), barre médiane remontée (ym),
et les coins triangulaires aux angles rentrants (K.encoche), qui n'existent qu'en passe 2.
"""
import math
import geo
from geo import (KAPPA, rect, poly, ellipse, U, D, I, demi_plan, GRAND, _transforme, _reoriente,
                 x_sur_ellipse, y_sur_ellipse)

XH, CAP, ASC, DESC = 500, 700, 750, -230


class Params:
    def __init__(s, T, fin):
        s.T, s.fin = float(T), fin
        s.g = (T-20)/146.0                                   # 0 au plus maigre, 1 au plus gras
        s.H = T*(0.93-0.10*s.g) if fin else T                 # épaisseur des horizontales
        s.Dg = T*0.96 if fin else T                           # épaisseur des diagonales
        s.os = (6+0.07*T) if fin else 0.0                     # dépassement des rondes (hauteur d'x, ligne de base)
        s.osc = (8+0.08*T) if fin else 0.0                    # dépassement des rondes capitales
        s.osa = (8+0.22*T) if fin else 0.0                    # dépassement des pointes (A V v w M)
        s.k = 0.578 if fin else KAPPA                         # tension des courbes (KAPPA = cercle exact)
        s.pt = (T*1.10+14) if fin else T                      # côté du carré des points
        s.xh, s.cap, s.asc, s.desc = XH, CAP, ASC, DESC


# ----------------------------------------------------------------------------- l'outil de construction
class K:
    """Pose les primitives. En passe 1 il les enregistre (construction) ; en passe 2 il enregistre les encoches."""

    def __init__(s, P):
        s.P = P; s.cons = []; s.aides = []

    def _rec(s, kind, data):
        if not s.P.fin: s.cons.append((kind, data))

    # primitives
    def rect(s, x0, y0, x1, y1):
        s._rec('poly', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        return rect(x0, y0, x1, y1)

    def carre(s, cx, cy, c):
        return s.rect(cx-c/2, cy-c/2, cx+c/2, cy+c/2)

    def tri(s, a, b, c):
        s._rec('poly', [a, b, c]); return poly([a, b, c])

    def poly(s, pts):
        s._rec('poly', list(pts)); return poly(pts)

    def ligne(s, a, b):
        s._rec('ligne', [a, b])

    def ell(s, cx, cy, rx, ry):
        s._rec('ellipse', (cx, cy, rx, ry)); return ellipse(cx, cy, rx, ry, s.P.k)

    def anneau(s, cx, cy, rx, ry, ev=None, eh=None):
        ev = s.P.T if ev is None else ev
        eh = s.P.H if eh is None else eh
        return D(s.ell(cx, cy, rx, ry), s.ell(cx, cy, rx-ev, ry-eh))

    def diag(s, x_haut, y_haut, x_bas, y_bas, ep=None, haut='g', bas='g'):
        """Barre oblique coupée à l'horizontale en y_haut et y_bas. x_haut est son bord gauche ('g') ou droit ('d')
        à la hauteur y_haut, idem en bas. ep : épaisseur perpendiculaire. Rend le parallélogramme exact."""
        ep = s.P.Dg if ep is None else ep
        dy = abs(y_haut-y_bas)
        ah, ab = x_haut, x_bas
        w = ep/2
        for _ in range(8):                                     # demi-largeur horizontale w = ep·L/(2·dy)
            ah = x_haut+(w if haut == 'g' else -w)
            ab = x_bas+(w if bas == 'g' else -w)
            w = ep*math.hypot(ah-ab, dy)/(2*dy)
        pts = [(ah-w, y_haut), (ah+w, y_haut), (ab+w, y_bas), (ab-w, y_bas)]
        s._rec('poly', pts); s.ligne((ah, y_haut), (ab, y_bas))
        return poly(pts)

    def tri_creux(s, apex, pg, pd, ep=None, ouvert=True):
        """Triangle évidé : triangle plein (apex, pg, pd) moins le triangle intérieur dont les deux côtés sont
        décalés de ep. ouvert : le triangle intérieur traverse la base (A, V). Rend (forme, sommet intérieur, côtés)."""
        ep = s.P.Dg if ep is None else ep
        ext = s.tri(apex, pg, pd)
        (ax, ay) = apex
        def dec(p):                                            # côté apex->p décalé vers l'intérieur
            dx, dy = p[0]-ax, p[1]-ay; L = math.hypot(dx, dy); ux, uy = dx/L, dy/L
            m = ((pg[0]+pd[0])/2-ax, (pg[1]+pd[1])/2-ay)
            nx, ny = -uy, ux
            if nx*m[0]+ny*m[1] < 0: nx, ny = -nx, -ny
            return (ax+nx*ep, ay+ny*ep), (ux, uy)
        (p1, u1), (p2, u2) = dec(pg), dec(pd)
        det = u1[0]*(-u2[1])-u1[1]*(-u2[0])
        t = ((p2[0]-p1[0])*(-u2[1])-(p2[1]-p1[1])*(-u2[0]))/det
        ia = (p1[0]+u1[0]*t, p1[1]+u1[1]*t)
        far = 4000 if ouvert else None
        if ouvert:
            q1 = (ia[0]+u1[0]*far, ia[1]+u1[1]*far); q2 = (ia[0]+u2[0]*far, ia[1]+u2[1]*far)
        else:                                                  # fermé : base décalée de ep vers l'apex
            q1 = (ia[0]+u1[0]*1, ia[1]+u1[1]*1); q2 = q1
        inner = poly([ia, q1, q2])
        s._rec('poly', [ia, (ia[0]+u1[0]*1500, ia[1]+u1[1]*1500), (ia[0]+u2[0]*1500, ia[1]+u2[1]*1500)])
        return D(ext, inner), ia, u1, u2

    def encoche(s, C, e1, e2, f=1.0):
        """Coin triangulaire (piège à encre) dans un angle rentrant C ; e1, e2 : directions des deux bords qui en
        partent, côté blanc. N'existe qu'en passe 2 ; sa taille suit l'épaisseur.
        DÉSACTIVÉ (v0.2) : une encoche découpée par booléen cassait les courbes. Les angles rentrants sont
        maintenant traités après coup par lisse.py (raccords et pièges arrondis, tangents aux deux bords)."""
        if True: return None
        T = s.P.T*f
        e1 = _unit(e1); e2 = _unit(e2)
        b = _unit((e1[0]+e2[0], e1[1]+e2[1]))
        L, dep = 0.42*T, 0.30*T
        pts = [(C[0]+e1[0]*L, C[1]+e1[1]*L), (C[0]-b[0]*dep, C[1]-b[1]*dep),
               (C[0]+e2[0]*L, C[1]+e2[1]*L), (C[0]+b[0]*L, C[1]+b[1]*L)]
        s.aides.append(('poly', pts))
        return poly(pts)

    # transformations d'une lettre entière (pour u = n tourné, q = p retourné…)
    def transforme(s, path, m):
        a, b, c, d, e, f = m
        tp = lambda p: (a*p[0]+c*p[1]+e, b*p[0]+d*p[1]+f)
        def tr(lst):
            out = []
            for kind, data in lst:
                if kind == 'ellipse':
                    cx, cy, rx, ry = data; x, y = tp((cx, cy)); out.append((kind, (x, y, rx, ry)))
                else: out.append((kind, [tp(p) for p in data]))
            return out
        s.cons = tr(s.cons); s.aides = tr(s.aides)
        geo.reg_transforme(0, m)
        return _reoriente(_transforme(path, a, b, c, d, e, f))

    def rot180(s, path, cx, cy): return s.transforme(path, (-1, 0, 0, -1, 2*cx, 2*cy))
    def miroir(s, path, axe): return s.transforme(path, (-1, 0, 0, 1, 2*axe, 0))
    def miroir_h(s, path, axe): return s.transforme(path, (1, 0, 0, -1, 0, 2*axe))
    def decale(s, path, dx, dy=0): return s.transforme(path, (1, 0, 0, 1, dx, dy))


def _unit(v):
    L = math.hypot(*v); return (v[0]/L, v[1]/L)


def tangente(cx, cy, rx, ry, pt, vers):
    th = math.atan2((pt[1]-cy)/ry, (pt[0]-cx)/rx)
    t = (-rx*math.sin(th), ry*math.cos(th))
    if t[0]*vers[0]+t[1]*vers[1] < 0: t = (-t[0], -t[1])
    return _unit(t)


def bande(y0, y1): return rect(-GRAND, y0, GRAND, y1)


def _demi_largeur(a, b, ep):
    """Demi-largeur horizontale d'une barre d'épaisseur ep d'axe a-b."""
    return ep*math.hypot(b[0]-a[0], b[1]-a[1])/(2*abs(b[1]-a[1]))


def tangente_depuis(p, cx, cy, rx, ry, k):
    """Point de la courbe d'ellipse (tension k, quart haut gauche) où la droite issue de p lui est tangente."""
    from geo import KAPPA
    hx, hy = rx*k, ry*k
    Q = ((cx, cy+ry), (cx-hx, cy+ry), (cx-rx, cy+hy), (cx-rx, cy))
    def B(t):
        u = 1-t; return tuple(u**3*Q[0][i]+3*u*u*t*Q[1][i]+3*u*t*t*Q[2][i]+t**3*Q[3][i] for i in range(2))
    def dB(t):
        u = 1-t; return tuple(3*u*u*(Q[1][i]-Q[0][i])+6*u*t*(Q[2][i]-Q[1][i])+3*t*t*(Q[3][i]-Q[2][i]) for i in range(2))
    f = lambda t: (B(t)[0]-p[0])*dB(t)[1]-(B(t)[1]-p[1])*dB(t)[0]
    lo, hi = 0.01, 0.99
    if f(lo)*f(hi) > 0: return B(0.6)
    for _ in range(60):
        m = (lo+hi)/2
        if f(lo)*f(m) <= 0: hi = m
        else: lo = m
    return B((lo+hi)/2)


def pro(apex, p, m=3.0):
    """Point p repoussé loin de l'apex sur la même droite (pour que les côtés du triangle débordent la bande)."""
    return (apex[0]+m*(p[0]-apex[0]), apex[1]+m*(p[1]-apex[1]))


# ----------------------------------------------------------------------------- registre
GLYPHES = {}       # nom -> (unicode, recette, (côté gauche, côté droit))


def G(nom, uni, g='d', d='d'):
    def deco(f):
        GLYPHES[nom] = (uni, f, (g, d)); return f
    return deco


# ----------------------------------------------------------------------------- blocs communs
def R_o(P): return 252+46*P.g                                       # rayon horizontal de l'o
def W_n(P): return 404+140*P.g                      # l'arche doit croiser le fût sous la hauteur d'x                                       # largeur d'encre du n


def bol(k, P, cx, cy, rx, ry, os):
    """Anneau d'une panse : construit sur le cercle (cx, cy, rx, ry), tracé avec dépassement et contraste."""
    return k.anneau(cx, cy, rx, ry+os)


def crans_bol(k, P, cx, cy, rx, ry, xs, cote):
    """Encoches aux deux angles rentrants où la panse rencontre le fût (bord intérieur x = xs).
    cote = +1 : fût à droite de la panse ; -1 : à gauche."""
    if not P.fin: return []
    out = []
    for sy in (1, -1):
        y = y_sur_ellipse(cx, cy, rx, ry, xs, sy)
        e1 = (0, sy)
        e2 = tangente(cx, cy, rx, ry, (xs, y), (-cote, sy*0.2))
        out.append(k.encoche((xs, y), e1, e2))
    return out


def panse_fut(k, P, cote, y0, y1, R=None):
    """o + fût tangent (a, b, d, p, q). cote=+1 : fût à droite. Le fût va de y0 à y1."""
    T = P.T
    R = R or R_o(P)*0.97
    cy = P.xh/2; ry = P.xh/2+P.os
    b = bol(k, P, R, cy, R, P.xh/2, P.os)
    if cote > 0: f = k.rect(2*R-T, y0, 2*R, y1); xs = 2*R-T
    else: f = k.rect(0, y0, T, y1); xs = T
    cr = crans_bol(k, P, R, cy, R, ry, xs, cote)
    return D(U(b, f), *cr)


def arche(k, P, x0, x1, ybord, h_fut_g, hauteur_droite=0.0, coupe=None):
    """Arche du n : fût gauche (de 0 à h_fut_g), demi-anneau posé sur la hauteur ybord, fût droit jusqu'en bas.
    coupe : abscisse où l'on tronque l'arche (r)."""
    T = P.T
    rx = (x1-x0)/2; cx = x0+rx; cy = ybord-rx
    ring = k.anneau(cx, cy, rx, rx+P.os)
    arc = I(ring, demi_plan('haut', cy))
    parts = [k.rect(x0, 0, x0+T, h_fut_g), arc]
    if coupe is None: parts.append(k.rect(x1-T, hauteur_droite, x1, cy))
    else: parts[1] = I(arc, demi_plan('gauche', coupe))
    ryo = rx+P.os
    xs = x0+T
    yc = y_sur_ellipse(cx, cy, rx, ryo, xs, 1)
    cr = k.encoche((xs, yc), (0, 1), tangente(cx, cy, rx, ryo, (xs, yc), (1, 0.3)))
    return D(U(*parts), cr)


def crochet_bas(k, P, xd, yc, rx, ry, frac):
    """Crochet du g, du j, du J : demi-anneau du bas dont le bord droit est en xd ; bout gauche coupé à l'horizontale."""
    cx = xd-rx
    ring = k.anneau(cx, yc, rx, ry)
    h = I(ring, demi_plan('bas', yc))
    # bout coupé à l'horizontale : le coin de la coupe reste dans la contre-forme à toutes les graisses
    coupe_y = yc-frac*(ry-P.H)
    return D(h, rect(-GRAND, coupe_y, cx, GRAND))


# ============================================================================= bas de casse
@G('o', 'o', 'r', 'r')
def g_o(k, P):
    R = R_o(P)
    return bol(k, P, R, P.xh/2, R, P.xh/2, P.os)


@G('c', 'c', 'r', 'o')
def g_c(k, P):
    R = R_o(P)*0.94; cy = P.xh/2
    ring = bol(k, P, R, cy, R, P.xh/2, P.os)
    a = 0.55*P.xh/2-0.25*P.H                        # le coin de la coupe reste dans la contre-forme
    return D(ring, k.rect(R, cy-a, 2*R+50, cy+a))


@G('e', 'e', 'r', 'o')
def g_e(k, P):
    R = R_o(P)*0.97; cy = P.xh/2
    ring = bol(k, P, R, cy, R, P.xh/2, P.os)
    yb = cy+(0.03*P.xh if P.fin else 0)
    barre = k.rect(P.T*0.5, yb-P.H/2, 2*R-P.T*0.5, yb+P.H/2)
    return D(U(ring, barre), k.rect(R, cy-0.52*P.xh/2, 2*R+50, yb-P.H/2))


@G('a', 'a', 'r', 'd')
def g_a(k, P): return panse_fut(k, P, +1, 0, P.xh)


@G('d', 'd', 'r', 'd')
def g_d(k, P): return panse_fut(k, P, +1, 0, P.asc)


@G('b', 'b', 'd', 'r')
def g_b(k, P): return panse_fut(k, P, -1, 0, P.asc)


@G('p', 'p', 'd', 'r')
def g_p(k, P): return panse_fut(k, P, -1, P.desc, P.xh)


@G('q', 'q', 'r', 'd')
def g_q(k, P): return panse_fut(k, P, +1, P.desc, P.xh)


@G('g', 'g', 'r', 'd')
def g_g(k, P):
    T = P.T; R = R_o(P)*0.97
    ryh = (P.xh/2)*0.62
    yc = P.desc+ryh
    b = panse_fut(k, P, +1, yc, P.xh, R)
    h = crochet_bas(k, P, 2*R, yc, R, ryh+P.os, 0.55)
    return U(b, h)


@G('n', 'n', 'd', 'd')
def g_n(k, P): return arche(k, P, 0, W_n(P), P.xh, P.xh)


@G('h', 'h', 'd', 'd')
def g_h(k, P): return arche(k, P, 0, W_n(P), P.xh, P.asc)


@G('m', 'm', 'd', 'd')
def g_m(k, P):
    a = W_n(P)*0.82+110*P.g; T = P.T
    g1 = arche(k, P, 0, a, P.xh, P.xh)
    g2 = arche(k, P, a-T, 2*a-T, P.xh, 0)
    return U(g1, g2)


@G('u', 'u', 'd', 'd')
def g_u(k, P):
    W = W_n(P)
    return k.rot180(arche(k, P, 0, W, P.xh, P.xh), W/2, P.xh/2)


@G('r', 'r', 'd', 'o')
def g_r(k, P):
    W = W_n(P)*0.86+70*P.g
    return arche(k, P, 0, W, P.xh, P.xh, coupe=W*0.5+(W*0.5-P.T)*0.80)


@G('l', 'l', 'd', 'd')
def g_l(k, P): return k.rect(0, 0, P.T, P.asc)


def point(k, P, cx, cy):
    return k.carre(cx, cy, P.pt)


def y_point(P, base): return base+90+0.45*P.T+P.pt/2


@G('i', 'i', 'd', 'd')
def g_i(k, P):
    return U(k.rect(0, 0, P.T, P.xh), point(k, P, P.T/2, y_point(P, P.xh)))


@G('dotlessi', 0x131, 'd', 'd')
def g_dotlessi(k, P): return k.rect(0, 0, P.T, P.xh)


@G('j', 'j', 'o', 'd')
def g_j(k, P):
    T = P.T; rx = 150+40*P.g; ry = 150+20*P.g
    yc = P.desc+ry
    x1 = T
    f = k.rect(0, yc, T, P.xh)
    h = crochet_bas(k, P, x1, yc, rx, ry+P.os, 0.20)
    return U(f, h, point(k, P, T/2, y_point(P, P.xh)))


@G('t', 't', 'o', 'o')
def g_t(k, P):
    T = P.T; c = 105+30*P.g
    f = k.rect(c, 0, c+T, 660)
    b = k.rect(0, P.xh-P.H, 2*c+T, P.xh)
    return U(f, b)


@G('f', 'f', 'o', 'o')
def g_f(k, P):
    T = P.T; rf = 105+0.7*P.T; c = 95+26*P.g
    x0 = c
    cx = x0+rf; cy = P.asc-rf
    ring = k.anneau(cx, cy, rf, rf+P.os)
    arc = I(I(ring, demi_plan('haut', cy)), demi_plan('gauche', cx+(rf-P.T)*0.80))
    f = k.rect(x0, 0, x0+T, cy)
    b = k.rect(0, P.xh-P.H, x0+T+c*1.05, P.xh)
    return U(arc, f, b)


@G('s', 's', 'r', 'r')
def g_s(k, P):
    T = P.T; H = P.H*0.92
    W = 372+96*P.g; rx = W/2; cx = rx
    ry = (P.xh+2*P.os+H)/4
    cy1 = P.xh+P.os-ry; cy2 = -P.os+ry
    a = 0.14*ry
    mq = geo.reg_marque()
    r1 = D(k.anneau(cx, cy1, rx*0.96, ry, eh=H), rect(cx, -GRAND, GRAND, cy1+a))
    mq2 = geo.reg_marque()
    r2 = D(k.anneau(cx, cy2, rx, ry, eh=H), rect(-GRAND, cy2-a, cx, GRAND))
    if P.fin: r1 = _transforme(r1, 1, 0, 0, 1, rx*0.04, 0); geo.reg_transforme(mq, (1, 0, 0, 1, rx*0.04, 0), mq2)
    return U(r1, r2)


@G('v', 'v', 'v', 'v')
def g_v(k, P):
    W = 470+70*P.g
    ap = (W/2, -P.osa)
    f, ia, u1, u2 = k.tri_creux(ap, pro(ap, (0, P.xh)), pro(ap, (W, P.xh)))
    f = I(f, bande(-P.osa-1, P.xh))
    return D(f, k.encoche(ia, u1, u2))


@G('w', 'w', 'v', 'v')
def g_w(k, P):
    W = 700+110*P.g; q = W/4
    a1_, a2_ = (q, -P.osa), (3*q, -P.osa)
    f1, ia1, a1, b1 = k.tri_creux(a1_, pro(a1_, (0, P.xh)), pro(a1_, (2*q, P.xh)))
    f2, ia2, a2, b2 = k.tri_creux(a2_, pro(a2_, (2*q, P.xh)), pro(a2_, (W, P.xh)))
    f = I(U(f1, f2), bande(-P.osa-1, P.xh))
    return D(f, k.encoche(ia1, a1, b1), k.encoche(ia2, a2, b2))


@G('x', 'x', 'v', 'v')
def g_x(k, P):
    W = 450+80*P.g
    b1 = k.diag(0, P.xh, W, 0, haut='g', bas='d')
    b2 = k.diag(W, P.xh, 0, 0, haut='d', bas='g')
    return U(b1, b2)


@G('y', 'y', 'v', 'v')
def g_y(k, P):
    W = 470+70*P.g
    xd_bas = W/2-(W/2)*abs(P.desc)/P.xh
    b1 = k.diag(W, P.xh, xd_bas, P.desc, haut='d', bas='d')
    # bras gauche : il finit dans le bras droit à la ligne de base
    xr0 = W-(W-xd_bas)*P.xh/(P.xh-P.desc)
    b2 = k.diag(0, P.xh, xr0, 0, haut='g', bas='d')
    return U(b1, b2)


@G('k', 'k', 'd', 'v')
def g_k(k, P):
    T = P.T; W = 420+80*P.g
    f = k.rect(0, 0, T, P.asc)
    return U(f, chevron_k(k, P, T, W, P.xh, 0.36))


def chevron_k(k, P, T, W, h, fy):
    """Bras et jambe du k et du K : un triangle évidé couché, pointe cachée dans le fût."""
    ap = (T*0.35, h*fy)
    f, ia, u1, u2 = k.tri_creux(ap, pro(ap, (W, h)), pro(ap, (W, 0)))
    return I(f, rect(T*0.2, 0, GRAND, h))


@G('z', 'z', 'o', 'o')
def g_z(k, P):
    W = 400+70*P.g; H = P.H
    h = k.rect(0, P.xh-H, W, P.xh)
    b = k.rect(0, 0, W*(1.03 if P.fin else 1), H)
    d = k.diag(W, P.xh-H, 0, H, haut='d', bas='g')
    return U(h, b, d)


# ============================================================================= capitales
def R_O(P): return 352+44*P.g


@G('O', 'O', 'r', 'r')
def g_O(k, P):
    R = R_O(P)
    return k.anneau(R, P.cap/2, R, P.cap/2+P.osc)


@G('Q', 'Q', 'r', 'r')
def g_Q(k, P):
    R = R_O(P)
    o = k.anneau(R, P.cap/2, R, P.cap/2+P.osc)
    # la queue part du centre ; la contre-forme la recoupe, si bien qu'elle sort de l'anneau à toute graisse
    q = k.diag(R*0.95, P.cap*0.5, 2*R+20, -90-0.1*P.T, haut='g', bas='d')
    creux = ellipse(R, P.cap/2, R-P.T, P.cap/2+P.osc-P.H, P.k)
    return U(o, D(q, creux))


@G('C', 'C', 'r', 'o')
def g_C(k, P):
    R = R_O(P)*0.95; cy = P.cap/2
    ring = k.anneau(R, cy, R, P.cap/2+P.osc)
    a = 0.46*P.cap/2
    return D(ring, k.rect(R, cy-a, 2*R+50, cy+a))


@G('G', 'G', 'r', 'd')
def g_G(k, P):
    R = R_O(P)*0.97; cy = P.cap/2; T = P.T
    ring = k.anneau(R, cy, R, P.cap/2+P.osc)
    a = 0.46*P.cap/2
    ring = D(ring, k.rect(R, cy, 2*R+50, cy+a))
    barre = k.rect(R*1.08, cy-P.H, 2*R, cy)
    return U(ring, barre)


@G('D', 'D', 'd', 'r')
def g_D(k, P):
    T, H = P.T, P.H; W = 560+70*P.g
    ry = P.cap/2; rx = ry*0.86; cx = W-rx
    f = k.rect(0, 0, T, P.cap)
    h = k.rect(0, P.cap-H, cx, P.cap); b = k.rect(0, 0, cx, H)
    ring = k.anneau(cx, ry, rx, ry)
    return U(f, h, b, I(ring, demi_plan('droite', cx)))


def boucle(k, P, x0, y0, y1, W):
    """Boucle de P, B, R : barres horizontales en y0 et y1 depuis x0, demi-anneau à droite (largeur d'encre W)."""
    H = P.H
    ry = (y1-y0)/2; rx = min(ry*1.02, W*0.6); cx = W-rx; cy = y0+ry
    h = k.rect(x0, y1-H, cx, y1); b = k.rect(x0, y0, cx, y0+H)
    ring = k.anneau(cx, cy, rx, ry)
    return U(h, b, I(ring, demi_plan('droite', cx)))


@G('P', 'P', 'd', 'r')
def g_P(k, P):
    W = 500+70*P.g
    return U(k.rect(0, 0, P.T, P.cap), boucle(k, P, 0, P.cap*0.40, P.cap, W))


@G('R', 'R', 'd', 'v')
def g_R(k, P):
    W = 520+70*P.g; y0 = P.cap*0.40
    b = boucle(k, P, 0, y0, P.cap, W*0.96)
    j = k.diag(W*0.42, y0+P.H/2, W, 0, haut='g', bas='d')
    return U(k.rect(0, 0, P.T, P.cap), b, j)


@G('B', 'B', 'd', 'r')
def g_B(k, P):
    W = 520+70*P.g; ym = P.cap*0.54
    b1 = boucle(k, P, 0, ym-P.H, P.cap, W*0.92)
    b2 = boucle(k, P, 0, 0, ym, W)
    return U(k.rect(0, 0, P.T, P.cap), b1, b2)


@G('E', 'E', 'd', 'o')
def g_E(k, P):
    W = 430+60*P.g; H = P.H
    ym = P.cap/2+(0.02*P.cap if P.fin else 0)
    return U(k.rect(0, 0, P.T, P.cap), k.rect(0, P.cap-H, W, P.cap),
             k.rect(0, ym-H/2, W*(0.92 if P.fin else 1), ym+H/2), k.rect(0, 0, W*(1.03 if P.fin else 1), H))


@G('F', 'F', 'd', 'o')
def g_F(k, P):
    W = 420+60*P.g; H = P.H
    ym = P.cap/2+(0.0*P.cap if P.fin else 0)
    return U(k.rect(0, 0, P.T, P.cap), k.rect(0, P.cap-H, W, P.cap),
             k.rect(0, ym-H/2, W*(0.92 if P.fin else 1), ym+H/2))


@G('H', 'H', 'd', 'd')
def g_H(k, P):
    W = 560+80*P.g; T, H = P.T, P.H
    ym = P.cap/2+(0.02*P.cap if P.fin else 0)
    return U(k.rect(0, 0, T, P.cap), k.rect(W-T, 0, W, P.cap), k.rect(0, ym-H/2, W, ym+H/2))


@G('I', 'I', 'd', 'd')
def g_I(k, P): return k.rect(0, 0, P.T, P.cap)


@G('L', 'L', 'd', 'o')
def g_L(k, P):
    W = 400+60*P.g
    return U(k.rect(0, 0, P.T, P.cap), k.rect(0, 0, W, P.H))


@G('T', 'T', 'o', 'o')
def g_T(k, P):
    W = 500+60*P.g; T = P.T
    return U(k.rect(0, P.cap-P.H, W, P.cap), k.rect(W/2-T/2, 0, W/2+T/2, P.cap))


@G('J', 'J', 'o', 'd')
def g_J(k, P):
    T = P.T; W = 400+70*P.g; rx = W/2; ry = rx*0.95
    yc = ry
    f = k.rect(W-T, yc, W, P.cap)
    h = crochet_bas(k, P, W, yc, rx, ry+P.osc, 0.10)
    return U(f, h)


@G('U', 'U', 'd', 'd')
def g_U(k, P):
    W = 560+80*P.g
    return k.rot180(arche(k, P, 0, W, P.cap, P.cap), W/2, P.cap/2)


@G('K', 'K', 'd', 'v')
def g_K(k, P):
    T = P.T; W = 540+80*P.g
    f = k.rect(0, 0, T, P.cap)
    return U(f, chevron_k(k, P, T, W, P.cap, 0.38))


@G('A', 'A', 'v', 'v')
def g_A(k, P):
    W = 620+80*P.g; m = 3.0
    top = P.cap+P.osa
    f, ia, u1, u2 = k.tri_creux((W/2, top), (W/2-m*W/2, top-m*top), (W/2+m*W/2, top-m*top))
    yb = P.cap*0.26
    barre = k.rect(0, yb, W, yb+P.H)
    ext = poly([(W/2, top), (W/2-m*W/2, top-m*top), (W/2+m*W/2, top-m*top)])
    f = I(U(f, I(barre, ext)), bande(0, top+1))
    return D(f, k.encoche(ia, (-u1[0], -u1[1]), (-u2[0], -u2[1])))


@G('V', 'V', 'v', 'v')
def g_V(k, P):
    W = 620+80*P.g; m = 3.0
    f, ia, u1, u2 = k.tri_creux((W/2, -P.osa), (W/2-m*W/2, -P.osa+m*(P.cap+P.osa)),
                                (W/2+m*W/2, -P.osa+m*(P.cap+P.osa)))
    f = I(f, bande(-P.osa-1, P.cap))
    return D(f, k.encoche(ia, u1, u2))


@G('W', 'W', 'v', 'v')
def g_W(k, P):
    W = 900+130*P.g; q = W/4; c = P.cap
    a1_, a2_ = (q, -P.osa), (3*q, -P.osa)
    f1, ia1, a1, b1 = k.tri_creux(a1_, pro(a1_, (0, c)), pro(a1_, (2*q, c)))
    f2, ia2, a2, b2 = k.tri_creux(a2_, pro(a2_, (2*q, c)), pro(a2_, (W, c)))
    f = I(U(f1, f2), bande(-P.osa-1, c))
    return D(f, k.encoche(ia1, a1, b1), k.encoche(ia2, a2, b2))


@G('M', 'M', 'd', 'd')
def g_M(k, P):
    W = 700+100*P.g; T = P.T; c = P.cap
    m = 2.0
    v, ia, u1, u2 = k.tri_creux((W/2, -P.osa), (W/2-m*W/2, -P.osa+m*(c+P.osa)), (W/2+m*W/2, -P.osa+m*(c+P.osa)))
    f = I(U(v, k.rect(0, 0, T, c), k.rect(W-T, 0, W, c)), bande(-P.osa-1, c))
    return D(f, k.encoche(ia, u1, u2))


@G('N', 'N', 'd', 'd')
def g_N(k, P):
    W = 580+80*P.g; T = P.T
    d = k.diag(0, P.cap, W, 0, haut='g', bas='d')
    return U(k.rect(0, 0, T, P.cap), k.rect(W-T, 0, W, P.cap), d)


@G('X', 'X', 'v', 'v')
def g_X(k, P):
    W = 600+80*P.g
    return U(k.diag(0, P.cap, W, 0, haut='g', bas='d'), k.diag(W, P.cap, 0, 0, haut='d', bas='g'))


@G('Y', 'Y', 'v', 'v')
def g_Y(k, P):
    W = 600+80*P.g; T = P.T; ym = P.cap*0.42
    f = k.rect(W/2-T/2, 0, W/2+T/2, ym)
    b1 = k.diag(0, P.cap, W/2+T/2, ym-P.T*0.3, haut='g', bas='d')
    b2 = k.diag(W, P.cap, W/2-T/2, ym-P.T*0.3, haut='d', bas='g')
    return I(U(f, b1, b2), bande(0, P.cap))


@G('Z', 'Z', 'o', 'o')
def g_Z(k, P):
    W = 540+70*P.g; H = P.H
    h = k.rect(0, P.cap-H, W, P.cap)
    b = k.rect(0, 0, W*(1.03 if P.fin else 1), H)
    d = k.diag(W, P.cap-H, 0, H, haut='d', bas='g')
    return U(h, b, d)


@G('S', 'S', 'r', 'r')
def g_S(k, P):
    H = P.H*0.92; W = 480+110*P.g; rx = W/2; cx = rx
    ry = (P.cap+2*P.osc+H)/4
    cy1 = P.cap+P.osc-ry; cy2 = -P.osc+ry
    a = 0.14*ry
    mq = geo.reg_marque()
    r1 = D(k.anneau(cx, cy1, rx*0.95, ry, eh=H), rect(cx, -GRAND, GRAND, cy1+a))
    mq2 = geo.reg_marque()
    r2 = D(k.anneau(cx, cy2, rx, ry, eh=H), rect(-GRAND, cy2-a, cx, GRAND))
    if P.fin: r1 = _transforme(r1, 1, 0, 0, 1, rx*0.05, 0); geo.reg_transforme(mq, (1, 0, 0, 1, rx*0.05, 0), mq2)
    return U(r1, r2)


# ============================================================================= chiffres
@G('zero', '0', 'r', 'r')
def g_0(k, P):
    rx = 262+50*P.g
    return k.anneau(rx, P.cap/2, rx, P.cap/2+P.osc)


@G('one', '1', 'o', 'd')
def g_1(k, P):
    T = P.T; s0 = 150+20*P.g
    f = k.rect(s0, 0, s0+T, P.cap)
    # le drapeau : un triangle accroché au fût (ses deux sommets de droite sont cachés dans le fût)
    fw = 120+40*P.g; fh = 170+40*P.g
    dr = k.tri((s0+T*0.5, P.cap), (s0-fw, P.cap-fh), (s0+T*0.5, P.cap-fh*0.45-P.Dg*1.3))
    return U(f, dr)


@G('two', '2', 'o', 'o')
def g_2(k, P):
    W = 470+80*P.g; rx = W/2; ry = rx*0.98; cy = P.cap+P.osc-ry
    ring = k.anneau(rx, cy, rx, ry)
    haut = D(I(ring, demi_plan('haut', cy-0.25*ry)), rect(-GRAND, -GRAND, rx, cy+0.05*ry))
    d = k.diag(W, cy-0.2*ry, 0, P.H, haut='d', bas='g')
    b = k.rect(0, 0, W*(1.02 if P.fin else 1), P.H)
    return U(haut, d, b)


@G('three', '3', 'o', 'r')
def g_3(k, P):
    H = P.H; W = 460+80*P.g
    s = P.cap+2*P.osc+H
    ry1 = s*0.47/2; ry2 = s*0.53/2
    rx2 = W/2; rx1 = rx2*0.88; cx = W-rx2
    cy1 = P.cap+P.osc-ry1; cy2 = -P.osc+ry2
    r1 = D(k.anneau(W-rx1, cy1, rx1, ry1), rect(-GRAND, -GRAND, cx, cy1+0.1*ry1))
    r2 = D(k.anneau(cx, cy2, rx2, ry2), rect(-GRAND, cy2-0.15*ry2, cx, GRAND))
    return U(r1, r2)


@G('four', '4', 'o', 'd')
def g_4(k, P):
    T = P.T; W = 500+80*P.g; xs = W*0.66; yb = P.cap*0.24
    f = k.rect(xs, 0, xs+T, P.cap)
    b = k.rect(0, yb, W, yb+P.H)
    d = k.diag(xs+T, P.cap, 0, yb, haut='d', bas='g')
    return U(f, b, I(d, bande(yb, P.cap)))


@G('five', '5', 'o', 'r')
def g_5(k, P):
    T = P.T; W = 480+80*P.g
    rx = W/2*1.0; ry = P.cap*0.31; cx = rx; cy = ry-P.osc
    xs = cx-(rx-T)*0.55                             # le fût tombe dans la contre-forme
    ring = k.anneau(cx, cy, rx, ry+P.osc*0)
    ring = D(ring, rect(-GRAND, cy-0.45*(ry-P.H), xs, GRAND))
    yt = y_sur_ellipse(cx, cy, rx, ry, xs+T/2, 1)
    f = k.rect(xs, yt-T*0.6, xs+T, P.cap)
    h = k.rect(xs, P.cap-P.H, W*0.96, P.cap)
    return U(ring, f, h)


@G('six', '6', 'r', 'r')
def g_6(k, P):
    W = 500+80*P.g; rx = W/2; ry = P.cap*0.32+P.osc; cy = ry-P.osc
    ring = k.anneau(rx, cy, rx, ry)
    # le trait du 6 : son bord gauche est TANGENT à la panse (jonction lisse), son pied est caché dans l'anneau
    xt = rx*1.15; q = (rx-rx*0.8, cy+ry*0.6)
    for _ in range(6):
        top_g = xt-_demi_largeur(q, (xt, P.cap), P.Dg)*2
        q = tangente_depuis((top_g, P.cap), rx, cy, rx, ry, P.k)
    d = k.diag(xt, P.cap, q[0], q[1], haut='d', bas='g')
    creux = ellipse(rx, cy, rx-P.T, ry-P.H, P.k)
    return U(ring, D(d, creux))


@G('nine', '9', 'r', 'r')
def g_9(k, P):
    W = 500+80*P.g
    return k.rot180(g_6(k, P), W/2, P.cap/2)


@G('seven', '7', 'o', 'o')
def g_7(k, P):
    W = 460+70*P.g
    h = k.rect(0, P.cap-P.H, W, P.cap)
    d = k.diag(W, P.cap-P.H, W*0.22, 0, haut='d', bas='g')
    return U(h, d)


@G('eight', '8', 'r', 'r')
def g_8(k, P):
    W = 490+80*P.g; H = P.H
    s = P.cap+2*P.osc+H
    ry1 = s*0.46/2; ry2 = s*0.54/2
    rx2 = W/2; rx1 = rx2*0.88; cx = rx2
    r1 = k.anneau(cx, P.cap+P.osc-ry1, rx1, ry1)
    r2 = k.anneau(cx, -P.osc+ry2, rx2, ry2)
    return U(r1, r2)


# ============================================================================= ponctuation
@G('space', ' ')
def g_space(k, P): return None


@G('period', '.', 'p', 'p')
def g_period(k, P): return k.rect(0, 0, P.pt, P.pt)


@G('comma', ',', 'p', 'p')
def g_comma(k, P):
    c = P.pt
    return U(k.rect(0, 0, c, c), k.tri((0, 0.02), (c, 0.02), (-0.15*c, -1.15*c)) if not P.fin else
             k.tri((c*0.02, c*0.3), (c, c*0.3), (-0.12*c, -1.1*c-6)))


@G('colon', ':', 'p', 'p')
def g_colon(k, P):
    c = P.pt
    return U(k.rect(0, 0, c, c), k.rect(0, P.xh-c, c, P.xh))


@G('semicolon', ';', 'p', 'p')
def g_semicolon(k, P):
    c = P.pt
    return U(g_comma(k, P), k.rect(0, P.xh-c, c, P.xh))


@G('exclam', '!', 'p', 'p')
def g_exclam(k, P):
    c = P.pt; T = P.T*1.04 if P.fin else P.T
    x0 = (c-T)/2
    trait = k.poly([(x0, P.cap), (x0+T, P.cap), (x0+T*(0.86 if P.fin else 1), c+120+0.3*P.T),
                    (x0+T*(0.14 if P.fin else 0), c+120+0.3*P.T)])
    return U(k.rect(0, 0, c, c), trait)


@G('question', '?', 'o', 'o')
def g_question(k, P):
    T = P.T; W = 400+120*P.g; rx = W/2; ry = rx*(0.92-0.25*P.g); cy = P.cap+P.osc-ry
    ring = k.anneau(rx, cy, rx, ry)
    haut = D(ring, rect(-GRAND, -GRAND, rx-T/2, cy))       # le haut et le quart bas droit, coupé sur le fût
    c = P.pt
    yb = c+120+0.3*P.T
    f = k.rect(rx-T/2, yb, rx+T/2, cy-ry+P.H*0.6)
    return U(haut, f, k.rect(rx-c/2, 0, rx+c/2, c))


@G('hyphen', '-', 'o', 'o')
def g_hyphen(k, P):
    W = 230+50*P.g; y = P.xh*0.52
    return k.rect(0, y-P.H/2, W, y+P.H/2)


@G('quotesingle', "'", 'p', 'p')
def g_quotesingle(k, P): return k.rect(0, P.cap-200, P.T, P.cap)


@G('quotedbl', '"', 'p', 'p')
def g_quotedbl(k, P):
    T = P.T; e = T+70+0.2*T
    return U(k.rect(0, P.cap-200, T, P.cap), k.rect(e, P.cap-200, e+T, P.cap))


@G('quoteright', 0x2019, 'p', 'p')
def g_quoteright(k, P):
    return k.decale(g_comma(k, P), 0, P.cap-P.pt)


@G('parenleft', '(', 'r', 'o')
def g_parenleft(k, P):
    rx = 230+40*P.g; y0, y1 = -170, 780; ym = (y0+y1)/2; ry = (y1-y0)/2+190
    ring = k.anneau(rx, ym, rx, ry, eh=P.T)
    return I(I(ring, demi_plan('gauche', rx)), bande(y0, y1))


@G('parenright', ')', 'o', 'r')
def g_parenright(k, P):
    rx = 230+40*P.g
    return k.miroir(g_parenleft(k, P), rx/2)


@G('slash', '/', 'v', 'v')
def g_slash(k, P):
    W = 330+60*P.g
    return k.diag(W, P.cap+40, 0, -140, haut='d', bas='g')


# ============================================================================= accents (triangles et carrés)
def acc_aigu(k, P, x, y):
    w = 150+30*P.g; h = 150+0.2*P.T; e = P.T*1.15
    return k.tri((x-w/2, y), (x+w/2-e, y+h), (x+w/2+e*0.15, y+h-e*0.35)) if P.fin else \
        k.tri((x-w/2, y), (x+w/2-e, y+h), (x+w/2, y+h))


def acc_grave(k, P, x, y):
    w = 150+30*P.g; h = 150+0.2*P.T; e = P.T*1.15
    return k.tri((x+w/2, y), (x-w/2+e, y+h), (x-w/2-e*0.15, y+h-e*0.35)) if P.fin else \
        k.tri((x+w/2, y), (x-w/2+e, y+h), (x-w/2, y+h))


def acc_circ(k, P, x, y):
    w = 260+130*P.g; h = 150+0.15*P.T
    f, ia, u1, u2 = k.tri_creux((x, y+h+P.osa*0.5), (x-w/2*3, y+h-3*h), (x+w/2*3, y+h-3*h), ep=P.Dg*(0.88-0.28*P.g))
    return I(f, bande(y, y+h+P.osa))


def acc_trema(k, P, x, y):
    c = P.pt*0.95; e = c+70+0.25*P.T
    return U(k.rect(x-e/2-c/2, y, x-e/2+c/2, y+c), k.rect(x+e/2-c/2, y, x+e/2+c/2, y+c))


def acc_cedille(k, P, x, y):
    c = P.T*1.05+20
    return k.tri((x-c/2, y+4), (x+c/2, y+4), (x-c*0.35, y-150-0.25*P.T))


ACCENTS = {'grave': (acc_grave, 0x300), 'acute': (acc_aigu, 0x301), 'circumflex': (acc_circ, 0x302),
           'dieresis': (acc_trema, 0x308)}

COMPOSES = [  # nom, unicode, base, accent
    ('agrave', 'à', 'a', 'grave'), ('acircumflex', 'â', 'a', 'circumflex'), ('adieresis', 'ä', 'a', 'dieresis'),
    ('eacute', 'é', 'e', 'acute'), ('egrave', 'è', 'e', 'grave'), ('ecircumflex', 'ê', 'e', 'circumflex'),
    ('edieresis', 'ë', 'e', 'dieresis'), ('icircumflex', 'î', 'dotlessi', 'circumflex'),
    ('idieresis', 'ï', 'dotlessi', 'dieresis'), ('ocircumflex', 'ô', 'o', 'circumflex'),
    ('odieresis', 'ö', 'o', 'dieresis'), ('ugrave', 'ù', 'u', 'grave'), ('ucircumflex', 'û', 'u', 'circumflex'),
    ('udieresis', 'ü', 'u', 'dieresis'),
    ('Agrave', 'À', 'A', 'grave'), ('Eacute', 'É', 'E', 'acute'), ('Egrave', 'È', 'E', 'grave'),
    ('Ecircumflex', 'Ê', 'E', 'circumflex'),
]


def _compose(base, acc):
    ub, fb, cotes = GLYPHES[base]
    fa = ACCENTS[acc][0]
    def f(k, P):
        p = fb(k, P)
        x0, y0, x1, y1 = p.bounds
        cx = (x0+x1)/2
        if base == 'dotlessi': cx = P.T/2
        if base in ('a', 'u'): cx = (x0+x1-P.T)/2 if base == 'a' else (x0+x1)/2-P.T*0.0
        haut = P.cap if base.isupper() else P.xh
        y = haut+(70 if base.isupper() else 100)+0.30*P.T
        if base.isupper(): y = haut+50+0.2*P.T
        return U(p, fa(k, P, cx, y))
    return f, cotes


for nom, ch, base, acc in COMPOSES:
    f, cotes = _compose(base, acc)
    GLYPHES[nom] = (ch, f, cotes)


def _cedille(base):
    ub, fb, cotes = GLYPHES[base]
    def f(k, P):
        p = fb(k, P); x0, y0, x1, y1 = p.bounds
        return U(p, acc_cedille(k, P, (x0+x1)/2, 0))
    return f, cotes


GLYPHES['ccedilla'] = ('ç',)+_cedille('c')
GLYPHES['Ccedilla'] = ('Ç',)+_cedille('C')


# ============================================================================= tirets et guillemets
@G('endash', 0x2013, 'o', 'o')
def g_endash(k, P):
    y = P.xh*0.52; return k.rect(0, y-P.H/2, 500, y+P.H/2)


@G('emdash', 0x2014, 'o', 'o')
def g_emdash(k, P):
    y = P.xh*0.52; return k.rect(0, y-P.H/2, 900, y+P.H/2)


def chevron(k, P, x0, sens):
    """Chevron = triangle évidé couché ; sens -1 : pointe à gauche."""
    w = 160+70*P.g; ym = P.xh*0.50; h = 140+60*P.g
    if sens < 0: ap, a, b = (x0-P.osa*0.3, ym), (x0+w, ym+h), (x0+w, ym-h)
    else: ap, a, b = (x0+w+P.osa*0.3, ym), (x0, ym+h), (x0, ym-h)
    f, ia, u1, u2 = k.tri_creux(ap, pro(ap, a), pro(ap, b), ep=P.Dg*(1.0-0.25*P.g))
    return I(f, rect(x0, -GRAND, x0+w, GRAND))


@G('guilsinglleft', 0x2039, 'v', 'v')
def g_gsl(k, P): return chevron(k, P, 0, -1)


@G('guilsinglright', 0x203A, 'v', 'v')
def g_gsr(k, P): return chevron(k, P, 0, 1)


@G('guillemotleft', 0xAB, 'v', 'v')
def g_gl(k, P):
    e = 125+150*P.g
    return U(chevron(k, P, 0, -1), chevron(k, P, e, -1))


@G('guillemotright', 0xBB, 'v', 'v')
def g_gr(k, P):
    e = 125+150*P.g
    return U(chevron(k, P, 0, 1), chevron(k, P, e, 1))
