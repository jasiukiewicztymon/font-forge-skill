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
