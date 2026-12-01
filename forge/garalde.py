"""garalde.py — la base « serif-texte » : un sérif de TEXTE, une garalde (dans l'esprit de Garamond ou de Sabon).

Pour les livres, les sites, le texte long, lu de 9 à 14 pt : contraste modéré, axe oblique, empattements en congé,
proportions anciennes (hauteur d'x modérée, ascendantes plus hautes que les capitales, O et M larges, E F L S étroites),
a et g à deux étages, chiffres alignés par défaut et elzéviriens à la demande (FONCTIONS : onum).

L'OUTIL : LA PLUME BIAISE. C'est la plume à deux largeurs de serif.py (plein S, délié H), tenue en biais.
  * LES RONDES (Double, contre_forme) : le DEHORS est un ovale droit, exact ; le DEDANS — la contre-forme — est un ovale
    de même tension, penché de l'angle de la plume (« biais », 11° ; moins pour une ronde étroite ou plate). Ses rayons
    sont cherchés pour que le trait vaille exactement S au plus plein et H au plus délié. L'axe est donc oblique : le o
    est plein vers 2 h et 8 h, délié en haut à gauche et en bas à droite. Les deux bords restent des ovales, à toutes
    les graisses : rien ne gondole, même au plus gras. Une même construction pour o c e b d p q a g, O C G D Q, 0 6 8 9,
    les panses de D P R B, %, € : une ronde qui part d'un fût (b d p q, le bas du a) s'y appuie (son dedans touche le
    bord du fût), une ronde qui y entre (l'arche de n m h, le u, le haut du a) en prend la graisse.
  * LES TRAITS DROITS prennent leur graisse de leur RÔLE, comme dans serif.py : fût et descente en plein, barre et
    montée « / » en délié.
    Pourquoi pas le bec plat du calame (gestes.Nib) ? Tenu à 20-30°, il donne aux barres 0,39 à 0,64 du fût, aux
    montées « / » 0,75 à 0,82, et aux descentes un trait plus gras que le fût (1,06 à 1,13) : c'est l'écriture
    humanistique. Le caractère gravé qui en est sorti a rationalisé le contraste — montées et barres en délié — et n'a
    gardé de la plume que l'axe oblique des rondes et l'attaque en biais des fûts.
  * EMPATTEMENTS EN CONGÉ (conge, serif, dserif) : chaque empattement part du trait qu'il termine par un congé creux,
    tangent au dessus de l'empattement et au bord du trait — fût ou diagonale, biais compris (règle 39).
  * TÊTE EN BIAIS (tete) : les fûts du bas de casse sont coupés en haut dans la pente de l'attaque (« tete », 24°) et se
    prolongent à gauche en un coin, raccordé au fût par le même congé.
  * GOUTTES au bout des courbes du bas de casse et des chiffres (a c f g j r s y 2 3 5 6 9 ?), coupe d'équerre au bas
    du c et du e (là où la plume est déliée) et au bout des courbes des capitales (C G S €).

Les cotes sont des fonctions linéaires du plein S ; les rayons des contre-formes, cherchés par la méthode de Newton,
varient en douceur avec lui : les masters s'interpolent (contrôle FIDÉLITÉ).
"""
import math
from pen import (Line, KC, add, sub, mul, cross, dot, unit, left, dist, super_arc, oval_contour, bez, dbez, _quadrant,
                 _handles, area)
import serif as S0
from serif import tangent_angle, tangent_slope
from glyphs import COMPOSITES, s_geometry, _diag_geom, angle_tangente  # noqa (COMPOSITES : lu par build.py)
import variantes
import signes

lerp = lambda a, b, t: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)


# ============================================================================ l'ovale et la plume biaise
def ov_pt(ov, a):
    """(point, tangente unitaire dans le sens des angles croissants) de l'ovale ov = (cx, cy, rx, ry, k) à l'angle
    paramétrique a (degrés, comme pen.super_arc : direction (rx·cos a, ry·sin a) depuis le centre)."""
    cx, cy, rx, ry, k = ov
    q = math.floor(a/90.0+1e-12); loc = a-90*q
    P = _quadrant(cx, cy, rx, ry, k, q)
    if loc <= 1e-9: t = 0.0
    elif loc >= 90-1e-9: t = 1.0
    else:
        c0, s0 = math.cos(math.radians(90*q)), math.sin(math.radians(90*q)); lo, hi = 0.0, 1.0
        for _ in range(44):
            m = (lo+hi)/2; x, y = bez(P, m); u, v = (x-cx)/rx, (y-cy)/ry
            if math.degrees(math.atan2(-u*s0+v*c0, u*c0+v*s0)) < loc: lo = m
            else: hi = m
        t = (lo+hi)/2
    return bez(P, t), unit(dbez(P, t))


class Double:
    """UNE RONDE À LA PLUME BIAISE : le dehors est un ovale droit (cx, cy, Rx, Ry, k), le dedans — la contre-forme — un
    ovale de même tension, penché de l'angle de la plume (rot, sens trigo : son haut part à gauche). Le trait est donc
    délié vers 11 h et 5 h, plein vers 2 h et 8 h : l'axe oblique des garaldes. Les deux bords sont des ovales exacts,
    quelle que soit la graisse : rien ne gondole, même au plus gras."""

    def __init__(self, ov, rot, ix, iy, ci=None):
        self.ov, self.rot, self.ix, self.iy = ov, rot, ix, iy
        self.ci = (ov[0], ov[1]) if ci is None else ci
        self.c, self.s = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def O(self, a):
        return ov_pt(self.ov, a)[0]

    def I(self, b):
        p = ov_pt((0.0, 0.0, self.ix, self.iy, self.ov[4]), b)[0]
        return (self.ci[0]+p[0]*self.c-p[1]*self.s, self.ci[1]+p[0]*self.s+p[1]*self.c)

    def nout(self, a):
        _, d = ov_pt(self.ov, a); return (d[1], -d[0])

    def b_normale(self, a):
        """Angle du dedans qui est sur la normale du dehors à l'angle a : la coupe y est d'équerre."""
        O, n = self.O(a), self.nout(a)
        f = lambda b: cross(n, sub(self.I(b), O))
        lo, hi = a-self.rot-70.0, a-self.rot+70.0; flo = f(lo)
        for _ in range(48):
            m = (lo+hi)/2
            if (f(m) > 0) == (flo > 0): lo = m
            else: hi = m
        return (lo+hi)/2

    def b_appui(self, d):
        """Angle du dedans où il est le plus avancé dans la direction d (degrés) : là où sa tangente est en travers de d
        (d = 0 : son point le plus à droite, tangente verticale)."""
        u = (math.cos(math.radians(d)), math.sin(math.radians(d)))
        g = lambda b: dot(self.I(b), u)
        lo, hi = d-self.rot-60.0, d-self.rot+60.0; r = (math.sqrt(5)-1)/2
        for _ in range(60):
            m1, m2 = hi-r*(hi-lo), lo+r*(hi-lo)
            if g(m1) > g(m2): hi = m2
            else: lo = m1
        return (lo+hi)/2


_TAB = {}


def _appui_unite(k):
    """Fonction d'appui de l'ovale unité de tension k : h(d) = max p·(cos d, sin d), d par quarts de degré."""
    if k not in _TAB:
        import numpy as np
        pts = [bez(_quadrant(0.0, 0.0, 1.0, 1.0, k, q), i/600.0) for q in range(4) for i in range(600)]
        A = np.array(pts); d = np.radians(np.arange(0, 360, 0.25))
        _TAB[k] = (A[:, 0][None, :]*np.cos(d)[:, None]+A[:, 1][None, :]*np.sin(d)[:, None]).max(1)
    return _TAB[k]


def appui(rx, ry, k, rot, nu):
    """Appui (distance du centre à la tangente) de l'ovale (rx, ry, k) penché de rot, dans les directions nu (degrés)."""
    import numpy as np
    m = np.radians(np.asarray(nu, dtype=float)-rot); vx, vy = rx*np.cos(m), ry*np.sin(m)
    d = (np.degrees(np.arctan2(vy, vx)) % 360.0)*4.0; i0 = np.floor(d).astype(int); fr = d-i0
    h = _appui_unite(k)
    return np.hypot(vx, vy)*(h[i0 % 1440]*(1-fr)+h[(i0+1) % 1440]*fr)


def contre_forme(ov, rot, S=None, H=None, appuis=None, ci=None):
    """La contre-forme penchée d'une ronde (voir Double). Deux façons de la fixer :
      S, H : le trait le plus plein vaut S et le plus délié H (une panse fermée : o, O, 0) ;
      appuis = [(direction, distance), (direction, distance)] : le dedans touche ces deux tangentes, mesurées depuis le
      centre du dehors (une ronde qui entre dans un fût : son dedans arrive sur le bord du fût, à S du dehors).
    Les rayons se cherchent par la méthode de Newton : ils varient en douceur avec la graisse."""
    import numpy as np
    cx, cy, Rx, Ry, k = ov; ci = (cx, cy) if ci is None else ci
    rot = rot*min(Rx/Ry, Ry/Rx)                          # une ronde étroite (0, %) ou plate (boucle du g) penche moins
    dc = (ci[0]-cx, ci[1]-cy)
    nu = np.arange(0.0, 360.0, 0.5); nr = np.radians(nu)
    hO = appui(Rx, Ry, k, 0.0, nu); sh = dc[0]*np.cos(nr)+dc[1]*np.sin(nr)

    def ext(t, sens):
        i = int(np.argmax(sens*t)); a, b, c = t[i-1], t[i], t[(i+1) % len(t)]
        den = a-2*b+c
        return b-(a-c)**2/(8*den) if abs(den) > 1e-12 else b

    def F(x):
        if appuis is None:
            t = hO-(appui(x[0], x[1], k, rot, nu)+sh)
            return np.array([ext(t, 1.0)-S, ext(t, -1.0)-H])
        return np.array([appui(x[0], x[1], k, rot, [d])[0]+dc[0]*math.cos(math.radians(d))+dc[1]*math.sin(math.radians(d))-v
                         for d, v in appuis])
    x = np.array([Rx-(S or 0.8*Rx/3), Ry-(H or 0.3*Ry/3)]) if appuis is None else np.array([0.7*Rx, 0.7*Ry])
    for _ in range(40):
        f0 = F(x); J = np.zeros((2, 2))
        for j in range(2):
            dx = np.zeros(2); dx[j] = 0.25; J[:, j] = (F(x+dx)-f0)/0.25
        step = np.linalg.solve(J, f0)
        m_ = abs(step).max()
        if m_ > 20.0: step = step*20.0/m_                 # pas bornés : la méthode reste sur la bonne solution
        x = np.maximum(x-step, 0.2*x)                     # (un rayon ne change pas de signe)
        if abs(step).max() < 1e-7: break
    if abs(F(x)).max() > 0.05:
        raise ValueError(f'contre-forme impossible pour cette ronde (écart {abs(F(x)).max():.2f} u) : ovale {Rx:.0f} × {Ry:.0f}, '
                         f'plein {S}, délié {H}, appuis {appuis}')
    return Double(ov, rot, float(x[0]), float(x[1]), ci)


# ============================================================================ contours libres (congés, têtes)
def _ct(pts, segs):
    """Contour fermé : départ pts, puis [('l', p) | ('c', c1, c2, p)] ; remis dans le sens trigo (encre)."""
    poly = [pts]
    cur = pts
    for s in segs:
        if s[0] == 'l': poly.append(s[1]); cur = s[1]
        else:
            for i in range(1, 9): poly.append(bez((cur, s[1], s[2], s[3]), i/8.0))
            cur = s[3]
    if area(poly) >= 0: return (pts, segs)
    # renverser
    nodes = [pts]+[s[-1] for s in segs]
    out = []; start = nodes[-1]
    for i in range(len(segs)-1, -1, -1):
        s = segs[i]; dst = nodes[i]
        out.append(('l', dst) if s[0] == 'l' else ('c', s[2], s[1], dst))
    return (start, out)


# ============================================================================ le contexte et le glyphe
class Ctx(S0.Ctx):
    def __init__(self, P, w, slant=0.0):
        super().__init__(P, w, slant)
        self.th = P.get('biais', 14.0)                      # angle de la plume : l'axe des rondes penche d'autant
        self.tt = P.get('tete', 24.0)                       # pente de la tête en biais des fûts du bas de casse
        self.st = self.H*P.get('serif_t', 1.10); self.stc = self.HC*P.get('serif_t', 1.10)   # épaisseur d'un empattement
        self.cg = P.get('conge', 1.0)                       # taille des congés (part du débord)

    def glyph(self, name, uni=None, case='lc', sb=('S', 'S'), ax=None, lref=None):
        g = TGlyph(self, name, uni, case, sb, ax, lref)
        self.glyphs[name] = g
        return g


class TGlyph(S0.SGlyph):
    # ---------------------------------------------------------------- la plume biaise
    def rails(self, fR, fL, n, c0=None, c1=None, hide='', closed=False):
        """Trait courbe donné par ses DEUX BORDS : fR(u), fL(u), u de 0 à 1 dans le sens du tracé (bord droit, bord gauche),
        en espace de la recette. Chaque bord est ajusté par n cubiques (mêmes tangentes aux bouts, même point au milieu) :
        n ne doit pas changer avec la graisse. c0 / c1 : chaque bord file tout droit, dans sa tangente, jusqu'à cette
        coupe (comme pen.Stroke : 'h', ('h', y), ('v', x), (point, direction)) — c'est ainsi qu'une ronde entre dans un
        fût. Rend un objet trait (.R, .L, .contours, .ends) : les gouttes et les bouts cachés marchent comme d'habitude."""
        from pen import _contour, _rev, line_x
        f = self.f

        def tan(fn, u, h=1e-4):
            a, b = max(0.0, u-h), min(1.0, u+h)
            return unit(sub(fn(b), fn(a)))

        def fit(fn, s_, e_):
            P0, P3, M = fn(s_), fn(e_), fn((s_+e_)/2)
            D0, D3 = tan(fn, s_), tan(fn, e_); ch = dist(P0, P3)/3
            ha, hb = _handles(P0, P3, D0, D3, M, ch, ch)
            return ('C', f(P0), f(add(P0, mul(D0, ha))), f(sub(P3, mul(D3, hb))), f(P3))
        us = [i/n for i in range(n+1)]
        R = [fit(fR, a, b) for a, b in zip(us, us[1:])]; L = [fit(fL, a, b) for a, b in zip(us, us[1:])]

        class T: pass
        st = T()
        if closed:
            st.R, st.L, st.ends = R, L, []
            st.contours = [_contour(R), _contour([_rev(q) for q in reversed(L)])]
        else:
            for spec, end in ((c0, 0), (c1, 1)):
                if spec is None: continue
                for side in (R, L):
                    sg = side[0] if end == 0 else side[-1]
                    P = sg[1] if end == 0 else sg[4]
                    D = unit(sub(sg[1], sg[2])) if end == 0 else unit(sub(sg[4], sg[3]))
                    cut = self._cut(spec, P)
                    X = line_x(P, D, cut[0], cut[1])
                    if end == 0: side.insert(0, ('L', X, P))
                    else: side.append(('L', P, X))
            st.R, st.L = R, L
            st.contours = [_contour(R+[_rev(q) for q in reversed(L)])]
            st.ends = [(R[0][1], L[0][1]), (R[-1][-1], L[-1][-1])]
        mid = lambda u: mul(add(fR(u), fL(u)), 0.5)
        self.skel += [('L', f(mid(a)), f(mid(b))) for a, b in zip(us, us[1:])]
        self.curves += st.contours
        self.parts.append(('curve', st.contours, [st.ends[int(k_)] for k_ in hide]))
        return st

    def ronde(self, D, a0, a1, b0=None, b1=None, n=None, c0=None, c1=None, hide=''):
        """Un arc d'une ronde à la plume biaise (Double D) : le dehors de l'angle a0 à a1, le dedans de b0 à b1 (par
        défaut : sur la normale du dehors, la coupe est d'équerre). Sens trigo si a1 > a0 : le dehors est à droite."""
        b0 = D.b_normale(a0) if b0 is None else b0; b1 = D.b_normale(a1) if b1 is None else b1
        while (b1-b0)-(a1-a0) > 180.0: b1 -= 360.0             # le dedans tourne dans le même sens que le dehors
        while (b1-b0)-(a1-a0) < -180.0: b1 += 360.0
        n = n or max(2, int(math.ceil(abs(a1-a0)/30.0-1e-6)))
        fo = lambda u: D.O(a0+(a1-a0)*u); fi = lambda u: D.I(b0+(b1-b0)*u)
        return self.rails(fo, fi, n, c0, c1, hide) if a1 > a0 else self.rails(fi, fo, n, c0, c1, hide)

    def panse(self, D, n=8):
        """Panse fermée (o, O, 0) : le dehors droit, le dedans penché."""
        b0 = D.b_normale(0.0)
        return self.rails(lambda u: D.O(360.0*u), lambda u: D.I(b0+360.0*u), n, closed=True)

    # ---------------------------------------------------------------- congés et empattements
    def conge(self, Cn, u0, d0, u1, d1, e=2.0, k=0.56):
        """Congé CREUX dans l'angle de deux bords qui se coupent en Cn (espace de la recette) : u0, u1 = directions des
        deux bords en partant de Cn (vers le dehors de l'angle plein : le long de l'empattement, le long du trait),
        d0, d1 = longueurs du congé sur chacun. La courbe est tangente aux deux bords : un quart d'ovale dont le centre
        est dans le vide. Le morceau entre de e unités dans l'encre des deux traits, sans en longer aucun bord."""
        u0, u1 = unit(u0), unit(u1)
        sgn = 1.0 if cross(u0, u1) > 0 else -1.0
        n0 = mul(left(u0), sgn); n1 = mul(left(u1), -sgn)    # normales qui pointent vers l'autre bord
        P0, P3 = add(Cn, mul(u0, d0)), add(Cn, mul(u1, d1))
        P1, P2 = add(P0, mul(sub(Cn, P0), k)), add(P3, mul(sub(Cn, P3), k))
        Ci = sub(Cn, mul(add(n0, n1), e))
        f = self.f
        ct = _ct(f(Ci), [('l', f(sub(P0, mul(n0, e)))), ('l', f(P0)), ('c', f(P1), f(P2), f(P3)),
                         ('l', f(sub(P3, mul(n1, e)))), ('l', f(Ci))])
        self.curves.append(ct); self.parts.append(('curve', [ct], [])); self._orn(ct)
        return ct

    def serif(self, x0, x1, y, sides='lr', up=True, L=None, t=None, Ll=None, Lr=None, conge=True):
        """Empattement d'un fût dont les bords sont x0..x1, posé sur le repère y (up : au-dessus du repère), raccordé au
        fût par un congé de chaque côté où il dépasse. Un seul côté : il part de l'axe du fût."""
        C = self.C
        L = (C.slc if self.cap else C.sl) if L is None else L
        t = (C.stc if self.cap else C.st) if t is None else t
        bar_ = super().serif(x0, x1, y, sides, up, L, t, Ll, Lr)
        if conge:
            ys = y+t if up else y-t; sv = 1.0 if up else -1.0
            S_ = C.SC if self.cap else C.S
            for side, xe, sx, Lx in (('l', x0, -1.0, Ll), ('r', x1, 1.0, Lr)):
                if side not in sides: continue
                Lx = L if Lx is None else Lx
                self.conge((xe, ys), (sx, 0.0), C.cg*0.86*Lx, (0.0, sv), C.cg*(0.55*Lx+0.18*S_))
        return bar_

    def dserif(self, ln, end, sides='lr', L=None, conge=True):
        """Empattement au bout d'une diagonale (bout coupé à l'horizontale sur un repère), raccordé à la diagonale par un
        congé qui suit son bord, biais compris (règle 39)."""
        C = self.C
        pts = (ln.corners[0], ln.corners[3]) if end == 0 else (ln.corners[1], ln.corners[2])
        other = ln.b if end == 0 else ln.a
        x0, x1 = sorted(q[0] for q in pts); y = pts[0][1]; up = y < other[1]
        L = (C.slc if self.cap else C.sl) if L is None else L
        t = C.stc if self.cap else C.st
        bar_ = S0.SGlyph.serif(self, x0, x1, y, sides, up, L, t)
        if conge:
            ys = y+t if up else y-t
            S_ = C.SC if self.cap else C.S
            for side, sx in (('l', -1.0), ('r', 1.0)):
                if side not in sides: continue
                # le bord de la diagonale de ce côté : celui des deux bords dont le coin est le plus à gauche / à droite
                edges = [(ln.rline, ln.corners[0] if end == 0 else ln.corners[1]), (ln.lline, ln.corners[3] if end == 0 else ln.corners[2])]
                (p_, d_), c_ = min(edges, key=lambda e_: sx*e_[1][0]) if False else max(edges, key=lambda e_: sx*e_[1][0])
                if abs(d_[1]) < 1e-6: continue
                xs = p_[0]+(ys-p_[1])*d_[0]/d_[1]               # le bord coupe le dessus de l'empattement en (xs, ys)
                u1 = d_ if (d_[1] > 0) == up else mul(d_, -1.0)
                ang = math.degrees(math.acos(max(-1.0, min(1.0, dot(u1, (sx, 0.0))))))
                k_ = min(1.0, ang/90.0)                          # un angle aigu prend un congé plus court
                self.conge((xs, ys), (sx, 0.0), C.cg*0.62*L*k_, u1, C.cg*(0.45*L+0.25*S_)*k_)
        return bar_

    def tete(self, x0, x1, y1, L=None):
        """TÊTE EN BIAIS d'un fût du bas de casse (bords x0..x1) : le haut est coupé dans l'angle de la plume, son coin
        droit sur le repère y1 ; la coupe se prolonge à gauche en un coin, dont le dessous rejoint le fût par un congé.
        Rend la ligne de coupe (point, direction) : le fût s'y arrête."""
        C = self.C; s = math.tan(math.radians(C.tt))
        L = 0.95*C.sl if L is None else L
        top = lambda x: y1-s*(x1-x)
        xt = x0-L; tt = 1.15*C.st
        Ptr, Ptl = (x1, y1), (xt, top(xt))
        P0 = (xt, top(xt)-tt)
        Cn = (x0, P0[1]+s*L)                                  # le dessous du coin, parallèle au dessus, coupe le bord du fût
        bh = 0.32*C.S+0.55*L
        P3 = (x0, Cn[1]-bh)
        u0 = unit(sub(P0, Cn)); kk = 0.56
        P1, P2 = add(P0, mul(sub(Cn, P0), kk)), add(P3, mul(sub(Cn, P3), kk))
        f = self.f; e = 2.0
        ct = _ct(f(Ptr), [('l', f(Ptl)), ('l', f(P0)), ('c', f(P1), f(P2), f(P3)), ('l', f((x0+e, P3[1]))),
                          ('l', f((x1-e, P3[1]))), ('l', f((x1-e, top(x1-e)-e))), ('l', f(Ptr))])
        self.curves.append(ct); self.parts.append(('curve', [ct], [])); self._orn(ct)
        return (f(Ptr), unit((1.0, s)))

    def vstem(self, x, y0, y1, w, foot='', head='', L=None):
        """Fût (bord gauche en x) et ses empattements : foot / head = '', 'l', 'r' ou 'lr'. Bas de casse, tête 'l' :
        la tête en biais (voir tete)."""
        if head == 'l' and self.case == 'lc':
            cut = self.tete(x, x+w, y1)
            st = self.seg((x+w/2, y0), (x+w/2, y1), w, 'h', cut)
        else:
            st = self.stem(x, y0, y1, w, at='l')
            if head: self.serif(x, x+w, y1, head, False, L)
        if foot: self.serif(x, x+w, y0, foot, True, L)
        return st


# ============================================================================ les lettres
VARIANTES = {
    'a': {'deux-etages': "l'épaule du n en petit, goutte au départ ; une petite panse appuyée au fût, empattement au pied",
          'un-etage': "la panse et le fût du d, arrêté à la hauteur d'x : empattement au pied, sans tête"},
    'g': {'deux-etages': "un œil et une boucle fermée à la plume biaise, une oreille en délié à goutte, un lien en délié tangent à la boucle",
          'simple': "la panse et le fût du q, qui descend sous la ligne en un crochet en délié, goutte au bout"},
    'y': {'queue-droite': "le délié file tout droit sous la ligne et finit en goutte",
          'queue-courbe': "le délié tourne à gauche sous la ligne : le crochet du j, sa goutte au bout"},
    '0': {'plein': "une panse à la plume biaise", 'barre': "la panse traversée par un délié oblique, caché dans l'anneau à ses deux bouts",
          'pointe': "la panse avec le point de la police au centre"},
    '7': {'simple': "une barre en délié et une diagonale", 'barre': "la diagonale porte une courte barre en délié à mi-hauteur"},
}

# Les chiffres elzéviriens, à la demande (CSS font-variant-numeric: oldstyle-nums ; « chiffres elzéviriens » dans un
# logiciel de mise en page) : build.py écrit la fonction onum. Les chiffres alignés restent ceux par défaut.
FONCTIONS = {"onum": [(c, c+".onum") for c in ("zero", "one", "two", "three", "four",
                                                "five", "six", "seven", "eight", "nine")]}

OUVERTURES = {'a': 'm', 'e': 'm', 's': 'm', 'g': 'm', 'S': 'm', 'G': 'm', 'three': 'm', 'five': 'm', 'six': 'm', 'nine': 'm'}




def angle_y(ov, y, lo, hi):
    """Angle de l'ovale, entre lo et hi, où il passe à la hauteur y (lecture exacte, par dichotomie)."""
    f = lambda a: ov_pt(ov, a)[0][1]-y; flo = f(lo)
    for _ in range(50):
        m = (lo+hi)/2
        if (f(m) > 0) == (flo > 0): lo = m
        else: hi = m
    return (lo+hi)/2


def build_glyphs(C):
    S, SC, H, HC = C.S, C.SC, C.H, C.HC
    X, CAP, ASC, DSC, ov, ovc = C.X, C.CAP, C.ASC, C.DSC, C.ov, C.ovc
    k, kc, p, sl, slc, br, dS = C.k, C.kc, C.p, C.sl, C.slc, C.br, C.dS
    G = C.glyph; cnt = C.cnt; th = C.th
    var = variantes.acces(C.P, VARIANTES, __name__)

    def Q(r=None, t=None, l=None, b=None, h=H):
        """Largeurs aux quatre cardinaux d'un trait de crochet (f, t, j, s) : délié partout sauf là où on demande un plein."""
        return {0: h if r is None else r, 90: h if t is None else t, 180: h if l is None else l, 270: h if b is None else b}

    def milieu(D, a):
        """Un point de l'AXE d'une ronde, à l'angle a du dehors : à mi-chemin du dehors et du dedans (dans l'encre)."""
        return mul(add(D.O(a), D.I(D.b_normale(a))), 0.5)

    # ======================================================================== BAS DE CASSE
    top, bot = X+ov, -ov                                       # bords des rondes, dépassement compris
    cy = X/2; ry = (top-bot)/2
    tops, bots = top-H/2, bot+H/2                              # axes des crochets en délié

    # --- o : la panse de référence. Dehors droit, dedans penché de l'angle de la plume.
    Wo = 370+0.62*S
    D_o = contre_forme((Wo/2, cy, Wo/2, ry, k), th, S, H)
    g = G('o', 0x6F, sb=('R', 'R'), ax=Wo/2); g.panse(D_o)

    # --- c e : la même ronde, ouverte à droite. Goutte en haut du c ; le bas finit fin, coupé d'équerre (vers 5 h,
    #     là où la plume est déliée) ; le e se ferme sur une barre en délié, haute : l'œil est petit, comme celui des garaldes.
    Wc = 0.87*Wo
    D_c = contre_forme((Wc/2, cy, Wc/2, ry, k), th, S, H)
    g = G('c', 0x63, sb=('R', 0.45), ax=Wc/2)
    st = g.ronde(D_c, 62.0, 326.0, hide='0')
    r_c = br; cb_ = g.ball(st, 0, 'R', r_c)
    C.apertures['bouche du c'] = (cb_[1]-r_c)-max(st.ends[1][0][1], st.ends[1][1][1])

    We = 0.89*Wo; ybar = 0.585*X+0.10*dS

    def e_shape(g, x0, name):
        ov_e = (x0+We/2, cy, We/2, ry, k); D_e = contre_forme(ov_e, th, S, H)
        a0 = angle_y(ov_e, ybar+H/2-1.0, 0.0, 60.0)               # le dehors passe sous le haut de la barre : bout caché
        st = g.ronde(D_e, a0, 336.0, hide='0')
        am = angle_y(ov_e, ybar, 0.0, 60.0); Om, Tm = ov_pt(ov_e, am)
        g.bar(x0+0.5*S, Om[0]+10, ybar, H, c1=(g.f(Om), unit(Tm)))
        C.apertures['bouche du '+name] = (ybar-H/2)-max(st.ends[1][0][1], st.ends[1][1][1])
        return x0+We/2
    g = G('e', 0x65, sb=('R', 0.6)); g.ax = e_shape(g, 0.0, 'e')
    g = G('oe', 0x153, sb=('R', 0.6))                         # œ : le plein droit du o est le plein gauche du e
    g.panse(D_o); e_shape(g, Wo-1.05*S, 'œ')

    # --- n h m : fût, tête en biais, et l'ARCHE. Elle naît dans le fût de gauche (bout caché), en délié ; son dedans,
    #     penché, arrive sur le bord du fût de droite : elle y entre avec la graisse du fût et file jusqu'à la ligne.
    c_n = cnt(234, 0.42); Wn = 2*S+c_n
    C.sb_n = 0.25*c_n+22-0.15*dS                              # blanc latéral d'un fût (mesuré au fût, pas à l'empattement)
    # les quatre unités d'approche (build.spacing) : capitales et chiffres un peu plus aérés que le bas de casse, mais
    # moins que la règle générale (1,32) — c'est une police de texte, ses capitales et ses chiffres vivent dans des mots
    C.sb = dict(lc_S=C.sb_n, lc_R=0.62*C.sb_n, uc_S=1.16*C.sb_n, uc_R=0.68*C.sb_n)
    ry_a = 0.44*X

    def arche(g, x_l, x_r, a_fin=0.0, Sr=None):
        # le dedans est décalé de dl vers la gauche : son bout gauche entre de 4 u dans le fût de gauche (bout caché)
        cxa, Rxa = 0.5*(x_l+x_r), 0.5*(x_r-x_l); cya = top-ry_a; dl = 0.5*((S if Sr is None else Sr)-0.9*S)+2.0
        D = contre_forme((cxa, cya, Rxa, ry_a, k), th, appuis=[(0.0, Rxa-(S if Sr is None else Sr)), (90.0, ry_a-1.05*H)],
                         ci=(cxa-dl, cya))
        a_s = 166.0; b_s = D.b_appui(180.0)
        if a_fin == 0.0:
            return g.ronde(D, a_s, 0.0, b_s, D.b_appui(0.0), 6, None, ('h', 0.0), hide='0'), D
        return g.ronde(D, a_s, a_fin, b_s, None, n=5, hide='0'), D

    for name, uni, yt in (('n', 0x6E, top), ('h', 0x68, ASC)):
        g = G(name, uni)
        g.vstem(0, 0, yt, S, 'lr', 'l'); arche(g, 0.10*S, Wn); g.serif(Wn-S, Wn, 0, 'lr')

    c_m = cnt(220, 0.40)
    g = G('m', 0x6D)
    g.vstem(0, 0, top, S, 'lr', 'l')
    for i in (1, 2):
        xe = i*(S+c_m)
        arche(g, xe-c_m-0.90*S, xe+S); g.serif(xe, xe+S, 0, 'lr')

    # r : l'épaule du n, plus courte, qui finit en goutte. Le bras s'allonge en gras : la goutte reste loin du fût.
    Wr = 0.10*S+2*(0.33*Wn+0.30*dS)
    g = G('r', 0x72, sb=('S', 0.25))
    g.vstem(0, 0, top, S, 'lr', 'l')
    st, _ = arche(g, 0.10*S, Wr, 46.0, Sr=0.9*S)
    cr_ = g.ball(st, 1, 'L', 1.0*br)
    C.apertures['bras du r'] = cr_[0]-1.0*br-S

    # u : l'arche retournée. Le fût de gauche descend dans la ronde (plein en bas à gauche), qui remonte en délié dans
    # le fût de droite (bout caché).
    Ry_u = ry_a; cy_u = bot+Ry_u; Rx_u = 0.5*(Wn-0.10*S)
    dl_u = 0.05*S+2.0                                   # le dedans entre de 4 u dans le fût de droite
    D_u = contre_forme((Rx_u, cy_u, Rx_u, Ry_u, k), th, appuis=[(180.0, Rx_u-S), (270.0, Ry_u-1.05*H)], ci=(Rx_u+dl_u, cy_u))
    g = G('u', 0x75)
    cut = g.tete(0.0, S, top)
    g.ronde(D_u, 180.0, 346.0, D_u.b_appui(180.0), D_u.b_appui(0.0), 6, cut, None, hide='1')
    g.vstem(Wn-S, 0, top, S, 'r', 'l')

    # --- b d p q : le fût et la PANSE (le dehors part du fût et y revient : ses deux bouts sont cachés dedans).
    c_b = cnt(246, 0.45); Wb = 2*S+c_b

    def panse_fut(g, x0, x1, yb, yt, cote, Sb=None, n=8):
        """La panse d'un fût (b d p q, et le bas du a) : son dehors va du bord extérieur du fût (x0 ou x1) à l'autre
        bout de la lettre ; son dedans, penché, touche le bord intérieur du fût 5 u en deçà (la contre-forme s'y appuie)
        et laisse au sommet le délié. C'est une ronde presque entière dont la part prise dans le fût est retirée : ses
        deux bouts sont cachés dans le fût. cote = 'g' : fût à gauche (b p) ; 'd' : fût à droite (d q a)."""
        Sb = S if Sb is None else Sb
        Rx, Ry = 0.5*(x1-x0), 0.5*(yt-yb); cxp, cyp = 0.5*(x0+x1), 0.5*(yt+yb); dl = 5.0
        if cote == 'g':
            D = contre_forme((cxp, cyp, Rx, Ry, k), th, appuis=[(0.0, Rx-Sb), (90.0, Ry-1.05*H)], ci=(cxp-dl, cyp))
            return g.ronde(D, 168.0, -168.0, n=n, hide='01'), D
        D = contre_forme((cxp, cyp, Rx, Ry, k), th, appuis=[(180.0, Rx-Sb), (90.0, Ry-1.05*H)], ci=(cxp+dl, cyp))
        return g.ronde(D, 12.0, 348.0, n=n, hide='01'), D

    def bowl_r(g): panse_fut(g, 0.0, Wb, bot, top, 'g')       # panse à droite du fût (b p)
    def bowl_l(g): panse_fut(g, 0.0, Wb, bot, top, 'd')       # panse à gauche du fût (d q)

    g = G('b', 0x62, sb=('S', 'R')); g.vstem(0, 0, ASC, S, '', 'l'); bowl_r(g)
    g = G('p', 0x70, sb=('S', 'R')); g.vstem(0, DSC, top, S, 'lr', 'l'); bowl_r(g)
    g = G('d', 0x64, sb=('R', 'S')); g.vstem(Wb-S, 0, ASC, S, 'r', 'l'); bowl_l(g)
    g = G('q', 0x71, sb=('R', 'S')); g.vstem(Wb-S, DSC, top, S, 'lr', ''); bowl_l(g)

    # --- g : DEUX ÉTAGES, comme les garaldes. Quatre traits horizontaux s'empilent entre la ligne des descendantes et
    #     la hauteur d'x, mais ce sont des déliés (H, 0,33 à 0,45 du plein) : le budget tient jusqu'au plus gras.
    #       1. l'ŒIL : une petite panse à la plume biaise, posée sur la hauteur d'x ;
    #       2. l'OREILLE : un délié né sur l'axe de l'œil, en haut à droite, qui finit en goutte ;
    #       3. la BOUCLE : une panse large et fermée sous la ligne, à la plume biaise ;
    #       4. le LIEN : un délié né sur l'axe de l'œil, en bas à gauche, qui descend et tourne à droite pour mourir
    #          dans le délié du haut de la boucle (ses deux bouts sont cachés).
    #     Budget (hauteur des blancs, du haut en bas) : œil, gorge, boucle ; chacun est une cote, pas un reste.
    ry_g = 0.25*X; cy_g = DSC+H/2+ry_g                        # le crochet du g simple sous la ligne
    if var('g') == 'simple':
        # "variantes": {"g": "simple"} : la panse du q ; le fût descend sous la ligne et finit par un crochet en délié,
        # goutte au bout (le crochet du j, en plus large).
        rx_g = (Wb-S/2-0.03*Wb-H/2)/2
        g = G('g', 0x67, sb=('R', 1.0))
        bowl_l(g)
        sk = g.sk().move(Wb-S/2, top, S).line(Wb-S/2, cy_g, S).arc(Wb-S/2-rx_g, cy_g, rx_g, ry_g, 0, -152, k, Q(r=S), p)
        st = g.stroke(sk, None, 'h', None, hide='1')
        g.ball(st, 1, 'L', br)
    else:
        Wg = 0.98*Wo
        y_eb = 0.30*X+0.10*dS                                      # bas de l'œil : la gorge reste ouverte en gras
        rx_e = 0.5*(0.64*Wg+0.80*dS); x_e = 0.13*Wg-0.30*dS    # l'œil s'élargit en gras : sa contre-forme reste ouverte
        ov_eye = (x_e+rx_e, 0.5*(top+y_eb), rx_e, 0.5*(top-y_eb), k)
        D_eye = contre_forme(ov_eye, th, 0.90*S, H)
        y_lt = 0.03*X-0.06*dS; y_lb = DSC-ov                       # haut et bas de la boucle
        ov_loop = (0.5*Wg, 0.5*(y_lt+y_lb), 0.5*Wg, 0.5*(y_lt-y_lb), k)
        D_loop = contre_forme(ov_loop, th, 0.92*S, H)
        g = G('g', 0x67, sb=('R', 0.6), ax=x_e+rx_e)
        g.panse(D_eye); g.panse(D_loop)
        # l'oreille : un délié qui part de l'axe de l'œil vers 1 h, culmine sur la hauteur d'x et finit en goutte
        P_or = milieu(D_eye, 52.0)
        rx_or = 20+0.50*S; r_or = 0.66*br
        st = g.stroke(g.sk().arc(P_or[0]+rx_or, P_or[1], rx_or, tops-P_or[1], 180, 36, k, Q(), p), hide='01')
        c_or = g.ball(st, 1, 'L', r_or)
        C.apertures['oreille du g'] = min(dist(c_or, D_eye.O(a_)) for a_ in range(0, 91, 3))-r_or
        # le lien : de l'axe de l'œil, sous lui, il descend vers la gauche et entre TANGENT dans le délié du haut de la
        # boucle, vers 10 h, là où elle tourne elle aussi vers la gauche : le lien et la boucle font un seul geste.
        # Retour d'usage : arrivé à 10 h dans la boucle, le lien faisait « une petite virgule vue nulle part ailleurs ».
        # Le lien des garaldes : il quitte l'œil en bas (7 h), descend vers la gauche, TOURNE d'un seul sens et entre à
        # plat dans le haut de la boucle, vers midi, en allant vers la droite — le haut de la boucle continue son geste.
        a_E = 100.0
        P_ln = milieu(D_eye, 238.0); E_ln = milieu(D_loop, a_E)
        _, dE = ov_pt(ov_loop, a_E); dE = (-dE[0], -dE[1])           # sens du geste : vers la droite, comme la boucle
        d0 = (math.cos(math.radians(236.0)), math.sin(math.radians(236.0))); Lc = dist(P_ln, E_ln)
        sk = g.sk().move(P_ln[0], P_ln[1], H).curve(add(P_ln, mul(d0, 0.55*Lc)), sub(E_ln, mul(dE, 0.75*Lc)), E_ln, 1.10*H)
        g.stroke(sk, hide='01')
        C.apertures['gorge du g'] = y_eb-y_lt

    # --- a : deux étages. En haut, l'épaule du n en petit : goutte au départ (délié), plein en entrant dans le fût ;
    #     en bas, une petite panse à gauche du fût, qui en part et y revient.
    if var('a') == 'un-etage':
        # "variantes": {"a": "un-etage"} : la panse et le fût du d, arrêté à la hauteur d'x ; empattement au pied, à
        # droite ; pas de tête (elle tomberait dans le délié de la panse), comme le q.
        g = G('a', 0x61, sb=('R', 'S'), ax=Wb/2)
        g.vstem(Wb-S, 0, top, S, 'r', ''); bowl_l(g)
    else:
        c_a = cnt(192, 0.42); Wa = 2*S+c_a
        Rx_h = 0.5*(Wa-0.16*Wa); cx_h = 0.16*Wa+Rx_h; ry_h = 0.31*X; cy_h = top-ry_h
        D_h = contre_forme((cx_h, cy_h, Rx_h, ry_h, k), th, appuis=[(0.0, Rx_h-S), (90.0, ry_h-1.05*H)])
        g = G('a', 0x61, sb=('R', 'S'))
        st = g.ronde(D_h, 152.0, 0.0, None, D_h.b_appui(0.0), 5, None, ('h', 0.0))
        r_a = 1.10*br; ca = g.ball(st, 0, 'L', r_a)    # le bout du a est plus plein : sa goutte un peu plus
        g.serif(Wa-S, Wa, 0, 'r', L=0.85*sl)
        ybt = 0.60*X-0.60*dS                                       # haut de la petite panse : descend un peu en gras
        panse_fut(g, 0.04*Wa, Wa, bot, ybt, 'd', 0.95*S)
        C.apertures['gorge du a'] = (ca[1]-r_a)-ybt

    # --- s : petite panse, épine, grande panse — un seul geste (axe), plein sur l'épine ; gouttes aux deux bouts.
    def s_shape(g, top_, bot_, Wtot, Ss, Hs, kk, a_end, tilt, flare=None, ball=None):
        Wm = 0.60*Ss
        fl = Hs if flare is None else flare
        rx_bt = (Wtot-Wm)/2; cxs = Wtot/2
        ct, rx_t, ry_t, cb, ry_bb = s_geometry(cxs, top_, bot_, rx_bt, kk, a_end, 0.93, 0.04, tilt)
        sk = (g.sk().arc(ct[0], ct[1], rx_t, ry_t, a_end, 270-tilt, kk, {0: fl, 90: Hs, 180: Wm, 270: Ss}, p)
              .arc(cb[0], cb[1], rx_bt, ry_bb, 90-tilt, a_end-180, kk, {90: Ss, 0: Wm, 270: Hs, 180: fl}, p))
        st = g.stroke(sk, hide='01' if ball else '')
        if ball: g.ball(st, 0, 'R', ball); g.ball(st, 1, 'L', ball)
        return cxs
    g = G('s', 0x73, sb=(0.55, 0.55)); g.ax = s_shape(g, tops, bots, 278+0.70*S, 0.98*S, H, k, 36.0, 22.0, ball=br)

    # --- f t j : fût + crochet d'un seul geste (plein dans le fût, délié dans le crochet, goutte au bout).
    rx_f = 70+0.30*S; ry_f = 0.20*X; cy_f = ASC+ov/2-H/2-ry_f
    r_f = br
    g = G('f', 0x66, sb=(0.45, 0.10))
    sk = g.sk().move(S/2, 0, S).line(S/2, cy_f, S).arc(S/2+rx_f, cy_f, rx_f, ry_f, 180, 36, k, Q(l=S), p)
    st = g.stroke(sk, None, 'h', None, hide='1')
    g.ball(st, 1, 'L', r_f)
    g.serif(0, S, 0, 'lr')
    g.bar(-0.75*sl, S/2+1.45*rx_f, X-H/2, H)

    y_t = X+0.6*(ASC-X); rx_t = 62+0.36*S; ry_t = 0.22*X
    g = G('t', 0x74, sb=(0.45, 0.35))
    sk = (g.sk().move(S/2, y_t, S).line(S/2, bots+ry_t, S).arc(S/2+rx_t, bots+ry_t, rx_t, ry_t, 180, 270, k, Q(l=S), p)
          .arc(S/2+rx_t, bots+ry_t, rx_t, ry_t, 270, 322, k, Q(), p))
    g.stroke(sk, None, (g.f((S, y_t)), unit((S, 0.42*(y_t-X)))), None)
    g.bar(-0.75*sl, S/2+1.55*rx_t, X-H/2, H)

    rd = 0.40*S+14; yd = X+0.70*(ASC-X)-rd                     # point du i : rond, un peu plus large que le fût
    for name, uni in (('i', 0x69), ('dotlessi', 0x131)):
        g = G(name, uni); g.vstem(0, 0, top, S, 'lr', 'l')
        if name == 'i': g.dot(S/2, yd, rd, KC); g.free = 'top'
    g = G('l', 0x6C); g.vstem(0, 0, ASC, S, 'lr', 'l')

    rx_j = 0.20*X+0.25*S; ry_j = 0.24*X; cy_j = DSC+H/2+ry_j
    g = G('j', 0x6A, sb=('S', 1.0), lref=-sl)
    cut = g.tete(0.0, S, top)
    sk = g.sk().move(S/2, top+40, S).line(S/2, cy_j, S).arc(S/2-rx_j, cy_j, rx_j, ry_j, 0, -146, k, Q(r=S), p)
    st = g.stroke(sk, None, cut, None, hide='1')
    g.ball(st, 1, 'L', br); g.dot(S/2, yd, rd, KC); g.free = 'top'

    # --- k : fût ; bras en délié jusqu'à la hauteur d'x ; jambe en plein, née sur le bras.
    def k_like(g, top_stem, y_top, Ss, Hs, c_k, L):
        g.vstem(0, 0, top_stem, Ss, 'lr', 'l' if top_stem > y_top or not g.cap else 'lr')
        a0, a1 = (Ss, 0.33*y_top), (Ss+0.84*c_k, y_top)
        arm = g.diag(a0, 'c', a1, 'c', Hs, cb=('v', Ss/2), hide='0')
        g.dserif(arm, 1, L=L)
        leg = g.diag((Ss+c_k+0.16*Ss, 0), 'r', lerp(a0, a1, 0.17), 'l', 0.97*Ss, ct=arm.cline, hide='1')
        g.dserif(leg, 0, L=L)
    g = G('k', 0x6B, sb=('S', 0.3)); k_like(g, ASC, X, S, H, cnt(250, -0.30), 0.8*sl)

    # --- v w y x z : diagonales. Trait qui DESCEND = plein ; trait qui MONTE = délié. Empattements en congé en haut.
    Sd = 0.97*S
    Wv = 308+1.05*S
    g = G('v', 0x76, sb=(0.3, 0.3))
    L_ = g.zigw([(0, X), (Wv/2+0.06*S, 0), (Wv, X)], [Sd, H])
    g.dserif(L_[0], 0, L=0.8*sl); g.dserif(L_[1], 1, L=0.8*sl)

    def w_points(g, Wt, Ht, thick, thin, xa):
        xm, xb, hh = 0.5*Wt, xa+0.5*Wt, 1.05*thin
        for _ in range(10):
            pts = [(0, Ht), (xa, 0), (xm, Ht), (xb, 0), (Wt, Ht)]
            geo, Fw = g.zig_solve(pts, [thick, thin, thick, thin])
            hh = thin*math.hypot((Wt-hh)-(xb+Fw[3]/2-hh), Ht)/Ht
            xm = 0.5*Wt+(Fw[2]-hh)/2; xb = xa+(Wt-hh)/2
        return [(0, Ht), (xa, 0), (xm, Ht), (xb, 0), (Wt, Ht)]

    Ww = 490+1.9*S
    g = G('w', 0x77, sb=(0.3, 0.3))
    L_ = g.zigw(w_points(g, Ww, X, Sd, H, 0.265*Ww+0.03*S), [Sd, H, Sd, H])
    g.dserif(L_[0], 0, L=0.8*sl); g.dserif(L_[3], 1, L=0.8*sl)

    Wy = Wv; xa = Wy/2+0.06*S
    Fy = Sd*1.1; yv = 0.2*X
    for _ in range(6):
        ang = math.atan2(X-yv, xa-Fy/2); Fy = Sd/math.sin(ang); yv = Fy*X/Wy
    g = G('y', 0x79, sb=(0.3, 0.3))
    xr0, xl0 = xa+Fy/2, xa-Fy/2
    dthin = unit((Wy-xr0, X-yv))
    if var('y') == 'queue-courbe':
        # "variantes": {"y": "queue-courbe"} : le délié descend sous la ligne puis tourne à gauche par le CROCHET DU J —
        # le même ovale, le même angle d'arrêt, la même goutte ; il en part là où la tangente a la pente du délié.
        a_q = angle_tangente(rx_j, ry_j, k, (-dthin[0], -dthin[1]))
        T_q = super_arc(0.0, cy_j, rx_j, ry_j, k, 0, a_q)[-1][3]
        axe_q = add((Wy, X), mul(left(dthin), H/2))
        x_axe = lambda y_: axe_q[0]+(y_-axe_q[1])*dthin[0]/dthin[1]
        sk = (g.sk().move(x_axe(X), X, H).line(x_axe(T_q[1]), T_q[1], H)
              .arc(x_axe(T_q[1])-T_q[0], cy_j, rx_j, ry_j, a_q, -146, k, Q(), p))
        st = g.stroke(sk, None, 'h', None, hide='1')
        g.ball(st, 1, 'L', br)
        thick = g.diag((xl0, yv), 'l', (0, X), 'l', Sd, cb=(g.f((xr0, yv)), dthin))
        # l'empattement du délié part de son bord, biais compris (règle 39) : on le pose sur un tronçon droit du délié,
        # un peu plus mince que lui et caché dedans, qui porte la coupe sur la hauteur d'x
        haut = g.seg((x_axe(0.55*X), 0.55*X), (x_axe(X), X), 0.97*H, 'perp', ('h', X), hide='0')
        g.dserif(thick, 1, L=0.8*sl); g.dserif(haut, 1, L=0.8*sl)
    else:
        r_y = br
        y_tail = DSC+r_y*(1-dthin[0])
        e0 = (xr0+(y_tail-yv)*dthin[0]/dthin[1], y_tail)
        thin = g.band(e0, (Wy, X), H, 'L', 'perp', ('h', X))
        thick = g.diag((xl0, yv), 'l', (0, X), 'l', Sd, cb=(g.f(e0), dthin))
        g.dserif(thick, 1, L=0.8*sl); g.dserif(thin, 1, L=0.8*sl)
        cyb = add(g.f(e0), mul(left(dthin), r_y))
        cc = oval_contour(cyb, r_y, KC); g.curves.append(cc); g.parts.append(('curve', [cc], []))

    Wx = 298+1.15*S
    g = G('x', 0x78, sb=(0.3, 0.3))
    a_ = g.diag((Wx, 0), 'r', (0.03*Wx, X), 'l', Sd); b_ = g.diag((0, 0), 'l', (0.96*Wx, X), 'r', H)
    for ln in (a_, b_): g.dserif(ln, 0, L=0.8*sl); g.dserif(ln, 1, L=0.8*sl)

    Wz = 286+0.95*S
    g = G('z', 0x7A, sb=(0.6, 0.6))
    g.bar(0, Wz, X-H/2, H); g.bar(0, 1.03*Wz, H/2, H)
    g.diag((0, 0), 'l', (Wz, X), 'r', 0.94*S)
    g.abeak(0, X, -1, 0.21*X, 'l'); g.abeak(1.03*Wz, 0, +1, 0.24*X, 'r')


    # ======================================================================== CAPITALES (proportions romaines : O, Q,
    # C, G, D, M larges ; E, F, L, S, B, P étroites)
    topc, botc = CAP+ovc, -ovc
    cyc = CAP/2; ryc = (topc-botc)/2
    ccap = lambda c0, kk=0.45: cnt(c0, kk, True)

    def QC(r=None, t=None, l=None, b=None): return Q(r, t, l, b, HC)

    WO = 596+0.55*SC
    D_O = contre_forme((WO/2, cyc, WO/2, ryc, kc), th, SC, HC)
    g = G('O', 0x4F, 'uc', ('R', 'R'), ax=WO/2); g.panse(D_O)
    g = G('Q', 0x51, 'uc', ('R', 'R'), ax=WO/2); g.panse(D_O)
    # la queue : un délié qui naît dans le bas de la panse et file à droite sous la ligne, en s'épaississant
    g.taper(milieu(D_O, 262.0), (0.90*WO, DSC/2), 0.80*HC, 0.60*SC, 'perp', ('h', DSC/2), hide='0')

    WC = 0.90*WO
    D_C = contre_forme((WC/2, cyc, WC/2, ryc, kc), th, SC, HC)
    g = G('C', 0x43, 'uc', ('R', 0.45), ax=WC/2)
    g.ronde(D_C, 48.0, 322.0)

    # G : le C, dont le bas entre dans un fût court, coiffé d'un empattement (la barbe des garaldes).
    WG = 0.94*WO
    ov_G = (WG/2, cyc, WG/2, ryc, kc); D_G = contre_forme(ov_G, th, SC, HC)
    g = G('G', 0x47, 'uc', ('R', 0.75), ax=WG/2)
    # Retour d'usage : « le G majuscule a une malformation bizarre » — le fût était posé à droite du bout de la panse et
    # descendait sous elle (un éperon qui flotte). Le fût naît du BOUT de la panse : son bord droit prolonge le dehors
    # de la courbe à cet endroit, son pied est caché dans la courbe ; rien ne dépasse dessous.
    a_G = 324.0; g.ronde(D_G, 48.0, a_G, hide='1')
    OG = D_G.O(a_G); IG = D_G.I(D_G.b_normale(a_G)); yG = 0.52*CAP-HC/2   # sous la barre du E
    wG = max(SC, OG[0]-IG[0]+2.0)                              # le fût couvre toute la coupe du bout de la panse
    yb_G = min(OG[1], IG[1])-1.0; xl_G = OG[0]-wG
    g.vstem(xl_G, yb_G, yG, wG, '', 'lr')
    # le coin gauche du pied du fût tombe dans la contre-forme (le dedans de la courbe descend vers la gauche) : on
    # remplit le coin entre le fût et la courbe, sinon un cran (la « malformation »)
    bG = D_G.b_normale(a_G)
    yin = min((D_G.I(bG-u) for u in range(0, 70)), key=lambda q: abs(q[0]-xl_G))[1]
    if yin < yb_G: g.poly([g.f((xl_G, yb_G+1.0)), g.f((xl_G, yin-1.0)), g.f(OG)])

    # H I : fûts, barre en délié.
    c_H = ccap(392); WH = c_H+2*SC
    g = G('H', 0x48, 'uc')
    g.vstem(0, 0, CAP, SC, 'lr', 'lr'); g.vstem(WH-SC, 0, CAP, SC, 'lr', 'lr'); g.bar(SC/2, WH-SC/2, 0.52*CAP, HC)
    g = G('I', 0x49, 'uc'); g.vstem(0, 0, CAP, SC, 'lr', 'lr')

    # E F L T Z : bras en délié, finis par un bec (un petit empattement vertical).
    WE = 330+0.62*SC; yE = 0.52*CAP
    for name, uni, arms in (('E', 0x45, 'tmb'), ('F', 0x46, 'tm'), ('L', 0x4C, 'b')):
        Wn_ = {'E': WE, 'F': 0.95*WE, 'L': 0.97*WE}[name]
        g = G(name, uni, 'uc', ('S', 0.55))
        g.vstem(0, 0, CAP, SC, 'l' if 'b' in arms else 'lr', 'l' if 't' in arms else 'lr')
        if 't' in arms: g.bar(SC/2, Wn_, CAP-HC/2, HC); g.abeak(Wn_, CAP, -1, 0.22*CAP, 'r')
        if 'm' in arms:
            xm = 0.80*Wn_
            g.bar(SC/2, xm, yE, HC); g.abeak(xm, yE-0.085*CAP, +1, 0.17*CAP, 'r')
        if 'b' in arms:
            xb = Wn_*(1.05 if name == 'E' else 1.02)
            g.bar(SC/2, xb, HC/2, HC); g.abeak(xb, 0, +1, 0.25*CAP, 'r')

    g = G('OE', 0x152, 'uc', ('R', 0.55))                     # Œ : le fût du E remplace le plein droit du O
    g.panse(D_O)
    xe = WO-SC; We_ = xe+0.80*WE
    g.stem(xe, 0, CAP, SC, at='l')
    g.bar(xe+SC/2, We_, CAP-HC/2, HC); g.abeak(We_, CAP, -1, 0.22*CAP, 'r')
    g.bar(xe+SC/2, xe+0.62*WE, yE, HC); g.abeak(xe+0.62*WE, yE-0.085*CAP, +1, 0.17*CAP, 'r')
    g.bar(xe+SC/2, 1.03*We_, HC/2, HC); g.abeak(1.03*We_, 0, +1, 0.25*CAP, 'r')

    WT = 470+0.62*SC
    g = G('T', 0x54, 'uc', (0.55, 0.55))
    g.vstem(WT/2-SC/2, 0, CAP, SC, 'lr', ''); g.bar(0, WT, CAP-HC/2, HC)
    g.abeak(0, CAP, -1, 0.22*CAP, 'l'); g.abeak(WT, CAP, -1, 0.22*CAP, 'r')

    WZ = 440+0.75*SC
    g = G('Z', 0x5A, 'uc', (0.6, 0.6))
    g.bar(0.03*WZ, WZ, CAP-HC/2, HC); g.bar(0, 1.03*WZ, HC/2, HC)
    g.diag((0, 0), 'l', (WZ, CAP), 'r', 0.96*SC)
    g.abeak(0.03*WZ, CAP, -1, 0.21*CAP, 'l'); g.abeak(1.03*WZ, 0, +1, 0.24*CAP, 'r')

    # D P R B : fût + panse. Le délié part du fût à l'horizontale, tourne en plein, revient en délié ; la panse est une
    # ronde à la plume biaise (dehors droit, dedans penché) entre deux déliés droits.
    def bowl(g, xa, xr, y1, y0, wr):
        Rx, Ry = xr-xa, 0.5*(y1-y0); cyb = 0.5*(y1+y0)
        D = contre_forme((xa, cyb, Rx, Ry, kc), th, appuis=[(0.0, Rx-wr), (90.0, Ry-HC)])
        return g.ronde(D, 90.0, -90.0, D.b_appui(90.0), D.b_appui(-90.0), 6, ('v', SC/2), ('v', SC/2), hide='01')

    c_D = ccap(430); WD = 2*SC+c_D
    g = G('D', 0x44, 'uc', ('S', 'R')); g.vstem(0, 0, CAP, SC, 'l', 'l'); bowl(g, SC+0.16*c_D, WD, CAP, 0, SC)

    c_P = ccap(318); WP = 2*SC+c_P; yP = 0.46*CAP
    g = G('P', 0x50, 'uc', ('S', 0.6)); g.vstem(0, 0, CAP, SC, 'lr', 'l'); bowl(g, SC+0.30*c_P, WP, CAP, yP, 0.96*SC)

    g = G('R', 0x52, 'uc', ('S', 0.3)); g.vstem(0, 0, CAP, SC, 'lr', 'l')
    xlR = SC+0.08*c_P
    bowl(g, SC+0.30*c_P, WP, CAP, yP, 0.96*SC)
    leg = g.diag((WP+0.34*SC, 0), 'r', (xlR, yP+HC/2), 'l', 0.94*SC, ct=('h', yP+HC/2), hide='1')
    g.dserif(leg, 0, L=0.8*slc)

    ymB = 0.53*CAP; c_B = ccap(318); WB = 2*SC+c_B
    g = G('B', 0x42, 'uc', ('S', 'R')); g.vstem(0, 0, CAP, SC, 'l', 'l')
    bowl(g, SC+0.30*c_B, 0.94*WB, CAP, ymB-HC/2, 0.92*SC); bowl(g, SC+0.30*c_B, WB, ymB+HC/2, 0, SC)

    # U J
    c_U = ccap(398); xrU = SC+c_U+HC/2; ry_U = 0.36*CAP; rx_U = (xrU-SC/2)/2
    g = G('U', 0x55, 'uc')
    sk = (g.sk().move(SC/2, CAP, SC).line(SC/2, botc+HC/2+ry_U, SC)
          .arc(SC/2+rx_U, botc+HC/2+ry_U, rx_U, ry_U, 180, 270, kc, QC(l=SC), p)
          .arc(SC/2+rx_U, botc+HC/2+ry_U, rx_U, ry_U, 270, 360, kc, QC(), p).line(xrU, CAP, HC))
    g.stroke(sk, None, 'h', 'h')
    g.serif(0, SC, CAP, 'lr', up=False); g.serif(xrU-HC/2, xrU+HC/2, CAP, 'lr', up=False)

    rx_J = 0.22*CAP+0.25*SC; ry_J = 0.24*CAP; yJ = 0.5*DSC
    g = G('J', 0x4A, 'uc', (0.6, 'S'))
    sk = (g.sk().move(0, CAP, SC).line(0, yJ+HC/2+ry_J, SC)
          .arc(-rx_J, yJ+HC/2+ry_J, rx_J, ry_J, 0, -150, kc, QC(r=SC), p))
    st = g.stroke(sk, None, 'h', None, hide='1')
    g.ball(st, 1, 'L', br); g.serif(-SC/2, SC/2, CAP, 'lr', up=False)

    g = G('K', 0x4B, 'uc', ('S', 0.3)); k_like(g, CAP, CAP, SC, HC, ccap(390, -0.20), 0.8*slc)

    # A V W M N X Y : diagonales. Descendant = plein, montant = délié.
    SD = 0.98*SC
    WA = 560+0.78*SC
    g = G('A', 0x41, 'uc', (0.3, 0.3))
    L_ = g.zigw([(0, 0), (WA/2-0.05*SC, CAP), (WA, 0)], [HC, SD])
    yb_ = 0.32*CAP
    g.bar(L_[0].xat(yb_, 'c'), L_[1].xat(yb_, 'c'), yb_, HC)
    g.dserif(L_[0], 0, L=0.8*slc); g.dserif(L_[1], 1, L=0.8*slc)

    g = G('V', 0x56, 'uc', (0.3, 0.3))
    L_ = g.zigw([(0, CAP), (WA/2+0.05*SC, 0), (WA, CAP)], [SD, HC])
    g.dserif(L_[0], 0, L=0.8*slc); g.dserif(L_[1], 1, L=0.8*slc)

    WW = 800+1.7*SC
    g = G('W', 0x57, 'uc', (0.3, 0.3))
    L_ = g.zigw(w_points(g, WW, CAP, SD, HC, 0.27*WW+0.03*SC), [SD, HC, SD, HC])
    g.dserif(L_[0], 0, L=0.8*slc); g.dserif(L_[3], 1, L=0.8*slc)

    # M : délié, plein, délié, plein ; jambes presque droites, pointe centrée entre les bords intérieurs (serif.py).
    WM = 650+0.95*SC; eM = 0.030*CAP
    g = G('M', 0x4D, 'uc', (0.45, 0.45))
    cM = math.hypot(eM, CAP)/CAP
    hL, sR = HC*cM, SC*cM
    xv, Dw = WM/2, 1.1*SD
    for _ in range(12):
        xv = (hL+WM-sR-Dw)/2
        Dw = SD*math.hypot(xv-eM, CAP)/CAP
    C.M_blancs = (xv-hL, (WM-sR)-(xv+Dw))
    lgL = g.diag((0, 0), 'l', (eM, CAP), 'l', HC)
    g.diag((xv, 0), 'l', (eM, CAP), 'l', SD)
    g.diag((xv+Dw, 0), 'r', (WM-eM-sR, CAP), 'l', HC)
    lgR = g.diag((WM, 0), 'r', (WM-eM, CAP), 'r', SC)
    g.dserif(lgL, 0, L=0.8*slc); g.dserif(lgR, 0, L=0.8*slc)
    g.dserif(lgL, 1, 'l', L=0.8*slc); g.dserif(lgR, 1, 'r', L=0.8*slc)

    WN = ccap(400)+2*SC
    g = G('N', 0x4E, 'uc')
    x1, x2 = SC, WN-SC
    for _ in range(8):
        geo, Fw = g.zig_solve([(0, 0), (x1, CAP), (x2, 0), (WN, CAP)], [HC, SD, HC])
        x1, x2 = Fw[1]/2, WN-Fw[2]/2
    L_ = g.zigw([(0, 0), (x1, CAP), (x2, 0), (WN, CAP)], [HC, SD, HC])
    g.serif(0, HC, 0, 'lr'); g.serif(0, HC, CAP, 'l', up=False); g.serif(WN-HC, WN, CAP, 'lr', up=False)

    WX = 480+1.15*SC
    g = G('X', 0x58, 'uc', (0.3, 0.3))
    a_ = g.diag((WX, 0), 'r', (0.03*WX, CAP), 'l', SD); b_ = g.diag((0, 0), 'l', (0.96*WX, CAP), 'r', HC)
    for ln in (a_, b_): g.dserif(ln, 0, L=0.8*slc); g.dserif(ln, 1, L=0.8*slc)

    WY = 520+0.8*SC; yj = 0.40*CAP; xsY = WY/2-SC/2+0.03*SC
    g = G('Y', 0x59, 'uc', (0.3, 0.3))
    A_ = (xsY, yj-0.10*CAP)
    cB, cT, _, _ = _diag_geom(g.f(A_), 'l', g.f((0, CAP)), 'l', SD)
    upper = Line(cB, cT, SD).side('e')
    ycorner = upper[0][1]+(xsY+SC-upper[0][0])*upper[1][1]/upper[1][0]
    armL = g.diag(A_, 'l', (0, CAP), 'l', SD, cb=(g.f(A_), unit(sub((xsY+SC, ycorner), A_))))
    g.seg((xsY+SC/2, 0), (xsY+SC/2, yj), SC, 'h', upper)
    armR = g.diag((xsY+SC, ycorner), 'r', (WY, CAP), 'r', HC, cb=armL.cline, hide='0')
    g.dserif(armL, 1, L=0.8*slc); g.dserif(armR, 1, L=0.8*slc); g.serif(xsY, xsY+SC, 0, 'lr')

    flC = 0.30*SC+1.2*HC
    g = G('S', 0x53, 'uc', (0.55, 0.55)); g.ax = s_shape(g, topc-HC/2, botc+HC/2, 338+0.95*SC, SC, HC, kc, 24.0, 22.0, flare=flC)


    # ======================================================================== CHIFFRES
    # Une seule recette pour deux jeux de chiffres : les chiffres ALIGNÉS (par défaut, à la hauteur des capitales) et
    # les chiffres ELZÉVIRIENS (fonction onum, à la demande) : 0 1 2 à la hauteur d'x, 6 8 montants, 3 4 5 7 9
    # descendants. Chaque chiffre est dessiné dans un CADRE (bas y0, hauteur Hf) avec le trait (SF, HF) : les
    # elzéviriens sont les mêmes dessins, dans un autre cadre, avec le trait du bas de casse (ce sont des chiffres de texte).
    y_dsc = -0.42*X                                            # le bas des elzéviriens descendants
    C.reperes = [y_dsc, y_dsc-ov]                              # repères en plus pour check.py (REPÈRE)
    c_0 = ccap(262)

    def chiffres(sfx, cadres, SF, HF, case, uni):
        """cadres = {chiffre: (y0, Hf, ovf)}. uni : codes Unicode (chiffres alignés) ou None (elzéviriens)."""
        def QF(r=None, t=None, l=None, b=None): return Q(r, t, l, b, HF)

        def cadre(n):
            y0, Hf, ovf = cadres[n]
            return y0, Hf, ovf, Hf+ovf, -ovf, Hf/2, (Hf+2*ovf)/2

        def fig(n, sb=(0.75, 0.75), ax=None, rot=None):
            y0 = cadres[n][0]
            g = G(n+sfx, uni[n] if uni else None, case, sb, ax)
            g.pre = (lambda q: (q[0], q[1]+y0)) if rot is None else (lambda q: (rot-q[0], cadres[n][1]-q[1]+y0))
            return g
        hh = lambda n, y: ('h', y+cadres[n][0])                 # une coupe à la hauteur y du cadre

        # 0 : une panse à la plume biaise, plus étroite que le O
        y0, Hf, ovf, tf, bf, cyf, ryf = cadre('zero')
        W0 = c_0+2*SF
        g = fig('zero', ('R', 'R'), W0/2)
        D0 = contre_forme((W0/2, cyf, W0/2, ryf, kc), th, SF, HF); g.panse(D0)
        if var('0') == 'barre':                                # un délié « / », d'un point de l'AXE de l'anneau à l'autre
            g.seg(milieu(D0, 236.0), milieu(D0, 56.0), 1.3*HF, hide='01')
        elif var('0') == 'pointe':
            g.dot(W0/2, cyf, 0.30*SF+18, KC)

        # 1 : fût sur un empattement ; drapeau en délié qui s'épaissit en entrant dans le fût
        y0, Hf, ovf, tf, bf, cyf, ryf = cadre('one')
        x1_ = 0.40*W0
        g = fig('one')
        g.vstem(x1_, 0, Hf, SF, 'lr', '')
        g.taper((x1_-0.30*W0, Hf-0.20*Hf-0.04*CAP), (x1_+SF/2, Hf-0.95*HF), 1.05*HF, 1.25*HF, 'perp', ('v', x1_+SF/2), hide='1')

        # 2 : goutte, tour en délié puis en plein, descente qui s'affine jusqu'à la base, base en délié + bec.
        y0, Hf, ovf, tf, bf, cyf, ryf = cadre('two'); tfs = tf-HF/2
        W2 = 340+0.75*SF; Sx = 0.95*SF
        rx2_ = (0.95*W2-Sx)/2; cx2 = 0.02*W2+Sx/2+rx2_; ry2_ = 0.27*Hf+0.03*CAP; cy2 = tfs-ry2_
        E = (-0.02*W2+1.2*HF, 0.0)
        a_t = tangent_angle(cx2, cy2, rx2_, ry2_, kc, E, -8.0, -85.0)
        g = fig('two')
        wq2 = QF(r=Sx, b=0.55*Sx)
        sk = g.sk().arc(cx2, cy2, rx2_, ry2_, 152, a_t, kc, wq2, p).line(E[0], E[1], 1.5*HF)
        st = g.stroke(sk, None, None, 'h', hide='0')
        g.ball(st, 0, 'L', br)
        west = (st.R[-1][1], unit(sub(st.R[-1][2], st.R[-1][1])))
        xb2 = 1.05*W2
        g.seg((E[0]-60, HF/2), (xb2, HF/2), HF, west, 'v')
        g.abeak(xb2, 0, +1, 0.20*Hf+0.03*CAP, 'r')

        # 3 : deux panses ouvertes à gauche qui reviennent vers une barre de taille (un délié) ; gouttes aux deux bouts.
        y0, Hf, ovf, tf, bf, cyf, ryf = cadre('three'); tfs, bfs = tf-HF/2, bf+HF/2
        W3 = 328+0.78*SF; yw = 0.52*Hf                       # la taille du 3 sur la barre du E (0,52 capitale) : alignées
        rxt = (0.90*W3-0.9*SF)/2; cxt = 0.04*W3+rxt+0.2*SF; ryt = (tfs-yw)/2
        rxb = (W3-SF)/2; cxb3 = SF/2+rxb; ryb = (yw-bfs)/2
        rq3 = 0.16*W3+0.35*SF; xj3 = cxt+rxt-rq3; rq3b = cxb3+rxb-xj3
        xs3 = 0.36*W3
        g = fig('three')
        sk = (g.sk().arc(cxt, tfs-ryt, rxt, ryt, 150, 0, kc, QF(r=0.9*SF), p)
              .arc(xj3, tfs-ryt, rq3, ryt, 0, -90, kc, QF(r=0.9*SF), p).line(xj3-0.5*(xj3-xs3), yw, HF))
        st = g.stroke(sk, hide='01'); g.ball(st, 0, 'L', br)
        sk = (g.sk().move(xs3, yw, HF).line(xj3, yw, HF).arc(xj3, bfs+ryb, rq3b, ryb, 90, 0, kc, QF(r=SF), p)
              .arc(cxb3, bfs+ryb, rxb, ryb, 0, -150, kc, QF(r=SF), p))
        st = g.stroke(sk, hide='1'); g.ball(st, 1, 'L', br)

        # 4 : diagonale et barre en délié, fût en plein dont le haut suit la diagonale ; empattement au pied.
        y0, Hf, ovf, tf, bf, cyf, ryf = cadre('four')
        W4 = 336+0.9*SF; xs4 = 0.62*W4; yb4 = 0.27*Hf
        g = fig('four')
        e0, e1 = (0.0, yb4-HF/2), (xs4+SF, Hf)
        d4 = g.band(e0, e1, 1.1*HF, 'R', hh('four', yb4-HF/2), ('v', xs4+SF))
        edge = (g.f(e0), unit(sub(g.f(e1), g.f(e0))))
        g.seg((xs4+SF/2, 0), (xs4+SF/2, Hf), SF, 'h', edge)
        g.seg((-40, yb4), (W4+0.10*SF, yb4), HF, edge, 'v')
        g.serif(xs4, xs4+SF, 0, 'lr', L=0.75*(slc if SF == SC else sl))

        # 5 : drapeau ; petit fût ; une panse OUVERTE à gauche, qui naît au pied du fût et part à plat (serif.py).
        y0, Hf, ovf, tf, bf, cyf, ryf = cadre('five'); bfs = bf+HF/2
        W5 = 326+0.85*SF
        xr5 = W5-SF/2; xl5 = 0.02*W5+HF/2; rx5 = (xr5-xl5)/2; cx5 = xl5+rx5
        cy5 = 0.315*Hf; ry5t = 0.625*Hf-HF/2-cy5; ry5b = cy5-bfs
        xs5 = 0.10*W5+HF/2
        a5 = tangent_slope(cx5, cy5, rx5, ry5t, kc, math.tan(math.radians(13.0)))
        P5 = super_arc(cx5, cy5, rx5, ry5t, kc, a5, 90)[0]
        t5 = unit(sub(P5[1], P5[0]))
        J5 = sub(P5[0], mul(t5, (P5[0][0]-xs5)/t5[0]))
        L5 = sub(J5, mul(t5, 2.2*HF+12))
        g = fig('five')
        sk = (g.sk().move(L5[0], L5[1], HF).line(P5[0][0], P5[0][1], HF).arc(cx5, cy5, rx5, ry5t, a5, 0, kc, QF(r=SF), p)
              .arc(cx5, cy5, rx5, ry5b, 0, -147, kc, QF(r=SF), p))
        st = g.stroke(sk, None, ('v', J5[0]-HF/2), None, hide='1')
        g.ball(st, 1, 'L', br)
        under = (st.R[0][1], unit(sub(st.R[0][2], st.R[0][1])))
        g.seg((J5[0], Hf), (J5[0], J5[1]), HF, 'h', under)
        g.bar(J5[0]-HF/2, 0.95*W5, Hf-HF/2, HF); g.abeak(0.95*W5, Hf, -1, 0.17*Hf+0.03*CAP, 'r')

        # 9 : panse en haut (plume biaise), le plein de droite descend et finit en crochet + goutte. 6 = 9 retourné.
        def nine(n, rot=None):
            y0, Hf, ovf, tf, bf, cyf, ryf = cadre(n); bfs = bf+HF/2
            W9 = c_0+2*SF+0.02*W0; ry9o = 0.33*Hf+0.5*ovf; cy9 = tf-ry9o
            ryh = 0.30*Hf; rxh = (W9-SF)/2
            g = fig(n, ('R', 'R'), rot=None if rot is None else W9)
            g.panse(contre_forme((W9/2, cy9, W9/2, ry9o, kc), th, SF, HF))
            sk = (g.sk().move(W9-SF/2, cy9, SF).line(W9-SF/2, bfs+ryh, SF)
                  .arc(W9-SF/2-rxh, bfs+ryh, rxh, ryh, 0, -148, kc, QF(r=SF), p))
            st = g.stroke(sk, None, 'h', None, hide='1')
            g.ball(st, 1, 'L', br)
        nine('nine'); nine('six', rot=True)

        # 7 : barre en délié + bec ; diagonale qui grossit en descendant.
        y0, Hf, ovf, tf, bf, cyf, ryf = cadre('seven')
        W7 = 346+0.7*SF
        g = fig('seven')
        dg = g.taper((0.36*W7, 0), (W7-0.9*HF, Hf), 0.95*SF, 1.3*HF, hh('seven', 0.0), hh('seven', Hf))
        g.seg((0, Hf-HF/2), (W7+40, Hf-HF/2), HF, 'v', dg.side('e'))
        g.abeak(0, Hf, -1, 0.19*Hf+0.03*CAP, 'l')
        if var('7') == 'barre':                                # une courte barre en délié, centrée sur la diagonale
            x7 = 0.36*W7+0.47*(0.64*W7-0.9*HF); l7 = 0.13*Hf+0.3*SF
            g.bar(x7-l7, x7+l7, 0.47*Hf, 1.5*HF)

        # 8 : deux panses à la plume biaise qui partagent leur délié à la taille.
        y0, Hf, ovf, tf, bf, cyf, ryf = cadre('eight')
        W8 = c_0+2*SF; yw8 = 0.54*Hf
        g = fig('eight', ('R', 'R'), W8/2)
        W8h = 0.90*W8
        g.panse(contre_forme((W8/2, 0.5*(tf+yw8-HF/2), W8h/2, 0.5*(tf-yw8+HF/2), kc), th, 0.92*SF, HF))
        g.panse(contre_forme((W8/2, 0.5*(yw8+HF/2+bf), W8/2, 0.5*(yw8+HF/2-bf), kc), th, SF, HF))

    NOMS = ('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')
    chiffres('', {n: (0.0, CAP, ovc) for n in NOMS}, SC, HC, 'fig', {n: 0x30+i for i, n in enumerate(NOMS)})
    Hd = X-y_dsc
    cad = {n: (0.0, X, ov) for n in ('zero', 'one', 'two')}
    cad.update({n: (0.0, CAP, ovc) for n in ('six', 'eight')})
    cad.update({n: (y_dsc, Hd, ov) for n in ('three', 'four', 'five', 'seven', 'nine')})
    chiffres('.onum', cad, 1.04*S, H, 'lc', None)

    # ======================================================================== PONCTUATION ET SIGNES
    # Hauteurs (skill font-forge-signs) : signes mathématiques un peu sous le milieu des chiffres (4.1 b, 0,44 cap) ;
    # - – — à une seule hauteur, juste au-dessus du milieu des minuscules (4.2 a, 0,53 x) ; deux-points standard (4.3 a) ;
    # point médian à la hauteur du trait d'union (4.4 a) ; parenthèses de l'ascendante aux deux tiers de la descendante ;
    # barre oblique qui descend (4.5 b) ; guillemets anglais en haut des capitales (4.6 a).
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
    yr = 0.5*(CAP+yq-0.98*dd)                                  # centre du demi-tour : le haut de ‘ et “ tombe sur la capitale
    g = pun('quoteleft', 0x2018, (0.6, 0.6)); comma(g, yq, half(rp, yr))
    stepq = dd+0.5*rp
    g = pun('quotedblright', 0x201D, (0.6, 0.6)); comma(g, yq)
    g.pre = lambda q: (q[0]+stepq, q[1]); comma(g, yq, g.pre)
    g = pun('quotedblleft', 0x201C, (0.6, 0.6)); r1 = half(rp, yr); comma(g, yq, r1)
    comma(g, yq, lambda q: (r1(q)[0]+stepq, r1(q)[1]))
    wq_ = 0.75*S+10
    g = pun('quotesingle', 0x27, (0.6, 0.6)); g.taper((wq_/2, CAP), (wq_/2, 0.62*CAP), wq_, 1.2*H, 'h', 'h')
    g = pun('quotedbl', 0x22, (0.6, 0.6))
    for i in (0, 1): g.taper((wq_/2+i*1.7*wq_, CAP), (wq_/2+i*1.7*wq_, 0.62*CAP), wq_, 1.2*H, 'h', 'h')

    g = pun('exclam', 0x21, (1.0, 1.0)); g.taper((rp, CAP), (rp, 0.30*CAP), 1.08*SC, 1.3*H, 'h', 'h'); g.dot(rp, rp-4, rp, KC)

    Wq = 290+0.7*S; rxq = (Wq-0.9*S)/2; ryq = 0.245*CAP; cxq = 0.9*S/2+rxq*0.98; cyq = topc-HC/2-ryq
    ry2q = 0.07*CAP; rx2q = 0.08*rxq+0.75*HC
    g = pun('question', 0x3F, (0.7, 0.7), ax=cxq-rx2q)
    sk = (g.sk().arc(cxq, cyq, rxq, ryq, 150, -90, k, QC(r=0.92*SC), p)
          .arc(cxq, cyq-ryq-ry2q, rx2q, ry2q, 90, 180, k, QC(), p).line(cxq-rx2q, 0.27*CAP, HC))
    st = g.stroke(sk, None, None, 'h', hide='0'); g.ball(st, 0, 'L', br)
    g.dot(cxq-rx2q, rp-4, rp, KC)

    th_ = 0.66*S+6                                             # le trait des signes, près du plein (règle 52)
    axe = 0.44*CAP                                             # l'axe des signes mathématiques
    yh = 0.53*X                                                # la hauteur des tirets
    g = pun('hyphen', 0x2D, (0.7, 0.7)); g.bar(0, 0.52*X, yh, th_)
    g = pun('endash', 0x2013, (0.5, 0.5)); g.bar(0, 500, yh, th_)
    g = pun('emdash', 0x2014, (0.3, 0.3)); g.bar(0, 920, yh, th_)

    g = pun('periodcentered', 0xB7); g.dot(rp, yh, rp, KC)
    rdg = 0.10*CAP+0.46*S; wdg = 0.64*S
    g = pun('degree', 0xB0, (0.6, 0.9)); g.ring(rdg+wdg/2, CAP-rdg-wdg/2, rdg, rdg, wdg, k)
    g = pun('slash', 0x2F, (0.3, 0.3)); g.diag((0, 0.40*DSC), 'l', (0.42*X+0.3*S, ASC), 'r', 0.70*S, ('h', 0.40*DSC), ('h', ASC))
    lp = 0.74*X; tp = th_
    g = pun('minus', 0x2212, (0.7, 0.7)); g.bar(0, lp, axe, tp)
    g = pun('plus', 0x2B, (0.7, 0.7)); g.bar(0, lp, axe, tp); g.stem(lp/2-tp/2, axe-lp/2, axe+lp/2, tp, at='l')
    g = pun('equal', 0x3D, (0.7, 0.7)); g.bar(0, lp, axe+0.13*X, tp); g.bar(0, lp, axe-0.13*X, tp)
    sx_ = 0.36*lp
    g = pun('multiply', 0xD7, (0.7, 0.7))
    g.seg((0, axe-sx_), (2*sx_, axe+sx_), tp); g.seg((0, axe+sx_), (2*sx_, axe-sx_), tp)
    # # : deux fûts penchés en plein, deux barres dans le trait du signe =, centrées sur le milieu du signe (de la ligne à la
    # capitale) : le # n'est pas un opérateur.
    pn_ = 0.15*CAP; en_ = 0.30*CAP+0.30*SC
    Wn_ = 0.26*CAP+pn_+en_+1.1*SC; xn_ = 0.5*(Wn_-pn_-en_)
    g = pun('numbersign', 0x23, (0.6, 0.6))
    for x_ in (xn_, xn_+en_): g.diag((x_, 0), 'c', (x_+pn_, CAP), 'c', SC, ('h', 0.0), ('h', CAP))
    for y_ in (0.5*CAP-0.5*en_, 0.5*CAP+0.5*en_): g.bar(0, Wn_, y_, tp)
    # % : deux petits zéros à la plume biaise et une barre oblique en délié dans le couloir entre eux.
    ryp_ = 0.275*CAP; rxp_ = 0.085*CAP+0.33*S+SC/2; lp_ = 2*rxp_
    dp_ = 0.26*CAP; Wp_ = 2*lp_+dp_-0.02*CAP
    g = pun('percent', 0x25, (0.6, 0.6))
    for cx_, cy_ in ((0.5*lp_, CAP+ovc-ryp_), (Wp_-0.5*lp_, -ovc+ryp_)):
        g.panse(contre_forme((cx_, cy_, rxp_, ryp_, kc), th, SC, HC))
    g.diag((0.5*(Wp_-dp_), 0), 'c', (0.5*(Wp_+dp_), CAP), 'c', 0.36*S+8, ('h', 0.0), ('h', CAP))
    # @ : un a à un étage dont le fût tourne sous la lettre et l'entoure d'un seul geste (serif.py).
    Wat = 0.87*CAP+2.45*S; hat, bat = 0.97*CAP, 0.55*DSC
    cya = 0.5*(hat+bat); Rya = 0.5*(hat-bat)-HC/2
    xla, xra = SC/2, Wat-SC/2
    r2x = 0.070*CAP+0.58*S; xsa = xra-2*r2x
    rya_ = 0.255*(hat-bat)-HC/2; rxa_ = 0.5*(xsa-1.5*SC-(0.19*CAP-0.35*S))
    g = pun('at', 0x40, (0.6, 0.6))
    g.stroke(g.sk().arc(xsa-rxa_, cya, rxa_, rya_, 0, 360, kc, QC(l=SC), p).close())
    g.stroke(g.sk().move(xsa, cya+rya_+HC/2-0.25*SC, SC).line(xsa, cya, SC)
             .arc(xsa+r2x, cya, r2x, 0.80*rya_, 180, 360, kc, QC(l=SC, r=SC), p)
             .arc(0.5*(xla+xra), cya, 0.5*(xra-xla), Rya, 0, 300, kc, QC(r=SC, l=SC), p), None, 'h', None)
    # & : un seul geste (signes.py) — la jambe en plein, la boucle et la panse, le bras qui finit net.
    He = topc-botc-HC
    rx_O = WO/2-SC/2
    rxb_e = 0.60*rx_O+0.10*SC; rxt_e = 0.40*rx_O+0.05*SC
    panse_e = (SC/2+rxb_e, botc+HC/2+0.270*He, rxb_e, 0.270*He)
    boucle_e = (SC/2+rxb_e+0.06*He, topc-HC/2-0.192*He, rxt_e, 0.192*He)
    pied_e = (SC/2+2.42*rxb_e+0.30*SC, 0.0)
    t1e, t2e, b1e = signes.esperluette(pied_e, boucle_e, panse_e, kc)
    pb_, tb_ = signes.sur_ovale(panse_e, kc, -32.0, 1); lb_ = 0.25*He+0.55*SC
    g = pun('ampersand', 0x26, (0.6, 0.5))
    g.stroke(g.sk().move(pied_e[0], pied_e[1], SC)
             .arc(*boucle_e, t1e, 90.0, kc, {180: 0.92*SC, 270: SC, 90: HC, 0: HC}, p)
             .arc(*boucle_e, 90.0, t2e, kc, {90: HC, 0: 1.5*HC, 270: 1.5*HC, 180: HC}, p)
             .arc(*panse_e, b1e, 328.0, kc, {90: 1.5*HC, 180: 0.94*SC, 270: HC, 0: 2.0*HC}, p)
             .line(pb_[0]+lb_*tb_[0], pb_[1]+lb_*tb_[1], flC), None, 'h', None)
    # € : un C étroit à la plume biaise et deux barres en délié
    WEu = 0.78*WC
    g = G('Euro', 0x20AC, 'fig', (0.5, 0.45))
    D_E = contre_forme((0.16*WEu+WEu/2, cyc, WEu/2, ryc, kc), th, SC, HC)
    g.ronde(D_E, 50.0, 320.0)
    for yy in (0.57*CAP, 0.43*CAP): g.bar(0, 0.16*WEu+0.62*WEu, yy, 1.25*HC)

    yp0, yp1 = 0.70*DSC+0.6*H, ASC-0.6*H
    cyp = (yp1+yp0)/2; ryp = (yp1-yp0)/2/math.sin(math.radians(64)); rxp = 0.20*X+0.5*S
    g = pun('parenleft', 0x28, (0.7, 0.4)); g.stroke(g.sk().arc(rxp+S*0.4, cyp, rxp, ryp, 116, 244, k, Q(l=0.8*S), p))
    g = pun('parenright', 0x29, (0.4, 0.7)); g.stroke(g.sk().arc(-S*0.4, cyp, rxp, ryp, 64, -64, k, Q(r=0.8*S), p))

    wg, wgf = 0.74*S, max(1.4*H, 0.28*S); hg = 0.50*X; dep = 0.26*X+0.2*S; ymg = 0.52*X; stepg = 0.26*X+0.75*wg
    vd = (0.0, 1.0)

    def chevron(g, xtip, xopen):
        # deux traits de plume coupés droit : « \\ » en plein, « / » en délié. La pointe est la coupe du plein ; le délié
        # y arrive par son coin, bord extérieur contre bord extérieur (sinon un cran à la pointe).
        d = 0.5*(wg-wgf)*math.hypot(dep, hg/2)/dep
        if xtip < xopen:
            g.seg((xopen, ymg+hg/2), (xtip, ymg+d), wgf, 'v', 'v'); g.seg((xtip, ymg), (xopen, ymg-hg/2), wg, 'v', 'v')
        else:
            g.seg((xopen, ymg+hg/2), (xtip, ymg), wg, 'v', 'v'); g.seg((xtip, ymg-d), (xopen, ymg-hg/2), wgf, 'v', 'v')
    g = pun('guillemotleft', 0xAB, (0.6, 0.6)); chevron(g, 0, dep); chevron(g, stepg, stepg+dep)
    g = pun('guillemotright', 0xBB, (0.6, 0.6)); chevron(g, dep, 0); chevron(g, stepg+dep, stepg)
    g = pun('space', [0x20, 0xA0], None); g.width = 210+0.25*S

    # ======================================================================== ACCENTS
    def marks(sfx, base_y, sc, ok):
        ha = 0.25*X*sc+0.15*S;   # plus long en gras : un coin, pas une pointe de flèche
        y0 = base_y+0.12*X; wt, wn = 0.75*(SC if sfx else S), 1.25*H   # règle 52 : un plein des lettres qu'il coiffe
        dxa = 0.62*ha
        g = G('acute'+sfx, 0xB4 if ok else None, 'mark'); g.taper((0, y0), (dxa, y0+ha), wn, wt)
        g = G('grave'+sfx, 0x60 if ok else None, 'mark'); g.taper((dxa, y0), (0, y0+ha), wn, wt)
        wc, wf = 0.76*(SC if sfx else S), max(1.4*H, 0.28*S); Wc_ = 0.40*X*sc+1.2*wc   # la plume : « / » en délié, « \\ » en plein
        g = G('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=Wc_/2)
        g.zigw([(0, y0), (Wc_/2, y0+0.9*ha), (Wc_, y0)], [wf, wc])
        rdi = 0.30*S+17; gap = 0.20*X*sc+0.5*rdi
        g = G('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=rdi+gap/2)
        g.dot(rdi, y0+rdi+0.03*X, rdi, KC); g.dot(rdi+gap+rdi, y0+rdi+0.03*X, rdi, KC)
        g.ax = rdi+(gap+rdi)/2
    marks('', X, 1.0, True); marks('.case', CAP, 0.86, False)
    g = G('cedilla', 0xB8, 'mark', ax=0.0)
    rxc, ryc_ = 0.11*X+0.2*S, 0.085*X
    g.seg((0, 6), (0, -0.05*X), H, 'h', 'h')
    g.stroke(g.sk().arc(-0.02*X, -0.05*X-ryc_+H/2, rxc, ryc_, 100, -125, k, Q(r=0.80*S), p))

    g = G('.notdef', None, 'uc'); g.stem(0, 0, CAP, 420, at='l')

    return C.glyphs
