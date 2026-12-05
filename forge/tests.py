"""tests.py — les tests automatisés de la forge : chaque retour devenu règle a ici un test qui échoue si le défaut revient.

    python3 tests.py              tous les tests (trois à quatre minutes)
    python3 tests.py dent axe     seulement ceux dont le nom contient un de ces mots

Un test fait deux choses : il FABRIQUE le défaut (ou le cherche) et vérifie que la mesure le voit ; il vérifie que les
bases de la forge ne l'ont pas. Lance-les après avoir touché à pen.py, gestes.py, build.py, check.py ou à une recette
de base. Quand un défaut signalé devient une règle (guide 09), ajoute son test ici : une fonction `test_<nom>` qui lève
AssertionError avec une phrase disant ce qui ne va pas. Les tests ne remplacent pas check.py (qui contrôle UNE police) :
ils contrôlent que les contrôles et les bases tiennent toujours.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
from style import charger
from pen import Sk, flat, KC
import build as B

ICI = os.path.dirname(os.path.abspath(__file__))
BASES = ('sans.json', 'sillage-texte.json', 'faste.json', 'encre.json', 'roseau.json')    # une par module de recettes
_cache = {}


def master(style, quoi):
    """(contexte, glyphes) d'un style à sa graisse la plus maigre ('maigre'), par défaut ('defaut') ou la plus grasse ('gras')."""
    if (style, quoi) not in _cache:
        P = charger(os.path.join(ICI, style)); ws = sorted(P['weights'].values())
        w = {'maigre': ws[0], 'gras': ws[-1], 'defaut': B.stroke_at(P, P['default_wght'])}[quoi]
        _cache[(style, quoi)] = (P,)+tuple(B.raw_master(P, w, 0.0))
    return _cache[(style, quoi)]


def boite(g):
    pts = [p for c in B.contours_of(g, {}) for p in flat(c, 6)]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)


# ------------------------------------------------------------------ DENT : un trait coupé dans son repli (règle 34)
def test_dent_trait_coupe_dans_son_repli():
    import dents as D
    from gestes import NibStroke
    P, C, gl = master('roseau.json', 'gras')
    trait = lambda fin: NibStroke(Sk().arc(231, 250, 196, 230, 14, fin, KC), C.nib).contours
    vu = {fin: any(D.dent(c) for c in trait(fin)) for fin in (318, 328, 346)}
    assert not vu[318], "un trait de bec arrêté AU délié (318°) ne doit pas avoir de dent"
    assert vu[328], "un trait de bec arrêté dix degrés après son délié (328°) a une dent : la mesure ne la voit plus"
    assert not vu[346], "un trait de bec arrêté franchement après son délié (346°) ne doit pas avoir de dent"


def test_dent_aucune_dans_les_bases():
    import dents as D
    for style in BASES:
        res = D.du_style(charger(os.path.join(ICI, style)))
        assert not res, f"{style} : dent(s) sur {' '.join(sorted({n for n, _, _ in res}))} — python3 dents.py {style}"


# ------------------------------------------------------------------ AXE DES SIGNES (règle 27) et trait d'union bas de casse
def test_axe_des_signes():
    for style in BASES:
        P, C, gl = master(style, 'defaut')
        cy = lambda n: 0.5*(boite(gl[n])[1]+boite(gl[n])[3])
        axe = cy('plus'); cap = boite(gl['H'])[3]
        assert abs(axe-0.5*cap) < 0.03*cap, f"{style} : le + est centré à {axe:.0f}, pas au milieu des chiffres ({0.5*cap:.0f})"
        for n in ('minus', 'equal', 'multiply', 'hyphen', 'endash', 'emdash', 'numbersign'):
            assert abs(cy(n)-axe) < 0.03*cap, f"{style} : {n} est centré à {cy(n):.0f}, le + à {axe:.0f} — un seul axe pour les signes des chiffres"
        xh = boite(gl['x'])[3]
        assert abs(cy('hyphen.bdc')-0.5*xh) < 0.08*xh, f"{style} : hyphen.bdc ({cy('hyphen.bdc'):.0f}) n'est pas au milieu des minuscules ({0.5*xh:.0f})"


def test_hauteurs_mesure_et_option():
    """hauteurs.py lit où sont les signes (Calque, choix de la personne : tirets au milieu des minuscules, signes
    mathématiques à 0,55 x, point haut de : juste au-dessus du milieu) et --viser déplace un groupe vers un repère
    sur une copie, pour montrer une option."""
    import tempfile, hauteurs as Ht
    ttf = os.path.join(ICI, 'polices/v0.3-alpha/la-forge/claude-opus-5-5/Calque[slnt,wght].ttf')
    f, R, L, case, calt = Ht.mesurer(ttf)
    d = {l[0]: l for l in L if 'case' not in l[1]}
    assert abs(d['-'][5]-R['x/2']) < 3, f"trait d'union de Calque à {d['-'][5]:.0f}, le milieu des minuscules à {R['x/2']:.0f}"
    assert abs(d['+'][5]-0.55*R['x']) < 3, f"+ de Calque à {d['+'][5]:.0f}, l'axe choisi par la personne à {0.55*R['x']:.0f} (0,55 x)"
    assert abs(d['–'][5]-R['x/2']) < 3, f"– de Calque à {d['–'][5]:.0f}, le milieu des minuscules à {R['x/2']:.0f}"
    assert d[':'][6].startswith('point haut 277'), f"point haut du deux-points de Calque : {d[':'][6]}"
    copie = Ht.viser(ttf, '+<@x/2 ; :^x', os.path.join(tempfile.mkdtemp(), 'v.ttf'))
    f2, R2, L2, _, _ = Ht.mesurer(copie); d2 = {l[0]: l for l in L2 if 'case' not in l[1]}
    assert abs(d2['+'][5]-R2['x/2']) < 3 and abs(d2['<'][5]-R2['x/2']) < 3, "--viser n'a pas centré + et < sur x/2"
    assert d2[':'][6].endswith(f"–{R2['x']:.0f}"), f"--viser n'a pas posé le haut du point de : sur x : {d2[':'][6]}"
    assert abs(d2['-'][5]-d['-'][5]) < 1, "--viser a bougé un signe qui n'était pas dans la consigne"


def test_trait_d_union_apres_une_minuscule():
    for style in BASES:
        P = charger(os.path.join(ICI, style)); fea = B.features_fea(P, None)
        assert "hyphen' by hyphen.bdc;" in fea, f"{style} : la règle « trait d'union après une minuscule » (APRES) n'est plus écrite dans calt"
        ap = dict((s_, set(dr)) for s_, dr, _ in B.apres(P))
        manque = [c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in ap.get('hyphen', ())]
        assert not manque, f"{style} : APRES n'a pas les minuscules {' '.join(manque)}"
        assert 'eacute' in ap['hyphen'], f"{style} : les lettres accentuées ne suivent plus leur lettre de base dans APRES"


# ------------------------------------------------------------------ AMPLITUDE (règle 29) : le bas du e revient autant en gras
def test_amplitude_du_e():
    import proportions as Pr
    for style in BASES:
        P, Cm, m = master(style, 'maigre'); _, Cg, g = master(style, 'gras')
        ws = sorted(P['weights'].values())
        a, b = Pr.retours(m['e'], ws[0]), Pr.retours(g['e'], ws[-1])
        assert a and b and abs(a[0]-b[0]) < 0.08, (f"{style} : le bas du e revient à {100*a[0]:.0f} % de la largeur en maigre et à "
                                                   f"{100*b[0]:.0f} % en gras — une courbe ouverte garde son amplitude")


# ------------------------------------------------------------------ VARIANTES : la forme par défaut est la première déclarée
def test_variantes_declarees():
    import variantes
    for style in BASES:
        P = charger(os.path.join(ICI, style)); R = B.recipes(P)
        for lettre, formes in getattr(R, 'VARIANTES', {}).items():
            assert len(formes) >= 2, f"{style} : la variante de {lettre} n'a qu'une forme"
            for nom in list(formes)[1:]:
                Q = dict(P); Q['variantes'] = dict(P.get('variantes', {}), **{lettre: nom})
                C, gl = B.raw_master(Q, B.stroke_at(Q, Q['default_wght']), 0.0)
                assert gl, f"{style} : la variante {lettre}={nom} ne se dessine pas"


# ------------------------------------------------------------------ FONCTIONS à la demande (onum, ssXX)
def test_fonctions_a_la_demande():
    P = charger(os.path.join(ICI, 'sans.json')); R = B.recipes(P)
    assert not B.fonctions(P), "sans.json : une base ne déclare pas de FONCTIONS (elles sont propres à une police)"
    R.FONCTIONS = {'onum': [(c, c+'.onum') for c in B.CHIFFRES]}
    try:
        fea = B.features_fea(P, None)
        assert 'feature onum {' in fea and 'sub zero by zero.onum;' in fea, "FONCTIONS : la fonction onum n'est pas écrite"
        assert B.cotes(P).get('one.onum') == ('one', 'one'), "FONCTIONS : un chiffre elzévirien n'a pas les côtés de son chiffre"
    finally:
        del R.FONCTIONS


# ------------------------------------------------------------------ BASE MODULAIRE (modulaire.py, trame.py) : des modules sur une grille
MODULAIRES = ('trame.json', 'essai-trame-rond.json', 'essai-trame-arrondi.json')     # carré, rond, carré aux coins arrondis


def _check_muet(P):
    import io, contextlib, check as K
    with contextlib.redirect_stdout(io.StringIO()):
        return K.run(P)[0]


def test_modulaire_tests_communs():
    """Les tests que passent toutes les bases (axe des signes, trait d'union, variantes, dents, amplitude du e), sur la
    base modulaire — sans toucher à BASES, que d'autres chantiers modifient aussi."""
    global BASES
    avant = BASES
    try:
        BASES = ('trame.json',)
        for t in (test_axe_des_signes, test_trait_d_union_apres_une_minuscule, test_variantes_declarees,
                  test_dent_aucune_dans_les_bases, test_amplitude_du_e):
            t()
    finally:
        BASES = avant


def test_modulaire_topologie_de_la_grille():
    import modulaire as M
    lire = lambda d: {(len(d)-1-i, j) for i, l in enumerate(d) for j, c in enumerate(l) if c == '#'}
    assert M.topologie(lire(['.###.', '#...#', '#...#', '.###.'])) == (1, 1), "un anneau à biseaux : un morceau (les coins se touchent), un trou"
    assert M.topologie(lire(['.#.', '#.#', '.#.'])) == (1, 1), "un losange de quatre modules ferme son œil (blanc compté par les côtés)"
    assert M.topologie(lire(['#..', '.#.', '..#'])) == (1, 0), "un escalier à 45° est UN trait"
    assert M.topologie(lire(['#', '.', '#'])) == (2, 0), "le i : deux morceaux"


def test_modulaire_la_graisse_est_la_taille_du_module():
    """Même structure de contours à toutes les graisses (un contour par case pleine) ; en maigre des modules séparés,
    au plus gras la forme de la grille (les modules se touchent : des traits pleins)."""
    import check as K, modulaire as M
    for style in MODULAIRES:
        P, Cm, m = master(style, 'maigre'); _, Cg, g = master(style, 'gras')
        assert Cm.w < Cm.c < Cg.w, f"{style} : le module doit être plus petit que la cellule en maigre, plus grand au plus gras"
        for n in m:
            sm = [[x[0] for x in sg] for _, sg in B.contours_of(m[n], {})]
            assert sm == [[x[0] for x in sg] for _, sg in B.contours_of(g[n], {})], f"{style} : {n} n'a pas les mêmes points en maigre et en gras"
            assert len(sm) == len(m[n].cases), f"{style} : {n} n'a pas un contour par case pleine"
            if not m[n].cases: continue
            om, hm = K.union(B.contours_of(m[n], {})); og, hg = K.union(B.contours_of(g[n], {}))
            assert (len(om), len(hm)) == (len(m[n].cases), 0), f"{style} : en maigre, les modules de {n} se touchent"
            assert (len(og), len(hg)) == M.topologie(g[n].cases), f"{style} : au plus gras, {n} n'a pas la forme de sa grille"


def test_modulaire_controles_de_la_grille():
    """La base passe ; un défaut fabriqué est vu par le contrôle de la grille qui le concerne."""
    import trame as T
    P = charger(os.path.join(ICI, 'trame.json'))
    assert not _check_muet(P), "trame.json : des alertes (python3 check.py trame.json)"
    orig = T.build_glyphs

    def casse(C):
        gl = orig(C); G = C.glyph
        G('e', 0x65, ".###. #...# ##### #...# .###.".replace(' ', '\n'))          # e fermé : deux trous
        G('n', 0x6E, "####. #...# #...# #...# #...#".replace(' ', '\n'), bas=1)   # n décollé de la ligne
        gl['o'].curves.append(C.module(1.5*C.cw, 0.5*C.c, ['j']*4))               # deux modules dans la même case
        return gl
    T.build_glyphs = casse
    try: vus = {(a[0], a[1]) for a in _check_muet(P)}
    finally: T.build_glyphs = orig
    for k in (('FORME', 'e'), ('REPÈRE', 'n'), ('GRILLE', 'o')):
        assert k in vus, f"le contrôle {k[0]} ne voit plus le défaut fabriqué sur {k[1]} : {sorted(vus)}"
    Q = dict(P, weights={"300": 50, "400": 60, "500": 70, "600": 78, "700": 86})          # au plus gras, plus petit que la cellule
    assert any(a[0] == 'MORCEAUX' for a in _check_muet(Q)), "MORCEAUX ne voit plus des modules qui ne se touchent pas au plus gras"


def test_modulaire_chasses_et_crenage_sur_la_grille():
    """Toute chasse et tout crénage sont des cases entières ; entre deux lettres, une case vide au moins (î après l, j après g)."""
    import modulaire as M
    P = charger(os.path.join(ICI, 'trame.json'))
    ms, fins, kerns, topo, bad, raw = B.family(P)
    C = raw[ms[-1]['name']][0]; fin = fins[ms[-1]['name']]; k = kerns[ms[-1]['wght']]
    assert all(d['width'] % C.cw == 0 for d in fin.values()), "une chasse ne tombe pas sur la grille"
    assert all(v % C.cw == 0 for v in k.values()), "un crénage ne tombe pas sur la grille"
    assert k.get(('l', 'icircumflex'), 0) > 0 and k.get(('g', 'j'), 0) > 0, "le crénage n'écarte plus î après l ni j après g"
    assert k.get(('T', 'o'), 0) < 0, "le crénage ne resserre plus T o"
    for L, R in (('l', 'icircumflex'), ('g', 'j'), ('T', 'o'), ('L', 'T'), ('f', 'i')):
        a = M.cases_de(fin[L]['cs'], C, 0.5*C.cw)
        b = {(i, j+round((fin[L]['width']+k.get((L, R), 0))/C.cw)) for i, j in M.cases_de(fin[R]['cs'], C, 0.5*C.cw)}
        assert not any(abs(i-i2) <= 1 and abs(j-j2) <= 1 for i, j in a for i2, j2 in b), f"{L} {R} : deux modules se touchent"


def test_modulaire_crochets_inertes_pour_les_autres_bases():
    """Les crochets de build.py et check.py ne s'ouvrent que pour une base qui fournit approche, crenage, controles."""
    import nouveau
    for style in BASES:
        R = B.recipes(charger(os.path.join(ICI, style)))
        assert not any(hasattr(R, f) for f in ('approche', 'crenage', 'controles')), f"{style} : un crochet de la base modulaire s'est ouvert"
    assert nouveau.BASES['modulaire']['style'] == 'trame.json', "nouveau.py ne propose plus la base modulaire"
# ------------------------------------------------------------------ CHASSE FIXE (opt_chasse_fixe.py) : une police de code
def test_chasse_fixe():
    """L'option "chasse_fixe" sur sans et course : toutes les chasses valent la cellule, aucune paire n'est crénée,
    aucune encre ne sort de sa cellule, et le contrôle CHASSE voit une chasse, une encre ou un crénage fabriqués de
    travers ; l I 1 | ont quatre silhouettes ; le m garde deux contre-formes ouvertes au plus gras ; le trait d'union
    reste au niveau du moins ; la police se déclare à chasse fixe. Sans la clé, une base ne passe pas par le module."""
    import types, opt_chasse_fixe as CF, analyse as A
    from pen import flat
    for style in ('sans.json', 'sillage-texte.json'):
        P = charger(os.path.join(ICI, style))
        assert not CF.actif(P), f"{style} : une base ne déclare pas la chasse fixe"
        gl_ = master(style, 'defaut')[2]                # (les signes du code viennent alors de signes_plus.py, pas du module)
        assert not any(getattr(g_, 'cf_cellule', False) for g_ in gl_.values()), f"{style} : sans la clé, le module de chasse fixe a tracé des signes"
        cles = sorted(P['weights'], key=int); ext = (cles[0], cles[-1])          # deux masters : le plus maigre, le plus gras
        Q = dict(P, chasse_fixe=True, cellule=600, slant_max=0, weights={k: P['weights'][k] for k in ext}, default_wght=int(ext[0]))
        ms, fins, kerns, topo, bad, raw = B.family(Q)
        chasses = {d['width'] for fin in fins.values() for d in fin.values()}
        assert chasses == {600}, f"{style} en chasse fixe : chasses {sorted(chasses)[:6]}, la cellule vaut 600"
        assert not any(kerns.values()), f"{style} en chasse fixe : des paires sont crénées"
        assert not B.apres(Q), f"{style} en chasse fixe : le trait d'union d'une police de code reste au niveau du moins"
        al = CF.controle(Q, fins, kerns)
        assert not al, f"{style} en chasse fixe : {al[:2]}"
        # le contrôle voit les défauts qu'on lui fabrique
        n0 = ms[0]['name']; faux = dict(fins); faux[n0] = dict(fins[n0])
        faux[n0]['n'] = dict(faux[n0]['n'], width=610)
        faux[n0]['m'] = dict(faux[n0]['m'], cs=B.mv(faux[n0]['m']['cs'], 120))
        vu = {(t, n) for t, n, _, _ in CF.controle(Q, faux, {ms[0]['wght']: {('f', 'i'): 10}})}
        for n in ('n', 'm', 'f i'):
            assert ('CHASSE', n) in vu, f"le contrôle CHASSE ne voit plus le défaut fabriqué sur « {n} » ({sorted(vu)})"
        # l I 1 | : ce qui dépasse du fût en tête et au pied, à gauche et à droite (en fûts), au plus gras
        gras = fins[ms[-1]['name']]

        def debords(n):
            polys = [flat(c, 10) for c in gras[n]['cs']]; ys = [p[1] for q in polys for p in q]; y0, H = min(ys), max(ys)-min(ys)
            mil = max(A.runs(polys, y0+0.5*H, 1), key=lambda r: r[1]-r[0]); ft = mil[1]-mil[0]; out = []
            for za, zb in ((0.66, 0.99), (0.01, 0.14)):
                rs = [r for k in range(9) for r in A.runs(polys, y0+(za+(zb-za)*k/8.0)*H, 1)]
                out += [(mil[0]-min(r[0] for r in rs))/ft, (max(r[1] for r in rs)-mil[1])/ft]
            return out
        sil = {n: debords(n) for n in ('l', 'I', 'one', 'bar')}
        for i, a in enumerate(sil):
            for b in list(sil)[i+1:]:
                assert max(abs(x-y) for x, y in zip(sil[a], sil[b])) >= 0.25, f"{style} en chasse fixe : {a} et {b} ont la même silhouette"
        # le m au plus gras : deux contre-formes ouvertes, d'au moins un demi-fût
        rr = A.runs([flat(c, 10) for c in gras['m']['cs']], 0.30*Q['xh'], 1)
        blancs = [b[0]-a[1] for a, b in zip(rr, rr[1:])]
        assert len(blancs) == 2 and min(blancs) >= 0.5*ms[-1]['w'], f"{style} en chasse fixe : contre-formes du m {blancs} au plus gras"
    f = {'post': types.SimpleNamespace(isFixedPitch=0), 'hhea': types.SimpleNamespace(advanceWidthMax=0),
         'OS/2': types.SimpleNamespace(xAvgCharWidth=0, panose=types.SimpleNamespace(bFamilyType=0, bProportion=0))}
    CF.drapeaux(dict(chasse_fixe=True, cellule=600), f)
    assert f['post'].isFixedPitch == 1 and f['OS/2'].panose.bProportion == 9, "la police ne se déclare plus à chasse fixe (post, panose)"
# ------------------------------------------------------------------ SQUELETTES : une autre charpente sur le même outil
SQUELETTES = (('lisiere.json', 'humaniste'), ('socle.json', 'grotesque'),
              ('essai-sans-humaniste.json', 'humaniste'), ('essai-sans-grotesque.json', 'grotesque'))


def _sq(style, sq=None, quoi='defaut'):
    """(P, C, glyphes) d'un style, avec éventuellement une autre clé "squelette" (None : celle du style)."""
    P = charger(os.path.join(ICI, style))
    if sq is not None: P = dict(P, squelette=sq)
    ws = sorted(P['weights'].values())
    w = {'maigre': ws[0], 'gras': ws[-1], 'defaut': B.stroke_at(P, P['default_wght'])}[quoi]
    return (P,)+tuple(B.raw_master(P, w, 0.0))


def _forme(g):
    import check as K
    return K.union(B.contours_of(g, {}), 12)


def _ouverture_droite(g):
    """Le plus grand blanc vertical dans la colonne à 90 % de la largeur d'une lettre ouverte à droite (c, C) : la
    distance entre ses deux bouts."""
    import analyse as A
    polys = [flat(c, 10) for c in B.contours_of(g, {})]
    xs = [p[0] for q in polys for p in q]; x0, x1 = min(xs), max(xs)
    col = A.runs(polys, x0+0.90*(x1-x0), 0)
    return max((b[0]-a[1] for a, b in zip(col, col[1:])), default=0.0)


def _coupe_horizontale(g, cx, cy, w):
    """Vrai si le contour de la lettre a, en haut à droite de (cx, cy), un bord HORIZONTAL d'au moins 0,8 trait : la coupe
    d'un bout de courbe à l'horizontale (une coupe perpendiculaire au trait est en biais à cet endroit)."""
    for c in B.contours_of(g, {}):
        pts = flat(c, 10)
        for a, b in zip(pts, pts[1:]+pts[:1]):
            if abs(a[1]-b[1]) < 0.02*w and abs(a[0]-b[0]) > 0.8*w and min(a[0], b[0]) > cx and a[1] > cy+0.2*w:
                return True
    return False


def test_squelette_sans_cle_rien_ne_bouge():
    """Sans la clé, ou avec "squelette": "geometrique", glyphs.py dessine EXACTEMENT les mêmes contours (la base ne bouge
    pas d'un point) ; avec une autre clé, il passe la main aux recettes du squelette ; un nom inconnu arrête tout, et une
    COPIE de glyphs.py ne change pas de charpente en silence."""
    import squelettes
    P, C, gl = _sq('sans.json')
    _, C2, gl2 = _sq('sans.json', 'geometrique')
    for n in gl:
        assert B.contours_of(gl[n], {}) == B.contours_of(gl2[n], {}), f'"squelette": "geometrique" a déplacé le glyphe {n} de la base sans'
    for sq, module in (('humaniste', 'sans_humaniste'), ('grotesque', 'sans_grotesque')):
        _, _, glk = _sq('sans.json', sq)
        _, gld = B.raw_master(dict(P, recipes=module), B.stroke_at(P, P['default_wght']), 0.0)
        assert sorted(glk) == sorted(gl), f'squelette {sq} : le jeu de glyphes n\'est pas celui de la base ({set(gl) ^ set(glk)})'
        for n in ('o', 'n', 'a', 'e', 'R', 'two'):
            assert B.contours_of(glk[n], {}) == B.contours_of(gld[n], {}), f'squelette {sq} : glyphs.py ne passe pas la main à {module}.py ({n})'
        assert B.contours_of(glk['o'], {}) != B.contours_of(gl['o'], {}), f'squelette {sq} : le o est celui de la base géométrique'
    try:
        _sq('sans.json', 'humanist'); assert False, 'un squelette inconnu ("humanist") est passé en silence'
    except squelettes.SqueletteInconnu as e:
        assert 'humaniste' in str(e), 'le message d\'un squelette inconnu ne donne pas les noms possibles'
    try:
        squelettes.charpente(dict(P, squelette='grotesque'), 'ma_police_recettes')
        assert False, 'une copie de glyphs.py a changé de charpente en silence'
    except squelettes.SqueletteInconnu as e:
        assert 'nouveau.py sans-grotesque' in str(e), 'le message pour une copie de glyphs.py ne dit pas quoi faire'
    try:
        B.raw_master(dict(P, recipes='sans_humaniste', squelette='grotesque'), 72, 0.0)
        assert False, 'les recettes humanistes ont accepté "squelette": "grotesque"'
    except squelettes.SqueletteInconnu:
        pass


def test_squelette_humaniste():
    """Le squelette humaniste a ce que sa charpente promet : ovales tendus (le o plus haut que large, plus étroit que celui
    de la géométrique), ouvertures larges (le c plus ouvert), coupes en travers du trait (pas d'horizontale), a à deux
    étages, g à un étage ouvert (une seule contre-forme), largeurs variées (O bien plus large que E)."""
    _, _, geo = _sq('sans.json')
    for st, sq in SQUELETTES:
        if sq != 'humaniste': continue
        P, C, g = _sq(st)
        bx = boite(g['o']); hl = (bx[3]-bx[1])/(bx[2]-bx[0])
        bo = boite(geo['o']); hg = (bo[3]-bo[1])/(bo[2]-bo[0])
        assert hl > 1.12 and hl > hg+0.05, f'{st} : le o est {hl:.2f} fois plus haut que large (géométrique : {hg:.2f}) : ce n\'est pas un ovale tendu'
        assert _ouverture_droite(g['c']) > 1.15*_ouverture_droite(geo['c']), f'{st} : le c n\'est pas plus ouvert que celui de la base géométrique'
        cx = 0.5*(boite(g['c'])[0]+boite(g['c'])[2])
        assert not _coupe_horizontale(g['c'], cx, 0.5*P['xh'], C.w), f'{st} : le c humaniste finit par une coupe horizontale'
        assert len(_forme(g['a'])[1]) == 1 and len(_forme(g['g'])[1]) == 1, f'{st} : a ou g n\'ont pas une seule contre-forme fermée'
        ya = boite(g['a'])[3]
        assert ya > P['xh'], f'{st} : le a n\'a pas d\'épaule (deux étages) : il ne monte qu\'à {ya:.0f}'
        rO, rE = boite(g['O'])[2]-boite(g['O'])[0], boite(g['E'])[2]-boite(g['E'])[0]
        assert rO > 1.7*rE, f'{st} : O ({rO:.0f}) et E ({rE:.0f}) ont des largeurs trop proches pour une humaniste'


def test_squelette_grotesque():
    """Le squelette grotesque a ce que sa charpente promet : ouvertures fermées (le c plus fermé que celui de la
    géométrique), bouts des courbes coupés à l'horizontale (c, C), largeurs régulières (O moins de 1,45 fois E), R à
    jambe droite qui touche la ligne à droite, G à éperon (son coin bas droit sur la ligne), a à deux étages à queue."""
    import analyse as A
    _, _, geo = _sq('sans.json')
    for st, sq in SQUELETTES:
        if sq != 'grotesque': continue
        P, C, g = _sq(st)
        assert _ouverture_droite(g['c']) < 0.85*_ouverture_droite(geo['c']), f'{st} : le c n\'est pas plus fermé que celui de la base géométrique'
        for n, h, w_ in (('c', P['xh'], C.w), ('C', P['cap'], C.W)):
            cx = 0.5*(boite(g[n])[0]+boite(g[n])[2])
            assert _coupe_horizontale(g[n], cx, 0.5*h, w_), f'{st} : le bout du {n} n\'est pas coupé à l\'horizontale'
        rO, rE = boite(g['O'])[2]-boite(g['O'])[0], boite(g['E'])[2]-boite(g['E'])[0]
        assert rO < 1.45*rE, f'{st} : O ({rO:.0f}) bien plus large que E ({rE:.0f}) : les largeurs ne sont pas régulières'
        polys = [flat(c, 10) for c in B.contours_of(g['R'], {})]
        bas = A.runs(polys, 3.0, 1)
        assert bas and bas[-1][1] > boite(g['R'])[2]-0.12*C.W, f'{st} : la jambe du R ne touche pas la ligne à droite'
        polys = [flat(c, 10) for c in B.contours_of(g['G'], {})]
        bas, flanc = A.runs(polys, 3.0, 1), A.runs(polys, 0.3*P['cap'], 1)
        assert bas and bas[-1][1] > flanc[-1][1]-2.0, f'{st} : le G n\'a pas d\'éperon (rien sur la ligne sous son flanc droit)'
        polys = [flat(c, 10) for c in B.contours_of(g['a'], {})]
        mil = A.runs(polys, 0.5*P['xh'], 1); bas = A.runs(polys, 3.0, 1)
        assert bas[-1][1] > mil[-1][1]+0.25*C.w, f'{st} : le fût du a ne tourne pas vers la droite au pied (pas de queue)'


def test_squelettes_regles_des_bases():
    """Les squelettes tiennent les règles que tests.py garde sur les bases : axe des signes, amplitude du e, toutes les
    variantes de lettres dessinables (les mêmes noms que glyphs.py), aucune dent."""
    import importlib, proportions as Pr, dents as D, glyphs as R0, squelettes
    for st, sq in SQUELETTES:
        P, C, gl = _sq(st)
        cy = lambda n: 0.5*(boite(gl[n])[1]+boite(gl[n])[3])
        axe = cy('plus'); cap = boite(gl['H'])[3]
        for n in ('minus', 'equal', 'hyphen', 'endash'):
            assert abs(cy(n)-axe) < 0.03*cap, f'{st} : {n} n\'est pas sur l\'axe des signes'
        _, Cm, m = _sq(st, quoi='maigre'); _, Cg, g = _sq(st, quoi='gras')
        ws = sorted(P['weights'].values())
        a, b = Pr.retours(m['e'], ws[0]), Pr.retours(g['e'], ws[-1])
        assert a and b and abs(a[0]-b[0]) < 0.08, f'{st} : le bas du e revient à {100*a[0]:.0f} % en maigre, {100*b[0]:.0f} % en gras'
        RS = importlib.import_module(squelettes.SQUELETTES[sq][0])
        assert {l: list(f) for l, f in RS.VARIANTES.items()} == {l: list(f) for l, f in R0.VARIANTES.items()}, \
            f'{st} : les variantes du squelette {sq} n\'ont pas les lettres et les noms de glyphs.py'
        if st.startswith('essai'): continue
        for lettre, formes in RS.VARIANTES.items():
            for nom in formes:
                Q = dict(P, variantes=dict(P.get('variantes', {}), **{lettre: nom}))
                for w in (ws[0], ws[-1]):
                    assert B.raw_master(Q, w, 0.0)[1], f'{st} : la variante {lettre}={nom} ne se dessine pas'
        res = D.du_style(P)
        assert not res, f"{st} : dent(s) sur {' '.join(sorted({n for n, _, _ in res}))}"


# ------------------------------------------------------------------ PROFIL (profil.py) : le trait incisé, base « incise » (Linteau)
def _traces(style, quoi, **reglages):
    """(contexte, [(glyphe, trait)]) : les traits tracés au profil d'un style, à sa graisse la plus maigre ou la plus
    grasse, avec d'autres réglages au besoin (evase=1.0…)."""
    P = dict(charger(os.path.join(ICI, style)), **reglages); ws = sorted(P['weights'].values())
    C, gl = B.raw_master(P, {'maigre': ws[0], 'gras': ws[-1]}[quoi], 0.0)
    return C, [(n, tr) for n, g in gl.items() for tr in g.__dict__.get('traces', [])]


def _fut(prof, w, libre='01', L=600.0):
    from profil import trait
    return trait([('L', (0.0, 0.0), (0.0, L))], w, prof, libre, ((0.0, 0.0), (1.0, 0.0)), ((0.0, L), (1.0, 0.0)), droit=True)


def test_profil_evasement_nul():
    """La clé "evase" à 0 : chaque trait a la même largeur tout du long — fûts, barres, diagonales, courbes, points —,
    dans toute la base incise ; et le fût tracé a ses deux bords droits, à une demi-largeur de l'axe."""
    from profil import Profil
    tr = _fut(Profil(evase=0.0, creux=0.0), 80.0)
    xs = [p[0] for s_ in tr.R+tr.L for p in s_[1:]]
    assert all(abs(abs(x)-40.0) < 1e-6 for x in xs), f"évasement nul : les bords du fût ne sont pas à ±40 u ({sorted(set(round(x, 2) for x in xs))})"
    for quoi in ('maigre', 'gras'):
        C, trs = _traces('linteau.json', quoi, evase=0.0)
        assert trs, "linteau.json : aucun trait tracé au profil"
        for n, tr in trs:
            if tr.effile: continue                                  # la virgule s'affine exprès : sa loi n'est pas le profil
            ws_ = [tr.largeur(j, t) for j in range(len(tr.axes)) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
            assert max(ws_)-min(ws_) < 1e-6, f"évasement nul : un trait de {n} va de {min(ws_):.2f} à {max(ws_):.2f} u ({quoi})"


def test_profil_loi_du_trait():
    """La loi : un fût libre à ses deux bouts a sa taille au milieu (w·(1 − e·m)) et ses bouts évasés (w·(1 + e·b)), en
    moyenne il vaut w ; la largeur décroît du bout à la taille sans jamais s'inverser ; un bout tenu garde la taille ; un
    trait tenu à ses deux bouts est une liaison, à la taille tout du long. Mesuré aussi sur le dessin (les bords)."""
    from profil import Profil
    pr = Profil(evase=0.5); w = 80.0
    tr = _fut(pr, w)
    assert abs(tr.largeur(0, 1.0)-pr.taille(w)) < 1e-6 and abs(tr.largeur(0, 0.0)-pr.bout(w)) < 1e-6, "fût libre : taille ou bout faux"
    bas = [tr.largeur(0, k/40) for k in range(41)]
    assert all(b <= a+1e-9 for a, b in zip(bas, bas[1:])), "fût libre : la largeur s'inverse entre le bout et la taille (règle 37)"
    moy = sum(tr.largeur(j, (k+0.5)/200) for j in (0, 1) for k in range(200))/400
    assert abs(moy-w) < 0.01*w, f"fût libre : largeur moyenne {moy:.1f} u pour un trait de {w:.0f} (la graisse ne doit pas bouger)"
    milieu = abs(tr.R[0][-1][0]-tr.L[0][-1][0])
    assert abs(milieu-pr.taille(w)) < 1e-6, f"fût libre : le dessin mesure {milieu:.2f} u à la taille, la loi {pr.taille(w):.2f}"
    tr = _fut(pr, w, libre='1')                                     # tenu en bas (sous une barre), libre en haut
    assert abs(tr.largeur(0, 0.0)-pr.taille(w)) < 1e-6 and abs(tr.largeur(0, 1.0)-pr.bout(w)) < 1e-6, "bout tenu : il garde la taille"
    tr = _fut(pr, w, libre='')
    ws_ = [tr.largeur(0, k/10) for k in range(11)]
    assert max(ws_)-min(ws_) < 1e-9 and abs(ws_[0]-pr.taille(w)) < 1e-9, "trait tenu à ses deux bouts : une liaison, à la taille"


def test_profil_bords_ne_se_croisent_pas():
    """Règle 37 : les deux bords d'un trait ne se croisent jamais — tous les traits de la base incise, au plus maigre
    et au plus gras, et avec l'évasement le plus fort (evase = 1) ; et aucun ne descend sous 30 % du trait (règle 4).
    La mesure voit un vrai croisement (un trait dont les bords sont échangés)."""
    from profil import bords_croises, Profil
    tr = _fut(Profil(evase=0.5), 80.0)
    faux = type(tr)(); faux.R = tr.R; faux.L = [('L', (-60.0, 0.0), (60.0, 300.0)), ('L', (60.0, 300.0), (60.0, 600.0))]
    assert bords_croises(faux) is not None, "bords_croises ne voit plus deux bords qui se croisent"
    for quoi, reg in (('maigre', {}), ('gras', {}), ('gras', {'evase': 1.0})):
        C, trs = _traces('linteau.json', quoi, **reg)
        for n, tr in trs:
            x = bords_croises(tr, 8)
            assert x is None, f"{n} ({quoi} {reg}) : les deux bords d'un trait se croisent en ({x[0]:.0f}, {x[1]:.0f})"
            mini = min(tr.largeur(j, t) for j in range(len(tr.axes)) for t in (0.0, 0.5, 1.0))
            assert mini > 0.3*min(C.w, tr.w0, tr.w1), f"{n} ({quoi} {reg}) : un trait descend à {mini:.0f} u (règle 4 : jamais un cheveu)"


def test_profil_point_meme_coupe():
    """Règle 42 bis : le point, la virgule, les guillemets ont la coupe des lettres — chaque bout libre est coupé en
    creux, de la même profondeur relative ("creux") que le pied d'un fût ; le point a l'évasement d'un fût (bout /
    taille = celui du l)."""
    from pen import dist
    C, trs = _traces('linteau.json', 'gras')
    pr = C.profil
    par = {}
    for n, tr in trs: par.setdefault(n, []).append(tr)
    l_ = par['l'][0]; pt = par['period'][0]
    r_l = l_.largeur(0, 0.0)/l_.largeur(0, 1.0); r_pt = pt.largeur(0, 0.0)/pt.largeur(0, 1.0)
    assert abs(r_l-r_pt) < 1e-6, f"le point s'évase de {r_pt:.3f}, le fût du l de {r_l:.3f} : pas la même coupe"
    for n in ('l', 'period', 'comma', 'colon', 'quoteright', 'exclam', 'i', 'plus', 'hyphen', 'guillemotleft'):
        for tr in par[n]:
            for k, cap in enumerate(tr.caps):
                if cap[0] != 'C': continue
                fl = abs((cap[2][0]-cap[1][0])*(cap[4][1]-cap[1][1])-(cap[2][1]-cap[1][1])*(cap[4][0]-cap[1][0]))/dist(cap[1], cap[4])
                assert abs(0.75*fl/dist(cap[1], cap[4])-pr.creux) < 1e-6, f"{n} : une coupe creusée de {0.75*fl/dist(cap[1], cap[4]):.3f}, pas de {pr.creux}"
        assert any(cap[0] == 'C' for tr in par[n] for cap in tr.caps), f"{n} : aucun bout coupé en creux — la charte ne vaut pas pour lui"


def test_incise_tient_les_tests_des_bases():
    """La base incise passe les tests de toutes les bases : aucune dent, un seul axe pour les signes, le trait d'union
    après une minuscule, l'amplitude du e, toutes ses variantes de lettres se dessinent."""
    global BASES
    avant = BASES
    try:
        BASES = ('linteau.json',)
        for t in (test_dent_aucune_dans_les_bases, test_axe_des_signes, test_trait_d_union_apres_une_minuscule,
                  test_amplitude_du_e, test_variantes_declarees):
            t()
    finally:
        BASES = avant


def test_profil_outil_pour_une_autre_base():
    """L'outil n'est pas lié à ses recettes : outiller(glyphs.Glyph) trace les recettes de la base sans telles quelles.
    À évasement nul et sans creux, il redonne la plume ronde (chaque lettre a la même surface d'encre, à 0,5 % près) ;
    évasé, aucun trait n'a ses bords croisés."""
    import glyphs as G0, check as K
    from pen import area
    from profil import Profil, outiller, bords_croises
    GP = outiller(G0.Glyph)

    class Ctx(G0.Ctx):
        def glyph(self, name, uni=None, case='lc', sb=('S', 'S'), ax=None, lref=None):
            g = GP(self, name, uni, case, sb, ax, lref); self.glyphs[name] = g; return g
    P = charger(os.path.join(ICI, 'sans.json'))
    encre = lambda g: sum(abs(area(o)) for o in K.union(B.contours_of(g, {}))[0])-sum(abs(area(h)) for h in K.union(B.contours_of(g, {}))[1])
    for w in (48.0, 120.0):
        ref = G0.build_glyphs(G0.Ctx(P, w))
        C = Ctx(P, w); C.profil = Profil(evase=0.0, creux=0.0); gl = G0.build_glyphs(C)
        for n in ('n', 'o', 'e', 'H', 'A', 'k', 'g', 'two', 'ampersand', 'percent'):
            a, b = encre(ref[n]), encre(gl[n])
            assert abs(a-b) < 0.005*a, f"outil à évasement nul sur la base sans : {n} a {b:.0f} u² d'encre, la plume ronde {a:.0f} ({w:.0f} u)"
        C = Ctx(P, w); C.profil = Profil(evase=0.5); gl = G0.build_glyphs(C)
        for n, g in gl.items():
            for tr in g.__dict__.get('traces', []):
                assert bords_croises(tr, 8) is None, f"outil sur la base sans : les bords d'un trait de {n} se croisent ({w:.0f} u)"


# ------------------------------------------------------------------ OPTIONS DU MOTEUR : bouts ronds, empattements égyptiens
_OPT = ('sans.json', 'sillage-texte.json')                  # les deux modules de recettes à plume ronde : glyphs, course


def _ligne_encre(gl, n, y):
    """(x le plus à gauche, x le plus à droite) de l'encre d'un glyphe à la hauteur y, ou None."""
    import analyse as A
    rs = A.runs([flat(c, 16) for c in B.contours_of(gl[n], {})], y, 1)
    return (min(r[0] for r in rs), max(r[1] for r in rs)) if rs else None


def test_terminaisons_sans_option_rien_ne_bouge():
    """Sans les clés "bouts" et "empattements", ou avec leurs valeurs par défaut, les bases tracent exactement les mêmes
    contours : les options ne touchent à rien tant qu'on ne les demande pas (opt_terminaisons.py)."""
    for style in _OPT:
        P = charger(os.path.join(ICI, style)); w = max(P['weights'].values())
        C, gl = B.raw_master(P, w, 0.0)
        assert not hasattr(C, '_term'), f"{style} : sans option, opt_terminaisons a quand même équipé les glyphes"
        _, gl2 = B.raw_master(dict(P, bouts='plats', empattements='aucun'), w, 0.0)
        for n in gl:
            assert B.contours_of(gl[n], {}) == B.contours_of(gl2[n], {}), f"{style} : {n} change avec les valeurs par défaut des options"


def test_terminaisons_option_inconnue():
    import opt_terminaisons as T
    P = charger(os.path.join(ICI, 'sans.json'))
    for cle, val, attendu in (('bouts', 'rond', 'ronds'), ('empattements', 'egyptienne', 'egyptiens')):
        try: B.raw_master(dict(P, **{cle: val}), 72, 0.0)
        except T.OptionInconnue as e: assert attendu in str(e), f"le message pour {cle}={val} ne cite pas « {attendu} » : {e}"
        else: raise AssertionError(f'"{cle}": "{val}" (faute de frappe) passe en silence')
    try: B.raw_master(dict(charger(os.path.join(ICI, 'faste.json')), bouts='ronds'), 60, 0.0)
    except T.OptionInconnue: pass
    else: raise AssertionError('"bouts": "ronds" sur la base serif (un autre outil) passe en silence')


def test_bouts_ronds():
    """La pointe ronde : un bout posé sur un repère le touche ; un fût libre finit en demi-cercle (son aire est celle
    d'une capsule) ; le point est l'empreinte (un disque de diamètre w) ; la pointe d'un v tourne (elle est étroite près
    du repère, pas un plat) ; l'angle extérieur d'un E est rond ; un bout caché reste dans l'encre ; la structure des
    contours est la même à toutes les graisses et aux deux pentes."""
    import math, check as K
    for style in _OPT:
        P = dict(charger(os.path.join(ICI, style)), bouts='ronds'); ws = sorted(P['weights'].values())
        X, CAP = P['xh'], P['cap']
        for w in (ws[0], ws[-1]):
            C, gl = B.raw_master(P, w, 0.0)
            x0, y0, x1, y1 = boite(gl['dotlessi'])
            assert abs(y0) < 0.6 and abs(y1-X) < 0.6, f"{style} [{w}] : le ı rond ne touche pas ses repères ({y0:.1f}, {y1:.1f})"
            aire = sum(abs(B.area(o)) for o in K.union(B.contours_of(gl['dotlessi'], {}), 24)[0])
            cap_ = C.w*(X-C.w)+math.pi*C.w**2/4
            assert abs(aire-cap_) < 0.015*cap_, f"{style} [{w}] : le ı n'est pas une capsule (aire {aire:.0f}, attendue {cap_:.0f})"
            px0, py0, px1, py1 = boite(gl['period'])
            assert abs(px1-px0-C.w) < 1.0 and abs(py1-py0-C.w) < 1.0 and abs(py0) < 0.6, \
                f"{style} [{w}] : le point n'est pas l'empreinte de la pointe ({px1-px0:.0f} × {py1-py0:.0f} pour un trait de {C.w:.0f})"
            vb = boite(gl['v'])[1]; lv = _ligne_encre(gl, 'v', vb+0.1*C.w)
            assert lv and lv[1]-lv[0] < 0.8*C.w, f"{style} [{w}] : la pointe du v est un plat ({lv[1]-lv[0]:.0f} u à 0,1 w du bas)"
            ex0, _, _, ey1 = boite(gl['E']); outs, holes = K.union(B.contours_of(gl['E'], {}), 24)
            coin = (ex0+0.08*C.W, ey1-0.08*C.W)
            assert K.winding(coin, outs) == 0, f"{style} [{w}] : l'angle extérieur du E n'est pas rond"
            for n, g in gl.items():                                   # BOUT CACHÉ, comme check.py
                for i, (kind, shape, ends) in enumerate(g.parts):
                    autres = []
                    for j, (k2, sh2, _) in enumerate(g.parts):
                        if j != i: autres += [sh2] if k2 == 'poly' else [flat(c, 10) for c in sh2]
                    for a, b in ends:
                        mid = ((a[0]+b[0])/2, (a[1]+b[1])/2)
                        assert K.winding(mid, autres) != 0, f"{style} [{w}] : {n}, un bout caché sort de l'encre en ({mid[0]:.0f},{mid[1]:.0f})"
        # même structure de points partout (STRUCTURE) : maigre, gras, et penché si le style a une pente
        sl = float(P.get('slant_max', 0))
        ref = {n: [[x[0] for x in g_] for _, g_ in B.contours_of(g, {})] for n, g in B.raw_master(P, ws[0], 0.0)[1].items()}
        for w, s in ((ws[-1], 0.0), (ws[-1], sl), (ws[len(ws)//2], sl/2)):
            for n, g in B.raw_master(P, w, s)[1].items():
                assert [[x[0] for x in g_] for _, g_ in B.contours_of(g, {})] == ref[n], f"{style} : {n} n'a pas la même structure à {w}/{s}"


def test_empattements_egyptiens():
    """Les empattements égyptiens : posés sur les repères, presque aussi épais que le fût, des deux côtés d'un pied, à
    gauche seulement en tête d'un fût de bas de casse ; aucun sur une pointe (le bas du v, le haut du 1), ni sur une
    ronde, ni sur les signes ; une lettre reste d'un seul morceau."""
    import check as K, analyse as A, opt_terminaisons as T
    for style in _OPT:
        P0 = charger(os.path.join(ICI, style)); P = dict(P0, empattements='egyptiens'); ws = sorted(P['weights'].values())
        X = P['xh']
        for w in (ws[0], ws[-1]):
            C, gl = B.raw_master(P, w, 0.0); _, base = B.raw_master(P0, w, 0.0)
            ep = 0.85*C.w; e = T._debord(P, C.w)
            for n in ('o', 'c', 's', 'e', 'O', 'S', 'slash', 'numbersign', 'exclam', 'quotesingle', 'hyphen', 'plus', 'period'):
                assert B.contours_of(gl[n], {}) == B.contours_of(base[n], {}), f"{style} [{w}] : {n} a reçu un empattement (rondes et signes n'en ont pas)"
            fut = _ligne_encre(gl, 'dotlessi', X/2); pied = _ligne_encre(gl, 'dotlessi', 0.5*ep); tete = _ligne_encre(gl, 'dotlessi', X-0.5*ep)
            assert abs(fut[0]-pied[0]-e) < 1.0 and abs(pied[1]-fut[1]-e) < 1.0, f"{style} [{w}] : le pied du ı n'a pas ses deux empattements de {e:.0f} u"
            assert abs(fut[0]-tete[0]-e) < 1.0 and abs(tete[1]-fut[1]) < 1.0, f"{style} [{w}] : la tête du ı n'est pas une attaque à gauche seule"
            dessus = _ligne_encre(gl, 'dotlessi', 1.15*ep)
            assert abs(dessus[0]-fut[0]) < 1.0, f"{style} [{w}] : l'empattement du ı est plus épais que 0,85 fût"
            rs = A.runs([flat(c, 16) for c in B.contours_of(gl['n'], {})], 0.5*ep, 1)
            rs_b = A.runs([flat(c, 16) for c in B.contours_of(base['n'], {})], 0.5*ep, 1)
            assert len(rs) == 2 and len(rs_b) == 2, f"{style} [{w}] : les deux pieds du n se touchent"
            n_out, n_in = rs_b[0][0]-rs[0][0], rs[0][1]-rs_b[0][1]
            assert 0 < n_in < n_out, f"{style} [{w}] : le débord vers la contre-forme du n ({n_in:.0f}) n'est pas plus court que vers l'extérieur ({n_out:.0f})"
            vb = boite(gl['v'])[1]; vb0 = boite(base['v'])[1]
            assert _ligne_encre(gl, 'v', vb+2) == _ligne_encre(base, 'v', vb0+2), f"{style} [{w}] : la pointe du v a reçu un empattement"
            for n in ('n', 'h', 'm', 'k', 'x', 'y', 'A', 'K', 'M', 'N', 'R', 'one', 'four'):
                assert len(K.union(B.contours_of(gl[n], {}), 16)[0]) == 1, f"{style} [{w}] : {n} n'est plus d'un seul morceau"



# ------------------------------------------------------------------ SÉRIF DE TEXTE (garalde.py, base serif-texte) : la plume biaise
TEXTE = 'lutrin.json'


def test_serif_texte_contre_forme_plein_et_delie():
    """La contre-forme penchée (garalde.contre_forme) donne au trait d'une panse fermée exactement son plein et son délié,
    à toutes les graisses, avec l'axe OBLIQUE : le plus plein vers 2 h (et 8 h), le haut gauche plus maigre que le haut
    droit. Elle refuse une ronde impossible au lieu de rendre une forme fausse."""
    import numpy as np, garalde as Ga
    nu = np.arange(0.0, 360.0, 0.25)
    for S_, H_ in ((64.0, 31.0), (82.0, 35.0), (130.0, 45.0)):
        D = Ga.contre_forme((230.0, 220.0, 230.0, 229.0, 0.60), 11.0, S_, H_)
        t = Ga.appui(230.0, 229.0, 0.60, 0.0, nu)-Ga.appui(D.ix, D.iy, 0.60, D.rot, nu)
        assert abs(t.max()-S_) < 0.3 and abs(t.min()-H_) < 0.3, f"contre-forme : plein {t.max():.1f} (attendu {S_}), délié {t.min():.1f} (attendu {H_})"
        a_max = nu[t.argmax()] % 180.0
        assert 5.0 < a_max < 35.0, f"contre-forme : le plus plein est à {a_max:.0f}° — l'axe des rondes n'est plus oblique"
        assert t[int(120*4)] < t[int(60*4)]-3.0, "contre-forme : le haut gauche n'est plus plus maigre que le haut droit (axe droit ?)"
    try:
        Ga.contre_forme((100.0, 100.0, 60.0, 100.0, 0.60), 11.0, 90.0, 5.0)
    except ValueError:
        pass
    else:
        raise AssertionError("contre-forme : une ronde impossible (plein plus large que l'ovale) n'est pas refusée")


def test_serif_texte_o_droit_dedans_penche():
    """Le dehors du o, du O et du 0 reste un ovale droit (le haut et le bas sur le même axe : contrôle ÉQUILIBRE) ; c'est
    la contre-forme qui penche : son haut est à gauche de son bas."""
    import check as K
    for quoi in ('maigre', 'gras'):
        P, C, gl = master(TEXTE, quoi)
        for n in ('o', 'O', 'zero'):
            outs, holes = K.union(B.contours_of(gl[n], {}), 16)
            assert len(outs) == 1 and len(holes) == 1, f"{TEXTE} : {n} n'a plus un dehors et une contre-forme"
            def haut_bas(q):
                ys = [p[1] for p in q]; t_, b_ = max(ys), min(ys)
                xt = sum(p[0] for p in q if p[1] > t_-2)/sum(1 for p in q if p[1] > t_-2)
                xb = sum(p[0] for p in q if p[1] < b_+2)/sum(1 for p in q if p[1] < b_+2)
                return xt, xb
            xt, xb = haut_bas(outs[0]); W = max(p[0] for p in outs[0])-min(p[0] for p in outs[0])
            assert abs(xt-xb) < 0.02*W, f"{TEXTE} ({quoi}) : le dehors du {n} penche ({xt-xb:+.0f} u) — il doit rester droit"
            xt, xb = haut_bas(holes[0])
            assert xt < xb-0.02*W, f"{TEXTE} ({quoi}) : la contre-forme du {n} ne penche pas à gauche ({xt-xb:+.0f} u)"


def test_serif_texte_conge_part_du_trait():
    """Règle 39 : un empattement part du trait qu'il termine. Chaque congé est tangent au dessus de l'empattement ET au
    bord du trait (fût ou diagonale), et il est creux : son milieu est plus près du coin que le milieu de sa corde."""
    import garalde as Ga
    from pen import bez, unit, sub, dist, cross
    P, C, gl = master(TEXTE, 'defaut')
    vus = 0
    for n in ('n', 'l', 'H', 'v', 'A', 'k'):
        g = gl[n]; orn = set(getattr(g, 'orn', []))
        for ct in g.curves:
            if id(ct) not in orn: continue
            start, segs = ct
            cs = [s for s in segs if s[0] == 'c']
            if len(cs) != 1 or len(segs) != 5: continue        # un congé : quatre droites et une courbe
            i = segs.index(cs[0]); P0 = segs[i-1][-1] if i else start; P1, P2, P3 = cs[0][1:]
            t0, t3 = unit(sub(P1, P0)), unit(sub(P3, P2))
            # le coin : là où se croisent les deux tangentes
            den = cross(t0, t3); s_ = cross(sub(P3, P0), t3)/den; Cn = (P0[0]+t0[0]*s_, P0[1]+t0[1]*s_)
            assert min(abs(t0[1]), abs(t3[1])) < 0.02, f"{n} : un congé n'arrive pas à plat sur le dessus de son empattement"
            M = bez((P0, P1, P2, P3), 0.5); Mc = ((P0[0]+P3[0])/2, (P0[1]+P3[1])/2)
            assert dist(M, Cn) < dist(Mc, Cn), f"{n} : un congé est bombé au lieu d'être creux"
            vus += 1
    assert vus >= 20, f"{TEXTE} : seulement {vus} congés trouvés sur n l H v A k — les empattements ne sont plus raccordés"


def test_serif_texte_chiffres_elzeviriens():
    """Les chiffres elzéviriens sont déclarés (FONCTIONS : onum), écrits dans les features, et posés sur leurs hauteurs :
    0 1 2 à la hauteur d'x, 6 8 à la capitale, 3 4 5 7 9 sous la ligne, sur le repère que les recettes déclarent à
    check.py (C.reperes). Les chiffres par défaut restent alignés."""
    P, C, gl = master(TEXTE, 'defaut')
    fea = B.features_fea(P, None)
    assert 'feature onum {' in fea and 'sub three by three.onum;' in fea, f"{TEXTE} : la fonction onum n'est plus écrite"
    X, CAP, ov = P['xh'], P['cap'], P['ov']*P['xh']
    for n in ('zero', 'one', 'two'):
        assert abs(boite(gl[n+'.onum'])[3]-X) < ov+2, f"{TEXTE} : {n}.onum ne s'arrête pas à la hauteur d'x"
    for n in ('six', 'eight'):
        assert abs(boite(gl[n+'.onum'])[3]-CAP) < P['ov']*CAP+2, f"{TEXTE} : {n}.onum ne monte pas à la capitale"
    for n in ('three', 'four', 'five', 'seven', 'nine'):
        b_ = boite(gl[n+'.onum'])[1]
        assert b_ < -0.3*X and min(abs(b_-r) for r in C.reperes) < 1.2, f"{TEXTE} : {n}.onum descend à {b_:.0f}, hors de ses repères {C.reperes}"
        assert abs(boite(gl[n])[1]) < P['ov']*CAP+2, f"{TEXTE} : le {n} par défaut n'est plus posé sur la ligne"
    assert not any(gl[n+'.onum'].uni for n in B.CHIFFRES), f"{TEXTE} : un chiffre elzévirien a un code Unicode"


def test_serif_texte_hauteur_des_signes():
    """Les hauteurs choisies pour un sérif de texte (skill font-forge-signs) : + − = × sur un seul axe, un peu sous le
    milieu des chiffres (4.1 b, 0,44 cap) ; - – — à une seule hauteur, au-dessus du milieu des minuscules (4.2 a) ; point
    médian à la hauteur du trait d'union (4.4 a) ; point haut de : à la hauteur d'x ; guillemets anglais sur la capitale."""
    P, C, gl = master(TEXTE, 'defaut')
    cy = lambda n: 0.5*(boite(gl[n])[1]+boite(gl[n])[3])
    X, CAP = P['xh'], P['cap']
    for n in ('plus', 'minus', 'equal', 'multiply'):
        assert abs(cy(n)-0.44*CAP) < 0.01*CAP, f"{TEXTE} : {n} centré à {cy(n):.0f}, pas sur l'axe des signes ({0.44*CAP:.0f})"
    for n in ('hyphen', 'endash', 'emdash', 'periodcentered'):
        assert abs(cy(n)-0.53*X) < 0.01*X, f"{TEXTE} : {n} centré à {cy(n):.0f}, pas à la hauteur des tirets ({0.53*X:.0f})"
    assert abs(boite(gl['colon'])[3]-X) < 2, f"{TEXTE} : le point haut du deux-points n'est pas à la hauteur d'x"
    assert abs(boite(gl['quotedblleft'])[3]-CAP) < 2, f"{TEXTE} : les guillemets anglais ne sont pas en haut des capitales"


def test_serif_texte_dents_amplitude_et_base():
    """La base serif-texte passe les mesures des autres bases : aucune dent, le bas du e revient autant en gras qu'en
    maigre (règle 29) ; elle est déclarée dans nouveau.py, en usage « texte »."""
    import dents as D, proportions as Pr, nouveau
    P = charger(os.path.join(ICI, TEXTE))
    res = D.du_style(P)
    assert not res, f"{TEXTE} : dent(s) sur {' '.join(sorted({n for n, _, _ in res}))}"
    _, Cm, m = master(TEXTE, 'maigre'); _, Cg, g = master(TEXTE, 'gras'); ws = sorted(P['weights'].values())
    a, b = Pr.retours(m['e'], ws[0]), Pr.retours(g['e'], ws[-1])
    assert a and b and abs(a[0]-b[0]) < 0.08, f"{TEXTE} : le bas du e revient à {100*a[0]:.0f} % en maigre et {100*b[0]:.0f} % en gras"
    base = nouveau.BASES.get('serif-texte')
    assert base and base['style'] == TEXTE and P.get('recipes') == 'garalde' and P.get('usage') == 'texte', \
        "nouveau.py : la base serif-texte n'est plus déclarée (lutrin.json, recettes garalde, usage texte)"



def test_serif_texte_variantes():
    """Les variantes de la base serif-texte (a, g, y, 0, 7) se dessinent au plus maigre et au plus gras, avec la forme
    qu'on attend de la lettre (morceaux et contre-formes : table FORME de check.py)."""
    import check as K
    P = charger(os.path.join(ICI, TEXTE)); R = B.recipes(P); ws = sorted(P['weights'].values())
    for lettre, formes in R.VARIANTES.items():
        n = {'0': 'zero', '7': 'seven'}.get(lettre, lettre)
        for nom in list(formes)[1:]:
            Q = dict(P); Q['variantes'] = {lettre: nom}
            for w in (ws[0], ws[-1]):
                C, gl = B.raw_master(Q, w, 0.0)
                for nn in (n, n+'.onum'):
                    if nn not in gl: continue
                    outs, holes = K.union(B.contours_of(gl[nn], {}), 16)
                    attendu = K.FORME.get(n)
                    assert attendu is None or (len(outs) in attendu[0] and len(holes) in attendu[1]), \
                        f"{TEXTE} : la variante {lettre}={nom} ({nn}, fût {w}) a {len(outs)} morceau(x) et {len(holes)} contre-forme(s)"


def test_plume_mesure_les_cotes():
    """check.points_de_mesure : un anneau fait de côtés droits (une lettre à pans) se mesure au milieu de ses côtés — à ses
    seuls sommets, l'épaisseur lue est celle des coins, et un délié de 16 u se lisait 29 u (alerte PLUME à tort) ; un
    anneau courbe, aplati en petits côtés, se mesure comme avant (un point sur deux)."""
    import math
    import check as K
    carre = [(0.0, 0.0), (300.0, 0.0), (300.0, 400.0), (0.0, 400.0)]
    pts = K.points_de_mesure(carre)
    assert len(pts) > 20 and all(min(abs(p[0]), abs(p[0]-300), abs(p[1]), abs(p[1]-400)) < 1e-9 for p in pts), "les côtés ne sont plus mesurés"
    assert all(min(math.hypot(p[0]-c[0], p[1]-c[1]) for c in carre) > 30 for p in pts), "un coin est encore mesuré"
    rond = [(200*math.cos(2*math.pi*k/96), 300*math.sin(2*math.pi*k/96)) for k in range(96)]
    assert K.points_de_mesure(rond) == rond[::2], "un anneau courbe ne se mesure plus comme avant"


# ------------------------------------------------------------------ défauts relevés pendant les chantiers des bases et des options
def test_stress_n_est_pas_un_axe():
    """La clé "stress" de la base serif est l'EXPOSANT de la loi de largeur des épines (pen.width_law : 1 doux, 2 classique,
    3 abrupt), pas un angle : elle ne penche pas les rondes. aide.py la décrivait comme « inclinaison de l'axe des rondes »
    et le nuancier la réglait à 12 pour des directions « axe incliné ». Ces directions partent maintenant de la base
    serif-texte, dont la clé "biais" penche vraiment la contre-forme des rondes."""
    import aide, nuancier, re
    desc = aide.REGLAGES['stress'][0]
    assert 'exposant' in desc and 'inclinaison' not in desc, f"aide.py décrit mal stress : {desc}"
    P = charger(os.path.join(ICI, 'faste.json'))

    def contours(st, n):
        _, gl = B.raw_master(dict(P, stress=st), 88.0, 0.0); return B.contours_of(gl[n], {})
    assert contours(2.0, 'o') == contours(12.0, 'o'), "stress change le o de la base serif : ce n'est plus seulement l'exposant des épines"
    assert contours(2.0, 's') != contours(12.0, 's'), "stress ne change plus l'épine du s : la description d'aide.py est à revoir"
    for u, (_, ds) in nuancier.UNIVERS.items():
        for nom, quoi, base, reg, _ in ds:
            if 'stress' in reg: assert 1.0 <= reg['stress'] <= 3.0, f"{u}:{nom} règle stress à {reg['stress']} (un exposant : 1 à 3)"
            if re.search(r"axe[^,;:]*(inclin|obliqu)", quoi):               # « axe incliné », « axe à peine oblique »
                Q = nuancier.style(nom, base, reg)
                assert B.recipes(Q).__name__ == 'garalde' and Q.get('biais', 0) > 0, f"{u}:{nom} promet un axe incliné sur la base {base}"
    for u, d in (('luxe', 'garalde'), ('londres', 'georgien'), ('institution', 'serif-edition')):
        assert next(x for x in nuancier.UNIVERS[u][1] if x[0] == d)[2] == 'serif-texte', f"{u}:{d} ne part pas de la base serif-texte"
    for base, f in nuancier.BASES.items():
        assert os.path.exists(os.path.join(ICI, f)), f"nuancier : la base {base} pointe vers {f}, introuvable"


def test_reference_des_essais_de_faste():
    """essai-faste-gy.json et essai-faste-texte.json levaient RÉFÉRENCE sur « = » : ces copies de faste.json n'avaient pas
    l'écart voulu que faste.json déclare depuis que les signes sont centrés sur l'axe des chiffres (règle 27). Le contrôle
    se tait sur elles, voit encore le = si l'on retire l'écart, et tout style d'essai qui partage la référence de sa police
    en déclare les écarts (sauf une lettre que sa variante change)."""
    import check, glob, json
    for f in ('essai-faste-gy.json', 'essai-faste-texte.json'):
        al = check.reference(charger(os.path.join(ICI, f)), verbose=False)
        assert not al, f"{f} : RÉFÉRENCE " + ', '.join(n for _, n, _, _ in al)
    P = charger(os.path.join(ICI, 'essai-faste-gy.json'))
    P['reference_ecarts'] = {k: v for k, v in P['reference_ecarts'].items() if k != '='}
    assert any(k == 'RÉFÉRENCE' and n == 'equal' for k, n, _, _ in check.reference(P, verbose=False)), \
        "sans l'écart déclaré, RÉFÉRENCE ne voit plus le = : le contrôle s'est affaibli"
    polices = {os.path.basename(f)[:-5]: json.load(open(f, encoding='utf-8'))
               for f in glob.glob(os.path.join(ICI, '*.json')) if not os.path.basename(f).startswith('essai-')}
    for f in sorted(glob.glob(os.path.join(ICI, 'essai-*.json'))):
        E = json.load(open(f, encoding='utf-8')); nom = os.path.basename(f)[6:-5]
        p = max((x for x in polices if nom.startswith(x+'-')), key=len, default=None)
        if not p or not E.get('reference_ttf') or polices[p].get('reference_ttf') != E['reference_ttf']: continue
        manque = [c for c in polices[p].get('reference_ecarts', {}) if c not in E.get('reference_ecarts', {}) and c not in E.get('variantes', {})]
        assert not manque, f"{os.path.basename(f)} n'a pas les écarts voulus de {p}.json : {' '.join(manque)}"


def test_faire_annonce_le_bon_dossier():
    """faire.py annonçait out_lisière/ au lieu de out_lisiere/ : la variable du nom de dossier était réutilisée pour le
    nom de famille quand le style a des "mots". Le dossier se calcule une fois, depuis le nom du FICHIER de style."""
    import faire, inspect
    out = faire.dossier_de_sortie(os.path.join(ICI, 'lisiere.json'))
    assert os.path.basename(out) == 'out_lisiere', out
    P = dict(charger(os.path.join(ICI, 'lisiere.json')), mots=['Lisière', 'La lisière des bois'])
    assert faire.porte_le_nom_du_projet(P, P['mots']), "le nom du projet dans les mots n'est plus vu"
    texte = '\n'.join(faire.conclusion(out, os.path.join(out, 'Lisière[slnt,wght].ttf'), P))
    assert 'out_lisiere/epreuve.png' in texte and 'out_lisiere/titre.png' in texte and 'out_lisière' not in texte, texte
    src = inspect.getsource(faire.main)
    assert "'out_'" not in src and 'conclusion(out,' in src, "faire.main refait le nom du dossier lui-même"


def test_cellule_de_la_grille_et_de_la_chasse_fixe():
    """« cellule » a deux sens : le pas de la grille (base modulaire) et la largeur d'un caractère (chasse fixe). Après la
    fusion des deux chantiers, faire.py refusait Trame (« "cellule" n'a de sens qu'avec "chasse_fixe" »)."""
    import faire
    for f in ('trame.json', 'essai-trame-rond.json', 'essai-trame-arrondi.json', 'essai-trame-variantes.json', 'reglette.json'):
        pb = faire.valider(charger(os.path.join(ICI, f)))
        assert not pb, f"{f} : {pb}"
    pb = faire.valider(dict(charger(os.path.join(ICI, 'sans.json')), cellule=600))
    assert any('cellule' in x for x in pb), "une cellule sans chasse fixe, hors de la base modulaire, passe en silence"


# ------------------------------------------------------------------ ÉCRITURE ATTACHÉE (base « attachee », Liseron)
# La base se fait en deux temps : une italique aux lettres DÉTACHÉES, validée telle quelle ; puis leurs raccords (calt).
ATTACHEE = 'liseron.json'


def test_attachee_formes_et_regles():
    """Chaque minuscule a ses quatorze formes (seule, début, et fin ou milieu de mot après chacune des six familles de
    sortie) ; calt les pose selon les DEUX voisines (LIAISONS) ; LIEES dit quelles paires se touchent par dessin."""
    import attachee as Att
    P = charger(os.path.join(ICI, ATTACHEE))
    _, C, gl = master(ATTACHEE, 'defaut')
    for n in Att.MINUSCULES:
        manque = [n+s_ for s_ in Att.FORMES if n+s_ not in gl]
        assert not manque, f"formes non dessinées : {manque}"
    fea = B.features_fea(P, None)
    for r in ("sub @liaison_sortie_b n' @liaison_suivante by n.ebs;", "sub @liaison_sortie_h u' by u.eh;",
              "sub n' @liaison_suivante by n.s;", "sub @liaison_sortie_c eacute' @liaison_suivante by eacute.ecs;",
              "hyphen' by hyphen.bdc;"):
        assert r in fea, f"la règle « {r} » n'est plus écrite dans calt"
    assert fea.index('@liaison_sortie_b n') < fea.index("hyphen' by hyphen.bdc;"), "les liaisons doivent passer en tête de calt"
    oui = [('n.s', 'n.eb'), ('o.s', 'u.eh'), ('e.s', 'r.ec'), ('r.s', 'i.ek'), ('n.ebs', 'eacute.ebs')]
    non = [('n', 'n'), ('n', 'A'), ('A', 'n'), ('n', 'period'), ('o', 'u')]
    for a, b in oui: assert Att.LIEES(a, b), f"LIEES({a}, {b}) devrait être vrai"
    for a, b in non: assert not Att.LIEES(a, b), f"LIEES({a}, {b}) devrait être faux"
    assert Att.forme('ocircumflex.s') == (None, 'h') and Att.forme('e.ebs') == ('b', 'c'), "familles de sortie mal lues"
    assert Att.forme('f.s') == (None, 'f') and Att.forme('i.ef') == ('f', None), "la barre du f a sa propre famille"


def test_attachee_jonctions_sur_la_frontiere():
    """Toute sortie finit tout droit sur la frontière droite (la chasse), toute entrée part tout droit de la frontière
    gauche, à la hauteur et dans la direction de sa famille, et dépasse de e : les deux traits se recouvrent, la
    jonction ne se voit pas."""
    import attachee as Att
    from pen import dist
    for quoi in ('maigre', 'gras'):
        P, C, gl = master(ATTACHEE, quoi)
        sp = B.spacing(P, C, gl, {})[0]
        J = {'b': ((0.0, C.yJ), C.u), 'c': ((0.0, C.yJc), C.uc)}
        J.update({k: ((0.0, C.haut[k]), (1.0, 0.0)) for k in 'hkf'})
        J['r'] = ((0.0, C.yJr), C.ur)                  # le r : son bras continue sa descente jusqu'à la jonction
        droits = lambda g: [s for s in g.skel if s[0] == 'L']
        for n, g in gl.items():
            ent, sor = Att.forme(n)
            if sor:
                (x_, y_), d = J[sor]
                xd = (g.width if g.width is not None else g.bord_droit)
                b = C.tf((xd+C.e*d[0], y_+C.e*d[1]))
                assert any(dist(s[2], b) < 0.01 for s in droits(g)), f"{n} ({quoi}) : la sortie ne finit pas sur la frontière droite"
            if ent:
                (x_, y_), d = J[ent]
                a = C.tf((-C.e*d[0], y_-C.e*d[1]))
                assert any(dist(s[1], a) < 0.01 for s in droits(g)), f"{n} ({quoi}) : l'entrée ne part pas de la frontière gauche"


def test_attachee_la_lettre_ne_change_pas():
    """On ne rogne pas une lettre pour la lier : le corps de chaque forme liée est celui de la lettre seule (décalé), le
    bras du r entier compris ; seules changent les fins que la sortie prolonge (bas du c e, jambe du k x, barre du z,
    jambages) ; le s lié, d'en bas comme d'en haut, prend l'entrée pour montée (sa propre montée ne s'ajoute pas)."""
    from pen import dist
    for quoi in ('maigre', 'gras'):
        P, C, gl = master(ATTACHEE, quoi)
        for n in 'a b d h i l m n o p r s t u v w dotlessi'.split():   # s : un seul s, le s cursif, seul ou lié
            ref = [s for s in gl[n].skel]
            for s_ in ('.s', '.ebs', '.ehs', '.eks', '.ecs'):
                g = gl[n+s_]; dx = g.dx
                bouge = lambda s: tuple([s[0]]+[(p[0]+dx, p[1]) for p in s[1:]])
                pareil = lambda s, t: s[0] == t[0] and all(dist(p, q) < 1e-6 for p, q in zip(s[1:], t[1:]))
                garde = [s for s in ref if any(pareil(bouge(s), t) for t in g.skel)]
                # tout est là, tel quel (la sortie s'ajoute au bout) ; seul le dernier bras de v w tourne à plat avant son bout
                tol = 1 if n in "vw" or (n == 's' and s_ != '.s') else 0
                assert len(garde) >= len(ref)-tol, f"{n+s_} ({quoi}) : {len(ref)-len(garde)} pièces de la lettre seule ont changé"


def test_attachee_liaisons_police_construite():
    """liaisons.py (appelé par joints.py), sur la police construite : deux n se lient sans trou ni marche ; une minuscule
    suivie d'une capitale ne se lie pas (TROU) ; une seconde lettre décalée de 6 u fait une MARCHE ou un TROU. calt pose
    les formes selon les deux voisines ; le trait d'union suit une fin de mot."""
    import joints, liaisons as L
    ttf = os.path.join(ICI, 'polices/alpha-test/Liseron[wght].ttf')
    if not os.path.exists(ttf): return
    N = joints.Police(ttf)
    assert L.attachee(N), "Liseron : deux n ne se touchent plus"
    J = L.jonctions(N, N.graisses[0])
    assert L.mesurer(N, 'nn', N.graisses[0], J)[0] == 'ok', "« nn » ne se lie plus proprement"
    assert L.mesurer(N, 'nA', N.graisses[0], J)[0] == 'trou', "une minuscule et une capitale ne devraient pas se lier"
    forme = N.forme
    N.forme = lambda t, w, f=None: (lambda r: (r[0], r[1], [r[2][0]+6]+r[2][1:]))(forme(t, w, f))
    try: assert L.mesurer(N, 'nn', N.graisses[0], J)[0] in ('marche', 'trou'), "un décalage de 6 u à la jonction n'est plus vu"
    finally: N.forme = forme
    assert N.forme('bonjour', 400)[0] == ['b.s', 'o.ehs', 'n.ehs', 'j.ebs', 'o.ebs', 'u.ehs', 'r.eb'], "calt : « bonjour » mal mis en forme"
    assert N.forme('a', 400)[0] == ['a'] and N.forme('Bob', 400)[0] == ['B', 'o.s', 'b.eh'], "calt : formes isolée et de début"
    # règle 59 : une capitale qui finit en bas à droite se lie (N), une autre reste détachée (B, ci-dessus)
    assert N.forme('Noé', 400)[0] == ['N.s', 'o.ebs', 'eacute.eh'], "calt : la capitale N ne se lie plus à la minuscule"
    assert N.forme('peut-être', 400)[0][3:5] == ['t.eb', 'hyphen.bdc'], "le trait d'union ne suit plus une fin de mot"


def test_attachee_rythme_regulier():
    """L'espacement de l'écriture liée : entre deux lettres, le même blanc VU (sur la hauteur d'x, entre les corps des
    lettres), quelle que soit la liaison — mesuré sur la police construite (liaisons.rythme). Les paires que la personne
    a citées (« er » collé, « ie » et « ri » trop espacés) et les liaisons hautes (« bo », « pa », « ou ») restent près
    du blanc de « nn »."""
    import joints, liaisons as L
    ttf = os.path.join(ICI, 'polices/alpha-test/Liseron[wght].ttf')
    if not os.path.exists(ttf): return
    N = joints.Police(ttf)
    vu = lambda mot: [x[4] for x in L.rythme(N, mot, 400) if x[1] == 'entre']
    for mot in ('minimum', 'bonjour', 'nanon'):
        v = vu(mot)
        assert v and max(v) <= 1.25*min(v), f"« {mot} » : blancs vus entre lettres de {min(v):.0f} à {max(v):.0f} u"
    nn = vu('nn')[0]
    for p in ('er', 'ie', 'ri', 'bo', 'pa', 'ou'):
        v = vu(p)[0]
        assert 0.8*nn <= v <= 1.3*nn, f"« {p} » : blanc vu {v:.0f} u, contre {nn:.0f} u pour « nn »"


def test_attachee_une_seule_sortie():
    """Règle 42 : la sortie (le crochet au pied du fût qui finit la lettre) est LA MÊME dans a d h i l m n t u ı, à
    chaque graisse ; les autres lettres n'en ont pas (bout rond, jambage, courbe ouverte, diagonale)."""
    for quoi in ('maigre', 'gras'):
        P, C, gl = master(ATTACHEE, quoi)
        ref = None
        for n in 'a d h i l m n t u dotlessi'.split():
            cr = gl[n].crochets
            assert len(cr) == 1, f"{n} ({quoi}) : {len(cr)} sortie(s) au lieu d'une"
            o = cr[0][0][1]
            forme = [(p[0]-o[0], p[1]-o[1]) for s in cr[0] for p in s[1:]]
            ref = ref or forme
            assert max(abs(a-b) for p, q in zip(forme, ref) for a, b in zip(p, q)) < 1e-6, f"{n} ({quoi}) : sa sortie n'est pas celle du a"
        for n in 'b c e f g j k o p q r s v w x y z'.split():
            assert not gl[n].crochets, f"{n} ({quoi}) : une sortie là où la charte n'en met pas"


def test_attachee_sans_vaguelette():
    """« Il faudrait que ce soit vraiment lissé, arrondi […] l'appliquer partout » : aucun trait des minuscules, seules ou
    liées, au plus maigre et au plus gras, ne tourne un peu à l'envers avant de tourner franchement (vagues.py) ; et le
    détecteur voit une vaguelette quand il y en a une (une courbe dissymétrique à poignées égales)."""
    import vagues as V
    d0, d1, L = (math.cos(math.radians(24)), math.sin(math.radians(24))), (0.0, 1.0), math.dist((0, 0), (240, 90))
    k = 2/(3*(1+math.cos(math.radians(33))))
    ondule = [('L', (-60, -27), (0, 0)), ('C', (0, 0), (d0[0]*k*L, d0[1]*k*L), (240.0, 90-k*L), (240, 90))]
    assert any(d[0] == 'VAGUE' for d in V.defauts(ondule)), "vagues.py ne voit plus une vaguelette évidente"
    for quoi in ('maigre', 'gras'):
        P, C, gl = master(ATTACHEE, quoi)
        res = V.glyphes(gl)
        assert not res, f"vaguelettes ({quoi}) : " + "; ".join(f"{n} {d}" for n, d in list(res.items())[:6])


def test_attachee_formes_italiques():
    """Une italique sans boucles : a et g à un étage (une contre-forme), aucune forme déclarée « voulue » hors norme."""
    import check as K
    P, C, gl = master(ATTACHEE, 'defaut')
    assert not P.get('formes_voulues'), "l'italique n'a pas de forme hors norme à déclarer"
    for n, trous in (('a', 1), ('g', 1), ('e', 1), ('b', 1), ('d', 1), ('n', 0), ('f', 0), ('k', 0), ('y', 0)):
        outs, holes = K.union(B.contours_of(gl[n], {}))
        assert (len(outs), len(holes)) == (1, trous), f"{n} : {len(outs)} morceau(x), {len(holes)} contre-forme(s) au lieu de 1 et {trous}"


def test_attachee_mesures_dans_la_pente():
    """Une pente de DESSIN (« inclinaison ») se mesure le long de la pente : l'ouverture du c, du S, du C, du 2 est vue
    (penchée, une colonne verticale près du bord ne traverse plus le haut ET le bas de la lettre), et un fût reçoit
    l'approche voulue (mesuré penché, son pied avance et sa tête recule : il paraît porter du blanc, que la profondeur
    limite ne compte qu'en partie — l'approche obtenue n'est plus celle qu'on règle). Sans pente de dessin, rien ne
    change."""
    import check as K, analyse as A
    tri = [[(0.0, 0.0), (10.0, 100.0), (20.0, 0.0)]]
    for st in BASES:
        P = charger(os.path.join(ICI, st))
        assert 'inclinaison' not in P and K.dans_la_pente(P, tri) is tri, f"{st} : les ouvertures ne se mesurent plus à la verticale"
    P, C, gl = master(ATTACHEE, 'defaut')
    for n, cote in (('c', 0.88), ('S', 0.12), ('S', 0.88), ('C', 0.88), ('two', 0.12)):   # (le s cursif n'a qu'une ouverture)
        polys = [flat(c, 10) for c in B.contours_of(gl[n], {})]
        vu = []
        for pp in (polys, K.dans_la_pente(P, polys)):
            xs = [p[0] for q in pp for p in q]
            vu.append(len(A.runs(pp, min(xs)+cote*(max(xs)-min(xs)), 0)) >= 2)
        assert vu == [False, True], f"{n} : l'ouverture devrait être invisible penchée ({vu[0]}) et vue le long de la pente ({vu[1]})"
    T = C.sb['lc_S']; dx = B.spacing(P, C, gl, {})[0]['p']['dx']                     # le fût du p, à mi-hauteur (pivot)
    assert abs(dx-T) < 0.12*T, f"p : approche du fût {dx:.0f} u pour {T:.0f} u voulus"
    P2 = dict(P); del P2['inclinaison']
    assert abs(B.spacing(P2, C, gl, {})[0]['p']['dx']-T) > 0.2*T, "mesuré penché, le fût du p reçoit l'approche voulue : le test ne voit plus rien"


def test_attachee_controles_adaptes_sans_affaiblir():
    """Les contrôles adaptés à l'écriture penchée (ÉQUILIBRE et le M avec la pente de dessin) ou liée (les paires qui se
    touchent par dessin, quand une base déclare LIEES) ne changent rien pour une base qui ne déclare ni LIEES ni
    « inclinaison »."""
    for st in BASES:
        P = charger(os.path.join(ICI, st))
        assert not hasattr(B.recipes(P), 'LIEES') and 'inclinaison' not in P, f"{st} : la base se déclarerait penchée ou attachée"
    assert charger(os.path.join(ICI, ATTACHEE)).get('inclinaison'), "liseron.json : la pente de dessin manque"


def test_attachee_signes_et_trait_d_union():
    """La base attachée suit les règles des signes (règle 27) comme les autres : un seul axe, trait d'union bas de casse."""
    P, C, gl = master(ATTACHEE, 'defaut')
    cy = lambda n: 0.5*(boite(gl[n])[1]+boite(gl[n])[3])
    axe = cy('plus'); cap = boite(gl['H'])[3]
    assert abs(axe-0.5*cap) < 0.03*cap, f"le + est centré à {axe:.0f}, pas au milieu des chiffres ({0.5*cap:.0f})"
    for n in ('minus', 'equal', 'multiply', 'hyphen', 'endash', 'emdash', 'numbersign'):
        assert abs(cy(n)-axe) < 0.03*cap, f"{n} est centré à {cy(n):.0f}, le + à {axe:.0f}"
    assert abs(cy('hyphen.bdc')-0.5*P['xh']) < 0.08*P['xh'], "hyphen.bdc n'est pas au milieu des minuscules"


def test_attachee_capitales_liees():
    """Règle 59 : les capitales qui finissent en bas à droite sur un trait qui descend (A H K M N R) ont une forme '.s'
    qui sort du crochet des minuscules sur la jonction basse ('b') ; calt la pose devant une minuscule, et la minuscule
    entre comme après un n. La lettre seule ne change pas."""
    import attachee as A
    P = charger(os.path.join(ICI, 'liseron.json'))
    C, gl = B.raw_master(P, sorted(P['weights'].values())[0], 0.0)[:2]
    classes, regles = A.LIAISONS({})
    for n in A.CAP_LIEES:
        assert n+'.s' in gl and getattr(gl[n+'.s'], 'bord_droit', None) is not None, f"{n}.s n'a pas de sortie sur la jonction"
        assert A.forme(n+'.s') == (None, 'b') and A.LIEES(n+'.s', 'a.eb'), f"{n}.s ne sort pas de la famille 'b'"
        assert (None, n, 'suivante', n+'.s') in regles and n+'.s' in classes['sortie_b'].split(), f"calt ne lie pas {n}"
        assert A.forme(n) == (None, None), f"{n} seule a changé de forme"


def test_semi_liee():
    """"liaison": "semi" (Glycine) : les lettres libres reçoivent la précédente mais ne sortent jamais (aucune règle de calt
    ne leur donne une forme qui sort), aucune classe de calt n'est vide (fontmake refuse une classe vide), et les autres
    lettres se lient comme dans l'écriture liée."""
    import attachee as A
    classes, regles = A.LIAISONS({'liaison': 'semi'})
    assert all(v.split() for v in classes.values()), "une classe de calt est vide"
    sortantes = {d_ for _, _, _, d_ in regles if A.forme(d_)[1]}
    for n in A.LIBRES:
        assert not any(d_.split('.')[0] == n for d_ in sortantes), f"la libre {n} reçoit une forme qui sort"
        assert any(s_ == n and d_.startswith(n+'.e') for _, s_, _, d_ in regles), f"la libre {n} n'entre plus"
    assert (None, 'n', 'suivante', 'n.s') in regles and ('sortie_b', 'n', 'suivante', 'n.ebs') in regles
    toutes = A.LIAISONS({})[1]
    assert len(toutes) > len(regles), "sans l'option, toutes les minuscules ne sont plus liées"


def test_plume_a_pression():
    """"pression" : le trait vaut le fût dans la pente et le délié (1 − pression) loin d'elle ; les rondes posent le BORD
    de leur délié sur leurs repères (le squelette se rapproche d'autant) ; sans la clé, rien ne change (Liseron)."""
    import math, attachee as A
    P = charger(os.path.join(ICI, 'glycine.json'))
    for w in (min(P['weights'].values()), max(P['weights'].values())):
        C, gl = B.raw_master(P, w, 0.0)[:2]
        ap = math.radians(C.ap); d_ = (math.cos(ap), math.sin(ap))
        assert abs(A.largeur_plume(C, d_, C.w)-C.w) < 1e-6, "le plein n'est pas le fût"
        assert abs(A.largeur_plume(C, (-d_[1], d_[0]), C.w)-C.w*(1-P['pression'])) < 1e-6, "le délié n'est pas 1 − pression"
        assert abs(C.top+C.hw/2-(C.X+C.ov)) < 1e-6 and abs(C.yb-C.hw/2+C.ov) < 1e-6, "les rondes ne posent pas leur bord sur le repère"
    Q = charger(os.path.join(ICI, 'liseron.json')); C, _ = B.raw_master(Q, 48, 0.0)[:2]
    assert C.pression == 0 and C.hw == C.w, "sans la clé, la plume de Liseron a changé"


def test_plume_rondes_sur_leurs_reperes():
    """Plume à pression, loi écrêtée ("pression_seuil") : le bas et le haut des rondes (o c e a, O C S) tombent sur
    leurs repères à toutes les graisses (en cos², ils en débordaient de 2 u, et cela grandissait avec le trait)."""
    P = charger(os.path.join(ICI, 'glycine.json'))
    for w in sorted(P['weights'].values())[::2]:
        C, gl = B.raw_master(P, w, 0.0)[:2]
        for n in 'o c e a O C S'.split():
            _, y0, _, y1 = B.bbox(B.contours_of(gl[n], {}))
            H, ov = (C.CAP, C.ovc) if n.isupper() else (C.X, C.ov)
            assert abs(y0+ov) < 1.0 and (n == 'S' or abs(y1-H-ov) < 1.0), f"trait {w:g} : {n} de {y0:.1f} à {y1:.1f}"


def test_plume_sans_saut():
    """Règle 65 : la pression se lisse le long du trait — dans Glycine, aucune largeur ne change de plus de 2 u par
    unité de longueur, en maigre et en gras ; sans "pression_douceur", l'épaule d'un n sautait (et le contrôle SAUT le
    voit)."""
    from pen import dist
    P = charger(os.path.join(ICI, 'glycine.json'))
    pente = lambda g: max([abs(ws[i+1]-ws[i])/dist(p[i], p[i+1]) for p, ws in getattr(g, 'largeurs', [])
                           for i in range(len(ws)-1) if dist(p[i], p[i+1]) > 0.5] or [0.0])
    for w in sorted(P['weights'].values())[::len(P['weights'])-1]:
        gl = B.raw_master(P, w, 0.0)[1]
        pire = max((pente(g), n) for n, g in gl.items())
        assert pire[0] <= 2.0, f"trait {w:g} : {pire[1]} saute de {pire[0]:.1f}"
    Q = dict(P); Q.pop('pression_douceur'); Q.pop('pression_seuil')
    gl = B.raw_master(Q, max(P['weights'].values()), 0.0)[1]
    assert max(pente(g) for g in gl.values()) > 2.0, "sans lissage, aucun saut : le test ne voit plus rien"


def test_plume_pointue_et_boucles():
    """"pression_sens" : le même trait appuie en descendant la pente et reste en délié en la remontant ; "boucles" :
    b h k l gagnent la contre-forme de leur boucle, et check.py l'attend (formes_du_style)."""
    import math, attachee as A, check as K
    P = charger(os.path.join(ICI, 'glycine.json'))
    assert P.get('pression_sens') and P.get('boucles'), "Glycine n'est plus à la plume pointue et aux hampes bouclées"
    w = sorted(P['weights'].values())[len(P['weights'])//2]
    C, gl = B.raw_master(P, w, 0.0)[:2]
    ap = math.radians(C.ap); bas, haut = (-math.cos(ap), -math.sin(ap)), (math.cos(ap), math.sin(ap))
    dl = C.w*(1-P['pression'])
    assert abs(A.largeur_plume(C, bas, C.w, True)-C.w) < 1e-6, "le trait qui descend la pente n'appuie pas"
    assert abs(A.largeur_plume(C, haut, C.w, True)-dl) < 1e-6, "le trait qui remonte la pente appuie"
    assert abs(A.largeur_plume(C, haut, C.w)-C.w) < 1e-6, "sans le sens, la plume large a changé"
    attendu = K.formes_du_style(P)
    for n in 'b h k l'.split():
        trous = len(K.union(B.contours_of(gl[n], {}), 16)[1])
        assert attendu[n] != K.FORME[n], f"check.py n'attend pas la boucle de {n}"
        assert trous in attendu[n][1], f"{n} : {trous} contre-forme(s), attendu {attendu[n][1]}"



def test_plume_bords_lisses_et_jonctions_en_delie():
    """Règles 65 et 66, deuxième retour (« le 9 passe d'un très fin vers un gros sans transition », « les courbes ne sont
    pas toutes lisses ») : dans Glycine, en maigre et en gras, la contre-forme des panses fermées (0 o O, deux ovales) est
    convexe ; aucune poignée de bord n'est plus longue que sa corde (une pointe) ; la queue du 9, le fût du 1 et la
    diagonale du z NAISSENT en délié (un bout gras rond posé sur un délié : une marche)."""
    import math, check as K
    from pen import dist
    P = charger(os.path.join(ICI, 'glycine.json'))
    for w in sorted(P['weights'].values())[::len(P['weights'])-1]:
        C, gl = B.raw_master(P, w, 0.0)[:2]
        dl = C.w*(1-P['pression'])
        for n in ('zero', 'o', 'O'):
            for q in K.union(B.contours_of(gl[n], {}), 16)[1]:
                m = len(q); tours = []
                for i in range(m):
                    a, b_, c = q[i-1], q[i], q[(i+1) % m]
                    if dist(a, b_) < 0.3 or dist(b_, c) < 0.3: continue
                    u, v = (b_[0]-a[0], b_[1]-a[1]), (c[0]-b_[0], c[1]-b_[1])
                    tours.append(math.atan2(u[0]*v[1]-u[1]*v[0], u[0]*v[0]+u[1]*v[1]))
                sg = 1 if sum(tours) > 0 else -1
                assert min(t*sg for t in tours) > -math.radians(1.0), f"trait {w:g} : la contre-forme de {n} ondule"
        for n, g in gl.items():
            for st, ops in g.curves:
                cur = st
                for o in ops:
                    if o[0] == 'c':
                        ch = dist(cur, o[3])
                        assert ch < 3 or max(dist(cur, o[1]), dist(o[2], o[3])) <= 1.05*ch, f"trait {w:g} : poignée trop longue dans {n}"
                        cur = o[3]
                    else: cur = o[1]
        for n, k in (('nine', -1), ('one', -1), ('z', -1)):
            ws = [l for l in gl[n].largeurs if len(l[1]) > 4]
            debuts = sorted(l[1][0] for l in ws)
            assert any(abs(d-dl) < 0.5 for d in debuts), f"trait {w:g} : aucun trait de {n} ne naît en délié ({debuts})"



def test_plume_bord_ajuste_par_kurbo():
    """Le bord d'un trait à pression lissée est ajusté par kurbo (la cubique qui garde l'aire et le moment du bord vrai,
    Raph Levien) : sur un quart de cercle dont la largeur passe de 40 à 120, la cubique reste à moins de 0,3 u du bord
    vrai (les moindres carrés sur 9 points s'en écartaient jusqu'à 1,8 u dans Glycine). Sans kurbopy : le repli."""
    import math, pen as PN
    from pen import add, mul, unit, bez, dist
    if PN._KB is None: return
    R = 300.0

    def f(i, t, sg):
        a = math.pi/2*t; u = t*t*(3-2*t); w = 40+80*u; dw = 80*6*t*(1-t)
        r = R+sg*w/2; dr = sg*dw/2
        E = (r*math.cos(a), r*math.sin(a))
        dE = (dr*math.cos(a)-r*math.sin(a)*math.pi/2, dr*math.sin(a)+r*math.cos(a)*math.pi/2)
        return E, dE
    for sg in (-1, 1):
        A, dA = f(0, 0.0, sg); Bp, dB = f(0, 1.0, sg)
        c = PN._cubique_kurbo(f, 0, sg, A, Bp, unit(dA), unit(dB))
        assert c is not None, "kurbo n'a pas rendu UNE cubique"
        poly = [bez(c[1:], k/200) for k in range(201)]
        def d_(q):                                            # (au segment de la ligne brisée le plus proche)
            m = 1e9
            for a_, b_ in zip(poly, poly[1:]):
                d = (b_[0]-a_[0], b_[1]-a_[1]); L2 = d[0]*d[0]+d[1]*d[1] or 1e-12
                t = max(0.0, min(1.0, ((q[0]-a_[0])*d[0]+(q[1]-a_[1])*d[1])/L2))
                m = min(m, dist(q, (a_[0]+d[0]*t, a_[1]+d[1]*t)))
            return m
        pire = max(d_(f(0, j/32, sg)[0]) for j in range(33))
        assert pire < 0.3, f"bord {sg} : {pire:.2f} u du bord vrai"


def test_glycine_polish_le_sens_et_les_signes_a_la_plume():
    """Polish de Glycine (règles 52 et 65) : un bras qui monte est un délié — le v, le w et le bras du k ont un trait
    tout en délié et un trait plein (tracés sans sens, ils avaient deux pleins) ; & et # s'écrivent à la plume (un plein
    et un délié dans le même signe, pas un trait constant) ; la base du 2 n'est pas un plein entier."""
    P = charger(os.path.join(ICI, 'glycine.json'))
    for w in sorted(P['weights'].values())[::len(P['weights'])-1]:
        C, gl = B.raw_master(P, w, 0.0)[:2]
        for n in ('v', 'w', 'k'):
            maxs = sorted(max(ws) for pts, ws in gl[n].largeurs if len(ws) > 1)
            assert maxs[0] < 1.3*C.hw, f"trait {w:g} : {n} n'a aucun trait en délié ({[round(m) for m in maxs]})"
            assert maxs[-1] > 0.8*C.w, f"trait {w:g} : {n} n'a aucun plein"
        for n in ('ampersand', 'numbersign'):
            ws = [x for pts, ws_ in gl[n].largeurs for x in ws_]
            assert min(ws) < 0.5*C.w and max(ws) > 0.8*C.w, f"trait {w:g} : {n} au trait constant ({min(ws):.0f}–{max(ws):.0f})"
        import check as K                             # (l'épaisseur de la base du 2, mesurée sur l'encre, en
        outs = K.union(B.contours_of(gl['two'], {}), 16)[0]   # travers de la base, là où elle est seule)
        xs = [p[0] for c in outs for p in c]; ep = []
        for k_ in range(1, 20):
            x_ = min(xs)+k_/20*(max(xs)-min(xs)); ys = []
            for c in outs:
                for a_, b_ in zip(c, c[1:]+c[:1]):
                    if (a_[0]-x_)*(b_[0]-x_) < 0: ys.append(a_[1]+(b_[1]-a_[1])*(x_-a_[0])/(b_[0]-a_[0]))
            bas = sorted(y for y in ys if y < 0.3*C.CAP)
            if len(bas) == 2: ep.append(bas[1]-bas[0])
        ep.sort()
        assert ep and ep[len(ep)//2] < 0.8*C.w, f"trait {w:g} : la base du 2 n'est pas un demi-plein ({ep})"


def test_glycine_passe_au_propre():
    """Règle 67 (« il faut repasser par-dessus au propre ») : avec "au_propre", les bords visibles de Glycine (l'encre)
    ont moins de VAGUES (un virage à l'envers de 0,3 à 15° entre deux virages de l'autre sens) qu'avant, et aucune
    lettre n'en gagne. Les repères et la compatibilité sont gardés par les autres contrôles."""
    import check as K, pen as PN
    P1 = charger(os.path.join(ICI, 'glycine.json'))
    assert P1.get('au_propre'), "Glycine sans passe au propre"
    P0 = dict(P1); P0.pop('au_propre')

    def vagues(g):
        n_ = 0
        for c in sum(K.union(B.contours_of(g, {}), 16), []):
            runs = PN._runs_de_virage(list(c)+list(c[:3]))
            for k in range(1, len(runs)-1):
                a, b_, c_ = runs[k-1], runs[k], runs[k+1]
                if 0.3 < b_[1] < 15.0 and a[1] > 0.3 and c_[1] > 0.3 and a[0] == c_[0] != b_[0]: n_ += 1
        return n_
    noms = ('u.eb', 'a', 's', 'three', 'e', 'g', 'S')
    G0 = B.raw_master(P0, 120.0, 0.0)[1]; G1 = B.raw_master(P1, 120.0, 0.0)[1]
    av = {n: vagues(G0[n]) for n in noms}; ap = {n: vagues(G1[n]) for n in noms}
    assert sum(ap.values()) < sum(av.values()), f"la passe au propre n'enlève pas de vagues : {av} -> {ap}"
    assert ap['u.eb'] <= av['u.eb'] and all(ap[n] <= av[n]+1 for n in noms), f"une lettre a plus de vagues : {av} -> {ap}"


def test_simplifier_compatible_et_fidele():
    """Règle 67, la mise au propre des POINTS (simplifier.py) : moins de morceaux (une police TrueType arrondit ses points
    à l'unité ; sur de courtes poignées, l'arrondi cassait la tangente : un escalier sur les bords), la même structure
    dans tous les masters, les extrêmes gardés, et le contour à moins d'une demi-unité du dessin."""
    import simplifier as SP, numpy as np
    from pen import bez
    P = charger(os.path.join(ICI, 'glycine.json'))
    noms = ('a', 'b', 'e', 'g', 's', 'u', 'three', 'S', 'A.s')
    Gs = [B.raw_master(P, w, 0.0)[1] for w in (66.0, 120.0)]
    fins = [{n: {'cs': [(st, list(ops)) for st, ops in B.contours_of(gl[n], {})]} for n in noms} for gl in Gs]
    avant = [{n: [(st, list(ops)) for st, ops in f[n]['cs']] for n in noms} for f in fins]
    av, ap = SP.simplifier(fins, tol=0.5)
    assert ap < 0.8*av, f"trop peu de morceaux fusionnés : {av} -> {ap}"

    def points(c):
        st, ops = c; cur = st; out = [st]
        for o in ops:
            if o[0] == 'c': out += [bez((cur, o[1], o[2], o[3]), k/24) for k in range(1, 25)]
            else: out.append(o[1])
            cur = o[-1]
        return out
    for n in noms:
        types = [[[o[0] for o in ops] for st, ops in f[n]['cs']] for f in fins]
        assert types[0] == types[1], f"{n} : structure différente entre les masters"
        for f, a in zip(fins, avant):
            for c_ap, c_av in zip(f[n]['cs'], a[n]):
                ref = np.array(points(c_av)); nouv = np.array(points(c_ap))
                e = max(SP._ecart(nouv, ref), SP._ecart(ref, nouv))   # (jusqu'à la ligne brisée fine, dans les deux sens)
                assert e < 0.6, f"{n} : le contour simplifié s'écarte du dessin de {e:.2f} u"

# ------------------------------------------------------------------ retours du 1er décembre 2026 (règles 52 à 58)
def _bord_droit(cs, y):
    import check as K
    outs, _ = K.union(cs, 16)
    xs = []
    for q in outs:
        for i in range(len(q)):
            (x1, y1), (x2, y2) = q[i], q[(i+1) % len(q)]
            if (y1-y)*(y2-y) < 0: xs.append(x1+(y-y1)*(x2-x1)/(y2-y1))
    return max(xs)


def test_coin_barre_diagonale():
    """Règle 53 : au coin d'un Z, d'un z, d'un 7, la barre finit sur le bord de la diagonale — juste au-dessus et juste
    au-dessous du bas de la barre, le bord droit de l'encre est au même endroit (à 3 u près), en maigre et en gras, dans
    la base sans (glyphs.py) et la base incise (le trait creusé). Madrier (empattements) garde son débord, voulu."""
    for style in ('sans.json', 'linteau.json'):
        P = charger(os.path.join(ICI, style))
        for w in sorted(P['weights'].values())[::len(P['weights'])-1]:
            C, gl = B.raw_master(P, w, 0.0)[:2]
            for n, H in (('Z', C.CAP), ('z', C.X), ('seven', C.CAP)):
                cs = B.contours_of(gl[n], {}); yb = H-C.W if n != 'z' else H-C.w
                d = _bord_droit(cs, yb+2)-_bord_droit(cs, yb-2)
                assert d < 3.0, f"{style}, trait {w:g} : la barre du haut de {n} dépasse la diagonale de {d:.0f} u"


def test_accents_dans_leur_chasse_et_degages():
    """Règle 55 : un accent ne déborde pas de la chasse de sa lettre (le moteur l'élargit) et garde au moins un
    demi-fût de blanc devant l'encre de toute voisine, crénage compris (build.degager_accents)."""
    import numpy as np, rythme as R
    P = charger(os.path.join(ICI, 'sans.json'))
    fin, kern, w = R.upright(P, max(int(k) for k in P['weights']))
    st = B.stroke_at(P, w)
    for n, d in fin.items():
        if d.get('n_base') is None or not d['cs'][d['n_base']:]: continue
        xs = [p[0] for c in d['cs'][d['n_base']:] for p in flat(c, 8)]
        assert min(xs) > -1 and max(xs) < d['width']+1, f"l'accent de {n} déborde de sa chasse"
        mnA, mxA = B.profile(d['cs'][d['n_base']:])
        for v in ('f', 'l', 'i', 'T', 'V'):
            if v not in fin or (fin[v]['case'] == 'lc' and d['case'] == 'uc'): continue
            mnV, mxV = B.profile(fin[v]['cs'])
            g = fin[v]['width']+kern.get((v, n), 0)+mnA-mxV
            if (~np.isnan(g)).any():
                assert float(np.nanmin(g)) >= 0.5*st-5.5, f"{v}{n} : l'accent est à {float(np.nanmin(g)):.0f} u de la voisine"


def test_plats_alignes_course():
    """Règle 54 : dans la base course, le haut et le bas des lettres à bras plats (S C G 2 3 5) ne dépassent pas : ils
    sont sur la ligne de capitale et la ligne de base, comme la barre du T ; la taille du 3 et la barre du G sont sur la
    barre du H."""
    import check as K
    P = charger(os.path.join(ICI, 'sillage-texte.json'))
    C, gl = B.raw_master(P, B.stroke_at(P, P.get('default_wght', 400)), 0.0)[:2]
    def ys(n):
        outs, _ = K.union(B.contours_of(gl[n], {}), 16); pts = [p for q in outs for p in q]
        return min(p[1] for p in pts), max(p[1] for p in pts)
    for n in ('S', 'C', 'G', 'two', 'five'):
        y0, y1 = ys(n)
        assert abs(y1-C.CAP) < 1.0, f"le haut de {n} est à {y1:.1f} u, la capitale à {C.CAP:g}"
        assert n in ('two',) or abs(y0) < 1.0, f"le bas de {n} est à {y0:.1f} u"


def test_signes_au_trait_des_lettres():
    """Règle 52 : dans les deux bases à contraste (garalde, serif), guillemets, circonflexe, trait d'union, barre
    oblique et degré ont un plein d'au moins 0,6 fût, en maigre et en gras (ils tombaient à 0,3)."""
    import check as K
    for style in ('lutrin.json', 'faste.json'):
        al = [a for a in K.run(charger(os.path.join(ICI, style)), verbose=False)[0] if a[0] == 'SIGNES']
        assert not al, f"{style} : {al[:3]}"



def test_signes_ajoutes_partout():
    """signes_plus.py : toute police (sauf la grille) a | [ ] { } < > ^ ~ * _ \\ $ § ¶ £ … ¡ ¿, chacun en autant de morceaux
    et de contre-formes que le veut check.py, compatible d'un master à l'autre ; le \\ est la barre oblique en miroir ;
    un signe que la base dessine elle-même (la police de code) est gardé tel quel."""
    import check as K, signes_plus as SP
    for style in ('sans.json', 'lutrin.json', 'encre.json', 'glycine.json', 'sillage-titre.json', 'linteau.json'):
        P = charger(os.path.join(ICI, style)); ws = sorted(P['weights'].values()); sl = float(P.get('slant_max', 0))
        empreinte = {}
        for w, s_ in ((ws[0], 0.0), (ws[-1], sl)):
            C, gl = B.raw_master(P, w, s_)[:2]
            for n in SP.SIGNES:
                assert n in gl, f"{style} : {n} manque"
                cs = B.contours_of(gl[n], {}); outs, holes = K.union(cs, 16); m, t = K.FORME[n]
                assert len(outs) in m and len(holes) in t, f"{style}, trait {w:g} : {n} en {len(outs)} morceaux, {len(holes)} trous"
                empreinte.setdefault(n, set()).add(tuple(len(sg) for _, sg in cs))
            a, b = B.bbox(B.contours_of(gl['slash'], {})), B.bbox(B.contours_of(gl['backslash'], {}))
            if s_ == 0.0: assert abs((a[2]-a[0])-(b[2]-b[0])) < 2.0, f"{style} : le \\ n'est pas la barre oblique en miroir"
        assert all(len(v) == 1 for v in empreinte.values()), f"{style} : masters incompatibles {[n for n, v in empreinte.items() if len(v) > 1]}"
    C, gl = B.raw_master(charger(os.path.join(ICI, 'reglette.json')), 54, 0.0)[:2]
    assert getattr(gl['bar'], 'cf_cellule', False) and 'section' in gl, "la police de code a perdu ses signes, ou n'a pas reçu §"


def test_joints_contexte_arriere():
    """joints.py lit le contexte ARRIÈRE d'une variante (l'entrée d'une liaison : a.ebs ne se pose qu'après une forme
    qui sort) : il ne la teste plus seule (308 faux écarts sur Liseron), LIAISONS la vérifie en contexte."""
    import joints
    N = joints.Police(os.path.join(ICI, 'polices', 'alpha-test', 'Liseron[wght].ttf'))
    _, ctx = N.substitutions()
    assert ctx and all(len(x) == 4 for x in ctx)
    assert any(x[1] == 'a.ebs' and x[3] != '' for x in ctx), "a.ebs devrait avoir un contexte arrière"
    assert any(x[1] == 'n.s' and x[3] == '' for x in ctx), "n.s (sans contexte arrière) a disparu"



def test_chiffres_proportionnels_crenes():
    """Chiffres proportionnels : un chiffre ouvert (7 4 2 devant, 1 2 3 4 7 derrière) se crène contre un autre chiffre
    (« 74 », « 17 » étaient à 1,5 fois le blanc de n n) ; des chiffres tabulaires ne le sont jamais."""
    import rythme as RY
    P = charger(os.path.join(ICI, 'sans.json'))
    fin, kern, _ = RY.upright(P, 400)
    assert kern.get(('seven', 'four'), 0) < 0 and kern.get(('one', 'seven'), 0) < 0, "74 / 17 ne sont pas crénés"
    assert not kern.get(('zero', 'zero')), "00 n'a rien à créner"
    Q = dict(P, tabular_figures=True)
    _, kern_t, _ = RY.upright(Q, 400)
    assert not [p for p in kern_t if p[0] in B.CHIFFRES and p[1] in B.CHIFFRES], "des chiffres tabulaires sont crénés"


def test_gabarit_ecriture_se_relit():
    """Le croquis d'écriture (gabarit_ecriture.py → lire_ecriture.py) : les planches se génèrent aux proportions du style,
    et une page photographiée de travers, à l'envers, en perspective, sur une table sombre, se redresse sur ses quatre
    repères : le code de la page se lit, l'encre tombe dans la bonne case, à moins d'un demi-millimètre de sa place."""
    import tempfile, json, numpy as np
    from PIL import Image, ImageDraw
    import gabarit_ecriture as GE, lire_ecriture as LE
    d = tempfile.mkdtemp()
    P = charger(os.path.join(ICI, 'glycine.json'))
    g = GE.construire(P)
    GE.ecrire_pdf(g.pages, os.path.join(d, 'g.pdf'))
    assert open(os.path.join(d, 'g.pdf'), 'rb').read(5) == b'%PDF-' and len(g.pages) == 9
    assert GE.page_capture(g, os.path.join(d, 'c.html')) >= 80
    cap = open(os.path.join(d, 'c.html'), encoding='utf-8').read()          # des lettres détachées seulement
    assert '"n-a"' not in cap and '"o-a"' not in cap and '"mots-01"' not in cap and '"cap-A", "section": "cap", "taille": "case", "lire": "A"' in cap
    c0 = g.plan[2]['cases'][0]; u = c0['hauteur_x_mm']/P['xh']
    assert abs((c0['lignes']['base']-c0['lignes']['xh'])-P['xh']*u) < 1e-6
    plan = {'page_mm': [GE.LARGEUR, GE.HAUTEUR], 'reperes_mm': GE.REPERES, 'cote_repere_mm': GE.COTE_REPERE,
            'code': {'x0_mm': GE.CODE_X, 'y_mm': GE.CODE_Y, 'pas_mm': GE.CODE_PAS, 'cote_mm': GE.CODE_COTE, 'bits': GE.CODE_BITS}}
    # une page 3 dessinée à 8 px/mm : les repères, le code, un trait dans la case n-a (de la base à la hauteur d'x)
    k = 8.0; im = Image.new('RGB', (int(210*k), int(297*k)), (246, 244, 238)); dr = ImageDraw.Draw(im)
    for i, (cx, cy) in enumerate(GE.REPERES):
        dr.rectangle([(cx-3)*k, (cy-3)*k, (cx+3)*k, (cy+3)*k], fill=(15, 15, 15))
        if i == 0: dr.rectangle([(cx-1.3)*k, (cy-1.3)*k, (cx+1.3)*k, (cy+1.3)*k], fill=(246, 244, 238))
    for b in range(GE.CODE_BITS):
        x = GE.CODE_X+b*GE.CODE_PAS
        dr.rectangle([(x-1.6)*k, (GE.CODE_Y-1.6)*k, (x+1.6)*k, (GE.CODE_Y+1.6)*k], outline=(0, 0, 0),
                     fill=(0, 0, 0) if (3 >> (GE.CODE_BITS-1-b)) & 1 else None)
    case = [c for c in g.plan[2]['cases'] if c['id'] == 'n-a'][0]; L = case['lignes']; x0 = case['cadre'][0]+8
    dr.line([(x0*k, L['base']*k), (x0*k, L['xh']*k)], fill=(20, 20, 35), width=4)
    im = im.rotate(183, expand=True, fillcolor=(70, 64, 58))
    fond = Image.new('RGB', (int(im.width*1.15), int(im.height*1.12)), (70, 64, 58))    # la table autour de la feuille
    fond.paste(im, (int(im.width*0.07), int(im.height*0.05))); im = fond
    W, H = im.size
    Hm = LE.homographie([(0, 0), (W, 0), (0, H), (W, H)], [(W*0.03, H*0.02), (W*0.98, 0), (0, H), (W*0.95, H*0.97)])
    im = im.transform((W, H), Image.PERSPECTIVE, list((Hm/Hm[2, 2]).ravel()[:8]), resample=Image.BICUBIC, fillcolor=(70, 64, 58))
    page, code = LE.redresser(np.asarray(im, dtype=float)/255, plan)
    assert page is not None, code
    assert code == 3, f"code de page lu {code}, attendu 3"
    m = LE.encre(page)
    ys, xs = np.where(m[int(case['cadre'][1]*10):int((case['cadre'][1]+case['cadre'][3])*10),
                         int(case['cadre'][0]*10):int((case['cadre'][0]+case['cadre'][2])*10)])
    assert len(ys), "l'encre de la case n-a n'a pas été trouvée"
    haut, bas = ys.min()/10+case['cadre'][1], ys.max()/10+case['cadre'][1]
    assert abs(bas-L['base']) < 0.5 and abs(haut-L['xh']) < 0.5, f"trait à {haut:.2f}–{bas:.2f} mm, attendu {L['xh']:.2f}–{L['base']:.2f}"
    autre = [c for c in g.plan[2]['cases'] if c['id'] == 'n-q'][0]['cadre']
    assert not m[int(autre[1]*10):int((autre[1]+autre[3])*10), int(autre[0]*10):int((autre[0]+autre[2])*10)].any(), "encre fantôme"



def test_croquis_au_propre():
    """croquis.py : un rond tracé à la main (tremblé de ±3 u) devient quelques cubiques fidèles à moins de 8 u ; la
    pointe d'un v est un coin ; deux lettres écartées dans une case font deux essais, et le point du i rejoint la
    sienne."""
    import numpy as np, croquis as CR
    rng = np.random.default_rng(7)
    a = np.linspace(0.0, 2*np.pi, 260)
    P = np.stack([200+180*np.cos(a), 225+215*np.sin(a)], 1)+rng.normal(0, 1.5, (260, 2))
    ms = CR.morceaux(P)
    assert len(ms) == 1, len(ms)
    segs = CR.au_propre(ms[0][0])
    assert 3 <= len(segs) <= 8, len(segs)
    Q = np.concatenate([CR._bezier(s, np.linspace(0, 1, 30)) for s in segs])
    vrai = np.stack([200+180*np.cos(a), 225+215*np.sin(a)], 1)
    ecart = max(float(np.min(np.hypot(*(vrai-q).T))) for q in Q)
    assert ecart < 8.0, ecart
    v = CR.reechantillonner(np.array([[0.0, 450.0], [120.0, 0.0], [240.0, 450.0]]))
    assert len(CR.coins(v)) == 1 and abs(v[CR.coins(v)[0]][1]) < 15
    tr = lambda xs, ys: {'x': list(xs), 'y': list(ys)}
    case = [tr([0, 0, 0, 0], [0, 150, 300, 450]), tr([600, 600, 600, 600], [0, 150, 300, 450]),
            tr([601, 602], [700, 702])]
    assert CR.essais(case) == [[0], [1, 2]]


def test_plume_page_et_retouches():
    """mk_plume.py : la page des lettres détachées se fabrique sans les traits de liaison (la vague tirée à part du q,
    la sortie du v), garde ses versions et son éditeur ; une lettre retouchée dans la page se relit, une lettre non
    retouchée garde la version choisie."""
    import mk_plume as MP
    seg = lambda a, b: [a, [a[0]+(b[0]-a[0])/3, a[1]+(b[1]-a[1])/3], [a[0]+2*(b[0]-a[0])/3, a[1]+2*(b[1]-a[1])/3], b]
    trait = lambda *pts: {'trait': 1, 'morceaux': [[seg(p, q) for p, q in zip(pts, pts[1:])]]}
    S = {'unites': {'xh': 450, 'asc': 760, 'dsc': -250}, 'cases': {
        'min-q': {'lire': 'q', 'essais': [{'traits': [trait([300, 450], [0, 200], [300, 0], [300, -250]),
                                                      trait([200, 470], [560, 400])], 'croquis': [[[0, 0], [1, 1]], [[0, 0]]]}]},
        'min-v': {'lire': 'v', 'essais': [{'traits': [trait([0, 450], [100, 0], [250, 450], [400, 380])], 'croquis': []},
                                          {'traits': [trait([0, 450], [50, 200], [100, 0], [170, 200], [250, 450], [400, 380])], 'croquis': []}]},
        'n-a': {'lire': 'nan', 'essais': [{'traits': [trait([0, 0], [10, 10])], 'croquis': []}]}}}
    L = MP.lettres(S)
    assert sorted(L) == ['q', 'v'] and len(L['q']['variantes'][0]['traits']) == 1
    v1 = L['v']['variantes'][1]['traits'][0]                               # la sortie à plat retirée
    assert len(L['v']['variantes'][0]['traits'][0]) == 4 and len(v1) == 5 and v1[-1][:2] == [250, 450]
    assert L['v']['choix'] == 1 and L['q']['variantes'][0]['croquis'] == [[0, 0, 1, 1]]
    n = L['q']['variantes'][0]['traits'][0]
    assert n[0][:2] == [300, 450] and len(n[0]) == 7 and n[1][6] == 0       # un coin entre deux droites
    html = MP.page(S, 'Essai', 'Glycine')
    assert '/*DONNEES*/' not in html and '__TITRE__' not in html and 'db.doc("lettres/"' in html
    R = MP.lire_retouches(L, {'q': {'choix': 0, 'variantes': {'0': [[[1, 2, 0, 0, 0, 0, 0]]]}}})
    assert R['q'] == [[[1, 2, 0, 0, 0, 0, 0]]] and R['v'] == L['v']['variantes'][1]['traits']

if __name__ == '__main__':
    mots = sys.argv[1:]; tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith('test_') and callable(f)]
    tests = [(n, f) for n, f in tests if not mots or any(m in n for m in mots)]
    rate = 0
    for n, f in tests:
        try: f(); print(f"  ✓ {n}")
        except AssertionError as e: rate += 1; print(f"  ✗ {n} : {e}")
        except Exception as e: rate += 1; print(f"  ✗ {n} : ERREUR {type(e).__name__} : {e}")
    print(f"{len(tests)-rate}/{len(tests)} tests passent." + ("" if not rate else " Corrige avant de continuer."))
    sys.exit(1 if rate else 0)
