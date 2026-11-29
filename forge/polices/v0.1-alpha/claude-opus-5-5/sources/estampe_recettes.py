"""encre.py — recettes d'« Encre » : des lettres latines construites avec la LOGIQUE DU PINCEAU de l'écriture régulière
chinoise et japonaise — sans ses effilements.

Ce que la police reprend du pinceau, ce sont ses gestes, tenus par trois règles d'équilibre (retours d'usage) :
  1. UN PINCEAU A UNE LARGEUR. La pleine pression la donne (w), rien ne la dépasse.
  2. UN TRAIT DROIT GARDE SA GRAISSE. La variation vient du RÔLE du trait, pas d'un effilement le long de son axe :
       fût (shù)            plein (w), tête posée en biais, pied coupé net ;
       horizontale (héng)   légère (0,6 w), elle monte de 6° vers la droite, bouts coupés en biais ;
       descente « \\ »       pleine (w) ; montée « / » légère (0,62 w) ;
       courbes              pleines sur les flancs, légères en haut et en bas (la graisse change DANS le virage).
     Aucun trait ne finit en pointe ni ne devient un cheveu.
     LES DIAGONALES portent le geste : chacune est un seul arc (le A s'ouvre comme 人, le x comme 乂, les V s'évasent
     vers le haut, les jambes de k, K, R se couchent vers leur pied) et le pinceau s'y appuie à un bout, 25 % d'écart au
     plus. Droites et coupées à plat, elles rendaient la police trop géométrique.
  3. PAS D'ONDULATION, ET LA MÊME FIN PARTOUT. Un trait droit est droit. Une lettre ronde ouverte (c, e, s, r, 2, 3,
     5, 6, 9...) suit sa courbe jusqu'au bout, en haut comme en bas. Un crochet au bout d'un fût (f en haut ; g, j,
     t, J en bas) fait un quart de tour puis file à plat. Jamais l'un en haut et l'autre en bas.
Le point est un carré un peu penché, dans le biais de la tête des fûts ; la virgule part de ce carré.

Deux gestes ENTRE les lettres (guides/10-joints-et-variantes-contextuelles.md), que la police fait seule à l'usage :
  - BARRE COMMUNE : quand des t et des f se suivent (tt, ff, ft, tf, fi, ffi...), une seule barre traverse les lettres
    (ligatures, feature `liga`) ;
  - BOUT TAILLÉ : devant une ronde (a c d e g o q œ), le bras du r va jusqu'à elle et se coupe le long de sa panse, à
    distance constante ; la ronde ne bouge pas (variante r.rond, feature `calt`).
Là où ces features ne s'activent pas, le texte sort avec les lettres ordinaires, inchangées.

w = épaisseur d'un fût. Les contrôles TRAIT, PINCEAU et FÛT de check.py vérifient ces règles à chaque graisse.
"""
import math
import gestes
from pen import unit, sub, add, mul, left, bez, dbez, KC
from glyphs import COMPOSITES  # noqa
import variantes
import signes

# Variantes de lettres : {lettre: {nom: description}}. La PREMIÈRE entrée est la forme par défaut de ces recettes ;
# le style en choisit une autre avec "variantes": {"a": "deux-etages"} (python3 aide.py variantes <style>.json).
# La descente « \\ » libre de A K R k X x : posée par défaut ; le balayage (harai) n'est qu'une variante — par défaut, sa
# vague en S au ras de la ligne se lisait comme un défaut (retour d'usage).
POSE = "la descente « \\ », pleine, se couche vers son pied et s'y pose à plat, comme les pieds de v w y"
HARAI = "la descente « \\ » tourne près de la ligne et balaie vers la droite en s'allégeant (harai, le trait droit de 人)"
VARIANTES = {
    'A': {'pose': POSE, 'harai': HARAI},
    'K': {'pose': POSE, 'harai': HARAI},
    'k': {'pose': POSE, 'harai': HARAI},
    'X': {'pose': POSE, 'harai': HARAI},
    'x': {'pose': POSE, 'harai': HARAI},
    'a': {'un-etage': "la panse et le fût du d, arrêté à la hauteur d'x (tête en biais)",
          'deux-etages': "tête et fût d'un seul geste (fin de courbe, épaule du n, fût plein), petite panse en bas"},
    'g': {'simple': "la panse du q, et un fût qui tourne puis file à plat sous la ligne (le crochet du j)",
          'deux-etages': "un œil, une boucle large et plate sous la ligne, un lien léger entre les deux, une oreille qui monte comme une barre"},
    'y': {'queue-droite': "le v, dont la montée légère descend tout droit jusqu'aux descendantes",
          'queue-courbe': "la montée légère, moins couchée, tourne sous la ligne et file à plat vers la gauche (la fin du j)"},
    'l': {'droit': "un fût plein à tête en biais",
          'pied': "le fût tourne sur la ligne puis file à plat : le pied du t (ne se confond plus avec I)"},
    'I': {'baton': "un fût plein à tête en biais",
          'empattements': "le fût entre deux barres légères qui montent, en haut et en bas (ne se confond plus avec l ni avec 1)"},
    '0': {'plein': "une panse", 'barre': "la panse traversée par une montée légère, cachée dans l'anneau à ses deux bouts",
          'pointe': "la panse avec le point de la police (le carré penché) au centre"},
    '7': {'simple': "une barre et une jambe", 'barre': "la jambe porte une courte barre légère à mi-hauteur"},
    't': {'crochet': "le fût tourne sur la ligne et file à plat vers la droite", 'droit': "un fût droit coupé net sur la ligne : une croix"},
    'R': {'jambe-droite': "une jambe pleine, droite, de la barre au pied, posée à plat comme la descente du k",
          'jambe-courbe': "la jambe sort de la barre en léger, tourne et descend droit, en plein",
          'harai': "la jambe pleine tourne près de la ligne et balaie vers la droite en s'allégeant (harai)"},
    '4': {'ferme': "le trait léger rejoint le haut du fût", 'ouvert': "le trait léger monte seul ; le fût, plus court, ne le touche pas"},
    '1': {'attaque': "un fût et un petit trait d'attaque", 'pied': "le fût et son attaque, posés sur une barre légère (ne se confond plus avec l)"},
}

# Joints et variantes contextuelles (guides/10-joints-et-variantes-contextuelles.md). build.py traduit ces déclarations
# en features OpenType : `liga` pour les ligatures, `calt` pour les variantes. Les glyphes d'arrivée sont dessinés en
# fin de build_glyphs, sans code Unicode.
#
# JOINTS — BARRE COMMUNE : quand des t et des f se suivent, une seule barre, d'un seul geste, traverse les lettres ;
# devant un i, la barre d'un f lui fait un toit. Les suites de deux lettres, puis celles de trois qu'on rencontre dans
# des mots (allemand surtout : Betttuch, trifft, Schifffahrt, Lufttemperatur, Luftfahrt, Bettfedern). Une suite qui
# n'est pas ici se découpe en ligatures et lettres voisines, crénées comme des lettres (« tft » donne t_f puis t).
# Chaque ligature coûte un glyphe et 120 à 130 paires de crénage : on n'ajoute que ce qui se rencontre.
LIGATURES = [(' '.join(s_), '_'.join(s_)) for s_ in ('tt', 'ff', 'ft', 'tf', 'fi', 'ffi')]
# Des mots où les joints et le r taillé apparaissent : faire.py les met sur la page d'essai (texte d'exemple « Joints »).
MOTS_JOINTS = "attendre lettre effort fictif office — rare travail ration carte forêt"

# BOUT TAILLÉ : devant une ronde, le bras du r va jusqu'à elle et se coupe le long de sa panse (r.rond). « Devant e »
# vaut devant é è ê ë : build.py ajoute les lettres accentuées. RONDES : les lettres dont le côté GAUCHE est une panse
# qui monte jusqu'à la hauteur d'x (c et e, ouverts à droite, ont cette panse à gauche).
RONDES = 'a c d e g o q oe'
# Une variante de lettre peut retirer une lettre des rondes : {lettre: les formes qui n'ont PAS de panse en haut à
# gauche}. Le a à deux étages a là le départ de sa tête, une fin de courbe en retrait : il n'y a pas de panse à
# longer, et le bras ordinaire du r lui convient (comme devant s ou z). Le g à deux étages a un œil plus petit que la panse
# du d : le bras taillé, dessiné pour cette panse, ne lui serait pas parallèle.
SANS_PANSE = {'a': ('deux-etages',), 'g': ('deux-etages',)}


def CONTEXTUELLES(P):
    """Les variantes contextuelles POUR CE STYLE (build.py accepte une liste ou, comme ici, une fonction du style) :
    [(lettre, "lettres devant lesquelles elle change", variante)]. La liste dépend des variantes de lettres choisies."""
    var = variantes.acces(P, VARIANTES, __name__)
    rondes = [n for n in RONDES.split() if n not in SANS_PANSE or var(n) not in SANS_PANSE[n]]
    return [('r', ' '.join(rondes), 'r.rond')]


# LE TRAIT D'UNION SUIT CE QU'IL ACCOMPAGNE. Les tirets (- – —) et le moins sont centrés sur l'AXE DES CHIFFRES, le milieu
# de leur hauteur, avec + = × et le milieu de # : seul, entre deux chiffres ou entre deux capitales, un tiret se lit
# centré. Collé à une minuscule (peut-être, Jean-Luc), le trait d'union redescend au milieu des minuscules : hyphen.bdc,
# posé par build.py (APRES, feature calt) — le pendant de CONTEXTUELLES, qui regarde la lettre d'avant.
APRES = [('hyphen', 'a b c d e f g h i j k l m n o p q r s t u v w x y z oe', 'hyphen.bdc')]


class Ctx(gestes.Ctx):
    def __init__(self, P, w, slant=0.0):
        super().__init__(P, w, slant)
        self.Wh = P.get('h_ratio', 0.60)*self.w
        self.r = math.tan(math.radians(P.get('rise', 6.0)))
        self.wmax = P.get('brush_max', 1.0)*self.w            # largeur du pinceau : la pleine pression, jamais plus


def build_glyphs(C):
    P = C.P; X, CAP, ASC, DSC = C.X, C.CAP, C.ASC, C.DSC
    W, Wh, r = C.w, C.Wh, C.r
    ov, ovc = C.ov, C.ovc; K = P.get('roundness', 0.60)
    G = C.glyph; H = CAP
    dw = W-C.w0
    var = variantes.acces(C.P, VARIANTES, __name__)           # var('a') -> la forme choisie par le style (ou la forme par défaut)
    C.sb = dict(lc_S=70-0.42*dw, lc_R=40-0.25*dw, uc_S=82-0.42*dw, uc_R=48-0.25*dw)
    C.H = C.HC = 0.46*W                 # délié des panses (contrôle CONTRASTE)
    thin = 0.46*W                       # graisse du haut et du bas des courbes
    LEG = P.get('leg_ratio', 0.62)*W    # graisse d'une montée « / »
    TERM = 0.76                         # graisse d'une fin de courbe ouverte, en parts du pinceau
    HEAD = -P.get('head', 22.0)         # biais de la tête d'un fût
    TL = math.tan(math.radians(-HEAD))
    ar = math.degrees(math.atan(r))     # pente des horizontales, en degrés

    g_cut = lambda p, a: (C.tf(p), (math.cos(math.radians(a)), math.sin(math.radians(a))))
    plat = lambda y: g_cut((0.0, y), 0.0)                    # coupe à plat sur un repère
    le_long = lambda p, d: (C.tf(p), unit(d))                 # coupe le long de l'axe d'un autre trait (jonction à fleur)

    # ------------------------------------------------------------------ les traits de base : tous de graisse constante
    def droit(g, p0, p1, w_, c0=None, c1=None, hide=''):
        return g.geste(p0, p1, (w_, w_, w_), c0, c1, hide=hide)

    def heng(g, x0, x1, y, k=1.0, c0=True, c1=True, flat=False, hide=''):
        """Horizontale d'axe y au départ ; monte de 6° (flat = à plat). Bouts coupés en biais, ou cachés (c0/c1=False)."""
        p0, p1 = (x0, y), (x1, y+(0.0 if flat else (x1-x0)*r))
        k0 = g.cutd(p0, -62) if c0 is True else (c0 or None); k1 = g.cutd(p1, -54) if c1 is True else (c1 or None)
        return droit(g, p0, p1, Wh*k, k0, k1, hide)

    def heng_t(g, x0, x1, ytop, k=1.0, c0=True, c1=True, hide=''):
        """Horizontale dont le coin HAUT du bout droit est à ytop (les barres montent vers leur repère)."""
        y1 = ytop-(0.4698 if c1 else 0.4973)*Wh*k
        return g.cale(lambda dy: heng(g, x0, x1, y1+dy-(x1-x0)*r, k, c0, c1, hide=hide), ytop, 'max')

    # SIGNATURE « TOME » (止め, l'arrêt) : au pied d'un fût, le pinceau appuie vers le bas à droite puis se relève. Le pied
    # n'est plus coupé net : il est coupé en biais, coin droit sur la ligne, coin gauche plus haut — parallèle à la tête.
    TOME = -P.get('tome', 16.0)
    tome = lambda x, ybot, wv: g_cut((x+0.5*wv, ybot), TOME)

    def shu(g, x, ytop, ybot, k=1.0, head=True, hide=''):
        """Fût d'axe x, visible de ybot à ytop : tête en biais (coin gauche plus haut) ou à plat, pied en tome."""
        wv = W*k
        return droit(g, (x, ytop), (x, ybot), wv, g.cutd((x-0.5*wv, ytop), HEAD) if head else plat(ytop), tome(x, ybot, wv), hide)

    # Le caractère des diagonales. Droites et coupées à plat, elles rendaient k, v, A, K, R trop géométriques (retour
    # d'usage). Chaque diagonale est donc UN geste cambré (`diag_bow`, part de sa longueur ; 0 = droite) et le pinceau
    # s'appuie à l'un de ses bouts (`diag_appui`) : 25 % d'écart au plus, jamais de pointe.
    BOW = P.get('diag_bow', 0.032)
    APPUI = P.get('diag_appui', True)

    def axe_y(g, n0, n1, y):
        """Point de l'axe d'un trait déjà tracé (segments g.skel[n0:n1]) à la hauteur y : on le lit sur le tracé, on ne
        le recalcule pas (une diagonale cambrée n'est plus sur sa corde)."""
        for sg in g.skel[n0:n1]:
            at = (lambda t, sg=sg: bez(sg[1:], t)) if sg[0] == 'C' else (lambda t, sg=sg: add(sg[1], mul(sub(sg[2], sg[1]), t)))
            for k in range(16):
                t0, t1 = k/16.0, (k+1)/16.0
                if (at(t0)[1]-y)*(at(t1)[1]-y) <= 0.0:
                    for _ in range(40):                       # dichotomie : le même point exact à toutes les graisses
                        tm = 0.5*(t0+t1)
                        if (at(t0)[1]-y)*(at(tm)[1]-y) <= 0.0: t1 = tm
                        else: t0 = tm
                    return at(0.5*(t0+t1))
        raise ValueError(f'{g.name} : aucun trait ne passe à la hauteur {y:.0f}')

    def cambre(p0, p1, vers):
        """Cambrure signée d'un trait p0→p1 dont le ventre regarde le point `vers` (0 si le trait reste droit)."""
        if not BOW or vers is None: return 0.0
        n = left(unit(sub(p1, p0))); m = mul(add(p0, p1), 0.5)
        return BOW if (vers[0]-m[0])*n[0]+(vers[1]-m[1])*n[1] > 0 else -BOW

    def diag(g, p0, p1, w_, c0=None, c1=None, vers=None, libre='', plein=True, hide=''):
        """Diagonale de graisse w_. `vers` : le blanc que regarde son ventre (sans lui, elle reste droite : N, M, Z).
        `libre` : le bout où le pinceau s'appuie, '0' = départ, '1' = arrivée ; elle est plus pleine là, plus légère
        à l'autre bout, qui est une jonction ou une sortie. Sans `libre`, la graisse est constante."""
        ws = (w_, w_, w_)
        if APPUI and libre in ('0', '1'):
            hi, lo = (1.0, 0.80) if plein else (1.22, 0.96)
            a0, a1 = (hi, lo) if libre == '0' else (lo, hi)
            ws = (a0*w_, 0.5*(a0+a1)*w_, a1*w_)
        b = cambre(p0, p1, vers)
        if not b: return g.geste(p0, p1, ws, c0, c1, hide=hide)
        u = unit(sub(p1, p0)); n = left(u); t = math.tan(4.0*b)   # UN seul arc : deux nœuds, pas de nœud au milieu (un nœud
        return g.flow([(p0, add(u, mul(n, t)), ws[0]), (p1, sub(u, mul(n, t)), ws[2])], c0, c1, hide=hide)   # de plus et le trait ondule)

    def gras(g, p0, p1, k=1.0, c0=None, c1=None, vers=None, libre='', hide=''):
        """Descente « \\ » : pleine."""
        return diag(g, p0, p1, W*k, c0, c1, vers, libre, True, hide)

    def leger(g, p0, p1, k=1.0, c0=None, c1=None, vers=None, libre='', hide=''):
        """Montée « / » : légère."""
        return diag(g, p0, p1, LEG*k, c0, c1, vers, libre, False, hide)

    def tete(x, yvis, p_to, wd, a=HEAD):
        """Départ d'un trait à tête en biais : (nœud, coupe) tels que le coin le plus haut de la tête soit à yvis."""
        p = (x, yvis); c = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        for _ in range(4):
            d = unit(sub(p_to, p)); p = (x, yvis-abs(c[1])*(wd/2)/abs(d[0]*c[1]-d[1]*c[0]))
        return p, g_cut(p, a)

    def monte(g, x_top, top, p_bot, c1=None, vers=None, libre='0', k=1.0):
        """Montée légère dont le haut est libre : elle reçoit une tête de pinceau, dans le biais de la tête des fûts —
        presque en travers du trait, donc sans pointe. (Une descente « \\ », elle, part à plat : le pinceau y entre dans
        le sens du trait, une tête en biais y ferait une pointe.)"""
        wd = LEG*k*(1.22 if APPUI and libre == '0' else 1.0)
        def trace(dy):                                        # cambré, le trait ne part plus dans l'axe de sa corde :
            p0, c0 = tete(x_top, top+dy, p_bot, wd)           # on cale le coin de la tête sur le repère
            return leger(g, p0, p_bot, k, c0, c1, vers, libre)
        return g.cale(trace, top, 'max')

    def pose(g, p0, foot, c0, k=1.0):
        """Descente « \\ » libre (jambe de k K R, A, x X), forme par défaut : pleine, elle se couche vers son pied et s'y
        appuie, posée à plat sur la ligne comme les pieds de v w y. (Pas de tome ici : sur un trait couché, la coupe en
        biais du pied des fûts devient presque parallèle au trait et fait une lame.)"""
        return gras(g, p0, foot, k, c0=c0, c1=plat(foot[1]), vers=(p0[0], foot[1]), libre='1')

    def harai(g, p0, foot, c0, k=1.0):
        """VARIANTE « HARAI » (払い, le balayage) : la descente « \\ » libre ne se pose pas : arrivée près de la ligne, elle
        tourne et file vers la droite en s'allégeant, comme le trait droit de 人. Le dessous du balayage est calé sur la
        ligne ; le bout garde 0,6 pinceau, coupé en biais comme une barre. Le pied visé est en retrait de `recul` : le
        balayage dépasse à droite."""
        ww = W*k; u = unit(sub(foot, p0)); ext = 0.22*X; hb = 0.46*abs(p0[1]-foot[1])
        def trace(dy):
            pb = add(foot, mul(u, -hb/abs(u[1]))); pb = (pb[0], pb[1]+dy)     # sur la droite de la jambe, à 46 % de sa hauteur
            pe = (foot[0]+ext, 0.5*0.72*ww+dy)
            return g.flow([(p0, u, 0.86*ww), (pb, u, ww), (pe, unit((1.0, 0.06)), 0.72*ww)], c0=c0, c1=g.cutd(pe, -54.0))
        return g.cale(trace, foot[1])

    def descente(g, p0, foot, c0, recul, k=1.0):
        """La descente « \\ » libre de la lettre g, dans la forme que le style a choisie pour elle : posée (défaut) ou
        balayée (harai, pied visé `recul` plus à gauche, puisque le balayage file ensuite vers la droite)."""
        if var(g.name) == 'harai': return harai(g, p0, (foot[0]-recul, foot[1]), c0, k)
        return pose(g, p0, foot, c0, k)

    def jambe(g, pj, c0, foot, k=1.0):
        """Jambe libre (k, K, R) de pj au pied `foot` : pleine, elle se couche vers son pied (posée ou balayée)."""
        return descente(g, pj, foot, c0, 0.0, k)

    def sous_tete(corner, p_to, wd, a=HEAD):
        """Départ d'une descente qui sort de SOUS la tête d'un fût : son coin haut tombe sur le coin de la tête
        (`corner`), et elle est coupée dans le même biais."""
        c = (math.cos(math.radians(a)), math.sin(math.radians(a))); p = corner
        for _ in range(5):
            d = unit(sub(p_to, p)); p = add(corner, mul(c, (wd/2)/abs(d[0]*c[1]-d[1]*c[0])))
        return p, g_cut(corner, a)

    def au_pied(corner, p_from, wd):
        """Arrivée d'une descente sur la ligne, contre un fût : son bord droit tombe pile sur le coin du pied (`corner`),
        rien ne dépasse du fût."""
        p = corner
        for _ in range(5):
            d = unit(sub(p, p_from)); p = (corner[0]-(wd/2)/abs(d[1]), corner[1])
        return p

    at_y = lambda a, b, y: (a[0]+(y-a[1])/(b[1]-a[1])*(b[0]-a[0]), y)     # point de la droite a-b à la hauteur y

    # ------------------------------------------------------------------ le point : un carré un peu penché
    SV = 0.88                                                 # flanc du point, en parts du pinceau
    PH = lambda k=1.0: W*k*(SV+TL)                            # hauteur totale d'un point

    def point(g, x0, ylow, k=1.0):
        """Le point : un carré un peu penché. Flancs verticaux écartés de la largeur du pinceau, haut et bas dans le
        biais de la tête des fûts. x0 = bord gauche, ylow = son point le plus bas ; k pour un point plus petit."""
        s = W*k; h = s*TL
        return g.poly([(x0, ylow+h), (x0+s, ylow), (x0+s, ylow+SV*s), (x0, ylow+SV*s+h)])

    # ------------------------------------------------------------------ crochets et courbes ouvertes
    FIN = 0.58                                                # graisse d'un crochet à plat, en parts du pinceau

    def crochet(g, xs, ytop, ybase, x_end, R_, hide=''):
        """Fût qui tourne puis file À PLAT (g, j, t, J) : un quart de tour de rayon R_, puis une droite horizontale
        coupée en biais comme une barre. La graisse passe du fût à la barre dans le virage. ybase = bas visible."""
        # SIGNATURE « HANE » (撥ね, le relevé) : le crochet tourne, file à plat, puis le pinceau se relève d'un coup :
        # le bout remonte à 40°, du côté où le crochet file (乚 pour t, 亅 pour j g J). Le bout garde 0,58 pinceau.
        sg = 1.0 if x_end > xs else -1.0
        a_h = math.radians(P.get('hane', 40.0)); hh = 0.42*abs(x_end-xs-sg*R_)*math.tan(a_h)
        def trace(dy):
            yb = ybase+dy+0.5*FIN*W
            return g.flow([((xs, ytop), (0, -1), W), ((xs, yb+R_), (0, -1), W, 0.42), ((xs+sg*R_, yb), (sg, 0), FIN*W, 0.42),
                           ((x_end, yb+hh), (sg*math.cos(a_h), math.sin(a_h)), FIN*W)],
                          c0=g.cutd((xs-0.5*W, ytop), HEAD), c1=None, hide=hide)
        return g.cale(trace, ybase)

    def sur_arc(pa, pb, db):
        """Direction en pa d'un arc qui joint pa et pb et dont la tangente en pb est db : la corde fait le même angle
        avec les deux tangentes. Une direction écrite « à l'œil » donne un plat suivi d'un coude (le bas du e)."""
        c = unit(sub(pb, pa)); k = 2.0*(db[0]*c[0]+db[1]*c[1])
        return (k*c[0]-db[0], k*c[1]-db[1])

    def depart(pts):
        """Le premier nœud d'un geste (une fin de courbe visible) part sur l'arc que définit le nœud suivant."""
        (p0, _, *r0), (p1, d1, *_) = pts[0], pts[1]
        return [(p0, sur_arc(p0, p1, unit(d1)), *r0)]+list(pts[1:])

    def ouvert(g, pts, bot, end, target=None, arc0=False, lie=''):
        """Courbe ouverte (c, e, s, 3, 5, 9...) : `pts`, puis le bas de la panse (x, sens), puis la fin (point, graisse),
        qui SUIT LA COURBE : sa direction n'est pas écrite, elle est celle de l'arc qui part du bas de la panse.
        arc0 : le premier nœud est lui aussi une fin de courbe (c, s). Le bas est calé sur son repère."""
        xb, sg = bot; pe, we = end
        def trace(dy):
            pb = (xb, 0.54*thin+dy); p1 = (pe[0], pe[1]+dy)
            return g.flow((depart(pts) if arc0 else list(pts))+[(pb, (sg, 0), 1.08*thin), (p1, sur_arc(pb, p1, (sg, 0)), we)], lie=lie)
        return g.cale(trace, -ov if target is None else target)

    def bowl(g, xl, xr, yb, yt, k=None, wl=1.0, wr=1.0):
        """Panse fermée entre les bords visibles xl..xr et yb..yt : pleine sur les flancs, légère en haut et en bas."""
        wq = {0: wr*W, 90: thin, 180: wl*W, 270: 1.08*thin}
        cx = (xl+wl*W/2+xr-wr*W/2)/2; rx = (xr-wr*W/2)-cx
        cy = (yb+1.08*thin/2+yt-thin/2)/2; ry = (yt-thin/2)-cy
        return g.stroke(g.sk().arc(cx, cy, rx, ry, 0, 360, K if k is None else k, wq=wq).close())

    xs0 = 0.5*W                        # axe d'un fût dont le bord gauche est à 0

    # ======================================================================== BAS DE CASSE
    Wo = 500; Wa = 476; Wn = 480
    g = G('o', 0x6F); bowl(g, 0, Wo, -ov, X+ov); g.ax = Wo/2

    def arche(g, xl, xr, y0=0.58*X, top=X):
        """Arche : sort du fût (légère), culmine, redescend en fût plein jusqu'au pied."""
        return g.flow([((xl, y0), (0.50, 1.0), thin), ((xl+0.56*(xr-xl), top+ov-0.27*W), (1, 0.02), 0.54*W),
                       ((xr, 0.60*top), (0, -1), W, 0.42), ((xr, 0.0), (0, -1), W)], c1=tome(xr, 0.0, W))

    g = G('n', 0x6E); shu(g, xs0, X, 0); arche(g, xs0, Wn-xs0)
    g = G('h', 0x68); shu(g, xs0, ASC, 0); arche(g, xs0, Wn-xs0)
    Wm = 2*Wn-W-26
    g = G('m', 0x6D); shu(g, xs0, X, 0); xm = Wn-xs0-13; arche(g, xs0, xm); arche(g, xm, Wm-xs0)
    g = G('u', 0x75); xr = Wn-xs0; g.ax = Wn/2
    g.flow([((xs0, X), (0, -1), W), ((xs0, 0.40*X), (0, -1), W, 0.42), ((xs0+0.44*(xr-xs0), 0.27*W-ov), (1, -0.02), 0.54*W),
            ((xr, 0.44*X), (0.50, 1.0), thin)], c0=g.cutd((xs0-0.5*W, X), HEAD))
    shu(g, xr, X, 0)
    Wr = 330

    def r_bras(g, fin=None):
        """Le bras du r : il sort du fût (léger), culmine, et finit sur l'arc parti de son sommet (pas de coude), coupé
        d'équerre. fin : fonction (sommet) -> point où finit le bras ; sans elle, la fin ordinaire du r."""
        def trace(dy):
            t = (xs0+0.56*(Wr-xs0), X+ov-0.29*W+dy)                               # sommet, puis fin du bras
            e = (Wr-0.36*W, X-0.56*W+dy) if fin is None else fin(t)
            a2 = 2.0*math.atan2(e[1]-t[1], e[0]-t[0])                             # la fin reste sur l'arc : pas de coude
            return g.flow([((xs0, 0.56*X), (0.50, 1.0), thin), (t, (1, 0.0), 0.58*W), (e, (math.cos(a2), math.sin(a2)), TERM*W)])
        return g.cale(trace, X+ov, 'max')

    g = G('r', 0x72); shu(g, xs0, X, 0); r_bras(g)
    g = G('i', 0x69); shu(g, xs0, X, 0); point(g, 0, CAP-PH()); g.ax = xs0   # sommet du point sur la hauteur de capitale
    g = G('dotlessi', 0x131); shu(g, xs0, X, 0)
    # --- l : deux formes — "variantes": {"l": "pied"}.
    if var('l') == 'pied':
        g = G('l', 0x6C); crochet(g, xs0, ASC, 0.0, xs0+0.46*X, 0.24*X)      # le pied du t (même rayon), un peu plus court
    else:
        g = G('l', 0x6C); shu(g, xs0, ASC, 0)
    g = G('j', 0x6A, lref=0.0); crochet(g, xs0, X, DSC, xs0-0.44*X, 0.24*X); point(g, 0, CAP-PH())
    # --- a : deux formes, choisies par le style — "variantes": {"a": "deux-etages"} (voir VARIANTES en tête de fichier).
    if var('a') == 'deux-etages':
        # deux étages : UN geste pour la tête et le fût — il part d'une fin de courbe (comme c, s, 6), passe l'épaule
        # du n et redescend en fût plein jusqu'à la ligne, coupé net ; puis la panse de a d b p q, en plus petit.
        Wa2 = 438; xr2 = Wa2-xs0; xt2 = 0.14*Wa2+0.2*W        # un peu plus étroit que a d b p q ; la tête rentre de 14 %
        g = G('a', 0x61); g.ax = 0.52*Wa2
        g.flow(depart([((xt2, 0.76*X), (0.5, 1.0), TERM*W), ((xt2+0.50*(xr2-xt2), X+ov-0.27*W), (1, 0.0), 0.54*W),
                       ((xr2, 0.60*X), (0, -1), W, 0.42), ((xr2, 0.0), (0, -1), W)]), c1=tome(xr2, 0.0, W))
        bowl(g, 0, Wa2, -ov, 0.585*X-0.10*dw, wl=0.90)        # petite panse : son flanc s'allège un peu, son toit descend en gras
    else:
        g = G('a', 0x61); bowl(g, 0, Wa, -ov, X+ov); shu(g, Wa-xs0, X, 0); g.ax = Wa/2      # un étage (défaut)
    g = G('d', 0x64); st_d = bowl(g, 0, Wa, -ov, X+ov); shu(g, Wa-xs0, ASC, 0)      # st_d : la panse, lue par r.rond (fin de fichier)
    g = G('b', 0x62); shu(g, xs0, ASC, 0); bowl(g, 0, Wa, -ov, X+ov)
    g = G('p', 0x70); shu(g, xs0, X, DSC); bowl(g, 0, Wa, -ov, X+ov)       # fût plein jusqu'en bas, comme b et d
    g = G('q', 0x71); bowl(g, 0, Wa, -ov, X+ov); shu(g, Wa-xs0, X, DSC)
    # --- g : deux formes — "variantes": {"g": "deux-etages"}.
    if var('g') == 'deux-etages':
        # deux étages : un ŒIL (une panse plus petite que celle du o, calée à gauche), une BOUCLE large et plate sous la
        # ligne, un LIEN léger entre les deux, une OREILLE. Les quatre traits sont ceux de la police : deux panses
        # (pleines sur les flancs, légères en haut et en bas), une petite montée légère, une barre qui monte de 6°.
        # Le blanc entre l'œil et la boucle (0,17 hauteur d'x) ne dépend pas de la graisse : il ne se bouche pas en gras.
        Wg2 = 486; xe0, xe1 = 0.05*Wg2, 0.80*Wg2               # la boucle fait la largeur de la lettre ; l'œil est plus étroit
        ye0, yl1 = 0.36*X, 0.19*X                              # bas de l'œil, haut de la boucle (bords visibles)
        g = G('g', 0x67); g.ax = 0.5*(xe0+xe1)
        n_o = len(g.skel); bowl(g, xe0, xe1, ye0, X+ov, wl=0.90, wr=0.90)
        n_b = len(g.skel); bowl(g, 0, Wg2, DSC-ov, yl1, wl=0.92, wr=0.92)
        # le lien : il quitte le bas de l'œil vers la gauche et arrive EN TRAVERS du haut de la boucle (couché dans le
        # sens de la boucle, il laissait un coin de blanc aigu entre elle et lui). Ses deux bouts sont posés SUR l'axe
        # des panses, lus sur leur tracé : ils restent dans l'encre à toutes les graisses.
        q_o = g.skel[n_o+2][1:]; q_b = g.skel[n_b+1][1:]       # œil : du flanc gauche au bas ; boucle : du sommet au flanc gauche
        g.flow([(bez(q_o, 0.70), (-0.45, -1.0), thin), (bez(q_b, 0.45), (0.75, -1.0), thin)], hide='01')
        # l'oreille : une barre légère qui monte de 6°, comme celles du t et du f. Elle naît SUR l'axe du trait de l'œil
        # (le quart qui va du flanc droit au sommet), son coin haut arrive sur la hauteur d'x, au bord droit de la boucle.
        ko = 0.92; quart = g.skel[n_o][1:]
        axe_o = lambda x_, dy: X+dy-0.4698*Wh*ko-(Wg2-x_)*r    # l'axe de la barre, à l'abscisse x_

        def oreille(dy):
            lo, hi = 0.0, 1.0
            for _ in range(48):                                # dichotomie : le même point exact à toutes les graisses
                m = 0.5*(lo+hi); q = bez(quart, m)
                if q[1] < axe_o(q[0], dy): lo = m
                else: hi = m
            x0 = bez(quart, 0.5*(lo+hi))[0]
            return heng(g, x0, Wg2, axe_o(x0, dy), ko, c0=False, hide='0')
        g.cale(oreille, X, 'max')
    else:
        g = G('g', 0x67); bowl(g, 0, Wa, -ov, X+ov); crochet(g, Wa-xs0, X, DSC, Wa-xs0-0.84*Wa, 0.30*X)   # simple (défaut)

    Wc = 440
    g = G('c', 0x63); g.ax = Wc/2
    ouvert(g, [((0.90*Wc, 0.735*X), (-0.30, 1.0), TERM*W), ((0.53*Wc, X+ov-0.5*thin), (-1, 0), thin), ((xs0, 0.50*X), (0, -1), W)],
           (0.54*Wc, 1), ((0.90*Wc, 0.265*X), TERM*W), arc0=True)
    We = 476
    g = G('e', 0x65); g.ax = We/2; ybar = 0.44*X; kb = 0.80*thin/Wh; xb1 = We-0.42*W
    heng(g, 0.5*W, xb1, ybar, kb, c0=False, c1=False)                       # barre légère qui monte, prise dans la panse
    xe0 = We-0.34*W; y0e = ybar+(xe0-0.5*W)*r-0.5*kb*Wh*math.hypot(1.0, r)   # sur le bord BAS de la barre

    def e_bowl(g, xo=0.0):
        """La panse part du bord bas de la barre, en travers d'elle : le dessous de la barre et le bout de la panse ne
        font qu'une seule droite jusqu'à la pointe (sinon la barre « monte puis redescend »)."""
        ouvert(g, [((xo+xe0, y0e), (-r, 1.0), 0.68*W), ((xo+0.50*We, X+ov-0.5*thin), (-1, 0), thin), ((xo+xs0, 0.50*X), (0, -1), W)],
               (xo+0.53*We, 1), ((xo+0.90*We, 0.262*X), TERM*W), lie='0')     # le départ est une jonction avec la barre
    e_bowl(g)
    Ws = 410
    g = G('s', 0x73, sb=(0.6, 0.6))
    ouvert(g, [((0.88*Ws, 0.785*X), (-0.28, 1.0), TERM*W), ((0.50*Ws, X+ov-0.5*thin), (-1, 0), thin),
               ((0.105*Ws+0.2*W, 0.745*X), (0, -1), 0.78*W), ((0.50*Ws, 0.515*X), (1.0, -0.42), W),
               ((0.895*Ws-0.2*W, 0.262*X), (0, -1), 0.82*W)], (0.49*Ws, -1), ((0.12*Ws, 0.215*X), TERM*W), arc0=True)

    # --- t et f, en PIÈCES (fût, barre) : les ligatures à barre commune (plus bas) réutilisent les mêmes fonctions, avec
    # un décalage. La lettre et la ligature ne peuvent donc pas diverger.
    y_t = X+(ASC-X)*0.6
    xt = 0.30*X; xf = 0.27*X; Rf = 0.24*X      # axes des fûts du t et du f ; rayon du crochet du f
    Yb = X+0.10*X*r                            # le repère des barres de t et de f : coin haut de leur bout droit
    xbt, xbf = xt+0.40*X, xf+0.42*X            # bout droit de la barre d'un t, d'un f (leur bout gauche est à 0)

    def t_fut(g, xo=0.0):
        """Le fût du t : son pied tourne puis file à plat sur la ligne. xo : décalage de la lettre dans une ligature."""
        if var('t') == 'droit': return shu(g, xo+xt, y_t, 0.0)       # "variantes": {"t": "droit"} — les ligatures suivent
        return crochet(g, xo+xt, y_t, 0.0, xo+xt+0.58*X, 0.24*X)

    def f_fut(g, xo=0.0):
        """Le fût du f : même crochet que j, g, t — mais en haut. xo : décalage de la lettre dans une ligature."""
        xe = xo+xf+0.42*X
        return g.cale(lambda dy: g.flow([((xe, ASC-0.5*FIN*W+dy), (-1, 0), FIN*W), ((xo+xf+Rf, ASC-0.5*FIN*W+dy), (-1, 0), FIN*W, 0.42),
                                         ((xo+xf, ASC-0.5*FIN*W+dy-Rf), (0, -1), W, 0.42), ((xo+xf, 0.0), (0, -1), W)],
                                        c0=g.cutd((xe, ASC-0.5*FIN*W+dy), -54.0), c1=tome(xo+xf, 0.0, W)), ASC, 'max')

    g = G('t', 0x74); t_fut(g); heng_t(g, 0.0, xbt, Yb)
    g = G('f', 0x66); f_fut(g); heng_t(g, 0.0, xbf, Yb)

    def bras_jambe(g, Wd, top, a_top=0.93, a_stem=0.40, t_j=0.38, x_foot=0.98):
        """k, K : le bras est une montée légère qui entre dans le fût ; la jambe, pleine, naît à fleur de l'axe du bras."""
        pa, ps = (a_top*Wd, top), (xs0, a_stem*top); va = (0.2*Wd, top)        # le ventre du bras regarde en haut à gauche
        n0 = len(g.skel); monte(g, pa[0], top, ps, vers=va)
        pj = axe_y(g, n0, len(g.skel), ps[1]+t_j*(top-ps[1]))
        jambe(g, pj, le_long(pj, sub(pa, ps)), (x_foot*Wd, 0.0))

    Wk = 450
    g = G('k', 0x6B); shu(g, xs0, ASC, 0); bras_jambe(g, Wk, X)

    def vee(g, x_top, x_v, x_top2, top, flat_first=False):
        """V : une descente pleine, puis une montée légère ; coupées à plat en haut comme en bas, soudées par le pied."""
        cf = (x_v+0.15*W, top)                                                  # la contre-forme : les ventres la regardent
        gras(g, (x_top, top), (x_v, 0.0), c0=plat(top), c1=plat(0.0), vers=cf, libre='0')
        monte(g, x_top2, top, (x_v+0.30*W, 0.0), plat(0.0), cf)

    Wv = 470
    g = G('v', 0x76, sb=(0.45, 0.45)); vee(g, 0.10*Wv, 0.48*Wv, 0.93*Wv, X)
    Ww = 720

    def double_v(g, Wd, top, xs):
        """w, W : deux V. Au milieu, la montée du premier et la descente du second partagent un même sommet à plat."""
        pv1, pv2 = (xs[1]*Wd, 0.0), (xs[3]*Wd, 0.0); pm = (xs[2]*Wd, top)
        c1_, c2_ = (pv1[0]+0.15*W, top), (pv2[0]+0.15*W, top)
        gras(g, (xs[0]*Wd, top), pv1, c0=plat(top), c1=plat(0.0), vers=c1_, libre='0')
        gras(g, pm, pv2, c0=plat(top), c1=plat(0.0), vers=c2_)
        leger(g, (pm[0]-0.26*W, top), (pv1[0]+0.30*W, 0.0), c0=plat(top), c1=plat(0.0), vers=c1_)
        monte(g, xs[4]*Wd, top, (pv2[0]+0.30*W, 0.0), plat(0.0), c2_)

    g = G('w', 0x77, sb=(0.45, 0.45)); double_v(g, Ww, X, (0.07, 0.275, 0.525, 0.73, 0.955))

    def croix(g, Wd, top):
        descente(g, (0.11*Wd, top), (0.90*Wd, 0.0), plat(top), 0.08*Wd)          # la descente se pose (ou balaie : harai)
        monte(g, 0.91*Wd, top, (0.08*Wd, 0.0), plat(0.0), (0.91*Wd, 0.0))      # comme 乂 : les deux se couchent vers leurs pieds

    Wx = 460
    g = G('x', 0x78, sb=(0.5, 0.5)); croix(g, Wx, X)
    Wy = 470
    # --- y : deux formes — "variantes": {"y": "queue-courbe"}.
    if var('y') == 'queue-courbe':
        # queue courbe : la montée légère, moins couchée (elle n'a plus à porter la queue vers la gauche), tourne sous
        # la ligne et file À PLAT, coupée en biais — la fin du j, du g simple et du pied du t. UN seul geste, de la tête
        # appuyée au bout de la queue ; il est calé deux fois : sa tête sur la hauteur d'x, son plat sur les descendantes.
        g = G('y', 0x79, sb=(0.45, 0.45)); xh = 0.93*Wy; xi = 0.38*Wy; Ry = 0.30*X; x_fin = -0.10*Wy
        wd = LEG*(1.22 if APPUI else 1.0); dv = math.atan(math.tan(4.0*BOW)) if BOW else 0.0   # cambrure des diagonales
        rot = lambda v, a_: (v[0]*math.cos(a_)-v[1]*math.sin(a_), v[0]*math.sin(a_)+v[1]*math.cos(a_))
        n0 = len(g.skel)

        def queue(dyt):
            def trace(dyb):
                yb = DSC+dyb+0.5*FIN*W; I = (xi, yb)             # où l'axe de la montée couperait le plat de la queue
                d = unit(sub(I, (xh, X))); t = Ry*math.tan(0.5*math.acos(-d[0]))
                A = sub(I, mul(d, t)); B = (I[0]-t, yb)          # début et fin du virage, de rayon Ry
                p0, c0 = tete(xh, X+dyt, A, wd)
                return g.flow([(p0, rot(d, dv), wd), (A, rot(d, -dv), 0.98*LEG), (B, (-1, 0), FIN*W, 0.42), ((x_fin, yb), (-1, 0), FIN*W)],
                              c0=c0, c1=g.cutd((x_fin, yb), -62.0))
            return g.cale(trace, DSC)
        g.cale(queue, X, 'max')
        pj = axe_y(g, n0, len(g.skel), 0.10*X)                                   # la descente pleine finit à fleur de son axe
        gras(g, (0.10*Wy, X), pj, c0=plat(X), c1=le_long(pj, sub((xi, DSC), (xh, X))), vers=(0.5*Wy, X), libre='0')
    else:
        g = G('y', 0x79, sb=(0.45, 0.45)); ya, yb_ = (0.93*Wy, X), (0.17*Wy, DSC)   # la montée légère descend jusqu'au repère
        n0 = len(g.skel); monte(g, ya[0], X, yb_, plat(DSC), vers=(Wy, DSC))     # tête appuyée ; la queue se couche à gauche
        pj = axe_y(g, n0, len(g.skel), 0.10*X)                                   # la descente pleine finit à fleur de son axe
        gras(g, (0.10*Wy, X), pj, c0=plat(X), c1=le_long(pj, sub(yb_, ya)), vers=(0.5*Wy, X), libre='0')

    def zed(g, Wd, top, x0, x1, xd):
        """z, Z : une barre qui monte en haut, une barre À PLAT en bas (elle porte la lettre sur la ligne de base, comme
        celle du 2), reliées par une montée légère dont les deux bouts sont à fleur des axes."""
        heng_t(g, x0*Wd, x1*Wd, top); yz = lambda x_: top-0.4698*Wh-(x1*Wd-x_)*r        # axe de la barre du haut
        yb0 = 0.50*1.12*Wh; xb = (x0-0.01)*Wd; dep = (x1-xd)*Wd                          # la barre du bas dépasse la montée
        g.cale(lambda dy: heng(g, xb, Wd, yb0+dy, 1.12, flat=True), 0.0)                  # autant que celle du haut
        p0 = (xd*Wd, yz(xd*Wd)); p1 = (xb+dep, yb0)
        leger(g, p0, p1, c0=le_long(p0, (1, r)), c1=le_long(p1, (1, 0)))

    Wz = 430
    g = G('z', 0x7A, sb=(0.6, 0.6)); zed(g, Wz, X, 0.06, 0.94, 0.80)
    g = G('oe', 0x153); bowl(g, 0, Wo, -ov, X+ov); xo = Wo-0.90*W
    heng(g, xo+0.5*W, xo+xb1, ybar, kb, c0=False, c1=False); e_bowl(g, xo)

    # ======================================================================== CAPITALES
    Kc = P.get('roundness_uc', K)

    def panse(g, x, ytop, ybot, xr, sq=0.52, wr=0.98):
        """Panse de capitale (B, D, P, R) : légère en haut et en bas, pleine sur le flanc. ytop/ybot = bords visibles."""
        yt_, yb2_ = ytop-0.5*Wh, ybot+0.5*Wh; ry = (yt_-yb2_)/2; xa = x+sq*(xr-0.5*wr*W-x)
        sk = g.sk().move(x, yt_, Wh).line(xa, yt_, Wh)
        sk.arc(xa, yb2_+ry, xr-0.5*wr*W-xa, ry, 90, -90, Kc, wq={0: wr*W, 90: Wh, 180: Wh, 270: Wh}, oval=False)
        sk.line(x, yb2_, Wh)
        return g.stroke(sk)

    def bowl_c(g, xl, xr, yb=None, yt=None):
        return bowl(g, xl, xr, -ovc if yb is None else yb, H+ovc if yt is None else yt, Kc)

    def barres(g, xl, specs):
        """Barres d'un E, F, L... : (x de fin, hauteur visible du HAUT de la barre à droite, graisse)."""
        for x1, ytop, k_ in specs:
            heng_t(g, xl, x1, ytop, k_, c0=False)

    # --- I : deux formes — "variantes": {"I": "empattements"}.
    if var('I') == 'empattements':
        # la barre du T en haut, la barre du pied d'un E en bas (toutes deux montent de 6°), le fût entre les deux
        WI = 0.30*H+0.9*W
        g = G('I', 0x49, 'uc'); g.ax = WI/2
        heng_t(g, 0, WI, H, 1.0); shu(g, WI/2, H-0.5*WI*r-0.2*Wh, 0, head=False); heng_t(g, 0, WI, 1.1*Wh+WI*r, 1.1)
    else:
        g = G('I', 0x49, 'uc'); shu(g, xs0, H, 0); g.ax = xs0
    We_c = 450; top_l = H-(We_c-xs0)*r                       # hauteur du coin haut-gauche d'un E : la barre monte vers H
    g = G('E', 0x45, 'uc'); shu(g, xs0, top_l, 0, head=False); g.ax = 0.5*We_c
    barres(g, xs0, [(We_c, H, 1.0), (0.80*We_c, 0.52*H+0.5*Wh, 1.0), (1.04*We_c, 1.1*Wh+(1.04*We_c-xs0)*r, 1.1)])
    g = G('F', 0x46, 'uc'); shu(g, xs0, top_l, 0, head=False)
    barres(g, xs0, [(We_c, H, 1.0), (0.80*We_c, 0.52*H+0.5*Wh, 1.0)])
    g = G('L', 0x4C, 'uc'); shu(g, xs0, H, 0); barres(g, xs0, [(0.98*We_c, 1.1*Wh+(0.98*We_c-xs0)*r, 1.1)])
    Wh_c = 600
    g = G('H', 0x48, 'uc'); shu(g, xs0, H, 0); shu(g, Wh_c-xs0, H, 0); heng(g, xs0, Wh_c-xs0, 0.50*H-(Wh_c-W)*r/2, c0=False, c1=False)
    Wt_c = 560
    g = G('T', 0x54, 'uc', sb=(0.5, 0.5)); heng_t(g, 0, Wt_c, H, 1.05); shu(g, Wt_c/2, H-0.5*Wt_c*r-0.2*Wh, 0, head=False)
    Wo_c = 690
    g = G('O', 0x4F, 'uc'); bowl_c(g, 0, Wo_c)
    g = G('Q', 0x51, 'uc'); bowl_c(g, 0, Wo_c); g.ax = Wo_c/2                # queue : une courte descente pleine, à plat aux deux bouts
    gras(g, (0.57*Wo_c, 0.20*H), (0.96*Wo_c, DSC/2), 0.80, c0=plat(0.20*H), c1=plat(DSC/2), vers=(0.57*Wo_c, DSC/2), libre='1')
    Wc_c = 610

    def c_cap(g, Wd):
        return ouvert(g, [((0.90*Wd, 0.775*H), (-0.30, 1.0), TERM*W), ((0.54*Wd, H+ovc-0.5*thin), (-1, 0), thin), ((xs0, 0.50*H), (0, -1), W)],
                      (0.55*Wd, 1), ((0.90*Wd, 0.225*H), TERM*W), target=-ovc, arc0=True)
    g = G('C', 0x43, 'uc'); g.ax = Wc_c/2; c_cap(g, Wc_c)
    Wg_c = 640
    g = G('G', 0x47, 'uc'); xg = Wg_c-0.48*W; ybg = 0.40*H
    g.cale(lambda dy: g.flow(depart([((0.90*Wg_c, 0.775*H), (-0.30, 1.0), TERM*W), ((0.54*Wg_c, H+ovc-0.5*thin), (-1, 0), thin),
                                     ((xs0, 0.50*H), (0, -1), W), ((0.55*Wg_c, 0.54*thin-ovc+dy), (1, 0), 1.08*thin),
                                     ((xg, ybg+0.5*Wh), (0, 1), 0.96*W, 0.45)]), c1=plat(ybg+0.5*Wh)), -ovc)
    heng(g, 0.57*Wg_c, xg, ybg, flat=True, c1=False)
    Wd_c = 620
    g = G('D', 0x44, 'uc'); shu(g, xs0, H, 0, head=False); panse(g, xs0, H, 0, Wd_c, 0.36)
    Wp_c = 500; ymp = 0.43*H
    g = G('P', 0x50, 'uc'); shu(g, xs0, H, 0, head=False); panse(g, xs0, H, ymp, Wp_c)
    g = G('R', 0x52, 'uc'); shu(g, xs0, H, 0, head=False); panse(g, xs0, H, ymp, Wp_c)
    if var('R') == 'jambe-courbe':
        # "variantes": {"R": "jambe-courbe"} : la jambe part de l'axe de la barre basse de la panse (bout caché), en léger,
        # tourne en prenant sa graisse et descend droit, pleine, jusqu'à la ligne
        xvr_ = 0.93*Wp_c; yr_ = ymp+0.5*Wh
        g.flow([((0.40*Wp_c, yr_), (1, 0), Wh), ((0.60*Wp_c, yr_), (1, 0), Wh), ((xvr_, yr_-0.27*H), (0, -1), W, 0.5), ((xvr_, 0.0), (0, -1), W)],
               c1=plat(0.0), hide='0')
    else:
        jambe(g, (0.46*Wp_c, ymp+0.5*Wh), plat(ymp+0.5*Wh), (1.01*Wp_c, 0.0))               # jambe pleine, née à fleur de la barre
    Wb_c = 520; ymb = 0.53*H
    g = G('B', 0x42, 'uc'); shu(g, xs0, H, 0, head=False)
    panse(g, xs0, H, ymb-0.5*Wh, 0.93*Wb_c); panse(g, xs0, ymb+0.5*Wh, 0, Wb_c)
    Wu_c = 590
    g = G('U', 0x55, 'uc'); xr = Wu_c-0.5*W; g.ax = Wu_c/2
    g.flow([((xs0, H), (0, -1), W), ((xs0, 0.36*H), (0, -1), W, 0.42), ((0.50*Wu_c, 0.54*thin-ovc), (1, 0), 1.08*thin),
            ((xr, 0.36*H), (0, 1), W, 0.42), ((xr, H), (0, 1), W)], c0=g.cutd((xs0-0.5*W, H), HEAD), c1=g.cutd((xr-0.5*W, H), HEAD))
    Wj_c = 400
    g = G('J', 0x4A, 'uc'); crochet(g, Wj_c-xs0, H, 0.0, 0.05*Wj_c, 0.36*Wj_c)
    Wk_c = 570
    g = G('K', 0x4B, 'uc'); shu(g, xs0, H, 0); bras_jambe(g, Wk_c, H, 0.93, 0.40, 0.36, 0.99)
    Wa_c = 660
    g = G('A', 0x41, 'uc', sb=(0.45, 0.45)); g.ax = 0.50*Wa_c                # montée légère, descente pleine, sommet et pieds à plat
    la, lb = (0.455*Wa_c, H), (0.085*Wa_c, 0.0); ra, rb = (0.455*Wa_c+0.36*W, H), (0.905*Wa_c, 0.0)
    ca = (0.5*Wa_c, 0.0)                                                     # les ventres regardent l'intérieur, comme 人
    n0 = len(g.skel); leger(g, la, lb, c0=plat(H), c1=plat(0.0), vers=ca, libre='1')
    n1 = len(g.skel); descente(g, ra, rb, plat(H), 0.08*Wa_c)                   # la jambe droite se pose (ou balaie : harai)
    pa0 = axe_y(g, n0, n1, 0.262*H); xa1 = axe_y(g, n1, len(g.skel), 0.30*H)[0]   # barre d'un axe de jambe à l'autre
    droit(g, pa0, (xa1, pa0[1]+(xa1-pa0[0])*r), 0.86*Wh)
    Wv_c = 640
    g = G('V', 0x56, 'uc', sb=(0.45, 0.45)); vee(g, 0.09*Wv_c, 0.485*Wv_c, 0.94*Wv_c, H)
    Ww_c = 930
    g = G('W', 0x57, 'uc', sb=(0.45, 0.45)); double_v(g, Ww_c, H, (0.065, 0.275, 0.495, 0.715, 0.955))
    Wm_c = 780
    g = G('M', 0x4D, 'uc'); shu(g, xs0, H, 0, 0.94); xr = Wm_c-xs0; shu(g, xr, H, 0, 0.94)
    pm = (0.485*Wm_c, 0.0)                                    # les diagonales sortent de SOUS la tête de chaque fût
    p0, c0 = sous_tete((xs0-0.47*W, H), pm, W); gras(g, p0, pm, c0=c0, c1=plat(0.0))
    leger(g, (xr-0.10*W, H-0.37*W*TL), (pm[0]+0.30*W, 0.0), c0=g.cutd((xr-0.47*W, H), HEAD), c1=plat(0.0))
    Wn_c = 620
    g = G('N', 0x4E, 'uc'); shu(g, xs0, H, 0, 0.94); xr = Wn_c-xs0; shu(g, xr, H, 0, 0.94)
    pn = au_pied((xr+0.47*W, 0.0), (xs0, H), W)                 # le pied de la diagonale tombe dans le coin du fût
    p0, c0 = sous_tete((xs0-0.47*W, H), pn, W); gras(g, p0, pn, c0=c0, c1=plat(0.0))
    Wx_c = 620
    g = G('X', 0x58, 'uc', sb=(0.5, 0.5)); croix(g, Wx_c, H)
    Wy_c = 600
    g = G('Y', 0x59, 'uc', sb=(0.45, 0.45)); xc = 0.50*Wy_c; g.ax = xc; pm = (xc, 0.40*H)
    gras(g, (0.09*Wy_c, H), pm, c0=plat(H), vers=(xc, H), libre='0'); monte(g, 0.94*Wy_c, H, (xc+0.10*W, 0.42*H), None, (xc, H))
    shu(g, xc, 0.46*H, 0, head=False)
    Wz_c = 570
    g = G('Z', 0x5A, 'uc', sb=(0.6, 0.6)); zed(g, Wz_c, H, 0.05, 0.95, 0.82)
    Ws_c = 520
    g = G('S', 0x53, 'uc', sb=(0.7, 0.7))
    ouvert(g, [((0.88*Ws_c, 0.80*H), (-0.28, 1.0), 0.80*W), ((0.50*Ws_c, H+ovc-0.5*thin), (-1, 0), thin),
               ((0.085*Ws_c+0.2*W, 0.745*H), (0, -1), 0.80*W), ((0.50*Ws_c, 0.515*H), (1.0, -0.45), W),
               ((0.915*Ws_c-0.2*W, 0.255*H), (0, -1), 0.84*W)], (0.49*Ws_c, -1), ((0.12*Ws_c, 0.20*H), 0.80*W), target=-ovc, arc0=True)
    g = G('OE', 0x152, 'uc'); bowl_c(g, 0, Wo_c); xo = Wo_c-0.55*W
    shu(g, xo+xs0, top_l, 0, head=False)
    barres(g, xo+xs0, [(xo+We_c, H, 1.0), (xo+0.80*We_c, 0.52*H+0.5*Wh, 1.0), (xo+1.04*We_c, 1.1*Wh+(1.04*We_c-xs0)*r, 1.1)])

    # ======================================================================== CHIFFRES
    Wf = 490
    fig = lambda name, uni, sb=('S', 'S'): G(name, uni, 'fig', sb)
    # --- 0 : trois formes — "variantes": {"0": "barre"} ou "pointe". La panse ne change pas.
    g = fig('zero', 0x30); bowl_c(g, 0, Wf)
    if var('0') == 'barre':
        # une montée légère « / », d'un point de l'AXE de la panse à son opposé, dans la diagonale de l'œil (bouts cachés)
        cy0_ = 0.5*((-ovc+0.54*thin)+(H+ovc-0.5*thin)); o0_ = (Wf/2, cy0_, (Wf-W)/2, (H+ovc-0.5*thin)-cy0_)
        q0_ = signes.sur_rayon(o0_, Kc, (o0_[2]-W/2, o0_[3]-0.5*thin))
        leger(g, q0_, (Wf-q0_[0], 2*cy0_-q0_[1]), hide='01')
    elif var('0') == 'pointe':
        point(g, Wf/2-W/2, 0.5*H-0.5*PH())
    g = fig('one', 0x31); x1 = 0.50*Wf
    shu(g, x1, H, 0, head=False); leger(g, (x1-0.36*Wf, 0.745*H), (x1-0.10*W, H-0.28*W), 0.86)   # le petit trait d'attaque
    if var('1') == 'pied': heng(g, x1-0.30*Wf, x1+0.30*Wf, 0.5*Wh, flat=True)                       # "variantes": {"1": "pied"}
    g = fig('two', 0x32); yb2 = 0.50*1.12*Wh; x2 = 0.04*Wf; d2 = 0.11*Wf
    g.flow(depart([((0.10*Wf, 0.75*H), (0.30, 1.0), 0.74*W), ((0.50*Wf, H+ovc-0.5*thin), (1, 0), thin),
                   ((Wf-0.50*W-0.03*Wf, 0.715*H), (0, -1), 0.96*W), ((0.52*Wf, 0.37*H), (-0.80, -1.0), 0.60*W, 0.40),
                   ((x2+d2, yb2), (-0.86, -1.0), 0.60*W, 0.36)]), c1=le_long((x2+d2, yb2), (1, 0)))
    # La base du 2 est À PLAT sur la ligne (retour d'usage) : une barre qui PORTE le signe sur la ligne de base ne monte
    # pas, sinon il a l'air de basculer. Les barres qui montent de 6° sont celles qui ne portent rien (4, 7, E, T...).
    g.cale(lambda dy: heng(g, x2, 1.02*Wf, yb2+dy, 1.12, flat=True), 0.0)
    g = fig('three', 0x33); ym3 = 0.535*H
    g.flow(depart([((0.11*Wf, 0.775*H), (0.30, 1.0), 0.72*W), ((0.47*Wf, H+ovc-0.5*thin), (1, 0), thin),
                   ((0.90*Wf-0.48*W, 0.77*H), (0, -1), 0.90*W), ((0.40*Wf, ym3), (-1, -0.04), 0.94*thin, 0.42)]))
    ouvert(g, [((0.40*Wf, ym3), (1, 0.04), 0.94*thin), ((Wf-0.50*W, 0.265*H), (0, -1), W, 0.42)],
           (0.46*Wf, -1), ((0.09*Wf, 0.225*H), 0.72*W), target=-ovc)
    g = fig('four', 0x34); W4 = 530; x4 = 0.70*W4; y4 = 0.255*H; x4b = 0.03*W4; yl4 = y4-(x4-x4b)*r*0.5
    d4 = 0.11*W4; p1 = (x4b+d4, yl4+d4*r)
    if var('4') == 'ouvert':                                  # "variantes": {"4": "ouvert"} : le léger monte seul, le fût s'arrête plus bas
        shu(g, x4, y4+0.38*H, 0, head=False); heng(g, x4b, W4, yl4)
        leger(g, (x4-0.62*W-0.05*H, H), p1, c0=plat(H), c1=le_long(p1, (1, r)))
    else:
        shu(g, x4, H, 0, head=False); heng(g, x4b, W4, yl4)
        leger(g, (x4-0.20*W, H), p1, c0=plat(H), c1=le_long(p1, (1, r)))
    g = fig('five', 0x35); x5 = 0.20*Wf+0.5*W*0.5; ytb = 0.635*H
    heng_t(g, x5, 0.92*Wf, H, c0=False)
    shu(g, x5, H-(0.92*Wf-x5)*r, 0.50*H, 0.80, head=False)
    y5 = 0.50*H+0.30*W; t5 = (0.54*Wf, ytb-0.5*thin)                         # la panse naît DANS le fût, sur sa pente
    ouvert(g, [((x5, y5), (t5[0]-x5, 2.0*(t5[1]-y5)), thin), (t5, (1, 0), thin), ((Wf-0.50*W, 0.31*H), (0, -1), W)],
           (0.47*Wf, -1), ((0.08*Wf, 0.22*H), 0.72*W), target=-ovc)
    g = fig('six', 0x36); bowl(g, 0, Wf, -ovc, 0.63*H, Kc)
    g.cale(lambda dy: g.flow(depart([((0.80*Wf, 0.875*H), (-0.72, 0.70), 0.70*W), ((0.47*Wf, H+ovc-0.5*thin+dy), (-1, 0), thin),
                                     ((xs0, 0.56*H), (0, -1), W, 0.46), ((xs0, 0.31*H), (0, -1), W)])), H+ovc, 'max')
    g = fig('nine', 0x39); bowl(g, 0, Wf, 0.37*H, H+ovc, Kc); x9 = Wf-0.5*W
    ouvert(g, [((x9, 0.70*H), (0, -1), W), ((x9, 0.46*H), (0, -1), W)], (0.49*Wf, -1), ((0.10*Wf, 0.215*H), 0.72*W), target=-ovc)
    g = fig('seven', 0x37, sb=(0.6, 0.6)); y7 = lambda x_: H-0.4698*Wh-(0.98*Wf-x_)*r
    heng_t(g, 0.02*Wf, 0.98*Wf, H); p0 = (0.82*Wf, y7(0.82*Wf))
    gras(g, p0, (0.36*Wf, 0.0), 0.95, c0=le_long(p0, (1, r)), c1=plat(0.0), vers=(0.36*Wf, H), libre='1')   # jambe née à fleur de la barre
    if var('7') == 'barre':                                    # "variantes": {"7": "barre"} : une courte barre légère, qui monte
        x7 = 0.36*Wf+0.46*0.47*Wf; l7 = 0.21*Wf
        heng(g, x7-l7, x7+l7, 0.47*H-l7*r)
    g = fig('eight', 0x38); ym8 = 0.545*H
    bowl(g, 0.05*Wf, 0.95*Wf, ym8-0.5*thin, H+ovc, Kc, wl=0.90, wr=0.90); bowl(g, 0, Wf, -ovc, ym8+0.5*thin, Kc)

    # ======================================================================== PONCTUATION
    pun = lambda name, uni, sb=(0.6, 0.6): G(name, uni, 'pun', sb)
    TAIL = 0.86                                                # longueur de la queue de la virgule, en parts du pinceau

    def virgule(g, x0, ytop, flip=False):
        """Virgule : elle part du point (le carré penché), puis une queue courte et solide prolonge son flanc droit et se
        courbe vers la gauche ; elle finit par une petite coupe, pas par une pointe. flip : retournée d'un demi-tour."""
        yb = ytop-PH(); h = W*TL
        if flip:
            cx, cy = x0+W/2, ytop-(PH()+TAIL*W)/2; g.pre = lambda p: (2*cx-p[0], 2*cy-p[1])
        point(g, x0, yb)
        E = (x0+0.34*W, yb+0.66*h); B2 = (x0-0.02*W, yb-0.70*W); B1 = (x0+0.27*W, yb-TAIL*W)
        g.forme((E[0], E[1]+0.15*W), [('l', E), ('c', (E[0], E[1]-0.40*W), (B2[0]+0.30*W, B2[1]+0.30*W), B2), ('l', B1),
                                      ('c', (B1[0]+0.46*W, B1[1]+0.18*W), (x0+W, yb-0.58*W), (x0+W, yb)), ('l', (x0+W, yb+0.20*W))])
        g.pre = None

    g = pun('period', 0x2E); point(g, 0, 0)
    g = pun('colon', 0x3A); point(g, 0, 0); point(g, 0, X-PH())
    g = pun('comma', 0x2C); virgule(g, 0, PH())
    g = pun('semicolon', 0x3B); virgule(g, 0, PH()); point(g, 0, X-PH())
    g = pun('quoteright', 0x2019, (0.4, 0.4)); virgule(g, 0, H)
    g = pun('quoteleft', 0x2018, (0.4, 0.4)); virgule(g, 0, H, True)
    g = pun('quotedblright', 0x201D, (0.4, 0.4)); virgule(g, 0, H); virgule(g, 1.55*W, H)
    g = pun('quotedblleft', 0x201C, (0.4, 0.4)); virgule(g, 0, H, True); virgule(g, 1.55*W, H, True)
    g = pun('quotesingle', 0x27, (0.4, 0.4)); shu(g, 0.35*W, H, 0.66*H, 0.70)
    g = pun('quotedbl', 0x22, (0.4, 0.4))
    for dx_ in (0.35*W, 0.35*W+0.26*X): shu(g, dx_, H, 0.66*H, 0.70)
    g = pun('exclam', 0x21, (0.7, 0.7)); shu(g, W/2, H, PH()+0.16*X); point(g, 0, 0)
    Wq = 400
    g = pun('question', 0x3F, (0.6, 0.6)); yq = PH()+0.13*X; wq = 0.66*W; ys = yq+0.9*wq+2.0     # ys : haut du petit fût
    F = (Wq-0.48*W, 0.745*H); S = (0.49*Wq, ys); M = (0.5*(F[0]+S[0])+0.02*Wq, 0.5*(F[1]+S[1]))
    g.flow(depart([((0.08*Wq, 0.765*H), (0.30, 1.0), 0.74*W), ((0.50*Wq, H+ovc-0.5*thin), (1, 0), thin), (F, (0, -1), 0.94*W),
                   (M, (S[0]-F[0], 0.80*(S[1]-F[1])), 0.78*W, 0.40), ((0.49*Wq, yq), (0.0, -1.0), wq, 0.40)]),
           c1=plat(yq), ondule=True)                                           # crochet en S : l'ondulation est voulue
    point(g, 0.49*Wq-W/2, 0)
    # AXE DES CHIFFRES : le milieu de leur hauteur. Tirets, moins, + = × s'y centrent, comme # et % ; hyphen.bdc (APRES) est
    # le trait d'union collé à une minuscule, au milieu des minuscules.
    axe = 0.5*H
    for nm, un, L_, y_ in (('hyphen', 0x2D, 0.50*X, axe), ('hyphen.bdc', None, 0.50*X, 0.50*X), ('endash', 0x2013, X, axe), ('emdash', 0x2014, 1.7*X, axe)):
        g = pun(nm, un, (0.5, 0.5)); heng(g, 0, L_, y_, 1.0, flat=True)
    g = pun('periodcentered', 0xB7); point(g, 0, 0.50*X-PH()/2)
    g = pun('degree', 0xB0, (0.5, 0.5)); rg = 0.115*H
    g.stroke(g.sk().arc(rg+0.25*W, H-rg-0.02*H, rg, rg, 0, 360, KC).close(), 0.46*W)
    g = pun('slash', 0x2F, (0.3, 0.3)); leger(g, (0.50*X, ASC), (0.04*X, DSC*0.45), c0=plat(ASC), c1=plat(DSC*0.45))
    Wpl = 0.84*X; ypl = axe
    g = pun('minus', 0x2212, (0.6, 0.6)); heng(g, 0, Wpl, ypl, 1.0, flat=True, c0=False, c1=False)
    g = pun('plus', 0x2B, (0.6, 0.6)); heng(g, 0, Wpl, ypl, 1.0, flat=True, c0=False, c1=False)
    droit(g, (Wpl/2, ypl+Wpl/2), (Wpl/2, ypl-Wpl/2), W)       # le fût du + est un plein, sa barre est légère : comme dans les lettres
    g = pun('equal', 0x3D, (0.6, 0.6))
    for y_ in (ypl-0.115*H, ypl+0.115*H): heng(g, 0, Wpl, y_, 0.86, flat=True, c0=False, c1=False)
    # --- × # % @ & : les signes des noms et des prix, au pinceau — pleins sur les flancs et sur ce qui descend, légers en
    # haut, en bas et sur ce qui monte. Les cinq signes ont les pleins et les légers des lettres : quand la graisse
    # monte, ce sont leurs largeurs qui s'adaptent. Rien ne dépasse la largeur du pinceau, rien ne finit en pointe.
    sx_ = 0.36*Wpl
    g = pun('multiply', 0xD7, (0.6, 0.6))                      # × : un petit x — descente pleine, montée légère, à plat
    gras(g, (0, ypl+sx_), (2*sx_, ypl-sx_), c0=plat(ypl+sx_), c1=plat(ypl-sx_))
    leger(g, (2*sx_, ypl+sx_), (0, ypl-sx_), c0=plat(ypl+sx_), c1=plat(ypl-sx_))
    # # : deux fûts penchés, pleins ; deux barres légères à plat (leurs bouts libres sont coupés en biais, comme un tiret).
    pn_ = 0.15*H; en_ = 0.215*H+0.55*W; Wn_ = 0.34*H+pn_+en_+1.1*W; xn_ = 0.5*(Wn_-pn_-en_)
    g = pun('numbersign', 0x23, (0.5, 0.5))
    for x_ in (xn_, xn_+en_): droit(g, (x_+pn_, H), (x_, 0.0), W, plat(H), plat(0.0))
    for y_ in (0.5*H-0.5*en_, 0.5*H+0.5*en_): heng(g, 0, Wn_, y_, 1.0, flat=True)
    # % : deux petites panses (elles s'élargissent avec le pinceau) et une montée légère, dans le couloir entre elles.
    lz_ = 0.12*H+2.0*W; hz_ = 0.52*H; dz_ = 0.26*H; Wz_ = 2*lz_+dz_-0.02*H
    g = pun('percent', 0x25, (0.5, 0.5))
    bowl(g, 0, lz_, H+ovc-hz_, H+ovc, Kc); bowl(g, Wz_-lz_, Wz_, -ovc, hz_-ovc, Kc)
    leger(g, (0.5*(Wz_+dz_), H), (0.5*(Wz_-dz_), 0.0), c0=plat(H), c1=plat(0.0))
    # @ : un a à un étage (panse et fût), dont le fût tourne sous la lettre, remonte à droite et l'entoure d'un seul
    # geste : plein sur les flancs, léger en haut et en bas, comme une panse. Quatre pleins se suivent dans la largeur.
    Wat = 0.98*H+0.6*W; hat, bat = 0.97*H, 0.55*DSC
    cya = 0.5*(hat+bat); Rya = 0.5*(hat-bat)-thin/2
    xla, xra = W/2, Wat-W/2                                    # axes des deux flancs du grand tour
    r2x = 0.075*H+0.425*W; xsa = xra-2*r2x                     # le fût du a ; r2x : demi-largeur du retour sous la lettre
    rya_ = 0.255*(hat-bat)-thin/2; rxa_ = 0.5*(xsa-1.5*W-(0.19*H-0.40*W))
    g = pun('at', 0x40, (0.5, 0.5))
    g.stroke(g.sk().arc(xsa-rxa_, cya, rxa_, rya_, 0, 360, Kc, wq={0: W, 90: thin, 180: W, 270: 1.08*thin}).close())
    ya_ = cya+rya_+thin/2
    g.stroke(g.sk().move(xsa, ya_, W).line(xsa, cya, W)
             .arc(xsa+r2x, cya, r2x, 0.80*rya_, 180, 360, KC, wq={180: W, 270: thin, 0: W, 90: thin})
             .arc(0.5*(xla+xra), cya, 0.5*(xra-xla), Rya, 0, 300, Kc, wq={0: W, 90: thin, 180: W, 270: 1.08*thin}),
             None, g.cutd((xsa-0.5*W, ya_), HEAD), None)
    # & : un seul geste (signes.py). La jambe, pleine, part du pied coupé à plat et entre tangente dans la boucle du
    # haut ; la traverse qui en sort est légère ; la panse du bas est pleine à gauche ; le bras monte et finit comme
    # une fin de courbe ouverte (c, s).
    He = (H+ovc-thin/2)-(-ovc+0.54*thin)
    rxb_e = 0.5*(380+0.45*W-0.85*W); rxt_e = 0.5*(250+0.50*W-0.805*W)
    panse_e = (W/2+rxb_e, -ovc+0.54*thin+0.270*He, rxb_e, 0.270*He)
    boucle_e = (W/2+rxb_e+0.045*He, H+ovc-thin/2-0.192*He, rxt_e, 0.192*He)
    pied_e = (W/2+2.45*rxb_e+0.30*W, 0.0)
    t1e, t2e, b1e = signes.esperluette(pied_e, boucle_e, panse_e, Kc)
    pb_, tb_ = signes.sur_ovale(panse_e, Kc, -32.0, 1); lb_ = 0.24*He+0.45*W
    g = pun('ampersand', 0x26, (0.5, 0.4))
    g.stroke(g.sk().move(pied_e[0], pied_e[1], W)
             .arc(*boucle_e, t1e, 90.0, Kc, wq={180: 0.95*W, 270: W, 90: thin, 0: thin})
             .arc(*boucle_e, 90.0, t2e, Kc, wq={90: thin, 0: 0.66*W, 270: 0.60*W, 180: thin})
             .arc(*panse_e, b1e, 328.0, Kc, wq={90: 0.62*W, 180: W, 270: 1.08*thin, 0: 0.70*W})
             .line(pb_[0]+lb_*tb_[0], pb_[1]+lb_*tb_[1], TERM*W), None, plat(0.0), None)
    g = G('Euro', 0x20AC, 'fig'); c_cap(g, 0.92*Wc_c)
    for y_ in (0.585*H, 0.415*H): heng(g, -0.07*Wc_c, 0.56*Wc_c, y_, 0.80, flat=True, c1=False)
    yp0, yp1 = DSC*0.55, ASC; rxp = 0.24*H
    g = pun('parenleft', 0x28, (0.5, 0.3))
    g.flow([((rxp, yp1), (-0.62, -1.0), 0.50*W), ((0.30*W, (yp0+yp1)/2), (0, -1), 0.66*W), ((rxp, yp0), (0.62, -1.0), 0.50*W)])
    g = pun('parenright', 0x29, (0.3, 0.5))
    g.flow([((0, yp1), (0.62, -1.0), 0.50*W), ((rxp-0.30*W, (yp0+yp1)/2), (0, -1), 0.66*W), ((0, yp0), (-0.62, -1.0), 0.50*W)])
    hg = 0.30*X; dxg = 0.33*X; yg = 0.50*X

    def chevron(g, x_apex, x_open):                           # deux petits traits de graisse constante
        droit(g, (x_open, yg+hg), (x_apex, yg), 0.46*W); droit(g, (x_apex, yg), (x_open, yg-hg), 0.46*W)
    step = 0.40*X
    g = pun('guillemotleft', 0xAB, (0.5, 0.5)); chevron(g, 0, dxg); chevron(g, step, step+dxg)
    g = pun('guillemotright', 0xBB, (0.5, 0.5)); chevron(g, dxg, 0); chevron(g, step+dxg, step)
    g = pun('space', [0x20, 0xA0], None); g.width = 215+0.2*W

    # ======================================================================== ACCENTS : de petits parallélogrammes
    def marks(sfx, base_y, sc, ok):
        """Les accents ont la graisse du texte : leur épaisseur se mesure EN TRAVERS du trait (un parallélogramme couché
        est plus fin que sa largeur) et ne se réduit pas sur les capitales ; seule leur hauteur se réduit."""
        ha = 0.235*X*sc; y0 = base_y+0.085*X; dxa = 0.60*ha
        wa = 0.78*W*math.hypot(ha, dxa)/ha                                   # aigu, grave : 0,78 w en travers
        g = G('acute'+sfx, 0xB4 if ok else None, 'mark')                    # la famille du point, couchée
        g.poly([(0, y0), (wa, y0), (dxa+wa, y0+ha), (dxa, y0+ha)])
        g = G('grave'+sfx, 0x60 if ok else None, 'mark')
        g.poly([(dxa, y0), (dxa+wa, y0), (wa, y0+ha), (0, y0+ha)])
        tc = 0.60*W+9.0; a_ = 0.5*(0.52*X+0.75*W); hc = (0.17*X+0.42*W)*sc   # circonflexe : deux bras de tc en travers,
        L_ = math.hypot(a_, hc); tx = tc*L_/hc; ty = tc*L_/a_                # plus large et plus haut quand il s'engraisse
        g = G('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=a_)
        g.poly([(0, y0), (tx, y0), (a_, y0+hc-ty), (2*a_-tx, y0), (2*a_, y0), (a_, y0+hc)])
        kd = 0.82; sd = kd*W; gp = 0.08*X                                    # tréma : deux points presque aussi gros que
        g = G('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=sd+gp/2)      # celui du i
        point(g, 0, y0, kd); point(g, sd+gp, y0, kd)
    marks('', X, 1.0, True); marks('.case', CAP, 0.86, False)
    g = G('cedilla', 0xB8, 'mark', ax=0.0)                                   # cédille : un petit crochet, à la graisse des barres
    pc0, pc1 = (0.03*X, 10.0), (-0.12*X, -0.19*X)                            # un seul arc, qui finit presque à plat vers la gauche
    g.flow([(pc0, sur_arc(pc0, pc1, (-1.0, 0.10)), 0.60*W), (pc1, (-1.0, 0.10), 0.60*W)])

    # ======================================================================== JOINTS : la barre commune (LIGATURES, liga)
    # Une ligature se dessine comme une lettre, avec les pièces des lettres (t_fut, f_fut), sans code Unicode.
    # LE PAS D'UN JOINT N'EST PAS CELUI DE LA PAIRE. Côte à côte, deux t se tiennent à distance par leurs barres : chacune
    # garde sa boîte de contact devant l'autre. Une fois les barres réunies, cette distance n'a plus de raison : le
    # second fût se place là où se placerait un fût NU après la première lettre (un ı après un t, un l après un f), sans
    # jamais passer sous la boîte de contact des parts restées libres (le pied du t, le crochet du f, le point du i).
    # Relevé aux cinq graisses (crénage compris), puis écrit en droite passant par le maigre et le gras : jamais plus
    # serré que la règle aux extrêmes, 10 à 16 u plus lâche au milieu. Gain sur le pas de la paire : tt 39 à 15 u,
    # tf 31 à 5, ff 73 à 50, ft 86 à 90, fi 12 à 29.
    PAS = {'tt': 0.749*X+0.276*W,               # t → t : 392 u en maigre, 408 en gras (la paire : 431, 423)
           'tf': 0.750*X+0.400*W,               # t → f : 401, 424 (le pied du t reste à un quart de fût du fût du f)
           'ff': 0.513*X+0.776*W,               # f → f : 306, 351 (la paire : 379, 401)
           'ft': 0.546*X+0.310*W,               # f → t : 293, 311 : le crochet du f passe au-dessus du t
           'fi': 0.80*X}                        # f → i : 400, là où le fût du i se place déjà après un f
    FUT = {'t': t_fut, 'f': f_fut}; BOUT = {'t': xbt, 'f': xbf}

    def axe_de(g, n0):
        """Axe de la barre qu'on vient de tracer (segments g.skel[n0:]) : la fonction x -> y, lue sur le tracé."""
        a, b = g.skel[n0][1], g.skel[-1][-1]
        return lambda x: a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0])

    def barre_commune(g):
        """Dessine la ligature g, dont le nom dit les lettres (« t_t », « f_f_i »...) : les fûts de ses lettres, au pas
        de la police, et UNE barre, d'un seul geste, du bout gauche de la première lettre (0) au bout droit de la dernière.
        Entre deux lettres à barre, elle passe à la hauteur nominale au MILIEU des deux fûts : 22 u plus bas que
        d'habitude sur la première lettre, 22 u plus haut sur la seconde (un demi-pas × tan 6°). À trois lettres, ce
        sont les deux DERNIÈRES qui la reçoivent ainsi ; la première la reçoit encore un pas plus bas. La barre finit
        donc toujours à la même hauteur : plus haut, son bout sortirait de la hauteur d'x en maigre, et l'approche ne
        le verrait plus (la lettre suivante viendrait 90 u trop près).
        Devant un i, elle se prolonge sur son axe et finit cachée dans le fût du i, qui garde sa hauteur, sa tête et
        son point : le i reste une barre verticale."""
        L = g.name.split('_'); pos = [0.0]
        for a, b in zip(L, L[1:]): pos.append(pos[-1]+PAS[a+b])
        for c, xo in zip(L, pos):
            if c != 'i': FUT[c](g, xo)
        if L[-1] == 'i':
            # la barre entre de 0,2 fût dans le fût du i, et son coin haut reste juste sous la tête en biais du i
            x1 = pos[-1]+0.20*W; ytop = X-0.20*W*math.tan(math.radians(-HEAD))-0.02*W
        else: x1 = pos[-1]+BOUT[L[-1]]; ytop = Yb+0.5*(x1-(pos[-2]+BOUT[L[-2]]))*r
        if L[-1] == 'i':
            # Le i reste un i : un fût entier, avec sa tête en biais à la hauteur d'x, et son point. La barre du f vient
            # mourir DANS le flanc gauche de ce fût (bout caché), juste sous la tête : elle ne le coiffe pas et ne le
            # dépasse pas. Elle passe pour cela 16 à 21 u plus bas que la barre d'un f seul, dont le bout monte
            # au-dessus de la hauteur d'x. (Premier dessin : la barre passait par-dessus le fût, raccourci, et le
            # dépassait à droite ; le i se lisait comme un T.)
            heng_t(g, 0.0, x1, ytop, hide='1'); shu(g, pos[-1]+xs0, X, 0); point(g, pos[-1], CAP-PH())
        else:
            heng_t(g, 0.0, x1, ytop)
        return g

    g = G('t_t', None); barre_commune(g)
    g = G('f_f', None); barre_commune(g)
    g = G('f_t', None); barre_commune(g)
    g = G('t_f', None); barre_commune(g)
    g = G('f_i', None); barre_commune(g)
    g = G('f_f_i', None); barre_commune(g)
    # Les suites de trois (ttt, fft, fff… : « Schifffahrt », « Betttuch ») ne sont pas livrées : la barre y part bas sur
    # la première lettre et peut se lire comme une rature. Pour les ajouter : une entrée dans LIGATURES et une ligne
    # « g = G('f_f_t', None); barre_commune(g) » par suite.

    # ======================================================================== BOUT TAILLÉ : r devant une ronde (CONTEXTUELLES, calt)
    # r.rond remplace r DEVANT une ronde (RONDES, en tête de fichier). Il est dessiné en regardant la ronde qui suit :
    # le contour extérieur de la panse de a d g q (o et œ ont ce flanc à 2 u près ; c et e, dont l'épaule fuit, gardent
    # 5 à 11 u de blanc en plus), LU sur le tracé du d (st_d) et posé là où le crénage place la ronde, bord gauche à
    # l'abscisse D_r. Le bras garde son geste : un arc parti de son sommet, prolongé jusqu'à un canal constant devant
    # la ronde, où il finit d'équerre, donc parallèle à la panse. La ronde ne bouge pas : r.rond garde la place de r.
    _, sg_d = st_d.contours[0]                                   # contour extérieur, depuis le flanc droit, sens anti-horaire
    Q_haut = (sg_d[0][-1], sg_d[1][1], sg_d[1][2], sg_d[1][3])   # le quart qui va du sommet au flanc gauche : l'épaule

    def le_long_de(quart, D, d, u):
        """Le point situé à la distance d du contour de la ronde (bord gauche en D), au paramètre u du quart, et la
        direction du contour en ce point : un bout posé là et coupé dans cette direction est parallèle à la panse."""
        q = bez(quart, u); t = unit(dbez(quart, u))
        return (q[0]+D+d*t[1], q[1]-d*t[0]), t                    # contour anti-horaire : l'extérieur est à sa droite

    def cherche(f):
        """Le u de [0, 1] où f change de signe (dichotomie : le même point exact à toutes les graisses)."""
        a, b = 0.0, 1.0; haut = f(a) > 0
        for _ in range(48):
            m = 0.5*(a+b)
            if (f(m) > 0) == haut: a = m
            else: b = m
        return 0.5*(a+b)

    # Où le crénage pose la ronde après un r (bord gauche de sa panse, dans les cotes du r) : relevé sur la police aux
    # cinq graisses (python3 paire.py encre.json "r a" "r o" "r e"), puis écrit en formule linéaire — à 7 u près devant
    # a d g q, le crénage avançant par pas de 5 u. À RELEVER DE NOUVEAU si l'approche ou le crénage du style changent
    # (spacing, sb_*, kern_*) : r.rond garde la chasse ET le crénage de r devant les rondes (g.chasse_de), la ronde est
    # donc là où elle serait après un r, et c'est ce dessin qui fixe le blanc. Trop court, le contrôle CONTACT le dit.
    D_r = 381.4-0.730*W
    # Le canal entre le bout et la ronde. C'est la boîte de contact du crénage (guide 07) : la fin du bras, parallèle à
    # la panse, est un petit flanc ; elle reste à un demi-fût — avec une part fixe, car en maigre un blanc plus fin que
    # 30 u ne se lit plus et le bout paraît soudé à la ronde. Mesuré (paire.py) : 42 à 62 u devant a d g o q œ.
    d_face = 24.0+0.28*W

    def fin_taillee(t):
        """La fin du bras du r devant une ronde, pour un bras de sommet t : sur la parallèle à la panse (à d_face), le
        point où l'arc parti de t arrive EN TRAVERS d'elle. Sa fin ordinaire, d'équerre, est alors parallèle à la ronde.
        (Une coupe posée sur un bras court et gras mangerait la courbe : guide 10.)"""
        def travers(u_):                                          # 0 quand la fin de l'arc est perpendiculaire à la panse
            E, tg = le_long_de(Q_haut, D_r, d_face, u_); a2 = 2.0*math.atan2(E[1]-t[1], E[0]-t[0])
            return math.cos(a2)*tg[0]+math.sin(a2)*tg[1]
        return le_long_de(Q_haut, D_r, d_face, cherche(travers))[0]

    g = G('r.rond', None); shu(g, xs0, X, 0); r_bras(g, fin_taillee); g.chasse_de = 'r'

    g = G('.notdef', None, 'uc'); g.poly([(0, 0), (420, 0), (420, CAP), (0, CAP)])
    return C.glyphs
