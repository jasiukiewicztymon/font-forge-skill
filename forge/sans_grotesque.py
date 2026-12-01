"""sans_grotesque.py — le SQUELETTE NÉO-GROTESQUE de la base « sans » : le même outil que glyphs.py (plume ronde, trait
constant, bouts coupés droit), une autre charpente.

    "squelette": "grotesque"      dans un style de la base sans (glyphs.py passe la main à ces recettes)
    python3 nouveau.py sans-grotesque "Nom"      démarrer une police sur ce squelette (copie de ces recettes)

Ce qui change par rapport à la charpente géométrique (glyphs.py), et pourquoi :
  1. LES OUVERTURES SONT FERMÉES : c, e, s, a, g, C, G, S, J, 2, 3, 5, 6, 9 tournent loin (le c s'arrête à 34° de
     l'horizontale au lieu de 40°, le bas du e à 30°, 34° au plus gras pour que la bouche reste un blanc) : les bouts
     se regardent.
  2. LES BOUTS DES COURBES SONT COUPÉS SUR LES AXES : à l'HORIZONTALE pour les courbes qui finissent en montant ou en
     descendant (c e s a g C G J S 2 3 5 6 9 €, la tête du ?, les parenthèses), à la VERTICALE pour les crochets qui
     finissent à plat (f j t r, la queue courbe du y, le pied du l). Le trait se prolonge tout droit au-delà de la
     courbe, juste assez pour que la coupe le traverse (fonction coupe) : un coin de la coupe au bout de la courbe,
     l'autre un peu plus loin.
  3. LES LARGEURS SONT RÉGULIÈRES : le o 1,15 fois plus large que le n (1,19 en géométrique) ; en capitales, E F L P
     S T presque aussi larges que H, O C D G un peu plus larges (O = 1,4 E ; la géométrique a un O rond, 2,4 fois plus
     large que son E étroit).
  4. LES ARCHES ET LES PANSES QUITTENT LE FÛT SOUS SA TÊTE, en biais (A_N = 130°) : la tête du fût reste plate au-dessus
     de la fourche (la géométrique fait naître l'arche dans le fût, à la verticale ; l'humaniste la fait partir plus bas,
     plus couchée, à 142°).
  5. R À JAMBE DROITE (partie du milieu de la panse), G À ÉPERON (le fût droit descend jusqu'à la ligne sous la
     courbe), a À DEUX ÉTAGES À QUEUE (le fût tourne vers la droite au pied), panse du a à toit plat, g à un étage
     dont le crochet revient sous la panse.
Les diagonales, les signes, la ponctuation et les accents sont ceux de la base ; la tête du ? et les parenthèses
prennent la coupe horizontale, comme le bras de &, la cédille et le drapeau du 1, et le tour de @ la coupe verticale
(règle 42 bis : un bout de signe est un bout de trait). Les variantes de lettres sont les mêmes que celles de glyphs.py
(mêmes lettres, mêmes noms) ; leurs dessins suivent la charpente grotesque.

Toutes les cotes restent des fonctions linéaires (ou presque) de l'épaisseur du trait.
"""
import math
from pen import F, Line, KC, add, sub, mul, cross, unit, left, super_arc
# L'OUTIL de la base, repris tel quel : le master (Ctx) et la plume (Glyph) que build.py lit dans ce module, les
# accents composés (COMPOSITES), le trait d'union après une minuscule (APRES) et les gestes communs.
from glyphs import (Ctx, Glyph, OVH, BR, TR, TL, BL, s_geometry, x_sur_ovale, _diag_geom, APRES, COMPOSITES)
import variantes
import signes
import squelettes

SQUELETTE = 'grotesque'

# Les mêmes lettres et les mêmes noms que glyphs.py : "variantes" marche sur les trois charpentes. La PREMIÈRE entrée
# est la forme par défaut de ces recettes.
VARIANTES = {
    'a': {'deux-etages': "panse à toit plat, épaule coupée à l'horizontale, fût qui tourne vers la droite au pied (la queue)",
          'un-etage': "la panse et le fût du d, arrêté à la hauteur d'x"},
    'g': {'simple': "la panse et le fût du q ; le crochet revient sous la panse et finit coupé à l'horizontale",
          'deux-etages': "un œil posé sur la hauteur d'x, une boucle fermée sous la ligne, un lien à gauche, une oreille à plat"},
    'y': {'queue-droite': "la branche droite du v file tout droit sous la ligne",
          'queue-courbe': "la branche droite tourne à gauche sous la ligne : le crochet du j, coupé à la verticale"},
    'l': {'droit': "un fût nu, de la ligne de base à l'ascendante",
          'pied': "le fût tourne sur la ligne et repart vers la droite : le pied du t (ne se confond plus avec I)"},
    'I': {'baton': "un fût nu",
          'empattements': "le fût entre deux barres, en haut et en bas (ne se confond plus avec l ni avec 1)"},
    '0': {'plein': "un ovale", 'barre': "l'ovale, un peu élargi, traversé par une barre oblique cachée dans l'anneau à ses deux bouts",
          'pointe': "l'ovale avec un point au centre"},
    '7': {'simple': "une barre et une diagonale", 'barre': "la diagonale porte une courte barre à mi-hauteur"},
    't': {'crochet': "le fût tourne sur la ligne et repart vers la droite, coupé à la verticale", 'droit': "un fût droit coupé net sur la ligne : une croix"},
    'R': {'jambe-droite': "une diagonale droite, partie du milieu de la panse", 'jambe-courbe': "la jambe sort de la panse à l'horizontale, tourne et descend droit"},
    '4': {'ferme': "la diagonale rejoint le haut du fût", 'ouvert': "la diagonale monte seule ; le fût, plus court, ne la touche pas"},
    '1': {'drapeau': "un fût et un drapeau", 'pied': "le fût et le drapeau, posés sur une barre (ne se confond plus avec l)"},
}

HORIZ = (1.0, 0.0)


def fxy(a, k):
    """Le point de l'ovale unité (tension k) à l'angle paramétrique a (degrés)."""
    return super_arc(0.0, 0.0, 1.0, 1.0, k, a, a+0.5)[0][0]


def tangente(a, rx, ry, k, sens=1):
    """La direction du tracé sur l'ovale (rx, ry) à l'angle a : sens=1 anti-horaire, -1 horaire."""
    Q = super_arc(0.0, 0.0, 1.0, 1.0, k, a, a+0.5*sens)[0]
    return unit(((Q[1][0]-Q[0][0])*rx, (Q[1][1]-Q[0][1])*ry))


def bout(cx, cy, rx, ry, k, a, sens):
    """(point de l'ovale à l'angle a, direction du tracé qui en part dans le sens `sens`), espace droit."""
    p = fxy(a, k)
    return (cx+rx*p[0], cy+ry*p[1]), tangente(a, rx, ry, k, sens)


def ang_y(k, v, lo=0.0, hi=89.0):
    """L'angle (entre lo et hi) où l'ovale unité passe à la hauteur v (entre -1 et 1). Lecture exacte (dichotomie)."""
    for _ in range(50):
        m = (lo+hi)/2
        if fxy(m, k)[1] < v: lo = m
        else: hi = m
    return (lo+hi)/2


def ang_x(k, u, lo, hi):
    """L'angle (entre lo et hi, dans un quart où x croît avec l'angle) où l'ovale unité passe à l'abscisse u."""
    for _ in range(50):
        m = (lo+hi)/2
        if fxy(m, k)[0] < u: lo = m
        else: hi = m
    return (lo+hi)/2


def coupe(g, P, T, ww, u):
    """LA COUPE SUR UN AXE. Un bout de courbe coupé le long de la direction u (espace final : HORIZ à l'horizontale,
    C.vdir à la verticale). P : le bout de la courbe (espace droit) ; T : la direction qui SORT de la courbe par ce bout
    (espace droit). Le trait se prolonge tout droit depuis P, juste assez pour que la coupe le traverse : un coin de la
    coupe tombe au bout de la courbe, l'autre plus loin sur le prolongement. Rend (E, c) : le bout du prolongement
    (espace droit, à mettre dans le squelette) et la coupe à donner à g.stroke (c0= ou c1=)."""
    Pf = g.f(P); Tf = sub(g.f(add(P, T)), Pf); s = math.hypot(*Tf); Tf = (Tf[0]/s, Tf[1]/s)
    d = (ww/2)*abs(cross(u, left(Tf))/cross(u, Tf))          # de l'axe au coin le plus proche, le long du trait
    return add(P, mul(T, (2*d+1.0)/s)), (add(Pf, mul(Tf, d)), u)


def build_glyphs(C):
    squelettes.verifier(C.P, SQUELETTE, __name__)
    w, W = C.w, C.W
    X, CAP, ASC, DSC, ov, ovc = C.X, C.CAP, C.ASC, C.DSC, C.ov, C.ovc
    sq, sqc, fw = C.sq, C.sqc, C.fw
    G = C.glyph
    vd = C.vdir
    var = variantes.acces(C.P, VARIANTES, __name__)          # var('a') -> la forme choisie par le style (ou la forme par défaut)

    def ouvert(g, cx, cy, rx, ry, a0, a1, k, ww, u0=HORIZ, u1=HORIZ):
        """Une courbe ouverte (c, C, €, parenthèses) : l'arc de a0 à a1, chaque bout coupé sur un axe."""
        s = 1 if a1 > a0 else -1
        P0, T0 = bout(cx, cy, rx, ry, k, a0, -s); P1, T1 = bout(cx, cy, rx, ry, k, a1, s)
        E0, k0 = coupe(g, P0, T0, ww, u0); E1, k1 = coupe(g, P1, T1, ww, u1)
        return g.stroke(g.sk().move(*E0).line(*P0).arc(cx, cy, rx, ry, a0, a1, k).line(*E1), ww, c0=k0, c1=k1)

    def fin(g, sk, cx, cy, rx, ry, k, a1, sens, ww, u, **kw):
        """Finit un trait dont le dernier morceau est un arc arrivé à l'angle a1 dans le sens `sens` : coupe sur l'axe u."""
        P1, T1 = bout(cx, cy, rx, ry, k, a1, sens)
        E1, k1 = coupe(g, P1, T1, ww, u)
        return g.stroke(sk.line(*E1), ww, c1=k1, **kw)

    # ======================================================================== BAS DE CASSE
    top, bot = X+ov-w/2, -ov+w/2            # squelette des rondes : dépassent les repères de `ov`
    cy = X/2; ry = (top-bot)/2

    # --- la panse de référence : o. Un peu plus étroite que la géométrique (largeurs régulières : le o 1,15 fois plus
    #     large que le n, contre 1,19) ; la tension (squareness) est celle du style.
    c_o = C.cnt(326, 1.25)
    rx_o = (c_o+w)/2; cx_o = rx_o+w/2
    g = G('o', 0x6F, sb=('R', 'R'), ax=cx_o); g.ring(cx_o, cy, rx_o, ry, w, sq)

    # --- c : LA FIN DES COURBES OUVERTES. L'arc tourne loin (A_C = 34° de l'horizontale : les bouts se regardent) et
    #     chaque bout est coupé à l'horizontale, en haut comme en bas.
    A_C = 34.0
    rx = (0.95*c_o+w)/2; cx = rx+w/2
    g = G('c', 0x63, sb=('R', 0.62), ax=cx)
    ouvert(g, cx, cy, rx, ry, A_C, 360-A_C, sq, w)

    # --- e : la barre AU MILIEU (son axe juste au-dessus de la mi-hauteur d'x, il monte un peu en gras pour que la bouche
    #     reste un blanc) ; le trait part du dessous de la barre et monte TOUT DROIT jusqu'au-dessus de la barre (le flanc
    #     droit est vertical le long de la barre : l'œil y garde un angle droit, pas un coin en lame), tourne en un quart
    #     d'ovale plus court jusqu'au sommet, fait le tour par la panse et finit coupé à l'horizontale, tourné loin (A_E) :
    #     la bouche est étroite. Le bas a la même amplitude à toutes les graisses (règle 29) ; il s'arrête à peine plus tôt
    #     en gras.
    A_E = 30.0+0.07*(w-58)                                      # un peu plus ouvert en gras (la bouche reste un blanc)

    def e_parts(g, x_off):
        rx = (0.97*c_o+w)/2; cx = x_off+rx+w/2
        yb = cy+8+0.15*(w-58)                                   # axe de la barre
        y_bb = yb-w/2; y_v = yb+w/2                             # repères : dessous et dessus de la barre
        st = fin(g, g.sk().move(cx+rx, y_bb).line(cx+rx, y_v).arc(cx, y_v, rx, top-y_v, 0, 90, sq)
                 .arc(cx, cy, rx, ry, 90, 360-A_E, sq), cx, cy, rx, ry, sq, 360-A_E, 1, w, HORIZ, c0='h')
        inner = st.ends[0][1]
        g.seg((cx-rx, yb), (cx+rx, yb), w, 'v', ((inner[0]+OVH, inner[1]), vd), hide='01')
        C.apertures['bouche du e'] = y_bb-max(st.ends[1][0][1], st.ends[1][1][1])
        return cx
    g = G('e', 0x65, sb=('R', 0.66)); g.ax = e_parts(g, 0)

    # --- n h m u r : fûts + arches. L'ARCHE QUITTE LE FÛT SOUS SA TÊTE, en biais : son bout est caché sur l'axe du fût à
    #     l'angle A_N d'un ovale plus large que la lettre ; la tête du fût reste plate au-dessus de la fourche.
    c_n = C.cnt(266, 1.1)
    x0 = w/2; x1 = x0+w+c_n
    A_N = 130.0
    fxN, fyN = fxy(A_N, sq)
    ryN = 0.80*(x1-x0)/(1-fxN)                         # l'épaule : un ovale moins haut que large (le flanc droit est long)

    def arch(g, xa, xb, k=1.0):
        """Arche du n : de l'axe du fût xa (bout caché, angle A_N) par-dessus l'épaule jusqu'au fût droit xb, coupé sur
        la ligne. k < 1 : l'arche du r, arrêtée en haut et coupée à la verticale."""
        rx_ = k*(xb-xa)/(1-fxN); cx_ = xa-rx_*fxN; cy_ = top-ryN
        if k == 1.0:
            return g.stroke(g.sk().arc(cx_, cy_, rx_, ryN, A_N, 0, sq).line(cx_+rx_, 0), w, c1='h', hide='0')
        return fin(g, g.sk().arc(cx_, cy_, rx_, ryN, A_N, A_R, sq), cx_, cy_, rx_, ryN, sq, A_R, -1, w, vd, hide='0')

    def arch_u(g, xa, xb):
        """Le n retourné : du haut du fût gauche, par le bas, jusqu'à l'axe du fût droit xb (bout caché)."""
        rx_ = (xb-xa)/(1-fxN); cx_ = xa+rx_; cy_ = bot+ryN
        return g.stroke(g.sk().move(xa, X).line(xa, cy_).arc(cx_, cy_, rx_, ryN, 180, 180+A_N, sq), w, c0='h', hide='1')
    A_R = 66.0
    g = G('n', 0x6E, sb=('S', 0.92)); g.stem(x0, 0, X); arch(g, x0, x1)
    g = G('h', 0x68, sb=('S', 0.92)); g.stem(x0, 0, ASC); arch(g, x0, x1)
    c_m = 0.86*c_n; xm1 = x0+w+c_m; xm2 = xm1+w+c_m
    g = G('m', 0x6D, sb=('S', 0.92)); g.stem(x0, 0, X); arch(g, x0, xm1)
    # la seconde arche part de l'AXE de la première, sur son épaule, à la même hauteur que la première quitte le fût
    rx1_ = (xm1-x0)/(1-fxN); cx1_ = x0-rx1_*fxN; x_s2 = cx1_+rx1_*fxy(180-A_N, sq)[0]
    rx2_ = (xm2-x_s2)/(1-fxN); cx2_ = x_s2-rx2_*fxN
    g.stroke(g.sk().arc(cx2_, top-ryN, rx2_, ryN, A_N, 0, sq).line(xm2, 0), w, c1='h', hide='0')
    c_u = 0.96*c_n; xu1 = x0+w+c_u
    g = G('u', 0x75, sb=(0.92, 'S')); arch_u(g, x0, xu1); g.stem(xu1, 0, X)
    # r : l'arche du n, plus étroite, arrêtée juste après son sommet et coupée à la verticale.
    g = G('r', 0x72, sb=('S', 0.3)); g.stem(x0, 0, X); arch(g, x0, x1, k=0.80)

    # --- b d p q : fût + panse. La panse quitte le fût et y revient en biais, au même angle que l'arche.
    c_b = 0.97*c_o
    A_P = 180.0-A_N; fxP = fxy(A_P, sq)[0]
    rxb = (c_b+w)/2                                    # le rayon d'une panse ronde de même contre-forme (g à deux étages)

    def panse(g, xs, droite):
        """Panse accrochée au fût d'axe xs : à droite du fût (b p, droite=True) ou à gauche (d q). Rend son axe."""
        rxb_ = (w+c_b)/(1+fxP)
        if droite:
            cxb_ = xs+rxb_*fxP
            g.stroke(g.sk().arc(cxb_, cy, rxb_, ry, 180-A_P, A_P-180, sq), w, hide='01')
            return cxb_
        cxb_ = xs-rxb_*fxP
        g.stroke(g.sk().arc(cxb_, cy, rxb_, ry, A_P, 360-A_P, sq), w, hide='01')
        return cxb_
    for name, uni, left_stem, y0_, y1_ in (('b', 0x62, True, 0, ASC), ('d', 0x64, False, 0, ASC),
                                           ('p', 0x70, True, DSC, X), ('q', 0x71, False, DSC, X)):
        if left_stem:
            g = G(name, uni, sb=('S', 'R')); g.stem(w/2, y0_, y1_); g.ax = panse(g, w/2, True)
        else:
            xs = w/2+w+c_b
            g = G(name, uni, sb=('R', 'S')); g.stem(xs, y0_, y1_); g.ax = panse(g, xs, False)
    # --- g : deux formes, choisies par le style — "variantes": {"g": "deux-etages"}.
    if var('g') == 'deux-etages':
        # deux étages : le budget de glyphs.py (œil, gorge, boucle), avec la panse grotesque pour l'œil.
        y_ob = 0.34*X+w/2
        gorge = C.cnt(82, 0.52)
        y_bt = y_ob-w-gorge; y_bb = DSC-ov+w/2
        rx_bg = (C.cnt(310, 1.7)+w)/2; cx_bg = rx_bg+w/2
        rx_oe = (0.80*c_b+w)/2; cx_oe = w/2+rx_oe+0.60*(rx_bg-rx_oe)
        cy_oe = (top+y_ob)/2; ry_oe = (top-y_ob)/2
        g = G('g', 0x67, sb=('R', 0.8), ax=cx_oe)
        g.ring(cx_oe, cy_oe, rx_oe, ry_oe, w, sq)
        g.ring(cx_bg, (y_bt+y_bb)/2, rx_bg, (y_bt-y_bb)/2, w, sq)
        y_ln = (y_ob+y_bt)/2; ry_ln = (y_ob-y_bt)/2; rx_ln = 0.60*rx_oe
        g.stroke(g.sk().arc(cx_oe, y_ln, rx_ln, ry_ln, 90, 180, sq).arc(cx_bg, y_ln, rx_ln+cx_bg-cx_oe, ry_ln, 180, 270, sq),
                 w, hide='01')
        g.bar(x_sur_ovale(cx_oe, cy_oe, rx_oe, ry_oe, sq, X-w/2), 2*rx_o+w, X-w/2, hide='0')
        C.apertures['gorge du g'] = gorge
    else:
        # simple (défaut) : la panse et le fût du q ; le crochet revient sous la panse et finit coupé à l'horizontale.
        xs_g = w/2+w+c_b
        g = G('g', 0x67, sb=('R', 'S'))
        g.ax = panse(g, xs_g, False)
        rh = (xs_g-0.30*w)/2; yh = 0.02*X; ryh = yh-(DSC-ov+w/2)
        A_G = -166.0
        fin(g, g.sk().move(xs_g, X).line(xs_g, yh).arc(xs_g-rh, yh, rh, ryh, 0, A_G, sq), xs_g-rh, yh, rh, ryh, sq, A_G, -1,
            w, HORIZ, c0='h')

    # --- a : deux formes, choisies par le style — "variantes": {"a": "un-etage"}.
    if var('a') == 'un-etage':
        # un étage : la panse et le fût du d, avec le fût arrêté à la hauteur d'x ; même largeur que b d p q.
        xsa = w/2+w+c_b
        g = G('a', 0x61, sb=('R', 'S')); g.stem(xsa, 0, X); g.ax = panse(g, xsa, False)
    else:
        # deux étages (défaut), À QUEUE : la queue (le fût tourne vers la droite au pied, coupé sur la ligne), le fût,
        # l'épaule, coupée à l'horizontale ; une panse à TOIT PLAT qui part du fût, tourne à gauche et revient dans le
        # fût par en dessous, en montant.
        c_ab = C.cnt(232, 0.80)
        xs = w/2+w+c_ab
        ybt = 0.50*X-0.08*C.dw                                  # axe du toit de la panse (il descend un peu en gras : la gorge reste ouverte)
        g = G('a', 0x61, sb=(0.75, 0.55), ax=xs/2+w/4)
        # la queue : un quart d'ovale qui tourne le pied du fût vers la droite, puis un trait droit coupé sur la ligne
        beta = 24.0; R_q = 0.60*w+44; A_q = 0.20*w+8                  # A_q : hauteur de l'axe là où la queue redevient droite
        b_ = math.radians(beta)
        cyq = A_q+R_q*math.sin(b_)
        Aq = (xs+R_q*(1-math.cos(b_)), A_q)
        Tq = (Aq[0]+A_q*math.tan(b_), 0.0)
        rx_s = 0.5*(xs-w/2)+0.04*w; ry_s = 0.36*X; cy_s = top-ry_s
        a_sh = 158.0-0.20*(w-58)                                # l'épaule tourne loin ; un peu moins en gras (la gorge reste ouverte)
        st = fin(g, g.sk().move(*Tq).line(*Aq).arc(xs+R_q, cyq, R_q, R_q, 180+beta, 180).line(xs, cy_s)
            .arc(xs-rx_s, cy_s, rx_s, ry_s, 0, a_sh, sq), xs-rx_s, cy_s, rx_s, ry_s, sq, a_sh, 1, w, HORIZ, c0='h')
        # la panse : toit plat depuis l'axe du fût, puis un ovale qui tourne à gauche et revient dans le fût en montant
        rb_ = 0.60*(xs-w/2); xl_ = xs-0.82*rb_; cyb_ = (ybt+bot)/2; ryb_ = (ybt-bot)/2
        aE = ang_x(sq, (xs-xl_)/rb_, 270.0, 359.5)              # l'ovale repasse sur l'axe du fût : le bout y est caché
        g.stroke(g.sk().move(xs, ybt).line(xl_, ybt).arc(xl_, cyb_, rb_, ryb_, 90, aE, sq), w, hide='01')
        C.apertures['gorge du a'] = st.ends[1][0][1]-(ybt+w/2)  # de la coupe de l'épaule au toit de la panse

    # --- s : petite panse, épine, grande panse — un seul geste ; les deux bouts tournent loin, coupés à l'horizontale.
    def s_shape(g, top_, bot_, c_bottom, ww, k):
        rx_b = (c_bottom+ww)/2; cx_b = rx_b+ww/2
        a_top = 22-10*fw; a_bot = -158-10*fw
        ct, rx_t, ry_t, cb, ry_b = s_geometry(cx_b, top_, bot_, rx_b, k, a_top)
        P0, T0 = bout(ct[0], ct[1], rx_t, ry_t, k, a_top, -1)
        E0, k0 = coupe(g, P0, T0, ww, HORIZ)
        sk = g.sk().move(*E0).line(*P0).arc(ct[0], ct[1], rx_t, ry_t, a_top, 270-16, k).arc(cb[0], cb[1], rx_b, ry_b, 90-16, a_bot, k)
        fin(g, sk, cb[0], cb[1], rx_b, ry_b, k, a_bot, -1, ww, HORIZ, c0=k0)
        return cx_b
    g = G('s', 0x73, sb=(0.6, 0.6)); g.ax = s_shape(g, top, bot, C.cnt(240, 1.2), w, sq)

    # --- f t j : fût + crochet (quart d'ovale), d'un seul geste ; le crochet finit à plat, coupé à la verticale.
    rin = 62-0.12*C.dw; r = rin+w/2
    rf = r; xf = 0.55*w+30+w/2; cyf = ASC+ov-w/2-rf
    A_F = 70.0
    g = G('f', 0x66, sb=(0.35, 0.22))
    fin(g, g.sk().move(xf, 0).line(xf, cyf).arc(xf+1.25*rf, cyf, 1.25*rf, rf, 180, A_F), xf+1.25*rf, cyf, 1.25*rf, rf, KC, A_F,
        -1, w, vd, c0='h')
    g.bar(0, xf+w/2+0.68*w+56, X-w/2)
    xt = 0.45*w+26+w/2; ttop = X+(ASC-X)*0.6; cyt = bot+r
    A_T = 292.0
    # --- t : deux formes — "variantes": {"t": "droit"}. La barre ne change pas.
    if var('t') == 'droit':
        g = G('t', 0x74, sb=(0.35, 0.35)); g.stem(xt, 0, ttop)
    else:
        g = G('t', 0x74, sb=(0.35, 0.3))
        fin(g, g.sk().move(xt, ttop).line(xt, cyt).arc(xt+r, cyt, r, r, 180, A_T), xt+r, cyt, r, r, KC, A_T, 1, w, vd, c0='h')
    g.bar(0, xt+w/2+0.66*w+48, X-w/2)
    dd = C.P.get('dot', 1.15)*w
    ydot = ASC-dd/2+ov*0.5
    xj = 2*r+0.1*w; cyj = DSC-ov+w/2+r
    A_J = -112.0
    g = G('j', 0x6A, lref=xj-w/2)
    fin(g, g.sk().move(xj, X).line(xj, cyj).arc(xj-r, cyj, r, r, 0, A_J), xj-r, cyj, r, r, KC, A_J, -1, w, vd, c0='h')
    g.dot(xj, ydot, dd/2)
    g = G('i', 0x69); g.stem(w/2, 0, X); g.dot(w/2, ydot, dd/2)
    g = G('dotlessi', 0x131); g.stem(w/2, 0, X)
    # --- l : deux formes — "variantes": {"l": "pied"}.
    if var('l') == 'pied':
        # le pied du t : même rayon, même angle d'arrêt, même coupe ; seul le fût monte jusqu'à l'ascendante
        g = G('l', 0x6C, sb=('S', 0.3))
        fin(g, g.sk().move(w/2, ASC).line(w/2, cyt).arc(w/2+r, cyt, r, r, 180, A_T), w/2+r, cyt, r, r, KC, A_T, 1, w, vd, c0='h')
    else:
        g = G('l', 0x6C); g.stem(w/2, 0, ASC)

    # --- k : fût ; le bras part du fût ; la jambe part du bras (son bout est caché dans le bras).
    def k_like(g, ww, htop, Wk, y_low, y_leg, stem_top):
        st = g.stem(ww/2, 0, stem_top, ww)
        e0 = (st.xat(y_low, 'e'), y_low)
        arm = g.band(F(e0), (Wk, htop), ww, 'L', ((e0[0]-0.35*ww, y_low), vd), ('h', htop), hide='0')
        J = (arm.xat(y_leg), y_leg)
        g.diag((Wk+0.1*ww, 0), 'r', F(J), 'c', ww, ct=arm.cline, hide='1')
    g = G('k', 0x6B, sb=('S', 'D')); k_like(g, w, X, 250+1.1*w, 0.24*X, 0.50*X, ASC)

    # --- v w x y z : diagonales (celles de la base).
    Wv = 296+1.05*w
    g = G('v', 0x76, sb=('D', 'D'), ax=Wv/2)
    g.zig([(0, X), (Wv/2, 0), (Wv, X)], w)
    Ww = 2*(258+0.82*w)-1.0*w
    g = G('w', 0x77, sb=('D', 'D'), ax=Ww/2)
    a1 = Ww*0.27
    g.zig([(0, X), (a1, 0), (Ww/2, X), (Ww-a1, 0), (Ww, X)], w)
    Wx = 290+0.98*w
    g = G('x', 0x78, sb=('D', 'D'), ax=Wx/2)
    g.diag((0, 0), 'l', (Wx, X), 'r', w); g.diag((Wx, 0), 'r', (0, X), 'l', w)
    # --- y : deux formes, choisies par le style — "variantes": {"y": "queue-courbe"}.
    if var('y') == 'queue-courbe':
        # queue courbe : la branche droite du v descend sous la ligne puis tourne à gauche par le CROCHET DU J (même rayon,
        # même hauteur de centre, même angle d'arrêt, même coupe à la verticale).
        g = G('y', 0x79, sb=('D', 'D'), ax=Wv/2)
        cBq, cTq, _, _ = _diag_geom(g.f((Wv/2, 0)), 'c', g.f((Wv, X)), 'r', w)
        axe_q = Line(cBq, cTq, w)
        droit = lambda q: (q[0]-(q[1]-C.pivot)*C.t, q[1])
        hq, bq = droit(cTq), droit(cBq)
        uq = unit(sub(bq, hq))
        phq = math.atan2(-uq[0], -uq[1])
        yTq = cyj-r*math.sin(phq); xTq = hq[0]+(yTq-hq[1])*uq[0]/uq[1]
        cxq = xTq-r*math.cos(phq)
        fin(g, g.sk().move(*hq).line(xTq, yTq).arc(cxq, cyj, r, r, -math.degrees(phq), A_J), cxq, cyj, r, r, KC, A_J, -1, w, vd,
            c0='h')
        g.diag((Wv/2, 0), 'c', (0, X), 'l', w, cb=axe_q.cline, hide='0')
    else:
        g = G('y', 0x79, sb=('D', 'D'), ax=Wv/2)
        cB, cT, _, _ = _diag_geom(g.f((Wv/2, 0)), 'c', g.f((Wv, X)), 'r', w)
        rt = Line(cB, cT, w)
        p_dsc = (rt.xat(DSC), DSC)
        long_ = g.seg(F(p_dsc), F(rt.b), w, ('h', DSC), ('h', X))
        g.diag((Wv/2, 0), 'c', (0, X), 'l', w, cb=long_.cline, hide='0')
    Wz = 276+0.92*w
    g = G('z', 0x7A, sb=(0.5, 0.5))
    dz = g.diag((0, 0), 'l', (0.97*Wz, X), 'r', w)                 # les barres coupées le long de la diagonale (Glyph.coin)
    g.bar(0.03*Wz, 0.97*Wz, X-w/2, c1=g.coin(dz, (0.97*Wz, X))); g.bar(0, Wz, w/2, c0=g.coin(dz, (0, 0)))

    # --- œ : le o et le e partagent leur trait commun.
    g = G('oe', 0x153, sb=('R', 0.62))
    g.ring(cx_o, cy, rx_o, ry, w, sq); e_parts(g, 2*rx_o)

    # ======================================================================== CAPITALES
    # LARGEURS RÉGULIÈRES : E F L P S T presque aussi larges que H, O C D G un peu plus larges (O = 1,4 E).
    topC, botC = CAP+ovc-W/2, -ovc+W/2
    cyC = CAP/2; ryC = (topC-botC)/2
    bar_uc = CAP*0.5+0.25*W                              # repère : ligne des barres (H, E, G)

    c_H = C.cnt(412, 1.1, True)
    xh2 = W+c_H+W/2
    g = G('H', 0x48, 'uc'); g.stem(W/2, 0, CAP, W); g.stem(xh2, 0, CAP, W); g.bar(W/2, xh2, bar_uc, W)
    # --- I : deux formes — "variantes": {"I": "empattements"}.
    if var('I') == 'empattements':
        WI = 0.26*CAP+1.3*W
        g = G('I', 0x49, 'uc', ax=WI/2); g.stem(WI/2, 0, CAP, W); g.bar(0, WI, CAP-W/2, W); g.bar(0, WI, W/2, W)
    else:
        g = G('I', 0x49, 'uc'); g.stem(W/2, 0, CAP, W)

    def arm(c): return W+c+0.45*C.dW                     # les bras s'allongent quand ça grossit
    g = G('E', 0x45, 'uc', ('S', 0.42)); g.stem(W/2, 0, CAP, W)
    g.bar(W/2, arm(398), CAP-W/2, W); g.bar(W/2, arm(370), bar_uc, W); g.bar(W/2, arm(410), W/2, W)
    g = G('F', 0x46, 'uc', ('S', 0.36)); g.stem(W/2, 0, CAP, W)
    g.bar(W/2, arm(386), CAP-W/2, W); g.bar(W/2, arm(356), bar_uc-0.3*W, W)
    g = G('L', 0x4C, 'uc', ('S', 0.2)); g.stem(W/2, 0, CAP, W); g.bar(W/2, arm(372), W/2, W)
    WT = 2*(0.345*CAP+0.3*C.dW)+W
    g = G('T', 0x54, 'uc', (0.2, 0.2), ax=WT/2); g.bar(0, WT, CAP-W/2, W); g.stem(WT/2, 0, CAP, W)

    # --- O C G Q : la panse capitale de référence, un ovale (la géométrique est un cercle large).
    c_O = C.cnt(548, 1.3, True)
    rxO = (c_O+W)/2; cxO = rxO+W/2
    g = G('O', 0x4F, 'uc', ('R', 'R'), ax=cxO); g.ring(cxO, cyC, rxO, ryC, W, sqc)
    A_CC = 36.0                                           # fin des courbes ouvertes des capitales : tournées loin
    rx = (0.94*c_O+W)/2; cx = rx+W/2
    g = G('C', 0x43, 'uc', ('R', 0.55), ax=cx); ouvert(g, cx, cyC, rx, ryC, A_CC, 360-A_CC, sqc, W)
    # G À ÉPERON : le C, coupé à l'horizontale en haut, descend et revient se cacher BAS dans un fût droit (à A_GE) ; le
    #     fût monte de la ligne de base jusqu'au-dessus de la barre : sous la courbe, son coin fait l'éperon, et au-dessus,
    #     son flanc droit porte la barre (la contre-forme garde un angle franc sous la barre, pas une fente).
    rx = (0.96*c_O+W)/2; cx = rx+W/2
    A_GE = 326.0
    x_sG = cx+rx*fxy(A_GE, sqc)[0]                       # l'axe du fût : là où la courbe y entre
    g = G('G', 0x47, 'uc', ('R', 0.88), ax=cx)
    P0, T0 = bout(cx, cyC, rx, ryC, sqc, A_CC, -1)
    E0, k0 = coupe(g, P0, T0, W, HORIZ)
    g.stroke(g.sk().move(*E0).line(*P0).arc(cx, cyC, rx, ryC, A_CC, A_GE, sqc), W, c0=k0, hide='1')
    g.stem(x_sG, 0, bar_uc+W/2, W)
    g.bar(cx+0.10*rx, x_sG, bar_uc, W, hide='1')
    # Q : le O + une queue droite qui traverse la panse, en bas à droite.
    g = G('Q', 0x51, 'uc', ('R', 'R'), ax=cxO); g.ring(cxO, cyC, rxO, ryC, W, sqc)
    a = math.radians(-48)
    g.seg((cxO+0.55*rxO*math.cos(a), cyC+0.55*ryC*math.sin(a)), (cxO+rxO*1.04, DSC/2), W, 'perp', ('h', DSC/2))

    # --- D P R B : fût + panse d'un geste (barre, demi-ovale, barre). Les bouts entrent dans le fût.
    def bowl(g, stem, y_top, y_bot, c_in, kR, end_at_waist=False):
        ryb = (y_top-y_bot)/2; cyb = (y_top+y_bot)/2
        R = kR*c_in+W/2
        xc = W+c_in+W/2-R
        sk = g.sk().moveF((stem.xat(y_top, 'e')-OVH, y_top)).line(xc, y_top).arc(xc, cyb, R, ryb, 90, -90, sqc)
        if end_at_waist:
            return g.stroke(sk, W, c0='v', hide='01'), xc, R
        sk.lineF((stem.xat(y_bot, 'e')-OVH, y_bot))
        return g.stroke(sk, W, c0='v', c1='v', hide='01'), xc, R
    g = G('D', 0x44, 'uc', ('S', 'R')); st = g.stem(W/2, 0, CAP, W)
    bowl(g, st, CAP-W/2, W/2, C.cnt(462, 1.1, True), 0.56)
    ybP = 0.44*CAP
    c_P = C.cnt(352, 0.77, True)+0.2*C.dW
    g = G('P', 0x50, 'uc', ('S', 0.85)); st = g.stem(W/2, 0, CAP, W)
    bowl(g, st, CAP-W/2, ybP+W/2, c_P, 0.52)
    # R À JAMBE DROITE : le P + une diagonale qui part du milieu de la barre basse de la panse (bout caché) et descend
    #     jusqu'à la ligne.
    WR = W+c_P+W+0.10*W+20
    g = G('R', 0x52, 'uc', ('S', 'D')); st = g.stem(W/2, 0, CAP, W)
    _, xcP, RP = bowl(g, st, CAP-W/2, ybP+W/2, c_P, 0.52)
    if var('R') == 'jambe-courbe':
        rl_ = 0.24*CAP; xl_ = WR-W/2-rl_
        x0_ = min(xl_-1, xcP-0.05*RP)
        g.stroke(g.sk().move(x0_, ybP+W/2).line(xl_, ybP+W/2).arc(xl_, ybP+W/2-rl_, rl_, rl_, 90, 0, sqc).line(xl_+rl_, 0), W, c1='h', hide='0')
    else:
        g.diag((WR, 0), 'r', (W+0.42*c_P, ybP+W/2), 'c', W, hide='1')
    ymB = 0.54*CAP
    g = G('B', 0x42, 'uc', ('S', 0.55)); st = g.stem(W/2, 0, CAP, W)
    bowl(g, st, CAP-W/2, ymB, C.cnt(318, 0.77, True)+0.25*C.dW, 0.52, end_at_waist=True)
    bowl(g, st, ymB, W/2, C.cnt(352, 0.77, True)+0.25*C.dW, 0.52)

    # --- U J S : fûts et demi-panse d'un seul geste ; J et S finissent coupés à l'horizontale.
    c_U = 0.95*c_H; x2 = W+c_U+W/2
    rxU = (x2-W/2)/2; cyU = botC+0.92*rxU
    g = G('U', 0x55, 'uc', (0.9, 0.9), ax=W/2+rxU)
    g.stroke(g.sk().move(W/2, CAP).line(W/2, cyU).arc(W/2+rxU, cyU, rxU, 0.92*rxU, 180, 360, sqc).line(x2, CAP), W, c0='h', c1='h')
    rJ = (C.cnt(230, 0.6, True)+W)/2+W/2
    xsJ = 2*rJ-W/2
    g = G('J', 0x4A, 'uc', (0.3, 'S'))
    A_JJ = -150.0
    fin(g, g.sk().move(xsJ, CAP).line(xsJ, botC+rJ).arc(xsJ-(rJ-W/2), botC+rJ, rJ-W/2, rJ, 0, A_JJ, sqc),
        xsJ-(rJ-W/2), botC+rJ, rJ-W/2, rJ, sqc, A_JJ, -1, W, HORIZ, c0='h')
    g = G('S', 0x53, 'uc', (0.62, 0.62)); g.ax = s_shape(g, topC, botC, C.cnt(372, 1.1, True), W, sqc)

    # --- A V W M N X Y Z K : diagonales posées sur les repères ; les coins tombent pile sur ceux des fûts.
    WA = 0.86*CAP+0.7*W
    g = G('A', 0x41, 'uc', ('D', 'D'), ax=WA/2)
    dl, dr = g.zig([(0, 0), (WA/2, CAP), (WA, 0)], W)
    yA = 0.26*CAP+W/2
    g.seg(F((dl.xat(yA), yA)), F((dr.xat(yA), yA)), W, dl.cline, dr.cline, hide='01')
    WV = 0.95*WA
    g = G('V', 0x56, 'uc', ('D', 'D'), ax=WV/2)
    g.zig([(0, CAP), (WV/2, 0), (WV, CAP)], W)
    WW = 2*(0.62*CAP+0.6*W)-1.0*W
    g = G('W', 0x57, 'uc', ('D', 'D'), ax=WW/2)
    a1 = WW*0.27
    g.zig([(0, CAP), (a1, 0), (WW/2, CAP), (WW-a1, 0), (WW, CAP)], W)
    WM = 0.94*CAP+1.2*W
    g = G('M', 0x4D, 'uc')
    s1 = g.stem(W/2, 0, CAP, W); s2 = g.stem(WM-W/2, 0, CAP, W)
    g.zig([TL(s1), (WM/2, 0), TR(s2)], W)
    WN = 2*W+C.cnt(420, 1.1, True)
    g = G('N', 0x4E, 'uc')
    s1 = g.stem(W/2, 0, CAP, W); s2 = g.stem(WN-W/2, 0, CAP, W)
    g.diag(BR(s2), 'r', TL(s1), 'l', W)
    WX = 0.76*CAP+0.8*W
    g = G('X', 0x58, 'uc', ('D', 'D'), ax=WX/2)
    g.diag((0, 0), 'l', (WX, CAP), 'r', W); g.diag((WX, 0), 'r', (0, CAP), 'l', W)
    WY = 0.92*WA; yv = 0.44*CAP
    g = G('Y', 0x59, 'uc', ('D', 'D'), ax=WY/2)
    st = g.stem(WY/2, 0, yv+W*0.4, W, hide='1')
    jl, jr = (st.xat(yv, 'w'), yv), (st.xat(yv, 'e'), yv)
    tl, tr = g.f((0, CAP)), g.f((WY, CAP))
    g.band(F(tl), F(jl), W, 'L', ('h', CAP), (jr, sub(tr, jr)))
    g.band(F(jr), F(tr), W, 'L', (jl, sub(tl, jl)), ('h', CAP))
    WZ = 0.70*CAP+0.7*W
    g = G('Z', 0x5A, 'uc', (0.45, 0.45))
    dZ = g.diag((0, 0), 'l', (0.97*WZ, CAP), 'r', W)
    g.bar(0.03*WZ, 0.97*WZ, CAP-W/2, W, c1=g.coin(dZ, (0.97*WZ, CAP))); g.bar(0, WZ, W/2, W, c0=g.coin(dZ, (0, 0)))
    g = G('K', 0x4B, 'uc', ('S', 'D')); k_like(g, W, CAP, 0.66*CAP+0.9*W, 0.24*CAP, 0.52*CAP, CAP)

    # --- Œ : le O et le E partagent le fût.
    rx = (0.80*c_O+W)/2; cx = rx+W/2; xs = cx+rx
    g = G('OE', 0x152, 'uc', ('R', 0.42))
    g.ring(cx, cyC, rx, ryC, W, sqc); g.stem(xs, 0, CAP, W)
    e_arm = lambda c: xs+W/2+c+0.45*C.dW
    g.bar(xs, e_arm(330), CAP-W/2, W); g.bar(xs, e_arm(304), bar_uc, W); g.bar(xs, e_arm(342), W/2, W)

    # ======================================================================== CHIFFRES
    # Ceux de la base, avec la charpente grotesque : les courbes tournent loin et finissent coupées à l'horizontale.
    fig = lambda name, uni, sb, ax=None: G(name, uni, 'fig', sb, ax)
    W0 = 0.52*CAP+1.0*W
    # --- 0 : trois formes — "variantes": {"0": "barre"} ou "pointe".
    if var('0') == 'barre':
        W0b = W0+0.5*W; rx0_ = (W0b-W)/2
        q0_ = signes.sur_rayon((W0b/2, cyC, rx0_, ryC), sqc, (rx0_-W/2, ryC-W/2))
        g = fig('zero', 0x30, ('R', 'R'), W0b/2); g.ring(W0b/2, cyC, rx0_, ryC, W, sqc)
        g.seg((W0b-q0_[0], 2*cyC-q0_[1]), q0_, W, hide='01')
    else:
        g = fig('zero', 0x30, ('R', 'R'), W0/2); g.ring(W0/2, cyC, (W0-W)/2, ryC, W, sqc)
        if var('0') == 'pointe': g.dot(W0/2, cyC, 0.5*C.P.get('dot', 1.15)*W)

    # 1 : drapeau + fût ; le coin du drapeau tombe sur le coin du fût.
    x1 = 140+0.4*W
    g = fig('one', 0x31, (0.7, 1.3))
    st = g.stem(x1+W/2, 0, CAP, W)
    g.diag((x1-165-0.3*W, 0.68*CAP), 'l', TR(st), 'r', W)                   # le bout du drapeau coupé à l'horizontale
    if var('1') == 'pied':
        l1_ = 0.15*CAP+0.5*W; g.bar(x1+W/2-l1_, x1+W/2+l1_, W/2, W)

    # 2 : boucle (son bout coupé à l'horizontale), puis une droite TANGENTE à la boucle jusqu'au pied, puis la base.
    W2 = 0.45*CAP+1.1*W
    rx2 = (W2-W)/2; cx2 = W2/2; ry2 = 0.25*(topC-botC); cy2 = topC-ry2
    A_2 = 164.0

    def miss(th):
        P_ = super_arc(cx2, cy2, rx2, ry2, sqc, A_2, th)[-1]
        T = unit(sub(P_[3], P_[2]))
        return cross(T, sub((0.0, 0.0), P_[3]))+W/2, P_[3], T      # le bord ouest de la droite doit passer par (0, 0)
    lo, hi = -75.0, 20.0
    for _ in range(50):
        m = (lo+hi)/2
        if miss(m)[0] > 0: lo = m
        else: hi = m
    th = (lo+hi)/2
    _, Pe, Te = miss(th)
    foot = add(Pe, mul(Te, (Pe[1]-W/2)/(-Te[1])))
    g = fig('two', 0x32, (0.55, 0.55))
    P0, T0 = bout(cx2, cy2, rx2, ry2, sqc, A_2, 1)
    E0, k0 = coupe(g, P0, T0, W, HORIZ)
    st = g.stroke(g.sk().move(*E0).line(*P0).arc(cx2, cy2, rx2, ry2, A_2, th, sqc).line(*foot), W, c0=k0, c1=('h', W-OVH), hide='1')
    west = (st.R[-1][1], sub(st.R[-1][2], st.R[-1][1]))
    g.seg((0, W/2), (W2, W/2), W, west, 'v')

    # 3 : deux panses ; celle du haut finit cachée dans la barre de taille de celle du bas ; bouts coupés à l'horizontale.
    W3 = 0.46*CAP+1.1*W
    tot = (CAP+2*ovc-W)/2
    ryl = 0.5*(bar_uc-(-ovc+W/2)); ryu = tot-ryl            # la taille du 3 sur la ligne des barres (E, H) : alignées
    rxl = (W3-W)/2; rxu = 0.88*rxl
    cxl = W3/2+0.03*W3; y_w = botC+2*ryl
    A_3 = 160.0
    g = fig('three', 0x33, (0.5, 'R'))
    P0, T0 = bout(cxl, y_w+ryu, rxu, ryu, sqc, A_3, 1)
    E0, k0 = coupe(g, P0, T0, W, HORIZ)
    g.stroke(g.sk().move(*E0).line(*P0).arc(cxl, y_w+ryu, rxu, ryu, A_3, -90, sqc), W, c0=k0, hide='1')
    fin(g, g.sk().move(cxl-0.30*rxl, y_w).line(cxl, y_w).arc(cxl, y_w-ryl, rxl, ryl, 90, -A_3, sqc), cxl, y_w-ryl, rxl, ryl,
        sqc, -A_3, -1, W, HORIZ, c0='v')

    # 4 : fût, diagonale, barre — les coins de la diagonale tombent sur ceux du fût et de la barre.
    W4 = 0.55*CAP+1.15*W; xs4 = 0.74*W4; yb4 = 0.26*CAP-0.1*C.dW+W/2
    g = fig('four', 0x34, (0.2, 0.5))
    if var('4') == 'ouvert':
        st = g.stem(xs4, 0, yb4+0.36*CAP, W)
        dg = g.diag((0, yb4-W/2), 'l', (xs4-W/2-0.07*CAP, CAP), 'r', W)
    else:
        st = g.stem(xs4, 0, CAP, W)
        dg = g.diag((0, yb4-W/2), 'l', TR(st), 'r', W)
    g.seg((0, yb4), (W4, yb4), W, dg.side('w'), 'v')

    # 5 : barre, fût court, puis une GRANDE panse qui porte le chiffre (59 % du squelette), coupée à l'horizontale.
    W5 = 0.48*CAP+1.1*W
    xs5 = W/2+0.04*W5
    cx5 = 0.47*W5; rx5 = W5-W/2-cx5; ry5 = 0.2964*(CAP-W/2-botC); cy5 = botC+ry5; y_bt = cy5+ry5
    A_5 = -158.0
    g = fig('five', 0x35, (0.55, 'R'))
    st = g.stem(xs5, y_bt-W/2, CAP, W)
    g.bar(xs5, 0.90*W5, CAP-W/2, W)
    fin(g, g.sk().moveF((st.xat(y_bt, 'e')-OVH, y_bt)).line(cx5, y_bt).arc(cx5, cy5, rx5, ry5, 90, A_5, sqc), cx5, cy5, rx5, ry5,
        sqc, A_5, -1, W, HORIZ, c0='v', hide='0')

    # 9 : UN geste — boucle, descente droite, crochet coupé à l'horizontale. 6 = le 9 retourné (la coupe reste horizontale).
    W9 = 0.50*CAP+1.1*W
    rx9 = (W9-W)/2; cx9 = W9/2; ry9 = 0.309*(topC-botC); cy9 = topC-ry9; xs9 = cx9+rx9
    rh9 = 1.011*rx9; ryh9 = 0.269*(topC-botC); yh9 = botC+ryh9
    A_9 = -156.0

    def nine(g):
        fin(g, g.sk().arc(cx9, cy9, rx9, ry9, 360, 0, sqc).line(xs9, yh9).arc(xs9-rh9, yh9, rh9, ryh9, 0, A_9, sqc),
            xs9-rh9, yh9, rh9, ryh9, sqc, A_9, -1, W, HORIZ)
    g = fig('nine', 0x39, (0.6, 'R')); nine(g)
    g = fig('six', 0x36, ('R', 0.6)); g.pre = lambda p: (W9-p[0], CAP-p[1]); nine(g)

    W7 = 0.48*CAP+0.9*W
    g = fig('seven', 0x37, (0.5, 0.3))
    d7 = g.diag((0.2*W7, 0), 'l', (W7, CAP), 'r', W); g.bar(0, W7, CAP-W/2, W, c1=g.coin(d7, (W7, CAP)))
    if var('7') == 'barre':
        l7 = 0.19*CAP+0.5*W; x7 = 0.576*W7+0.04*W
        g.bar(x7-l7, x7+l7, 0.47*CAP, W)

    # 8 : deux boucles qui se touchent à la taille (elles partagent exactement un trait).
    W8 = 0.48*CAP+1.1*W
    rxl8 = (W8-W)/2; cyl8 = botC+ryl
    g = fig('eight', 0x38, ('R', 'R'), W8/2)
    g.ring(W8/2, cyl8, rxl8, ryl, W, sqc); g.ring(W8/2, cyl8+ryl+ryu, 0.86*rxl8, ryu, W, sqc)

    We = 0.50*CAP+1.0*W; rxe = (We-W)/2
    g = fig('euro', 0x20AC, (0.4, 0.5))
    ouvert(g, We/2+0.06*We, cyC, rxe, ryC, A_CC, 360-A_CC, sqc, W)
    for dy in (0.085*CAP+0.2*W, -0.085*CAP-0.2*W):
        g.bar(0, We/2+0.06*We+0.2*rxe, cyC+dy, 0.72*W)

    # ======================================================================== PONCTUATION
    # La ponctuation, les signes et les accents sont ceux de la base (glyphs.py), sauf les bouts de courbes : la tête du ?,
    # les parenthèses, le bras de &, la cédille finissent coupés à l'horizontale comme c, s et C, le tour de @ (qui finit
    # presque à plat) à la verticale comme f et j (règle 42 bis : un bout de signe est un bout de trait).
    pun = lambda name, uni, sb, ax=None: G(name, uni, 'punct', sb, ax)
    g = pun('period', 0x2E, (0.85, 0.85)); g.dot(dd/2, dd/2, dd/2, KC)

    def comma(g, dy=0.0, rot=None):
        """Point rond + queue en coin, tangente au point (la seule forme qui n'est pas un trait)."""
        g.pre = rot
        c, rr = (dd/2, dd/2+dy), dd/2
        tip_r, tip_l = (0.36*dd, -0.95*dd+dy), (0.10*dd, -0.95*dd+dy)
        v = sub(c, tip_r); L = math.hypot(*v); al = math.asin(rr/L); base = math.atan2(v[1], v[0])
        tx = (tip_r[0]+math.sqrt(L*L-rr*rr)*math.cos(base-al), tip_r[1]+math.sqrt(L*L-rr*rr)*math.sin(base-al))
        g.dot(c[0], c[1], rr, KC)
        g.poly([tip_l, tip_r, tx, (c[0]-0.15*dd, c[1])])
    half = lambda cx_, cy_: (lambda p: (2*cx_-p[0], 2*cy_-p[1]))
    g = pun('comma', 0x2C, (0.85, 0.85)); comma(g)
    g = pun('colon', 0x3A, (0.85, 0.85)); g.dot(dd/2, dd/2, dd/2, KC); g.dot(dd/2, X-dd/2, dd/2, KC)
    g = pun('semicolon', 0x3B, (0.85, 0.85)); comma(g); g.dot(dd/2, X-dd/2, dd/2, KC)
    g = pun('quoteright', 0x2019, (0.9, 0.9)); comma(g, CAP-dd)
    g = pun('quoteleft', 0x2018, (0.9, 0.9)); comma(g, CAP-dd, half(dd/2, CAP-0.975*dd))
    # guillemets anglais : deux virgules au pas de 1,32 point ; le point médian et le degré (un petit anneau sous la
    # hauteur des capitales, dont le rayon grandit avec la graisse pour que son œil reste ouvert).
    stq = 1.32*dd; rq_ = half(dd/2, CAP-0.975*dd)
    g = pun('quotedblright', 0x201D, (0.9, 0.9)); comma(g, CAP-dd); comma(g, CAP-dd, lambda q: (q[0]+stq, q[1]))
    g = pun('quotedblleft', 0x201C, (0.9, 0.9)); comma(g, CAP-dd, rq_); comma(g, CAP-dd, lambda q: (rq_(q)[0]+stq, rq_(q)[1]))
    g = pun('periodcentered', 0xB7, (0.85, 0.85)); g.dot(dd/2, 0.44*X, dd/2, KC)
    rdg = 0.105*CAP+0.25*w; wdg = 0.80*w
    g = pun('degree', 0xB0, (0.6, 0.9)); g.ring(rdg+wdg/2, CAP-rdg-wdg/2, rdg, rdg, wdg, sq)
    g = pun('quotesingle', 0x27, (1, 1)); g.stem(w/2, CAP-210, CAP)
    g = pun('quotedbl', 0x22, (1, 1)); g.stem(w/2, CAP-210, CAP); g.stem(w*2.2+34, CAP-210, CAP)
    g = pun('exclam', 0x21, (1, 1)); g.stem(dd/2, 1.7*dd, CAP); g.dot(dd/2, dd/2, dd/2, KC)
    # ? : crochet, petit virage inverse, descente — un seul geste.
    Wq = 0.44*CAP+0.5*w
    rq = (Wq-w)/2; ryq = 0.24*CAP-0.25*C.dw; r2 = 0.5*w+26
    xsq = Wq/2-0.15*rq; cq = (xsq+r2, CAP+ovc-w/2-ryq)
    g = pun('question', 0x3F, (0.6, 0.6))
    P0, T0 = bout(cq[0], cq[1], rq, ryq, sq, 162, 1)              # la tête tourne loin et finit coupée à l'horizontale
    E0, k0 = coupe(g, P0, T0, w, HORIZ)
    g.stroke(g.sk().move(*E0).line(*P0).arc(cq[0], cq[1], rq, ryq, 162, -90, sq).arc(cq[0], cq[1]-ryq-r2, r2, r2, 90, 180)
             .line(xsq, 1.5*dd), w, c0=k0, c1='h')
    g.dot(xsq, dd/2, dd/2, KC)
    wd = w                                              # tirets, barre oblique, + = × : le trait des lettres
    Wh = 215+0.35*w
    # AXE DES CHIFFRES : le milieu de leur hauteur. Tirets, moins, + = × s'y centrent, comme # et % ; hyphen.bdc (APRES) est
    # le trait d'union collé à une minuscule, au milieu des minuscules.
    axe = 0.5*CAP
    g = pun('hyphen', 0x2D, (0.65, 0.65)); g.bar(0, Wh, axe, wd)
    g = pun('hyphen.bdc', None, (0.65, 0.65)); g.bar(0, Wh, X*0.5, wd)
    g = pun('endash', 0x2013, (0.45, 0.45)); g.bar(0, 500, axe, wd)
    g = pun('emdash', 0x2014, (0.3, 0.3)); g.bar(0, 940, axe, wd)
    ptop, pbot = CAP+70, DSC*0.62; pw = 170+0.4*w
    cyp = (ptop+pbot)/2; ryp = (ptop-pbot)/2-w/2; rxp = 1.6*pw-w/2
    # les parenthèses grotesques : des arcs plus tendus (le bout à 40° de la verticale au lieu de 62°), pour que la coupe
    # horizontale traverse un trait qui monte franchement — sur un trait presque couché, elle ferait une corne
    hp_ = ryp*math.sin(math.radians(62)); bp_ = 0.8*rxp*(1-math.cos(math.radians(62)))   # hauteur des bouts, renflement
    ap_ = math.radians(40); rxp2 = bp_/(1-math.cos(ap_)); ryp2 = hp_/math.sin(ap_)
    g = pun('parenleft', 0x28, (1.0, 0.5)); ouvert(g, w/2+rxp2, cyp, rxp2, ryp2, 140, 220, KC, w)
    g = pun('parenright', 0x29, (0.5, 1.0)); ouvert(g, -rxp2*math.cos(ap_), cyp, rxp2, ryp2, -40, 40, KC, w)
    g = pun('slash', 0x2F, (0.15, 0.15)); g.diag((0, -120), 'l', (300+0.3*w, CAP+40), 'r', wd)
    pwid = 430.0; pc = axe
    g = pun('minus', 0x2212, (0.8, 0.8)); g.bar(0, pwid, pc, wd)
    g = pun('plus', 0x2B, (0.8, 0.8)); g.bar(0, pwid, pc, wd); g.stem(pwid/2, pc-pwid/2, pc+pwid/2, wd)
    g = pun('equal', 0x3D, (0.8, 0.8)); g.bar(0, pwid, pc+48+0.45*w, wd); g.bar(0, pwid, pc-48-0.45*w, wd)
    # --- × # % @ & : les signes des noms et des prix. UN SEUL TRAIT, celui des lettres (w), pour les cinq : quand la
    # graisse monte, c'est la largeur du signe et ses blancs qui s'adaptent, jamais son épaisseur.
    sx = 0.36*pwid                                         # × : le + tourné d'un huitième de tour, bras un peu plus courts
    g = pun('multiply', 0xD7, (0.8, 0.8))
    g.seg((0, pc-sx), (2*sx, pc+sx), w); g.seg((0, pc+sx), (2*sx, pc-sx), w)
    # # : deux fûts penchés, deux barres ; les quatre blancs du milieu restent ouverts en gras (la grille s'élargit).
    pn = 0.17*CAP; en = 0.215*CAP+0.55*w                    # penchant des fûts, écart entre deux traits parallèles
    Wn = 0.36*CAP+pn+en+1.1*w; xn = 0.5*(Wn-pn-en)
    g = pun('numbersign', 0x23, (0.6, 0.6))
    for x_ in (xn, xn+en): g.diag((x_, 0), 'c', (x_+pn, CAP), 'c', w)
    for y_ in (0.5*CAP-0.5*en, 0.5*CAP+0.5*en): g.bar(0, Wn, y_, w)
    # % : deux petits zéros et une barre oblique qui passe entre eux sans les toucher. Les zéros s'élargissent avec le
    # trait (leur œil reste ouvert), le couloir de la barre aussi.
    ryp_ = 0.25*CAP-0.5*w; rxp_ = 0.105*CAP+0.34*w; lp_ = 2*rxp_+w    # lp_ : largeur d'un petit zéro (haut d'une demi-capitale)
    Wp = 2*lp_+0.12*CAP+0.7*w; dp_ = 0.50*CAP               # dp_ : de combien la barre penche
    g = pun('percent', 0x25, (0.6, 0.6))
    g.ring(0.5*lp_, CAP+ovc-w/2-ryp_, rxp_, ryp_, w, sqc); g.ring(Wp-0.5*lp_, -ovc+w/2+ryp_, rxp_, ryp_, w, sqc)
    g.diag((0.5*(Wp-dp_), 0), 'c', (0.5*(Wp+dp_), CAP), 'c', w)
    # @ : un a à un étage (anneau et fût), dont le fût tourne sous la lettre, remonte à droite et l'entoure d'un seul
    # geste, ouvert en bas à droite. Sept traits se suivent dans la largeur : c'est elle qui grandit avec la graisse,
    # et les trois blancs (à gauche du a, dans son œil, sous son fût) sont écrits un par un.
    Wat = 0.975*CAP+1.43*w; hat, bat = 0.97*CAP, 0.55*DSC
    cya = 0.5*(hat+bat); Rya = 0.5*(hat-bat)-w/2; Rxa = 0.5*Wat-w/2
    # Le blanc entre le fût du a et le grand tour se juge EN HAUT du fût, là où le tour se referme vers lui : il y
    # tombait à 21 u au plus gras (94 à mi-hauteur), « trop proche de la barre verticale du a ». Le retour est plus
    # large (r2x), le signe s'élargit d'autant, et le fût s'arrête un quart de trait au-dessus de l'axe de la panse.
    r2x = 0.078*CAP+0.68*w; xsa = Wat-w/2-2*r2x             # le fût du a ; r2x : demi-largeur du retour sous la lettre
    rya_ = 0.24*(hat-bat)-w/2; rxa_ = 0.5*(xsa-1.5*w-(0.22*CAP-0.5*w))
    g = pun('at', 0x40, (0.6, 0.6))
    g.ring(xsa-rxa_, cya, rxa_, rya_, w, sqc)
    fin(g, g.sk().move(xsa, cya+rya_+0.25*w).line(xsa, cya).arc(xsa+r2x, cya, r2x, 0.80*rya_, 180, 360)
        .arc(0.5*Wat, cya, Rxa, Rya, 0, 300, sqc), 0.5*Wat, cya, Rxa, Rya, sqc, 300, 1, w, vd, c0='h')   # le tour finit presque à plat : coupé à la verticale
    # & : un seul geste (signes.py) — la jambe part du pied, entre tangente dans la boucle du haut, en sort par la
    # traverse qui la croise, fait la panse du bas et finit par le bras. Les hauteurs suivent le squelette, les
    # largeurs grandissent un peu avec la graisse (les deux contre-formes restent ouvertes).
    He = CAP+2*ovc-w; y0e = -ovc+w/2
    rxb_e = 0.262*He+0.13*w; rxt_e = 0.178*He+0.10*w
    panse_e = (w/2+rxb_e, y0e+0.270*He, rxb_e, 0.270*He)
    boucle_e = (w/2+rxb_e+0.038*He, y0e+He-0.192*He, rxt_e, 0.192*He)
    pied_e = (w/2+2.60*rxb_e, 0.0)
    t1e, t2e, b1e = signes.esperluette(pied_e, boucle_e, panse_e, KC)
    pb_, tb_ = signes.sur_ovale(panse_e, KC, -32.0, 1)
    g = pun('ampersand', 0x26, (0.6, 0.5))
    bras_e = (pb_[0]+(0.24*He+0.22*w)*tb_[0], pb_[1]+(0.24*He+0.22*w)*tb_[1])
    g.stroke(g.sk().move(*pied_e).arc(*boucle_e, t1e, t2e, KC).arc(*panse_e, b1e, 328.0, KC).line(*bras_e), w, c0='h',
             c1=(g.f(bras_e), HORIZ))                                              # le bras coupé à l'horizontale
    # guillemets : deux chevrons ; chaque chevron = deux traits qui partagent leur pointe.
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
        dm = 0.86*dd; gap = dm+40+0.25*w
        g = G('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=(dm+gap)/2)
        g.dot(dm/2, y0+dm/2, dm/2); g.dot(dm/2+gap, y0+dm/2, dm/2)
    marks('', X, 1.0, True); marks('.case', CAP, 0.78, False)
    # cédille : petite descente oblique puis boucle — un seul geste, le haut caché dans la lettre.
    rc = 30+0.32*w; a0 = math.radians(20)                 # le crochet s'ouvre avec le trait de l'accent (règle 52)
    Pt_y = -30-0.05*w; L = (8-Pt_y)/math.cos(a0)
    Ptc = (L*math.sin(a0), Pt_y)
    g = G('cedilla', 0xB8, 'mark', ax=0.0)
    ccx, ccy = Ptc[0]-rc*math.cos(a0), Ptc[1]-rc*math.sin(a0)
    fin(g, g.sk().move(0, 8).line(*Ptc).arc(ccx, ccy, rc, rc, 20, -165), ccx, ccy, rc, rc, KC, -165, -1, wa, HORIZ)   # coupée à l'horizontale

    g = G('.notdef', None, 'uc'); g.stem(210, 0, CAP, 420)
    return C.glyphs
