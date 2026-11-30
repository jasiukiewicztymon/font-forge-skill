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


# ------------------------------------------------------------------ ÉCRITURE ATTACHÉE (base « attachee », Sarment)
ATTACHEE = 'sarment.json'


def test_attachee_liaisons_sur_une_droite():
    """Chaque minuscule entre et sort sur LA droite de liaison (basse) ou sur le pont (haut), par un trait droit assez
    long pour cacher le bout rond de la voisine (Lj ≥ 2e + ½ trait) ; la chasse dessinée tombe sur la jonction."""
    import attachee as Att
    from pen import dist
    for quoi in ('maigre', 'gras'):
        P, C, gl = master(ATTACHEE, quoi)
        assert C.Lj >= 2*C.e+C.w/2, f"{quoi} : la partie droite d'une liaison ({C.Lj:.0f} u) ne cache plus le bout rond de la voisine"
        fins = {'bas': lambda W: (C.tf((W-C.e*C.u[0], C.yj-C.e*C.u[1])), C.tf((W+C.e*C.u[0], C.yj+C.e*C.u[1]))),
                'haut': lambda W: (C.tf((W-C.ah-C.e, C.top)), C.tf((W-C.ah+C.e, C.top)))}
        debuts = {'bas': (C.tf((-C.e*C.u[0], C.yj-C.e*C.u[1])), C.tf((C.e*C.u[0], C.yj+C.e*C.u[1]))),
                  'haut': (C.tf((-C.ah-C.e, C.top)), C.tf((-C.ah+C.e, C.top)))}
        droits = lambda g: [s for s in g.skel if s[0] == 'L' and dist(s[1], s[2]) >= C.Lj+C.e-0.01]
        for n, g in gl.items():
            ent, sor = Att.forme(n)
            if sor is None: continue
            a, b = fins[sor](g.width)
            assert any(dist(s[2], b) < 0.01 and abs((s[2][0]-s[1][0])*(b[1]-a[1])-(s[2][1]-s[1][1])*(b[0]-a[0])) < 1e-3*dist(s[1], s[2])*dist(a, b)
                       for s in droits(g)), f"{n} ({quoi}) : la sortie ne finit pas sur la droite de liaison {sor}e, à sa chasse"
            if ent is None: continue
            a, b = debuts[ent]
            assert any(dist(s[1], a) < 0.01 for s in droits(g)), f"{n} ({quoi}) : l'entrée ne part pas de la droite de liaison {ent}e"


def test_attachee_liees_et_substitutions():
    """LIEES : une sortie basse se lie à une entrée basse, une sortie haute (b o v w r) à une forme « .haute » ; rien
    d'autre. Les règles calt : la forme « .haute » après un pont, la forme « .debut » quand aucune lettre ne précède."""
    import attachee as Att
    oui = [('n', 'n'), ('a', 'eacute'), ('o', 'n.haute'), ('ocircumflex', 'u.haute'), ('r.haute', 'e.haute'), ('o.debut', 'a.haute')]
    non = [('o', 'n'), ('n', 'n.haute'), ('n', 'A'), ('A', 'n'), ('n', 'period'), ('n', 'a.debut')]
    for a, b in oui: assert Att.LIEES(a, b), f"LIEES({a}, {b}) devrait être vrai"
    for a, b in non: assert not Att.LIEES(a, b), f"LIEES({a}, {b}) devrait être faux"
    fea = B.features_fea(charger(os.path.join(ICI, ATTACHEE)), None)
    for r in ("n' by n.haute;", "eacute' by eacute.haute;", "ignore sub @mot a';", "sub a' by a.debut;", "hyphen' by hyphen.bdc;"):
        assert r in fea, f"la règle « {r} » n'est plus écrite dans calt"
    assert fea.index("n' by n.haute;") < fea.index("ignore sub @mot a';"), "les formes de début de mot doivent passer après APRES"


def test_attachee_pas_de_crenage_entre_lettres_liees():
    """Deux lettres qui se lient ne se crénent pas (la liaison bougerait) ; une capitale suivie d'une minuscule, oui."""
    import attachee as Att
    P = charger(os.path.join(ICI, ATTACHEE))
    ms, fins, kerns, topo, bad, raw = B.family(P)
    for wg, k in kerns.items():
        liees = [p for p in k if Att.LIEES(*p)]
        assert not liees, f"graisse {wg} : paires liées crénées : {liees[:5]}"
    assert any(Att.forme(b)[0] is not None for (a, b) in kerns[min(kerns)] if a in ('T', 'V', 'W', 'Y')), "plus aucun crénage capitale + minuscule"


def test_attachee_arches_du_m_egales():
    """m (dont check.py ne lit pas les blancs dans une écriture attachée) : ses deux arches ont la même largeur."""
    import analyse as A_
    for quoi in ('maigre', 'gras'):
        P, C, gl = master(ATTACHEE, quoi)
        polys = [flat(c, 10) for c in B.contours_of(gl['m'], {})]
        rr = A_.runs(polys, 0.30*P['xh'], 1)[1:]                          # sans l'entrée, à gauche du premier fût
        g0, g1 = rr[1][0]-rr[0][1], rr[2][0]-rr[1][1]
        assert min(g0, g1) > 0.85*max(g0, g1), f"m ({quoi}) : arches de {g0:.0f} et {g1:.0f} u"


def test_attachee_controles_adaptes_sans_affaiblir():
    """Les contrôles adaptés à l'écriture attachée (ÉQUILIBRE avec la pente de dessin, o, m et w sautés) ne changent rien
    pour une base qui ne déclare ni LIEES ni « inclinaison »."""
    import check as K
    for st in BASES:
        P = charger(os.path.join(ICI, st))
        assert not hasattr(B.recipes(P), 'LIEES') and 'inclinaison' not in P, f"{st} : la base se déclarerait attachée"
    P = charger(os.path.join(ICI, ATTACHEE)); R = B.recipes(P)
    assert hasattr(R, 'LIEES') and P.get('inclinaison'), "sarment.json : la base attachée ne déclare plus LIEES ou sa pente"


def test_attachee_liaisons_police_construite():
    """liaisons.py (appelé par joints.py) : sur la police construite, deux n se lient sans trou ni marche ; une
    minuscule suivie d'une capitale ne se lie pas (TROU) ; une seconde lettre décalée de 6 u fait une MARCHE ou un TROU."""
    import joints, liaisons as L
    ttf = os.path.join(ICI, 'polices/alpha-test/Sarment[wght].ttf')
    if not os.path.exists(ttf): return
    N = joints.Police(ttf)
    J = L.jonctions(N, N.graisses[0])
    assert L.mesurer(N, 'nn', N.graisses[0], J)[0] == 'ok', "« nn » ne se lie plus proprement"
    assert L.mesurer(N, 'nA', N.graisses[0], J)[0] == 'trou', "une minuscule et une capitale ne devraient pas se lier"
    forme = N.forme
    N.forme = lambda t, w, f=None: (lambda r: (r[0], r[1], [r[2][0]+6]+r[2][1:]))(forme(t, w, f))
    try: assert L.mesurer(N, 'nn', N.graisses[0], J)[0] in ('marche', 'trou'), "un décalage de 6 u à la jonction n'est plus vu"
    finally: N.forme = forme
    assert N.forme('bonjour', 400)[0] == ['b', 'o.haute', 'n.haute', 'j', 'o', 'u.haute', 'r'], "calt : « bonjour » mal mis en forme"
    assert N.forme('a', 400)[0] == ['a.debut'] and N.forme('na', 400)[0] == ['n', 'a'], "calt : la forme de début de mot n'est plus posée"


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
