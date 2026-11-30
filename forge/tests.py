"""tests.py — les tests automatisés de la forge : chaque retour devenu règle a ici un test qui échoue si le défaut revient.

    python3 tests.py              tous les tests (une à deux minutes)
    python3 tests.py dent axe     seulement ceux dont le nom contient un de ces mots

Un test fait deux choses : il FABRIQUE le défaut (ou le cherche) et vérifie que la mesure le voit ; il vérifie que les
bases de la forge ne l'ont pas. Lance-les après avoir touché à pen.py, gestes.py, build.py, check.py ou à une recette
de base. Quand un défaut signalé devient une règle (guide 09), ajoute son test ici : une fonction `test_<nom>` qui lève
AssertionError avec une phrase disant ce qui ne va pas. Les tests ne remplacent pas check.py (qui contrôle UNE police) :
ils contrôlent que les contrôles et les bases tiennent toujours.
"""
import os, sys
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
