"""pen.py — le moteur de TRAITS.

Principe (celui d'un dessinateur de polices variables) :
  * une lettre = une liste de TRAITS ; un trait = un SQUELETTE (ligne de construction) épaissi par une
    PLUME d'épaisseur constante (ou variable le long du tracé, pour plus tard) ;
  * on ne fusionne JAMAIS des courbes entre elles : les traits se chevauchent (comme dans Glyphs).
    La structure de points ne dépend que du squelette -> elle est identique à toutes les graisses et
    à toutes les pentes : l'interpolation est exacte, il n'y a rien à « rendre compatible » après coup ;
  * les traits DROITS d'une même lettre sont soudés en un seul polygone (fonction weld) : la topologie de
    la soudure est apprise UNE fois, puis rejouée à l'identique sur chaque master ;
  * la PENTE s'applique au squelette, AVANT d'épaissir : les traits gardent leur épaisseur, les
    horizontales restent horizontales, les coupes sur la ligne de base restent sur la ligne de base.

Vocabulaire : espace « droit » = coordonnées de dessin ; espace « final » = après la pente.
Contour : (point de départ, [('l', p) | ('c', c1, c2, p), ...]) fermé, sens anti-horaire = encre.
"""
import math

KC = 0.5523          # tension d'un vrai cercle


# ----------------------------------------------------------------------------- vecteurs
def add(a, b): return (a[0]+b[0], a[1]+b[1])
def sub(a, b): return (a[0]-b[0], a[1]-b[1])
def mul(a, k): return (a[0]*k, a[1]*k)
def cross(a, b): return a[0]*b[1]-a[1]*b[0]
def dot(a, b): return a[0]*b[0]+a[1]*b[1]
def norm(a): return math.hypot(a[0], a[1])
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def left(a): return (-a[1], a[0])


def unit(a):
    n = norm(a)
    return (a[0]/n, a[1]/n) if n > 1e-12 else (0.0, 0.0)


def line_x(p, d, q, e):
    """Intersection des droites (p + s·d) et (q + t·e). None si parallèles."""
    den = cross(d, e)
    if abs(den) < 1e-9: return None
    s = cross(sub(q, p), e)/den
    return (p[0]+d[0]*s, p[1]+d[1]*s)


class F(tuple):
    """Point déjà exprimé dans l'espace final (après pente)."""
    __slots__ = ()


# ----------------------------------------------------------------------------- cubiques
def bez(P, t):
    u = 1-t
    return (u**3*P[0][0]+3*u*u*t*P[1][0]+3*u*t*t*P[2][0]+t**3*P[3][0],
            u**3*P[0][1]+3*u*u*t*P[1][1]+3*u*t*t*P[2][1]+t**3*P[3][1])


def dbez(P, t):
    u = 1-t
    return (3*u*u*(P[1][0]-P[0][0])+6*u*t*(P[2][0]-P[1][0])+3*t*t*(P[3][0]-P[2][0]),
            3*u*u*(P[1][1]-P[0][1])+6*u*t*(P[2][1]-P[1][1])+3*t*t*(P[3][1]-P[2][1]))


def split(P, t):
    L = lambda a, b: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
    a, b, c = L(P[0], P[1]), L(P[1], P[2]), L(P[2], P[3]); d, e = L(a, b), L(b, c); f = L(d, e)
    return (P[0], a, d, f), (f, e, c, P[3])


def _quadrant(cx, cy, rx, ry, k, q):
    """Quart de super-ellipse n° q (sens trigo, de 90q° à 90(q+1)°). k = tension (0.5523 cercle -> 0.7 carré-rond)."""
    E = lambda j: (rx*round(math.cos(math.radians(90*j))), ry*round(math.sin(math.radians(90*j))))
    e0, e1 = E(q), E(q+1)
    return ((cx+e0[0], cy+e0[1]), (cx+e0[0]+k*e1[0], cy+e0[1]+k*e1[1]),
            (cx+e1[0]+k*e0[0], cy+e1[1]+k*e0[1]), (cx+e1[0], cy+e1[1]))


def super_arc(cx, cy, rx, ry, k, a0, a1):
    """Arc de super-ellipse de a0 à a1 (degrés, sens quelconque) : liste de cubiques (espace droit).
    L'angle est « paramétrique » : direction (rx·cos a, ry·sin a) depuis le centre."""
    lo, hi = (a0, a1) if a1 >= a0 else (a1, a0)
    out = []
    q = math.floor(lo/90+1e-12)
    while q*90 < hi-1e-9:
        s, e = max(lo, q*90), min(hi, (q+1)*90)
        if e-s > 1e-9:
            P = _quadrant(cx, cy, rx, ry, k, q)
            c0, s0 = math.cos(math.radians(90*q)), math.sin(math.radians(90*q))

            def t_at(local):
                a, b = 0.0, 1.0
                for _ in range(50):
                    m = (a+b)/2; x, y = bez(P, m)
                    u, v = (x-cx)/rx, (y-cy)/ry
                    ang = math.degrees(math.atan2(-u*s0+v*c0, u*c0+v*s0))
                    if ang < local: a = m
                    else: b = m
                return (a+b)/2
            t0 = 0.0 if abs(s-q*90) < 1e-9 else t_at(s-q*90)
            t1 = 1.0 if abs(e-(q+1)*90) < 1e-9 else t_at(e-q*90)
            piece = P
            if t1 < 1: piece = split(piece, t1)[0]
            if t0 > 0: piece = split(piece, t0/t1)[1]
            out.append(piece)
        q += 1
    if a1 < a0:
        out = [tuple(reversed(P)) for P in reversed(out)]
    return out


# ----------------------------------------------------------------------------- squelette
def width_law(a, wq, p=2.0):
    """Largeur du trait à l'angle a (degrés) d'un ovale dont on donne la largeur aux 4 points cardinaux
    wq = {0: droite, 90: haut, 180: gauche, 270: bas}. Entre deux cardinaux, le trait reste fin près du
    délié et gonfle vers le plein : fin + (plein - fin)·sin(u·90°)^p. p = 1 doux, 2 classique, 3 abrupt."""
    a = a % 360.0
    q = int(math.floor(a/90.0+1e-9)) % 4
    w0, w1 = wq[90*q], wq[(90*(q+1)) % 360]
    t = min(1.0, max(0.0, (a-90*q)/90.0))
    if w0 <= w1: return w0+(w1-w0)*math.sin(t*math.pi/2)**p
    return w1+(w0-w1)*math.sin((1-t)*math.pi/2)**p


class Sk:
    """Squelette d'un trait, tracé comme un geste : move -> line -> arc -> line...
    Les coordonnées sont données dans l'espace droit ; `tf` les envoie dans l'espace final (pente).
    Si le départ donne une largeur (move(x, y, w)) ou si un arc reçoit wq, chaque nœud porte sa largeur :
    trait à pleins et déliés."""

    def __init__(self, tf=lambda p: p):
        self.tf = tf; self.segs = []; self.cur = None; self.closed = False
        self.ws = None; self.wc = None; self.meta = []

    def _add(self, seg, w=None, meta=None):
        self.segs.append(seg); self.cur = seg[-1]; self.meta.append(meta)
        if self.ws is not None:
            self.wc = self.wc if w is None else float(w); self.ws.append(self.wc)

    def move(self, x, y, w=None):
        self.cur = self.tf((x, y))
        if w is not None: self.ws = [float(w)]; self.wc = float(w)
        return self

    def moveF(self, p): self.cur = (p[0], p[1]); return self

    def line(self, x, y, w=None): return self.lineF(self.tf((x, y)), w)

    def lineF(self, p, w=None):
        self._add(('L', self.cur, (p[0], p[1])), w)
        return self

    def curve(self, c1, c2, p, w=None):
        """Courbe libre (cubique) jusqu'à p, poignées c1 et c2 — le geste d'un pinceau : la largeur passe en douceur
        de celle du nœud précédent à w."""
        self._add(('C', self.cur, self.tf(c1), self.tf(c2), self.tf(p)), w)
        return self

    def arc(self, cx, cy, rx, ry, a0, a1, k=KC, wq=None, p=2.0, w1=None, oval=True, k_in=None, wf=None):
        """Arc d'ovale de a0 à a1 (degrés, sens quelconque).
        wq = largeurs du trait aux 4 cardinaux {0, 90, 180, 270} -> trait à pleins et déliés :
          oval=True  : les deux bords sont eux-mêmes des ovales (extérieur et intérieur) — la panse classique ;
          oval=False : le bord est décalé du squelette selon width_law (pour les traits à épine : S, 2).
        wf = fonction angle -> largeur, à la place de wq : une plume tenue de biais (pleins et déliés tournés)."""
        sg = 1 if a1 >= a0 else -1
        if wf is not None:
            oval = False; law = wf
        else:
            law = lambda a_: width_law(a_, wq, p)
        if wq is None and wf is None:
            pieces = [(P, None, None) for P in super_arc(cx, cy, rx, ry, k, a0, a1)]
        else:
            step = 90 if oval else 45
            stops = [a0]
            m = (math.floor(a0/step+1e-9)+1)*step if sg > 0 else (math.ceil(a0/step-1e-9)-1)*step
            while (m < a1-1e-9) if sg > 0 else (m > a1+1e-9):
                card = abs(m/90-round(m/90)) < 1e-9
                if card or (abs(m-a0) > 14 and abs(a1-m) > 14): stops.append(m)
                m += step*sg
            stops.append(a1)
            pieces = []
            for s_, e_ in zip(stops, stops[1:]):
                Q = super_arc(cx, cy, rx, ry, k, s_, e_)
                assert len(Q) == 1
                if oval:
                    geo = dict(c=(cx, cy), r=(rx, ry), k=k, k_in=k if k_in is None else k_in, s=s_, e=e_, wq=wq)
                    pieces.append((Q[0], oval_width(geo, e_), ('oval', geo)))
                else:
                    pieces.append((Q[0], law(e_), ('off', law((s_+e_)/2))))
            if w1 is not None and not oval: pieces[-1] = (pieces[-1][0], float(w1), pieces[-1][2])
            if self.ws is None and self.cur is None:
                w_start = oval_width(pieces[0][2][1], a0) if oval else law(a0)
                self.ws = [w_start]; self.wc = w_start
        for P, w, meta in pieces:
            Q = [self.tf(q) for q in P]
            if self.cur is None: self.cur = Q[0]
            elif dist(Q[0], self.cur) > 1.0:                  # raccord droit voulu (ex. épine du S)
                self._add(('L', self.cur, Q[0]), None if (wq is None and wf is None) else law(a0))
            else: Q[0] = self.cur
            self._add(('C', Q[0], Q[1], Q[2], Q[3]), w, meta)
        return self

    def close(self):
        self.closed = True
        a = self.segs[0][1]
        s = self.segs[-1]
        self.segs[-1] = s[:-1]+(a,)
        if self.ws is not None: self.ws = self.ws[:len(self.segs)]
        return self


def _oval_radii(geo, a_mid):
    """Rayons de l'ovale extérieur et de l'ovale intérieur dans le quart qui contient l'angle a_mid."""
    q = int(math.floor((a_mid % 360.0)/90.0)) % 4
    wh = geo['wq'][0 if q in (0, 3) else 180]; wv = geo['wq'][90 if q in (0, 1) else 270]
    rx, ry = geo['r']
    return (rx+wh/2, ry+wv/2), (rx-wh/2, ry-wv/2)


def oval_width(geo, a):
    """Largeur du trait (distance entre les deux ovales) à l'angle a."""
    s_, e_ = geo['s'], geo['e']
    (ox, oy), (ix, iy) = _oval_radii(geo, (s_+e_)/2)
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    if abs(c) < 1e-9: return oy-iy
    if abs(s) < 1e-9: return ox-ix
    po = super_arc(0, 0, ox, oy, geo['k'], s_, e_)[0]; pi = super_arc(0, 0, ix, iy, geo['k_in'], s_, e_)[0]
    j = 0 if abs(a-s_) < abs(a-e_) else 3
    return dist(po[j], pi[j])


def oval_rails(geo, tf):
    """Les deux bords d'un arc de panse : un arc de l'ovale extérieur, un arc de l'ovale intérieur."""
    s_, e_ = geo['s'], geo['e']; cx, cy = geo['c']
    (ox, oy), (ix, iy) = _oval_radii(geo, (s_+e_)/2)
    if ix <= 1 or iy <= 1: raise ValueError('panse trop grasse : il ne reste plus de contre-forme')
    out = ('C',)+tuple(tf(q) for q in super_arc(cx, cy, ox, oy, geo['k'], s_, e_)[0])
    inn = ('C',)+tuple(tf(q) for q in super_arc(cx, cy, ix, iy, geo['k_in'], s_, e_)[0])
    return (out, inn) if e_ > s_ else (inn, out)             # (bord droit, bord gauche) dans le sens du tracé


# ----------------------------------------------------------------------------- la plume
def _frame(seg, end):
    """(point, tangente unitaire, courbure signée, vitesse) à une extrémité d'un segment."""
    if seg[0] == 'L':
        d = sub(seg[2], seg[1]); L = norm(d)
        return (seg[1] if end == 0 else seg[2]), (d[0]/L, d[1]/L), 0.0, L
    p0, c1, c2, p3 = seg[1:]
    if end == 0:
        d1 = mul(sub(c1, p0), 3)
        if norm(d1) < 1e-6: d1 = mul(sub(c2, p0), 3)
        d2 = mul(add(sub(p0, mul(c1, 2)), c2), 6); P = p0
    else:
        d1 = mul(sub(p3, c2), 3)
        if norm(d1) < 1e-6: d1 = mul(sub(p3, c1), 3)
        d2 = mul(add(sub(c1, mul(c2, 2)), p3), 6); P = p3
    v = norm(d1)
    return P, (d1[0]/v, d1[1]/v), cross(d1, d2)/v**3, v


# Traits effilés (pinceau) : le long d'une pointe, les deux tangentes du bord sont presque parallèles et l'ajustement
# « par le milieu » bascule d'une solution à l'autre selon la graisse — un point de contrôle saute de 60 unités entre
# deux masters et l'interpolation ne retombe plus sur le dessin. Avec _SMOOTH, on prend toujours la dérivée exacte du
# bord aux deux bouts (interpolation d'Hermite) : un peu moins précis au milieu d'un virage serré, mais continu.
_SMOOTH = False


def _handles(Q0, Q3, D0, D3, M, fa, fb):
    """Longueurs des deux poignées d'une cubique Q0 -> Q3 de tangentes D0, D3 qui passe par M en son milieu.
    Borne : une poignée ne dépasse jamais le point où les deux tangentes se croisent. Sans elle, dans un virage
    plus serré que la plume, la poignée file au-delà du coin et dessine une petite pointe dans la contre-forme."""
    if _SMOOTH: return fa, fb                                # pinceau : poignées d'Hermite, sans seuil (voir _SMOOTH)
    R = mul(sub(M, mul(add(Q0, Q3), 0.5)), 8/3)
    den = cross(D0, D3)
    a = b = -1.0
    if abs(den) > 0.08:
        a = cross(R, D3)/den; b = cross(R, D0)/den
    if a <= 0 or b <= 0:
        a, b = fa, fb
    if abs(den) > 1e-6:
        ch = sub(Q3, Q0); la = cross(ch, D3)/den; lb = cross(D0, ch)/den
        if la > 0 and lb > 0: a = min(a, la); b = min(b, lb)
    return a, b


def offset_seg(seg, da, db):
    """Segment PARALLÈLE à `seg`, décalé vers la gauche de da (au début) à db (à la fin).
    Une cubique du squelette donne exactement UNE cubique : mêmes tangentes aux bouts, et passage par le
    vrai point décalé au milieu. C'est ce qui garde la structure fixe et l'épaisseur constante."""
    P0, T0, k0, v0 = _frame(seg, 0); P1, T1, k1, v1 = _frame(seg, 1)
    n0, n1 = left(T0), left(T1)
    Q0 = add(P0, mul(n0, da)); Q3 = add(P1, mul(n1, db))
    if seg[0] == 'L': return ('L', Q0, Q3)
    D0v = add(mul(T0, v0*max(0.05, 1-k0*da)), mul(n0, db-da))
    D1v = add(mul(T1, v1*max(0.05, 1-k1*db)), mul(n1, db-da))
    D0, D3 = unit(D0v), unit(D1v)
    P = seg[1:]
    M = add(bez(P, 0.5), mul(left(unit(dbez(P, 0.5))), (da+db)/2))
    a, b = _handles(Q0, Q3, D0, D3, M, norm(D0v)/3, norm(D1v)/3)
    return ('C', Q0, add(Q0, mul(D0, a)), sub(Q3, mul(D3, b)), Q3)


def seg_len(seg, n=12):
    if seg[0] == 'L': return dist(seg[1], seg[2])
    P = seg[1:]; pts = [bez(P, i/n) for i in range(n+1)]
    return sum(dist(a, b) for a, b in zip(pts, pts[1:]))


def offset_var(seg, da, db, sa, sb, dm=None):
    """Comme offset_seg, pour un trait dont la largeur CHANGE le long du tracé : le bord est à da au début,
    db à la fin, et s'écarte du squelette au rythme sa / sb (unités par unité de longueur) aux deux bouts.
    Deux segments voisins partagent le même rythme à leur nœud commun : le bord reste lisse."""
    P0, T0, k0, v0 = _frame(seg, 0); P1, T1, k1, v1 = _frame(seg, 1)
    n0, n1 = left(T0), left(T1)
    Q0 = add(P0, mul(n0, da)); Q3 = add(P1, mul(n1, db))
    if seg[0] == 'L': return ('L', Q0, Q3)
    D0v = mul(add(mul(T0, max(0.05, 1-k0*da)), mul(n0, sa)), v0)
    D1v = mul(add(mul(T1, max(0.05, 1-k1*db)), mul(n1, sb)), v1)
    D0, D3 = unit(D0v), unit(D1v)
    P = seg[1:]; L = seg_len(seg)
    if dm is None: dm = (da+db)/2+L*(sa-sb)/8                  # largeur au milieu (interpolation de Hermite)
    M = add(bez(P, 0.5), mul(left(unit(dbez(P, 0.5))), dm))
    a, b = _handles(Q0, Q3, D0, D3, M, norm(D0v)/3, norm(D1v)/3)
    return ('C', Q0, add(Q0, mul(D0, a)), sub(Q3, mul(D3, b)), Q3)


def node_slopes(segs, W, closed, meta=None):
    """Rythme de variation de la largeur à chaque nœud. Nul à un plein ou à un délié (extremum) et au
    raccord avec une panse ovale ; égal à l'effilement d'un segment droit voisin ; sinon estimé sur la loi
    (parabole par le début, le milieu et la fin de chaque segment) et moyenné entre les deux côtés."""
    n = len(segs); Ls = [seg_len(s_) for s_ in segs]; m = len(W); out = [0.0]*m
    meta = meta or [None]*n
    kind = lambda i: 'L' if segs[i][0] == 'L' else (meta[i][0] if meta[i] else 'off')

    def est(i, end):                                          # pente au bout `end` du segment i
        w0, w1 = W[i], W[(i+1) % m]
        wm = meta[i][1] if meta[i] and meta[i][0] == 'off' else (w0+w1)/2
        return ((-3*w0+4*wm-w1) if end == 0 else (w0-4*wm+3*w1))/Ls[i]
    for i in range(m):
        ip, inx = (i-1, i) if not closed else ((i-1) % n, i % n)
        has_p = closed or i > 0; has_n = closed or i < m-1
        kp = kind(ip) if has_p else None; kn = kind(inx) if has_n else None
        if kp == 'L': out[i] = (W[i]-W[(i-1) % m])/Ls[ip]
        elif kn == 'L': out[i] = (W[(i+1) % m]-W[i])/Ls[inx]
        elif 'oval' in (kp, kn) or kp is None or kn is None: out[i] = 0.0
        elif (W[i]-W[(i-1) % m])*(W[(i+1) % m]-W[i]) <= 0: out[i] = 0.0
        else: out[i] = (est(ip, 1)+est(inx, 0))/2
    return out


def _rev(seg):
    return ('L', seg[2], seg[1]) if seg[0] == 'L' else ('C', seg[4], seg[3], seg[2], seg[1])


def _contour(segs):
    """Chaîne de segments -> contour fermé. Les raccords (bouts de trait) sont des lignes."""
    start = segs[0][1]; out = []; cur = start
    for s in segs:
        if dist(s[1], cur) > 1e-7: out.append(('l', s[1]))
        if s[0] == 'L': out.append(('l', s[2])); cur = s[2]
        else: out.append(('c', s[2], s[3], s[4])); cur = s[4]
    if dist(cur, start) > 1e-7: out.append(('l', start))
    return (start, out)


def _check_smooth(segs, closed):
    n = len(segs)
    for i in range(n if closed else n-1):
        _, T0, _, _ = _frame(segs[i], 1); _, T1, _, _ = _frame(segs[(i+1) % n], 0)
        if abs(cross(T0, T1)) > 0.035 or dot(T0, T1) < 0:
            raise ValueError('squelette anguleux : un trait courbe doit être lisse (sinon : deux traits)')


# ----------------------------------------------------------------------------- coin intérieur d'un trait épais
# Quand la plume est plus épaisse que le rayon d'un virage, le bord intérieur « mathématique » se replie sur
# lui-même (une boucle en queue d'aronde) : dessiné tel quel, ça donne une petite pointe dans la contre-forme.
# Une vraie plume, elle, laisse un COIN NET à l'endroit où les deux pans du bord se croisent. C'est ce coin
# qu'on calcule ici : même nombre de points qu'avant (le nœud du virage devient le coin), donc la structure
# reste identique d'une graisse à l'autre.
NS = 48


def _dist_fn(spec, seg):
    """Distance (signée, vers la gauche) du bord au squelette le long d'un segment : fonction de t."""
    if spec[0] == 'lin':
        _, da, db = spec
        return lambda t: da+(db-da)*t
    _, da, db, sa, sb, dm = spec
    L = seg_len(seg); bump = 0.0 if dm is None else dm-((da+db)/2+L*(sa-sb)/8)

    def d(u):
        return ((2*u**3-3*u*u+1)*da+(u**3-2*u*u+u)*L*sa+(-2*u**3+3*u*u)*db+(u**3-u*u)*L*sb
                +bump*16*u*u*(1-u)*(1-u))
    return d


def _tan(P, t):
    d = dbez(P, t)
    if norm(d) < 1e-9: d = sub(P[3], P[0])
    return unit(d)


def _seg_x(a0, a1, b0, b1):
    """Croisement de deux petits segments : (fraction sur a, fraction sur b, point) ou None."""
    da, db = sub(a1, a0), sub(b1, b0); den = cross(da, db)
    if abs(den) < 1e-12: return None
    w = sub(b0, a0); s = cross(w, db)/den; u = cross(w, da)/den
    if -1e-9 <= s <= 1+1e-9 and -1e-9 <= u <= 1+1e-9: return s, u, add(a0, mul(da, s))
    return None


def repair_rail(rail, segs, specs, closed):
    """Remplace les replis du bord `rail` (un segment de bord par segment de squelette) par des coins nets.
    specs[i] décrit la distance du bord au squelette (voir _dist_fn) ; None = bord exact (panse ovale)."""
    n = len(segs); O = [None]*n; pts = [None]*n; bad = False
    for i, s in enumerate(segs):
        if specs[i] is None: continue
        if s[0] == 'L':
            pts[i] = [rail[i][1], rail[i][2]]; continue
        if callable(specs[i]): O[i] = specs[i]                 # bord donné directement (plume plate : gestes.NibStroke)
        else:
            d = _dist_fn(specs[i], s); P = s[1:]
            O[i] = (lambda P, d: lambda t: add(bez(P, t), mul(left(_tan(P, t)), d(t))))(P, d)
        pts[i] = [O[i](j/NS) for j in range(NS+1)]
    E = []                                                    # arêtes du bord échantillonné : (segment, n°, avance ?)
    for i in range(n):
        if pts[i] is None: E.append((i, -1, None)); continue   # barrière : on ne traverse pas une panse ovale
        m = len(pts[i])-1
        for j in range(m):
            if segs[i][0] == 'L': fw = True
            else: fw = dot(sub(pts[i][j+1], pts[i][j]), _tan(segs[i][1:], (j+0.5)/m)) > 0
            bad = bad or not fw
            E.append((i, j, fw))
    if not bad: return rail
    N = len(E); rail = list(rail)
    tpar = lambda e, f: (e[1]+f)/(len(pts[e[0]])-1)
    edge = lambda e: (pts[e[0]][e[1]], pts[e[0]][e[1]+1])
    runs = []; k = 0; seen = set()
    while k < N:
        if E[k][2] is False and k not in seen:
            a = k
            while E[(a-1) % N][2] is False and (closed or a > 0) and (a-1) % N != k: a -= 1
            b = k
            while E[(b+1) % N][2] is False and (closed or b < N-1) and (b+1) % N != k: b += 1
            for q in range(a, b+1): seen.add(q % N)
            runs.append((a, b))
        k += 1
    cuts = {}                                                 # segment -> {'t0':, 't1':, 'p0':, 'p1':, 'mid':}
    for a, b in runs:
        before = []; q = a-1
        while len(before) < 2*NS and (closed or q >= 0) and E[q % N][2] is True: before.append(E[q % N]); q -= 1
        after = []; q = b+1
        while len(after) < 2*NS and (closed or q < N) and E[q % N][2] is True: after.append(E[q % N]); q += 1
        hit = None
        for ea in before:
            A0, A1 = edge(ea)
            for eb in after:
                if eb == ea: continue
                x = _seg_x(A0, A1, *edge(eb))
                if x: hit = (ea, x[0], eb, x[1], x[2]); break
            if hit: break
        if not hit: continue                                  # repli plus petit qu'un pas : rien à voir
        ea, fa, eb, fb, X = hit; ia, ib = ea[0], eb[0]; ta, tb = tpar(ea, fa), tpar(eb, fb)
        if ia == ib and ta < tb:                              # repli à l'intérieur d'un seul segment
            cuts.setdefault(ia, {})['mid'] = (ta, tb, X); continue
        cuts.setdefault(ia, {}).update(t1=ta, p1=X); cuts.setdefault(ib, {}).update(t0=tb, p0=X)
        q = (ia+1) % n
        while q != ib: cuts[q] = {'dead': X}; q = (q+1) % n   # segment entièrement avalé par le coin
    for i, c in cuts.items():
        r = rail[i]
        if 'dead' in c: rail[i] = ('C', c['dead'], c['dead'], c['dead'], c['dead']); continue
        if segs[i][0] == 'L':
            rail[i] = ('L', c.get('p0', r[1]), c.get('p1', r[2])); continue
        t0, t1 = c.get('t0', 0.0), c.get('t1', 1.0); f = O[i]
        Q0, Q3 = c.get('p0', r[1]), c.get('p1', r[4])

        def direction(t, old):
            if old is not None and norm(old) > 1e-6: return unit(old)
            h = 1e-3; v = sub(f(min(1.0, t+h)), f(max(0.0, t-h)))
            return unit(v) if norm(v) > 1e-9 else _tan(segs[i][1:], t)
        D0 = direction(t0, sub(r[2], r[1]) if 'p0' not in c else None)
        D3 = direction(t1, sub(r[4], r[3]) if 'p1' not in c else None)
        if 'mid' in c and 'p0' not in c and 'p1' not in c:
            ta, tb, X = c['mid']
            if not ta < 0.5 < tb: continue                    # le milieu du segment est intact : rien à refaire
            M = X
        else: M = f((t0+t1)/2)
        a, b = _handles(Q0, Q3, D0, D3, M, dist(Q0, Q3)/3, dist(Q0, Q3)/3)
        rail[i] = ('C', Q0, add(Q0, mul(D0, a)), sub(Q3, mul(D3, b)), Q3)
    return rail


class Stroke:
    """Trait courbe épaissi. .R / .L = bords droit et gauche (dans le sens du tracé), .contours = contours."""

    def __init__(self, sk, widths, cut0=None, cut1=None):
        _check_smooth(sk.segs, sk.closed)
        # chaque courbe du squelette est coupée en deux avant d'être épaissie : avec un point au milieu de
        # chaque quart d'ovale, l'épaisseur est constante à 0,3 unité près (sinon jusqu'à 4 unités en gras penché)
        if getattr(sk, 'ws', None) is not None:
            self._variable(sk, cut0, cut1); return
        segs = []
        for s_ in sk.segs:
            if s_[0] == 'C':
                A, B_ = split(s_[1:], 0.5); segs += [('C',)+A, ('C',)+B_]
            else: segs.append(s_)
        if not isinstance(widths, (list, tuple)): pass
        n = len(segs)
        if sk.closed:
            W = list(widths) if isinstance(widths, (list, tuple)) else [widths]*n
            self.R = [offset_seg(s, -W[i]/2, -W[(i+1) % n]/2) for i, s in enumerate(segs)]
            self.L = [offset_seg(s, +W[i]/2, +W[(i+1) % n]/2) for i, s in enumerate(segs)]
            self.R = repair_rail(self.R, segs, [('lin', -W[i]/2, -W[(i+1) % n]/2) for i in range(n)], True)
            self.L = repair_rail(self.L, segs, [('lin', +W[i]/2, +W[(i+1) % n]/2) for i in range(n)], True)
            # squelette anti-horaire : bord droit = extérieur (encre), bord gauche = intérieur (contre-forme)
            self.contours = [_contour(self.R), _contour([_rev(s) for s in reversed(self.L)])]
            self.ends = []
            return
        W = list(widths) if isinstance(widths, (list, tuple)) else [widths]*(n+1)
        self.R = [offset_seg(s, -W[i]/2, -W[i+1]/2) for i, s in enumerate(segs)]
        self.L = [offset_seg(s, +W[i]/2, +W[i+1]/2) for i, s in enumerate(segs)]
        self.R = repair_rail(self.R, segs, [('lin', -W[i]/2, -W[i+1]/2) for i in range(n)], False)
        self.L = repair_rail(self.L, segs, [('lin', +W[i]/2, +W[i+1]/2) for i in range(n)], False)
        for cut, idx, end in ((cut0, 0, 0), (cut1, n-1, 1)):
            if cut is None: continue
            if segs[idx][0] != 'L':
                raise ValueError('coupe sur repère : le trait doit finir par un segment droit (sinon coupe perpendiculaire)')
            for side in (self.R, self.L):
                s = side[idx]; d = sub(s[2], s[1])
                x = line_x(s[1], d, cut[0], cut[1])
                if x is not None:
                    side[idx] = ('L', x, s[2]) if end == 0 else ('L', s[1], x)
        self.contours = [_contour(self.R+[_rev(s) for s in reversed(self.L)])]
        # bouts de trait : (coin droit, coin gauche) au début et à la fin
        self.ends = [(self.R[0][1], self.L[0][1]), (self.R[-1][-1], self.L[-1][-1])]
        self.w0, self.w1 = W[0], W[-1]


def _seg_d(seg, t):
    """Point, dérivée première et dérivée seconde d'un segment du squelette en t."""
    if seg[0] == 'L':
        d = sub(seg[2], seg[1]); return add(seg[1], mul(d, t)), d, (0.0, 0.0)
    p0, c1, c2, p3 = seg[1:]; u = 1.0-t
    d1 = add(add(mul(sub(c1, p0), 3*u*u), mul(sub(c2, c1), 6*u*t)), mul(sub(p3, c2), 3*t*t))
    if norm(d1) < 1e-9:                                       # poignée nulle : la direction de la corde
        d1 = sub(c2, p0) if t < 0.5 else sub(p3, c1)
    d2 = add(mul(add(sub(c2, mul(c1, 2)), p0), 6*u), mul(add(sub(p3, mul(c2, 2)), c1), 6*t))
    return bez(seg[1:], t), d1, d2


def _cubique_moindres_carres(Q, u0, u3, Da, Db):
    """La cubique Q[0] -> Q[-1], de tangentes unitaires u0 (départ) et u3 (arrivée) imposées, la plus proche des points Q
    (moindres carrés sur les deux longueurs de poignées, paramètre de corde, une passe de reparamétrage). Da, Db : les
    longueurs de repli (dérivées exactes du bord / 3), si l'ajustement dégénère."""
    Q0, Q3 = Q[0], Q[-1]; ch = dist(Q0, Q3)
    cum = [0.0]
    for a_, b_ in zip(Q, Q[1:]): cum.append(cum[-1]+dist(a_, b_))
    if cum[-1] < 1e-9: return ('C', Q0, Q0, Q3, Q3)
    ts = [c/cum[-1] for c in cum]

    def resoudre(ts):
        c11 = c12 = c22 = x1 = x2 = 0.0
        for t, q in zip(ts, Q):
            u = 1.0-t; b0, b1, b2, b3 = u**3, 3*u*u*t, 3*u*t*t, t**3
            A1 = mul(u0, b1); A2 = mul(u3, -b2)
            r = sub(q, add(mul(Q0, b0+b1), mul(Q3, b2+b3)))
            c11 += dot(A1, A1); c12 += dot(A1, A2); c22 += dot(A2, A2); x1 += dot(A1, r); x2 += dot(A2, r)
        det = c11*c22-c12*c12
        if abs(det) < 1e-12: return Da, Db
        return (x1*c22-c12*x2)/det, (c11*x2-c12*x1)/det
    a, b = resoudre(ts)
    for _ in range(2):                                        # reparamétrage (Newton) : chaque point au plus proche
        if not (0.0 < a < ch and 0.0 < b < ch): break
        P = (Q0, add(Q0, mul(u0, a)), sub(Q3, mul(u3, b)), Q3); ts2 = []
        for t, q in zip(ts, Q):
            if t <= 0.0 or t >= 1.0: ts2.append(t); continue
            d = sub(bez(P, t), q); d1 = dbez(P, t)
            u = 1.0-t
            d2 = add(mul(add(sub(P[2], mul(P[1], 2)), P[0]), 6*u), mul(add(sub(P[3], mul(P[2], 2)), P[1]), 6*t))
            den = dot(d1, d1)+dot(d, d2)
            ts2.append(min(1.0, max(0.0, t-dot(d, d1)/den)) if abs(den) > 1e-12 else t)
        ts = ts2; a, b = resoudre(ts)
    if not (0.0 < a < ch and 0.0 < b < ch): a, b = Da, Db     # (une poignée plus longue que sa corde : l'ajustement
    #                                                           a déraillé — la poignée d'un arc de cercle, le tiers)
    return _poignees_sures(Q0, Q3, u0, u3, a, b)


def _poignees_sures(Q0, Q3, u0, u3, a, b):
    """La cubique Q0 -> Q3 de tangentes u0, u3 et de poignées a, b, rendue sûre : poignées ni presque nulles (un coin),
    ni au-delà du croisement des tangentes (une pointe) ; un bord droit, droit."""
    ch = dist(Q0, Q3)
    a, b = max(a, 0.12*ch), max(b, 0.12*ch)                   # (une poignée presque nulle : un coin sur un bord lisse)
    ch_ = sub(Q3, Q0); cu = unit(ch_)
    if abs(cross(u0, cu)) < 0.0015 and abs(cross(u3, cu)) < 0.0015:   # un bord DROIT : droit (ses tangentes à 0,1° de la
        return ('C', Q0, add(Q0, mul(cu, ch/3)), sub(Q3, mul(cu, ch/3)), Q3)   # corde : leur croisement, 0/0 ; à 0,6°,
    #                                                           un bord qui courbe doucement était redressé par morceaux,
    #                                                           un sur deux : de petites cassures le long d'un fût effilé)
    den = cross(u0, u3)                                       # JAMAIS au-delà du croisement des deux tangentes (une
    if abs(den) > 1e-6:                                       # poignée trop longue fait une pointe dans la contre-forme ;
        la = cross(ch_, u3)/den; lb = cross(u0, ch_)/den      # contrôle POINTE) — pour un arc qui tourne d'un seul côté :
        if la > -0.5 and lb > -0.5:                           # sur un bord en S (un croisement derrière), la borne
            a = min(a, max(la, 0.0)); b = min(b, max(lb, 0.0))   # écrasait les poignées (un coin)
    return ('C', Q0, add(Q0, mul(u0, a)), sub(Q3, mul(u3, b)), Q3)


try:                                                          # l'ajustement de courbes de Raph Levien (kurbo) : la
    import kurbopy as _KB                                     # cubique qui garde l'aire et le moment du bord vrai ;
except Exception:                                             # sans lui, les moindres carrés ci-dessus
    _KB = None


class _BordKurbo:
    """Le bord vrai d'un segment, vu par kurbo : le point et la dérivée en t ; aux deux bouts, le point et la tangente
    COMMUNS aux deux segments voisins (sinon un pli au nœud)."""
    __slots__ = ('f', 'i', 'sg', 'A', 'B', 'uA', 'uB')

    def __init__(self, f, i, sg, A, B, uA, uB):
        self.f, self.i, self.sg, self.A, self.B, self.uA, self.uB = f, i, sg, A, B, uA, uB

    def sample_pt_tangent(self, t, sign):
        if t <= 0.0: return (_KB.Point(*self.A), _KB.Vec2(*self.uA))
        if t >= 1.0: return (_KB.Point(*self.B), _KB.Vec2(*self.uB))
        E, dE = self.f(self.i, t, self.sg); return (_KB.Point(*E), _KB.Vec2(*dE))

    def sample_pt_deriv(self, t):
        E, dE = self.f(self.i, t, self.sg); return (_KB.Point(*E), _KB.Vec2(*dE))

    def break_cusp(self, a, b):
        return None


def _cubique_kurbo(f, i, sg, A, B, uA, uB):
    """UNE cubique pour le bord du segment i (kurbo, fit_to_bezpath : aire et moment du bord vrai — au pire 0,4 u du bord
    contre 1,8 u aux moindres carrés sur 9 points) ; None si kurbo en veut deux (même à 2 u près : le bord en boucle d'un
    virage plus serré que la demi-largeur) — une cubique par segment, sinon les masters ne sont plus compatibles."""
    if dist(A, B) < 4.0: return None
    for acc in (0.5, 2.0):
        try:
            sl = list(_KB.fit_to_bezpath(_BordKurbo(f, i, sg, A, B, uA, uB), acc).segments())
        except BaseException as e:                            # (une panique Rust remonte en BaseException)
            if isinstance(e, (KeyboardInterrupt, SystemExit)): raise
            return None
        if len(sl) == 1: break
    else:
        return None
    c = sl[0]
    if not hasattr(c, 'p3'):                                  # (une droite : kurbo l'a vue droite)
        c = c.to_cubic() if hasattr(c, 'to_cubic') else None
        if c is None or not hasattr(c, 'p3'): return None
    p1, p2 = (c.p1.x, c.p1.y), (c.p2.x, c.p2.y)
    a, b = dot(sub(p1, A), uA), dot(sub(B, p2), uB)
    if not (0.0 < a < dist(A, B) and 0.0 < b < dist(A, B)): return None
    return _poignees_sures(A, B, uA, uB, a, b)


def _tangente_3(A, M, B):
    """La tangente en M d'une courbe qui passe par A, M, B (espacements inégaux : la dérivée de la parabole par les
    trois points, exacte au second ordre — la corde AB penchait quand M n'était pas au milieu)."""
    h1, h2 = max(1e-9, dist(A, M)), max(1e-9, dist(M, B))
    d = add(add(mul(B, h1*h1), mul(A, -h2*h2)), mul(M, h2*h2-h1*h1))
    return unit(d)


def _pentes_monotones(W, Ls, closed, n, m):
    """dW/ds aux nœuds : aux bouts d'un trait ouvert, la formule à trois points bornée ; ailleurs, nulle à un plein ou
    un délié, moyenne harmonique pondérée des deux pentes voisines (Fritsch-Carlson : la largeur ne dépasse jamais
    celles de ses deux nœuds — avec la pente d'une parabole, elle bombait de 7 u après une montée vers un plateau)."""
    pente = [0.0]*m
    for i in range(m):
        if not closed and i in (0, m-1):
            if n < 2: pente[i] = (W[1]-W[0])/Ls[0]; continue
            if i == 0: h0, h1, d0, d1 = Ls[0], Ls[1], (W[1]-W[0])/Ls[0], (W[2]-W[1])/Ls[1]
            else: h0, h1, d0, d1 = Ls[n-1], Ls[n-2], (W[m-1]-W[m-2])/Ls[n-1], (W[m-2]-W[m-3])/Ls[n-2]
            p_ = ((2*h0+h1)*d0-h0*d1)/(h0+h1)
            if p_*d0 <= 0: p_ = 0.0
            elif d0*d1 <= 0 and abs(p_) > 3*abs(d0): p_ = 3*d0
            pente[i] = p_; continue
        ip = (i-1) % n; Lp, Ln = Ls[ip], Ls[i % n]
        dp = (W[i % m]-W[(i-1) % m])/Lp; dn = (W[(i+1) % m]-W[i % m])/Ln
        if dp*dn <= 0: pente[i] = 0.0
        else:
            a_, b_ = 2*Ln+Lp, Ln+2*Lp
            pente[i] = (a_+b_)/(a_/dp+b_/dn)
    return pente


def _runs_de_virage(pts):
    """Les virages successifs d'une ligne brisée, groupés par sens : [[sens, degrés, i_début, i_fin]] (i : indices des
    points où le bord tourne)."""
    ang = []; idx = []
    for k in range(len(pts)-1):
        if dist(pts[k], pts[k+1]) > 1e-6: ang.append(math.atan2(pts[k+1][1]-pts[k][1], pts[k+1][0]-pts[k][0])); idx.append(k)
    runs = []
    for k in range(1, len(ang)):
        t_ = math.degrees((ang[k]-ang[k-1]+math.pi) % (2*math.pi)-math.pi)
        if abs(t_) < 1e-5: continue
        sg = 1 if t_ > 0 else -1
        if runs and runs[-1][0] == sg: runs[-1][1] += abs(t_); runs[-1][3] = idx[k]
        else: runs.append([sg, abs(t_), idx[k], idx[k]])
    return runs


def _bord_sans_vagues(F, fixes, N, seuil=0.3, grand=15.0):
    """LA PASSE AU PROPRE, première étape : un bord sans VAGUE. F : les points du bord (N par segment), fixes : les
    indices qui ne bougent pas (bouts, nœuds posés sur un repère). Là où le bord tourne un peu à l'envers entre deux
    virages de l'autre sens (de 0,3 à 15° : une vague — le crochet qui s'allège en remontant, le milieu d'un 3), le
    virage de la zone (la vague et un segment de part et d'autre) est réparti régulièrement, en fondu avec le virage
    d'origine aux bords de la zone : le bord y tourne d'un seul sens, du même total ; ses deux bouts restent en place
    (une similitude recale la fin). Rend les points et l'ensemble des indices modifiés."""
    F = list(F); touches = set(); fixes = set(fixes); extremes = set()
    for q in range(1, len(F)-1):                       # (les extrêmes en y — le haut, le bas d'une courbe, posés sur leurs
        if (F[q][1]-F[q-1][1])*(F[q+1][1]-F[q][1]) <= 0: extremes.add(q)   # repères — ne bougent pas : une vague à moins
    for _ in range(6):                                 # d'un segment d'eux reste telle quelle)
        runs = _runs_de_virage(F); vu = False
        for k in range(1, len(runs)-1):
            a, b, c = runs[k-1], runs[k], runs[k+1]
            if not (seuil < b[1] < grand and a[1] > seuil and c[1] > seuil and a[0] == c[0] != b[0]): continue
            r0, r1 = max(0, b[2]-N), min(len(F)-1, b[3]+N)
            if any(r0 <= q <= r1 for q in extremes): continue
            for f_ in sorted(fixes):                   # (la zone s'arrête aux points fixes)
                if f_ <= b[2] and f_ > r0: r0 = f_
                if f_ >= b[3] and f_ < r1: r1 = f_
            if r1-r0 < 4: continue
            th = [math.atan2(F[q+1][1]-F[q][1], F[q+1][0]-F[q][0]) for q in range(r0, r1)]
            Lq = [dist(F[q], F[q+1]) for q in range(r0, r1)]
            tau = [(th[q]-th[q-1]+math.pi) % (2*math.pi)-math.pi for q in range(1, len(th))]
            T = sum(tau); m_ = len(tau)
            nouv = []
            for q, t_ in enumerate(tau):
                beta = math.sin(math.pi*(q+1)/(m_+1))**2
                nouv.append((1.0-beta)*t_+beta*T/m_)
            ang = [th[0]]
            for t_ in nouv: ang.append(ang[-1]+t_)
            Q = [F[r0]]
            for q in range(len(ang)): Q.append(add(Q[-1], (Lq[q]*math.cos(ang[q]), Lq[q]*math.sin(ang[q]))))
            v0, v1 = sub(Q[-1], F[r0]), sub(F[r1], F[r0])     # (la similitude qui recale la fin de la zone)
            n0 = norm(v0)
            if n0 < 1e-9: continue
            sc = norm(v1)/n0; al = math.atan2(v1[1], v1[0])-math.atan2(v0[1], v0[0]); ca, sa = math.cos(al), math.sin(al)
            for q in range(1, len(Q)-1):
                d_ = sub(Q[q], F[r0]); F[r0+q] = add(F[r0], (sc*(ca*d_[0]-sa*d_[1]), sc*(sa*d_[0]+ca*d_[1])))
                touches.add(r0+q)
            vu = True
            break                                      # (les virages ont changé : on recompte)
        if not vu: break
    return F, touches


def _lisser_rail(rail, closed, tol):
    """LA PASSE AU PROPRE d'un bord (retour : « c'est comme un croquis, il faut repasser par-dessus au propre ») : les
    points et les tangentes du bord restent où ils sont ; seules les longueurs des poignées changent, pour que la
    COURBURE se raccorde d'un morceau au suivant (G2) là où le bord est lisse. Ajusté morceau par morceau, chaque bord
    avait la bonne direction aux nœuds mais pas la même courbure de part et d'autre : une petite cassure que l'œil lit
    (la boucle du e, le dos du S, la panse du g). Moindres carrés (Gauss-Newton) : les sauts de courbure, plus l'écart
    aux poignées d'origine ; chaque poignée bougée d'au plus tol/0,44 (le bord, d'au plus tol unités), et jamais au-delà
    du croisement des tangentes ni sous 0,12 corde. Même nombre de points : les masters restent compatibles."""
    import numpy as np
    n = len(rail)
    if n < 2 or any(s_[0] != 'C' for s_ in rail): return rail
    P0 = [s_[1] for s_ in rail]; P3 = [s_[4] for s_ in rail]
    t0, t3, a0, b0, ch = [], [], [], [], []
    for s_ in rail:
        c_ = dist(s_[1], s_[4]); ch.append(max(c_, 1e-6))
        a_, b_ = dist(s_[1], s_[2]), dist(s_[3], s_[4])
        if a_ < 1e-6 or b_ < 1e-6 or c_ < 3.0: return rail       # (une poignée nulle, un morceau minuscule : tel quel)
        t0.append(unit(sub(s_[2], s_[1]))); t3.append(unit(sub(s_[4], s_[3]))); a0.append(a_); b0.append(b_)
    C0 = [cross(t0[i], sub(P3[i], P0[i])) for i in range(n)]
    S0 = [cross(t0[i], t3[i]) for i in range(n)]
    C1 = [cross(t3[i], sub(P0[i], P3[i])) for i in range(n)]
    S1 = [cross(t3[i], t0[i]) for i in range(n)]
    noeuds = []                                       # (i, j) : la fin du morceau i et le début du morceau j, lisses
    for i in range(n if closed else n-1):
        j = (i+1) % n
        if dot(t3[i], t0[j]) > math.cos(math.radians(3.0)): noeuds.append((i, j))
    if not noeuds: return rail
    x0 = np.array([v for i in range(n) for v in (a0[i], b0[i])])
    lo = np.empty(2*n); hi = np.empty(2*n); d_ = tol/0.444
    for i in range(n):
        lim_a = lim_b = ch[i]
        den = S0[i]
        if abs(den) > 1e-6:                           # (pas au-delà du croisement des tangentes, pour un arc d'un sens)
            r_ = sub(P3[i], P0[i]); la = cross(r_, t3[i])/den; lb = cross(t0[i], r_)/den
            if la > -0.5 and lb > -0.5: lim_a, lim_b = max(la, 0.0), max(lb, 0.0)
        for k, (v, lim) in enumerate(((a0[i], lim_a), (b0[i], lim_b))):
            lo_ = min(v, max(0.12*ch[i], v-d_))       # (une poignée déjà hors bornes peut rester où elle est)
            hi_ = max(v, min(lim, v+d_)) if lim > 0 else v+d_
            lo[2*i+k], hi[2*i+k] = lo_, max(lo_, hi_)
    x = np.clip(x0.copy(), lo, hi); L = 100.0; mu = 0.15
    for _ in range(10):
        a, b = x[0::2], x[1::2]
        k0 = (2.0/3.0)*(np.array(C0)-b*np.array(S0))/a**2
        k1 = (2.0/3.0)*(np.array(C1)+a*np.array(S1))/b**2
        m = len(noeuds); r = np.zeros(m+2*n); J = np.zeros((m+2*n, 2*n))
        for q, (i, j) in enumerate(noeuds):
            r[q] = L*(k1[i]-k0[j])
            J[q, 2*i] += L*(2.0/3.0)*S1[i]/b[i]**2; J[q, 2*i+1] += L*(-2.0*k1[i]/b[i])
            J[q, 2*j] -= L*(-2.0*k0[j]/a[j]); J[q, 2*j+1] -= L*(-(2.0/3.0)*S0[j]/a[j]**2)
        for k in range(2*n):
            r[m+k] = mu*(x[k]-x0[k])/ch[k//2]*L/10.0; J[m+k, k] = mu/ch[k//2]*L/10.0
        g_ = J.T@r; H_ = J.T@J+1e-9*np.eye(2*n)
        try: dx = np.linalg.solve(H_, -g_)
        except np.linalg.LinAlgError: break
        xn = np.clip(x+dx, lo, hi)
        if np.max(np.abs(xn-x)) < 1e-4: x = xn; break
        x = xn
    out = []
    for i in range(n):
        s_ = ('C', P0[i], add(P0[i], mul(t0[i], float(x[2*i]))), sub(P3[i], mul(t3[i], float(x[2*i+1]))), P3[i])
        if _inflexions(s_) > _inflexions(rail[i]): s_ = rail[i]   # (jamais une vague de plus : ce morceau reste tel quel)
        out.append(s_)
    return out


def _inflexions(s_):
    """Le nombre de changements de sens de virage à l'intérieur d'une cubique ('C', P0, P1, P2, P3)."""
    P0, P1, P2, P3 = s_[1:]
    d1 = lambda t: tuple(3*((1-t)**2*(P1[k]-P0[k])+2*(1-t)*t*(P2[k]-P1[k])+t*t*(P3[k]-P2[k])) for k in (0, 1))
    d2 = lambda t: tuple(6*((1-t)*(P2[k]-2*P1[k]+P0[k])+t*(P3[k]-2*P2[k]+P1[k])) for k in (0, 1))
    ks = [cross(d1(t), d2(t)) for t in (j/16 for j in range(1, 16))]
    m = max(abs(k) for k in ks) or 1.0
    return sum(1 for a, b in zip(ks, ks[1:]) if a*b < 0 and max(abs(a), abs(b)) > 0.02*m)


def _table_longueur(seg, n=24):
    """La longueur relative (0 à 1) d'un segment du squelette, aux paramètres t = k/n."""
    if seg[0] == 'L': return None
    from pen import bez
    pts = [bez(seg[1:], k/n) for k in range(n+1)]; cum = [0.0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1]+dist(a, b))
    L = cum[-1] or 1.0
    return [c/L for c in cum]


def _u_longueur(tab, t):
    """La part de longueur parcourue au paramètre t (interpolée dans la table ; une droite : t)."""
    if tab is None: return t
    n = len(tab)-1; x = t*n; k = min(n-1, max(0, int(x))); f = x-k
    return tab[k]+(tab[k+1]-tab[k])*f


def _stroke_lisse(self, sk):
    """Les bords d'un trait à largeur variable, LISSES (plume à pression lissée, sk.lisse) : la largeur est une fonction
    continue le long du trait (interpolation d'Hermite des largeurs aux nœuds, pentes d'une parabole par trois nœuds :
    jamais nulles par accident entre deux nœuds presque égaux), chaque bord est calculé point par point (le point du
    squelette, décalé de la demi-largeur sur la normale), puis ajusté par UNE cubique par segment du squelette, de
    tangentes communes aux nœuds. Avant, un segment droit avait un bord droit (une facette à chaque nœud où la largeur
    change) et la pente de la largeur, mise à zéro au moindre plat, faisait des paliers : des bords « pas lisses ».
    Même nombre de segments à toutes les graisses : les masters restent compatibles."""
    segs = list(sk.segs); n = len(segs); closed = sk.closed
    m = n if closed else n+1
    Ls = [max(1e-6, seg_len(s_)) for s_ in segs]
    nx = (lambda i: (i+1) % n) if closed else (lambda i: i+1)

    def pentes(W):
        return _pentes_monotones(W, Ls, closed, n, m)
    # (sk.ws_g / sk.ws_d : la largeur vue de chaque côté — deux fois la demi-largeur à gauche, à droite du tracé — quand
    # un bord porte seul un allègement ; sinon les deux valent sk.ws)
    Wg = (list(getattr(sk, 'ws_g', None) or sk.ws)+[sk.ws[-1]]*m)[:m]
    Wd = (list(getattr(sk, 'ws_d', None) or sk.ws)+[sk.ws[-1]]*m)[:m]
    W = (list(sk.ws)+[sk.ws[-1]]*m)[:m]
    Pg, Pd = pentes(Wg), pentes(Wd)

    long_ = bool(getattr(sk, 'au_propre', None))              # (la passe au propre : la largeur suit la LONGUEUR)
    tabs = [_table_longueur(s_) for s_ in segs] if long_ else None

    def bord(i, t, sg):                                       # (point du bord, dérivée en t) ; sg = +1 gauche, -1 droite
        Wx, Px = (Wg, Pg) if sg > 0 else (Wd, Pd)
        s_ = segs[i]; P, d1, d2 = _seg_d(s_, t); v = norm(d1); T = (d1[0]/v, d1[1]/v); nn = left(T)
        k = cross(d1, d2)/v**3
        w0, w1 = Wx[i], Wx[nx(i)]; m0, m1 = Px[i]*Ls[i], Px[nx(i)]*Ls[i]
        if long_:
            # LA LARGEUR, FONCTION DE LA LONGUEUR DU TRAIT (règle 67 ; comme PowerStroke d'Inkscape, qui interpole ses
            # largeurs sur la longueur du chemin) : mêmes largeurs et mêmes pentes aux nœuds, mais réparties selon la
            # longueur parcourue, pas selon le paramètre t — sur une cubique, t ne court pas régulièrement : la largeur
            # s'y pressait ou s'y étirait, et le bord ondulait. Mesuré à 700 : vagues visibles 368 -> 338, inflexions
            # 287 -> 198. (Essai écarté : une QUINTIQUE, de dérivée seconde continue, comme la proposition W3C des
            # traits à largeur variable — la largeur ondulait entre les nœuds : 596 vagues.)
            u = _u_longueur(tabs[i], t); du = v/Ls[i]; u2, u3_ = u*u, u**3
            h = (2*u3_-3*u2+1)*w0+(u3_-2*u2+u)*m0+(-2*u3_+3*u2)*w1+(u3_-u2)*m1
            hu = (6*u2-6*u)*w0+(3*u2-4*u+1)*m0+(-6*u2+6*u)*w1+(3*u2-2*u)*m1
            ht = hu*du
        else:
            t2, t3 = t*t, t*t*t
            h = (2*t3-3*t2+1)*w0+(t3-2*t2+t)*m0+(-2*t3+3*t2)*w1+(t3-t2)*m1
            ht = (6*t2-6*t)*w0+(3*t2-4*t+1)*m0+(-6*t2+6*t)*w1+(3*t2-2*t)*m1
        d = sg*max(0.0, h)/2; dt = sg*ht/2
        E = add(P, mul(nn, d)); dE = add(mul(T, v*(1.0-k*d)), mul(nn, dt))
        return E, dE

    N = 8
    rails = []
    for sg in (-1, +1):
        pts = [[bord(i, j/N, sg)[0] for j in range(N+1)] for i in range(n)]
        for i in range(n if closed else n-1):                 # un seul point par nœud, commun aux deux segments
            j = (i+1) % n; M = mul(add(pts[i][-1], pts[j][0]), 0.5); pts[i][-1] = M; pts[j][0] = M
        refaits = set()
        if getattr(sk, 'au_propre', None):                    # (la passe au propre : un bord sans vague)
            F = [pts[0][0]]+[p for i in range(n) for p in pts[i][1:]]
            fixes = {N*k for k in (getattr(sk, 'ancres_idx', ()) or ())}
            if not closed: fixes |= {0, len(F)-1}
            F, tch = _bord_sans_vagues(F, fixes, N)
            if tch:
                for i in range(n): pts[i] = F[N*i:N*i+N+1]
                refaits = {min(n-1, q//N) for q in tch} | {max(0, (q-1)//N) for q in tch}
        out = []
        for i in range(n):
            Q = pts[i]
            # les tangentes aux nœuds, prises SUR LE BORD (les points voisins de part et d'autre du nœud) : la formule
            # analytique déraillait près d'une poignée nulle du squelette (une poignée de 194 u, une pointe dans la
            # boucle du l). Aux bouts d'un trait ouvert : la parabole par les trois premiers points.
            if closed or i > 0: u0 = _tangente_3(pts[(i-1) % n][-2], Q[0], Q[1])
            else: u0 = unit(add(add(mul(Q[0], -3), mul(Q[1], 4)), mul(Q[2], -1)))
            if closed or i < n-1: u3 = _tangente_3(Q[-2], Q[-1], pts[(i+1) % n][1])
            else: u3 = unit(add(add(mul(Q[-1], 3), mul(Q[-2], -4)), Q[-3]))
            ch = dist(Q[0], Q[-1])
            c_ = _cubique_kurbo(bord, i, sg, Q[0], Q[-1], u0, u3) if (_KB is not None and i not in refaits) else None
            out.append(c_ or _cubique_moindres_carres(Q, u0, u3, ch/3, ch/3))
        rails.append(out)
    tol = getattr(sk, 'au_propre', None)               # (la passe au propre : les courbures raccordées, voir _lisser_rail)
    if tol: rails = [_lisser_rail(r_, closed, tol) for r_ in rails]
    self.R, self.L = rails
    if closed:
        self.contours = [_contour(self.R), _contour([_rev(s_) for s_ in reversed(self.L)])]
        self.ends = []; return
    self.contours = [_contour(self.R+[_rev(s_) for s_ in reversed(self.L)])]
    self.ends = [(self.R[0][1], self.L[0][1]), (self.R[-1][-1], self.L[-1][-1])]
    self.w0, self.w1 = W[0], W[-1]


def _stroke_variable(self, sk, cut0, cut1):
    if getattr(sk, 'lisse', False) and cut0 is None and cut1 is None and not any(sk.meta or []):
        return _stroke_lisse(self, sk)
    global _SMOOTH
    old = _SMOOTH; _SMOOTH = bool(getattr(sk, 'smooth', False))
    try: _stroke_variable_(self, sk, cut0, cut1)
    finally: _SMOOTH = old


def _stroke_variable_(self, sk, cut0, cut1):
    segs = list(sk.segs); n = len(segs); W = list(sk.ws); closed = sk.closed; meta = sk.meta
    S = node_slopes(segs, W, closed, meta); nx = (lambda i: (i+1) % n) if closed else (lambda i: i+1)
    self.R, self.L = [], []; sR, sL = [], []
    for i, s_ in enumerate(segs):
        mt = meta[i]
        if mt and mt[0] == 'oval':
            r_, l_ = oval_rails(mt[1], sk.tf); sR.append(None); sL.append(None)
        else:
            dm = mt[1]/2 if mt else None
            r_ = offset_var(s_, -W[i]/2, -W[nx(i)]/2, -S[i]/2, -S[nx(i)]/2, None if dm is None else -dm)
            l_ = offset_var(s_, +W[i]/2, +W[nx(i)]/2, +S[i]/2, +S[nx(i)]/2, dm)
            sR.append(('var', -W[i]/2, -W[nx(i)]/2, -S[i]/2, -S[nx(i)]/2, None if dm is None else -dm))
            sL.append(('var', +W[i]/2, +W[nx(i)]/2, +S[i]/2, +S[nx(i)]/2, dm))
        self.R.append(r_); self.L.append(l_)
    self.R = repair_rail(self.R, segs, sR, closed); self.L = repair_rail(self.L, segs, sL, closed)
    for side in (self.R, self.L):                             # les bords se suivent exactement d'un segment au suivant
        for i in range(n if closed else n-1):
            j = (i+1) % n; a_ = side[i]; b_ = side[j]
            gap = dist(a_[-1], b_[1])                           # toujours recoller : sinon un point de plus apparaît à
            self.gap = max(getattr(self, 'gap', 0.0), gap)      # certaines graisses et la structure change
            side[j] = (b_[0], a_[-1])+tuple(b_[2:])
    if closed:
        self.contours = [_contour(self.R), _contour([_rev(s_) for s_ in reversed(self.L)])]
        self.ends = []; return
    for cut, idx, end in ((cut0, 0, 0), (cut1, n-1, 1)):
        if cut is None: continue
        if segs[idx][0] != 'L':
            raise ValueError('coupe sur repère : le trait doit finir par un segment droit (sinon coupe perpendiculaire)')
        for side in (self.R, self.L):
            s_ = side[idx]; d = sub(s_[2], s_[1])
            x = line_x(s_[1], d, cut[0], cut[1])
            if x is not None:
                side[idx] = ('L', x, s_[2]) if end == 0 else ('L', s_[1], x)
    self.contours = [_contour(self.R+[_rev(s_) for s_ in reversed(self.L)])]
    self.ends = [(self.R[0][1], self.L[0][1]), (self.R[-1][-1], self.L[-1][-1])]
    self.w0, self.w1 = W[0], W[-1]


Stroke._variable = _stroke_variable


class Line:
    """Trait DROIT : un quadrilatère. corners = [R0, R1, L1, L0] (anti-horaire)."""

    def __init__(self, a, b, w0, w1=None, cut0=None, cut1=None):
        w1 = w0 if w1 is None else w1
        d = unit(sub(b, a)); n = left(d)
        r0, r1 = sub(a, mul(n, w0/2)), sub(b, mul(n, w1/2))
        l0, l1 = add(a, mul(n, w0/2)), add(b, mul(n, w1/2))
        dr, dl = sub(r1, r0), sub(l1, l0)
        self.a, self.b, self.d, self.n, self.w = a, b, d, n, w0
        self.rline, self.lline, self.cline = (r0, unit(dr)), (l0, unit(dl)), (a, d)
        R0 = line_x(r0, dr, cut0[0], cut0[1]) if cut0 else r0
        L0 = line_x(l0, dl, cut0[0], cut0[1]) if cut0 else l0
        R1 = line_x(r0, dr, cut1[0], cut1[1]) if cut1 else r1
        L1 = line_x(l0, dl, cut1[0], cut1[1]) if cut1 else l1
        self.corners = [R0, R1, L1, L0]

    def xat(self, y, which='c'):
        """x du bord gauche ('w'est), droit ('e'st) ou de l'axe ('c') à la hauteur y (espace final)."""
        xs = []
        for p, d in (self.rline, self.lline, self.cline):
            xs.append(p[0]+(y-p[1])*d[0]/d[1])
        return min(xs[:2]) if which == 'w' else max(xs[:2]) if which == 'e' else xs[2]

    def side(self, which):
        """Bord du trait côté ouest/est ('w','e') ou nord/sud ('n','s') : (point, direction), espace final."""
        m = mul(add(self.a, self.b), 0.5)
        def pos(L):
            p, d = L
            if which in 'we':
                return p[0]+(m[1]-p[1])*d[0]/d[1]
            return p[1]+(m[0]-p[0])*d[1]/d[0]
        pick = min if which in 'ws' else max
        return pick((self.rline, self.lline), key=pos)


def oval_contour(c, r, k=KC):
    """Point rond (non penché) autour du centre final c."""
    cx, cy = c
    q = [_quadrant(cx, cy, r, r, k, i) for i in range(4)]
    return _contour([('C',)+p for p in q])


# ----------------------------------------------------------------------------- soudure des traits droits
def area(pts):
    return sum(pts[i][0]*pts[(i+1) % len(pts)][1]-pts[(i+1) % len(pts)][0]*pts[i][1] for i in range(len(pts)))/2


def _union(polys):
    """Union de polygones (pathops), pour APPRENDRE une topologie ou VÉRIFIER une surface. Jamais pour dessiner."""
    import pathops
    from fontTools.pens.recordingPen import RecordingPen
    path = pathops.Path()
    for pts in polys:
        if area(pts) < 0: pts = pts[::-1]
        path.moveTo(*pts[0])
        for p in pts[1:]: path.lineTo(*p)
        path.close()
    path.fillType = pathops.FillType.WINDING
    res = pathops.simplify(path, fix_winding=True)
    rec = RecordingPen(); res.draw(rec)
    out, cur = [], []
    for op, args in rec.value:
        if op in ('moveTo', 'lineTo'): cur.append(args[0])
        elif op in ('closePath', 'endPath'):
            if len(cur) > 2 and dist(cur[0], cur[-1]) < 1e-6: cur = cur[:-1]
            if len(cur) > 2: out.append(cur)
            cur = []
        else: return None
    if not out: return None
    if area(max(out, key=lambda c: abs(area(c)))) < 0:
        out = [c[::-1] for c in out]
    return out


def weld_learn(polys):
    """Soude des polygones et renvoie la RECETTE de chaque sommet du résultat :
    ('v', i, j) = sommet j du polygone i ; ('x', i, a, k, b) = croisement des arêtes a de i et b de k."""
    res = _union(polys)
    if res is None: return None
    edges = [(i, a, pts[a], pts[(a+1) % len(pts)]) for i, pts in enumerate(polys) for a in range(len(pts))]
    topo = []
    for cont in res:
        m = len(cont); labels = []
        for j, p in enumerate(cont):
            a, b = cont[j-1], cont[(j+1) % m]
            if abs(cross(sub(p, a), sub(b, p))) < 1e-3*max(1.0, dist(a, p)*dist(p, b)): continue   # point aligné : inutile
            lab = None
            for i, pts in enumerate(polys):
                for v, q in enumerate(pts):
                    if dist(p, q) < 0.03: lab = ('v', i, v); break
                if lab: break
            if lab is None:
                for e1 in range(len(edges)):
                    i, ea, p1, p2 = edges[e1]
                    for e2 in range(e1+1, len(edges)):
                        k, eb, q1, q2 = edges[e2]
                        if k == i: continue
                        x = line_x(p1, sub(p2, p1), q1, sub(q2, q1))
                        if x is not None and dist(x, p) < 0.03: lab = ('x', i, ea, k, eb); break
                    if lab: break
            if lab is None: return None
            labels.append(lab)
        if len(labels) < 3: return None
        topo.append(labels)
    return topo


def weld_apply(topo, polys):
    out = []
    for labels in topo:
        pts = []
        for lab in labels:
            if lab[0] == 'v': pts.append(polys[lab[1]][lab[2]])
            else:
                _, i, a, k, b = lab
                A, B = polys[i], polys[k]
                x = line_x(A[a], sub(A[(a+1) % len(A)], A[a]), B[b], sub(B[(b+1) % len(B)], B[b]))
                if x is None: return None
                pts.append(x)
        out.append(pts)
    return out


def weld_ok(welded, polys, tol=0.004):
    """La soudure rejouée a-t-elle la même surface que la vraie union ? (sinon la topologie a changé)"""
    ref = _union(polys)
    if ref is None or welded is None: return False
    a, b = sum(area(c) for c in ref), sum(area(c) for c in welded)
    return abs(a-b) <= tol*abs(a)+2 and len(ref) == len(welded)


def poly_contour(pts):
    return (pts[0], [('l', p) for p in pts[1:]]+[('l', pts[0])])


def flat(contour, n=8):
    """Contour -> liste de points (courbes échantillonnées)."""
    s, segs = contour; pts = [s]; cur = s
    for g in segs:
        if g[0] == 'l': pts.append(g[1]); cur = g[1]
        else:
            P = (cur, g[1], g[2], g[3])
            for i in range(1, n+1): pts.append(bez(P, i/n))
            cur = g[3]
    if dist(pts[0], pts[-1]) < 1e-7: pts = pts[:-1]
    return pts
