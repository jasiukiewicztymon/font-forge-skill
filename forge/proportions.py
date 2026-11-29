"""proportions.py — les proportions d'une lettre tiennent-elles de la graisse la plus maigre à la plus grasse ?

    python3 proportions.py <style.json>                 les glyphes dont les proportions dérivent le plus (seuil 4 %)
    python3 proportions.py <style.json> "5 6 9 2 a e"   ces glyphes-là, avec leurs niveaux aux deux graisses
    python3 proportions.py <style.json> --seuil 2       un autre seuil, en % de la hauteur

Une proportion, c'est la place des traits horizontaux d'une lettre les uns par rapport aux autres : la taille d'un 3 ou
d'un 8, le haut de la boucle d'un 6, le cou d'un 5, la barre d'un e ou d'un A. L'outil la lit sur la lettre finie : il
tire une verticale au milieu de sa largeur (à 30 ou 70 % si le milieu ne traverse pas trois traits), et place l'AXE de chaque
trait intermédiaire entre l'axe du trait du bas (0 %) et l'axe du trait du haut (100 %). Il compare ensuite le master
le plus maigre au plus gras. Un trait intermédiaire qui se déplace de plus de quelques % fait que la lettre n'a plus
les mêmes proportions aux deux bouts de la famille : la boucle d'un 6 à 51 % en maigre et à 62 % en gras.

Règle (guide 05) : les proportions se fixent au plus gras, là où le dessin est le plus contraint, et s'écrivent en
parts de la hauteur du squelette ; les maigres reprennent ces parts. Un niveau peut bouger exprès (une panse qui
descend pour garder une contre-forme ouverte en gras) : l'outil montre, il ne décide pas.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
from style import charger
from pen import flat
import build as B
import analyse as A

COLONNES = (0.30, 0.50, 0.70)


def niveaux(g):
    """Pour chaque verticale : la place de l'axe des traits intermédiaires, entre l'axe du trait du bas (0) et celui du
    trait du haut (1). Une liste par verticale ; vide si la verticale traverse moins de trois traits."""
    polys = [flat(c, 10) for c in B.contours_of(g, {})]
    xs = [p[0] for q in polys for p in q]
    if not xs: return []
    x0, x1 = min(xs), max(xs); out = []
    for t in COLONNES:
        axes = [0.5*(a_+b_) for a_, b_ in A.runs(polys, x0+t*(x1-x0), 0)]
        out.append([(c-axes[0])/(axes[-1]-axes[0]) for c in axes[1:-1]] if len(axes) >= 3 and axes[-1]-axes[0] > 50 else [])
    return out


def derive(L, G):
    """Plus grand déplacement d'un niveau entre deux relevés (None si aucune verticale n'est comparable)."""
    # La verticale du milieu d'abord : sur les côtés, la forme d'une courbe (ovale debout en maigre, ronde en gras) déplace
    # le point où la verticale la coupe sans que les proportions aient changé. Les côtés servent quand le milieu ne dit rien.
    if not L or not G: return None
    for i in (1, 0, 2):
        if L[i] and len(L[i]) == len(G[i]): return 100*max(abs(x-y) for x, y in zip(L[i], G[i]))
    return None


def main(a):
    seuil = 4.0
    if '--seuil' in a:
        i = a.index('--seuil'); seuil = float(a[i+1]); a = a[:i]+a[i+2:]
    if not a: sys.exit(__doc__)
    P = charger(a[0]); ws = sorted(P['weights'].values())
    _, mince = B.raw_master(P, ws[0], 0.0); _, gras = B.raw_master(P, ws[-1], 0.0)
    code = {u: n for n, g in mince.items() for u in g.uni}
    demandes = [code.get(ord(d), d) if len(d) == 1 else d for d in a[1].split()] if len(a) > 1 else None
    lignes = []
    for n, g in mince.items():
        if n not in gras or (demandes is not None and n not in demandes): continue
        L, G = niveaux(g), niveaux(gras[n]); d = derive(L, G)
        if d is None:
            if demandes is not None: lignes.append((-1.0, n, L, G))
            continue
        lignes.append((d, n, L, G))
    lignes.sort(key=lambda t: -t[0])
    fmt = lambda v: ' | '.join(' '.join(f'{100*x:.0f}' for x in col) or '–' for col in v)
    print(f"{P['family']} — place des traits intermédiaires (0 = axe du trait du bas, 100 = axe du trait du haut), "
          f"aux verticales 30 | 50 | 70 % : trait de {ws[0]:g} u, puis de {ws[-1]:g} u")
    vus = 0
    for d, n, L, G in lignes:
        if demandes is None and d < seuil: continue
        vus += 1
        if d < 0: print(f"  {n:14s} rien à comparer (moins de trois traits superposés, ou pas le même nombre aux deux graisses)")
        else: print(f"  {n:14s} dérive {d:4.1f} %   maigre : {fmt(L)}   gras : {fmt(G)}")
    if demandes is None:
        print(f"{vus} glyphe(s) au-dessus de {seuil:g} % sur {len(lignes)} comparés." if vus else f"Aucun glyphe ne dérive de plus de {seuil:g} % ({len(lignes)} comparés).")


if __name__ == '__main__':
    main(sys.argv[1:])
