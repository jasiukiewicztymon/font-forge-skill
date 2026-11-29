"""roseau.py — recettes de « Roseau » : des lettres latines écrites au CALAME (le roseau taillé de l'écriture arabe).

Ce que la police reprend de l'écriture arabe, c'est son outil et son rythme, pas ses lettres :
  * le bec plat tenu à 58° et qui ne tourne jamais : les horizontales sont pleines, les fûts plus fins, les montées
    vers la droite presque des déliés ; tous les bouts sont taillés dans l'angle du bec ;
  * la ligne de base : les fûts s'y couchent et filent vers la lettre suivante ;
  * les cuvettes profondes sous la ligne (g, j, y) ;
  * le point en losange (nuqta), qui sert aussi de point final et de tréma.

w = épaisseur d'un fût vertical ; la largeur du bec s'en déduit. Toutes les cotes sont données par les bords VISIBLES
(haut d'une barre, bord d'un fût) : les fonctions ci-dessous retirent la demi-épaisseur que le bec ajoute.
"""
import math
import gestes
from gestes import Nib
from pen import unit, sub, add, mul, left, KC
from glyphs import COMPOSITES  # noqa (le compilateur lit la liste dans glyphs)
from glyphs import x_sur_ovale
import variantes
import signes

# Variantes de lettres : {lettre: {nom: description}}. La PREMIÈRE entrée est la forme par défaut de ces recettes ;
# le style en choisit une autre avec "variantes": {"a": "deux-etages"} (python3 aide.py variantes <style>.json).
VARIANTES = {
    'a': {'un-etage': "la panse et la hampe du d, arrêtée à la hauteur d'x, couchée sur la ligne",
          'deux-etages': "tête et hampe d'un seul geste (épaule du n, sortie sur la ligne), cuve du u fermée par la barre montante du e"},
    'g': {'simple': "la panse et le fût du q, qui descend dans une cuvette profonde",
          'deux-etages': "un petit œil et une boucle large qui partagent le plein de la taille, une oreille à plat"},
    'y': {'queue-courbe': "la cuve du u, et un fût qui descend dans la cuvette du g",
          'queue-droite': "le v, dont le délié file tout droit sous la ligne jusqu'aux descendantes"},
    '0': {'plein': "une panse", 'barre': "la panse traversée par un délié oblique, caché dans l'anneau à ses deux bouts",
          'pointe': "la panse avec le losange de la police au centre"},
    '7': {'simple': "une barre et une diagonale", 'barre': "la diagonale porte une courte barre à mi-hauteur"},
    't': {'couche': "le fût se couche sur la ligne et file vers la droite", 'droit': "un fût droit, coupé par le bec sur la ligne : une croix"},
    'R': {'jambe-droite': "une diagonale droite, de la barre au pied", 'jambe-courbe': "la jambe sort de la barre à l'horizontale, tourne et descend droit"},
    '4': {'ferme': "la diagonale rejoint le haut du fût", 'ouvert': "la diagonale monte seule ; le fût, plus court, ne la touche pas"},
    '1': {'drapeau': "un fût et un drapeau", 'pied': "le fût et le drapeau, posés sur une barre (ne se confond plus avec l)"},
}


# LE TRAIT D'UNION SUIT CE QU'IL ACCOMPAGNE. Les tirets (- – —) et le moins sont centrés sur l'AXE DES CHIFFRES, le milieu
# de leur hauteur, avec + = × et le milieu de # : seul, entre deux chiffres ou entre deux capitales, un tiret se lit
# centré. Collé à une minuscule (peut-être, Jean-Luc), le trait d'union redescend au milieu des minuscules : hyphen.bdc,
# posé par build.py (APRES, feature calt) — le pendant de CONTEXTUELLES, qui regarde la lettre d'avant.
APRES = [('hyphen', 'a b c d e f g h i j k l m n o p q r s t u v w x y z oe', 'hyphen.bdc')]


class Ctx(gestes.Ctx):
    def __init__(self, P, w, slant=0.0):
        super().__init__(P, w, slant)
        th = P.get('nib_angle', 58.0); flat = P.get('nib_flat', 0.24)
        c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
        a = (self.w/2)/math.sqrt(c*c+flat*flat*s*s)            # demi-largeur du bec pour qu'un fût fasse w
        self.nib = Nib(a, flat*a, th); self.S = 2*a
        self.vx, self.vy = self.nib.sup((1.0, 0.0))            # fût : demi-épaisseur, et montée de sa taille en biais
        self.hx, self.hy = self.nib.sup((0.0, 1.0))            # horizontale : avancée de sa taille, demi-épaisseur


def build_glyphs(C):
    P = C.P; X, CAP, ASC, DSC = C.X, C.CAP, C.ASC, C.DSC
    w, S, nib = C.w, C.S, C.nib
    vx, vy, hx, hy = C.vx, C.vy, C.hx, C.hy
    ov = C.ov; K = P.get('roundness', 0.585)
    G = C.glyph
    dw = w-C.w0
    var = variantes.acces(C.P, VARIANTES, __name__)           # var('a') -> la forme choisie par le style (ou la forme par défaut)
    R = 0.34*S+0.36*hy                  # rayon du virage qui couche un fût sur la ligne
    reach = 104-0.30*dw                 # avancée de la liaison au-delà de l'axe du fût : elle ne grandit pas avec la graisse
    TL = reach-R                        # (sinon le blanc entre deux fûts s'étire dans les gras)
    C.sb = dict(lc_S=58-0.40*dw, lc_R=36-0.3*dw, uc_S=76-0.40*dw, uc_R=46-0.3*dw)

    ext = lambda d: nib.sup(left(unit(d)))                  # demi-bout d'un trait de direction d

    # ------------------------------------------------------------------ gestes de base
    def fut(g, x, y0, y1, hide=''):
        """Fût vertical d'axe x, visible de y0 à y1 (tracé de haut en bas)."""
        return g.nib(g.sk().move(x, y1-vy).line(x, y0+vy), hide)

    def couche(sk, x, q=1.0):
        """Fin d'un fût d'axe x : il se couche sur la ligne de base et file vers la droite (q = longueur de liaison)."""
        sk.line(x, hy+R).arc(x+R, hy+R, R, R, 180, 270, KC)
        q = 0.55*q
        if q: sk.line(x+R+q*TL, hy)                         # q = part de la liaison (1 = entière)
        return sk

    def hampe(g, x, ytop, q=1.0):
        return g.nib(couche(g.sk().move(x, ytop-vy), x, q))

    def bowl(g, xl, xr, yb=None, yt=None, k=None):
        yb = -ov if yb is None else yb; yt = X+ov if yt is None else yt
        return g.nib(g.sk().arc((xl+xr)/2, (yb+yt)/2, (xr-xl)/2-vx, (yt-yb)/2-hy, 0, 360, K if k is None else k).close())

    def barre(g, x0, x1, ytop, hide=''):
        """Horizontale dont le HAUT est à ytop, d'axe x0 à x1."""
        return g.nib(g.sk().move(x0, ytop-hy).line(x1, ytop-hy), hide)

    def dg(g, x0, y0, x1, y1, hide=''):
        """Droite dont les bouts VISIBLES sont aux hauteurs y0 (départ) et y1 (arrivée) ; x0, x1 = axes."""
        p0, p1 = (x0, y0), (x1, y1); up = y1 > y0
        for _ in range(5):
            e = abs(ext(sub(p1, p0))[1])
            p0, p1 = (x0, y0+e if up else y0-e), (x1, y1-e if up else y1+e)
        return g.nib(g.sk().move(*p0).line(*p1), hide), p0, p1

    def trait(g, p0, p1, hide='', nb=None):
        """Droite entre deux NŒUDS (points du squelette)."""
        return g.nib(g.sk().move(*p0).line(*p1), hide, nb)

    def libre(p, x, yvis, nb=None):
        """Nœud du bout LIBRE d'une droite venant de p : son bout visible arrive à la hauteur yvis, sur l'axe x."""
        q = (x, yvis); up = yvis > p[1]; nb = nb or nib
        for _ in range(5):
            e = abs(nb.sup(left(unit(sub(q, p))))[1]); q = (x, yvis-e if up else yvis+e)
        return q

    def zig(g, xs, y0, y1, first_up=False):
        """Suite de diagonales qui partagent leurs sommets (v, w, V, W). xs = axes ; le tracé part du haut (y1) vers
        le bas (y0) ou l'inverse, et alterne. Les sommets intérieurs reçoivent l'empreinte du bec ; les deux bouts
        sont libres."""
        n = len(xs); ys = [(y1-hy if (i % 2 == 0) != first_up else y0+hy) for i in range(n)]
        pts = [(xs[i], ys[i]) for i in range(n)]
        pts[0] = libre(pts[1], xs[0], y1 if not first_up else y0)
        pts[-1] = libre(pts[-2], xs[-1], y1 if ((n-1) % 2 == 0) != first_up else y0)
        for a_, b_ in zip(pts, pts[1:]): trait(g, a_, b_)
        for p_ in pts[1:-1]: g.pose(p_)
        return pts

    def arche(sk, xl, xr, ytop, yl, yr, cut=0.54):
        """Arche (n, m, h) : part de l'intérieur du fût gauche (xl, yl), monte en délié, culmine à ytop (haut visible),
        redescend en fût à xr jusqu'à yr."""
        cxa = xl+cut*(xr-xl); yc = ytop-hy
        sk.move(xl, yl).arc(cxa, yl, cxa-xl, yc-yl, 180, 90, K).arc(cxa, yr, xr-cxa, yc-yr, 90, 0, K)
        return sk

    def cuvette(sk, x, rx, depth=None, a1=-154.0):
        """Descente d'un fût d'axe x dans une cuvette profonde qui repart vers la gauche (g, j, y)."""
        yb = DSC if depth is None else depth; y0 = 0.10*X; ry = y0-hy-yb
        sk.line(x, y0).arc(x-rx, y0, rx, ry, 0, a1, K)
        return sk

    def nuqta(g, cx, cy, k=1.0, losange=False):
        """Point : une ÉTINCELLE (signature Lueur), étoile à quatre branches de même hauteur que le losange qu'elle remplace.
        Branches larges (rayon intérieur 0,42 du rayon extérieur) : aucune pointe fine, le point reste lisible en petit corps."""
        ro = 0.52*S*k*(abs(math.cos(math.radians(nib.deg)))+abs(math.sin(math.radians(nib.deg)))); ri = 0.46*ro
        dn_ = 0.70*S*(abs(math.cos(math.radians(nib.deg)))+abs(math.sin(math.radians(nib.deg))))
        if abs(cy-dn_/2) < 2.0: cy = ro                        # un point posé sur la ligne de base : l'étincelle, plus haute que le losange, y pose sa branche basse
        elif abs(cy-(X-dn_/2)) < 2.0: cy = X-ro                # le point du haut des deux-points : sa branche haute sur la hauteur d'x
        if losange: return g.losange(cx, cy, 0.70*S*k, nib.deg)       # la tête d'une virgule reste le losange de la base (sa queue en naît)
        pts = []
        for i in range(8):
            a = math.radians(45.0*i); rr = ro if i % 2 == 0 else ri
            pts.append((cx+rr*math.cos(a), cy+rr*math.sin(a)))
        g.poly(pts)

    dn0 = 2*0.52*S*(abs(math.cos(math.radians(nib.deg)))+abs(math.sin(math.radians(nib.deg))))   # hauteur d'une étincelle
    dot_y = CAP-dn0/2                   # le point des i, j : son sommet sur la hauteur de capitale
    y_t = X+(ASC-X)*0.6                 # sommet du t


    # ======================================================================== BAS DE CASSE
    Wo = 528; Wa = 492; Wn = 472
    g = G('o', 0x6F); bowl(g, 0, Wo)

    # --- a : deux formes, choisies par le style — "variantes": {"a": "deux-etages"} (voir VARIANTES en tête de fichier).
    if var('a') == 'deux-etages':
        # deux étages, écrits en trois traits :
        #   1. la tête et la hampe d'UN geste : une attaque en délié (comme le 2 et le 3), l'épaule du n, puis la hampe
        #      du d, couchée sur la ligne ;
        #   2. la cuve : le bas du u, en plus petit — elle part du flanc gauche et remonte dans la hampe ;
        #   3. la barre : le délié montant du e (même pente), du haut du flanc gauche jusqu'à l'axe de la hampe.
        # Une panse fermée à toit plat aurait trois pleins horizontaux sur la hauteur d'x : en gras, deux fentes.
        Wa2 = 440; xr2 = Wa2-vx; ax_a = 0.5*Wa2               # un peu plus étroit que a d b p q
        g = G('a', 0x61)
        yc2 = X+ov-hy; cx2 = 0.50*Wa2; ryh = 0.20*X           # la tête : le bras du r retourné (même hauteur d'arc)
        sk = g.sk().arc(cx2, yc2-ryh, cx2-0.10*Wa2-hx, ryh, 122.0, 90, K).arc(cx2, 0.56*X, xr2-cx2, yc2-0.56*X, 90, 0, K)
        g.nib(couche(sk, xr2))
        yh2 = 0.63*X+0.25*dw; pb2 = (vx, yh2-0.31*(xr2-vx))    # la barre monte vers la hampe (pente du e) ; son pied est le haut du flanc
        ybu2 = hy-ov; cxb2 = vx+0.46*(xr2-vx)
        # la remontée dans la hampe est celle du u, à la même hauteur (0,50 X) : plus serrée, le bord intérieur du trait
        # se replie à partir d'une certaine graisse et la police ne s'interpole plus (alerte FIDÉLITÉ, 3,2 u à 550)
        g.nib(g.sk().move(*pb2).line(vx, 0.26*X).arc(cxb2, 0.26*X, cxb2-vx, 0.26*X-ybu2, 180, 270, K)
              .arc(cxb2, 0.50*X, xr2-cxb2, 0.50*X-ybu2, 270, 360, K), hide='1')
        trait(g, pb2, (xr2, yh2), hide='1')
    else:
        g = G('a', 0x61); bowl(g, 0, Wa); hampe(g, Wa-vx, X); ax_a = Wa/2                 # un étage (défaut)
    g = G('d', 0x64); bowl(g, 0, Wa); hampe(g, Wa-vx, ASC)
    g = G('b', 0x62); fut(g, vx, 0, ASC); bowl(g, 0, Wa)
    g = G('p', 0x70); fut(g, vx, DSC, X); bowl(g, 0, Wa)
    g = G('q', 0x71); bowl(g, 0, Wa); fut(g, Wa-vx, DSC, X)
    # --- g : deux formes, choisies par le style — "variantes": {"g": "deux-etages"} (voir VARIANTES en tête de fichier).
    if var('g') == 'deux-etages':
        # deux étages, écrits comme le ferait la plume. Un g « classique » (œil, lien, boucle) empile QUATRE pleins
        # horizontaux entre les descendantes et la hauteur d'x : en gras il ne resterait que des fentes. Ici il n'y en a
        # que trois, comme dans le 8 — l'œil et la boucle partagent le plein de la TAILLE, il n'y a pas de lien :
        #   1. l'ŒIL : une petite panse, posée sur la hauteur d'x, calée à gauche ;
        #   2. la BOUCLE : une panse plus large, de la taille jusqu'aux descendantes ; elle dépasse l'œil à droite, et
        #      l'encoche entre les deux tient lieu de gorge ;
        #   3. l'OREILLE : une barre courte, le haut sur la hauteur d'x, née sur l'axe de l'œil, taillée par le bec.
        y_tl = 0.345*X-0.36*dw                                # axe de la taille : elle descend un peu en gras
        xl_oe, xr_oe = 0.02*Wa, 0.84*Wa; cx_oe = (xl_oe+xr_oe)/2
        g = G('g', 0x67); g.ax = cx_oe
        bowl(g, xl_oe, xr_oe, y_tl-hy, X+ov)
        bowl(g, 0, Wa, DSC-ov, y_tl+hy)
        barre(g, x_sur_ovale(cx_oe, (X+ov+y_tl-hy)/2, (xr_oe-xl_oe)/2-vx, (X+ov-y_tl+hy)/2-hy, K, X-hy), Wa-hx, X, hide='0')
    else:
        g = G('g', 0x67); bowl(g, 0, Wa)                      # simple (défaut)
        g.nib(cuvette(g.sk().move(Wa-vx, X-vy), Wa-vx, 0.40*Wa))

    yl = 0.50*X
    g = G('n', 0x6E); fut(g, vx, 0, X)
    g.nib(couche(arche(g.sk(), vx, Wn-vx, X+ov, yl, 0.56*X), Wn-vx))
    g = G('h', 0x68); fut(g, vx, 0, ASC)
    g.nib(couche(arche(g.sk(), vx, Wn-vx, X+ov, yl, 0.56*X), Wn-vx))
    Wm = 2*Wn-2*vx-18
    g = G('m', 0x6D); fut(g, vx, 0, X); xm = Wn-vx-9
    g.nib(arche(g.sk(), vx, xm, X+ov, yl, 0.56*X).line(xm, vy))
    g.nib(couche(arche(g.sk(), xm, Wm-vx, X+ov, yl, 0.56*X), Wm-vx))

    g = G('u', 0x75); xr = Wn-vx; cxu = vx+0.46*(xr-vx); ybu = hy-ov; yu = 0.44*X
    g.nib(g.sk().move(vx, X-vy).line(vx, yu).arc(cxu, yu, cxu-vx, yu-ybu, 180, 270, K).arc(cxu, 0.50*X, xr-cxu, 0.50*X-ybu, 270, 360, K))
    hampe(g, xr, X)

    g = G('r', 0x72); fut(g, vx, 0, X); Wr = 344; cxr = vx+0.60*(Wr-vx)
    g.nib(g.sk().move(vx, yl).arc(cxr, yl, cxr-vx, X+ov-hy-yl, 180, 90, K).arc(cxr, X+ov-hy-0.20*X, Wr-hx-cxr, 0.20*X, 90, 48, K))

    g = G('i', 0x69); hampe(g, vx, X); nuqta(g, vx+0.02*X, dot_y)
    g = G('dotlessi', 0x131); hampe(g, vx, X)
    g = G('l', 0x6C); hampe(g, vx, ASC)
    g = G('j', 0x6A, lref=-vx)
    g.nib(cuvette(g.sk().move(0, X-vy), 0, 0.30*X, a1=-140.0)); nuqta(g, 0.02*X, dot_y)

    g = G('t', 0x74); xt = 0.30*X
    if var('t') == 'droit': fut(g, xt, 0, y_t)               # "variantes": {"t": "droit"}
    else: hampe(g, xt, y_t)
    barre(g, xt-0.30*X+hx, xt+0.36*X, X)
    g = G('f', 0x66); xf = 0.30*X; rxf = 0.34*X; ryf = 0.19*X
    g.nib(g.sk().arc(xf+rxf, ASC+ov-hy-ryf, rxf, ryf, 42, 180, K).line(xf, vy))
    barre(g, xf-0.26*X+hx, xf+0.40*X, X)

    Wc = 456
    g = G('c', 0x63)
    g.nib(g.sk().arc(Wc/2+0.04*Wc, X/2, Wc/2+0.04*Wc-vx, X/2+ov-hy, 44, 316, K))
    We = 462
    # le bas de la courbe REVIENT, jusqu'à 18° sous l'horizontale : arrêté à 42°, au délié, le e reste ouvert comme un c et
    # paraît inachevé à côté des e des autres polices. UN TRAIT DE BEC NE S'ARRÊTE PAS JUSTE APRÈS SON DÉLIÉ : là, le point
    # de contact court d'un bout du bec à l'autre et le bord intérieur se replie ; coupé au milieu de ce repli (de 320° à
    # 337° au plus gras), le trait garde une petite dent. On s'arrête au délié, ou franchement après.
    g = G('e', 0x65); rxe = We/2-vx; rye = X/2+ov-hy; a0 = 14.0
    g.nib(g.sk().arc(We/2, X/2, rxe, rye, a0, 342, K))
    pe = (We/2+rxe*math.cos(math.radians(a0)), X/2+rye*math.sin(math.radians(a0)))
    g.nib(g.sk().move(vx+0.5*vx, pe[1]-0.31*(pe[0]-1.5*vx)).line(*pe)); g.pose(pe)

    Ws = 424
    g = G('s', 0x73)
    yt, yb = X+ov-hy, hy-ov
    g.pl([((0.90*Ws, 0.775*X), (-0.55, 1.0)), ((0.52*Ws, yt), (-1, 0)), ((vx+0.02*Ws, 0.735*X), (0, -1)),
          ((0.50*Ws, 0.50*X), (1.0, -0.36)), ((Ws-vx-0.02*Ws, 0.265*X), (0, -1)), ((0.48*Ws, yb), (-1, 0)),
          ((0.08*Ws, 0.215*X), (-0.60, 1.0))])

    # ------------------------------------------------------------------ diagonales : « \ » plein, « / » délié
    Wv = 476
    g = G('v', 0x76, sb=(0.45, 0.45)); zig(g, [0.07*Wv, 0.51*Wv, 0.95*Wv], 0, X)
    Ww = 726
    g = G('w', 0x77, sb=(0.45, 0.45))
    zig(g, [0.05*Ww, 0.275*Ww, 0.50*Ww, 0.74*Ww, 0.965*Ww], 0, X)
    Wx = 466
    g = G('x', 0x78, sb=(0.5, 0.5)); dg(g, 0.08*Wx, X, 0.90*Wx, 0); dg(g, 0.08*Wx, 0, 0.90*Wx, X)
    # --- y : deux formes, choisies par le style — "variantes": {"y": "queue-droite"} (voir VARIANTES en tête de fichier).
    if var('y') == 'queue-droite':
        # queue droite : le v (mêmes axes, même sommet sur la ligne de base), dont le délié « / » ne s'arrête pas au
        # sommet : il file tout droit jusqu'à la ligne des descendantes. Le plein « \ » finit sur l'axe du délié.
        g = G('y', 0x79, sb=(0.45, 0.45)); g.ax = 0.51*Wv
        Vq = (0.51*Wv, hy); Hq = libre(Vq, 0.95*Wv, X)        # le sommet du v ; le haut du délié
        dq = unit(sub(Vq, Hq)); eq = abs(ext(dq)[1])          # sens de la queue ; montée de sa taille en biais
        trait(g, Hq, add(Vq, mul(dq, (Vq[1]-DSC-eq)/-dq[1])))     # le délié, d'un seul trait, jusqu'aux descendantes
        trait(g, libre(Vq, 0.07*Wv, X), Vq, hide='1')
    else:
        g = G('y', 0x79); xr = Wn-vx; g.ax = Wn/2             # queue courbe (défaut)
        g.nib(g.sk().move(vx, X-vy).line(vx, yu).arc(cxu, yu, cxu-vx, yu-ybu, 180, 270, K).arc(cxu, 0.50*X, xr-cxu, 0.50*X-ybu, 270, 360, K))
        g.nib(cuvette(g.sk().move(xr, X-vy), xr, 0.40*Wn))
    Wz = 446
    g = G('z', 0x7A, sb=(0.6, 0.6)); barre(g, 0.04*Wz+hx, Wz-hx, X); barre(g, hx, Wz-0.02*Wz, 2*hy)
    g.nib(g.sk().move(Wz-hx-0.02*Wz, X-hy).line(hx+0.04*Wz, hy))
    Wk = 456
    g = G('k', 0x6B); fut(g, vx, 0, ASC)
    p0 = (vx, 0.36*X); p1 = libre(p0, Wk-0.07*Wk, X); trait(g, p0, p1)       # bras : un délié qui sort du fût
    pj = add(p0, mul(sub(p1, p0), 0.34)); trait(g, pj, libre(pj, Wk-0.02*Wk, 0))   # jambe : un plein qui naît dans le bras
    g = G('oe', 0x153); bowl(g, 0, Wo); xo = Wo-2*vx+0.16*vx
    g.nib(g.sk().arc(xo+We/2, X/2, rxe, rye, a0, 318, K))
    pe2 = (xo+pe[0], pe[1]); g.nib(g.sk().move(xo+1.5*vx, pe[1]-0.31*(pe[0]-1.5*vx)).line(*pe2)); g.pose(pe2)
    for n_, ax_ in (('a', ax_a), ('u', Wn/2), ('i', vx), ('dotlessi', vx), ('e', We/2), ('c', Wc/2), ('o', Wo/2)):
        C.glyphs[n_].ax = ax_

    # ======================================================================== CAPITALES
    ovc = C.ovc; H = CAP
    Kc = P.get('roundness_uc', K)

    def bowl_c(g, xl, xr, yb=None, yt=None):
        return bowl(g, xl, xr, -ovc if yb is None else yb, H+ovc if yt is None else yt, Kc)

    def panse(g, x, ytop, ybot, xr, sq=0.60, hide=''):
        """Panse de capitale (B, D, P, R) : part du fût (axe x) par une horizontale (haut visible ytop), tourne, et
        revient au fût par une horizontale (bas visible ybot). sq = part droite de la largeur avant le virage."""
        yc_t, yc_b = ytop-hy, ybot+hy; ry = (yc_t-yc_b)/2; xa = x+sq*(xr-vx-x)
        return g.nib(g.sk().move(x, yc_t).line(xa, yc_t).arc(xa, yc_b+ry, xr-vx-xa, ry, 90, -90, Kc).line(x, yc_b), hide)

    Wo_c = 690
    g = G('O', 0x4F, 'uc'); bowl_c(g, 0, Wo_c)
    g = G('Q', 0x51, 'uc'); bowl_c(g, 0, Wo_c); g.ax = Wo_c/2
    pq = (0.56*Wo_c, 0.20*H); trait(g, pq, libre(pq, 0.99*Wo_c, DSC/2))
    Wc_c = 600
    g = G('C', 0x43, 'uc'); g.ax = Wc_c/2
    g.nib(g.sk().arc(Wc_c/2+0.04*Wc_c, H/2, Wc_c/2+0.04*Wc_c-vx, H/2+ovc-hy, 46, 316, Kc))
    Wg_c = 640
    g = G('G', 0x47, 'uc'); cxg = Wg_c/2; rxg = Wg_c/2-vx
    g.nib(g.sk().arc(cxg, H/2, rxg, H/2+ovc-hy, 48, 360, Kc))
    barre(g, cxg+0.14*rxg, cxg+rxg, H/2+hy); g.pose((cxg+rxg, H/2))
    Wh_c = 600
    g = G('H', 0x48, 'uc'); fut(g, vx, 0, H); fut(g, Wh_c-vx, 0, H); barre(g, vx, Wh_c-vx, 0.52*H+hy)
    Wi_c = 300
    g = G('I', 0x49, 'uc'); fut(g, Wi_c/2, 0, H); barre(g, hx, Wi_c-hx, H); barre(g, hx, Wi_c-hx, 2*hy)
    We_c = 470
    g = G('E', 0x45, 'uc'); fut(g, vx, 0, H); g.ax = 0.52*We_c
    barre(g, vx, We_c-hx, H); barre(g, vx, 0.84*We_c-hx, 0.53*H+hy); barre(g, vx, We_c+0.04*We_c-hx, 2*hy)
    g = G('F', 0x46, 'uc'); fut(g, vx, 0, H)
    barre(g, vx, We_c-hx, H); barre(g, vx, 0.84*We_c-hx, 0.53*H+hy)
    g = G('L', 0x4C, 'uc'); fut(g, vx, 0, H); barre(g, vx, 0.94*We_c-hx, 2*hy)
    Wt_c = 560
    g = G('T', 0x54, 'uc', sb=(0.5, 0.5)); barre(g, hx, Wt_c-hx, H); fut(g, Wt_c/2, 0, H)
    Wd_c = 620
    g = G('D', 0x44, 'uc'); fut(g, vx, 0, H); panse(g, vx, H, 0, Wd_c, 0.34)
    Wp_c = 500; ymp = 0.44*H
    g = G('P', 0x50, 'uc'); fut(g, vx, 0, H); panse(g, vx, H, ymp-hy, Wp_c, 0.50)
    g = G('R', 0x52, 'uc'); fut(g, vx, 0, H); panse(g, vx, H, ymp-hy, Wp_c, 0.50)
    pj = (0.46*Wp_c, ymp)
    if var('R') == 'jambe-courbe':                            # "variantes": {"R": "jambe-courbe"} : sort de la barre, tourne, descend droit
        rl_ = 0.24*H; xl_ = Wp_c-vx-rl_
        g.nib(g.sk().move(*pj).line(xl_, ymp).arc(xl_, ymp-rl_, rl_, rl_, 90, 0, Kc).line(xl_+rl_, vy))
    else:
        trait(g, pj, libre(pj, Wp_c+0.06*Wp_c, 0))            # jambe : naît dans la barre de la panse
    Wb_c = 520; ymb = 0.535*H
    g = G('B', 0x42, 'uc'); fut(g, vx, 0, H)
    panse(g, vx, H, ymb-hy, 0.93*Wb_c, 0.50); panse(g, vx, ymb+hy, 0, Wb_c, 0.50)
    Wu_c = 590
    g = G('U', 0x55, 'uc'); xr = Wu_c-vx; cxU = vx+0.48*(xr-vx); ybU = hy-ovc; yU = 0.40*H; g.ax = Wu_c/2
    g.nib(g.sk().move(vx, H-vy).line(vx, yU).arc(cxU, yU, cxU-vx, yU-ybU, 180, 270, Kc).arc(cxU, 0.44*H, xr-cxU, 0.44*H-ybU, 270, 360, Kc).line(xr, H-vy))
    Wj_c = 380
    g = G('J', 0x4A, 'uc'); xj_ = Wj_c-vx; rxj = 0.46*(Wj_c-2*vx); y0j = 0.30*H
    g.nib(g.sk().move(xj_, H-vy).line(xj_, y0j).arc(xj_-rxj, y0j, rxj, y0j-hy+ovc, 0, -138, Kc))
    barre(g, xj_-0.34*Wj_c, xj_, H)
    Wk_c = 560
    g = G('K', 0x4B, 'uc'); fut(g, vx, 0, H)
    p0 = (vx, 0.36*H); p1 = libre(p0, Wk_c-0.06*Wk_c, H); trait(g, p0, p1)
    pj = add(p0, mul(sub(p1, p0), 0.32)); trait(g, pj, libre(pj, Wk_c, 0))
    Wa_c = 640
    g = G('A', 0x41, 'uc', sb=(0.45, 0.45)); xa = 0.47*Wa_c; g.ax = xa+0.02*Wa_c
    T_ = (xa, H-hy); q0 = libre(T_, 0.03*Wa_c, 0); q1 = libre(T_, Wa_c-0.05*Wa_c, 0)
    trait(g, q0, T_); trait(g, T_, q1); g.pose(T_)
    yb_ = 0.285*H-hy; at = lambda q: q[0]+(yb_-q[1])/(T_[1]-q[1])*(T_[0]-q[0])     # barre : d'un axe de jambe à l'autre
    trait(g, (at(q0), yb_), (at(q1), yb_))
    Wv_c = 620
    g = G('V', 0x56, 'uc', sb=(0.45, 0.45)); zig(g, [0.07*Wv_c, 0.505*Wv_c, 0.96*Wv_c], 0, H)
    Ww_c = 900
    g = G('W', 0x57, 'uc', sb=(0.45, 0.45))
    zig(g, [0.05*Ww_c, 0.275*Ww_c, 0.50*Ww_c, 0.74*Ww_c, 0.965*Ww_c], 0, H)
    Wm_c = 760
    g = G('M', 0x4D, 'uc'); TL = (vx, H-hy); TR = (Wm_c-vx, H-hy); Bm = (0.50*Wm_c, hy+0.06*H)
    trait(g, TL, (vx, vy)); trait(g, TL, Bm); trait(g, Bm, TR); trait(g, TR, (Wm_c-vx, vy))
    g.pose(TL); g.pose(Bm); g.pose(TR)
    Wn_c = 610
    g = G('N', 0x4E, 'uc'); TL = (vx, H-hy); BR = (Wn_c-vx, hy)
    trait(g, TL, (vx, vy)); trait(g, TL, BR); trait(g, (Wn_c-vx, H-vy), BR); g.pose(TL); g.pose(BR)
    Wx_c = 600
    g = G('X', 0x58, 'uc', sb=(0.5, 0.5)); dg(g, 0.07*Wx_c, H, 0.92*Wx_c, 0); dg(g, 0.06*Wx_c, 0, 0.91*Wx_c, H)
    Wy_c = 590
    g = G('Y', 0x59, 'uc', sb=(0.45, 0.45)); xc = 0.50*Wy_c; g.ax = xc
    Pc = (xc, 0.44*H); trait(g, libre(Pc, 0.07*Wy_c, H), Pc); trait(g, Pc, libre(Pc, Wy_c-0.04*Wy_c, H))
    trait(g, Pc, (xc, vy)); g.pose(Pc)
    Wz_c = 560
    g = G('Z', 0x5A, 'uc', sb=(0.6, 0.6)); barre(g, 0.04*Wz_c+hx, Wz_c-hx, H); barre(g, hx, Wz_c, 2*hy)
    g.nib(g.sk().move(Wz_c-hx-0.02*Wz_c, H-hy).line(hx+0.04*Wz_c, hy))
    Ws_c = 510
    g = G('S', 0x53, 'uc', sb=(0.7, 0.7)); yt, yb = H+ovc-hy, hy-ovc
    g.pl([((0.90*Ws_c, 0.79*H), (-0.50, 1.0)), ((0.52*Ws_c, yt), (-1, 0)), ((vx+0.02*Ws_c, 0.745*H), (0, -1)),
          ((0.50*Ws_c, 0.515*H), (1.0, -0.40)), ((Ws_c-vx-0.02*Ws_c, 0.265*H), (0, -1)), ((0.48*Ws_c, yb), (-1, 0)),
          ((0.07*Ws_c, 0.205*H), (-0.55, 1.0))])
    g = G('OE', 0x152, 'uc'); bowl_c(g, 0, Wo_c); xo = Wo_c-vx*1.2
    fut(g, xo+vx, 0, H); barre(g, xo+vx, xo+We_c-hx, H); barre(g, xo+vx, xo+0.84*We_c-hx, 0.53*H+hy)
    barre(g, xo+vx, xo+1.04*We_c-hx, 2*hy)

    # ======================================================================== CHIFFRES (alignés sur les capitales)
    Wf = 510; rxf_ = Wf/2-vx
    fig = lambda name, uni, sb=('S', 'S'): G(name, uni, 'fig', sb)
    # --- 0 : trois formes — "variantes": {"0": "barre"} ou "pointe". La panse ne change pas.
    g = fig('zero', 0x30); bowl_c(g, 0, Wf)
    if var('0') == 'barre':
        # un trait « / », d'un point de l'AXE de la panse à son opposé : presque dans l'angle du bec, il sort en délié
        o0_ = (Wf/2, H/2, Wf/2-vx, H/2+ovc-hy); q0_ = signes.sur_rayon(o0_, Kc, (o0_[2]-vx, o0_[3]-hy))
        trait(g, (Wf-q0_[0], H-q0_[1]), q0_, hide='01')
    elif var('0') == 'pointe':
        nuqta(g, Wf/2, H/2)
    g = fig('one', 0x31); x1 = 0.46*Wf; T1 = (x1, H-hy)
    trait(g, libre(T1, x1-0.36*Wf, 0.68*H), T1); trait(g, T1, (x1, vy)); g.pose(T1)
    if var('1') == 'pied': barre(g, x1-0.30*Wf, x1+0.30*Wf, 2*hy)        # "variantes": {"1": "pied"}
    g = fig('two', 0x32); pb = (hx+0.03*Wf, hy)
    # le départ est pris juste APRÈS le délié (direction 53°, le bec est à 58°) : parti à 71°, le trait traversait son
    # délié treize degrés plus loin et gardait une petite dent au départ (contrôle DENT)
    g.pl([((0.09*Wf, 0.745*H), (0.75, 1.0)), ((0.50*Wf, H+ovc-hy), (1, 0)), ((Wf-vx-0.03*Wf, 0.705*H), (0, -1)),
          (pb, (-0.74, -1.0), 0.30)])
    trait(g, pb, (Wf-hx+0.02*Wf, hy)); g.pose(pb)
    g = fig('three', 0x33); ym3 = 0.535*H; yt3, yb3 = H+ovc-hy, hy-ovc; cx3 = 0.47*Wf
    g.nib(g.sk().arc(cx3, (yt3+ym3)/2, 0.90*rxf_-(cx3-Wf/2), (yt3-ym3)/2, 146, -90, Kc))
    g.nib(g.sk().arc(cx3, (ym3+yb3)/2, Wf-vx-cx3, (ym3-yb3)/2, 90, -148, Kc))
    g = fig('four', 0x34); W4 = 520; x4 = 0.72*W4; y4 = 0.24*H+hy; T4 = (x4, H-hy); L4 = (hx+0.01*W4, y4)
    if var('4') == 'ouvert':                                  # "variantes": {"4": "ouvert"} : la diagonale monte seule, le fût s'arrête plus bas
        trait(g, L4, libre(L4, x4-0.14*W4, H)); trait(g, L4, (W4-hx, y4)); fut(g, x4, 0, y4-hy+0.38*H); g.pose(L4)
    else:
        trait(g, L4, T4); trait(g, L4, (W4-hx, y4)); trait(g, T4, (x4, vy)); g.pose(T4); g.pose(L4)
    g = fig('five', 0x35); ry5 = (0.635*H+ovc)/2-hy; cy5 = ry5+hy-ovc; a5 = 142.0
    ps = (Wf/2+rxf_*math.cos(math.radians(a5)), cy5+ry5*math.sin(math.radians(a5)))
    g.nib(g.sk().arc(Wf/2, cy5, rxf_, ry5, a5, -150, Kc))
    trait(g, (ps[0], H-hy), ps); g.pose(ps); trait(g, (ps[0], H-hy), (0.90*Wf-hx, H-hy))
    g = fig('six', 0x36); cy6 = (0.63*H-ovc)/2
    bowl(g, 0, Wf, -ovc, 0.63*H, Kc); g.nib(g.sk().arc(Wf/2, cy6, rxf_, H+ovc-hy-cy6, 60, 180, Kc))
    g = fig('nine', 0x39); cy9 = (0.37*H+H+ovc)/2
    bowl(g, 0, Wf, 0.37*H, H+ovc, Kc); g.nib(g.sk().arc(Wf/2, cy9, rxf_, cy9-(hy-ovc), 0, -120, Kc))
    g = fig('seven', 0x37, sb=(0.6, 0.6)); T7 = (Wf-hx, H-hy)
    trait(g, (hx, H-hy), T7); trait(g, T7, libre(T7, 0.36*Wf, 0)); g.pose(T7)
    if var('7') == 'barre':                                    # "variantes": {"7": "barre"} : une courte barre, centrée sur la diagonale
        x7 = 0.36*Wf+0.47*(0.64*Wf-hx); l7 = 0.20*Wf
        trait(g, (x7-l7, 0.47*H), (x7+l7, 0.47*H))
    g = fig('eight', 0x38); ym8 = 0.545*H
    bowl(g, 0.045*Wf, 0.955*Wf, ym8-hy, H+ovc, Kc); bowl(g, 0, Wf, -ovc, ym8+hy, Kc)

    # ======================================================================== PONCTUATION
    th = math.radians(nib.deg); petit = Nib(0.66*nib.a, 0.66*nib.b, nib.deg)
    pun = lambda name, uni, sb=(0.6, 0.6): G(name, uni, 'pun', sb)
    ns = 0.70*S; dn = ns*(abs(math.cos(th))+abs(math.sin(th)))          # côté et hauteur du losange

    def virgule(g, cx, cy, flip=False):
        """Nuqta + délié : la plume appuie, puis file le long de son bec (vers le bas à gauche ; flip = retournée)."""
        from gestes import rot
        nuqta(g, cx, cy, 1.0, True)
        c0, c1, c3 = [rot(v_, nib.deg) for v_ in ((-ns/2, -ns/2), (ns/2, -ns/2), (-ns/2, ns/2))]
        ml, mr = mul(add(c3, c0), 0.5), mul(add(c0, c1), 0.5); tip = add(c0, (-0.40*ns, -0.74*ns))
        sg = -1.0 if flip else 1.0
        g.poly([add((cx, cy), mul(p_, sg)) for p_ in (ml, tip, mr)])

    g = pun('period', 0x2E); nuqta(g, dn/2, dn/2)
    g = pun('colon', 0x3A); nuqta(g, dn/2, dn/2); nuqta(g, dn/2, X-dn/2)
    g = pun('comma', 0x2C); virgule(g, dn/2, dn/2)
    g = pun('semicolon', 0x3B); virgule(g, dn/2, dn/2); nuqta(g, dn/2, X-dn/2)
    g = pun('quoteright', 0x2019, (0.4, 0.4)); virgule(g, dn/2, H-dn/2)
    g = pun('quoteleft', 0x2018, (0.4, 0.4)); virgule(g, dn/2, H-0.74*ns-dn/2+0.2*ns, True)
    g = pun('quotedblright', 0x201D, (0.4, 0.4)); virgule(g, dn/2, H-dn/2); virgule(g, dn/2+1.25*dn, H-dn/2)
    g = pun('quotedblleft', 0x201C, (0.4, 0.4)); yq = H-0.74*ns-dn/2+0.2*ns
    virgule(g, dn/2, yq, True); virgule(g, dn/2+1.25*dn, yq, True)
    g = pun('quotesingle', 0x27, (0.4, 0.4)); trait(g, (0, H-petit.sup((1, 0))[1]), (0, 0.66*H), nb=petit)
    g = pun('quotedbl', 0x22, (0.4, 0.4))
    for dx_ in (0, 0.26*X): trait(g, (dx_, H-petit.sup((1, 0))[1]), (dx_, 0.66*H), nb=petit)
    g = pun('exclam', 0x21, (0.7, 0.7)); fut(g, dn/2, 0.29*H, H); nuqta(g, dn/2, dn/2)
    Wq = 400
    g = pun('question', 0x3F, (0.6, 0.6)); cxq = 0.47*Wq; rxq = Wq-vx-cxq; ryq = 0.185*H; cyq = H+ovc-hy-ryq; aq = -58.0
    aq0 = 180-math.degrees(math.atan2(ryq, rxq*math.tan(math.radians(nib.deg-12.0))))     # départ juste après le délié (voir le 2)
    g.nib(g.sk().arc(cxq, cyq, rxq, ryq, aq0, aq, Kc))                       # crochet, puis un court fût vers le point
    pq_ = (cxq+rxq*math.cos(math.radians(aq)), cyq+ryq*math.sin(math.radians(aq)))
    trait(g, pq_, (pq_[0], 0.30*H+vy)); g.pose(pq_)
    nuqta(g, pq_[0], dn/2)
    # AXE DES CHIFFRES : le milieu de leur hauteur. Tirets, moins, + = × s'y centrent, comme # et % ; hyphen.bdc (APRES) est
    # le trait d'union collé à une minuscule, au milieu des minuscules.
    axe = 0.5*H
    for nm, un, L_, y_ in (('hyphen', 0x2D, 0.50*X, axe), ('hyphen.bdc', None, 0.50*X, 0.50*X), ('endash', 0x2013, X, axe), ('emdash', 0x2014, 1.7*X, axe)):
        g = pun(nm, un, (0.5, 0.5)); trait(g, (hx, y_), (L_-hx, y_))
    g = pun('periodcentered', 0xB7); nuqta(g, dn/2, 0.50*X)
    g = pun('degree', 0xB0, (0.5, 0.5)); rd = 0.115*H
    g.nib(g.sk().arc(rd+20, H-rd-0.02*H, rd, rd, 0, 360, KC).close(), nib=petit)
    g = pun('slash', 0x2F, (0.3, 0.3)); dg(g, 0, DSC*0.45, 0.50*X, ASC)
    Wpl = 0.84*X; ypl = axe
    g = pun('minus', 0x2212, (0.6, 0.6)); trait(g, (hx, ypl), (Wpl-hx, ypl))
    g = pun('plus', 0x2B, (0.6, 0.6)); trait(g, (hx, ypl), (Wpl-hx, ypl)); fut(g, Wpl/2, ypl-Wpl/2+hy*0.2, ypl+Wpl/2-hy*0.2)
    g = pun('equal', 0x3D, (0.6, 0.6)); hp = petit.sup((0, 1))
    for y_ in (ypl-0.115*H, ypl+0.115*H): trait(g, (hp[0], y_), (Wpl-hp[0], y_), nb=petit)
    # --- × # % @ & : les signes des noms et des prix, au calame. Le bec ne tourne pas : ce qui descend vers la droite
    # sort plein, ce qui monte sort en délié, sans rien régler. Les cinq signes sont écrits avec le bec des lettres :
    # quand la graisse monte, ce sont leurs largeurs et leurs blancs qui s'adaptent.
    sx_ = 0.34*Wpl
    g = pun('multiply', 0xD7, (0.6, 0.6))
    trait(g, (0, ypl+sx_), (2*sx_, ypl-sx_)); trait(g, (2*sx_, ypl+sx_), (0, ypl-sx_))
    # # : deux fûts penchés, deux barres ; l'écart entre les barres compte leur épaisseur (une horizontale est un plein).
    pn_ = 0.15*H; en_ = 0.15*H+2.2*hy; Wn_ = 0.34*H+pn_+en_+2*vx; xn_ = 0.5*(Wn_-pn_-en_)
    g = pun('numbersign', 0x23, (0.5, 0.5))
    for x_ in (xn_, xn_+en_):
        q0 = libre((x_+pn_, H), x_, 0.0); trait(g, libre(q0, x_+pn_, H), q0)
    for y_ in (0.5*H-0.5*en_, 0.5*H+0.5*en_): trait(g, (hx, y_), (Wn_-hx, y_))
    # % : deux petites panses (leur œil garde sa largeur à toutes les graisses) et une barre oblique en délié, dans le
    # couloir entre elles.
    rxz_ = 0.065*H+vx; ryz_ = 0.26*H-hy; lz_ = 2*(rxz_+vx); dz_ = 0.26*H; Wz_ = 2*lz_+dz_-0.02*H
    g = pun('percent', 0x25, (0.5, 0.5))
    g.nib(g.sk().arc(0.5*lz_, H+ovc-hy-ryz_, rxz_, ryz_, 0, 360, Kc).close())
    g.nib(g.sk().arc(Wz_-0.5*lz_, -ovc+hy+ryz_, rxz_, ryz_, 0, 360, Kc).close())
    q0 = libre((0.5*(Wz_+dz_), H), 0.5*(Wz_-dz_), 0.0); trait(g, libre(q0, 0.5*(Wz_+dz_), H), q0)
    # @ : un a à un étage (panse et fût), dont le fût tourne sous la lettre, remonte à droite et l'entoure d'un seul geste.
    Wat = 0.98*H+3.2*vx; hat, bat = 0.97*H, 0.55*DSC
    cya = 0.5*(hat+bat); Rya = 0.5*(hat-bat)-hy
    # le blanc entre le fût du a et le grand tour se juge en haut du fût (le coin du bec y pointe vers le tour) : le
    # retour s'élargit avec le bec, et le signe d'autant
    r2x = 0.060*H+1.95*vx; xsa = Wat-vx-2*r2x                  # le fût du a ; r2x : demi-largeur du retour sous la lettre
    rya_ = 0.235*(hat-bat)-hy; rxa_ = 0.5*(xsa-3*vx-(0.17*H-0.6*vx))
    g = pun('at', 0x40, (0.5, 0.5))
    g.nib(g.sk().arc(xsa-rxa_, cya, rxa_, rya_, 0, 360, Kc).close())
    g.nib(g.sk().move(xsa, cya+rya_-vy).line(xsa, cya).arc(xsa+r2x, cya, r2x, 0.80*rya_, 180, 360, KC)   # le fût part de l'axe du haut de la panse :
          .arc(0.5*Wat, cya, 0.5*Wat-vx, Rya, 0, 300, Kc))                                              # plus haut, le coin de son bec touche le grand tour en gras
    # & : un seul geste (signes.py) — la jambe part du pied et entre tangente dans la boucle du haut ; la traverse qui
    # en sort, presque dans l'angle du bec, est un délié ; puis la panse du bas et le bras.
    He = H+2*ovc-2*hy; y0e = -ovc+hy
    rxb_e = 0.5*(400+0.5*S)-vx; rxt_e = 0.5*(262+0.5*S)-vx
    panse_e = (vx+rxb_e, y0e+0.270*He, rxb_e, 0.270*He)
    boucle_e = (vx+rxb_e+0.045*He, y0e+He-0.192*He, rxt_e, 0.192*He)
    pied_e = (vx+2.32*rxb_e+0.6*vx, 0.0)
    for _ in range(3):                                         # le bout visible du pied arrive sur la ligne de base
        t1e = signes.tangente_depuis(pied_e, boucle_e, Kc, -1, 180.0, 270.0)
        pied_e = (pied_e[0], abs(ext(sub(signes.sur_ovale(boucle_e, Kc, t1e, -1)[0], pied_e))[1]))
    t1e, t2e, b1e = signes.esperluette(pied_e, boucle_e, panse_e, Kc)
    pb_, tb_ = signes.sur_ovale(panse_e, Kc, -32.0, 1); lb_ = 0.30*He+1.6*vx      # le bras dépasse la jambe à toutes les graisses
    g = pun('ampersand', 0x26, (0.5, 0.4))
    g.nib(g.sk().move(*pied_e).arc(*boucle_e, t1e, t2e, Kc).arc(*panse_e, b1e, 328.0, Kc)
          .line(pb_[0]+lb_*tb_[0], pb_[1]+lb_*tb_[1]))
    g = G('Euro', 0x20AC, 'fig'); hp = petit.sup((0, 1))
    g.nib(g.sk().arc(Wc_c/2+0.04*Wc_c, H/2, 0.86*(Wc_c/2+0.04*Wc_c-vx), H/2+ovc-hy, 50, 312, Kc))
    for y_ in (0.585*H, 0.415*H): trait(g, (hp[0]-0.02*Wc_c, y_), (0.60*Wc_c, y_), nb=petit)
    rxp = 0.20*H; ryp = (ASC-DSC*0.55)/2; cyp = (ASC+DSC*0.55)/2
    g = pun('parenleft', 0x28, (0.5, 0.3)); g.nib(g.sk().arc(rxp+vx, cyp, rxp, ryp-hy*0.5, 118, 242, KC))
    g = pun('parenright', 0x29, (0.3, 0.5)); g.nib(g.sk().arc(-vx, cyp, rxp, ryp-hy*0.5, 62, -62, KC))
    hg = 0.30*X; dxg = 0.34*X; yg = 0.50*X

    def chevron(g, x_apex, x_open):
        V_ = (x_apex, yg); a_ = libre(V_, x_open, yg+hg, petit); b_ = libre(V_, x_open, yg-hg, petit)
        trait(g, a_, V_, nb=petit); trait(g, V_, b_, nb=petit); g.pose(V_, petit)
    step = 0.40*X
    g = pun('guillemotleft', 0xAB, (0.5, 0.5)); chevron(g, 0, dxg); chevron(g, step, step+dxg)
    g = pun('guillemotright', 0xBB, (0.5, 0.5)); chevron(g, dxg, 0); chevron(g, step+dxg, step)
    # L'espace entre les mots : les lettres finissent par une sortie couchée sur la ligne, qui entre dans l'espace. Il
    # est donc plus large que dans une police sans sorties, pour que le blanc VISIBLE entre deux mots reste un peu
    # plus de deux fois le blanc entre deux lettres (sinon « une fois » se lit « unefois »). Il se serre en gras.
    g = pun('space', [0x20, 0xA0], None); g.width = 290-0.2*w

    # ======================================================================== ACCENTS
    def coin(g, tip, top, wtop):
        """Accent en coin : la plume appuie en haut (tête large) et se lève vers la lettre (pointe)."""
        n_ = left(unit(sub(top, tip)))
        g.poly([tip, add(top, mul(n_, -wtop/2)), add(top, mul(n_, wtop/2))])

    def marks(sfx, base_y, sc, ok):
        ha = 0.235*X*sc; y0 = base_y+0.085*X; dxa = 0.66*ha; wt = 0.60*S*sc
        g = G('acute'+sfx, 0xB4 if ok else None, 'mark'); coin(g, (0, y0), (dxa, y0+ha), wt)
        g = G('grave'+sfx, 0x60 if ok else None, 'mark'); coin(g, (dxa, y0), (0, y0+ha), wt)
        Wc_ = 0.50*X*sc+0.6*S*sc; hc = 0.92*ha; tx = 0.62*S*sc; ty = tx*hc/(Wc_/2)
        g = G('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=Wc_/2)
        g.poly([(0, y0), (tx, y0), (Wc_/2, y0+hc-ty), (Wc_-tx, y0), (Wc_, y0), (Wc_/2, y0+hc)])
        kd = 0.66*sc; dd = dn0*kd; gap = dd+0.07*X
        g = G('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=(dd+gap)/2)
        nuqta(g, dd/2, y0+dd/2, kd); nuqta(g, dd/2+gap, y0+dd/2, kd)
    marks('', X, 1.0, True); marks('.case', CAP, 0.86, False)
    g = G('cedilla', 0xB8, 'mark', ax=0.0)             # cédille : une petite virgule accrochée sous la lettre
    kc_ = 0.60; from gestes import rot
    nuqta(g, 0.0, -0.058*X, kc_, True); nc = ns*kc_
    c0, c1, c3 = [rot(v_, nib.deg) for v_ in ((-nc/2, -nc/2), (nc/2, -nc/2), (-nc/2, nc/2))]
    g.poly([add((0.0, -0.058*X), p_) for p_ in (mul(add(c3, c0), 0.5), add(c0, (-0.40*nc, -0.74*nc)), mul(add(c0, c1), 0.5))])

    g = G('.notdef', None, 'uc'); g.poly([(0, 0), (420, 0), (420, CAP), (0, CAP)])
    return C.glyphs
