"""pistes.py — ESQUISSES de directions (pas une police) : quelques lettres par piste, pour choisir avant de dessiner.

Deux écritures à interpréter en lettres latines, deux pistes chacune :
  c1  Pinceau     — les traits du pinceau (écriture régulière) : pression, pointe, pied du trait descendant
  c2  Imprimerie  — la logique des caractères d'imprimerie (Song / Ming) : horizontales fines à écaille, verticales pleines
  a1  Calame      — le roseau taillé tenu de biais : pleins à l'horizontale, coupes en biais, liaisons sur la ligne, points en losange
  a2  Koufique    — le koufique géométrique : angles droits, ligne de base continue, hampes hautes à biseau

    python3 mk_pistes.py     -> planches PNG + fragments SVG pour la page de choix
"""
import math
import glyphs as G0
from glyphs import F
from pen import Sk, Stroke, Line, unit, sub, add, mul, left, dot, cross, dist, oval_contour, KC, split, _contour, _rev, _tan


class Ctx(G0.Ctx):
    def __init__(self, P, w, slant=0.0):
        super().__init__(P, w, slant)
        self.S = self.w

    def glyph(self, name, uni=None, case='lc', sb=('S', 'S'), ax=None, lref=None):
        g = PGlyph(self, name, uni, case, sb, ax, lref)
        self.glyphs[name] = g
        return g


def rot(v, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (v[0]*c-v[1]*s, v[0]*s+v[1]*c)


class PGlyph(G0.Glyph):
    def cutd(self, p, deg):
        """Coupe passant par p, le long de la direction `deg` (degrés)."""
        return (self.f(p), (math.cos(math.radians(deg)), math.sin(math.radians(deg))))

    def path(self, nodes, c0=None, c1=None):
        """Geste libre : [(x, y, w), puis (x, y, w) = droite, ou ((c1), (c2), (x, y), w) = courbe]."""
        sk = self.sk(); x, y, w = nodes[0]; sk.move(x, y, w)
        for it in nodes[1:]:
            if len(it) == 3: sk.line(it[0], it[1], it[2])
            else: sk.curve(it[0], it[1], it[2], it[3])
        return self.stroke(sk, None, c0, c1)

    def flow(self, pts, c0=None, c1=None, lead=9.0):
        """Geste lisse : suite de nœuds (point, direction, largeur[, tension]) ; entre deux nœuds une courbe qui part
        et arrive dans les directions données. Quand un bout est coupé en biais (c0, c1), il commence par un tronçon
        droit qui déborde de part et d'autre du nœud : la coupe doit tomber tout entière sur du droit."""
        P = [[p, unit(d), w, (t[0] if t else 0.34)] for p, d, w, *t in pts]
        nodes = []
        p, u, w, _ = P[0]
        if c0 is not None:
            L0 = max(lead, 0.9*w); s = sub(p, mul(u, L0)); q = add(p, mul(u, L0))
            nodes.append((s[0], s[1], w)); nodes.append((q[0], q[1], w)); P[0][0] = q
        else: nodes.append((p[0], p[1], w))
        tail = None
        if c1 is not None:
            p, u, w, _ = P[-1]; L1 = max(lead, 0.9*w)
            tail = add(p, mul(u, L1)); P[-1][0] = sub(p, mul(u, L1))
        for (pa, ua, wa, ta), (pb, ub, wb, tb) in zip(P, P[1:]):
            L = dist(pa, pb)
            nodes.append((add(pa, mul(ua, ta*L)), sub(pb, mul(ub, tb*L)), pb, wb))
        if tail is not None: nodes.append((tail[0], tail[1], P[-1][2]))
        return self.path(nodes, c0, c1)

    def geste(self, p0, p1, ws, c0=None, c1=None, bow=0.0):
        """Trait de pinceau presque droit de p0 à p1 : largeurs [départ, milieu, arrivée] ; bow = cambrure (part de la
        longueur, + = vers la gauche du sens du tracé)."""
        d = sub(p1, p0); L = math.hypot(*d); u = unit(d); n = left(u)
        m = add(add(p0, mul(u, 0.5*L)), mul(n, bow*L))
        da = unit(add(u, mul(n, 2.0*bow))); db = unit(add(u, mul(n, -2.0*bow)))
        return self.flow([(p0, da, ws[0]), (m, u, ws[1]), (p1, db, ws[2])], c0, c1)

    def plume(self, pts, v, t, closed=False):
        """CALAME : un bec plat, tenu toujours sous le même angle. Les deux bords du trait sont le MÊME geste, décalé de
        +v et de −v (v = demi-bec) : plein quand le geste traverse le bec, délié quand il file le long du bec, et les
        bouts sont coupés tout seuls dans l'angle du bec. Un trait fin d'épaisseur t (l'épaisseur du bec) garde un
        minimum d'encre là où les deux bords se croisent. pts = nœuds (point, direction[, tension])."""
        sk = self.sk(); P = [(p, unit(d), (tt[0] if tt else 0.34)) for p, d, *tt in pts]
        sk.move(*P[0][0])
        seq = list(zip(P, P[1:]))+([(P[-1], P[0])] if closed else [])
        for (pa, ua, ta), (pb, ub, tb) in seq:
            L = dist(pa, pb)
            sk.curve(add(pa, mul(ua, ta*L)), sub(pb, mul(ub, tb*L)), pb)
        if closed: sk.close()
        return self.plume_sk(sk, v, t)

    def plume_sk(self, sk, v, t):
        """Le bec est un petit rectangle (largeur 2·|v|, épaisseur t) qui glisse le long du geste sans jamais tourner.
        La trace exacte : entre deux « retournements », le ruban est bordé par deux coins opposés du bec — toujours les
        mêmes ; à chaque retournement (le geste devient parallèle à un côté du bec) le coin qui borde change, et on pose
        l'empreinte entière du bec pour faire la jonction. Chaque tronçon est un contour à part, tous orientés dans le
        même sens — sinon deux encres superposées s'annuleraient."""
        u = mul(unit((-v[1], v[0])), t/2.0)
        sh = lambda s, d: (s[0],)+tuple(add(p, d) for p in s[1:])
        tan = lambda s: sub(s[2], s[1]) if s[0] == 'L' else _tan(s[1:], 0.5)

        def roots_of(P, axis):
            d = [mul(sub(P[i+1], P[i]), 3.0) for i in range(3)]                   # dérivée : quadratique de Bézier
            a, b, c = cross(d[0], axis), cross(d[1], axis), cross(d[2], axis)
            A2, B2, C2 = a-2*b+c, 2*(b-a), a
            if abs(A2) < 1e-9: return [-C2/B2] if abs(B2) > 1e-9 else []
            D = B2*B2-4*A2*C2
            return [(-B2+k*math.sqrt(D))/(2*A2) for k in (-1, 1)] if D > 0 else []

        pieces = []; stamps = []
        for s in sk.segs:
            cuts = sorted(r for r in (roots_of(s[1:], v)+roots_of(s[1:], u) if s[0] == 'C' else []) if 0.02 < r < 0.98)
            cur = s; t0 = 0.0
            for r in cuts:
                if r-t0 < 0.02: continue
                A_, B_ = split(cur[1:], (r-t0)/(1-t0))
                pieces.append(('C',)+tuple(A_)); cur = ('C',)+tuple(B_); t0 = r
            pieces.append(cur)
        corners = [add(v, u), sub(v, u), mul(add(v, u), -1.0), mul(sub(v, u), -1.0)]
        groups = []                                                              # tronçons consécutifs bordés par le même coin
        for s in pieces:
            n = left(unit(tan(s)))
            k = max(range(4), key=lambda i: dot(corners[i], n))
            if groups and groups[-1][0] == k: groups[-1][1].append(s)
            else: groups.append([k, [s]])
        if sk.closed and len(groups) > 1 and groups[0][0] == groups[-1][0]:
            groups[0][1] = groups[-1][1]+groups[0][1]; groups.pop()
        cs = []
        for k, segs in groups:
            cL = corners[k]
            A = [sh(s, mul(cL, -1.0)) for s in segs]; B = [sh(s, cL) for s in segs]   # aller par le bord droit, retour par le gauche
            cs.append(_contour(A+[_rev(s) for s in reversed(B)]))
            stamps.append(segs[0][1])
        if not sk.closed: stamps.append(pieces[-1][-1])
        for p in stamps:
            q = [add(add(p, v), u), add(sub(p, v), u), sub(sub(p, v), u), sub(add(p, v), u)]
            cs.append(_contour([('L', q[i], q[(i+1) % 4]) for i in range(4)]))
        self.curves += cs; self.parts.append(('curve', cs, []))
        return sk

    def goutte(self, tip, c, r):
        """Point en goutte : pointe en `tip`, ventre rond de rayon r centré en c."""
        self.path([(tip[0], tip[1], 3.0), (c[0], c[1], 1.92*r)])
        self.dot(c[0], c[1], r, KC)

    def losange(self, cx, cy, s, deg=45.0):
        """Point en losange : la marque que laisse le calame en avançant de sa propre largeur."""
        pts = [add((cx, cy), rot(v, deg)) for v in ((-s/2, -s/2), (s/2, -s/2), (s/2, s/2), (-s/2, s/2))]
        self.poly(pts)

    def ecaille(self, x1, ytop, ub, uh, th):
        """Écaille : le triangle posé au bout droit d'une horizontale d'imprimerie (la trace du pinceau qui appuie)."""
        self.poly([(x1-ub, ytop-th), (x1, ytop-th), (x1, ytop), (x1-0.30*ub, ytop+uh), (x1-ub, ytop)])


def build_glyphs(C):
    P = C.P; X, CAP, DSC = C.X, C.CAP, C.DSC
    G = C.glyph
    out = {}
    pinceau(C, G); imprimerie(C, G); calame(C, G); koufique(C, G)
    return C.glyphs


# =============================================================================== c1 — PINCEAU
def pinceau(C, G):
    X, CAP, DSC = C.X, C.CAP, C.DSC
    W = 1.06*C.S; r = math.tan(math.radians(6.0))             # les horizontales montent de 6° vers la droite

    def heng(g, x0, x1, y, k=1.0, cuts=True):
        p0, p1 = (x0, y), (x1, y+(x1-x0)*r)
        return g.geste(p0, p1, (0.90*W*k, 0.70*W*k, 1.0*W*k), g.cutd(p0, -58) if cuts else None,
                       g.cutd(p1, -50) if cuts else None)

    def shu(g, x, ytop, ybot, k=1.0, needle=False, lean=0.0):
        p0, p1 = (x, ytop), (x+lean, ybot)
        return g.geste(p0, p1, (1.0*W*k, 0.86*W*k, (0.05 if needle else 0.94)*W*k),
                       g.cutd((x-0.5*W*k, ytop), -36), None if needle else g.cutd((x+lean, ybot), 14))

    def pie(g, p0, p1, k=1.0, d0=(-0.20, -1.0), d1=None):
        """Trait descendant vers la gauche : appuyé au départ, il s'allège et finit en pointe."""
        return g.flow([(p0, d0, 0.92*W*k, 0.38), (p1, d1 or sub(p1, p0), 3.0, 0.30)])

    def na(g, p0, p1, k=1.0):
        """Trait descendant vers la droite : fin au départ, il gonfle jusqu'au pied puis file en pointe."""
        foot = (p1[0]-1.50*W*k, p1[1]+0.60*W*k); d = sub(foot, p0)
        return g.flow([(p0, (d[0]*0.9, d[1]), 0.22*W*k, 0.32), (foot, (d[0], d[1]*0.72), 1.20*W*k, 0.34),
                       (p1, (1.0, -0.10), 3.0, 0.42)])

    g = G('c1_A', None, 'uc'); Wd = 660
    pie(g, (0.50*Wd, CAP), (0.0, 4))
    na(g, (0.455*Wd, 0.86*CAP), (Wd, 6))
    p0, p1 = (0.178*Wd, 0.262*CAP), (0.72*Wd, 0.262*CAP+0.542*Wd*r)      # la barre naît dans la jambe gauche, coupée dans sa pente
    g.geste(p0, p1, (0.54*W, 0.42*W, 0.60*W), g.cutd(p0, 57), None)

    g = G('c1_E', None, 'uc'); Wd = 470
    shu(g, 0.52*W, CAP, 0)
    heng(g, 0.50*W, Wd, CAP-0.72*W, 0.80)
    heng(g, 0.50*W, 0.78*Wd, 0.485*CAP, 0.70)
    heng(g, 0.50*W, 1.04*Wd, 0.36*W, 0.86)

    g = G('c1_I', None, 'uc')
    shu(g, 0.6*W, CAP, 0)

    g = G('c1_S', None, 'uc'); Wd = 470
    g.flow([((0.87*Wd, 0.80*CAP), (-0.25, 1.0), 0.90*W), ((0.50*Wd, CAP-0.18*W), (-1, 0), 0.36*W),
            ((0.085*Wd, 0.745*CAP), (0, -1), 0.72*W), ((0.50*Wd, 0.515*CAP), (1.0, -0.45), 1.02*W),
            ((0.93*Wd, 0.255*CAP), (0, -1), 0.78*W), ((0.49*Wd, 0.20*W), (-1, 0), 0.40*W),
            ((0.04*Wd, 0.225*CAP), (-0.45, 1.0), 3.0)])

    g = G('c1_n', None, 'lc'); Wd = 500
    shu(g, 0.52*W, X, 0, 0.94)
    xr = Wd-0.50*W
    g.flow([((0.5*W, 0.60*X), (0.50, 1.0), 0.36*W), ((0.56*Wd, X-0.24*W), (1, 0.02), 0.50*W),
            ((xr, 0.60*X), (0, -1), 0.96*W, 0.42), ((xr, 0.0), (0, -1), 0.90*W)], c1=g.cutd((xr, 0.0), 14))

    g = G('c1_e', None, 'lc'); Wd = 480
    heng(g, 0.11*Wd, 0.81*Wd, 0.455*X, 0.52, cuts=False)
    y0 = 0.455*X+0.70*Wd*r-0.26*W                              # la panse part du dessous de la barre
    g.flow([((0.86*Wd, y0), (0, 1), 0.62*W), ((0.50*Wd, X-0.21*W), (-1, 0), 0.42*W),
            ((0.07*Wd, 0.50*X), (0, -1), 0.98*W), ((0.52*Wd, 0.30*W), (1, 0), 0.60*W),
            ((0.95*Wd, 0.23*X), (0.8, 1.0), 3.0)])

    g = G('c1_i', None, 'lc')
    shu(g, 0.6*W, X, 0, 0.94)
    g.goutte((0.66*W-0.52*W, X+0.27*X+0.64*W), (0.66*W, X+0.27*X), 0.50*W)      # goutte courte : sinon on lit un accent grave

    g = G('c1_g', None, 'lc'); Wd = 480; cx = 0.46*Wd
    g.flow([((0.85*Wd, 0.62*X), (0, 1), 0.60*W), ((cx, X-0.20*W), (-1, 0), 0.40*W),
            ((0.07*Wd, 0.53*X), (0, -1), 0.96*W), ((cx, 0.07*X+0.21*W), (1, 0), 0.42*W),
            ((0.85*Wd, 0.46*X), (0, 1), 0.50*W)])
    xs = Wd-0.52*W
    g.flow([((xs, X), (0, -1), 0.96*W), ((xs, 0.20*X), (0, -1), 0.84*W),
            ((xs-0.34*Wd, DSC+0.44*W), (-1, 0), 0.86*W, 0.5), ((0.02*Wd, DSC+1.25*W), (-0.6, 1.0), 3.0, 0.5)],
           c0=g.cutd((xs-0.48*W, X), -36))


# =============================================================================== c2 — IMPRIMERIE
def imprimerie(C, G):
    X, CAP, DSC = C.X, C.CAP, C.DSC
    S = 0.98*C.S; H = 0.17*C.S; Ht = 1.15*H
    ta = math.tan(math.radians(32.0)); drop = S*ta           # tête en biais d'une verticale : coin gauche plus haut
    ov = 8.0; k = 0.66

    def fut(g, xl, y0, y1, w=None, head=True):
        w = S if w is None else w
        return g.seg((xl+w/2, y0), (xl+w/2, y1), w, 'h', g.cutd((xl, y1), -32) if head else 'h')

    def barre(g, x0, x1, ytop, size=1.0, scale=True):
        g.bar(x0, x1, ytop-H/2, H, 'v', 'v')
        if scale: g.ecaille(x1, ytop, 0.86*S*size, (drop-H)*size, H)

    g = G('c2_A', None, 'uc'); Wd = 650; xa = 0.475*Wd
    g.flow([((xa+0.02*Wd, CAP), (-0.30, -1.0), 0.70*S, 0.34), ((0.235*Wd, 0.36*CAP), (-0.50, -1.0), 0.46*S, 0.34),
            ((0.0, 3), (-0.66, -1.0), 3.0, 0.34)])
    foot = (Wd-1.66*S, 0.59*S); p0 = (xa+0.004*Wd, 0.955*CAP); d = sub(foot, p0)
    g.flow([(p0, (d[0]*0.92, d[1]), 0.20*S, 0.32), (foot, (d[0], d[1]*0.70), 1.16*S, 0.34), ((Wd, 2.0), (1.0, -0.06), 3.0, 0.45)])
    g.bar(0.175*Wd, 0.76*Wd, 0.265*CAP, H)

    g = G('c2_E', None, 'uc'); Wd = 440
    fut(g, 0, 0, CAP)
    barre(g, S*0.5, Wd, CAP-drop+H)
    barre(g, S*0.5, 0.80*Wd, 0.53*CAP, 0.80)
    barre(g, S*0.5, 1.04*Wd, H)

    g = G('c2_I', None, 'uc')
    fut(g, 0, 0, CAP)

    g = G('c2_S', None, 'uc'); Wd = 450
    g.flow([((0.885*Wd, 0.765*CAP), (0, 1), 0.52*S), ((0.50*Wd, CAP+ov-Ht/2), (-1, 0), Ht),
            ((0.105*Wd, 0.75*CAP), (0, -1), 0.80*S), ((0.50*Wd, 0.515*CAP), (1.0, -0.44), 1.0*S),
            ((0.90*Wd, 0.255*CAP), (0, -1), 0.84*S), ((0.50*Wd, -ov+Ht/2), (-1, 0), Ht),
            ((0.06*Wd, 0.225*CAP), (0, 1), 0.52*S)],
           c0=g.cutd((0.885*Wd, 0.765*CAP), -32), c1=g.cutd((0.06*Wd, 0.225*CAP), -32))

    g = G('c2_n', None, 'lc'); Wd = 510
    fut(g, 0, 0, X)
    xr = Wd-S/2; cx = (S/2+xr)/2; rx = (xr-S/2)/2; yt = X+ov-Ht/2; ry = 0.37*X; cy = yt-ry
    sk = g.sk().arc(cx, cy, rx, ry, 180, 0, k, wq={0: S, 90: Ht, 180: H, 270: H}, oval=False)
    sk.line(xr, 0, S)
    g.stroke(sk, None, None, 'h')

    g = G('c2_e', None, 'lc'); Wd = 470
    cx, cy = Wd/2, X/2; rx = cx-S/2; ry = (X+ov-Ht/2)-cy; yb = cy+0.045*X
    a0 = math.degrees(math.asin((yb-H/2-cy)/ry))
    sk = g.sk().arc(cx, cy, rx, ry, a0, 322, k, wq={0: 0.74*S, 90: Ht, 180: S, 270: Ht}, oval=False, w1=3.0)
    g.stroke(sk)
    g.bar(S*0.5, cx+rx*math.cos(math.radians(a0))-0.05*S, yb, H)

    g = G('c2_i', None, 'lc')
    fut(g, 0, 0, X)
    g.goutte((0.54*S-0.50*S, X+0.27*X+0.62*S), (0.54*S, X+0.27*X), 0.47*S)

    g = G('c2_g', None, 'lc'); Wd = 480
    rx = (Wd-0.42*S)/2-S/2; cx = S/2+rx; cy = X/2; ry = (X+ov-Ht/2)-cy
    g.stroke(g.sk().arc(cx, cy, rx, ry, 0, 360, k, wq={0: S, 90: Ht, 180: S, 270: Ht}).close())
    xr = cx+rx; ryt = 0.50*abs(DSC); rxt = 0.40*Wd; cyt = DSC+ov+Ht/2+ryt-ov
    sk = g.sk(); sk.move(xr, X+ov, S); sk.line(xr, cyt, S)
    sk.arc(xr-rxt, cyt, rxt, ryt, 0, -150, k, wq={0: S, 270: Ht, 180: 0.55*S, 90: Ht}, oval=False, w1=0.52*S)
    g.stroke(sk, None, g.cutd((xr-S/2, X+ov), -32), None)


# =============================================================================== a1 — CALAME
def calame(C, G):
    X, CAP, DSC = C.X, C.CAP, C.DSC
    S = 1.16*C.S; TH = 58.0; t = 0.15*S                       # largeur du bec, angle du bec, épaisseur du bec
    v = (0.5*S*math.cos(math.radians(TH)), 0.5*S*math.sin(math.radians(TH)))
    hz = S*math.sin(math.radians(TH)); vt = S*math.cos(math.radians(TH))   # épaisseur d'une horizontale, d'une verticale
    ASC = CAP+20; yb = 0.5*hz                                  # yb : axe d'un trait couché sur la ligne de base

    def pl(g, pts, closed=False): return g.plume(pts, v, t, closed)

    def rond(g, cx, cy, rx, ry, k=0.60):
        return g.plume_sk(g.sk().arc(cx, cy, rx, ry, 0, 360, k).close(), v, t)

    def hampe(g, x, ytop, queue=1.0):
        """Fût : il descend presque droit, puis se couche sur la ligne de base et file vers la lettre suivante."""
        pts = [((x+0.02*ytop, ytop), (-0.02, -1.0)), ((x, 0.36*X), (0, -1.0))]
        if queue:
            pts += [((x+0.62*hz, yb), (1.0, -0.05), 0.5), ((x+0.62*hz+queue*0.95*S, yb+0.035*X), (1.0, 0.16))]
        else:
            pts += [((x, yb), (0, -1.0))]
        return pl(g, pts)

    g = G('a1_O', None, 'uc'); Wd = 620
    rond(g, Wd/2, CAP/2, Wd/2-0.5*vt, CAP/2-0.5*hz+6)

    g = G('a1_A', None, 'uc'); Wd = 600; xa = 0.47*Wd
    pl(g, [((0.02*Wd, yb), (0.50, 1.0)), ((xa, CAP-yb), (0.44, 1.0))])
    pl(g, [((xa, CAP-yb), (0.36, -1.0)), ((0.80*Wd, 0.30*CAP), (0.40, -1.0)),
           ((Wd, yb), (1.0, -0.08), 0.5), ((Wd+1.0*S, yb+0.035*X), (1.0, 0.16))])
    pl(g, [((0.158*Wd, 0.29*CAP), (1, 0)), ((0.78*Wd, 0.29*CAP), (1, 0))])

    g = G('a1_S', None, 'uc'); Wd = 480
    pl(g, [((0.90*Wd, 0.80*CAP), (-0.6, 1.0)), ((0.50*Wd, CAP-yb), (-1, 0)), ((0.10*Wd, 0.745*CAP), (0, -1)),
           ((0.50*Wd, 0.515*CAP), (1, -0.42)), ((0.90*Wd, 0.26*CAP), (0, -1)), ((0.48*Wd, yb), (-1, 0)),
           ((0.05*Wd, 0.19*CAP), (-0.6, 1.0))])

    g = G('a1_I', None, 'uc'); Wd = 300
    pl(g, [((0.5*Wd+0.015*CAP, CAP-yb), (-0.03, -1.0)), ((0.5*Wd-0.015*CAP, yb), (-0.03, -1.0))])
    pl(g, [((0.06*Wd, CAP-yb-0.02*CAP), (1, 0.10)), ((0.94*Wd, CAP-yb+0.01*CAP), (1, 0.0))])
    pl(g, [((0.0, yb), (1, 0.0)), ((0.94*Wd, yb+0.03*CAP), (1, 0.14))])

    g = G('a1_j', None, 'lc'); xs = 0.86*X; R = 0.40*X
    pl(g, [((xs+0.02*X, X-yb), (-0.02, -1.0)), ((xs, 0.0), (0, -1.0)), ((xs-R, DSC+yb), (-1, 0), 0.5),
           ((xs-2*R-0.02*X, DSC+0.50*abs(DSC)), (-0.20, 1.0), 0.5)])
    g.losange(xs+0.03*X, X+0.34*X, 0.80*S, TH)

    g = G('a1_a', None, 'lc'); Wd = 500; xs = Wd-0.5*vt
    rond(g, 0.5*(xs+0.5*vt), 0.5*X, 0.5*(xs+0.5*vt)-0.5*vt, 0.5*X-0.5*hz+5)
    hampe(g, xs, X-yb)

    g = G('a1_r', None, 'lc'); xs = 0.5*vt
    hampe(g, xs, X-yb, queue=0)
    pl(g, [((xs, 0.52*X), (0.5, 1.0)), ((xs+0.50*X, X-yb), (1.0, 0.04), 0.5), ((xs+0.76*X, X-yb-0.07*X), (1.0, -0.5))])

    g = G('a1_d', None, 'lc'); Wd = 500; xs = Wd-0.5*vt
    rond(g, 0.5*(xs+0.5*vt), 0.5*X, 0.5*(xs+0.5*vt)-0.5*vt, 0.5*X-0.5*hz+5)
    hampe(g, xs, ASC-yb)

    g = G('a1_i', None, 'lc'); xs = 0.5*vt
    hampe(g, xs, X-yb)
    g.losange(xs+0.03*X, X+0.34*X, 0.80*S, TH)

    g = G('a1_n', None, 'lc'); Wd = 480; xs = 0.5*vt; xr = Wd-0.5*vt
    hampe(g, xs, X-yb, queue=0)
    pl(g, [((xs, 0.50*X), (0.5, 1.0)), ((0.5*(xs+xr)+0.05*Wd, X-yb), (1, 0), 0.45), ((xr, 0.56*X), (0, -1), 0.45),
           ((xr, 0.36*X), (0, -1)), ((xr+0.62*hz, yb), (1.0, -0.05), 0.5), ((xr+0.62*hz+0.95*S, yb+0.035*X), (1.0, 0.16))])


# =============================================================================== a2 — KOUFIQUE
def koufique(C, G):
    X, CAP, DSC = C.X, C.CAP, C.DSC
    S = 0.98*C.S; V = 0.92*S                                  # horizontales pleines, verticales à peine moins
    Xk = 0.80*X; ASC = CAP+10; ext = 0.34*S                   # corps bas, hampes hautes, ligne de base qui déborde

    def base(g, x0, x1): return g.bar(x0-ext, x1+ext, S/2, S, 'v', 'v')

    def fut(g, xl, y0, y1, bevel=True):
        return g.seg((xl+V/2, y0), (xl+V/2, y1), V, 'h', g.cutd((xl, y1-0.62*V), 32) if bevel else 'h')

    g = G('a2_O', None, 'uc'); Wd = 520
    fut(g, 0, 0, CAP, False); fut(g, Wd-V, 0, CAP, False)
    g.bar(0, Wd, CAP-S/2, S); g.bar(0, Wd, S/2, S)

    g = G('a2_A', None, 'uc'); Wd = 520; yt = CAP-0.62*V              # le toit s'arrête au pied du biseau
    fut(g, 0, 0, yt, False); fut(g, Wd-V, 0, CAP, True)
    g.bar(0, Wd-V/2, yt-S/2, S)
    g.bar(0, Wd, 0.36*CAP, S)

    g = G('a2_S', None, 'uc'); Wd = 480; ym = 0.5*CAP
    g.bar(0, Wd, CAP-S/2, S); g.bar(0, Wd, ym, S); g.bar(0, Wd, S/2, S)
    g.seg((V/2, ym), (V/2, CAP), V, 'h', 'h'); g.seg((Wd-V/2, 0), (Wd-V/2, ym), V, 'h', 'h')

    g = G('a2_I', None, 'uc')
    fut(g, 0, 0, CAP, True)

    g = G('a2_j', None, 'lc'); Wd = 300
    fut(g, Wd-V, DSC+0, Xk, True)
    g.bar(0, Wd, DSC+S/2, S)
    g.seg((V/2, DSC), (V/2, DSC+1.9*S), V, 'h', 'h')
    g.losange(Wd-V/2, Xk+0.52*X, 0.82*S)

    g = G('a2_a', None, 'lc'); Wd = 430; ym = 0.5*Xk                 # a à deux étages : trois barres, deux blancs égaux
    base(g, 0, Wd)
    fut(g, Wd-V, 0, Xk, False); fut(g, 0, 0, ym+S/2, False)
    g.bar(0, Wd, Xk-S/2, S); g.bar(0, Wd, ym, S)

    g = G('a2_r', None, 'lc'); Wd = 330
    base(g, 0, 0.62*Wd)
    fut(g, 0, 0, Xk, False)
    g.bar(0, Wd, Xk-S/2, S)

    g = G('a2_d', None, 'lc'); Wd = 430
    base(g, 0, Wd)
    fut(g, 0, 0, Xk, False); fut(g, Wd-V, 0, ASC, True)
    g.bar(0, Wd, Xk-S/2, S)

    g = G('a2_i', None, 'lc'); Wd = V
    base(g, 0, Wd)
    fut(g, 0, 0, Xk, True)
    g.losange(V/2, Xk+0.52*X, 0.82*S)

    g = G('a2_n', None, 'lc'); Wd = 430; yt = Xk-0.62*V
    base(g, 0, V); g.bar(Wd-V, Wd+ext, S/2, S, 'v', 'v')
    fut(g, 0, 0, Xk, True); fut(g, Wd-V, 0, yt, False)
    g.bar(0, Wd, yt-S/2, S)
