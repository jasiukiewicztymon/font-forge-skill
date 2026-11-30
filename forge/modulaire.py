"""modulaire.py — l'outil MODULE : une lettre est un dessin en cases sur une GRILLE ; chaque case pleine reçoit un module.

La base « modulaire » ne trace pas de traits. Les recettes (trame.py) sont des dessins en cases, une ligne de texte par
rang de la grille (« # » plein, « . » vide). Le moteur pose dans chaque case pleine un MODULE, centré dans sa cellule :
un carré, un rond ou un carré aux coins arrondis (clé "module" du style). LA GRAISSE EST LA TAILLE DU MODULE DANS SA
CELLULE ("weights" : {wght: côté du module en unités}). En maigre, les modules sont plus petits que la cellule : des
pixels séparés ou des points. Au plus gras, ils débordent un peu de leur cellule et se touchent : des traits pleins.
Chaque module est un contour à lui, le même nombre de points à toutes les graisses : la police variable s'interpole
par construction, et les modules se chevauchent au plus gras comme les traits des autres bases (OVERLAP_SIMPLE).

La grille (le style) :
    "cellule": 90          le pas de la grille, en unités (le côté d'une case ; la hauteur d'un rang)
    "proportion": 1.0      largeur d'une case / sa hauteur (0.8 : police étroite, 1.2 : large ; le module suit la case)
    "xh", "cap", "asc", "dsc"   les repères, en unités : des MULTIPLES de la cellule (5, 7, 8 et 2 rangs pour Trame)
    "module": "carre"      "carre", "rond" (des points en maigre) ou "arrondi" (un carré aux coins arrondis)
    "arrondi": [0.5, 0.0]  (facultatif) arrondi des coins de JONCTION, au plus maigre et au plus gras, en part du
                           demi-module : 1 = un rond, 0 = un coin vif. Au plus gras il vaut 0 : les modules se soudent.
    "arrondi_bouts": 0.5   (facultatif) arrondi des coins LIBRES (le bout d'un trait, le coin d'une ronde), à toutes
                           les graisses : il dessine le bout des traits pleins du gras.

Un coin de module est LIBRE quand aucune des trois cases qui le touchent n'est pleine (le coin extérieur d'un trait) ;
sinon c'est un coin de JONCTION (le flanc d'un trait, ou le coin par où deux modules d'un escalier se touchent). En
"rond", un module seul (le point) reste un disque à toutes les graisses, et le gras a des traits pleins aux bouts
ronds ; en "carre", tout est vif.

Branchement dans la forge (crochets minimes, rien d'autre ne change pour les autres bases) :
    build.spacing  -> approche() : la chasse d'une lettre est un nombre entier de cases (une demi-case de chaque côté)
    build.family   -> crenage()  : le crénage se fait en cases entières (un module ne quitte jamais la grille)
    check.run      -> controles() : les contrôles qui supposent un TRAIT sont refaits sur la grille (REMPLACES dit
                      lesquels et pourquoi) ; les autres s'appliquent tels quels.
Les trois fonctions sont exposées par le module de recettes (trame.py les importe) : la forge les trouve par
getattr(recettes, 'approche', None).
"""
import math
from pen import KC, flat, area

# Les arrondis par défaut de chaque forme de module : ([jonction au plus maigre, au plus gras], coins libres).
FORMES = {'carre': ([0.0, 0.0], 0.0), 'rond': ([1.0, 0.0], 1.0), 'arrondi': ([0.5, 0.0], 0.5)}

# Les contrôles de check.py qui supposent un trait, et ce qui les remplace sur la grille.
REMPLACES = {
    'ÉPAISSEUR': "le trait n'est pas un ruban : c'est le MÊME module partout (contrôle GRILLE) ; dans un escalier, deux "
                 "modules se touchent par un coin, l'épaisseur y est nulle par construction",
    'FÛT': "le fût de p et q est fait des mêmes modules que celui de b et d (GRILLE) ; mesuré entre deux rangs, il vaudrait 0",
    'REPÈRE': "le bord d'un module est en retrait de son repère d'une demi-différence (cellule − module) : refait sur la "
              "grille, au rang près (le haut et le bas de chaque lettre sur un rang-repère)",
    'FORME': "en maigre les modules sont séparés : la forme se compte sur la grille (cases pleines voisines, coins "
             "compris), puis se vérifie au plus gras, où les modules se touchent",
    'MORCEAUX': "les modules grandissent dans leurs cases : ils ne peuvent que se rejoindre ; refait ainsi : aucun morceau "
                "ne se détache quand la graisse monte, aucun trou ne se bouche, et au plus gras la forme est celle de la grille",
    'CONTRE-FORME': "entre deux modules d'un même trait, en maigre, il y a un jour qui n'est pas une ouverture : les trous "
                    "et les ouvertures se mesurent au plus gras (là où ils sont le plus petits), avec les mêmes seuils",
    'FAUX POINT': "sur la grille, tout bout de trait est un module comme le point ; seul un module DÉTACHÉ se lirait comme "
                  "un point, et FORME le voit",
}


class GrilleErreur(ValueError):
    """Un style ou un dessin qui ne tombe pas sur la grille."""


def formes_du_style(P):
    """([arrondi des jonctions au plus maigre, au plus gras], arrondi des coins libres) d'après "module", "arrondi" et
    "arrondi_bouts"."""
    m = P.get('module', 'carre')
    if m not in FORMES:
        raise GrilleErreur(f'"module": "{m}" : les formes de module sont {", ".join(FORMES)}')
    a, b = FORMES[m]
    a = list(P.get('arrondi', a)); b = float(P.get('arrondi_bouts', b))
    if len(a) != 2 or not all(0.0 <= float(v) <= 1.0 for v in a+[b]):
        raise GrilleErreur('"arrondi" est [au plus maigre, au plus gras] et "arrondi_bouts" un nombre, entre 0 (coin vif) et 1 (rond)')
    return [float(a[0]), float(a[1])], b


def rangs(P):
    """(cellule, proportion, rangs de x, de capitale, d'ascendante, de descendante) — les repères comptés en cases."""
    c = float(P.get('cellule', 90)); k = float(P.get('proportion', 1.0))
    if c <= 0 or k <= 0: raise GrilleErreur('"cellule" et "proportion" sont positifs')
    out = []
    for cle in ('xh', 'cap', 'asc', 'dsc'):
        r = P[cle]/c
        if abs(r-round(r)) > 1e-6:
            raise GrilleErreur(f'"{cle}": {P[cle]} ne tombe pas sur la grille (cellule de {c:g} u) : un repère est un nombre '
                               f'entier de rangs, par exemple {round(r)*c:g}')
        out.append(int(round(r)))
    return (c, k, *out)


def lire(dessin, nom=''):
    """Un dessin en cases (lignes de « # » et de « . », du haut vers le bas) -> (lignes, nombre de colonnes)."""
    lignes = [l.strip() for l in dessin.strip('\n').split('\n') if l.strip()]
    if not lignes: return [], 0
    n = len(lignes[0])
    for l in lignes:
        if len(l) != n or set(l)-set('#.'):
            raise GrilleErreur(f"{nom} : chaque rang du dessin a la même largeur et ne contient que « # » (plein) et « . » "
                               f"(vide) ; rang fautif : « {l} »")
    return lignes, n


class Ctx:
    """Un master : le côté du module (w), la grille, les arrondis à cette graisse."""

    def __init__(self, P, w, slant=0.0):
        if slant or P.get('slant_max', 0):
            raise GrilleErreur("la base modulaire n'a pas de pente (\"slant_max\": 0) : un module penché n'est plus sur la grille")
        self.P = P; self.w = self.W = float(w); self.slant = 0.0
        self.c, self.k, self.rx, self.rcap, self.rasc, self.rdsc = rangs(P)
        self.cw = self.c*self.k
        self.X, self.CAP, self.ASC, self.DSC = P['xh'], P['cap'], P['asc'], P['dsc']
        self.ov = self.ovc = 0.0
        ws = sorted(float(v) for v in P['weights'].values()); self.smin, self.smax = ws[0], ws[-1]
        self.arrondi, self.bouts = formes_du_style(P)
        self.glyphs = {}; self.apertures = {}
        self._coins = {kind: self._rayon(kind, self.w) for kind in ('j', 'b')}
        # La structure d'un module (quels coins sont des courbes, quels côtés existent) ne dépend que du style et du
        # dessin, jamais de la graisse : elle se décide sur les deux graisses extrêmes, où tout est linéaire.
        self._courbe = {'j': any(v > 0 for v in self.arrondi), 'b': self.bouts > 0}

    def _rayon(self, kind, s):
        """Rayon d'un coin à la graisse s : 'b' coin libre (une part du demi-module), 'j' coin de jonction (linéaire en s,
        de arrondi[0] au plus maigre à arrondi[1] au plus gras). Hors des graisses du style on borne (cela ne sert qu'à
        check.py --limite : entre deux masters, tout reste linéaire)."""
        h = 0.5*s*min(self.k, 1.0)
        if kind == 'b': r = self.bouts*h
        else:
            h0, h1 = 0.5*self.smin*min(self.k, 1.0), 0.5*self.smax*min(self.k, 1.0)
            t = (s-self.smin)/(self.smax-self.smin) if self.smax > self.smin else 0.0
            r = self.arrondi[0]*h0+(self.arrondi[1]*h1-self.arrondi[0]*h0)*t
        return min(max(r, 0.0), h)

    def _cote_nul(self, k1, k2, horizontal):
        """Un côté du module disparaît (longueur nulle à TOUTES les graisses) : ses deux coins sont des demi-ronds."""
        for s in (self.smin, self.smax):
            hx, hy = 0.5*s*self.k, 0.5*s
            L = 2*(hx if horizontal else hy)-(self._rayon(k1, s) if self._courbe[k1] else 0)-(self._rayon(k2, s) if self._courbe[k2] else 0)
            if L > 1e-6: return False
        return True

    def module(self, cx, cy, kinds):
        """Le contour d'un module centré en (cx, cy). kinds : la sorte de chaque coin, bas-gauche, bas-droit, haut-droit,
        haut-gauche ('b' libre, 'j' jonction). Sens anti-horaire, départ sur le côté bas."""
        hx, hy = 0.5*self.w*self.k, 0.5*self.w
        x0, x1, y0, y1 = cx-hx, cx+hx, cy-hy, cy+hy
        cv = [self._courbe[k_] for k_ in kinds]; r = [self._coins[k_] if c_ else 0.0 for k_, c_ in zip(kinds, cv)]
        bl, br, tr, tl = r; K = KC
        segs = []
        start = (x0+bl, y0)
        if not self._cote_nul(kinds[0], kinds[1], True): segs.append(('l', (x1-br, y0)))
        if cv[1]: segs.append(('c', (x1-br+K*br, y0), (x1, y0+br-K*br), (x1, y0+br)))
        if not self._cote_nul(kinds[1], kinds[2], False): segs.append(('l', (x1, y1-tr)))
        if cv[2]: segs.append(('c', (x1, y1-tr+K*tr), (x1-tr+K*tr, y1), (x1-tr, y1)))
        if not self._cote_nul(kinds[2], kinds[3], True): segs.append(('l', (x0+tl, y1)))
        if cv[3]: segs.append(('c', (x0+tl-K*tl, y1), (x0, y1-tl+K*tl), (x0, y1-tl)))
        if not self._cote_nul(kinds[3], kinds[0], False): segs.append(('l', (x0, y0+bl)))
        if cv[0]: segs.append(('c', (x0, y0+bl-K*bl), (x0+bl-K*bl, y0), start))
        elif segs[-1][0] != 'l' or segs[-1][-1] != start: segs.append(('l', start))
        return (start, segs)

    def glyph(self, name, uni=None, dessin='', bas=0, casse=None, ancre=None, debord=0):
        g = Glyphe(self, name, uni, dessin, bas, casse, ancre, debord)
        self.glyphs[name] = g
        return g


def casse_de(uni):
    import unicodedata
    if uni is None: return 'punct'
    cat = unicodedata.category(chr(uni))
    return {'Lu': 'uc', 'Ll': 'lc', 'Nd': 'fig'}.get(cat, 'punct')


class Glyphe:
    """Une lettre de la grille : ses cases pleines {(rang, colonne)}, et les modules qui les remplissent.

    Rangs comptés depuis la ligne de base (0 = le rang posé sur la ligne, -1 sous la ligne) ; colonnes depuis la gauche.
    `bas` : le rang de la dernière ligne du dessin. `ancre` : la colonne au-dessus (ou au-dessous) de laquelle se posent
    les accents (par défaut la colonne du milieu). `debord` : les colonnes de gauche qui ne comptent pas dans la chasse
    (le crochet du j passe sous la lettre d'avant, comme dans toute police ; le crénage l'écarte s'il touche)."""

    def __init__(self, C, name, uni, dessin, bas, casse, ancre, debord=0):
        self.C = C; self.name = name
        self.uni = uni if isinstance(uni, list) else ([uni] if uni else [])
        self.case = casse or casse_de(self.uni[0] if self.uni else None)
        lignes, self.ncols = lire(dessin, name)
        self.bas = bas; self.haut = bas+len(lignes)-1
        self.cases = {(bas+len(lignes)-1-i, j) for i, l in enumerate(lignes) for j, ch in enumerate(l) if ch == '#'}
        self.ancre = self.ncols//2 if ancre is None else ancre
        self.debord = int(debord)                            # colonnes de gauche qui passent sous la lettre d'avant (crochet du j)
        self.sb, self.lref, self.width, self.pre = ('S', 'S'), None, None, None
        self.ax = (self.ancre+0.5)*C.cw
        self.lines, self.parts, self.skel = [], [], []
        self.curves = [C.module((j+0.5)*C.cw, (i+0.5)*C.c, self.coins(i, j)) for i, j in sorted(self.cases)]

    def coins(self, i, j):
        """La sorte de chaque coin du module (i, j) : libre si aucune des trois cases qui touchent ce coin n'est pleine."""
        p = self.cases
        out = []
        for di, dj in ((-1, -1), (-1, 1), (1, 1), (1, -1)):          # bas-gauche, bas-droit, haut-droit, haut-gauche
            out.append('b' if not ((i+di, j) in p or (i, j+dj) in p or (i+di, j+dj) in p) else 'j')
        return out


# ----------------------------------------------------------------------------- topologie de la grille
def topologie(cases):
    """(morceaux, contre-formes fermées) d'un dessin en cases : deux cases pleines se tiennent par un côté OU par un coin
    (au plus gras, deux modules d'un escalier se touchent par leur coin) ; un blanc est fermé s'il ne rejoint pas le bord
    par des cases vides voisines par un côté."""
    if not cases: return 0, 0
    pleines = set(cases); vu = set(); morceaux = 0
    for c in pleines:
        if c in vu: continue
        morceaux += 1; pile = [c]; vu.add(c)
        while pile:
            i, j = pile.pop()
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    q = (i+di, j+dj)
                    if q in pleines and q not in vu: vu.add(q); pile.append(q)
    i0, i1 = min(i for i, _ in pleines)-1, max(i for i, _ in pleines)+1
    j0, j1 = min(j for _, j in pleines)-1, max(j for _, j in pleines)+1
    vides = {(i, j) for i in range(i0, i1+1) for j in range(j0, j1+1)} - pleines
    vu = set(); trous = 0
    for c in vides:
        if c in vu: continue
        pile = [c]; vu.add(c); bord = False
        while pile:
            i, j = pile.pop()
            if i in (i0, i1) or j in (j0, j1): bord = True
            for q in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
                if q in vides and q not in vu: vu.add(q); pile.append(q)
        if not bord: trous += 1
    return morceaux, trous


def cases_de(cs, C, dx=0.0):
    """Les cases pleines d'un glyphe fini, relues sur ses contours (un contour = un module ; son centre donne sa case)."""
    out = set()
    for c in cs:
        pts = flat(c, 4); xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        out.add((int(math.floor((min(ys)+max(ys))/2/C.c)), int(math.floor(((min(xs)+max(xs))/2-dx)/C.cw))))
    return out


# ----------------------------------------------------------------------------- approche et crénage (build.py)
def approche(P, C, gl, topo):
    """La chasse d'une lettre : ses colonnes, plus une demi-case de chaque côté. Deux lettres voisines gardent donc une
    case vide entre elles, et toutes les lettres tombent sur la même grille (les accents aussi : leur axe est une
    colonne). La chasse ne change pas avec la graisse : le blanc entre deux lettres (2 cases − module) diminue quand le
    module grossit, comme le veut le contrôle APPROCHE."""
    sp = {}
    for n, g in gl.items():
        if g.width is not None:
            sp[n] = dict(dx=0.0, width=int(round(g.width)), ax=None); continue
        dx = (0.5-g.debord)*C.cw
        sp[n] = dict(dx=dx, width=int(round((g.ncols-g.debord+1)*C.cw)), ax=(g.ancre+0.5)*C.cw+dx)
    C.tabular = bool(P.get('tabular_figures'))
    if C.tabular:
        chif = [n for n in ('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine') if n in sp]
        Wt = max(sp[n]['width'] for n in chif)
        for n in chif:
            d = C.cw*math.floor((Wt-sp[n]['width'])/C.cw/2)          # recentré d'un nombre entier de cases
            sp[n] = dict(dx=sp[n]['dx']+d, width=Wt, ax=sp[n]['ax']+d)
    return sp, dict(lc_S=C.cw, lc_R=C.cw, uc_S=C.cw, uc_R=C.cw)


_CREN = {}


def crenage(P, fin, C):
    """Le crénage en CASES ENTIÈRES (le même à toutes les graisses : un module ne quitte jamais la grille).

    1. Contact : entre deux lettres, au moins une case vide, sur chaque rang et en biais (sinon, au plus gras, leurs
       modules se souderaient). Une paire qui ne la garde pas est écartée d'autant de cases (î après l, par exemple).
    2. Blanc optique : pour les paires que la forge crène (T V W Y A L P F… et les guillemets, build.LSET / RSET),
       le blanc moyen entre les deux lettres, rang par rang (borné à 2 cases), est comparé à celui de « n n » ou
       « H H » ; la paire est resserrée d'une part de l'excès ("kern_strength"), arrondie à la case, sans jamais passer
       sous la case vide du point 1."""
    import build as B
    cw = C.cw; force = float(P.get('kern_strength', 0.6)); D = 2
    info = {}
    for n, d in fin.items():
        if not d['cs'] or d['case'] == 'mark': continue
        cs = cases_de(d['cs'], C, 0.5*cw)
        ri = {}
        for i, j in cs:
            a, b = ri.get(i, (j, j)); ri[i] = (min(a, j), max(b, j))
        info[n] = dict(g={i: v[0] for i, v in ri.items()}, d={i: v[1] for i, v in ri.items()},
                       A=int(round(d['width']/cw)), bas=min(ri), haut=max(ri), case=d['case'], base=d.get('base', n))
    tab = bool(P.get('tabular_figures'))
    clef = (force, tab, cw, tuple(sorted((n, tuple(sorted(v['g'].items())), tuple(sorted(v['d'].items())), v['A'], v['case'], v['base'])
                                         for n, v in info.items())))
    if clef in _CREN: return dict(_CREN[clef])        # le crénage ne dépend pas de la graisse : une fois par style

    def blanc(L, R, k):
        """Blanc moyen (en cases, borné à D) entre L et R décalé de k cases, sur la bande commune."""
        lo, hi = max(info[L]['bas'], info[R]['bas']), min(info[L]['haut'], info[R]['haut'])
        if hi < lo: return None
        v = []
        for i in range(lo, hi+1):
            if i in info[L]['d'] and i in info[R]['g']:
                v.append(min(D, info[L]['A']+k+info[R]['g'][i]-info[L]['d'][i]-1))
            else: v.append(D)
        return sum(v)/len(v)
    ref = {'lc': blanc('n', 'n', 0) if 'n' in info else 1.0, 'uc': blanc('H', 'H', 0) if 'H' in info else 1.0}
    out = {}
    for L, a in info.items():
        for R, b in info.items():
            # contact : la plus petite avance permise (une case vide entre deux cases pleines, en biais compris)
            kmin = -99
            for i, xd in a['d'].items():
                for di in (-1, 0, 1):
                    xg = b['g'].get(i+di)
                    if xg is not None: kmin = max(kmin, 2+xd-xg-a['A'])
            k = 0
            bl, br = a['base'], b['base']
            if (bl in B.LSET or br in B.RSET) and not (a['case'] == 'lc' and b['case'] == 'uc') \
                    and not ('fig' in (a['case'], b['case']) and 'punct' not in (a['case'], b['case'])) \
                    and not (tab and (bl in B.CHIFFRES or br in B.CHIFFRES)):
                m = blanc(L, R, 0)
                if m is not None:
                    k = -int(math.floor(force*(m-ref['uc' if 'uc' in (a['case'], b['case']) else 'lc'])+0.5))
                    k = min(k, 0)
            k = max(k, kmin)
            if k: out[(L, R)] = int(round(k*cw))
    _CREN[clef] = out
    return dict(out)


# ----------------------------------------------------------------------------- contrôles (check.py)
def controles(P, alerts, x, verbose=True):
    """Les contrôles de check.py qui supposent un trait sont remplacés par leur version sur la grille (REMPLACES).
    Rend la liste d'alertes complète : celles des autres contrôles, telles quelles, plus celles de la grille."""
    import check as K, analyse as A, build as B
    ms, raw, at, samples = x['ms'], x['raw'], x['at'], x['samples']
    garde = [a for a in alerts if a[0] not in REMPLACES]
    out = []
    droits = [m for m in ms if m['slant'] == 0]
    gras = max(droits, key=lambda m: m['w']); C_g, gl_g = raw[gras['name']]
    noms = [n for n in gl_g if gl_g[n].cases]

    # GRILLE : chaque contour est UN module, le même partout (lettres, chiffres, signes, accents), centré dans sa case,
    # un seul par case. C'est la charte d'une police modulaire (règles 42 et 42 bis) : le point, la virgule, le trait du
    # + et le fût du H sont le même module.
    for m in ms:
        C, gl = raw[m['name']]
        hx, hy = 0.5*C.w*C.k, 0.5*C.w
        for n in noms:
            g = gl[n]; vus = set(); faute = None
            for c in g.curves:
                pts = flat(c, 8); xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                L_, H_ = max(xs)-min(xs), max(ys)-min(ys); cx, cy = (max(xs)+min(xs))/2, (max(ys)+min(ys))/2
                if abs(L_-2*hx) > 0.6 or abs(H_-2*hy) > 0.6:
                    faute = f'un module de {L_:.1f} × {H_:.1f} u (le module de cette graisse : {2*hx:.1f} × {2*hy:.1f})'; break
                ci, cj = cy/C.c-0.5, cx/C.cw-0.5
                if abs(ci-round(ci)) > 0.01 or abs(cj-round(cj)) > 0.01:
                    faute = f'un module hors de sa case, centré en ({cx:.1f}, {cy:.1f})'; break
                if (round(ci), round(cj)) in vus:
                    faute = f'deux modules dans la même case ({round(ci)}, {round(cj)})'; break
                vus.add((round(ci), round(cj)))
            if faute: out.append(('GRILLE', n, m['name'], faute))

    # REPÈRE sur la grille : le rang du bas et le rang du haut de chaque lettre et chiffre sont des rangs-repères.
    hauts = {'lc': {C_g.rx-1, C_g.rasc-1, C_g.rcap-1}, 'uc': {C_g.rcap-1}, 'fig': {C_g.rcap-1}}
    bas_ = {'lc': {0, C_g.rdsc}, 'uc': {0, C_g.rdsc}, 'fig': {0}}
    for n in noms:
        g = gl_g[n]
        if g.case not in hauts or n.startswith('.'): continue
        i0, i1 = min(i for i, _ in g.cases), max(i for i, _ in g.cases)
        if i1 not in hauts[g.case]:
            out.append(('REPÈRE', n, '', f'haut au rang {i1} : un haut de lettre est au rang {" ou ".join(str(v) for v in sorted(hauts[g.case]))} '
                                         '(hauteur d\'x, capitales, ascendantes ; rangs comptés depuis 0, le rang posé sur la ligne)'))
        if i0 not in bas_[g.case]:
            out.append(('REPÈRE', n, '', f'bas au rang {i0} : un bas de lettre est sur la ligne (rang 0) ou aux descendantes (rang {C_g.rdsc})'))

    # FORME sur la grille : la forme comptée en cases, puis la même au plus gras (les modules s'y touchent).
    topo_g = {n: topologie(gl_g[n].cases) for n in noms}
    for n in noms:
        if n in K.FORME and n not in P.get('formes_voulues', {}):
            mo, tr = topo_g[n]
            if mo not in K.FORME[n][0] or tr not in K.FORME[n][1]:
                dit = lambda e: ' ou '.join(str(v) for v in sorted(e))
                out.append(('FORME', n, '', f'{mo} morceau(x) et {tr} contre-forme(s) fermée(s) sur la grille ; on attend '
                            f'{dit(K.FORME[n][0])} et {dit(K.FORME[n][1])} : une case de trop ou de moins (cases voisines par un côté '
                            'ou par un coin)'))

    # MORCEAUX : en montant en graisse, rien ne se détache et aucun trou ne se bouche ; au plus gras, la forme de la grille.
    ws = sorted({w for w, s in samples if s == 0})
    for n in noms:
        prec = None
        for w in ws:
            o, h = K.union(at(w, 0.0, n))
            key = (len(o), len(h))
            if prec and (key[0] > prec[1][0] or key[1] < prec[1][1]):
                out.append(('MORCEAUX', n, f'{w}/0', f'{key[0]} morceaux, {key[1]} trous à {w} (à {prec[0]} : {prec[1][0]}, {prec[1][1]}) : '
                            'en grossissant, un module s\'est détaché ou un trou s\'est bouché')); break
            prec = (w, key)
        if prec and prec[1] != topo_g[n]:
            out.append(('MORCEAUX', n, f'{prec[0]}/0', f'au plus gras, {prec[1][0]} morceau(x) et {prec[1][1]} trou(s) ; la grille en dit '
                        f'{topo_g[n][0]} et {topo_g[n][1]} : les modules ne se touchent pas assez pour faire des traits pleins '
                        '(module du plus gras plus grand que la cellule, coins de jonction vifs au plus gras)'))

    # CONTRE-FORME au plus gras : mêmes seuils que check.py (trou d'au moins (0,55 × module)², ouvertures déclarées).
    ap_min = P.get('aperture_min', 0.22); hole_min = P.get('hole_min', 0.0)
    OUV = getattr(B.recipes(P), 'OUVERTURES', K.OUVERTURES)
    wg = ws[-1]; ww = C_g.w
    for n in noms:
        outs, holes = K.union(at(wg, 0.0, n))
        for h in holes:
            if abs(area(h)) < (0.55*ww)**2:
                out.append(('CONTRE-FORME', n, f'{wg}/0', f'trou de {abs(area(h)):.0f} u² pour un module de {ww:.0f} u'))
            elif hole_min:
                hx_ = [p[0] for p in h]; hy_ = [p[1] for p in h]
                th = abs(area(h))/max(max(hx_)-min(hx_), max(hy_)-min(hy_))
                if th < hole_min*ww: out.append(('CONTRE-FORME', n, f'{wg}/0', f'trou épais de {th:.0f} u seulement pour un module de {ww:.0f} u'))
        if n in OUV:
            polys = [flat(c_, 10) for c_ in at(wg, 0.0, n)]
            xs_ = [p[0] for q in polys for p in q]; x0_, x1_ = min(xs_), max(xs_)
            for side in OUV[n]:
                col = A.runs(polys, x0_+{'g': 0.12, 'd': 0.88, 'm': 0.5}[side]*(x1_-x0_), 0)
                gaps = [b_[0]-a_[1] for a_, b_ in zip(col, col[1:])]
                if gaps and min(gaps) < ap_min*ww:
                    out.append(('CONTRE-FORME', n, f'{wg}/0', f'ouverture de {min(gaps):.0f} u pour un module de {ww:.0f} u'))
    if verbose:
        print(f"grille : cellule {C_g.c:g} u ({C_g.cw:g} de large), rangs x {C_g.rx}, capitales {C_g.rcap}, ascendantes {C_g.rasc}, "
              f"descendantes {-C_g.rdsc} ; module {min(m_['w'] for m_ in droits):g} → {gras['w']:g} u "
              f"({min(m_['w'] for m_ in droits)/C_g.c:.2f} → {gras['w']/C_g.c:.2f} cellule)")
        print("contrôles refaits sur la grille (modulaire.REMPLACES) : " + ', '.join(sorted(REMPLACES)) + ' ; ajouté : GRILLE')
    return garde+out
