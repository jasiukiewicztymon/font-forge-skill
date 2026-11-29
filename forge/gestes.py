"""gestes.py — deux outils d'écriture pour la forge, à côté de la plume ronde (pen.Stroke) :

  * la PLUME PLATE (calame) : Nib + NibStroke. Le bec est une ellipse très aplatie, tenue toujours sous le même angle,
    qui glisse le long du geste sans tourner. Le bord du trait est la trace exacte de ce bec : plein quand le geste
    traverse le bec, délié quand il file le long du bec, et les bouts sont taillés tout seuls dans l'angle du bec.
    Un bord par segment du squelette : la structure est la même à toutes les graisses.
  * le PINCEAU : flow / geste. Un geste lisse dont chaque nœud porte sa largeur (pression), avec des bouts coupés en
    biais ou effilés en pointe.
"""
import math
import glyphs as G0
from glyphs import F
from pen import (Sk, Stroke, unit, sub, add, mul, left, dot, cross, dist, norm, bez, dbez, split, KC, oval_contour, flat,
                 _contour, _rev, _tan, _handles, _check_smooth, repair_rail)


class Nib:
    """Bec elliptique : demi-largeur a (le long du bec), demi-épaisseur b (en travers), angle du bec en degrés."""

    def __init__(self, a, b, deg):
        self.a, self.b, self.deg = float(a), float(b), float(deg)
        r = math.radians(deg); self.v = (math.cos(r), math.sin(r)); self.u = left(self.v)

    def sup(self, n):
        """Point du bec le plus avancé dans la direction n (n unitaire) : c'est lui qui trace le bord."""
        x, y = dot(n, self.v), dot(n, self.u)
        h = math.sqrt(self.a*self.a*x*x+self.b*self.b*y*y)
        return add(mul(self.v, self.a*self.a*x/h), mul(self.u, self.b*self.b*y/h))

    def half(self, d):
        """Demi-épaisseur d'un trait tracé dans la direction d."""
        n = left(unit(d)); x, y = dot(n, self.v), dot(n, self.u)
        return math.sqrt(self.a*self.a*x*x+self.b*self.b*y*y)


class NibStroke:
    """Trait à la plume plate. .R / .L = bords droit et gauche, .contours, .ends (bouts : coin droit, coin gauche)."""

    SUB = 4

    def __init__(self, sk, nib, sub=None):
        _check_smooth(sk.segs, sk.closed)
        sub = sub or self.SUB
        segs = []
        for s_ in sk.segs:                                    # chaque courbe est coupée en `sub` avant d'être épaissie :
            if s_[0] == 'C':                                  # près d'un délié, le point de contact court le long du bec
                rest = s_[1:]
                for i in range(sub-1):
                    A, rest = split(rest, 1.0/(sub-i)); segs.append(('C',)+A)
                segs.append(('C',)+tuple(rest))
            else: segs.append(s_)
        n = len(segs); closed = sk.closed; self.err = 0.0
        self.R, self.L, fR, fL = [], [], [], []
        for s_ in segs:
            for sg, rail, fns in ((-1.0, self.R, fR), (1.0, self.L, fL)):
                f, r = self._rail(s_, sg, nib); rail.append(r); fns.append(f)
        self.R = repair_rail(self.R, segs, fR, closed); self.L = repair_rail(self.L, segs, fL, closed)
        for side in (self.R, self.L):                         # les bords se suivent exactement d'un segment au suivant
            for i in range(n if closed else n-1):
                j = (i+1) % n; side[j] = (side[j][0], side[i][-1])+tuple(side[j][2:])
        if closed:                                            # squelette anti-horaire : bord droit = extérieur
            self.contours = [_contour(self.R), _contour([_rev(s_) for s_ in reversed(self.L)])]
            self.ends = []; return
        self.contours = [_contour(self.R+[_rev(s_) for s_ in reversed(self.L)])]
        self.ends = [(self.R[0][1], self.L[0][1]), (self.R[-1][-1], self.L[-1][-1])]

    def _rail(self, s, sg, nib):
        if s[0] == 'L':
            off = mul(nib.sup(left(unit(sub(s[2], s[1])))), sg)
            return (lambda t: None), ('L', add(s[1], off), add(s[2], off))
        P = s[1:]
        f = lambda t: add(bez(P, t), mul(nib.sup(left(_tan(P, t))), sg))
        Q0, Q3, M = f(0.0), f(1.0), f(0.5); D0, D3 = _tan(P, 0.0), _tan(P, 1.0)
        a, b = _handles(Q0, Q3, D0, D3, M, dist(P[0], P[1]), dist(P[2], P[3]))
        r = ('C', Q0, add(Q0, mul(D0, a)), sub(Q3, mul(D3, b)), Q3)
        for t in (0.25, 0.75):                                # écart entre le bord posé et la vraie trace du bec
            q = f(t); self.err = max(self.err, min(dist(q, bez(r[1:], t+k/40.0)) for k in range(-6, 7)))
        return f, r


def largeur(st, segs):
    """Plus grande largeur RÉELLE d'un trait de pinceau : distance entre ses deux bords, mesurée en travers du geste
    (là où la perpendiculaire au squelette rencontre bien les deux bords — pas dans une tête coupée en biais)."""
    pt = lambda s, t: bez(s[1:], t) if s[0] == 'C' else add(s[1], mul(sub(s[2], s[1]), t))
    worst = 0.0
    for s, r_, l_ in zip(segs, st.R, st.L):
        for t in (0.2, 0.5, 0.8):
            P = pt(s, t); T = _tan(s[1:], t) if s[0] == 'C' else unit(sub(s[2], s[1])); hit = []
            for rail in (r_, l_):
                q = min((pt(rail, k/32.0) for k in range(33)), key=lambda q_: abs(dot(sub(q_, P), T)))
                if abs(dot(sub(q, P), T)) < 2.5: hit.append(q)
            if len(hit) == 2: worst = max(worst, dist(hit[0], hit[1]))
    return worst


class Ctx(G0.Ctx):
    def __init__(self, P, w, slant=0.0):
        super().__init__(P, w, slant)
        self.brush_asked, self.brush_over, self.brush_seen = [], [], (0.0, '')
        self.trait_rules = bool(P.get('trait_rules')); self.trait_bad = []

    def glyph(self, name, uni=None, case='lc', sb=('S', 'S'), ax=None, lref=None):
        g = GGlyph(self, name, uni, case, sb, ax, lref)
        self.glyphs[name] = g
        return g


def rot(v, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (v[0]*c-v[1]*s, v[0]*s+v[1]*c)


class GGlyph(G0.Glyph):
    def sk(self):
        s = Sk(self.f); s.smooth = bool(self.C.P.get('smooth_handles')); return s

    # ------------------------------------------------------------------ plume plate
    def nib(self, sk, hide='', nib=None):
        st = NibStroke(sk, nib or self.C.nib)
        self.curves += st.contours; self.skel += list(sk.segs)
        self.parts.append(('curve', st.contours, [st.ends[int(k)] for k in hide]))
        self.C.nib_err = max(getattr(self.C, 'nib_err', 0.0), st.err)
        return st

    def pl(self, pts, closed=False, hide=''):
        """Geste à la plume : nœuds (point, direction[, tension]) ; entre deux nœuds, une courbe qui part et arrive
        dans les directions données. Deux nœuds alignés sur leur direction commune donnent une droite."""
        P = [(p, unit(d), (t[0] if t else 0.36)) for p, d, *t in pts]
        sk = self.sk().move(*P[0][0])
        for (pa, ua, ta), (pb, ub, tb) in list(zip(P, P[1:]))+([(P[-1], P[0])] if closed else []):
            ch = sub(pb, pa); L = norm(ch)
            if abs(cross(ua, ub)) < 1e-6 and abs(cross(ua, ch)) < 1e-6*max(L, 1.0): sk.line(*pb)
            else: sk.curve(add(pa, mul(ua, ta*L)), sub(pb, mul(ub, tb*L)), pb)
        if closed: sk.close()
        return self.nib(sk, hide)

    def pose(self, p, nib=None):
        """Empreinte du bec posé au point p. À un sommet où deux traits se rejoignent (V, A, N...), chacun finit par
        sa propre taille en biais ; l'empreinte du bec, qui les contient toutes, fait la jonction."""
        nb = nib or self.C.nib; c = self.f(p); v, u = mul(nb.v, nb.a), mul(nb.u, nb.b); k = KC
        P = [add(c, v), add(c, u), sub(c, v), sub(c, u)]
        ct = (P[0], [('c', add(P[0], mul(u, k)), add(P[1], mul(v, k)), P[1]), ('c', sub(P[1], mul(v, k)), add(P[2], mul(u, k)), P[2]),
                     ('c', sub(P[2], mul(u, k)), sub(P[3], mul(v, k)), P[3]), ('c', add(P[3], mul(v, k)), sub(P[0], mul(u, k)), P[0])])
        self.curves.append(ct); self.parts.append(('curve', [ct], []))

    def forme(self, start, segs):
        """Forme libre fermée à bords courbes (sens anti-horaire) : [('c', c1, c2, p) | ('l', p)]. Pour les rares
        formes qui ne sont pas la trace d'un outil (la queue d'une virgule)."""
        f = self.f
        ct = (f(start), [(s[0],)+tuple(f(p) for p in s[1:]) for s in segs])
        self.curves.append(ct); self.parts.append(('curve', [ct], []))
        return ct

    def losange(self, cx, cy, s, deg=45.0):
        """Point en losange (nuqta) : la marque que laisse le calame en avançant de sa propre largeur."""
        self.poly([add((cx, cy), rot(v, deg)) for v in ((-s/2, -s/2), (s/2, -s/2), (s/2, s/2), (-s/2, s/2))])

    # ------------------------------------------------------------------ pinceau
    def cutd(self, p, deg):
        """Coupe passant par p, le long de la direction `deg` (degrés)."""
        return (self.f(p), (math.cos(math.radians(deg)), math.sin(math.radians(deg))))

    def path(self, nodes, c0=None, c1=None, hide='', ondule=False, lie=''):
        """Geste libre : [(x, y, w), puis (x, y, w) = droite, ou ((c1), (c2), (x, y), w) = courbe]."""
        if getattr(self.C, 'trait_rules', False): self._regles_du_trait(nodes, ondule, lie)
        wmax = getattr(self.C, 'wmax', None)                  # pinceau : aucune pression ne dépasse la largeur du pinceau
        cap = (lambda w: min(w, wmax)) if wmax else (lambda w: w)
        if wmax and max(it[-1] for it in nodes) > wmax+0.01: self.C.brush_asked.append(self.name)
        sk = self.sk(); x, y, w = nodes[0]; sk.move(x, y, cap(w))
        for it in nodes[1:]:
            if len(it) == 3: sk.line(it[0], it[1], cap(it[2]))
            else: sk.curve(it[0], it[1], it[2], cap(it[3]))
        st = self.stroke(sk, None, c0, c1, hide)
        if wmax:
            seen = largeur(st, sk.segs)
            if seen > self.C.brush_seen[0]: self.C.brush_seen = (seen, self.name)
            if seen > wmax*1.03+1.0: self.C.brush_over.append((self.name, seen))
        return st

    def cale(self, fn, target, which='min'):
        """Trace un geste (fn(dy) le trace décalé de dy), mesure son point le plus bas (ou le plus haut) et le retrace
        pour que ce point tombe pile sur `target` : le ventre d'un pied de pinceau ne se calcule pas de tête."""
        n = (len(self.curves), len(self.parts), len(self.skel), len(self.lines)); dy = 0.0; out = None
        for i in range(3):
            del self.curves[n[0]:], self.parts[n[1]:], self.skel[n[2]:], self.lines[n[3]:]
            out = fn(dy)
            if i == 2: break
            ys = [p[1] for c in self.curves[n[0]:] for p in flat(c, 12)]
            dy += target-(min(ys) if which == 'min' else max(ys))
        return out

    def _regles_du_trait(self, nodes, ondule, lie=''):
        """Équilibre d'un trait (règles de lisibilité, voir check.py : TRAIT) :
          - un trait DROIT garde sa graisse (elle ne varie pas de plus de 30 % d'un bout à l'autre) ;
          - aucun trait ne finit en pointe ni ne devient un cheveu (jamais moins de 30 % du pinceau) ;
          - une fin de trait n'ondule pas : son dernier virage tourne dans le même sens que le précédent ;
          - une fin de courbe visible reste sur son arc : la corde fait le même angle avec ses deux tangentes
            (à 15° près : un quart d'ovale passe, un plat suivi d'un coude ne passe pas). `lie` nomme les bouts
            ('0', '1') qui ne sont pas des fins mais des jonctions : leur direction est imposée par le trait rejoint."""
        C = self.C; ws = [it[-1] for it in nodes]; ref = getattr(C, 'wmax', None) or max(ws)
        pts = [nodes[0][:2]]; turns = []
        for it in nodes[1:]:
            p0 = pts[-1]
            if len(it) == 3: pts.append(it[:2]); continue
            c1_, c2_, p3 = it[0], it[1], it[2]; a, b = sub(c1_, p0), sub(p3, c2_)
            if norm(a) > 1e-6 and norm(b) > 1e-6:
                turns.append(math.degrees(math.asin(max(-1.0, min(1.0, cross(a, b)/(norm(a)*norm(b)))))))
            pts += [c1_, c2_, p3]
        ch = sub(pts[-1], pts[0]); L = norm(ch) or 1.0
        droit = max(abs(cross(sub(p, pts[0]), ch))/L for p in pts) < 0.6
        if droit and max(ws) > 1.30*min(ws):
            C.trait_bad.append((self.name, f'trait droit dont la graisse passe de {max(ws):.0f} à {min(ws):.0f} u'))
        if min(ws) < 0.30*ref:
            C.trait_bad.append((self.name, f'trait qui tombe à {min(ws):.0f} u (pointe ou cheveu), pour un pinceau de {ref:.0f} u'))
        anc = [nodes[0][:2]]+[it[:2] if len(it) == 3 else it[2] for it in nodes[1:]]
        ang = lambda u, v: abs(math.degrees(math.atan2(cross(u, v), u[0]*v[0]+u[1]*v[1])))
        for it, p0, w_, bout in ((nodes[-1], anc[-2], ws[-1], 1), (nodes[1], anc[0], ws[0], 0)):
            if len(it) != 4 or w_ < 0.6*ref or str(bout) in lie: continue  # seulement une fin de COURBE, visible et libre
            ch = sub(it[2], p0); al, be = ang(sub(it[0], p0), ch), ang(ch, sub(it[2], it[1]))
            if abs(al-be) > 15.0:
                C.trait_bad.append((self.name, f'fin de courbe hors de son arc (un plat puis un coude) : la corde fait '
                                               f'{(be if bout else al):.0f}° avec la fin, {(al if bout else be):.0f}° avec le virage'))
        if not ondule and len(turns) >= 2:
            for a, b in ((turns[-1], turns[-2]), (turns[0], turns[1])):
                if a*b < 0 and min(abs(a), abs(b)) > 3.0:
                    C.trait_bad.append((self.name, f'fin de trait qui ondule : le dernier virage repart dans l\'autre sens ({b:+.0f}° puis {a:+.0f}°)'))
                    break

    def flow(self, pts, c0=None, c1=None, lead=9.0, hide='', point=None, ondule=False, lie=''):
        """Geste lisse au pinceau : nœuds (point, direction, largeur[, tension]). Quand un bout est coupé en biais
        (c0, c1), il commence par un tronçon droit qui déborde de part et d'autre du nœud : la coupe doit tomber tout
        entière sur du droit."""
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
        if point and c1 is None:                              # pointe : le trait finit droit, effilé en lame
            p, u = P[-1][0], P[-1][1]; q = add(p, mul(u, point)); nodes.append((q[0], q[1], 3.0))
        return self.path(nodes, c0, c1, hide, ondule, lie)

    def geste(self, p0, p1, ws, c0=None, c1=None, bow=0.0, hide=''):
        """Trait de pinceau presque droit de p0 à p1 : largeurs [départ, milieu, arrivée] ; bow = cambrure (part de la
        longueur, + = vers la gauche du sens du tracé)."""
        d = sub(p1, p0); L = math.hypot(*d); u = unit(d); n = left(u)
        m = add(add(p0, mul(u, 0.5*L)), mul(n, bow*L))
        da = unit(add(u, mul(n, 2.0*bow))); db = unit(add(u, mul(n, -2.0*bow)))
        return self.flow([(p0, da, ws[0]), (m, u, ws[1]), (p1, db, ws[2])], c0, c1, hide=hide)

    def goutte(self, tip, c, r):
        """Point en goutte : pointe en `tip`, ventre rond de rayon r centré en c."""
        self.path([(tip[0], tip[1], 3.0), (c[0], c[1], 1.92*r)])
        self.dot(c[0], c[1], r, KC)
