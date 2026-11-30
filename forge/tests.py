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


# ------------------------------------------------------------------ GOTHIQUE : la lettre brisée (base « gothique », Psautier)
GOTHIQUE = 'psautier.json'


def test_gothique_regles_des_bases():
    """Les règles que gardent les tests des bases (aucune dent, un seul axe pour les signes, trait d'union bas de casse,
    variantes déclarées) valent aussi pour la gothique : on rejoue ces tests sur son style."""
    global BASES
    avant = BASES
    try:
        BASES = (GOTHIQUE,)
        for t in (test_dent_aucune_dans_les_bases, test_axe_des_signes, test_trait_d_union_apres_une_minuscule,
                  test_variantes_declarees):
            t()
    finally:
        BASES = avant


def test_gothique_amplitude():
    """Règle 29 sur la lettre brisée : la sortie du bas de c et de e (le délié qui remonte de la pointe) revient aussi
    loin en gras qu'en maigre. (proportions.retours ne lit pas la gothique : ses lettres sont plus étroites que ce
    qu'il mesure.) On lit, dans le tiers du bas, jusqu'où va l'encre à droite, en part de la largeur entre les axes."""
    import numpy as np
    def retour(quoi, n):
        P, C, gl = master(GOTHIQUE, quoi); cs = B.contours_of(gl[n], {}); mn, mx = B.profile(cs)
        x0, y0, x1, y1 = boite(gl[n]); z = (B.YS >= y0) & (B.YS <= y0+0.30*(y1-y0))
        return (np.nanmax(mx[z])-x0-C.w)/(x1-x0-C.w)
    for n in ('c', 'e'):
        a, b = retour('maigre', n), retour('gras', n)
        assert abs(a-b) < 0.08, f"{GOTHIQUE} : le bas du {n} revient à {100*a:.0f} % en maigre et {100*b:.0f} % en gras"


def test_gothique_bec_carre():
    """Le bec de la gothique est le bec plat du calame aux coins vifs (un super-ovale) : avec p = 2, il redonne point pour
    point l'ellipse du calame ; à toute graisse, un fût fait l'épaisseur demandée, le plein la largeur du bec, le délié
    (un trait dans l'angle du bec) son épaisseur."""
    import math, gestes, gothique
    for deg in (30.0, 40.0, 45.0):
        e, c = gestes.Nib(50.0, 15.0, deg), gothique.BecCarre(50.0, 15.0, deg, 2.0)
        for k in range(72):
            n = (math.cos(math.radians(5*k)), math.sin(math.radians(5*k)))
            assert max(abs(x-y) for x, y in zip(e.sup(n), c.sup(n))) < 1e-9, "BecCarre(p=2) n'est plus l'ellipse du calame (gestes.Nib)"
    for quoi in ('maigre', 'gras'):
        P, C, gl = master(GOTHIQUE, quoi); nb = C.nib
        assert abs(2*C.vx-C.w) < 1e-6, f"{quoi} : un fût du bec carré fait {2*C.vx:.2f} u au lieu de {C.w:.2f}"
        assert abs(2*nb.half(nb.u)-C.S) < 1e-6, f"{quoi} : le plein (en travers du bec) ne vaut plus la largeur du bec"
        assert abs(2*nb.half(nb.v)-2*nb.b) < 1e-6, f"{quoi} : le délié (dans l'angle du bec) ne vaut plus l'épaisseur du bec"


def test_gothique_un_contour_par_lettre():
    """La gothique est faite de traits droits et du bec posé à chaque coin : le moteur doit pouvoir les SOUDER en un
    contour, la même soudure à toutes les graisses (sinon : alerte SOUDURE, et des morceaux qui se superposent — un pied
    de fût resté à part se lit comme un point au pied de la lettre, alerte FAUX POINT)."""
    P = charger(os.path.join(ICI, GOTHIQUE))
    raw = [B.raw_master(P, m['w'], m['slant']) for m in B.design_space(P)]
    topo = B.learn_welds(P); bad = B.check_welds(P, topo, raw)
    assert not bad, f"{GOTHIQUE} : soudure qui change avec la graisse : {' '.join(sorted(bad))}"
    soudees = sum(1 for t in topo.values() if t)
    assert soudees >= 100, f"{GOTHIQUE} : {soudees} glyphes soudés seulement"


def test_gothique_coins_nets():
    """Un coin de lettre brisée est fait par le bec posé, pas par un onglet : au coin d'une barre et d'un fût (le haut du
    5), rien ne dépasse le haut de la barre ; à la pointe d'une ogive (le o), le haut est exactement sur le repère."""
    for quoi in ('maigre', 'gras'):
        P, C, gl = master(GOTHIQUE, quoi)
        assert abs(boite(gl['five'])[3]-P['cap']) < 0.5, f"{quoi} : le haut du 5 est à {boite(gl['five'])[3]:.1f}, pas sur la capitale"
        assert abs(boite(gl['o'])[3]-(P['xh']+P['ov']*P['xh'])) < 0.5, f"{quoi} : la pointe du o n'est pas sur le repère"
        assert abs(boite(gl['o'])[1]+P['ov']*P['xh']) < 0.5, f"{quoi} : la pointe du bas du o n'est pas sur le repère"


def _silhouette(gl, n, px=24, retourne=None):
    """La lettre peinte à `px` pixels par cadratin (calée sur sa gauche et sur la ligne de base) : un tableau de booléens.
    retourne = la hauteur d'x : la lettre tournée d'un demi-tour dans la bande des minuscules (un u devient un n)."""
    import numpy as np
    from PIL import Image, ImageDraw
    import check as K
    outs, holes = K.union(B.contours_of(gl[n], {}), 8)
    if retourne:
        xs = [p[0] for q in outs for p in q]; m_ = min(xs)+max(xs)
        outs, holes = [[(m_-p[0], retourne-p[1]) for p in q] for q in outs], [[(m_-p[0], retourne-p[1]) for p in q] for q in holes]
    x0 = min(p[0] for q in outs for p in q); s = px/1000.0; Hh = int(1.2*px)
    im = Image.new('L', (px, Hh), 0); d = ImageDraw.Draw(im)
    for q, v in [(o, 255) for o in outs]+[(h, 0) for h in holes]:
        d.polygon([((p[0]-x0)*s, Hh-0.25*px-p[1]*s) for p in q], fill=v)
    return np.array(im) > 127


# Seuils relevés sur les cinq autres bases (sans, faste, sillage-texte, roseau, encre), lettres peintes à 24 px par
# cadratin : n-u 28 à 51 %, c-e 35 à 43, f-s 69 à 74, i-l 11 à 41, r-t 53 à 77, m-w 72 à 80, h-b 34 à 48. La gothique
# a le droit d'être plus serrée que les linéales (m et w y sont faits des mêmes fûts), pas de confondre.
CONFUSIONS = {('n', 'u'): 0.28, ('c', 'e'): 0.30, ('f', 's'): 0.50, ('i', 'l'): 0.12, ('r', 't'): 0.35, ('m', 'w'): 0.35,
              ('h', 'b'): 0.30, ('o', 'e'): 0.25}


def test_gothique_confusions_lisibles():
    """Lettre brisée : les paires que la textura confond (n et u, m et w, c et e, f et s, i et l, r et t) restent
    distinctes en petit corps (24 px par cadratin), autant que dans les autres bases. Retour de dessin : un n dont le
    premier fût porte un losange de tête, comme le u, est le u retourné — 15 % d'écart seulement, il se lit u ; depuis,
    l'épaule du n naît du coin de son fût. La mesure voit ce défaut : le u retourné, comparé au u, reste sous le seuil."""
    P, C, gl = master(GOTHIQUE, 'defaut')
    diff = lambda A, B_: (A ^ B_).sum()/max((A | B_).sum(), 1)
    ecart = lambda a, b: diff(_silhouette(gl, a), _silhouette(gl, b))
    assert ecart('n', 'n') == 0, "la mesure des confusions ne voit plus rien"
    n_a_tete = _silhouette(gl, 'u', retourne=P['xh'])                # le n à losange de tête : le u tourné d'un demi-tour
    assert diff(n_a_tete, _silhouette(gl, 'u')) < CONFUSIONS[('n', 'u')], "la mesure ne voit plus la confusion d'un n à tête avec le u"
    for (a, b), s in CONFUSIONS.items():
        e = ecart(a, b)
        assert e >= s, f"{a} et {b} ne diffèrent que de {100*e:.0f} % de leur encre à 24 px (il en faut {100*s:.0f}) : ils se confondront en petit corps"


def test_plume_mesure_les_cotes():
    """check.points_de_mesure : un anneau fait de côtés droits (lettre brisée) se mesure au milieu de ses côtés — à ses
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


def test_gothique_points_compatibles():
    """Une police variable exige, dans chaque contour, le même nombre de points à toutes les graisses, APRÈS l'arrondi
    à l'unité : deux sommets distants de moins d'une unité qui se confondent dans un master, et pas dans l'autre, font
    échouer la construction (fontmake : « differing number of points »). Retour : le & de la gothique, dont l'œil se
    refermait au plus gras. On compte comme le stylo du fichier UFO (un dernier point égal au premier est fusionné)."""
    P = charger(os.path.join(ICI, GOTHIQUE)); ms, fins, kerns, topo, bad, raw = B.family(P)
    R = lambda p: (int(round(p[0])), int(round(p[1])))

    def compte(cs):
        out = []
        for s, g in cs:
            pts = [R(s)]+[R(x[-1]) for x in (g[:-1] if g and g[-1][0] == 'l' else g)]
            out.append(len(pts)-(1 if len(pts) > 1 and pts[-1] == pts[0] else 0))
        return out
    assert compte([((0, 0), [('l', (10, 0)), ('l', (10, 10)), ('l', (0.2, 0.1)), ('l', (0, 0))])]) == [3], "le compte ne voit plus un point fusionné"
    ref = {n: compte(d['cs']) for n, d in fins[ms[0]['name']].items()}
    for m in ms[1:]:
        for n, d in fins[m['name']].items():
            c = compte(d['cs'])
            assert c == ref[n], f"{GOTHIQUE} : {n} a {c} points par contour à {m['name']}, {ref[n]} à {ms[0]['name']} : la police ne se construira pas"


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
