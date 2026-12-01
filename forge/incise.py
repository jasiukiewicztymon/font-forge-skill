"""incise.py — la base « incise » : des lettres GRAVÉES, glyphiques, tracées avec l'outil profil.py.

L'outil (profil.py) : un trait dont la largeur change LE LONG du trait. Un fût, une barre, une diagonale sont plus fins
en leur milieu et s'évasent vers leurs bouts ; un bout libre est coupé net, en léger creux ; un bout tenu rejoint le
trait. Une courbe garde le trait, ses bouts libres s'évasent sur les derniers degrés de leur tournant. Les anneaux
fermés (o, O, 0, 8, °) n'ont pas de bout : ils restent à trait constant. Le contraste se règle d'une clé, "evase"
(0 : la plume ronde ; 0,5 : le défaut ; 1 : fort).

Le squelette et les proportions sont ceux de la base « sans » (glyphs.py) : mêmes repères, mêmes largeurs, mêmes
variantes de lettres. Ce qui change : l'outil, et ce que chaque trait déclare de ses bouts.

LA CHARTE (règle 42), tenue par toutes les recettes ci-dessous :
  1. fûts, barres, diagonales : creusés, plus fins au milieu ; un trait tenu à ses deux bouts (barre du H, du e, du A,
     diagonale du N, du M, du Z) garde sa taille mais ne s'évase pas ;
  2. bout libre : évasé, coupé net en léger creux, en travers du trait ou sur son repère ;
  3. bout tenu : il rejoint le trait, coupe droite, caché dans l'autre trait ;
  4. coin : un fût qui porte une barre à son bout (E F L D B P R 5) s'évase seulement vers l'extérieur, sa coupe
     reste droite et à fleur de la barre ;
  5. bras posé sur un repère (E F L T Z 2 5 7, barres de f et t) : le bord du repère reste droit, l'autre s'évase ;
  6. pied d'un fût contre une panse (b d p q a g) : il ne s'évase que du côté libre — vers la panse, l'évasement
     ferait un éperon sous la courbe ;
  7. courbes : trait constant, bouts libres évasés (c e s a f j r t y C G J S 2 3 5 6 9 ? ( ) & @ €) ;
  8. pointes (A V W M N v w, chevrons) : coupées à plat, tenues — elles ne s'évasent pas ;
  9. le point est un bout de trait sans longueur : un petit trait droit, libre à ses deux bouts (flancs creusés, coupes
     en creux) ; la virgule et les guillemets en partent : un seul arc régulier, qui s'affine, libre à ses deux bouts ;
 10. signes : leurs bouts sont des bouts de trait (+ − = × # / - – — « » ’ ' "), seuls ° et les anneaux du % sont
     fermés, sans bout.
"""
import math
from pen import F, Line, KC, add, sub, mul, cross, unit, left, dist, super_arc
import glyphs as G0
from glyphs import s_geometry, x_sur_ovale, angle_tangente, _diag_geom, COMPOSITES
from profil import Profil, outiller
import variantes
import signes

OVH = G0.OVH
VARIANTES = G0.VARIANTES             # les mêmes formes que la base sans, au même nom ; défaut : la première de chaque liste
APRES = G0.APRES
BR, TR, TL, BL = G0.BR, G0.TR, G0.TL, G0.BL


class Ctx(G0.Ctx):
    """Un master de la base incise : celui de la base sans, plus le profil du trait (Profil.du_style)."""

    def __init__(self, P, w, slant=0.0):
        super().__init__(P, w, slant)
        self.profil = Profil.du_style(P)

    def glyph(self, name, uni=None, case='lc', sb=('S', 'S'), ax=None, lref=None):
        g = IGlyph(self, name, uni, case, sb, ax, lref)
        self.glyphs[name] = g
        return g


IGlyph = outiller(G0.Glyph)


def build_glyphs(C):
    w, W = C.w, C.W
    X, CAP, ASC, DSC, ov, ovc = C.X, C.CAP, C.ASC, C.DSC, C.ov, C.ovc
    sq, sqc, fw = C.sq, C.sqc, C.fw
    G = C.glyph
    vd = C.vdir
    # le profil du trait, lu dans le style par profil.Profil.du_style : P.get('evase') (0 à 1), P.get('evase_taille'),
    # P.get('evase_bout'), P.get('evase_angle'), P.get('evase_p'), P.get('evase_dedans'), P.get('creux') — voir profil.py
    prof = C.profil
    var = variantes.acces(C.P, VARIANTES, __name__)          # var('a') -> la forme choisie par le style (ou la forme par défaut)

    # LE POINT : un bout de trait sans longueur (règle 42 bis) — g.point, un petit trait droit libre à ses deux bouts.
    # dd : sa largeur nominale ("dot", en traits : 0,95) ; hp : sa hauteur, celle de sa coupe évasée, d'où un carré aux
    # quatre côtés creusés, de la surface du point rond de la base sans (1,15 trait de diamètre).
    dd = C.P.get('dot', 0.95)*w
    hp = prof.bout(dd)

    # ======================================================================== BAS DE CASSE
    top, bot = X+ov-w/2, -ov+w/2            # squelette des rondes : dépassent les repères de `ov`
    cy = X/2; ry = (top-bot)/2

    # --- la panse de référence : o (anneau fermé : trait constant). Tout ce qui est rond en bas de casse en dérive.
    c_o = C.cnt(340, 1.3)
    rx_o = (c_o+w)/2; cx_o = rx_o+w/2
    g = G('o', 0x6F, sb=('R', 'R'), ax=cx_o); g.ring(cx_o, cy, rx_o, ry, w, sq)

    rx = (0.90*c_o+w)/2; cx = rx+w/2
    g = G('c', 0x63, sb=('R', 0.55), ax=cx)
    g.stroke(g.sk().arc(cx, cy, rx, ry, 40, 320, sq), w)                         # deux bouts libres, évasés

    # --- e : UN geste (montée droite, tour de la panse, terminaison) + la barre. Le départ est caché sous la barre
    #     (bout tenu) ; la terminaison du bas est libre. La barre est tenue à ses deux bouts.
    def e_parts(g, x_off):
        rx = (0.94*c_o+w)/2; cx = x_off+rx+w/2
        y_bb = cy-4-0.52*(w-24)                       # repère : dessous de la barre (descend quand ça grossit)
        yb = y_bb+w/2
        a_t = -(35+0.05*(w-24))
        st = g.stroke(g.sk().move(cx+rx, y_bb).line(cx+rx, cy).arc(cx, cy, rx, ry, 0, 360+a_t, sq), w, c0='h', libre='1')
        inner = st.ends[0][1]
        g.seg((cx-rx, yb), (cx+rx, yb), w, 'v', ((inner[0]+OVH, inner[1]), vd), hide='01')
        C.apertures['bouche du e'] = y_bb-max(st.ends[1][0][1], st.ends[1][1][1])
        return cx
    g = G('e', 0x65, sb=('R', 0.7)); g.ax = e_parts(g, 0)

    # --- n h m u r : fûts + arches. L'arche naît DANS le fût (bout tenu) ; sa descente est un fût : creusée, pied évasé.
    c_n = C.cnt(262, 1.1)
    x0 = w/2; x1 = x0+w+c_n
    rxn = (x1-x0)/2
    spring = top-1.15*rxn                              # repère : naissance des arches
    spring_u = bot+1.15*rxn                            # son symétrique pour le u

    def arch(g, xa, xb):
        sk = g.sk().move(xa, spring).arc((xa+xb)/2, spring, (xb-xa)/2, top-spring, 180, 0, sq).line(xb, 0)
        return g.stroke(sk, w, c1='h', hide='0')
    g = G('n', 0x6E, sb=('S', 0.92)); g.stem(x0, 0, X); arch(g, x0, x1)
    g = G('h', 0x68, sb=('S', 0.92)); g.stem(x0, 0, ASC); arch(g, x0, x1)
    c_m = 0.84*c_n; xm1 = x0+w+c_m; xm2 = xm1+w+c_m
    g = G('m', 0x6D, sb=('S', 0.92)); g.stem(x0, 0, X); arch(g, x0, xm1); arch(g, xm1, xm2)
    c_u = 0.96*c_n; xu1 = x0+w+c_u
    g = G('u', 0x75, sb=(0.92, 'S'))
    g.stroke(g.sk().move(x0, X).line(x0, spring_u).arc((x0+xu1)/2, spring_u, (xu1-x0)/2, spring_u-bot, 180, 360, sq),
             w, c0='h', hide='1')
    g.stem(xu1, 0, X)
    rxr = 0.90*rxn
    g = G('r', 0x72, sb=('S', 0.3)); g.stem(x0, 0, X)
    g.stroke(g.sk().move(x0, spring).arc(x0+rxr, spring, rxr, top-spring, 180, 42, sq), w, hide='0')

    # --- b d p q g : fût + panse de référence. Le bord de la panse est tangent au fût, côté intérieur. Le bout du fût
    #     du côté de la panse ne s'évase que vers l'extérieur (charte, point 6).
    c_b = 0.95*c_o; rxb = (c_b+w)/2
    for name, uni, left_stem, y0_, y1_ in (('b', 0x62, True, 0, ASC), ('d', 0x64, False, 0, ASC),
                                           ('p', 0x70, True, DSC, X), ('q', 0x71, False, DSC, X)):
        if left_stem:
            xs = w/2; cxb = xs+rxb
            g = G(name, uni, sb=('S', 'R'), ax=cxb)
        else:
            cxb = rxb+w/2; xs = cxb+rxb
            g = G(name, uni, sb=('R', 'S'), ax=cxb)
        exterieur = 'gauche' if left_stem else 'droite'
        bout = 0 if y0_ == 0 else 1                         # le bout du fût qui est à la hauteur de la panse
        g.ring(cxb, cy, rxb, ry, w, sq); g.stem(xs, y0_, y1_, cote={bout: exterieur})
    # --- g : deux formes, choisies par le style — "variantes": {"g": "deux-etages"} (voir VARIANTES de glyphs.py).
    if var('g') == 'deux-etages':
        y_ob = 0.34*X+w/2
        gorge = C.cnt(82, 0.52)
        y_bt = y_ob-w-gorge; y_bb = DSC-ov+w/2
        rx_bg = (C.cnt(326, 1.7)+w)/2; cx_bg = rx_bg+w/2
        rx_oe = (0.80*c_b+w)/2; cx_oe = w/2+rx_oe+0.60*(rx_bg-rx_oe)
        cy_oe = (top+y_ob)/2; ry_oe = (top-y_ob)/2
        g = G('g', 0x67, sb=('R', 0.8), ax=cx_oe)
        g.ring(cx_oe, cy_oe, rx_oe, ry_oe, w, sq)
        g.ring(cx_bg, (y_bt+y_bb)/2, rx_bg, (y_bt-y_bb)/2, w, sq)
        y_ln = (y_ob+y_bt)/2; ry_ln = (y_ob-y_bt)/2; rx_ln = 0.60*rx_oe
        g.stroke(g.sk().arc(cx_oe, y_ln, rx_ln, ry_ln, 90, 180, sq).arc(cx_bg, y_ln, rx_ln+cx_bg-cx_oe, ry_ln, 180, 270, sq),
                 w, hide='01')
        # l'oreille, posée sur la hauteur d'x : son bord haut reste sur le repère, son bout libre s'évase vers le bas
        g.bar(x_sur_ovale(cx_oe, cy_oe, rx_oe, ry_oe, sq, X-w/2), 2*rx_o+w, X-w/2, hide='0', plat='haut')
        C.apertures['gorge du g'] = gorge
    else:
        cxg = rxb+w/2; xs = cxg+rxb
        g = G('g', 0x67, sb=('R', 'S'), ax=cxg)
        g.ring(cxg, cy, rxb, ry, w, sq)
        rh = (xs-0.3*w)/2; yh = -0.02*X; ryh = yh-(DSC-ov+w/2)
        g.stroke(g.sk().move(xs, X).line(xs, yh).arc(xs-rh, yh, rh, ryh, 0, -152, sq), w, c0='h', cote={0: 'droite'})

    # --- a : deux formes, choisies par le style — "variantes": {"a": "un-etage"}.
    if var('a') == 'un-etage':
        cxa = rxb+w/2; xsa = cxa+rxb
        g = G('a', 0x61, sb=('R', 'S'), ax=cxa)
        g.ring(cxa, cy, rxb, ry, w, sq); g.stem(xsa, 0, X, cote={0: 'droite'})
    else:
        c_ab = C.cnt(200, 1.3)
        xs = w+c_ab+w/2
        rx_b = (c_ab+w)/2; ybt = 0.60*X+0.3*C.dw-w/2
        g = G('a', 0x61, sb=(0.8, 'S'), ax=xs/2+w/4)
        g.ring(xs-rx_b, (ybt+bot)/2, rx_b, (ybt-bot)/2, w, sq)
        x_end = 0.9*w; a_end = 150-14*fw
        rx_s = (xs-x_end)/(1-math.cos(math.radians(a_end))); ry_s = 0.9*rx_s
        st = g.stroke(g.sk().move(xs, 0).line(xs, top-ry_s).arc(xs-rx_s, top-ry_s, rx_s, ry_s, 0, a_end, sq), w, c0='h',
                      cote={0: 'droite'})
        C.apertures['gorge du a'] = min(st.ends[1][0][1], st.ends[1][1][1])-(ybt+w/2)

    # --- s : petite panse, épine, grande panse — un seul geste, deux bouts libres.
    def s_shape(g, top_, bot_, c_bottom, ww, k):
        rx_b = (c_bottom+ww)/2; cx_b = rx_b+ww/2
        a_top = 34-22*fw
        ct, rx_t, ry_t, cb, ry_b = s_geometry(cx_b, top_, bot_, rx_b, k, a_top)
        sk = g.sk().arc(ct[0], ct[1], rx_t, ry_t, a_top, 270-16, k).arc(cb[0], cb[1], rx_b, ry_b, 90-16, -146-22*fw, k)
        g.stroke(sk, ww)
        return cx_b
    g = G('s', 0x73, sb=(0.6, 0.6)); g.ax = s_shape(g, top, bot, C.cnt(230, 1.2), w, sq)

    # --- f t j : fût + crochet, d'un seul geste (deux bouts libres) ; la barre est posée sous la hauteur d'x : son bord
    #     haut reste sur le repère.
    rin = 62-0.12*C.dw; r = rin+w/2
    xf = 0.55*w+30+w/2; cyf = ASC+ov-w/2-r
    g = G('f', 0x66, sb=(0.35, 0.22))
    g.stroke(g.sk().move(xf, 0).line(xf, cyf).arc(xf+r, cyf, r, r, 180, 40), w, c0='h')
    g.bar(0, xf+w/2+0.72*w+52, X-w/2, plat='haut')
    xt = 0.45*w+26+w/2; ttop = X+(ASC-X)*0.6; cyt = bot+r
    if var('t') == 'droit':
        g = G('t', 0x74, sb=(0.35, 0.35)); g.stem(xt, 0, ttop)
    else:
        g = G('t', 0x74, sb=(0.35, 0.3))
        g.stroke(g.sk().move(xt, ttop).line(xt, cyt).arc(xt+r, cyt, r, r, 180, 322), w, c0='h')
    g.bar(0, xt+w/2+0.66*w+48, X-w/2, plat='haut')
    ydot = ASC+0.5*ov-hp/2                        # le haut du point au-dessus de l'ascendante, comme dans la base sans
    xj = 2*r+0.1*w; cyj = DSC-ov+w/2+r
    g = G('j', 0x6A, lref=xj-w/2)
    g.stroke(g.sk().move(xj, X).line(xj, cyj).arc(xj-r, cyj, r, r, 0, -155), w, c0='h')
    g.point(xj, ydot, dd)
    g = G('i', 0x69); g.stem(w/2, 0, X); g.point(w/2, ydot, dd)
    g = G('dotlessi', 0x131); g.stem(w/2, 0, X)
    if var('l') == 'pied':
        g = G('l', 0x6C, sb=('S', 0.3)); g.stroke(g.sk().move(w/2, ASC).line(w/2, cyt).arc(w/2+r, cyt, r, r, 180, 322), w, c0='h')
    else:
        g = G('l', 0x6C); g.stem(w/2, 0, ASC)

    # --- k : fût ; le bras part du fût (bout tenu) ; la jambe part du bras (bout tenu) et se pose sur la ligne (libre).
    def k_like(g, ww, htop, Wk, y_low, y_leg, stem_top):
        st = g.stem(ww/2, 0, stem_top, ww)
        e0 = (st.xat(y_low, 'e'), y_low)
        arm = g.band(F(e0), (Wk, htop), ww, 'L', ((e0[0]-0.35*ww, y_low), vd), ('h', htop), hide='0')
        J = (arm.xat(y_leg), y_leg)
        g.diag((Wk+0.1*ww, 0), 'r', F(J), 'c', ww, ct=arm.cline, hide='1')
    g = G('k', 0x6B, sb=('S', 'D')); k_like(g, w, X, 255+1.1*w, 0.20*X, 0.47*X, ASC)

    # --- v w x y z : diagonales. Les pointes partagées sont tenues ; les bouts sur les repères sont libres.
    Wv = 300+1.05*w
    g = G('v', 0x76, sb=('D', 'D'), ax=Wv/2)
    g.zig([(0, X), (Wv/2, 0), (Wv, X)], w)
    Ww = 2*(262+0.82*w)-1.0*w
    g = G('w', 0x77, sb=('D', 'D'), ax=Ww/2)
    a1 = Ww*0.27
    g.zig([(0, X), (a1, 0), (Ww/2, X), (Ww-a1, 0), (Ww, X)], w)
    Wx = 290+0.98*w
    g = G('x', 0x78, sb=('D', 'D'), ax=Wx/2)
    g.diag((0, 0), 'l', (Wx, X), 'r', w); g.diag((Wx, 0), 'r', (0, X), 'l', w)
    if var('y') == 'queue-courbe':
        g = G('y', 0x79, sb=('D', 'D'), ax=Wv/2)
        cBq, cTq, _, _ = _diag_geom(g.f((Wv/2, 0)), 'c', g.f((Wv, X)), 'r', w)
        axe_q = Line(cBq, cTq, w)
        droit = lambda q: (q[0]-(q[1]-C.pivot)*C.t, q[1])
        hq, bq = droit(cTq), droit(cBq)
        uq = unit(sub(bq, hq))
        phq = math.atan2(-uq[0], -uq[1])
        yTq = cyj-r*math.sin(phq); xTq = hq[0]+(yTq-hq[1])*uq[0]/uq[1]
        g.stroke(g.sk().move(*hq).line(xTq, yTq).arc(xTq-r*math.cos(phq), cyj, r, r, -math.degrees(phq), -155), w, c0='h')
        g.diag((Wv/2, 0), 'c', (0, X), 'l', w, cb=axe_q.cline, hide='0')
    else:
        g = G('y', 0x79, sb=('D', 'D'), ax=Wv/2)
        cB, cT, _, _ = _diag_geom(g.f((Wv/2, 0)), 'c', g.f((Wv, X)), 'r', w)
        rt = Line(cB, cT, w)
        p_dsc = (rt.xat(DSC), DSC)
        long_ = g.seg(F(p_dsc), F(rt.b), w, ('h', DSC), ('h', X))
        g.diag((Wv/2, 0), 'c', (0, X), 'l', w, cb=long_.cline, hide='0')
    # z : la barre du haut est libre à gauche, tenue à droite par la diagonale ; celle du bas l'inverse ; la diagonale
    #     est tenue à ses deux bouts (une liaison : elle ne s'évase pas).
    Wz = 268+0.92*w
    g = G('z', 0x7A, sb=(0.5, 0.5))
    dz = g.diag((0, 0), 'l', (0.97*Wz, X), 'r', w, libre='')
    g.bar(0.03*Wz, 0.97*Wz, X-w/2, c1=g.coin(dz, (0.97*Wz, X)), libre='0', plat='haut')
    g.bar(0, Wz, w/2, c0=g.coin(dz, (0, 0)), libre='1', plat='bas')

    # --- œ : le o et le e partagent leur trait commun.
    g = G('oe', 0x153, sb=('R', 0.62))
    g.ring(cx_o, cy, rx_o, ry, w, sq); e_parts(g, 2*rx_o)

    # ======================================================================== CAPITALES
    topC, botC = CAP+ovc-W/2, -ovc+W/2
    cyC = CAP/2; ryC = (topC-botC)/2
    bar_uc = CAP*0.5+0.25*W

    c_H = C.cnt(393, 1.1, True)
    xh2 = W+c_H+W/2
    g = G('H', 0x48, 'uc'); g.stem(W/2, 0, CAP, W); g.stem(xh2, 0, CAP, W); g.bar(W/2, xh2, bar_uc, W, libre='')
    if var('I') == 'empattements':
        WI = 0.26*CAP+1.3*W
        g = G('I', 0x49, 'uc', ax=WI/2); g.stem(WI/2, 0, CAP, W, libre='')
        g.bar(0, WI, CAP-W/2, W, plat='haut'); g.bar(0, WI, W/2, W, plat='bas')
    else:
        g = G('I', 0x49, 'uc'); g.stem(W/2, 0, CAP, W)

    # E F L : le fût porte ses bras à ses bouts — un coin : il ne s'évase que vers l'extérieur, coupe droite.
    def arm(c): return W+c+0.45*C.dW
    g = G('E', 0x45, 'uc', ('S', 0.42)); g.stem(W/2, 0, CAP, W, libre='', cote={0: 'gauche', 1: 'gauche'})
    g.bar(W/2, arm(220), CAP-W/2, W, libre='1', plat='haut'); g.bar(W/2, arm(195), bar_uc, W, libre='1')
    g.bar(W/2, arm(240), W/2, W, libre='1', plat='bas')
    g = G('F', 0x46, 'uc', ('S', 0.36)); g.stem(W/2, 0, CAP, W, libre='0', cote={1: 'gauche'})
    g.bar(W/2, arm(220), CAP-W/2, W, libre='1', plat='haut'); g.bar(W/2, arm(195), bar_uc-0.3*W, W, libre='1')
    g = G('L', 0x4C, 'uc', ('S', 0.2)); g.stem(W/2, 0, CAP, W, libre='1', cote={0: 'gauche'})
    g.bar(W/2, arm(205), W/2, W, libre='1', plat='bas')
    WT = 2*(0.31*CAP+0.3*C.dW)+W
    g = G('T', 0x54, 'uc', (0.2, 0.2), ax=WT/2); g.bar(0, WT, CAP-W/2, W, plat='haut'); g.stem(WT/2, 0, CAP, W, libre='0')

    # --- O C G Q : la panse capitale de référence.
    c_O = C.cnt(640, 1.3, True)
    rxO = (c_O+W)/2; cxO = rxO+W/2
    g = G('O', 0x4F, 'uc', ('R', 'R'), ax=cxO); g.ring(cxO, cyC, rxO, ryC, W, sqc)
    rx = (0.90*c_O+W)/2; cx = rx+W/2
    g = G('C', 0x43, 'uc', ('R', 0.5), ax=cx); g.stroke(g.sk().arc(cx, cyC, rx, ryC, 40, 320, sqc), W)
    # G : la courbe remonte tout droit jusqu'au dessus de la barre ; ce bout est tenu par la barre (à fleur d'elle), la
    # barre est libre à gauche et cachée dans le trait à droite.
    rx = (0.95*c_O+W)/2; cx = rx+W/2
    g = G('G', 0x47, 'uc', ('R', 0.88), ax=cx)
    st = g.stroke(g.sk().arc(cx, cyC, rx, ryC, 40, 360, sqc).line(cx+rx, bar_uc+W/2), W, c1='h', libre='0')
    inner = st.ends[1][1]
    g.seg((cx, bar_uc), (cx+rx, bar_uc), W, 'v', ((inner[0]+OVH, inner[1]), vd), hide='1')
    g = G('Q', 0x51, 'uc', ('R', 'R'), ax=cxO); g.ring(cxO, cyC, rxO, ryC, W, sqc)
    a = math.radians(-58)
    g.seg((cxO+rxO*math.cos(a), cyC+ryC*math.sin(a)), (cxO+rxO*1.02, DSC/2), W, 'perp', ('h', DSC/2), hide='0')

    # --- D P R B : fût + panse d'un geste (barre, demi-ovale, barre), bouts cachés dans le fût. Le fût est un coin en
    #     haut (et en bas pour D B) : il s'évase vers la gauche, sa coupe reste à fleur de la panse.
    def bowl(g, stem, y_top, y_bot, c_in, kR, end_at_waist=False):
        ryb = (y_top-y_bot)/2; cyb = (y_top+y_bot)/2
        R = kR*c_in+W/2
        xc = W+c_in+W/2-R
        sk = g.sk().moveF((stem.xat(y_top, 'e')-OVH, y_top)).line(xc, y_top).arc(xc, cyb, R, ryb, 90, -90, sqc)
        if end_at_waist:
            return g.stroke(sk, W, c0='v', hide='01'), xc, R
        sk.lineF((stem.xat(y_bot, 'e')-OVH, y_bot))
        return g.stroke(sk, W, c0='v', c1='v', hide='01'), xc, R
    g = G('D', 0x44, 'uc', ('S', 'R')); st = g.stem(W/2, 0, CAP, W, libre='', cote={0: 'gauche', 1: 'gauche'})
    bowl(g, st, CAP-W/2, W/2, C.cnt(470, 1.1, True), 0.62)
    ybP = 0.40*CAP
    c_P = C.cnt(290, 0.77, True)+0.2*C.dW
    g = G('P', 0x50, 'uc', ('S', 0.85)); st = g.stem(W/2, 0, CAP, W, libre='0', cote={1: 'gauche'})
    bowl(g, st, CAP-W/2, ybP+W/2, c_P, 0.56)
    WR = W+c_P+W+0.25*W+25
    g = G('R', 0x52, 'uc', ('S', 'D')); st = g.stem(W/2, 0, CAP, W, libre='0', cote={1: 'gauche'})
    _, xcP, RP = bowl(g, st, CAP-W/2, ybP+W/2, c_P, 0.56)
    if var('R') == 'jambe-courbe':
        rl_ = 0.24*CAP; xl_ = WR-W/2-rl_
        x0_ = min(xl_-1, xcP-0.05*RP)
        g.stroke(g.sk().move(x0_, ybP+W/2).line(xl_, ybP+W/2).arc(xl_, ybP+W/2-rl_, rl_, rl_, 90, 0, sqc).line(xl_+rl_, 0), W, c1='h', hide='0')
    else:
        g.diag((WR, 0), 'r', (xcP-0.05*RP, ybP+W/2), 'c', W, hide='1')
    ymB = 0.53*CAP
    g = G('B', 0x42, 'uc', ('S', 0.55)); st = g.stem(W/2, 0, CAP, W, libre='', cote={0: 'gauche', 1: 'gauche'})
    bowl(g, st, CAP-W/2, ymB, C.cnt(255, 0.77, True)+0.25*C.dW, 0.56, end_at_waist=True)
    bowl(g, st, ymB, W/2, C.cnt(290, 0.77, True)+0.25*C.dW, 0.56)

    # --- U J : fûts et demi-panse d'un seul geste ; les parties droites qui finissent sur la capitale sont des fûts.
    c_U = 0.95*c_H; x2 = W+c_U+W/2
    rxU = (x2-W/2)/2; cyU = botC+rxU
    g = G('U', 0x55, 'uc', (0.9, 0.9), ax=W/2+rxU)
    g.stroke(g.sk().move(W/2, CAP).line(W/2, cyU).arc(W/2+rxU, cyU, rxU, rxU, 180, 360, sqc).line(x2, CAP), W, c0='h', c1='h')
    rJ = (C.cnt(170, 0.6, True)+W)/2+W/2
    xsJ = 2*rJ-W/2
    g = G('J', 0x4A, 'uc', (0.35, 'S'))
    g.stroke(g.sk().move(xsJ, CAP).line(xsJ, botC+rJ).arc(xsJ-(rJ-W/2), botC+rJ, rJ-W/2, rJ, 0, -160, sqc), W, c0='h')
    g = G('S', 0x53, 'uc', (0.62, 0.62)); g.ax = s_shape(g, topC, botC, C.cnt(330, 1.1, True), W, sqc)

    # --- A V W M N X Y Z K : diagonales posées sur les repères ; pointes tenues, coupées à plat.
    WA = 0.80*CAP+0.7*W
    g = G('A', 0x41, 'uc', ('D', 'D'), ax=WA/2)
    dl, dr = g.zig([(0, 0), (WA/2, CAP), (WA, 0)], W)
    yA = 0.28*CAP+W/2
    g.seg(F((dl.xat(yA), yA)), F((dr.xat(yA), yA)), W, dl.cline, dr.cline, hide='01')
    WV = 0.95*WA
    g = G('V', 0x56, 'uc', ('D', 'D'), ax=WV/2)
    g.zig([(0, CAP), (WV/2, 0), (WV, CAP)], W)
    WW = 2*(0.60*CAP+0.6*W)-1.0*W
    g = G('W', 0x57, 'uc', ('D', 'D'), ax=WW/2)
    a1 = WW*0.27
    g.zig([(0, CAP), (a1, 0), (WW/2, CAP), (WW-a1, 0), (WW, CAP)], W)
    # M N : la diagonale entre dans le haut du fût ; le fût y est un coin (il ne s'évase que vers l'extérieur).
    WM = 0.90*CAP+1.2*W
    g = G('M', 0x4D, 'uc')
    s1 = g.stem(W/2, 0, CAP, W, libre='0', cote={1: 'gauche'}); s2 = g.stem(WM-W/2, 0, CAP, W, libre='0', cote={1: 'droite'})
    g.zig([TL(s1), (WM/2, 0), TR(s2)], W, libre='')
    WN = 2*W+C.cnt(420, 1.1, True)
    g = G('N', 0x4E, 'uc')
    s1 = g.stem(W/2, 0, CAP, W, libre='0', cote={1: 'gauche'}); s2 = g.stem(WN-W/2, 0, CAP, W, libre='1', cote={0: 'droite'})
    g.diag(BR(s2), 'r', TL(s1), 'l', W, libre='')
    WX = 0.66*CAP+0.8*W
    g = G('X', 0x58, 'uc', ('D', 'D'), ax=WX/2)
    g.diag((0, 0), 'l', (WX, CAP), 'r', W); g.diag((WX, 0), 'r', (0, CAP), 'l', W)
    # Y : chaque bras est défini par son bord EXTÉRIEUR ; libre en haut, tenu en bas (coupé le long de l'autre bras).
    #     Bras et fût se rejoignent par leur taille : le bord extérieur d'un bras, à son bout tenu, est à une demi-taille
    #     de son axe, et il tombe sur le VRAI bord du fût (creusé) à la hauteur yv (st.xat lit le bord tracé).
    WY = 0.94*WA; yv = 0.44*CAP
    g = G('Y', 0x59, 'uc', ('D', 'D'), ax=WY/2)
    st = g.stem(WY/2, 0, yv+W*0.4, W, hide='1')
    jl, jr = (st.xat(yv, 'w'), yv), (st.xat(yv, 'e'), yv)
    tl, tr = g.f((0, CAP)), g.f((WY, CAP))

    def bras(e0, e1, c0, c1, libre):
        nb = mul(left(unit(sub(e1, e0))), prof.taille(W)/2)
        return g.seg(F(add(e0, nb)), F(add(e1, nb)), W, c0, c1, libre=libre)
    bras(tl, jl, ('h', CAP), (jr, sub(tr, jr)), '0')
    bras(jr, tr, (jl, sub(tl, jl)), ('h', CAP), '1')
    WZ = 0.57*CAP+0.7*W
    g = G('Z', 0x5A, 'uc', (0.45, 0.45))
    dZ = g.diag((0, 0), 'l', (0.97*WZ, CAP), 'r', W, libre='')
    g.bar(0.03*WZ, 0.97*WZ, CAP-W/2, W, c1=g.coin(dZ, (0.97*WZ, CAP)), libre='0', plat='haut')
    g.bar(0, WZ, W/2, W, c0=g.coin(dZ, (0, 0)), libre='1', plat='bas')
    g = G('K', 0x4B, 'uc', ('S', 'D')); k_like(g, W, CAP, 0.55*CAP+0.9*W, 0.20*CAP, 0.50*CAP, CAP)

    # --- Œ : le O et le E partagent le fût (tenu à ses deux bouts par les bras, et à gauche par l'anneau).
    rx = (0.80*c_O+W)/2; cx = rx+W/2; xs = cx+rx
    g = G('OE', 0x152, 'uc', ('R', 0.42))
    g.ring(cx, cyC, rx, ryC, W, sqc); g.stem(xs, 0, CAP, W, libre='')
    e_arm = lambda c: xs+W/2+c+0.45*C.dW
    g.bar(xs, e_arm(210), CAP-W/2, W, libre='1', plat='haut'); g.bar(xs, e_arm(185), bar_uc, W, libre='1')
    g.bar(xs, e_arm(230), W/2, W, libre='1', plat='bas')

    # ======================================================================== CHIFFRES
    fig = lambda name, uni, sb, ax=None: G(name, uni, 'fig', sb, ax)
    W0 = 0.52*CAP+1.0*W
    if var('0') == 'barre':
        W0b = W0+0.5*W; rx0_ = (W0b-W)/2
        q0_ = signes.sur_rayon((W0b/2, cyC, rx0_, ryC), sqc, (rx0_-W/2, ryC-W/2))
        g = fig('zero', 0x30, ('R', 'R'), W0b/2); g.ring(W0b/2, cyC, rx0_, ryC, W, sqc)
        g.seg((W0b-q0_[0], 2*cyC-q0_[1]), q0_, W, hide='01')
    else:
        g = fig('zero', 0x30, ('R', 'R'), W0/2); g.ring(W0/2, cyC, (W0-W)/2, ryC, W, sqc)
        if var('0') == 'pointe': g.point(W0/2, cyC, dd)

    # 1 : drapeau + fût ; le drapeau est libre à son départ (coupé en travers), tenu au haut du fût.
    x1 = 140+0.4*W
    g = fig('one', 0x31, (0.7, 1.3))
    pied1 = var('1') == 'pied'
    st = g.stem(x1+W/2, 0, CAP, W, libre='' if pied1 else '0')
    g.diag((x1-165-0.3*W, 0.68*CAP), 'l', TR(st), 'r', W, cb='perp', libre='0')
    if pied1:
        l1_ = 0.15*CAP+0.5*W; g.bar(x1+W/2-l1_, x1+W/2+l1_, W/2, W, plat='bas')

    # 2 : boucle (libre au départ), droite tangente jusqu'au pied (cachée), base posée sur la ligne.
    W2 = 0.45*CAP+1.1*W
    rx2 = (W2-W)/2; cx2 = W2/2; ry2 = 0.25*(topC-botC); cy2 = topC-ry2

    def miss(th):
        P_ = super_arc(cx2, cy2, rx2, ry2, sqc, 158, th)[-1]
        T = unit(sub(P_[3], P_[2]))
        return cross(T, sub((0.0, 0.0), P_[3]))+W/2, P_[3], T
    lo, hi = -75.0, 20.0
    for _ in range(50):
        m = (lo+hi)/2
        if miss(m)[0] > 0: lo = m
        else: hi = m
    th = (lo+hi)/2
    _, Pe, Te = miss(th)
    foot = add(Pe, mul(Te, (Pe[1]-W/2)/(-Te[1])))
    g = fig('two', 0x32, (0.55, 0.55))
    st = g.stroke(g.sk().arc(cx2, cy2, rx2, ry2, 158, th, sqc).line(*foot), W, c1=('h', W-OVH), hide='1')
    west = (st.R[-1][1], sub(st.R[-1][2], st.R[-1][1]))
    g.seg((0, W/2), (W2, W/2), W, west, 'v', libre='1', plat='bas')

    # 3 : deux panses ; celle du haut finit cachée dans la barre de taille de celle du bas, qui part libre.
    W3 = 0.46*CAP+1.1*W
    tot = (CAP+2*ovc-W)/2
    ryl = 0.5*(bar_uc-(-ovc+W/2)); ryu = tot-ryl            # la taille du 3 sur la ligne des barres (E, H) : alignées
    rxl = (W3-W)/2; rxu = 0.88*rxl
    cxl = W3/2+0.03*W3; y_w = botC+2*ryl
    g = fig('three', 0x33, (0.5, 'R'))
    g.stroke(g.sk().arc(cxl, y_w+ryu, rxu, ryu, 152, -90, sqc), W, hide='1')
    g.stroke(g.sk().move(cxl-0.30*rxl, y_w).line(cxl, y_w).arc(cxl, y_w-ryl, rxl, ryl, 90, -152, sqc), W, c0='v')

    # 4 : fût, diagonale, barre.
    W4 = 0.55*CAP+1.15*W; xs4 = 0.74*W4; yb4 = 0.26*CAP-0.1*C.dW+W/2
    g = fig('four', 0x34, (0.2, 0.5))
    if var('4') == 'ouvert':
        st = g.stem(xs4, 0, yb4+0.36*CAP)
        dg = g.diag((0, yb4-W/2), 'l', (xs4-W/2-0.07*CAP, CAP), 'r', W, libre='1')
    else:
        st = g.stem(xs4, 0, CAP, libre='0')
        dg = g.diag((0, yb4-W/2), 'l', TR(st), 'r', W, libre='')
    g.seg((0, yb4), (W4, yb4), W, dg.side('w'), 'v', libre='1')

    # 5 : drapeau (posé sur la capitale), fût court (un coin à ses deux bouts), puis la grande panse, libre au bout.
    W5 = 0.48*CAP+1.1*W
    xs5 = W/2+0.04*W5
    cx5 = 0.47*W5; rx5 = W5-W/2-cx5; ry5 = 0.2964*(CAP-W/2-botC); cy5 = botC+ry5; y_bt = cy5+ry5
    g = fig('five', 0x35, (0.55, 'R'))
    st = g.stem(xs5, y_bt-W/2, CAP, W, libre='', cote={0: 'gauche', 1: 'gauche'})
    g.bar(xs5, 0.90*W5, CAP-W/2, W, libre='1', plat='haut')
    g.stroke(g.sk().moveF((st.xat(y_bt, 'e')-OVH, y_bt)).line(cx5, y_bt).arc(cx5, cy5, rx5, ry5, 90, -150, sqc), W, c0='v', hide='0')

    # 9 : UN geste — boucle, descente droite, crochet ; le départ est caché dans la descente. 6 = le 9 retourné.
    W9 = 0.50*CAP+1.1*W
    rx9 = (W9-W)/2; cx9 = W9/2; ry9 = 0.309*(topC-botC); cy9 = topC-ry9; xs9 = cx9+rx9
    rh9 = 1.011*rx9; ryh9 = 0.269*(topC-botC); yh9 = botC+ryh9

    def nine(g):
        g.stroke(g.sk().arc(cx9, cy9, rx9, ry9, 360, 0, sqc).line(xs9, yh9).arc(xs9-rh9, yh9, rh9, ryh9, 0, -148, sqc), W, libre='1')
    g = fig('nine', 0x39, (0.6, 'R')); nine(g)
    g = fig('six', 0x36, ('R', 0.6)); g.pre = lambda p: (W9-p[0], CAP-p[1]); nine(g)

    # 7 : la barre (posée sur la capitale) libre à gauche, tenue à droite ; la diagonale libre au pied.
    W7 = 0.48*CAP+0.9*W
    g = fig('seven', 0x37, (0.5, 0.3))
    d7 = g.diag((0.2*W7, 0), 'l', (W7, CAP), 'r', W, libre='0')
    g.bar(0, W7, CAP-W/2, W, c1=g.coin(d7, (W7, CAP)), libre='0', plat='haut')
    if var('7') == 'barre':
        l7 = 0.19*CAP+0.5*W; x7 = 0.576*W7+0.04*W
        g.bar(x7-l7, x7+l7, 0.47*CAP, W)

    # 8 : deux anneaux fermés.
    W8 = 0.48*CAP+1.1*W
    rxl8 = (W8-W)/2; cyl8 = botC+ryl
    g = fig('eight', 0x38, ('R', 'R'), W8/2)
    g.ring(W8/2, cyl8, rxl8, ryl, W, sqc); g.ring(W8/2, cyl8+ryl+ryu, 0.86*rxl8, ryu, W, sqc)

    We = 0.50*CAP+1.0*W; rxe = (We-W)/2
    g = fig('euro', 0x20AC, (0.4, 0.5))
    g.stroke(g.sk().arc(We/2+0.06*We, cyC, rxe, ryC, 42, 318, sqc), W)
    for dy in (0.085*CAP+0.2*W, -0.085*CAP-0.2*W):
        g.bar(0, We/2+0.06*We+0.2*rxe, cyC+dy, 0.72*W)

    # ======================================================================== PONCTUATION
    pun = lambda name, uni, sb, ax=None: G(name, uni, 'punct', sb, ax)
    g = pun('period', 0x2E, (0.85, 0.85)); g.point(hp/2, hp/2, dd)

    # LA VIRGULE part du point : un seul arc de cercle régulier (règle 9 bis), tangent à la verticale en haut — sa coupe
    # du haut est donc à plat, à la hauteur du point, et large comme lui —, qui descend vers la gauche en s'affinant
    # (de la largeur du point à 0,55 de celle-ci) et finit par une coupe évasée en creux, comme tout bout libre.
    v_bas, v_dec = 0.95*hp, 0.48*hp                    # la queue descend de v_bas sous la ligne, recule de v_dec
    v_R = ((hp+v_bas)**2+v_dec**2)/(2*v_dec)           # rayon du cercle qui passe par la tête et la queue
    v_th = math.degrees(math.asin((hp+v_bas)/v_R))

    def comma(g, dy=0.0, rot=None):
        g.pre = rot
        g.stroke(g.sk().arc(hp/2-v_R, hp+dy, v_R, v_R, 0, -v_th, KC), (dd, 0.55*dd))
    half = lambda cx_, cy_: (lambda p: (2*cx_-p[0], 2*cy_-p[1]))
    v_mil = (hp-v_bas)/2                                # le milieu de la hauteur de la virgule : le centre du demi-tour
    g = pun('comma', 0x2C, (0.85, 0.85)); comma(g)
    g = pun('colon', 0x3A, (0.85, 0.85)); g.point(hp/2, hp/2, dd); g.point(hp/2, X-hp/2, dd)
    g = pun('semicolon', 0x3B, (0.85, 0.85)); comma(g); g.point(hp/2, X-hp/2, dd)
    g = pun('quoteright', 0x2019, (0.9, 0.9)); comma(g, CAP-hp)
    g = pun('quoteleft', 0x2018, (0.9, 0.9)); comma(g, CAP-hp, half(hp/2, CAP-hp+v_mil))
    stq = 1.32*hp; rq_ = half(hp/2, CAP-hp+v_mil)
    g = pun('quotedblright', 0x201D, (0.9, 0.9)); comma(g, CAP-hp); comma(g, CAP-hp, lambda q: (q[0]+stq, q[1]))
    g = pun('quotedblleft', 0x201C, (0.9, 0.9)); comma(g, CAP-hp, rq_); comma(g, CAP-hp, lambda q: (rq_(q)[0]+stq, rq_(q)[1]))
    g = pun('periodcentered', 0xB7, (0.85, 0.85)); g.point(hp/2, 0.44*X, dd)
    rdg = 0.105*CAP+0.25*w; wdg = 0.80*w
    g = pun('degree', 0xB0, (0.6, 0.9)); g.ring(rdg+wdg/2, CAP-rdg-wdg/2, rdg, rdg, wdg, sq)       # anneau fermé : sans bout
    g = pun('quotesingle', 0x27, (1, 1)); g.stem(w/2, CAP-210, CAP)
    g = pun('quotedbl', 0x22, (1, 1)); g.stem(w/2, CAP-210, CAP); g.stem(w*2.2+34, CAP-210, CAP)
    g = pun('exclam', 0x21, (1, 1)); g.stem(hp/2, 1.7*hp, CAP); g.point(hp/2, hp/2, dd)
    Wq = 0.44*CAP+0.5*w
    rq = (Wq-w)/2; ryq = 0.24*CAP-0.25*C.dw; r2 = 0.5*w+26
    xsq = Wq/2-0.15*rq; cq = (xsq+r2, CAP+ovc-w/2-ryq)
    g = pun('question', 0x3F, (0.6, 0.6))
    g.stroke(g.sk().arc(cq[0], cq[1], rq, ryq, 155, -90, sq).arc(cq[0], cq[1]-ryq-r2, r2, r2, 90, 180).line(xsq, 1.6*hp), w, c1='h')
    g.point(xsq, hp/2, dd)
    wd = w
    Wh = 215+0.35*w
    axe = 0.5*CAP
    g = pun('hyphen', 0x2D, (0.65, 0.65)); g.bar(0, Wh, axe, wd)
    g = pun('hyphen.bdc', None, (0.65, 0.65)); g.bar(0, Wh, X*0.5, wd)
    g = pun('endash', 0x2013, (0.45, 0.45)); g.bar(0, 500, axe, wd)
    g = pun('emdash', 0x2014, (0.3, 0.3)); g.bar(0, 940, axe, wd)
    ptop, pbot = CAP+70, DSC*0.62; pw = 170+0.4*w
    cyp = (ptop+pbot)/2; ryp = (ptop-pbot)/2-w/2; rxp = 1.6*pw-w/2
    g = pun('parenleft', 0x28, (1.0, 0.5)); g.stroke(g.sk().arc(1.6*pw, cyp, rxp, ryp, 118, 242), w)
    g = pun('parenright', 0x29, (0.5, 1.0)); g.stroke(g.sk().arc(-rxp*math.cos(math.radians(62)), cyp, rxp, ryp, -62, 62), w)
    g = pun('slash', 0x2F, (0.15, 0.15)); g.diag((0, -120), 'l', (300+0.3*w, CAP+40), 'r', wd)
    pwid = 430.0; pc = axe
    g = pun('minus', 0x2212, (0.8, 0.8)); g.bar(0, pwid, pc, wd)
    g = pun('plus', 0x2B, (0.8, 0.8)); g.bar(0, pwid, pc, wd); g.stem(pwid/2, pc-pwid/2, pc+pwid/2, wd)
    g = pun('equal', 0x3D, (0.8, 0.8)); g.bar(0, pwid, pc+48+0.45*w, wd); g.bar(0, pwid, pc-48-0.45*w, wd)
    sx = 0.36*pwid
    g = pun('multiply', 0xD7, (0.8, 0.8))
    g.seg((0, pc-sx), (2*sx, pc+sx), w); g.seg((0, pc+sx), (2*sx, pc-sx), w)
    pn = 0.17*CAP; en = 0.215*CAP+0.55*w
    Wn = 0.36*CAP+pn+en+1.1*w; xn = 0.5*(Wn-pn-en)
    g = pun('numbersign', 0x23, (0.6, 0.6))
    for x_ in (xn, xn+en): g.diag((x_, 0), 'c', (x_+pn, CAP), 'c', w)
    for y_ in (0.5*CAP-0.5*en, 0.5*CAP+0.5*en): g.bar(0, Wn, y_, w)
    ryp_ = 0.25*CAP-0.5*w; rxp_ = 0.105*CAP+0.34*w; lp_ = 2*rxp_+w
    Wp = 2*lp_+0.12*CAP+0.7*w; dp_ = 0.50*CAP
    g = pun('percent', 0x25, (0.6, 0.6))
    g.ring(0.5*lp_, CAP+ovc-w/2-ryp_, rxp_, ryp_, w, sqc); g.ring(Wp-0.5*lp_, -ovc+w/2+ryp_, rxp_, ryp_, w, sqc)
    g.diag((0.5*(Wp-dp_), 0), 'c', (0.5*(Wp+dp_), CAP), 'c', w)
    Wat = 0.975*CAP+1.43*w; hat, bat = 0.97*CAP, 0.55*DSC
    cya = 0.5*(hat+bat); Rya = 0.5*(hat-bat)-w/2; Rxa = 0.5*Wat-w/2
    r2x = 0.078*CAP+0.68*w; xsa = Wat-w/2-2*r2x
    rya_ = 0.24*(hat-bat)-w/2; rxa_ = 0.5*(xsa-1.5*w-(0.22*CAP-0.5*w))
    g = pun('at', 0x40, (0.6, 0.6))
    g.ring(xsa-rxa_, cya, rxa_, rya_, w, sqc)
    g.stroke(g.sk().move(xsa, cya+rya_+0.25*w).line(xsa, cya).arc(xsa+r2x, cya, r2x, 0.80*rya_, 180, 360)
             .arc(0.5*Wat, cya, Rxa, Rya, 0, 300, sqc), w, c0='h')
    He = CAP+2*ovc-w; y0e = -ovc+w/2
    rxb_e = 0.262*He+0.13*w; rxt_e = 0.178*He+0.10*w
    panse_e = (w/2+rxb_e, y0e+0.270*He, rxb_e, 0.270*He)
    boucle_e = (w/2+rxb_e+0.038*He, y0e+He-0.192*He, rxt_e, 0.192*He)
    pied_e = (w/2+2.60*rxb_e, 0.0)
    t1e, t2e, b1e = signes.esperluette(pied_e, boucle_e, panse_e, KC)
    pb_, tb_ = signes.sur_ovale(panse_e, KC, -32.0, 1)
    g = pun('ampersand', 0x26, (0.6, 0.5))
    g.stroke(g.sk().move(*pied_e).arc(*boucle_e, t1e, t2e, KC).arc(*panse_e, b1e, 328.0, KC)
             .line(pb_[0]+(0.24*He+0.22*w)*tb_[0], pb_[1]+(0.24*He+0.22*w)*tb_[1]), w, c0='h')
    # guillemets : deux chevrons ; chaque bras est libre à son bout ouvert (évasé, coupé en creux), la pointe est tenue.
    hgt = 0.56*X+0.5*w; dep = 150+0.9*w; wg = 0.68*w+8; ym = X*0.5   # guillemets : le trait des lettres (0,75 fût en gras), plus ouverts

    def chevron(g, x_apex, x_open):
        g.zig([(x_open, ym-hgt/2), (x_apex, ym), (x_open, ym+hgt/2)], wg, u=vd)
    step = 0.72*dep+0.9*w
    g = pun('guillemotleft', 0xAB, (0.5, 0.5)); chevron(g, 0, dep); chevron(g, step, step+dep)
    g = pun('guillemotright', 0xBB, (0.5, 0.5)); chevron(g, dep, 0); chevron(g, step+dep, step)
    g = pun('space', [0x20, 0xA0], None); g.width = 220+0.2*w

    # ======================================================================== ACCENTS
    wa = 6+0.75*w                                         # les accents suivent la graisse : 1 fût en maigre, 0,8 en gras (règle 52)

    def marks(sfx, base_y, scale, ok):
        ha = (0.25*X+0.22*w)*scale; y0 = base_y+46+0.2*w
        dxa = 0.78*ha
        g = G('acute'+sfx, 0xB4 if ok else None, 'mark'); g.diag((0, y0), 'l', (dxa, y0+ha), 'l', wa)
        g = G('grave'+sfx, 0x60 if ok else None, 'mark'); g.diag((dxa, y0), 'l', (0, y0+ha), 'l', wa)
        Wc = 230+1.7*wa; hc = 0.92*ha
        g = G('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=Wc/2)
        g.zig([(0, y0), (Wc/2, y0+hc), (Wc, y0)], wa)
        dm = 0.86*dd; hm = prof.bout(dm); gap = hm+40+0.25*w
        g = G('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=(hm+gap)/2)
        g.point(hm/2, y0+hm/2, dm); g.point(hm/2+gap, y0+hm/2, dm)
    marks('', X, 1.0, True); marks('.case', CAP, 0.78, False)
    # cédille : petite descente oblique puis boucle — un seul geste, le haut caché dans la lettre, le bout libre.
    rc = 30+0.32*w; a0 = math.radians(20)                 # le crochet s'ouvre avec le trait de l'accent (règle 52)
    Pt_y = -30-0.05*w; L = (8-Pt_y)/math.cos(a0)
    Ptc = (L*math.sin(a0), Pt_y)
    g = G('cedilla', 0xB8, 'mark', ax=0.0)
    g.stroke(g.sk().move(0, 8).line(*Ptc).arc(Ptc[0]-rc*math.cos(a0), Ptc[1]-rc*math.sin(a0), rc, rc, 20, -165), wa, libre='1')

    g = G('.notdef', None, 'uc'); g.stem(210, 0, CAP, 420, libre='')
    return C.glyphs
