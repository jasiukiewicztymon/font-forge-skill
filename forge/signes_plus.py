"""signes_plus.py — les signes que les bases ne dessinent pas encore : | [ ] { } < > ^ ~ * _ \\ $ § ¶ £ … ¡ ¿

Chaque base dessine ses lettres, ses chiffres et sa ponctuation courante avec ses outils. Ces signes-ci manquaient
partout (seule la police de code avait | [ ] { } < > ^ ~ * _ \\ $). Le moteur les ajoute à toute police dont la base
ne les dessine pas — une recette qui en dessine un l'emporte toujours —, AVEC LE TRAIT DE LA POLICE (règle 52) :

  COMPOSÉS de ce que la police a déjà dessiné, quand le signe l'est dans l'usage :
    …   trois points de la police, au pas de 2,2 points ;
    ¡ ¿ le ! et le ? retournés (un demi-tour : la pente reste), leur haut sur la hauteur d'x ;
    \\   la barre oblique en miroir dans l'espace DROIT (la pente d'une italique reste celle de la police) ;
    $   le S, et une tige qui sort de son haut et de son bas (sans traverser la lettre).
  TRACÉS avec les outils communs des bases (glyphs.Glyph : seg, stroke, poly) :
    un trait VERTICAL prend le fût (wv), un trait HORIZONTAL le délié de la police (wh : l'épaisseur du haut du o) ;
    une diagonale, une courbe passent de l'un à l'autre selon leur direction. Une linéale (wh ≈ wv) reste au trait
    constant ; une police à pleins et déliés (garalde, serif) garde son contraste ; une base à plume plate (gestes :
    encre, roseau) trace ses traits à sa plume ; la base attachée garde le plein trait (règle 61).

Mesures. Crochets, barre verticale et accolades ont l'étendue des parenthèses ; < > ~ sont centrés sur l'axe des
signes des chiffres (celui du +, règle 27) ; ^ et * sont en haut, à la capitale ; _ est sous la ligne ; § ¶ vont de la
capitale à sous la ligne ; £ est un chiffre (de la ligne à la capitale).
La grille (modulaire : Trame) n'a pas ces outils : elle est laissée telle quelle.
"""
import math
from pen import KC, flat, super_arc

COMPOSES = ['ellipsis', 'exclamdown', 'questiondown', 'backslash', 'dollar']
TRACES = ['bar', 'bracketleft', 'bracketright', 'braceleft', 'braceright', 'less', 'greater', 'asciicircum',
          'asciitilde', 'asterisk', 'underscore', 'section', 'paragraph', 'sterling']
SIGNES = TRACES+COMPOSES
UNI = dict(bar=0x7C, bracketleft=0x5B, bracketright=0x5D, braceleft=0x7B, braceright=0x7D, less=0x3C, greater=0x3E,
           asciicircum=0x5E, asciitilde=0x7E, asterisk=0x2A, underscore=0x5F, section=0xA7, paragraph=0xB6,
           sterling=0xA3, ellipsis=0x2026, exclamdown=0xA1, questiondown=0xBF, backslash=0x5C, dollar=0x24)
# check.py : (morceaux, contre-formes fermées) de chacun
FORMES = {n: ({1}, {0}) for n in TRACES+['backslash', 'dollar']}
FORMES.update(section=({1}, {1}), ellipsis=({3}, {0}), exclamdown=({2}, {0}), questiondown=({2}, {0}),
              dollar=({1}, {0, 1, 2}))   # la tige traversante ferme les panses du S, ou non, selon le S


# ----------------------------------------------------------------------------- outils
def _boite(g):
    from build import bbox, contours_of
    return bbox(contours_of(g, {}))


def _boite_droite(g, droit):
    """La boîte de l'encre redressée (espace droit) : elle, au moins, ne dépend pas de la pente."""
    pts = [droit(p) for c in _contours(g) for p in flat(c, 8)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def _contours(g):
    from build import contours_of
    return contours_of(g, {})


def _transforme(cs, f, miroir=False):
    """Contours (départ, [('l', p) | ('c', p1, p2, p3)]) passés par f ; un miroir retourne leur sens."""
    out = [(f(s), [tuple([x[0]]+[f(q) for q in x[1:]]) for x in segs]) for s, segs in cs]
    return [_retourne(c) for c in out] if miroir else out


def _retourne(c):
    s, segs = c; cur = s; items = []
    for x in segs:
        items.append((cur, x)); cur = x[-1]
    out = [('l', st) if x[0] == 'l' else ('c', x[2], x[1], st) for st, x in reversed(items)]
    return (cur, out)


def _union(cs):
    """Vraie forme (polygones extérieurs et trous) — sans importer check.py (qui importe build)."""
    import pathops
    from fontTools.pens.recordingPen import RecordingPen
    path = pathops.Path()
    for c in cs:
        pts = flat(c, 12); path.moveTo(*pts[0])
        for p in pts[1:]: path.lineTo(*p)
        path.close()
    path.fillType = pathops.FillType.WINDING
    rec = RecordingPen(); pathops.simplify(path, fix_winding=True).draw(rec)
    polys, cur = [], []
    for op, args in rec.value:
        if op in ('moveTo', 'lineTo'): cur.append(args[0])
        elif op in ('closePath', 'endPath'):
            if len(cur) > 2: polys.append(cur)
            cur = []
    return polys


def _traversees(polys, x, droit):
    """Les y où la verticale x (espace droit) traverse l'encre."""
    ys = []
    for q in polys:
        q = [droit(p) for p in q]
        for i in range(len(q)):
            (x1, y1), (x2, y2) = q[i], q[(i+1) % len(q)]
            if (x1-x)*(x2-x) < 0: ys.append(y1+(x-x1)*(y2-y1)/(x2-x1))
    return sorted(ys)


class Outil:
    """Le trait de la police, lu sur elle : fût wv, délié wh, plume plate ou non, pente (pour les composés)."""

    def __init__(self, C, gl):
        self.C = C; self.wv = float(C.w)
        t, pv = getattr(C, 't', 0.0), getattr(C, 'pivot', 0.0)
        self.droit = lambda p: (p[0]-(p[1]-pv)*t, p[1])
        self.penche = lambda p: (p[0]+(p[1]-pv)*t, p[1])
        self.t = t
        self.plume = getattr(C, 'nib', None) is not None and hasattr(gl['o'], 'nib')   # plume plate (gestes)
        wh = self.wv
        if 'o' in gl and C.P.get('recipes') != 'attachee':        # attachée : le plein trait pour les signes (règle 61)
            polys = _union(_contours(gl['o']))
            if polys:
                ext = max(polys, key=lambda q: max(p[1] for p in q))
                xt = self.droit(max(ext, key=lambda p: p[1]))[0]+0.37   # pas exactement sur un sommet du polygone
                ys = _traversees(polys, xt, self.droit)
                if len(ys) >= 4: wh = ys[-1]-ys[-2]
        # pas de seuil (un seuil franchi entre deux masters casse l'interpolation : FIDÉLITÉ) : la mesure telle quelle
        self.wh = min(wh, self.wv)
        if C.P.get('recipes') in ('serif', 'garalde') and 0 < getattr(C, 'H', 0) < self.wv:
            self.wh = float(C.H)                      # le délié de la base (linéaire en graisse ; mesuré, il bougeait)
        self.mono = self.wh == self.wv
        # le trait des SIGNES de la police (règle 52 ; une base les allège parfois : "signes_trait") : la parenthèse
        # (au milieu de sa hauteur) pour les traits verticaux, le trait d'union pour les horizontaux
        self.sv, self.sh = self.wv, self.wh
        if 'parenleft' in gl:
            polys = _union(_contours(gl['parenleft'])); x0, y0, x1, y1 = _boite(gl['parenleft'])
            xs = _traversees([[(p[1], p[0]) for p in q] for q in polys], 0.5*(y0+y1)+0.37, lambda p: p)
            if len(xs) >= 2: self.sv = min(self.wv, xs[1]-xs[0])
        if 'hyphen' in gl:
            _, y0, _, y1 = _boite(gl['hyphen']); self.sh = min(self.sv, y1-y0)
        if C.P.get('recipes') == 'attachee':           # écriture : § ¶ £ au trait constant de ses signes (règle 61)
            self.wv = self.wh = self.sh = self.sv

    def vue(self, wv, wh):
        """Le même outil, à un autre trait (celui des signes)."""
        import copy
        o = copy.copy(self); o.wv, o.wh = float(wv), float(wh); o.mono = o.wh == o.wv
        return o

    def largeur(self, d):
        """La largeur d'un trait droit de direction d : le fût s'il est vertical, le délié s'il est horizontal."""
        s = abs(d[1])/(math.hypot(*d) or 1.0)
        return self.wh+(self.wv-self.wh)*s**1.5

    def loi(self, a):
        """La largeur sur un arc d'ovale, à l'angle a (degrés) : verticale (a = 0, 180) au fût, horizontale au délié."""
        return self.wh+(self.wv-self.wh)*abs(math.cos(math.radians(a)))**1.5

    def droite(self, g, p0, p1, c0='perp', c1='perp', w=None, hide=''):
        if self.plume: return g.nib(g.sk().move(*p0).line(*p1))
        return g.seg(p0, p1, self.largeur((p1[0]-p0[0], p1[1]-p0[1])) if w is None else w, c0, c1, hide)

    def chemin(self, g, ops, hide=''):
        """Un trait courbe : ops = [('M', x, y), ('L', x, y), ('A', cx, cy, rx, ry, a0, a1)], dans l'espace droit."""
        sk = g.sk(); cur = None; d = (1.0, 0.0)
        for op in ops:
            if op[0] == 'M':
                cur = (op[1], op[2]); w0 = None
            elif op[0] == 'L':
                p = (op[1], op[2]); d = (p[0]-cur[0], p[1]-cur[1])
                if sk.cur is None: sk.move(cur[0], cur[1], None if self.plume else self.largeur(d))
                sk.line(p[0], p[1], None if self.plume else self.largeur(d)); cur = p
            else:
                _, cx, cy, rx, ry, a0, a1 = op
                P0 = super_arc(cx, cy, rx, ry, KC, a0, a1)[0][0]
                if sk.cur is None: sk.move(P0[0], P0[1], None if self.plume else self.loi(a0))
                elif cur is not None and math.hypot(P0[0]-cur[0], P0[1]-cur[1]) > 1.0:
                    sk.line(P0[0], P0[1], None if self.plume else self.loi(a0))
                if self.plume: sk.arc(cx, cy, rx, ry, a0, a1, KC)
                else: sk.arc(cx, cy, rx, ry, a0, a1, KC, wf=self.loi)   # toujours la loi (même constante) : les masters
                #                                                     gardent les mêmes nœuds (interpolation)
                cur = super_arc(cx, cy, rx, ry, KC, a0, a1)[-1][3]
        if self.plume: return g.nib(sk, hide)
        return g.stroke(sk, self.wv, None, None, hide)


# ----------------------------------------------------------------------------- les signes
def completer(C, gl):
    """Ajoute à gl les signes que la base ne dessine pas. Rend gl."""
    if not hasattr(C, 'glyph') or not all(n in gl for n in ('o', 'period', 'parenleft')): return gl
    import glyphs as G0
    if not isinstance(gl['o'], G0.Glyph): return gl                # la grille (modulaire) : ses propres outils
    O = Outil(C, gl); H, X = C.CAP, C.X
    Os = O.vue(O.sv, O.sh)                           # | [ ] { } < > ^ ~ * _ : le trait des signes de la police
    _, py0, _, py1 = _boite(gl['parenleft'])
    axe = 0.5*H
    if 'plus' in gl:
        _, a0, _, a1 = _boite(gl['plus']); axe = 0.5*(a0+a1)
    pw = (_boite(gl['plus'])[2]-_boite(gl['plus'])[0]) if 'plus' in gl else 0.62*H

    def nouveau(nom, case='punct', sb=(0.6, 0.6)):
        g = C.glyph(nom, UNI[nom], case, sb); gl[nom] = g
        return g

    def manque(nom): return nom not in gl

    sv, sh = Os.wv, Os.wh
    # | : un fût, l'étendue des parenthèses
    if manque('bar'):
        g = nouveau('bar', sb=(1.0, 1.0)); Os.droite(g, (0.0, py0), (0.0, py1), 'h', 'h', sv)
    # [ ] : un fût et deux bras, coupés d'aplomb
    a = 0.14*H+0.4*sv
    for nom, m in (('bracketleft', False), ('bracketright', True)):
        if not manque(nom): continue
        g = nouveau(nom, sb=(0.35, 0.9) if m else (0.9, 0.35))
        X_ = (lambda x: a-x) if m else (lambda x: x)
        Os.droite(g, (X_(0.0), py0), (X_(0.0), py1), 'h', 'h', sv)               # le fût fait les coins ; chaque bras
        for y in (py1-sh/2, py0+sh/2): Os.droite(g, (X_(0.0), y), (X_(a), y), 'v', 'v', sh)   # part de l'axe du fût, comme
        #   le bras d'un E (déclaré caché, son bout sortait du bout creusé d'un trait incisé)
    # { } : deux traits par accolade, du bout au nez ; quarts d'ovale tangents (le squelette reste lisse). Les rayons
    # suivent le trait : en gras, un rayon fixe devenait plus petit que le demi-trait (un bord qui se replie)
    ym = 0.5*(py0+py1); rn = 0.035*H+0.5*sv; rr = 0.05*H+0.5*sv
    xn = 0.0; xv = rn+0.045*H; xr = xv+rr+0.07*H
    for nom, m in (('braceleft', False), ('braceright', True)):
        if not manque(nom): continue
        g = nouveau(nom, sb=(0.35, 0.6) if m else (0.6, 0.35))
        X_ = (lambda x: xr-x) if m else (lambda x: x)
        A_ = (lambda an: 180.0-an) if m else (lambda an: an)
        for ops in ([('M', X_(xr), py1-sh/2), ('L', X_(xv+rr), py1-sh/2), ('A', X_(xv+rr), py1-sh/2-rr, rr, rr, A_(90), A_(180)),
                     ('L', X_(xv), ym+rn), ('A', X_(xv-rn), ym+rn, rn, rn, A_(0), A_(-90)), ('L', X_(xn), ym)],
                    [('M', X_(xn), ym), ('L', X_(xv-rn), ym), ('A', X_(xv-rn), ym-rn, rn, rn, A_(90), A_(0)),
                     ('L', X_(xv), py0+sh/2+rr), ('A', X_(xv+rr), py0+sh/2+rr, rr, rr, A_(180), A_(270)), ('L', X_(xr), py0+sh/2)]):
            Os.chemin(g, ops)                        # le nez : deux bouts libres, l'un sur l'autre (un petit plat)
    # < > : deux bras qui partagent leur pointe, sur l'axe des signes
    L = 0.78*pw; hh = 0.50*L; wd = Os.largeur((L, hh))
    for nom, m in (('less', False), ('greater', True)):
        if not manque(nom): continue
        g = nouveau(nom, sb=(0.8, 0.8))
        X_ = (lambda x: L-x) if m else (lambda x: x)
        pts = [(X_(L), axe+hh), (X_(0.0), axe), (X_(L), axe-hh)]
        if Os.plume:
            Os.droite(g, pts[0], pts[1]); Os.droite(g, pts[1], pts[2])
        else: g.zig(pts, wd, 'c', 'c', C.vdir)
    # ^ : un chevron haut, sa pointe sur la capitale
    if manque('asciicircum'):
        g = nouveau('asciicircum'); Lc = 0.44*H+0.3*sv; yb = 0.54*H; wd = Os.largeur((Lc/2, H-yb))
        pts = [(0.0, yb), (Lc/2, H-0.5*wd), (Lc, yb)]
        if Os.plume:
            Os.droite(g, pts[0], pts[1]); Os.droite(g, pts[1], pts[2])
        else: g.zig(pts, wd)
    # ~ : deux demi-ovales enchaînés, sur l'axe des signes ; le rayon suit le trait (sinon, en gras, il se replie)
    if manque('asciitilde'):
        # deux arcs d'ovale qui se raccordent EN BIAIS (à 30° du grand axe) : raccordés à la verticale, ils tournaient plus
        # serré que le demi-trait en gras (le bord se repliait, et l'interpolation des masters s'en écartait)
        g = nouveau('asciitilde', sb=(0.8, 0.8)); q = 0.24*pw+0.25*sv; ht = 0.07*H+0.30*sv   # linéaires en graisse
        c1 = 0.866*q; c2 = c1+1.732*q
        Os.chemin(g, [('A', c1, axe-ht/2, q, ht, 150.0, 30.0), ('A', c2, axe+ht/2, q, ht, 210.0, 330.0)])
    # * : cinq branches (six se fondent en une tache au centre dès le gras), haut, à la capitale
    if manque('asterisk'):
        g = nouveau('asterisk'); R = 0.19*H+0.20*sv; xc, yc = R, H-R
        for an in (90.0, 162.0, 234.0, 306.0, 18.0):
            d = (math.cos(math.radians(an)), math.sin(math.radians(an)))
            ws_ = 0.9*Os.largeur(d)                  # chaque branche passe le centre (bout caché) : un trait creusé
            Os.droite(g, (xc-0.3*ws_*d[0], yc-0.3*ws_*d[1]), (xc+R*d[0], yc+R*d[1]), w=ws_, hide='0')   # y laissait un trou
    # _ : sous la ligne, au trait du trait d'union
    if manque('underscore'):
        g = nouveau('underscore', sb=(0.05, 0.05)); yu = -0.11*H-sh/2
        Os.droite(g, (0.0, yu), (0.62*H, yu), 'v', 'v', sh)
    wv, wh = O.wv, O.wh                              # § ¶ £ : des lettres — le trait des lettres
    # § : un s, un anneau, un s ; trois ovales du même rayon empilés (le bas du premier et le haut du second font l'anneau)
    if manque('section'):
        g = nouveau('section'); yt, yb = H+C.ovc-wh/2, -0.14*H+wh/2
        ry = (yt-yb)/6.0; ym = yb+3*ry; rx = 0.16*H+0.25*wv; cx = rx+wv/2
        O.chemin(g, [('A', cx, ym+2*ry, rx, ry, 28.0, 270.0), ('A', cx, ym, rx, ry, 90.0, -180.0)])
        O.chemin(g, [('A', cx, ym, rx, ry, 0.0, 270.0), ('A', cx, ym-2*ry, rx, ry, 90.0, -152.0)])
    # ¶ : une panse pleine, deux fûts, la barre du haut
    if manque('paragraph'):
        g = nouveau('paragraph'); yb_ = 0.40*H; bw = 0.24*H; yc = 0.5*(H+yb_); ryb = 0.5*(H-yb_)
        x1 = bw+wv/2-1.0; x2 = x1+0.11*H+wv; yp = -0.14*H
        g.poly([(x1, H)]+[(bw+bw*math.cos(math.radians(an)), yc+ryb*math.sin(math.radians(an)))   # la panse entre jusqu'à
                          for an in range(90, 271, 6)]+[(x1, yb_)])                             # l'axe du fût (trait creusé)
        O.droite(g, (x1, yp), (x1, H), 'h', 'h', wv); O.droite(g, (x2, yp), (x2, H), 'h', 'h', wv)
        O.droite(g, (bw-1.0, H-wh/2), (x2, H-wh/2), 'v', 'v', wh)   # la barre part de la panse, finit à l'axe du fût
    # £ : un crochet, une hampe qui tourne dans la barre du pied, une traverse
    if manque('sterling'):
        def livre(top, yb):
            g = nouveau('sterling', 'fig', (0.5, 0.45)); r2 = 0.09*H+0.5*wv; xs = 0.06*H+r2+wv/2   # (le tournant du pied
            #   suit le trait : fixe, il tournait plus serré que le demi-trait en gras et le bord se repliait)
            rh = 0.16*H+0.2*wv; ryh = 0.19*H
            O.chemin(g, [('A', xs+rh, top-ryh, rh, ryh, 30.0, 180.0), ('L', xs, yb+r2), ('A', xs-r2, yb+r2, r2, r2, 0.0, -90.0)])
            O.droite(g, (xs-r2-0.02*H, yb), (xs+0.36*H, yb), 'v', 'v', wh)
            yt = 0.46*H; O.droite(g, (xs-wv/2-0.08*H, yt), (xs+wv/2+0.11*H, yt), 'v', 'v', wh)   # dépasse de la hampe
            return g
        top, yb = H+C.ovc-wh/2, wh/2                 # le haut du crochet est une ronde : son ENCRE sur la capitale, avec
        for _ in range(2):                           # le débord ; la barre du pied, son encre sur la ligne (une plume
            b_ = _boite(livre(top, yb)); top -= b_[3]-(H+C.ovc); yb -= b_[1]   # plate n'y a pas le délié du o)
        livre(top, yb)

    # ------------------------------------------------------------- les composés
    def copie(nom, src, f, miroir=False, case='punct', sb=None):
        S = gl[src]; g = nouveau(nom, case, sb or S.sb)
        cs = _transforme(_contours(S), f, miroir); g.curves += cs; g.parts.append(('curve', cs, []))
        if getattr(S, 'width', None) is not None: g.width = S.width
        return g

    if manque('ellipsis'):
        x0, _, x1, _ = _boite(gl['period']); p_ = 2.2*(x1-x0)
        if C.P.get('chasse_fixe'):                    # police de code : les trois points tiennent dans la cellule
            import opt_chasse_fixe as CF
            p_ = 0.5*(0.86*CF.cellule(C.P)-(x1-x0))   # (sans min : linéaire en graisse)
        g = None
        for i in range(3):
            if g is None: g = copie('ellipsis', 'period', lambda p, i=i: (p[0]+i*p_, p[1]))
            else:
                cs = _transforme(_contours(gl['period']), lambda p, i=i: (p[0]+i*p_, p[1]))
                g.curves += cs; g.parts.append(('curve', cs, []))
    for nom, src in (('exclamdown', 'exclam'), ('questiondown', 'question')):
        if manque(nom) and src in gl:
            x0, y0, x1, y1 = _boite_droite(gl[src], O.droit); cx, cy = O.penche((0.5*(x0+x1), 0.5*(y0+y1)))   # (la boîte
            #                                              penchée ne varie pas linéairement avec la pente : interpolation)
            dy = X+C.ov*0.5-y1                       # retourné, son haut (l'ancien bas) sur la hauteur d'x
            sb = gl[src].sb if isinstance(gl[src].sb, tuple) else (0.6, 0.6)
            copie(nom, src, lambda p: (2*cx-p[0]+dy*O.t, 2*cy-p[1]+dy), sb=(sb[1], sb[0]))
    if manque('backslash') and 'slash' in gl:
        # le miroir se fait dans l'espace redressé de la pente d'AXE seule (un oblique : la pente reste) ; la pente de
        # DESSIN d'une écriture (attachée, "inclinaison") fait partie du signe : redressée, la barre oblique d'un script
        # penché à 17° devenait un \\ presque vertical, qu'on prenait pour un |
        dessin = C.P.get('inclinaison', 12.0) if C.P.get('recipes') == 'attachee' else 0.0
        ta = math.tan(math.radians(getattr(C, 'slant', 0.0)-dessin)); pv = getattr(C, 'pivot', 0.0)
        dr, pe = (lambda p: (p[0]-(p[1]-pv)*ta, p[1])), (lambda p: (p[0]+(p[1]-pv)*ta, p[1]))
        x0, y0, x1, y1 = _boite_droite(gl['slash'], dr); xm = 0.5*(x0+x1)
        copie('backslash', 'slash', lambda p: pe((2*xm-dr(p)[0], p[1])), miroir=True)
    if manque('dollar') and 'S' in gl:
        S = gl['S']
        g = copie('dollar', 'S', lambda p: p, sb=('R', 'R'))
        ws = 0.4*(wh+wv); e = 0.12*H
        if not C.P.get('hole_min') and C.P.get('recipes') != 'attachee':   # (un S d'écriture : ses panses étroites,
            #   fermées par la tige en gras — deux tiges sur son axe, comme ci-dessous)
            # une tige qui TRAVERSE le S (la tenue la plus sûre : un délié fin ou un S penché laissaient sortir de
            # l'encre le bout de deux tiges cachées)
            bx0, _, bx1, _ = _boite_droite(S, O.droit); xm = 0.5*(bx0+bx1)
            g.seg((xm, -e), (xm, H+e), ws, 'h', 'h')
        else:
            # un style aux contre-formes strictes ("hole_min") : la tige traversante y fermait, en gras, de trop petites
            # contre-formes — deux tiges sur l'axe du S, cachées au milieu de son trait (comme dans la police de code)
            polys = _union(_contours(S)); xm = S.ax if S.ax is not None else 0.5*sum(_boite_droite(S, O.droit)[::2])
            ys = _traversees(polys, xm+0.37, O.droit)
            g.seg((xm, ys[-1]-0.5*(ys[-1]-ys[-2])), (xm, H+e), ws, 'h', 'h', '0')
            g.seg((xm, -e), (xm, ys[0]+0.5*(ys[1]-ys[0])), ws, 'h', 'h', '1')
    return gl
