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
