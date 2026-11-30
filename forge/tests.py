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


# ------------------------------------------------------------------ POCHOIR (option du moteur, règle 35) : une ouverture par contre-forme
def test_pochoir_ponts():
    """L'option "pochoir" (opt_pochoir.py). Sans la clé, raw_master rend les contours des recettes, au point près. Avec
    elle, FORME attend les morceaux et les contre-formes que donnent les ponts, et les lettres les ont en maigre comme en
    gras, avec les mêmes points ; un anneau tout en courbe (o, 0) et le e (sa barre arrive sur une courbe) restent
    entiers ; la panse du b se sépare du fût par un jour VERTICAL, parallèle au fût, large de 0,45 × trait + 22."""
    import check as K, opt_pochoir as O
    P = charger(os.path.join(ICI, 'sans.json'))
    R = B.recipes(P); brut = R.build_glyphs(R.Ctx(P, 72.0, 0.0)); _, gl = B.raw_master(P, 72.0, 0.0)
    assert all(B.contours_of(gl[n], {}) == B.contours_of(brut[n], {}) for n in gl), "sans la clé \"pochoir\", raw_master a changé des contours"
    Q = dict(P, pochoir={'largeur': [0.45, 22]})
    forme = O.formes(Q, K.FORME); ws = sorted(Q['weights'].values()); vus = {}
    for n in ('o', 'zero', 'e', 'O'):
        assert forme[n] == K.FORME[n] and n not in O.decider(Q), f"pochoir : {n} est tout en courbe (ou sa barre arrive sur une courbe) : il ne se coupe pas"
    assert forme['b'] == ({2}, {0}) and forme['H'] == ({3}, {0}), f"pochoir : FORME attend b {forme['b']}, H {forme['H']}"
    for w in (ws[0], ws[-1]):
        _, gp = B.raw_master(Q, w, 0.0); vus[w] = gp
        for n, (m, h) in forme.items():
            if n not in gp: continue
            outs, holes = K.union(B.contours_of(gp[n], {}))
            assert len(outs) in m and len(holes) in h, f"pochoir, trait {w:g} : {n} a {len(outs)} morceau(x) et {len(holes)} contre-forme(s) fermée(s)"
    sig = lambda g: [[x[0] for x in c[1]] for c in B.contours_of(g, {})]
    for n in ('b', 'B', 'E', 'H', 'M', 'A', 'four', 'numbersign'):
        assert sig(vus[ws[0]][n]) == sig(vus[ws[-1]][n]), f"pochoir : {n} n'a pas les mêmes points en maigre et en gras"
    for w in (ws[0], ws[-1]):
        outs, _ = K.union(B.contours_of(vus[w]['b'], {}))
        fut, panse = sorted(outs, key=lambda c: min(p[0] for p in c))
        gap = min(p[0] for p in panse)-max(p[0] for p in fut); att = 0.45*w+22
        assert abs(gap-att) < 0.5, f"pochoir, trait {w:g} : le jour du b fait {gap:.1f} u, attendu {att:.1f} (0,45 × trait + 22)"
        x0 = min(p[0] for p in panse); bord = [p for p in panse if abs(p[0]-x0) < 0.5]
        assert max(p[1] for p in bord)-min(p[1] for p in bord) > 0.5*w, f"pochoir, trait {w:g} : le jour du b n'est pas vertical (parallèle au fût)"


def test_pochoir_avant_chaque_intersection_droite():
    """La règle du pochoir, sur une base à trait constant (sans) et une base à contraste (faste). Les mots de la personne :
    « avant toute intersections » ; puis « on ne coupe pas les courbes », « un hashtag doit ressembler à un hashtag ».
    Chaque pont est À UNE INTERSECTION : son ancre est sur le bord du trait CONTINU, à moins d'un demi-trait de l'encre du
    trait qui s'arrête ; le trait continu y est DROIT ; le trait qui s'arrête est droit, ou c'est une panse qui arrive sur
    un fût. Aucun pont dans un anneau tout en courbe (o O 0 ° 8). Un signe a une coupure au plus. Après la coupe, en
    maigre et en gras, aucun morceau qui ne tient à rien (une pièce ramassée de moins d'un point et demi)."""
    import opt_pochoir as O
    for style in ('sans.json', 'faste.json'):
        P = charger(os.path.join(ICI, style)); Q = dict(P, pochoir=True); r = O.reglages(Q); dec = O.decider(Q)
        masters = O._masters_de_test(Q); C, gl = masters[0]
        assert dec, f"{style} : le pochoir ne pose aucun pont"
        for n in ('o', 'O', 'zero', 'degree', 'eight'):
            assert n not in dec, f"{style} : {n} est tout en courbe, il ne se coupe pas ({len(dec[n])} pont(s))"
        for n, ponts in dec.items():
            if O._signe(n): assert len(ponts) <= 1, f"{style} : le signe {n} a {len(ponts)} coupures (une au plus)"
            g = gl[n]; pieces = O._pieces(g); ww = O._ww(C, g); axes = [O._axe(pc) for pc in pieces]
            for p in ponts:
                s, k = p['arrete'], p['continu']; A = O._ancre(pieces, p['appui'])
                assert p['appui'][0] == k, f"{style} : le pont {s}→{k} de {n} ne s'appuie pas sur le trait continu"
                encre = O._aplat(pieces[s][1], 16)
                d = 0.0 if O._enroulement(A, encre) else min(O.dist(A, q) for c in encre for q in c)
                assert d < 0.5*ww, f"{style} : le pont {s}→{k} de {n} est loin de l'intersection ({d:.0f} u)"
            # chaque pont est à une intersection que la règle laisse couper : le trait continu y est droit ; le trait qui
            # s'arrête est droit, ou c'est une panse devant un fût
            inters = O._intersections(pieces, axes, r['contraste'], O._ornements(g, pieces))
            for p in ponts:
                assert (p['arrete'], p['continu']) in {i[:2] for i in inters}, f"{style} : le pont {p['arrete']}→{p['continu']} de {n} n'est pas à une intersection droite"
            for s_, k_, genre, run in inters:
                us = O._u_en(axes[s_], run); Ps = axes[s_]['f'](us)[0]; N = 64*axes[k_]['n']
                uk = min(min((O.dist(axes[k_]['f'](axes[k_]['n']*j/N)[0], Ps), axes[k_]['n']*j/N) for j in range(N+1))[1], axes[k_]['n']-1e-9)
                assert any(O._droit_en(axes[k_], min(max(uk+e, 0.0), axes[k_]['n']-1e-9)) for e in (0.0, -0.05, 0.05)), \
                    f"{style} : dans {n}, le trait {s_} s'arrête devant une courbe"
                if not O._droit_en(axes[s_], us):
                    assert O._rangs(axes[k_], uk, r['contraste'])['fut'], f"{style} : dans {n}, une courbe s'arrête devant un trait qui n'est pas un fût"
        for C, gl in masters[1:3]:
            _, gp = B.raw_master(Q, C.w, 0.0)
            for n in dec:
                outs = O._union([q for c in B.contours_of(gp[n], {}) for q in [flat(c, 12)]])[0]
                mi = O._miettes(outs, O._pieces(gl[n]), gl, O._ww(C, gl[n]))
                assert not mi, f"{style}, trait {C.w:g} : {n} a un morceau qui ne tient à rien ({mi[0][0]:.0f} u², point : {O._point(gl, O._ww(C, gl[n]))[0]:.0f})"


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
