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
