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


# ------------------------------------------------------------------ ÉCRITURE ATTACHÉE (base « attachee », Liseron)
# La base se fait en deux temps : une italique aux lettres DÉTACHÉES, validée telle quelle ; puis leurs raccords (calt).
ATTACHEE = 'liseron.json'


def test_attachee_formes_et_regles():
    """Chaque minuscule a ses dix formes (seule, début, et fin ou milieu de mot après chacune des quatre familles de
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


def test_attachee_jonctions_sur_la_frontiere():
    """Toute sortie finit tout droit sur la frontière droite (la chasse), toute entrée part tout droit de la frontière
    gauche, à la hauteur et dans la direction de sa famille, et dépasse de e : les deux traits se recouvrent, la
    jonction ne se voit pas."""
    import attachee as Att
    from pen import dist
    for quoi in ('maigre', 'gras'):
        P, C, gl = master(ATTACHEE, quoi)
        sp = B.spacing(P, C, gl, {})[0]
        J = {k: ((0.0, C.yJ), C.u) for k in 'bc'}
        J.update({k: ((0.0, C.yc), (1.0, 0.0)) for k in 'hk'})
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
    jambages, s cursif)."""
    from pen import dist
    for quoi in ('maigre', 'gras'):
        P, C, gl = master(ATTACHEE, quoi)
        for n in 'a b d h i l m n o p r t u v w dotlessi'.split():
            ref = [s for s in gl[n].skel]
            for s_ in ('.s', '.ebs', '.ehs', '.eks', '.ecs'):
                g = gl[n+s_]; dx = g.dx
                bouge = lambda s: tuple([s[0]]+[(p[0]+dx, p[1]) for p in s[1:]])
                pareil = lambda s, t: s[0] == t[0] and all(dist(p, q) < 1e-6 for p, q in zip(s[1:], t[1:]))
                garde = [s for s in ref if any(pareil(bouge(s), t) for t in g.skel)]
                # tout est là, tel quel (la sortie s'ajoute au bout) ; seul le dernier bras de v w tourne à plat avant son bout
                assert len(garde) >= len(ref)-(1 if n in "vw" else 0), f"{n+s_} ({quoi}) : {len(ref)-len(garde)} pièces de la lettre seule ont changé"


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
    assert N.forme('a', 400)[0] == ['a'] and N.forme('Noé', 400)[0] == ['N', 'o.s', 'eacute.eh'], "calt : formes isolée et de début"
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


def test_attachee_formes_italiques():
    """Une italique sans boucles : a et g à un étage (une contre-forme), aucune forme déclarée « voulue » hors norme."""
    import check as K
    P, C, gl = master(ATTACHEE, 'defaut')
    assert not P.get('formes_voulues'), "l'italique n'a pas de forme hors norme à déclarer"
    for n, trous in (('a', 1), ('g', 1), ('e', 1), ('b', 1), ('d', 1), ('n', 0), ('f', 0), ('k', 0), ('y', 0)):
        outs, holes = K.union(B.contours_of(gl[n], {}))
        assert (len(outs), len(holes)) == (1, trous), f"{n} : {len(outs)} morceau(x), {len(holes)} contre-forme(s) au lieu de 1 et {trous}"


def test_attachee_mesures_dans_la_pente():
    """Une pente de DESSIN (« inclinaison ») se mesure le long de la pente : l'ouverture du c, du s, du C, du 2 est vue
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
    for n, cote in (('c', 0.88), ('s', 0.12), ('s', 0.88), ('C', 0.88), ('two', 0.12)):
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
