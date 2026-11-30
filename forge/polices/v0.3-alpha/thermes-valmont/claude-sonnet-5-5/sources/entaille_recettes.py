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
from pen import unit, sub, add, mul, left, bez, dbez, KC, dist, line_x
from glyphs import COMPOSITES  # noqa
import variantes
import signes

# Variantes de lettres : {lettre: {nom: description}}. La PREMIÈRE entrée est la forme par défaut de ces recettes ;
# le style en choisit une autre avec "variantes": {"a": "deux-etages"} (python3 aide.py variantes <style>.json).
VARIANTES = {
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
    'R': {'jambe-droite': "une jambe pleine, droite, de la barre au pied", 'jambe-courbe': "la jambe sort de la barre en léger, tourne et descend droit, en plein"},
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
LIGATURES = []                                  # Entaille : pas de ligatures (le t et le f gardent leurs barres, la charte les tient)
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


FONCTIONS = {"onum": [(c, c+".onum") for c in ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")]}


def CONTEXTUELLES(P):
    """Les variantes contextuelles POUR CE STYLE (build.py accepte une liste ou, comme ici, une fonction du style) :
    [(lettre, "lettres devant lesquelles elle change", variante)]. La liste dépend des variantes de lettres choisies."""
    var = variantes.acces(P, VARIANTES, __name__)
    rondes = [n for n in RONDES.split() if n not in SANS_PANSE or var(n) not in SANS_PANSE[n]]
    return []                                                 # pas de bout taillé : le r est celui de la charte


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
    XSB = 0.5*W*0.18
    C.sb = dict(lc_S=70-0.42*dw+XSB+10, lc_R=40-0.25*dw+XSB+10, uc_S=82-0.42*dw+XSB+36, uc_R=48-0.25*dw+XSB+36)
    C.H = C.HC = P.get('thin_k', 0.46)*W   # délié des panses (contrôle CONTRASTE)
    thin = P.get('thin_k', 0.46)*W      # graisse du haut et du bas des courbes (faible contraste : pierre)
    LEG = P.get('leg_ratio', 0.92)*W    # graisse d'une montée « / » : presque celle du fût (contraste faible)
    TERM = P.get('term', 0.76)          # graisse d'une fin de courbe ouverte (évasée : > fût)
    HEAD = -P.get('head', 22.0)         # biais de la tête d'un fût
    TL = math.tan(math.radians(-HEAD))
    ar = math.degrees(math.atan(r))     # pente des horizontales, en degrés

    g_cut = lambda p, a: (C.tf(p), (math.cos(math.radians(a)), math.sin(math.radians(a))))
    plat = lambda y: g_cut((0.0, y), 0.0)+('plat',)          # coupe à plat sur un repère (un bout LIBRE)
    le_long = lambda p, d: (C.tf(p), unit(d), 'joint')        # coupe le long de l'axe d'un autre trait (jonction à fleur)

    # ------------------------------------------------------------------ les traits de base : tous de graisse constante
    def droit(g, p0, p1, w_, c0=None, c1=None, hide=''):
        return g.geste(p0, p1, (w_, w_, w_), c0, c1, hide=hide)

    # ------------------------------------------------------------------ LE CISEAU : un trait plus fin au milieu, évasé aux bouts
    # Un fût, une barre, une diagonale = UNE forme fermée (g.forme) : deux flancs qui s'ouvrent vers chaque bout, un bout coupé
    # net et légèrement CONCAVE. Aucun empattement : c'est le trait lui-même qui s'ouvre. Mêmes points à toutes les graisses
    # (tout est une part du fût W). EV = évasement (part du fût), LF = longueur de l'évasement, CD = creux de la coupe.
    PT = P.get('pointe', 0.5)                                  # demi-largeur du plat d'une pointe, en parts du fût
    EVA = P.get('evase', 0.18); EV = EVA*((1.0-P.get('evase_abs', 0.6))+P.get('evase_abs', 0.6)*78.0/W); LFR = P.get('evase_long', 0.30); CDK = P.get('concave', 0.10)
    CONG = P.get('evase_forme', 'courbe')                       # 'courbe' : flancs raccordés par un congé ; 'droit' : pans droits
    PRO = P.get('hbar', 0.84)                                   # fût des horizontales, part du fût

    def ciseau(g, p0, p1, k=1.0, f0=True, f1=True, cut0='perp', cut1='perp', ev=None, cd=None, lf=None, flat=0):
        ev = EV if ev is None else ev; cds = (CDK if f0 else 0.0, CDK if f1 else 0.0) if cd is None else (cd if isinstance(cd, tuple) else (cd, cd)); lf = LFR if lf is None else lf
        wm = W*k; hm = wm/2; we = hm*(1+ev)
        u = unit(sub(p1, p0)); n = left(u); L = dist(p0, p1)
        Pt = lambda s_, h_: g.f(add(add(p0, mul(u, s_)), mul(n, h_))) if False else add(add(p0, mul(u, s_)), mul(n, h_))
        h0 = we if f0 else hm; h1 = we if f1 else hm
        def so(cut, h_):                                          # décalage d'un coin selon la coupe : 'h', 'v', ('d', dx, dy)
            if cut == 'perp': return 0.0
            if cut == 'h': return -h_*n[1]/u[1]
            if cut == 'v': return -h_*n[0]/u[0]
            w_ = (cut[1], cut[2]); den = u[0]*w_[1]-u[1]*w_[0]
            return -h_*(n[0]*w_[1]-n[1]*w_[0])/den
        def edge(sg):                                             # bord de signe sg (-1 droit, +1 gauche), de p0 vers p1
            hm_ = hm
            if flat:                                              # un bord à plat (posé sur la ligne ou sous la tête) : l'autre bord s'évase
                if sg == flat:
                    hh = we
                    return (so(cut0, sg*hh), sg*hh), (L+so(cut1, sg*hh), sg*hh), [('l', (L+so(cut1, sg*hh), sg*hh))]
                hm_ = wm-we
            a = (so(cut0, sg*h0), sg*h0); b = (L+so(cut1, sg*h1), sg*h1); segs = []
            Lf0 = min(lf*L, 260.0); Lf1 = min(lf*L, 260.0)
            cur = []
            if f0:
                q = (a[0]+Lf0, sg*hm_)
                cur.append(('c', (a[0]+0.20*Lf0, sg*(h0-0.65*(h0-hm_))), (q[0]-0.45*Lf0, sg*hm_), q) if CONG == 'courbe' else ('l', q))
            if f1:
                q = (b[0]-Lf1, sg*hm_)
                cur.append(('l', q)); cur.append(('c', (q[0]+0.45*Lf1, sg*hm_), (b[0]-0.20*Lf1, sg*(h1-0.65*(h1-hm_))), b) if CONG == 'courbe' else ('l', b))
            else: cur.append(('l', b))
            return a, b, cur
        aR, bR, eR = edge(-1); aL, bL, eL = edge(+1)
        W_ = lambda q: g.f(q) if False else q
        def cut(pa, pb, end):                                      # la coupe d'un bout, de pa à pb : concave
            cutk = cut1 if end else cut0; cd = cds[1 if end else 0]*W
            if cd <= 0 or not isinstance(cutk, str): return [('l', pb)]
            into = mul(u, -1.0 if end else 1.0)
            if cutk == 'h':
                vy = -1.0 if into[1] < 0 else 1.0; into = (0.0, vy)
            elif cutk == 'v':
                vx = -1.0 if into[0] < 0 else 1.0; into = (vx, 0.0)
            a_ = 4.0/3.0*cd
            d = mul(into, a_); v = sub(pb, pa)
            return [('c', add(add(pa, mul(v, 1/3)), d), add(add(pa, mul(v, 2/3)), d), pb)]
        # chaque point (s,h) est mis en place dans le repère de la lettre
        T = lambda q: add(add(p0, mul(u, q[0])), mul(n, q[1]))
        def tr(seg): return (seg[0],)+tuple(T(p) for p in seg[1:])
        # anti-horaire : bord droit vers l'avant, coupe du bout 1, bord gauche en arrière, coupe du bout 0
        start = T(aR)
        segs = [tr(s_) for s_ in eR]
        # coupe du bout 1 (de bR à bL) en repère monde
        c1_ = cut(T(bR), T(bL), True); segs += c1_
        # bord gauche à rebours
        ptsL = [aL]
        for s_ in eL: ptsL.append(s_[-1])
        for i in range(len(eL)-1, -1, -1):
            s_ = eL[i]; prev = ptsL[i]
            if s_[0] == 'l': segs.append(('l', T(prev)))
            else: segs.append(('c', T(s_[2]), T(s_[1]), T(prev)))
        segs += cut(T(aL), T(aR), False)
        g.skel.append(('L', g.f(p0), g.f(p1)))
        return g.forme(start, segs)

    def shu(g, x, ytop, ybot, k=1.0, head=True, hide=''):
        """Fût d'axe x de ybot à ytop : plus fin au milieu, évasé aux deux bouts, bouts coupés net et concaves."""
        return ciseau(g, (x, ytop), (x, ybot), k, bool(head), True, cd=(CDK if head else 0.0, CDK))

    def heng(g, x0, x1, y, k=1.0, c0=True, c1=True, flat=False, hide=''):
        return ciseau(g, (x0, y), (x1, y), PRO*k, bool(c0), bool(c1))

    def heng_t(g, x0, x1, ytop, k=1.0, c0=True, c1=True, hide=''):
        return ciseau(g, (x0, ytop-0.5*PRO*k*W*(1+EV)), (x1, ytop-0.5*PRO*k*W*(1+EV)), PRO*k, bool(c0), bool(c1))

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

    def jambe(g, pj, c0, foot, k=1.0):
        """Jambe libre (k, K, R) de pj au pied `foot` : pleine, elle se couche vers son pied et s'y appuie."""
        return gras(g, pj, foot, k, c0=c0, c1=plat(foot[1]), vers=(pj[0], foot[1]), libre='1')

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


    # ------------------------------------------------------------------ queues évasées, jonctions : les outils du ciseau
    LT = 0.42*W+16.0                                          # longueur d'une queue évasée (fin d'une courbe ouverte)
    FINW = 0.86*W                                             # graisse d'une courbe là où commence sa queue

    def trapeze(g, p0, p1, wa, wb, cd=None):
        """Queue droite de p0 (largeur wa) à p1 (largeur wb), à PANS DROITS, bout p1 coupé net, creux léger. Le début est
        recouvert de 2 u par le trait qui la porte."""
        u = unit(sub(p1, p0)); n = left(u); cd = CDK*W if cd is None else cd*W
        a_ = sub(p0, mul(u, 2.0))
        R0, R1 = sub(a_, mul(n, wa/2)), sub(p1, mul(n, wb/2)); L1, L0 = add(p1, mul(n, wb/2)), add(a_, mul(n, wa/2))
        d = mul(u, -4.0/3.0*cd); v = sub(L1, R1)
        g.forme(R0, [('l', R1), ('c', add(add(R1, mul(v, 1/3)), d), add(add(R1, mul(v, 2/3)), d), L1), ('l', L0), ('l', R0)])
        g.skel.append(('L', g.f(p0), g.f(p1)))

    def flowd(g, nodes, c1=None, c0=None, lie='', fin0=True, fin1=False, hide='', **kw):
        """g.flow dont les bouts libres (fin0 : le début, fin1 : la fin) finissent par une queue droite évasée, coupée net."""
        nodes = [list(x) for x in nodes]; tails = []; ee = 1.0+EV
        if fin0:
            p0, d0 = nodes[0][0], unit(nodes[0][1]); q = add(p0, mul(d0, LT)); nodes[0][0] = q; nodes[0][2] = FINW
            tails.append((q, p0, FINW, FINW*ee))
        if fin1:
            p1, d1 = nodes[-1][0], unit(nodes[-1][1]); q = sub(p1, mul(d1, LT)); nodes[-1][0] = q; nodes[-1][2] = FINW
            tails.append((q, p1, FINW, FINW*ee))
        st = g.flow([tuple(x) for x in nodes], c0=c0, c1=c1, lie=lie, hide=hide, **kw)
        for q, p, wa, wb in tails: trapeze(g, q, p, wa, wb)
        return st

    def jonc(g, a, b, k, f0, f1, c0=None, c1=None, cut0=None, cut1=None):
        """Une diagonale. Bout libre (f) : coupé à l'HORIZONTALE, évasé. Bout joint : jamais évasé, sans creux ; coupé le long de
        l'axe du trait qu'il rejoint (c0, c1 : 'joint'), sinon VERTICALEMENT sur l'axe du fût qu'il rejoint (rien ne dépasse du
        fût) ; cut0 / cut1 imposent la coupe ('h', 'v' ou ('d', dx, dy))."""
        hz = abs(b[1]-a[1]) > 1e-6
        def kind(f, c, cut):
            if cut is not None: return cut
            if not hz: return 'perp' if (c is None or f) else ('d', c[1][0], c[1][1])
            if f: return 'h'
            return ('d', c[1][0], c[1][1]) if c is not None else 'v'
        return ciseau(g, a, b, k, f0, f1, kind(f0, c0, cut0), kind(f1, c1, cut1), cd=(CDK if f0 else 0.0, CDK if f1 else 0.0))

    libre_ = lambda c: c is not None and len(c) > 2 and c[2] == 'plat'    # une coupe à plat = un bout libre

    def gras(g, p0, p1, k=1.0, c0=None, c1=None, vers=None, libre='', hide=''):
        return jonc(g, p0, p1, k, libre_(c0), libre_(c1), c0 if not libre_(c0) else None, c1 if not libre_(c1) else None)

    def leger(g, p0, p1, k=1.0, c0=None, c1=None, vers=None, libre='', hide=''):
        return jonc(g, p0, p1, LEG*k/W, libre_(c0), libre_(c1), c0 if not libre_(c0) else None, c1 if not libre_(c1) else None)

    def monte(g, x_top, top, p_bot, c1=None, vers=None, libre='0', k=1.0):
        return jonc(g, (x_top, top), p_bot, LEG*k/W, True, libre_(c1), None, c1 if not libre_(c1) else None)

    def jambe(g, pj, c0, foot, k=1.0):
        return jonc(g, pj, foot, k, False, True, c0 if c0 is not None and len(c0) > 2 else None, None)

    def plug(g, x0, x1, y0, y1):
        """Pièce de jonction : un rectangle qui recouvre la couture entre deux bras qui se rencontrent en un plat."""
        return g.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

    def apex_plug(g, pl, La, pr, Ra, k_l, k_r, up):
        """La pièce qui recouvre la couture de deux bras qui finissent côte à côte sur un plat (La, Ra : leurs bouts)."""
        ul, ur = unit(sub(La, pl)), unit(sub(Ra, pr)); nl, nr = left(ul), left(ur)
        sl = 1.0 if nl[0] > 0 else -1.0; sr = 1.0 if nr[0] < 0 else -1.0                    # côté intérieur de chaque bras
        v = line_x(add(La, mul(nl, sl*0.5*W*k_l)), ul, add(Ra, mul(nr, sr*0.5*W*k_r)), ur)
        xa = 0.5*(La[0]+Ra[0]); ya = La[1]; yv = v[1] if v else ya+(-0.3*H if up else 0.3*H)
        xv = min(max(v[0], xa-0.2*W), xa+0.2*W) if v else xa
        if not up: g.poly([(xa-0.35*W, ya), (xa+0.35*W, ya), (xv, max(ya+4.0, min(yv, ya+0.45*H)))])     # un triangle : le creux garde sa pointe
        else: g.poly([(xv, min(ya-4.0, max(yv, ya-0.45*H))), (xa+0.35*W, ya), (xa-0.35*W, ya)])

    def pointe(g, pl, pr, apex, k_l=1.0, k_r=1.0, up=False, f_l=True, f_r=True, cut_l=None, cut_r=None):
        """Deux bras qui se fondent en UN plat : V (apex en bas) ou A (apex en haut, up=True). pl, pr : les bouts libres
        (gauche, droite) ; apex = (x, y) : le centre du plat. Chaque bras finit sur le plat, coupé à l'horizontale, sans
        creux ; une pièce de jonction recouvre la couture ; les bouts libres s'évasent comme des fûts."""
        xa, ya = apex; hw = PT*W
        La, Ra = (xa-hw, ya), (xa+hw, ya)
        jonc(g, pl, La, k_l, f_l, False, cut0=cut_l or 'h', cut1='h'); jonc(g, pr, Ra, k_r, f_r, False, cut0=cut_r or 'h', cut1='h')
        apex_plug(g, pl, La, pr, Ra, k_l, k_r, up)

    at_y = lambda a, b, y: (a[0]+(y-a[1])/(b[1]-a[1])*(b[0]-a[0]), y)     # point de la droite a-b à la hauteur y

    # ------------------------------------------------------------------ le point : un carré un peu penché
    SV = 1.0                                                  # le point est un carré droit de la largeur du fût
    PH = lambda k=1.0: W*k*(SV+TL)                            # hauteur totale d'un point

    def point(g, x0, ylow, k=1.0):
        """Le point : un carré droit, de la largeur du fût (charte : rien de rond). x0 = bord gauche, ylow = bas."""
        s_ = W*k
        return g.poly([(x0, ylow), (x0+s_, ylow), (x0+s_, ylow+s_), (x0, ylow+s_)])

    # ------------------------------------------------------------------ crochets et courbes ouvertes
    FIN = 0.84                                                # graisse d'un crochet à plat, en parts du fût

    def crochet(g, xs, ytop, ybase, x_end, R_, hide=''):
        """Fût qui tourne puis file À PLAT (g, j, t, J) : la tête du fût est un fût ciselé, puis un quart de tour de rayon R_,
        puis une queue droite évasée, coupée net (même fin que toutes les courbes ouvertes). ybase = bas visible."""
        sg = 1.0 if x_end > xs else -1.0
        def trace(dy):
            yb = ybase+dy+0.5*FIN*W
            ciseau(g, (xs, ytop), (xs, yb+R_-4.0), 1.0, True, False, cd=(CDK, 0.0))
            return flowd(g, [((xs, yb+R_), (0, -1), W), ((xs+sg*R_, yb), (sg, 0), FIN*W, 0.42), ((x_end, yb), (sg, 0), FIN*W)],
                         fin0=False, fin1=True, lie='0')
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
        qui SUIT LA COURBE. arc0 : le premier nœud est lui aussi une fin de courbe (c, s). Chaque fin libre finit par une
        queue droite évasée à pans droits, coupée net (flowd)."""
        xb, sg = bot; pe, we = end
        def trace(dy):
            pb = (xb, 0.54*thin+dy); p1 = (pe[0], pe[1]+dy)
            return flowd(g, (depart(pts) if arc0 else list(pts))+[(pb, (sg, 0), 1.08*thin), (p1, sur_arc(pb, p1, (sg, 0)), we)],
                         lie=lie, fin0=arc0, fin1=True)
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
        """Arche : sort du fût (légère), culmine, puis redescend en fût ciselé (évasé au pied) jusqu'à la ligne."""
        yj = 0.50*top
        g.flow([((xl, y0), (0.50, 1.0), thin), ((xl+0.56*(xr-xl), top+ov-0.31*W), (1, 0.02), 0.62*W),
                ((xr, yj), (0, -1), W, 0.42)], lie='01')
        return ciseau(g, (xr, yj+3), (xr, 0.0), 1.0, f0=False)

    g = G('n', 0x6E); shu(g, xs0, X, 0); arche(g, xs0, Wn-xs0)
    g = G('h', 0x68); shu(g, xs0, ASC, 0); arche(g, xs0, Wn-xs0)
    Wm = 2*Wn-W-26
    g = G('m', 0x6D); shu(g, xs0, X, 0); xm = Wn-xs0-13; arche(g, xs0, xm); arche(g, xm, Wm-xs0)
    g = G('u', 0x75); xr = Wn-xs0; g.ax = Wn/2
    ciseau(g, (xs0, X), (xs0, 0.42*X-4.0), 1.0, True, False, cd=(CDK, 0.0))
    g.flow([((xs0, 0.42*X), (0, -1), W), ((xs0+0.44*(xr-xs0), 0.37*W-ov), (1, -0.02), 0.74*W),
            ((xr, 0.44*X), (0.50, 1.0), thin)], lie='01')
    shu(g, xr, X, 0)
    Wr = 330

    def r_bras(g, fin=None):
        """Le bras du r : il sort du fût (léger), culmine, et finit sur l'arc parti de son sommet par une queue droite évasée."""
        def trace(dy):
            t = (xs0+0.48*(Wr-xs0), X+ov-0.31*W+dy)
            e = (Wr-0.02*W, X-0.46*W+dy) if fin is None else fin(t)
            a2 = 2.0*math.atan2(e[1]-t[1], e[0]-t[0])
            return flowd(g, [((xs0, 0.56*X), (0.50, 1.0), thin), (t, (1, 0.0), 0.62*W), (e, (math.cos(a2), math.sin(a2)), FINW)],
                         lie='0', fin0=False, fin1=True)
        return g.cale(trace, X+ov, 'max')

    g = G('r', 0x72); shu(g, xs0, X, 0); r_bras(g)
    g = G('i', 0x69); shu(g, xs0, X, 0); point(g, 0, CAP-PH()); g.ax = xs0   # sommet du point sur la hauteur de capitale
    g = G('dotlessi', 0x131); shu(g, xs0, X, 0)
    # --- l : deux formes — "variantes": {"l": "pied"}.
    if var('l') == 'pied':
        g = G('l', 0x6C); crochet(g, xs0, ASC, 0.0, xs0+0.40*X, 0.24*X)      # le pied du t (même rayon), un peu plus court
    else:
        g = G('l', 0x6C); shu(g, xs0, ASC, 0)
    g = G('j', 0x6A, lref=0.0); crochet(g, xs0, X, DSC, xs0-0.44*X, 0.24*X); point(g, 0, CAP-PH())
    # --- a : deux formes, choisies par le style — "variantes": {"a": "deux-etages"} (voir VARIANTES en tête de fichier).
    if var('a') == 'deux-etages':
        # deux étages : UN geste pour la tête et le fût — il part d'une fin de courbe (comme c, s, 6), passe l'épaule
        # du n et redescend en fût plein jusqu'à la ligne, coupé net ; puis la panse de a d b p q, en plus petit.
        Wa2 = 438; xr2 = Wa2-xs0; xt2 = 0.14*Wa2+0.2*W        # un peu plus étroit que a d b p q ; la tête rentre de 14 %
        g = G('a', 0x61); g.ax = 0.52*Wa2
        flowd(g, depart([((xt2, 0.72*X), (0.5, 1.0), TERM*W), ((xt2+0.50*(xr2-xt2), X+ov-0.31*W), (1, 0.0), 0.62*W),
                       ((xr2, 0.46*X), (0, -1), W, 0.42)]), lie='1')
        ciseau(g, (xr2, 0.46*X+4.0), (xr2, 0.0), 1.0, False, True)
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
    ouvert(g, [((0.90*Wc, 0.70*X), (-0.30, 1.0), TERM*W), ((0.53*Wc, X+ov-0.5*thin), (-1, 0), thin), ((xs0, 0.50*X), (0, -1), W)],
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
    ouvert(g, [((0.88*Ws, 0.75*X), (-0.28, 1.0), TERM*W), ((0.50*Ws, X+ov-0.5*thin), (-1, 0), thin),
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
        return crochet(g, xo+xt, y_t, 0.0, xo+xt+0.46*X, 0.24*X)

    def f_fut(g, xo=0.0):
        """Le fût du f : même crochet que j, g, t — mais en haut, queue évasée. xo : décalage de la lettre."""
        xe = xo+xf+0.42*X; ym = 0.46*X
        def trace(dy):
            yt = ASC-0.5*FIN*W+dy
            flowd(g, [((xe, yt), (-1, 0), FINW), ((xo+xf+Rf, yt), (-1, 0), FIN*W, 0.42), ((xo+xf, yt-Rf), (0, -1), W, 0.42),
                      ((xo+xf, ym), (0, -1), W)], fin0=True, fin1=False, lie='1')
            return ciseau(g, (xo+xf, ym+4.0), (xo+xf, 0.0), 1.0, False, True)
        return g.cale(trace, ASC, 'max')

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
        """V : deux bras qui se fondent en UN plat sur la ligne ; les bouts libres s'évasent comme des fûts."""
        pointe(g, (x_top, top), (x_top2, top), (x_v, 0.0))

    Wv = 470
    g = G('v', 0x76, sb=(0.45, 0.45)); vee(g, 0.10*Wv, 0.48*Wv, 0.93*Wv, X)
    Ww = 720

    def double_v(g, Wd, top, xs):
        """w, W : deux V qui partagent le plat du sommet du milieu (une seule forme à chaque pointe)."""
        pv1, pv2 = (xs[1]*Wd, 0.0), (xs[3]*Wd, 0.0); xm = xs[2]*Wd; hw = PT*W
        pointe(g, (xs[0]*Wd, top), (xm-hw, top), pv1, f_l=True, f_r=False)
        pointe(g, (xm+hw, top), (xs[4]*Wd, top), pv2, f_l=False, f_r=True)
        # sommet du milieu : les deux bras intérieurs finissent côte à côte sur le plat du haut
        ul = unit(sub((xm-hw, top), (pv1[0]+hw, 0.0))); ur = unit(sub((xm+hw, top), (pv2[0]-hw, 0.0)))
        nl, nr = left(ul), left(ur)
        sl = 1.0 if nl[0] < 0 else -1.0; sr = 1.0 if nr[0] > 0 else -1.0
        v = line_x(add((xm-hw, top), mul(nl, sl*0.5*W)), ul, add((xm+hw, top), mul(nr, sr*0.5*W)), ur)
        xv_ = min(max(v[0], xm-0.2*W), xm+0.2*W) if v else xm; yv_ = min(top-4.0, max(v[1] if v else top-0.3*top, top-0.45*top))
        g.poly([(xv_, yv_), (xm+0.35*W, top), (xm-0.35*W, top)])

    g = G('w', 0x77, sb=(0.45, 0.45)); double_v(g, Ww, X, (0.07, 0.275, 0.525, 0.73, 0.955))

    def croix(g, Wd, top):
        jonc(g, (0.10*Wd, top), (0.90*Wd, 0.0), 1.0, True, True)
        jonc(g, (0.90*Wd, top), (0.10*Wd, 0.0), 1.0, True, True)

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

    def bar_top(g, x0, x1, ytop, k=1.0, f0=True, f1=True):
        """Barre dont le bord HAUT est droit, posé sur ytop (la ligne de tête) : l'évasement ne va que vers le bas."""
        y_ = ytop-0.5*PRO*k*W*(1+EV); return ciseau(g, (x0, y_), (x1, y_), PRO*k, f0, f1, flat=+1)

    def bar_bot(g, x0, x1, ybot, k=1.0, f0=True, f1=True):
        """Barre dont le bord BAS est droit, posé sur ybot (la ligne de base) : l'évasement ne va que vers le haut."""
        y_ = ybot+0.5*PRO*k*W*(1+EV); return ciseau(g, (x0, y_), (x1, y_), PRO*k, f0, f1, flat=-1)

    def zed(g, Wd, top, x0, x1, xd):
        """z, Z : une barre en haut, une barre en bas (bords extérieurs droits), reliées par une diagonale dont les deux bouts
        sont cachés dans les barres."""
        bar_top(g, x0*Wd, x1*Wd, top); xb = (x0-0.01)*Wd; dep = (x1-xd)*Wd
        bar_bot(g, xb, Wd, 0.0)
        yt = top-0.5*PRO*W*(1+EV)*0.8; yb_ = 0.5*PRO*W*(1+EV)*0.8
        jonc(g, (xd*Wd, yt), (xb+dep, yb_), LEG/W, False, False, cut0='h', cut1='h')

    Wz = 430
    g = G('z', 0x7A, sb=(0.6, 0.6)); zed(g, Wz, X, 0.06, 0.94, 0.80)
    g = G('oe', 0x153); bowl(g, 0, Wo, -ov, X+ov); xo = Wo-0.90*W
    heng(g, xo+0.5*W, xo+xb1, ybar, kb, c0=False, c1=False); e_bowl(g, xo)

    # --- ß : un fût ciselé, une panse haute qui revient au milieu, une panse basse ouverte à queue évasée (comme le 3)
    Wss = 500
    g = G('germandbls', 0xDF); ymid = 0.56*ASC
    ciseau(g, (xs0, ASC), (xs0, 0.0), 1.0, True, True)
    g.flow([((xs0, 0.70*ASC), (0.40, 1.0), thin), ((0.50*Wss, ASC+ov-0.31*W), (1, 0.0), 0.62*W),
            ((Wss-0.5*W-0.03*Wss, 0.80*ASC), (0, -1), 0.92*W), ((0.42*Wss, ymid), (-1, -0.04), 0.90*thin, 0.42)], lie='0')
    ouvert(g, [((0.42*Wss, ymid), (1, 0.04), 0.90*thin), ((Wss-0.5*W, 0.27*ASC), (0, -1), W, 0.42)],
           (0.46*Wss, -1), ((0.09*Wss, 0.20*X), 0.72*W), target=-ov)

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
    g.cale(lambda dy: flowd(g, depart([((0.90*Wg_c, 0.74*H), (-0.30, 1.0), TERM*W), ((0.54*Wg_c, H+ovc-0.5*thin), (-1, 0), thin),
                                     ((xs0, 0.50*H), (0, -1), W), ((0.55*Wg_c, 0.54*thin-ovc+dy), (1, 0), 1.08*thin),
                                     ((xg, ybg+0.5*Wh), (0, 1), 0.96*W, 0.45)]), c1=plat(ybg+0.5*Wh)), -ovc)
    heng(g, 0.57*Wg_c, xg, ybg, flat=True, c1=False)
    Wd_c = 620
    g = G('D', 0x44, 'uc'); ciseau(g, (xs0, H), (xs0, 0.0), 1.0, False, False, cd=(0.0, 0.0)); panse(g, xs0, H, 0, Wd_c, 0.36)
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
    g = G('B', 0x42, 'uc'); ciseau(g, (xs0, H), (xs0, 0.0), 1.0, False, False, cd=(0.0, 0.0))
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
    n1 = len(g.skel); gras(g, ra, rb, c0=plat(H), c1=plat(0.0), vers=ca, libre='1')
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
    g = G('Y', 0x59, 'uc', sb=(0.45, 0.45)); xc = 0.50*Wy_c; g.ax = xc; pm = (xc+0.12*W, 0.40*H)
    gras(g, (0.09*Wy_c, H), pm, c0=plat(H), vers=(xc, H), libre='0'); monte(g, 0.94*Wy_c, H, (xc-0.12*W, 0.42*H), None, (xc, H))
    shu(g, xc, 0.46*H, 0, head=False)
    Wz_c = 570
    g = G('Z', 0x5A, 'uc', sb=(0.6, 0.6)); zed(g, Wz_c, H, 0.05, 0.95, 0.82)
    Ws_c = 520
    g = G('S', 0x53, 'uc', sb=(0.7, 0.7))
    ouvert(g, [((0.88*Ws_c, 0.80*H), (-0.28, 1.0), 0.80*W), ((0.50*Ws_c, H+ovc-0.5*thin), (-1, 0), thin),
               ((0.085*Ws_c+0.2*W, 0.745*H), (0, -1), 0.80*W), ((0.50*Ws_c, 0.515*H), (1.0, -0.45), W),
               ((0.915*Ws_c-0.2*W, 0.255*H), (0, -1), 0.84*W)], (0.49*Ws_c, -1), ((0.12*Ws_c, 0.20*H), 0.80*W), target=-ovc, arc0=True)
    pass


    # ======================================================================== CAPITALES REPRISES (le ciseau)
    RP = P.get('romain', 0.0)                                  # 0 : capitales de même largeur ; 1 : proportions romaines
    wd = lambda uni, rom: uni+RP*(rom-uni)
    We_c = wd(420, 480); Wh_c = wd(560, 640); Wt_c = wd(520, 600)
    # Barres posées sur la ligne ou sous la tête : le bord extérieur reste à plat, la barre ne s'évase que vers l'intérieur.
    def barre_haut(g, x0, x1, f0=True): return bar_top(g, x0, x1, H, 1.0, f0)
    def barre_bas(g, x0, x1, f0=True): return bar_bot(g, x0, x1, 0.0, 1.0, f0)
    def barre_mi(g, x0, x1, y, k=1.0, f0=True, f1=True): return ciseau(g, (x0, y), (x1, y), PRO*k, f0, f1)

    g = G('L', 0x4C, 'uc'); ciseau(g, (xs0, H), (xs0, 0.0), 1.0, True, False, cd=(CDK, 0.0)); barre_bas(g, xs0, 0.98*We_c, False)
    g = G('E', 0x45, 'uc'); g.ax = 0.5*We_c; ciseau(g, (xs0, H), (xs0, 0.0), 1.0, False, False, cd=(0.0, 0.0))
    barre_haut(g, xs0, We_c, False); barre_mi(g, xs0, 0.80*We_c, 0.50*H, 0.9, False, True); barre_bas(g, xs0, 1.02*We_c, False)
    g = G('F', 0x46, 'uc'); ciseau(g, (xs0, H), (xs0, 0.0), 1.0, False, True, cd=(0.0, CDK))
    barre_haut(g, xs0, We_c, False); barre_mi(g, xs0, 0.80*We_c, 0.50*H, 0.9, False, True)
    g = G('T', 0x54, 'uc', sb=(0.5, 0.5)); barre_haut(g, 0, Wt_c); ciseau(g, (Wt_c/2, H-0.5*PRO*W*(1+EV)), (Wt_c/2, 0.0), 1.0, False, True)
    g = G('H', 0x48, 'uc'); shu(g, xs0, H, 0); shu(g, Wh_c-xs0, H, 0); barre_mi(g, xs0, Wh_c-xs0, 0.50*H, 1.0, False, False)
    Wo_c = wd(620, 760); g = G('O', 0x4F, 'uc'); bowl_c(g, 0, Wo_c)

    g = G('OE', 0x152, 'uc'); bowl_c(g, 0, Wo_c); xo = Wo_c-0.55*W
    ciseau(g, (xo+xs0, H), (xo+xs0, 0.0), 1.0, False, False, cd=(0.0, 0.0))
    barre_haut(g, xo+xs0, xo+We_c, False); barre_mi(g, xo+xs0, xo+0.80*We_c, 0.50*H, 0.9, False, True); barre_bas(g, xo+xs0, xo+1.02*We_c, False)

    # V, A, M, N, W : des pointes JOINTES en un plat moyen (jamais aiguës) ; M aux jambages écartés ; N d'un trait tenu aux deux bouts
    SP = P.get('ecart', 0.06)*H
    Wv_c = wd(600, 680); g = G('V', 0x56, 'uc', sb=(0.45, 0.45)); g.ax = Wv_c/2
    vee(g, 0.10*Wv_c, 0.5*Wv_c, 0.90*Wv_c, H)
    Wa_c = wd(620, 700); xa_ = Wa_c/2; g = G('A', 0x41, 'uc', sb=(0.45, 0.45)); g.ax = xa_
    pointe(g, (0.07*Wa_c, 0.0), (0.93*Wa_c, 0.0), (xa_, H), up=True)
    yb_a = 0.27*H; fxa = lambda xb, yy: xb+(xa_-PT*W*(1 if xb < xa_ else -1)-xb)*(yy/H)         # l'axe d'un bras à la hauteur yy
    barre_mi(g, fxa(0.07*Wa_c, yb_a), fxa(0.93*Wa_c, yb_a), yb_a, 0.85, False, False)
    def cv(a, b, k):                                          # demi-hauteur d'une coupe verticale d'une diagonale a -> b de fût k
        return 0.5*W*k*math.hypot(b[0]-a[0], b[1]-a[1])/abs(b[0]-a[0])
    hm_ = 0.5*W
    Wm_c = wd(770, 880); xm_ = Wm_c/2; g = G('M', 0x4D, 'uc'); g.ax = xm_
    ciseau(g, (xs0+SP, H), (xs0, 0.0), 1.0, False, True, 'h', 'h', cd=(0.0, CDK)); ciseau(g, (Wm_c-xs0-SP, H), (Wm_c-xs0, 0.0), 1.0, False, True, 'h', 'h', cd=(0.0, CDK))   # tête carrée : la diagonale et le fût font un seul sommet
    c1_ = cv((xs0+SP+hm_, H), (xm_, 0.0), 0.88)               # la diagonale sort du FLANC du fût, son bord haut à la hauteur des capitales
    ex_ = 0.0; nl_ = math.hypot(SP, H)                        # la coupe suit le flanc incliné du fût (aucun coin ne reste en l'air)
    pointe(g, (xs0+SP*(H-c1_)/H+hm_-2.0, H-c1_), (Wm_c-xs0-SP*(H-c1_)/H-hm_+2.0, H-c1_), (xm_, 0.0), 0.88, 0.88, f_l=False, f_r=False,
           cut_l=('d', -SP/nl_, -H/nl_), cut_r=('d', SP/nl_, -H/nl_))
    Wn_c = wd(600, 680); g = G('N', 0x4E, 'uc'); xr = Wn_c-xs0
    ciseau(g, (xs0, H), (xs0, 0.0), 1.0, False, True, cd=(0.0, CDK)); ciseau(g, (xr, H), (xr, 0.0), 1.0, True, False, cd=(CDK, 0.0))   # le fût qui porte la diagonale a un coin carré
    cn_ = cv((xs0+hm_+ex_, H), (xr-hm_-ex_, 0.0), 1.0)         # entre dans le flanc (et l'évasement) des fûts, bords haut et bas sur les lignes
    jonc(g, (xs0+hm_+ex_, H-cn_), (xr-hm_-ex_, cn_), 1.0, False, False, cut0='v', cut1='v')

    # ======================================================================== CHIFFRES
    def figures(SFX, ON):
        # ON : les chiffres elzéviriens (`onum`) : les mêmes dessins, à d'autres hauteurs (0 1 2 à la hauteur d'x, 3 4 5 7 9 qui
        # descendent, 6 8 qui montent) ; l'épaisseur des traits ne change pas, seules les cotes verticales sont écrasées.
        H = CAP; DY = 0.0; ovc = C.ovc; TGT = -ovc
        HD = {'zero': X, 'one': X, 'two': X, 'six': CAP, 'eight': CAP}

        def fig(name, uni, sb=('S', 'S')):
            nonlocal H, DY, ovc, TGT
            if not ON: H, DY, ovc, TGT = CAP, 0.0, C.ovc, -C.ovc; return G(name, uni, 'fig', sb)
            g = G(name+SFX, None, 'fig', sb)
            if name in HD:
                H, DY = HD[name], 0.0; ovc = C.ovc if name in ('six', 'eight') else ov; TGT = -ovc
            else:
                DY = DSC/2; H = X-DY; ovc = ov; TGT = DY; dy_ = DY
                g.pre = lambda p, dy_=dy_: (p[0], p[1]+dy_)
            return g
        Wf = 490
        # --- 0 : trois formes — "variantes": {"0": "barre"} ou "pointe". La panse ne change pas.
        g = fig('zero', 0x30); bowl(g, 0, Wf, -ovc, H+ovc, Kc)
        if var('0') == 'barre':
            # une montée légère « / », d'un point de l'AXE de la panse à son opposé, dans la diagonale de l'œil (bouts cachés)
            cy0_ = 0.5*((-ovc+0.54*thin)+(H+ovc-0.5*thin)); o0_ = (Wf/2, cy0_, (Wf-W)/2, (H+ovc-0.5*thin)-cy0_)
            q0_ = signes.sur_rayon(o0_, Kc, (o0_[2]-W/2, o0_[3]-0.5*thin))
            leger(g, q0_, (Wf-q0_[0], 2*cy0_-q0_[1]), hide='01')
        elif var('0') == 'pointe':
            point(g, Wf/2-W/2, 0.5*H-0.5*PH())
        g = fig('one', 0x31); x1 = 0.50*Wf
        shu(g, x1, H, 0, head=False); leger(g, (x1-0.36*Wf, 0.745*H), (x1-0.10*W, H-0.28*W), 0.86, c1=le_long((x1-0.10*W, H-0.28*W), (1, 0)))   # le petit trait d'attaque
        if var('1') == 'pied': heng(g, x1-0.30*Wf, x1+0.30*Wf, 0.5*Wh, flat=True)                       # "variantes": {"1": "pied"}
        g = fig('two', 0x32); yb2 = 0.5*PRO*1.12*W*(1+EV); x2 = 0.04*Wf; d2 = 0.11*Wf
        flowd(g, depart([((0.10*Wf, 0.72*H), (0.30, 1.0), 0.74*W), ((0.50*Wf, H+ovc-0.5*thin), (1, 0), thin),
                       ((0.50*Wf+0.7071*(0.47*Wf-0.50*W), 0.70*H+0.7071*(0.30*H+ovc-0.5*thin)), (0.47*Wf-0.50*W, -(0.30*H+ovc-0.5*thin)), 0.80*W),
                       ((Wf-0.50*W-0.03*Wf, 0.70*H), (-0.45, -1), 0.78*W, 0.34), ((x2+d2, yb2), (-0.86, -1.0), 0.66*W, 0.36)]), c1=le_long((x2+d2, yb2), (1, 0)))
        # La base du 2 est À PLAT sur la ligne (retour d'usage) : une barre qui PORTE le signe sur la ligne de base ne monte
        # pas, sinon il a l'air de basculer. Les barres qui montent de 6° sont celles qui ne portent rien (4, 7, E, T...).
        bar_bot(g, x2, 1.02*Wf, 0.0, 1.12)
        g = fig('three', 0x33); ym3 = 0.535*H
        flowd(g, depart([((0.11*Wf, 0.74*H), (0.30, 1.0), 0.72*W), ((0.47*Wf, H+ovc-0.5*thin), (1, 0), thin),
                       ((0.90*Wf-0.48*W, 0.77*H), (0, -1), 0.90*W), ((0.40*Wf, ym3), (-1, -0.04), 0.94*thin, 0.42)]))
        ouvert(g, [((0.40*Wf, ym3), (1, 0.04), 0.94*thin), ((Wf-0.50*W, 0.265*H), (0, -1), W, 0.42)],
               (0.46*Wf, -1), ((0.09*Wf, 0.225*H), 0.72*W), target=TGT)
        g = fig('four', 0x34); W4 = 530; x4 = 0.70*W4; y4 = 0.255*H; x4b = 0.03*W4; yl4 = y4-(x4-x4b)*r*0.5
        d4 = 0.11*W4; p1 = (x4b+d4, yl4+d4*r)
        if var('4') == 'ouvert':                                  # "variantes": {"4": "ouvert"} : le léger monte seul, le fût s'arrête plus bas
            shu(g, x4, y4+0.38*H, 0, head=False); heng(g, x4b, W4, yl4)
            leger(g, (x4-0.62*W-0.05*H, H), p1, c0=plat(H), c1=le_long(p1, (1, r)))
        else:
            shu(g, x4, H, 0, head=False); heng(g, x4b, W4, yl4)
            leger(g, (x4-0.20*W, H), p1, c0=plat(H), c1=le_long(p1, (1, r)))
        g = fig('five', 0x35); x5 = 0.20*Wf+0.5*W*0.5; ytb = 0.635*H
        bar_top(g, x5, 0.92*Wf, H, 1.0, False, True)
        ciseau(g, (x5, H-0.5*PRO*W*(1+EV)+2.0), (x5, 0.50*H), 0.80, False, True)
        y5 = 0.50*H+0.30*W; t5 = (0.54*Wf, ytb-0.5*thin)                         # la panse naît DANS le fût, sur sa pente
        ouvert(g, [((x5, y5), (t5[0]-x5, 2.0*(t5[1]-y5)), thin), (t5, (1, 0), thin), ((Wf-0.50*W, 0.31*H), (0, -1), W)],
               (0.47*Wf, -1), ((0.08*Wf, 0.22*H), 0.72*W), target=TGT)
        g = fig('six', 0x36); bowl(g, 0, Wf, -ovc, 0.63*H, Kc)
        g.cale(lambda dy: flowd(g, depart([((0.80*Wf, 0.83*H), (-0.72, 0.70), 0.70*W), ((0.47*Wf, H+ovc-0.5*thin+dy), (-1, 0), thin),
                                         ((xs0, 0.56*H), (0, -1), W, 0.46), ((xs0, 0.31*H), (0, -1), W)])), H+ovc, 'max')
        g = fig('nine', 0x39); bowl(g, 0, Wf, 0.37*H, H+ovc, Kc); x9 = Wf-0.5*W
        ouvert(g, [((x9, 0.70*H), (0, -1), W), ((x9, 0.46*H), (0, -1), W)], (0.49*Wf, -1), ((0.10*Wf, 0.255*H), 0.72*W), target=TGT)
        g = fig('seven', 0x37, sb=(0.6, 0.6)); y7 = lambda x_: H-0.4698*Wh-(0.98*Wf-x_)*r
        bar_top(g, 0.02*Wf, 0.98*Wf, H); p0 = (0.82*Wf, H-0.5*PRO*W*(1+EV)*0.8)
        gras(g, p0, (0.36*Wf, 0.0), 0.95, c0=le_long(p0, (1, r)), c1=plat(0.0), vers=(0.36*Wf, H), libre='1')   # jambe née à fleur de la barre
        if var('7') == 'barre':                                    # "variantes": {"7": "barre"} : une courte barre légère, qui monte
            x7 = 0.36*Wf+0.46*0.47*Wf; l7 = 0.21*Wf
            heng(g, x7-l7, x7+l7, 0.47*H-l7*r)
        g = fig('eight', 0x38); ym8 = 0.545*H
        bowl(g, 0.05*Wf, 0.95*Wf, ym8-0.5*thin, H+ovc, Kc, wl=0.90, wr=0.90); bowl(g, 0, Wf, -ovc, ym8+0.5*thin, Kc)


    figures('', False); figures('.onum', True)

    # ======================================================================== PONCTUATION
    pun = lambda name, uni, sb=(0.6, 0.6): G(name, uni, 'pun', sb)
    TAIL = 0.86                                                # longueur de la queue de la virgule, en parts du pinceau

    def virgule(g, x0, ytop, flip=False):
        """Virgule : le point carré, puis une queue droite, à pans droits, qui descend un peu vers la gauche et finit coupée net.
        flip : retournée d'un demi-tour (guillemets ouvrants)."""
        yb = ytop-PH()
        if flip:
            cy = ytop-(PH()+TAIL*W)/2; cx = x0+W/2; g.pre = lambda p: (2*cx-p[0], 2*cy-p[1])
        point(g, x0, yb)
        g.poly([(x0+0.10*W, yb+2.0), (x0+W-0.05*W, yb+2.0), (x0+0.62*W, yb-TAIL*W), (x0-0.10*W, yb-0.80*W)])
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
    flowd(g, depart([((0.08*Wq, 0.765*H), (0.30, 1.0), 0.74*W), ((0.50*Wq, H+ovc-0.5*thin), (1, 0), thin), (F, (0, -1), 0.94*W),
                   (M, (S[0]-F[0], 0.80*(S[1]-F[1])), 0.78*W, 0.40), ((0.49*Wq, yq), (0.0, -1.0), wq, 0.40)]),
           c1=plat(yq), ondule=True)                                           # crochet en S : l'ondulation est voulue
    point(g, 0.49*Wq-W/2, 0)
    # AXE DES CHIFFRES : le milieu de leur hauteur. Tirets, moins, + = × s'y centrent, comme # et % ; hyphen.bdc (APRES) est
    # le trait d'union collé à une minuscule, au milieu des minuscules.
    axe = 0.5*H
    for nm, un, L_, y_ in (('hyphen', 0x2D, 0.50*X, axe), ('hyphen.bdc', None, 0.50*X, 0.50*X), ('endash', 0x2013, X, axe), ('emdash', 0x2014, 1.7*X, axe)):
        g = pun(nm, un, (0.5, 0.5)); heng(g, 0, L_, y_, 1.0, flat=True)
    g = pun('periodcentered', 0xB7); point(g, 0, 0.50*X-PH()/2)
    # ------------------------------------------------------------------ ° et flèches (essais)
    DEG = P.get('degre', 'rond'); FLE = P.get('fleche', 'chevron')
    g = pun('degree', 0xB0, (0.5, 0.5)); rg = 0.15*H; cxd, cyd = rg+0.25*W, H-rg-0.02*H
    if DEG == 'octogone':                                     # anneau à huit pans, comme taillé au ciseau
        def octo(r_, cw):
            pts = [(cxd+r_*math.cos(math.radians(22.5+45*i)), cyd+r_*math.sin(math.radians(22.5+45*i))) for i in range(8)]
            if cw: pts = pts[::-1]
            return pts
        for r_, cw in ((rg+0.34*W, False), (rg-0.34*W, True)):
            pp = octo(r_, cw); g.forme(pp[0], [('l', q) for q in pp[1:]+[pp[0]]])
    else:
        kd = KC if DEG == 'rond' else 0.66                    # 'carre' : un rond aux flancs presque droits
        g.stroke(g.sk().arc(cxd, cyd, rg, rg, 0, 360, kd).close(), 0.60*W)
    ARW = 1.0*H
    def fleche(nm, uni, ang):
        g = pun(nm, uni, (0.6, 0.6)); c = (ARW/2, 0.5*H)
        rot_ = lambda p: (c[0]+(p[0]-c[0])*math.cos(math.radians(ang))-(p[1]-c[1])*math.sin(math.radians(ang)),
                          c[1]+(p[0]-c[0])*math.sin(math.radians(ang))+(p[1]-c[1])*math.cos(math.radians(ang)))
        vc = 'v' if ang % 180 == 0 else 'h'                    # coupe de la pointe : à plat, jamais aiguë
        x0, x1 = 0.0, ARW; hl = 0.34*H; hh = 0.30*H; y = 0.5*H
        if FLE == 'chevron':
            ciseau(g, rot_((x0, y)), rot_((x1-0.05*W, y)), 0.9, True, False, 'perp', 'perp', cd=(CDK, 0.0))
            for sg in (1, -1):
                ciseau(g, rot_((x1-hl, y+sg*hh)), rot_((x1, y+sg*0.42*W)), 0.9, True, False, 'perp', vc, cd=(CDK, 0.0))
        else:                                                  # tête pleine : un triangle à pointe tronquée, flancs creux
            tw = 0.30*W
            A = rot_((x1, y+tw)); B = rot_((x1, y-tw)); Cc = rot_((x1-hl, y-hh)); D = rot_((x1-hl, y+hh))
            g.forme(B, [('l', A), ('c', add_(A, mul_(sub_(D, A), 0.35)), add_(D, mul_(sub_(A, D), 0.35)), D), ('l', Cc),
                        ('c', add_(Cc, mul_(sub_(B, Cc), 0.35)), add_(B, mul_(sub_(Cc, B), 0.35)), B)])
            ciseau(g, rot_((x0, y)), rot_((x1-hl+0.25*W, y)), 0.9, True, False, 'perp', 'perp', cd=(CDK, 0.0))
    add_ = lambda a, b: (a[0]+b[0], a[1]+b[1]); sub_ = lambda a, b: (a[0]-b[0], a[1]-b[1]); mul_ = lambda a, k: (a[0]*k, a[1]*k)
    fleche('arrowright', 0x2192, 0); fleche('arrowup', 0x2191, 90); fleche('arrowleft', 0x2190, 180); fleche('arrowdown', 0x2193, 270)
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
    flowd(g, [((rxp, yp1), (-0.62, -1.0), 0.50*W), ((0.30*W, (yp0+yp1)/2), (0, -1), 0.66*W), ((rxp, yp0), (0.62, -1.0), 0.50*W)], fin0=True, fin1=True)
    g = pun('parenright', 0x29, (0.3, 0.5))
    flowd(g, [((0, yp1), (0.62, -1.0), 0.50*W), ((rxp-0.30*W, (yp0+yp1)/2), (0, -1), 0.66*W), ((0, yp0), (-0.62, -1.0), 0.50*W)], fin0=True, fin1=True)
    hg = 0.30*X; dxg = 0.33*X; yg = 0.50*X

    def chevron(g, x_apex, x_open):                           # deux petits bras ciselés qui se rejoignent sur un plat vertical
        sg = 1.0 if x_open > x_apex else -1.0
        ciseau(g, (x_open, yg+hg), (x_apex, yg), 0.62, True, False, 'perp', 'v', cd=(CDK, 0.0))
        ciseau(g, (x_open, yg-hg), (x_apex, yg), 0.62, True, False, 'perp', 'v', cd=(CDK, 0.0))
    step = 0.40*X
    g = pun('guillemotleft', 0xAB, (0.5, 0.5)); chevron(g, 0, dxg); chevron(g, step, step+dxg)
    g = pun('guillemotright', 0xBB, (0.5, 0.5)); chevron(g, dxg, 0); chevron(g, step+dxg, step)
    g = pun('space', [0x20, 0xA0], None); g.width = 330+0.2*W

    # ======================================================================== ACCENTS : de petits parallélogrammes
    def marks(sfx, base_y, sc, ok):
        """Les accents ont la graisse du texte (0,78 fût en travers) ; seule leur hauteur se réduit sur les capitales. Aigu et
        grave : un petit fût incliné à pans droits ; circonflexe : un chevron à pointe plate ; tréma : deux points carrés."""
        ha = 0.26*X*sc; y0 = base_y+0.085*X; dxa = 0.46*ha; k_ = 0.80
        g = G('acute'+sfx, 0xB4 if ok else None, 'mark')
        ciseau(g, (0.0, y0), (dxa, y0+ha), k_, True, True, 'h', 'h')
        g = G('grave'+sfx, 0x60 if ok else None, 'mark')
        ciseau(g, (dxa, y0), (0.0, y0+ha), k_, True, True, 'h', 'h')
        a_ = 0.50*(0.52*X+0.75*W); hc = (0.20*X+0.40*W)*sc
        g = G('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=a_)
        hw_ = 0.30*W
        ciseau(g, (0.0, y0), (a_-hw_, y0+hc), 0.80, True, False, 'h', 'h', cd=(CDK, 0.0))
        ciseau(g, (2*a_, y0), (a_+hw_, y0+hc), 0.80, True, False, 'h', 'h', cd=(CDK, 0.0))
        apex_plug(g, (0.0, y0), (a_-hw_, y0+hc), (2*a_, y0), (a_+hw_, y0+hc), 0.80, 0.80, True)
        kd = 0.82; sd = kd*W; gp = 0.08*X
        g = G('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=sd+gp/2)
        point(g, 0, y0, kd); point(g, sd+gp, y0, kd)
    marks('', X, 1.0, True); marks('.case', CAP, 0.86, False)
    g = G('cedilla', 0xB8, 'mark', ax=0.0)                                   # cédille : un petit crochet, à la graisse des barres
    pc0, pc1 = (0.03*X, 10.0), (-0.12*X, -0.19*X)                            # un seul arc, qui finit presque à plat vers la gauche
    jonc(g, (0.03*X, 10.0), (-0.12*X, -0.19*X), 0.72, False, True)

    g = G('.notdef', None, 'uc'); g.poly([(0, 0), (420, 0), (420, CAP), (0, CAP)])
    return C.glyphs
