"""opt_chasse_fixe.py — l'option CHASSE FIXE : une police de code, où chaque signe occupe une cellule de même largeur.

Dans le style :

    "chasse_fixe": true,        toutes les lettres, chiffres, signes et espaces ont la même chasse
    "cellule": 600              la largeur de la cellule, en unités (sur 1000) ; 600 par défaut

Sans la clé "chasse_fixe", rien ne passe par ce module : les contours, les chasses et le crénage sont ceux d'avant
(empreinte.py le prouve). Avec elle, le moteur fait six choses, sans toucher aux recettes de la base :

  1. RESSERRER (master, facteurs) : une lettre plus large que sa place est resserrée SUR SON SQUELETTE, avant la
     plume, comme la pente : les traits gardent leur épaisseur, seuls les blancs cèdent. La largeur visée est une loi
     douce de la largeur naturelle (cible) : rien ne bouge sous un seuil de confort ; au-delà, une lettre ordinaire ne
     garde qu'un quart de son excédent (capitales 0,2, chiffres 0,35) et une lettre LARGE la moitié ; rien ne dépasse la
     cellule moins deux marges. Le facteur est exact à chaque master et linéaire entre deux masters (FIDÉLITÉ).
     Les lettres à trois ou quatre traits verticaux (m w M W @, et œ Œ plus encore) sont tracées avec un trait allégé
     (ALLEGEES : 0,92 du fût en maigre, 0,80 en gras ; 0,70 pour œ Œ), comme dans les polices de code de référence :
     leurs contre-formes restent ouvertes en gras.
  2. REMPLIR les lettres étroites : i j l f r t I 1 reçoivent la forme des polices de code (un i à empattement de tête
     et à barre de pied, un l à empattement et à queue, un j à empattement, un f et un t à barre longue, un r à bras
     long, un I à deux barres, un 1 à drapeau et à pied). Chaque base les écrit avec ses outils : barres coupées droit
     et points ronds pour `sans`, bras à coupe de vitesse et points en parallélogramme pour `course`. A, % et # sont
     redessinés pour la cellule (deux jambes sur toute la largeur et une barre plus basse ; deux zéros ovales dans les
     coins ; deux fûts redressés) ; la jambe du R de `sans` part un peu plus loin du fût.
  3. AJOUTER les signes du code : | [ ] { } < > \\ _ ~ ^ * $ (la barre, les crochets et les accolades ont l'étendue
     des parenthèses ; < > ~ * sont centrés sur l'axe des signes ; ^ est haut ; _ est sous la ligne).
  4. DISTINGUER : le zéro est pointé et le 4 ouvert par défaut (une variante choisie dans le style l'emporte) ; le trait
     d'union reste au niveau du moins (pas de trait d'union bas après une minuscule : en code, « x-1 » est une
     soustraction).
  5. CHASSES (chasses) : chaque glyphe reçoit la largeur de la cellule. Une lettre resserrée ou de largeur ordinaire est
     placée selon l'équilibre de ses approches optiques (un r ou un L penchent vers leur côté ouvert), sans jamais
     laisser moins d'une marge de chaque côté ; une lettre remplie (point 2) est dessinée à sa place dans la cellule.
     L'axe des accents d'une lettre resserrée est resserré avec elle.
  6. AUCUN CRÉNAGE, et la police se déclare à chasse fixe (drapeaux) : post.isFixedPitch, OS/2 panose (bProportion 9).

Crochets dans les fichiers partagés : build.raw_master, build.spacing, build.family (crénage), build.apres,
build.main (drapeaux) ; check.run (contrôle CHASSE) ; faire.valider (le style).

Bases : `sans` (glyphs.py), `course` et `course-titre` (course.py), et toute copie de leurs recettes faite par
nouveau.py ("base_de"). Les autres outils (sérif, pinceau, calame) ne l'ont pas encore : le style le dit dès faire.py.
"""
import json, math

CELLULE = 600.0

# lettres tracées avec un trait allégé, et de combien (part du trait perdue au plus gras) : trois ou quatre traits
# verticaux dans une cellule, ou des blancs qui se boucheraient. Les polices de code de référence font de même en gras :
# m 0,80 à 0,88 du fût, W et w 0,6 à 0,75, @ 0,85, # 0,70, % 0,72 (JetBrains Mono Bold). % et # sont redessinés, avec
# leur propre trait (_pourcent, _diese) ; œ et Œ, quatre fûts serrés, sont les plus allégés.
ALLEGEES = {'m': 0.12, 'w': 0.12, 'M': 0.12, 'W': 0.12, 'at': 0.12, 'oe': 0.22, 'OE': 0.22}


class ChasseFixeIndisponible(ValueError):
    """Le style demande la chasse fixe pour des recettes qui ne l'ont pas."""


def actif(P):
    return bool(P.get('chasse_fixe'))


def cellule(P):
    return float(P.get('cellule', CELLULE))


_FAMILLES = {'glyphs': 'sans', 'course': 'course'}
_BASES_DE = {'sans': 'sans', 'course': 'course', 'course-titre': 'course'}


def famille(P):
    """'sans' ou 'course' : les recettes du style, ou la base dont elles sont la copie ("base_de")."""
    r = P.get('recipes', 'glyphs')
    if r in _FAMILLES: return _FAMILLES[r]
    if P.get('base_de') in _BASES_DE: return _BASES_DE[P['base_de']]
    raise ChasseFixeIndisponible(
        f'"chasse_fixe" : les recettes « {r} » n\'ont pas encore de forme à chasse fixe. Bases possibles : sans, course, '
        'course-titre (et les copies de leurs recettes faites par nouveau.py, qui portent "base_de").')


def _grille(P):
    """Les recettes du style dessinent-elles sur une grille (base modulaire) ? Là, "cellule" est le pas de la grille."""
    import build as B
    try: return getattr(B.recipes(P), 'approche', None) is not None
    except ImportError: return False


def valider(P):
    """Les erreurs du style qui concernent l'option (liste vide si tout va bien) — appelé par faire.valider."""
    pb = []
    if 'cellule' in P and not actif(P) and not _grille(P):     # la base modulaire a sa propre "cellule" : le pas de sa grille
        pb.append('"cellule" n\'a de sens qu\'avec "chasse_fixe": true (ou dans la base modulaire, où c\'est le pas de la grille)')
    if not actif(P): return pb
    try: famille(P)
    except ChasseFixeIndisponible as e: pb.append(str(e))
    c = P.get('cellule', CELLULE)
    if not isinstance(c, (int, float)) or not 0.45*P.get('cap', 700) <= c <= 1.2*P.get('cap', 700):
        pb.append(f'"cellule" vaut {c!r} : il faut une largeur en unités, entre 0,45 et 1,2 fois la capitale (600 pour une '
                  'capitale de 700)')
    return pb


# ----------------------------------------------------------------------------- les lois de largeur
def _t(P, w):
    """Place de l'épaisseur w dans les graisses du style : 0 au plus maigre, 1 au plus gras."""
    ws = sorted(P['weights'].values())
    return (w-ws[0])/((ws[-1]-ws[0]) or 1.0)


def _sp(x, s=12.0):
    """softplus : ~0 pour x très négatif, ~x pour x très positif, sans coude (une loi coudée ne s'interpole pas)."""
    return s*math.log1p(math.exp(x/s)) if x < 30*s else x


def reperes(P, w):
    """Les largeurs de la cellule à cette épaisseur de trait : seuils de confort du bas de casse et des capitales,
    largeur maximale d'une lettre ordinaire (Mn) et d'une lettre large (M), marge. Elles grandissent un peu avec la
    graisse (un gras remplit davantage sa cellule, comme dans les polices de code de référence)."""
    c = cellule(P); t = _t(P, w)
    return dict(K_lc=c*(0.70+0.05*t), K_uc=c*(0.66+0.06*t), Mn=c*(0.80+0.04*t), M=c*(0.86+0.03*t),
                marge=c*(0.06-0.015*t), c=c, t=t)


# les lettres LARGES gardent la moitié de leur excédent et vont jusqu'à la largeur maximale M ; les autres n'en gardent
# qu'un quart (les chiffres 0,3, les capitales 0,2) et s'arrêtent à Mn
LARGES = tuple(ALLEGEES)+('ampersand', 'emdash')
# les longueurs qui doivent rester distinctes : - (sa longueur de base), – (0,66 cellule), — (une lettre large)
LONGUEURS = {'endash': 0.66}


def cible(P, N, case, w, nom=''):
    """Largeur d'encre visée pour une lettre de largeur naturelle N. Sous le seuil de confort K : N. Au-delà : la lettre
    ne garde qu'une part de son excédent, et ne dépasse jamais sa largeur maximale (lois douces, sans coude)."""
    r = reperes(P, w); cap = case in ('uc', 'fig')
    if nom in LONGUEURS: return min(N, LONGUEURS[nom]*r['c'])
    K = r['K_uc'] if cap else r['K_lc']
    if nom in LARGES: al, Mx = 0.50, r['M']
    else: al, Mx = (0.35 if case == 'fig' else 0.20 if cap else 0.25), r['Mn']
    T1 = N-(1-al)*_sp(N-K-24.0)                       # -24 : sous le seuil, la loi douce ne mord plus (< 1,5 u)
    return Mx-_sp(Mx-T1)


def allegement(P, w, k=0.12):
    """Part du trait gardée par une lettre allégée : 0,92 au plus maigre, 0,92 − k au plus gras (k : ALLEGEES)."""
    return 0.92-k*_t(P, w)


# ----------------------------------------------------------------------------- tracer un master
_CACHE = {}


def _cle(P):
    return json.dumps(P, sort_keys=True, default=str)


def _style(P):
    """Le style vu par les recettes : le zéro pointé par défaut (0 et O ne se confondent pas), le 4 ouvert par défaut
    (resserré, le triangle d'un 4 fermé se bouche en gras). Une variante choisie dans le style l'emporte."""
    Q = dict(P); v = dict(P.get('variantes', {}) if isinstance(P.get('variantes', {}), dict) else {})
    v.setdefault('0', 'pointe'); v.setdefault('4', 'ouvert'); Q['variantes'] = v
    return Q


# les lettres à variantes que l'option redessine elle-même (leur variante choisie dans le style ne s'applique pas)
REDESSINEES = ('l', 'I', 't', '1')


def variantes_affichees(P, VAR):
    """Les lignes « variantes de lettres » de faire.py pour un style à chasse fixe : les formes vues par les recettes
    (zéro pointé, 4 ouvert par défaut), et les lettres que l'option redessine en forme de code."""
    import variantes as V
    Q = _style(P); ch = V.choisies(Q, VAR); out = []
    for l, (n, d) in ch.items():
        if l in REDESSINEES: continue
        defaut_option = l in ('0', '4') and l not in P.get('variantes', {})
        out.append(f"{l} = {n}" + (" (défaut de la chasse fixe)" if defaut_option else '' if d else f" (forme par défaut de ces recettes : {V.defaut(VAR, l)})"))
    out.append("chasse fixe : i j l f r t I J 1 A % # et les signes du code ont la forme de l'option (opt_chasse_fixe.py) ; "
               "les variantes de l I t 1 ne s'y appliquent pas")
    return out


def _etendue(g):
    import build as B
    from pen import flat
    xs = [p[0] for c in B.contours_of(g, {}) for p in flat(c, 6)]
    return (max(xs)-min(xs)) if xs else 0.0


def _naturelles(Q, R, w):
    """{glyphe: (largeur d'encre naturelle, casse)} au master droit d'épaisseur w (mis en cache)."""
    k = (_cle(Q), getattr(R, '__name__', ''), round(w, 6))
    if k not in _CACHE:
        if len(_CACHE) > 400: _CACHE.clear()
        C = R.Ctx(Q, w, 0.0); gl = R.build_glyphs(C)
        _CACHE[k] = {n: (_etendue(g), g.case) for n, g in gl.items()}
    return _CACHE[k]


def _facteurs_a(Q, nat, w, wtrait):
    """{glyphe: facteur de resserrement du squelette} à l'épaisseur w, pour les glyphes plus larges que leur cible."""
    out = {}
    for n, (N, case) in nat.items():
        if case == 'mark' or n == '.notdef' or N <= 0: continue
        T = cible(Q, N, case, w, n)
        if N-T < 0.5: continue
        ws = wtrait*(Q.get('cap_ratio', 1.08) if case in ('uc', 'fig') else 1.0)
        out[n] = max(0.2, (T-ws)/max(N-ws, 1.0))
    return out


def facteurs(Q, R, w):
    """Les facteurs de resserrement à l'épaisseur w : calculés exactement à chaque graisse du style (chaque master),
    puis LINÉAIRES entre deux masters voisins. Une position resserrée vaut alors facteur × (fonction linéaire de w) :
    presque droite entre deux masters, la police s'interpole comme le dessin direct (FIDÉLITÉ). Une loi recalculée à
    chaque graisse ferait des coudes entre deux masters ; une seule droite du plus maigre au plus gras resserrerait
    trop les graisses du milieu."""
    ws = sorted(Q['weights'].values())

    def au_master(we):
        f = _facteurs_a(Q, {n: v for n, v in _naturelles(Q, R, we).items() if n not in ALLEGEES}, we, we)
        for k in sorted(set(ALLEGEES.values())):
            lam = allegement(Q, we, k)
            f.update(_facteurs_a(Q, {n: v for n, v in _naturelles(Q, R, lam*we).items() if ALLEGEES.get(n) == k}, we, lam*we))
        return f
    i = max(0, min(len(ws)-2, sum(1 for x in ws if x <= w)-1))
    wa, wb = ws[i], ws[i+1]; fa, fb = au_master(wa), au_master(wb)
    t = (w-wa)/((wb-wa) or 1.0)
    return {n: max(0.2, fa.get(n, 1.0)+(fb.get(n, 1.0)-fa.get(n, 1.0))*t) for n in set(fa) | set(fb)}


def _non_resserrables(Q):
    """Recettes qui repassent elles-mêmes de l'espace final à l'espace droit (elles défont la pente à la main) : un
    resserrement du squelette s'y appliquerait deux fois. Le y à queue courbe de sans et de course."""
    v = Q.get('variantes', {})
    return {'y'} if v.get('y') == 'queue-courbe' else set()


def _but(items, bout, x, s):
    """Le but d'un bras de course.path, rapproché du bout de son arc pour qu'il tombe juste une fois resserré."""
    if x is None or not items or items[bout][0] != 'A': return x
    from pen import super_arc, KC
    it = items[bout]
    Q_ = super_arc(it[1], it[2], it[3], it[4], it[7] if len(it) > 7 and it[7] else KC, it[5], it[6])
    px = Q_[0][0][0] if bout == 0 else Q_[-1][3][0]
    return px+s*(x-px)


def _tracer(Q, R, w, slant, fac):
    """Trace les recettes ; le squelette de chaque glyphe nommé dans fac est resserré (x -> facteur·x) AVANT la pente
    et la plume : les traits gardent leur épaisseur. Rend (contexte, glyphes, état) ; état['fac'] se vide après les
    recettes, pour que les glyphes ajoutés ensuite (lettres remplies, signes) soient tracés tels quels."""
    C = R.Ctx(Q, w, slant)
    tf0, glyph0 = C.tf, C.glyph
    etat = {'s': 1.0, 'fac': fac}

    def tf(p):
        s = etat['s']
        return tf0((s*p[0], p[1])) if s != 1.0 else tf0(p)

    def glyph(name, *a, **k):
        s = etat['s'] = etat['fac'].get(name, 1.0)
        g = glyph0(name, *a, **k)
        if s != 1.0 and hasattr(g, 'zig_solve'):
            # course.py (M, N) relit les largeurs de plat que rend zig_solve — en espace final — et les repose comme des
            # cotes de l'espace droit : on les y remet (÷ facteur), sinon les fûts du M et du N ne sont plus d'aplomb.
            zs = g.zig_solve
            g.zig_solve = lambda pts, w_, *a_, **k_: (lambda r_: (r_[0], [f_/s for f_ in r_[1]]))(zs(pts, w_, *a_, **k_))
        if s != 1.0 and hasattr(g, 'path'):
            # course.py : un bras (t0, t1 de path) a sa longueur calculée dans l'espace droit, puis posée dans l'espace
            # final ; resserré, il serait trop long de 1/facteur. On rapproche son but du bout de l'arc d'autant.
            pa = g.path
            g.path = lambda items, w_=None, t0=None, t1=None, **k_: pa(items, w_, _but(items, 0, t0, s), _but(items, -1, t1, s), **k_)
        return g
    C.tf = tf; C.glyph = glyph
    gl = R.build_glyphs(C)
    etat['s'] = 1.0; etat['fac'] = {}
    return C, gl, etat


def master(P, R, w, slant):
    """(contexte, glyphes) d'un master en chasse fixe — appelé par build.raw_master à la place des recettes seules."""
    Q = _style(P); fam = famille(P)
    fac = facteurs(Q, R, w)
    for n in _non_resserrables(Q): fac.pop(n, None)
    C, gl, etat = _tracer(Q, R, w, slant, fac)
    for k in sorted(set(ALLEGEES.values())):                  # les lettres allégées : un trait de lam × w
        _, gl2, _ = _tracer(Q, R, allegement(Q, w, k)*w, slant, fac)
        for n, k_ in ALLEGEES.items():
            if k_ == k and n in gl2: gl[n] = gl2[n]
    C.chasse_fixe = dict(facteurs=fac, allegement=allegement(Q, w), cellule=cellule(Q), reperes=reperes(Q, w))
    C.chasse_fixe['etat'] = etat
    (_dessins_sans if fam == 'sans' else _dessins_course)(C, gl, fac)
    import signes_plus                                         # § ¶ £ … ¡ ¿ : les signes que la base ne dessine pas
    signes_plus.completer(C, gl)
    return C, gl


# ----------------------------------------------------------------------------- les chasses
def chasses(P, C, gl, topo, sp):
    """Chaque glyphe reçoit la chasse de la cellule (appelé à la fin de build.spacing). Un glyphe dessiné à sa place
    (g.cf_cellule) n'est pas déplacé. Les autres sont placés selon l'équilibre de leurs approches optiques, avec au
    moins une marge de chaque côté."""
    import build as B
    c = cellule(P); marge = reperes(P, C.w)['marge']
    fac = getattr(C, 'chasse_fixe', {}).get('facteurs', {})
    out = {}
    for n, g in gl.items():
        d = sp[n]
        cs = B.contours_of(g, topo)
        if not cs:
            out[n] = dict(dx=0.0, width=int(round(c)), ax=d['ax']); continue
        x0, _, x1, _ = B.bbox(cs)
        if getattr(g, 'cf_cellule', False):
            dx = 0.0
        else:
            lsb, rsb = x0+d['dx'], d['width']-(x1+d['dx'])
            libre = c-(x1-x0)
            r = max(lsb, 0.0)/(max(lsb, 0.0)+max(rsb, 0.0)) if max(lsb, 0.0)+max(rsb, 0.0) > 0 else 0.5
            m_ = min(marge, max(libre, 0.0)/2)
            dx = min(max(libre*r, m_), libre-m_)-x0
        # l'axe des accents : g.ax est une cote de l'espace droit, resserrée comme la lettre (sinon Ô, Ö débordent)
        k_ = fac.get(n, 1.0) if g.ax is not None and not getattr(g, 'cf_cellule', False) else 1.0
        out[n] = dict(dx=dx, width=int(round(c)), ax=None if d['ax'] is None else k_*(d['ax']-d['dx'])+dx)
    return out


def drapeaux(P, f):
    """La police se déclare à chasse fixe (build.main, après fontmake) : les logiciels qui cherchent une police de code
    (terminaux, éditeurs) la proposent alors."""
    c = int(round(cellule(P)))
    f['post'].isFixedPitch = 1
    f['OS/2'].panose.bFamilyType = 2; f['OS/2'].panose.bProportion = 9
    f['OS/2'].xAvgCharWidth = c; f['hhea'].advanceWidthMax = c


def controle(P, fins, kerns):
    """Contrôle CHASSE (check.py) : toutes les chasses valent la cellule, aucune paire n'est crénée, aucune encre ne sort
    de sa cellule. Rend une liste d'alertes (test, glyphe, où, message)."""
    import build as B
    c = int(round(cellule(P))); al = []
    for nom, fin in fins.items():
        autres = sorted({d['width'] for d in fin.values()} - {c})
        if autres:
            n = next(k for k, d in fin.items() if d['width'] != c)
            al.append(('CHASSE', n, nom, f'chasse de {fin[n]["width"]} u au lieu de la cellule ({c} u) ; autres chasses : {autres[:5]}'))
        for n, d in fin.items():
            if not d['cs']: continue
            x0, _, x1, _ = B.bbox(d['cs'])
            if x0 < -0.5 or x1 > c+0.5:
                al.append(('CHASSE', n, nom, f'l\'encre sort de la cellule ({x0:.0f} à {x1:.0f} u pour une cellule de {c} u) : '
                           'elle touchera la voisine'))
    for wg, k in kerns.items():
        if k:
            a, b = next(iter(k))
            al.append(('CHASSE', a+' '+b, str(wg), f'{len(k)} paire(s) crénée(s) : une police à chasse fixe ne crène pas'))
    return al


# ----------------------------------------------------------------------------- les dessins propres au code
def _cotes(C):
    """Les largeurs des lettres remplies, en parts de la cellule (et de ce que la cellule offre à cette graisse)."""
    r = C.chasse_fixe['reperes']
    return r['c'], r['K_lc'], r['K_uc'], r['M'], r['marge']


def _dessins_sans(C, gl, fac):
    """Lettres remplies et signes du code, à la plume ronde de la base `sans` : barres coupées droit, points ronds."""
    from pen import KC
    G = C.glyph; P = C.P
    w, W = C.w, C.W
    X, CAP, ASC, DSC, ov, ovc = C.X, C.CAP, C.ASC, C.DSC, C.ov, C.ovc
    sq, sqc = C.sq, C.sqc
    c, Klc, Kuc, M, marge = _cotes(C)
    top, bot = X+ov-w/2, -ov+w/2
    dd = P.get('dot', 1.15)*w; ydot = ASC-dd/2+ov*0.5            # le point du i de la base
    r = 62-0.12*C.dw+w/2                                       # le rayon du crochet du t et du j de la base
    axe = 0.5*CAP                                              # l'axe des signes des chiffres

    def place(g):
        g.cf_cellule = True
        return g

    # --- i, ı : un fût, un empattement de tête à gauche, une barre de pied ; le fût un peu à droite du milieu.
    xi = 0.535*c; hb = 0.5*Klc; ai = 0.40*Klc
    for name, uni in (('i', 0x69), ('dotlessi', 0x131)):
        g = place(G(name, uni))
        g.stem(xi, 0, X); g.bar(xi-ai, xi, X-w/2, hide='1'); g.bar(xi-hb, xi+hb, w/2)
        if name == 'i': g.dot(xi, ydot, dd/2)
    # --- j : l'empattement du i, un fût plus à droite (le crochet remplit la gauche de la cellule ; au fût du i, le j
    #     laissait un grand blanc devant la lettre suivante), le crochet de la base élargi vers la gauche.
    xj = 0.62*c; rxj = 0.26*c-0.1*w; cyj = DSC-ov+w/2+r
    g = place(G('j', 0x6A))
    g.stroke(g.sk().move(xj, X).line(xj, cyj).arc(xj-rxj, cyj, rxj, r, 0, -155), w, c0='h')
    g.bar(xj-ai, xj, X-w/2, hide='1'); g.dot(xj, ydot, dd/2)
    # --- l : empattement de tête à gauche, fût, queue : le pied du t de la base, élargi vers la droite.
    xl = 0.42*c; rxl = 0.27*c-0.18*w; cyl = bot+r
    g = place(G('l', 0x6C))
    g.stroke(g.sk().move(xl, ASC).line(xl, cyl).arc(xl+rxl, cyl, rxl, r, 180, 322), w, c0='h')
    g.bar(xl-ai, xl, ASC-w/2, hide='1')
    # --- f : fût un peu à gauche, crochet large, barre longue des deux côtés.
    xf = 0.40*c; rxf = 0.26*c-0.15*w; cyf = ASC+ov-w/2-r
    g = place(G('f', 0x66))
    g.stroke(g.sk().move(xf, 0).line(xf, cyf).arc(xf+rxf, cyf, rxf, r, 180, 40), w, c0='h')
    g.bar(0.15*c, 0.83*c, X-w/2)
    # --- t : fût à gauche, barre longue, pied élargi vers la droite.
    xt = 0.38*c; rxt = 0.24*c-0.12*w; ttop = X+(ASC-X)*0.6
    g = place(G('t', 0x74))
    g.stroke(g.sk().move(xt, ttop).line(xt, bot+r).arc(xt+rxt, bot+r, rxt, r, 180, 322), w, c0='h')
    g.bar(0.13*c, 0.80*c, X-w/2)
    # --- r : le fût et l'épaule de la base (même naissance), un bras plus large qui remplit la cellule à droite.
    c_n = C.cnt(262, 1.1); rxn = (w+c_n)/2; spring = top-1.15*rxn
    xr = 0.30*c; rxr = (0.84*c-xr-0.33*w)/1.74
    g = place(G('r', 0x72))
    g.stem(xr, 0, X); g.stroke(g.sk().move(xr, spring).arc(xr+rxr, spring, rxr, top-spring, 180, 42, sq), w, hide='0')
    _R_sans(C, gl, fac, W, CAP, sqc)
    # --- I : un fût entre deux barres.
    hI = 0.47*Kuc
    g = place(G('I', 0x49, 'uc', ax=0.5*c))
    g.stem(0.5*c, 0, CAP, W); g.bar(0.5*c-hI, 0.5*c+hI, CAP-W/2, W); g.bar(0.5*c-hI, 0.5*c+hI, W/2, W)
    # --- 1 : drapeau, fût, barre de pied.
    x1 = 0.55*c
    g = place(G('one', 0x31, 'fig'))
    from glyphs import TR
    st = g.stem(x1, 0, CAP, W)
    g.diag((x1-0.27*c-0.5*W, 0.68*CAP), 'l', TR(st), 'r', W, cb='perp')
    g.bar(x1-hI, x1+hI, W/2, W)

    # --- les signes du code
    pl = gl['parenleft']
    from build import bbox, contours_of
    _, py0, _, py1 = bbox(contours_of(pl, {}))                # ( [ { | ont la même étendue
    g = place(G('bar', 0x7C, 'punct')); g.stem(0.5*c, py0, py1)
    xb0, xb1 = 0.36*c, 0.70*c
    g = place(G('bracketleft', 0x5B, 'punct'))
    g.stem(xb0, py0, py1); g.bar(xb0, xb1, py1-w/2, hide='0'); g.bar(xb0, xb1, py0+w/2, hide='0')
    g = place(G('bracketright', 0x5D, 'punct'))
    g.stem(c-xb0, py0, py1); g.bar(c-xb1, c-xb0, py1-w/2, hide='1'); g.bar(c-xb1, c-xb0, py0+w/2, hide='1')
    _accolades(G, place, c, w, py0, py1, lambda g, p: 'v', KC)
    # < > : deux bras qui partagent leur pointe, sur l'axe des signes, coupés d'aplomb
    xa, xo = 0.20*c, 0.78*c; hh = 0.70*(xo-xa)
    g = place(G('less', 0x3C, 'punct')); g.zig([(xo, axe+hh), (xa, axe), (xo, axe-hh)], w, 'c', 'c', C.vdir)
    g = place(G('greater', 0x3E, 'punct')); g.zig([(c-xo, axe+hh), (c-xa, axe), (c-xo, axe-hh)], w, 'c', 'c', C.vdir)
    # \ : la barre oblique de la base, retournée
    g = G('backslash', 0x5C, 'punct', (0.15, 0.15)); g.diag((300+0.3*w, -120), 'r', (0, CAP+40), 'l', w)
    # _ : sous la ligne de base, long
    g = place(G('underscore', 0x5F, 'punct')); g.bar(0.10*c, 0.90*c, -0.10*X-w/2)
    _tilde(G, place, c, w, axe, CAP, lambda g, sk: g.stroke(sk, w), KC)
    # ^ : un chevron haut, sa pointe sur la capitale
    g = place(G('asciicircum', 0x5E, 'punct')); g.zig([(0.20*c, 0.50*CAP), (0.5*c, CAP), (0.80*c, 0.50*CAP)], w)
    _asterisque(G, place, c, w, axe, CAP)
    _lettre_A(G, place, C, c, W, CAP)
    _lettre_J(G, place, C, c, W, CAP, ovc)
    _dollar(G, gl, fac, W, CAP, ovc, lambda g, x, y0, y1, h: g.stem(x, y0, y1, W, hide=h))
    _pourcent(G, place, C, c, w, CAP, ovc, sqc, lambda g, a, b, ws: g.diag(a, 'c', b, 'c', ws))
    _diese(G, place, C, c, w, CAP, lambda g, a, b, ws: g.diag(a, 'c', b, 'c', ws), lambda g, x0, x1, y, ws: g.bar(x0, x1, y, ws))


def _accolades(G, place, c, w, y0, y1, coupe, k):
    """{ } : deux traits par accolade, du bout libre au nez, qui se recouvrent dans le nez (une petite pointe à plat, au
    milieu de la hauteur). Les angles sont des quarts d'ovale tangents : le squelette reste lisse. coupe(g, p) : la coupe
    d'un bout libre posé en p (d'aplomb à la plume ronde, coupe de vitesse dans la base course)."""
    ym = (y0+y1)/2; xn, xv, xr = 0.22*c, 0.45*c, 0.74*c
    rr = 0.08*c+0.5*w; rn = 0.06*c+0.5*w
    for name, uni, miroir in (('braceleft', 0x7B, False), ('braceright', 0x7D, True)):
        g = place(G(name, uni, 'punct'))
        if miroir: g.pre = lambda p: (c-p[0], p[1])
        hauts = g.sk().move(xr, y1-w/2).line(xv+rr, y1-w/2).arc(xv+rr, y1-w/2-rr, rr, rr, 90, 180, k) \
            .line(xv, ym+rn).arc(xv-rn, ym+rn, rn, rn, 0, -90, k).line(xn, ym)
        bas = g.sk().move(xn, ym).line(xv-rn, ym).arc(xv-rn, ym-rn, rn, rn, 90, 0, k) \
            .line(xv, y0+w/2+rr).arc(xv+rr, y0+w/2+rr, rr, rr, 180, 270, k).line(xr, y0+w/2)
        g.stroke(hauts, w, coupe(g, (xr, y1-w/2)), 'v'); g.stroke(bas, w, 'v', coupe(g, (xr, y0+w/2)))


def _tilde(G, place, c, w, axe, CAP, tracer, k):
    """~ : deux demi-ovales enchaînés (une vague), centrée sur l'axe des signes."""
    q = 0.20*c-0.25*w; hh = 0.09*CAP+0.20*w; xa = 0.5*c-q   # les bouts coupés d'équerre débordent d'un demi-trait
    g = place(G('asciitilde', 0x7E, 'punct'))
    tracer(g, g.sk().arc(xa, axe, q, hh, 160, 0, k).arc(xa+2*q, axe, q, hh, 180, 340, k))


def _asterisque(G, place, c, w, axe, CAP):
    """* : cinq branches qui partent du centre, centrées sur l'axe des signes (en code, c'est un opérateur). Cinq et
    non six : au trait des lettres, six branches se fondent en une tache au centre dès le gras."""
    R = 0.30*CAP; xc = 0.5*c
    g = place(G('asterisk', 0x2A, 'punct'))
    for a in (90.0, 162.0, 234.0, 306.0, 18.0):
        g.seg((xc, axe), (xc+R*math.cos(math.radians(a)), axe+R*math.sin(math.radians(a))), w)


def _lettre_A(G, place, C, c, W, CAP):
    """A : deux jambes qui partagent leur pointe (la même main que la base) sur toute la largeur d'une lettre large, et
    une barre plus basse que dans la base. Resserré avec sa barre à 0,28 capitale, le triangle du A se ferme en gras
    (deux jambes de 130 u dans 530 u) ; la barre descend quand le trait grossit (0,30 capitale − 0,6 trait), et le
    trait des jambes s'allège un peu (0,96 du fût en maigre, 0,90 en gras : une diagonale est plus fine qu'un fût)."""
    from pen import F
    r = C.chasse_fixe['reperes']; ws = W*(0.96-0.06*r['t'])
    WA = r['M']; x0 = 0.5*(c-WA)
    g = place(G('A', 0x41, 'uc', ('D', 'D'), ax=0.5*c))
    dl, dr = g.zig([(x0, 0), (0.5*c, CAP), (x0+WA, 0)], ws)
    yA = 0.30*CAP-0.6*ws
    g.seg(F((dl.xat(yA, 'c'), yA)), F((dr.xat(yA, 'c'), yA)), ws, dl.cline, dr.cline, hide='01')


def _lettre_J(G, place, C, c, W, CAP, ovc):
    """J : une capitale étroite, remplie comme les minuscules étroites : un bras de tête vers la gauche (comme l'I et le
    j), un fût à droite du milieu, un crochet qui revient loin à gauche. Calé sur ses approches, le J de la base restait
    collé à gauche de sa cellule et laissait un trou devant la lettre suivante (HIJ KLM)."""
    r = C.chasse_fixe['reperes']; xJ = 0.62*c; aJ = 0.47*r['K_uc']
    g = place(G('J', 0x4A, 'uc'))
    if hasattr(g, 'path'):                                 # course : crochet à plat, bras coupés en biais
        tc = math.tan(math.radians(C.P.get('cut_angle', 8.0))); ry = 0.20*CAP+0.2*W; rx = 0.20*c
        g.path([('M', xJ, CAP), ('L', xJ, W/2+ry), ('A', xJ-rx, W/2+ry, rx, ry, 0, -90)], W, c0='h', t1=0.16*c+0.5*W*tc)
        g.arm(xJ-aJ, xJ, CAP-W/2, W, 'l', hide='1')
    else:                                                  # sans : le crochet du J de la base, élargi
        rJ = (C.cnt(170, 0.6, True)+W)/2+W/2; botC = -ovc+W/2; rx = 0.26*c-0.15*W   # le bout du crochet reste dans la cellule
        g.stroke(g.sk().move(xJ, CAP).line(xJ, botC+rJ).arc(xJ-rx, botC+rJ, rx, rJ, 0, -160, C.sqc), W, c0='h')
        g.bar(xJ-aJ, xJ, CAP-W/2, W, hide='1')


def _R_sans(C, gl, fac, W, CAP, sqc):
    """R de la base sans, resserré comme les autres capitales, mais sa jambe part un peu plus loin du fût. Resserrée
    telle quelle, elle venait mordre sur le fût en gras (les traits gardent leur épaisseur quand le squelette se
    resserre) : on lui rend, dans l'espace final, l'écart (1 − facteur) × (demi-fût + demi-jambe)."""
    from glyphs import OVH
    s = fac.get('R', 1.0); etat = C.chasse_fixe['etat']
    if s == 1.0 or C.P.get('variantes', {}).get('R', 'jambe-droite') != 'jambe-droite': return
    etat['fac'] = {'R': s}                                   # la même compression que les recettes, pour ce glyphe
    try:
        ybP = 0.40*CAP; c_P = C.cnt(290, 0.77, True)+0.2*C.dW
        WR = W+c_P+W+0.25*W+25
        g = C.glyph('R', 0x52, 'uc', ('S', 'D')); st = g.stem(W/2, 0, CAP, W)
        y_top, y_bot = CAP-W/2, ybP+W/2
        ryb = (y_top-y_bot)/2; cyb = (y_top+y_bot)/2; R_ = 0.56*c_P+W/2; xc = W+c_P+W/2-R_
        sk = g.sk().moveF((st.xat(y_top, 'e')-OVH, y_top)).line(xc, y_top).arc(xc, cyb, R_, ryb, 90, -90, sqc) \
            .lineF((st.xat(y_bot, 'e')-OVH, y_bot))
        g.stroke(sk, W, c0='v', c1='v', hide='01')
        ecart = (1.0-s)*(W/2+0.6*W)/s                          # rendu dans l'espace droit : × s une fois tracé
        g.diag((WR, 0), 'r', (xc-0.05*R_+ecart, ybP+W/2), 'c', W, hide='1')
    finally:
        etat['fac'] = {}; etat['s'] = 1.0
    gl['R'] = g


def _pourcent(G, place, C, c, w, CAP, ovc, k, barre):
    """% : deux zéros dans les coins opposés de la place d'une lettre large, une barre raide qui passe entre eux par le
    centre. Côte à côte, deux zéros et une barre ne tiennent pas dans une cellule en gras : ils se croisent en hauteur,
    et le trait s'allège (0,92 du fût en maigre, 0,72 en gras ; 0,71 dans JetBrains Mono Bold)."""
    r = C.chasse_fixe['reperes']; ws = (0.92-0.20*r['t'])*w
    Wt = r['M']; x0 = 0.5*(c-Wt); Lz, Hz = 0.46*Wt, 0.48*CAP          # des zéros ovales : ronds, ils se liraient comme un point
    rx, ry = 0.5*(Lz-ws), 0.5*(Hz-ws)
    g = place(G('percent', 0x25, 'punct'))
    g.ring(x0+0.5*Lz, CAP+ovc-0.5*Hz, rx, ry, ws, k); g.ring(x0+Wt-0.5*Lz, -ovc+0.5*Hz, rx, ry, ws, k)
    dp = 0.40*CAP
    barre(g, (0.5*(c-dp), 0.0), (0.5*(c+dp), CAP), ws)


def _diese(G, place, C, c, w, CAP, fut, barre):
    """# : deux fûts penchés, deux barres de toute la largeur ; les fûts se redressent (pente 0,12 capitale au lieu de
    0,17) pour que le carreau du milieu garde un vrai blanc dans la cellule. Trait allégé comme m et @ (ALLEGEES)."""
    r = C.chasse_fixe['reperes']; ws = C.chasse_fixe['allegement']*w
    x0 = 0.5*(c-r['M']); pn = 0.12*CAP; en = 0.20*CAP+0.55*ws
    g = place(G('numbersign', 0x23, 'punct'))
    for xs in (0.5*(c-en-pn), 0.5*(c+en-pn)): fut(g, (xs, 0.0), (xs+pn, CAP), ws)
    for y in (0.5*(CAP-en), 0.5*(CAP+en)): barre(g, x0, c-x0, y, ws)


def _dollar(G, gl, fac, W, CAP, ovc, tige):
    """$ : le S de la police, et deux tiges qui sortent de son haut et de son bas (sans traverser la lettre)."""
    S = gl['S']; s = fac.get('S', 1.0)
    g = G('dollar', 0x24, 'punct', (0.6, 0.6), ax=S.ax)
    g.lines, g.curves, g.parts, g.skel = list(S.lines), list(S.curves), list(S.parts), list(S.skel)
    x = s*S.ax; topC, botC = CAP+ovc-W/2, -ovc+W/2
    tige(g, x, topC, CAP+0.12*CAP, '0'); tige(g, x, -0.12*CAP, botC, '1')


def _dessins_course(C, gl, fac):
    """Lettres remplies et signes du code, avec les outils de la base `course` : bras à plat coupés en biais (coupe de
    vitesse), points en parallélogramme, crochets qui finissent par un bras."""
    from pen import KC, unit
    G = C.glyph; P = C.P
    w, W, hw, hW = C.w, C.W, C.hw, C.hW
    X, CAP, ASC, DSC, ov, ovc = C.X, C.CAP, C.ASC, C.DSC, C.ov, C.ovc
    k, kc = C.k, C.kc
    c, Klc, Kuc, M, marge = _cotes(C)
    tc = math.tan(math.radians(P.get('cut_angle', 8.0)))
    top, bot = X+ov-w/2, -ov+w/2
    hd = 1.06*w+2; ld = 1.10*w+4; yd = ASC-hd/2                # le point du i de la base
    axe = 0.5*CAP

    def place(g):
        g.cf_cellule = True
        return g

    # --- i, ı : un fût, un empattement de tête (un bras à gauche), une barre de pied (un bras des deux côtés).
    xi = 0.535*c; hb = 0.5*Klc; ai = 0.40*Klc
    for name, uni in (('i', 0x69), ('dotlessi', 0x131)):
        g = place(G(name, uni))
        g.stem(xi, 0, X, w); g.arm(xi-ai, xi, X-w/2, w, 'l', hide='1'); g.arm(xi-hb, xi+hb, w/2, w, 'lr')
        if name == 'i': g.spot(xi, yd, ld, hd)
    # --- j : l'empattement du i, un fût plus à droite, un crochet à plat qui va loin à gauche.
    xj = 0.62*c; ry_j = 0.20*X+0.25*w; rx_j = 0.18*c
    g = place(G('j', 0x6A))
    g.path([('M', xj, X), ('L', xj, DSC+w/2+ry_j), ('A', xj-rx_j, DSC+w/2+ry_j, rx_j, ry_j, 0, -90)], c0='h',
           t1=0.14*c+0.5*w*tc)
    g.arm(xj-ai, xj, X-w/2, w, 'l', hide='1'); g.spot(xj, yd, ld, hd)
    # --- l : empattement de tête, fût, queue : le pied à plat de la base, qui file jusqu'au bord droit.
    xl = 0.40*c; ry_l = 0.15*X+0.2*w; rx_l = 0.16*c
    g = place(G('l', 0x6C))
    g.path([('M', xl, ASC), ('L', xl, w/2+ry_l), ('A', xl+rx_l, w/2+ry_l, rx_l, ry_l, 180, 270)], c0='h', t1=0.86*c-0.5*w*tc)
    g.arm(xl-ai, xl, ASC-w/2, w, 'l', hide='1')
    # --- f : fût, crochet à plat vers la droite, barre longue des deux côtés.
    xf = 0.40*c; ry_f = 0.17*X+0.2*w; rx_f = 0.16*c
    g = place(G('f', 0x66))
    g.path([('M', xf, 0), ('L', xf, ASC-w/2-ry_f), ('A', xf+rx_f, ASC-w/2-ry_f, rx_f, ry_f, 180, 90)], c0='h',
           t1=0.84*c-0.5*w*tc)
    g.arm(0.15*c, 0.83*c, X-w/2, w, 'lr')
    # --- t : biseau de tête, fût, pied à plat vers la droite, barre longue.
    xt = 0.38*c; y_t = X+0.6*(ASC-X); ry_t = 0.17*X+0.2*w; rx_t = 0.16*c
    g = place(G('t', 0x74))
    g.path([('M', xt, y_t), ('L', xt, w/2+ry_t), ('A', xt+rx_t, w/2+ry_t, rx_t, ry_t, 180, 270)],
           c0=(g.f((xt+hw, y_t)), unit((1.0, 0.42))), t1=0.82*c-0.5*w*tc)
    g.arm(0.13*c, 0.80*c, X-w/2, w, 'lr')
    # --- r : fût et arche pincée de la base ; le bras à plat file jusqu'au bord droit.
    ry_a = 0.44*X; cy_a = top-ry_a; dj = 0.10*w
    xr = 0.28*c; rx_ = 0.20*c
    JQ = dict(wq={0: w, 90: w, 180: C.joint*w, 270: w}, p=C.jp, oval=False)
    g = place(G('r', 0x72))
    g.stem(xr, 0, X, w)
    g.path([('A', xr+dj+rx_, cy_a, rx_, ry_a, 180, 90, k, JQ)], t1=0.84*c-0.5*w*tc, hide='0')
    # --- I : un fût entre deux bras.
    hI = 0.47*Kuc
    g = place(G('I', 0x49, 'uc', ax=0.5*c))
    g.stem(0.5*c, 0, CAP, W); g.arm(0.5*c-hI, 0.5*c+hI, CAP-W/2, W, 'lr'); g.arm(0.5*c-hI, 0.5*c+hI, W/2, W, 'lr')
    # --- 1 : le biseau de la base (du bout du drapeau au coin droit du fût), le fût, un bras de pied.
    x1 = 0.55*c
    g = place(G('one', 0x31, 'fig'))
    e0, e1 = (x1-0.27*c-0.3*W, 0.70*CAP), (x1+hW, CAP)
    edge = (g.f(e0), unit((g.f(e1)[0]-g.f(e0)[0], g.f(e1)[1]-g.f(e0)[1])))
    g.band(e0, e1, 0.92*W, 'R', 'perp', ('v', x1), hide='1')
    g.seg((x1, 0), (x1, CAP), W, 'h', edge)
    g.arm(x1-hI, x1+hI, W/2, W, 'lr')

    # --- les signes du code
    from build import bbox, contours_of
    _, py0, _, py1 = bbox(contours_of(gl['parenleft'], {}))   # ( [ { | ont la même étendue
    g = place(G('bar', 0x7C, 'punct')); g.stem(0.5*c, py0, py1, w)
    xb0, xb1 = 0.36*c, 0.70*c
    g = place(G('bracketleft', 0x5B, 'punct'))
    g.stem(xb0, py0, py1, w); g.arm(xb0, xb1, py1-w/2, w, 'r', hide='0'); g.arm(xb0, xb1, py0+w/2, w, 'r', hide='0')
    g = place(G('bracketright', 0x5D, 'punct'))
    g.stem(c-xb0, py0, py1, w); g.arm(c-xb1, c-xb0, py1-w/2, w, 'l', hide='1'); g.arm(c-xb1, c-xb0, py0+w/2, w, 'l', hide='1')

    _accolades(G, place, c, w, py0, py1, lambda g, p: g.cutat(p), k)       # bouts libres : coupe de vitesse
    xa, xo = 0.20*c, 0.78*c; hh = 0.70*(xo-xa)
    g = place(G('less', 0x3C, 'punct')); g.zig([(xo, axe+hh), (xa, axe), (xo, axe-hh)], w, 'c', 'c', C.vdir)
    g = place(G('greater', 0x3E, 'punct')); g.zig([(c-xo, axe+hh), (c-xa, axe), (c-xo, axe-hh)], w, 'c', 'c', C.vdir)
    g = G('backslash', 0x5C, 'punct', (0.2, 0.2))
    g.diag((0.40*X+0.6*w, 0.4*DSC), 'r', (0, ASC), 'l', w, ('h', 0.4*DSC), ('h', ASC))
    g = place(G('underscore', 0x5F, 'punct')); g.arm(0.10*c, 0.90*c, -0.10*X-w/2, w, 'lr')
    _tilde(G, place, c, w, axe, CAP, lambda g, sk: g.stroke(sk, w), KC)
    g = place(G('asciicircum', 0x5E, 'punct')); g.zig([(0.20*c, 0.50*CAP), (0.5*c, CAP), (0.80*c, 0.50*CAP)], w)
    _asterisque(G, place, c, w, axe, CAP)
    _lettre_A(G, place, C, c, W, CAP)
    _lettre_J(G, place, C, c, W, CAP, ovc)
    _dollar(G, gl, fac, W, CAP, ovc, lambda g, x, y0, y1, h: g.stem(x, y0, y1, W, hide=h))
    _pourcent(G, place, C, c, w, CAP, ovc, kc, lambda g, a, b, ws: g.diag(a, 'c', b, 'c', ws, ('h', 0.0), ('h', CAP)))
    _diese(G, place, C, c, w, CAP, lambda g, a, b, ws: g.diag(a, 'c', b, 'c', ws, ('h', 0.0), ('h', CAP)),
           lambda g, x0, x1, y, ws: g.arm(x0, x1, y, ws, 'lr'))
