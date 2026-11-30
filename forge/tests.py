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
