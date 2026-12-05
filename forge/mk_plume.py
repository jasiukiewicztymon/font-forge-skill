"""mk_plume.py — la page qui présente une police d'écriture et la fait retoucher à l'outil plume.

    python3 mk_plume.py squelettes.json -o plume.html [--titre "Tes minuscules"] [--famille Glycine]

Entrée : les squelettes au propre que croquis.py tire d'une page de capture (une case par lettre, plusieurs essais
par case). Sortie : une page HTML autonome qui
  - écrit un texte d'essai avec ces lettres, habillées d'une plume pointue (plein en descendant, délié en montant),
    graisse, contraste, pente et approche réglables ;
  - ouvre chaque lettre dans un éditeur de courbes de Bézier : outil Sélection (déplacer points et poignées, cadre de
    sélection, flèches), outil Plume (cliquer sur un trait ajoute un point, sur un point le retire, dans le vide
    commence ou prolonge un trait, glisser tire les poignées), point lisse ou anguleux (double-clic), sens du trait,
    annuler, revenir au croquis ;
  - garde les retouches dans la base de l'artefact (collection « lettres », un document par lettre :
    {"choix": version, "variantes": {"<k>": traits}, "maj": ms}), sinon dans le navigateur.

Un trait est une liste de nœuds [x, y, ex, ey, sx, sy, lisse] en unités de police (ligne de base 0, y vers le haut) ;
(ex, ey) et (sx, sy) sont les poignées d'entrée et de sortie, relatives au nœud ; un trait d'un seul nœud est un
point. lire_retouches() relit ce format.

Ce que la page ne montre pas : les traits de liaison (la police est présentée en lettres détachées). Les traits tirés
à part pour lier et les sorties vers la lettre suivante sont retirés selon SANS_LIAISON ; le mot « nan » et les cases
libres sont laissés de côté.
"""
import argparse, json, os, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))

# Ce qui, dans les croquis du 4 décembre 2026, ne sert qu'à lier une lettre à la suivante.
# (case, essai) -> [("trait", i)] retire le trait i ; [("fin", i, n)] garde les n premiers segments du trait i.
SANS_LIAISON = {
    ('min-b', 0): [('fin', 0, 9)],          # la sortie à plat au haut du corps
    ('min-o', 0): [('fin', 0, 9)],          # la sortie après la petite boucle
    ('min-o', 1): [('trait', 1)],           # la liaison du haut tirée à part
    ('min-p', 1): [('trait', 1)],
    ('min-p', 2): [('trait', 1)],
    ('min-q', 0): [('trait', 1)],           # la vague de liaison
    ('min-s', 2): [('trait', 1)],           # la liaison à mi-hauteur
    ('min-y', 1): [('trait', 1)],           # le petit drapeau du haut
    ('min-v', 0): [('fin', 0, 6)],          # la sortie en vague
    ('min-v', 1): [('fin', 0, 4)],          # la sortie à plat
    ('min-w', 0): [('fin', 0, 9)],          # la boucle et la sortie du haut
    ('min-w', 1): [('fin', 0, 6)],
    ('min-w', 2): [('fin', 0, 6)],
}
# La version montrée d'abord : la plus simple (sans entrée, sans boucle de liaison).
DEFAUT = {'a': 1, 'b': 1, 'd': 1, 'e': 1, 'g': 2, 'i': 1, 'j': 1, 'l': 1, 'm': 1, 'o': 1, 'p': 1, 'r': 1, 'v': 1,
          'w': 2, 'y': 1, 'z': 1}


def noeuds(segments, coins=()):
    """Une chaîne de cubiques [[P0, P1, P2, P3], ...] -> nœuds [x, y, ex, ey, sx, sy, lisse]. Un nœud est lisse quand
    ses deux poignées sont opposées (à 12° près) ; un nœud sans poignée d'un côté prend la direction de l'autre."""
    import math
    N = [[segments[0][0][0], segments[0][0][1], 0.0, 0.0, 0.0, 0.0, 0]]
    for P0, P1, P2, P3 in segments:
        a = N[-1]
        a[4], a[5] = P1[0]-P0[0], P1[1]-P0[1]
        N.append([P3[0], P3[1], P2[0]-P3[0], P2[1]-P3[1], 0.0, 0.0, 0])
    for n in N[1:-1]:
        le, ls = math.hypot(n[2], n[3]), math.hypot(n[4], n[5])
        if le > 1e-6 and ls > 1e-6:
            c = -(n[2]*n[4]+n[3]*n[5])/(le*ls)
            n[6] = 1 if c > math.cos(math.radians(12)) else 0
    return [[round(v) if i < 6 else v for i, v in enumerate(n)] for n in N]


def trait_en_noeuds(t, garder=None):
    if 'point' in t:
        return [[round(t['point'][0]), round(t['point'][1]), 0, 0, 0, 0, 0]]
    segs = [s for m in t['morceaux'] for s in m]
    if garder is not None:
        segs = segs[:garder]
    return noeuds(segs)


def lettres(squelettes):
    """{lettre: {"variantes": [{"traits", "croquis"}], "choix"}} pour les cases min-a ... min-z."""
    out = {}
    for cid, case in squelettes['cases'].items():
        if not cid.startswith('min-') or len(cid) != 5:
            continue
        l = cid[-1]
        vs = []
        for k, e in enumerate(case['essais']):
            ops = SANS_LIAISON.get((cid, k), [])
            ote = {o[1] for o in ops if o[0] == 'trait'}
            fin = {o[1]: o[2] for o in ops if o[0] == 'fin'}
            traits, croquis = [], []
            for i, t in enumerate(e['traits']):
                if i in ote:
                    continue
                traits.append(trait_en_noeuds(t, fin.get(i)))
                j = i                                       # croquis.py range les croquis dans l'ordre des traits
                if 'point' not in t and 0 <= j < len(e.get('croquis', [])):
                    pl = e['croquis'][j]
                    pl = pl[::3] + ([pl[-1]] if (len(pl)-1) % 3 else [])
                    croquis.append([round(c) for p in pl for c in p])
            vs.append({'traits': traits, 'croquis': croquis})
        out[l] = {'variantes': vs, 'choix': min(DEFAUT.get(l, 0), len(vs)-1)}
    return dict(sorted(out.items()))


def page(squelettes, titre='Tes minuscules', famille='Glycine', cle=None):
    tpl = open(os.path.join(HERE, 'plume_tpl.html'), encoding='utf-8').read()
    data = {'unites': squelettes.get('unites', {'xh': 450, 'asc': 760, 'dsc': -250}), 'lettres': lettres(squelettes)}
    cle = cle or unicodedata.normalize('NFD', titre).encode('ascii', 'ignore').decode().lower().replace(' ', '-')
    j = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    return (tpl.replace('/*DONNEES*/{}', j).replace('__TITRE__', titre).replace('__FAMILLE__', famille)
            .replace('__CLE__', cle))


def lire_retouches(lettres_orig, docs):
    """docs : {lettre: document de la collection « lettres »} -> {lettre: traits de la version choisie}, retouches
    comprises (la version d'origine quand la lettre n'a pas été retouchée)."""
    out = {}
    for l, L in lettres_orig.items():
        d = docs.get(l) or {}
        k = int(d.get('choix', L['choix']))
        k = min(max(k, 0), len(L['variantes'])-1)
        tr = (d.get('variantes') or {}).get(str(k))
        out[l] = tr if tr is not None else L['variantes'][k]['traits']
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('squelettes')
    ap.add_argument('-o', '--sortie', default='plume.html')
    ap.add_argument('--titre', default='Tes minuscules')
    ap.add_argument('--famille', default='Glycine')
    a = ap.parse_args()
    S = json.load(open(a.squelettes, encoding='utf-8'))
    html = page(S, a.titre, a.famille)
    with open(a.sortie, 'w', encoding='utf-8') as f:
        f.write(html)
    L = lettres(S)
    print('%s : %d lettres, %d versions, %d Ko' % (a.sortie, len(L), sum(len(v['variantes']) for v in L.values()),
                                                   len(html)//1024))


if __name__ == '__main__':
    main()
