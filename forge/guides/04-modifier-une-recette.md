# Lire et modifier une recette

Une recette est le code qui écrit une lettre. On ne modifie que SA copie (`<nom>_recettes.py`), jamais une base.

## Lire avant d'écrire

```
python3 aide.py recette <nom>.json n a e      # le code de ces lettres + les variables dont il dépend
python3 aide.py outils <nom>.json             # les fonctions de dessin disponibles pour ce style
python3 aide.py glyphes <nom>.json            # tous les glyphes ; les lettres accentuées sont assemblées, pas dessinées
```

Une ligne de recette se lit ainsi : `g = G('n', 0x6E)` crée le glyphe (nom, code Unicode), puis chaque appel pose UN
trait : `g.stem(...)` un fût, `arch(g, ...)` une arche. Les noms courts sont des repères : `X` hauteur d'x, `CAP`,
`ASC`, `DSC`, `ov` dépassement des rondes, `w` ou `W` épaisseur du trait (elle change avec la graisse).

## Le vocabulaire commun

| Idée | Ce que c'est | Où |
|---|---|---|
| repère | ligne de base 0, `X`, `CAP`, `ASC`, `DSC` ; un bout de trait se pose sur un repère ou dans un autre trait | partout |
| squelette | le geste : `g.sk().move(x, y).line(x, y).arc(cx, cy, rx, ry, a0, a1, k)` (angles en degrés, 0 = droite, 90 = haut) | plume ronde, sérif, course |
| plume | `g.stroke(squelette, épaisseur)` ; trait droit : `g.stem`, `g.bar`, `g.seg`, `g.diag` ; pointes partagées : `g.zig` | plume ronde, sérif, course |
| coupe | comment finit un bout : `'h'` à l'horizontale, `'v'` à la verticale, `'perp'` en travers, ou le long d'une ligne `(point, direction)` | partout |
| bout caché | `hide='0'`, `'1'` ou `'01'` : ce bout doit finir DANS l'encre d'un autre trait (contrôle BOUT CACHÉ) | partout |
| contre-forme | `C.cnt(c0, k)` : un blanc qui vaut c0 à la graisse de référence et rétrécit de k par unité de trait | plume ronde, sérif |
| geste au pinceau | `g.flow([(point, direction, largeur[, tension]), ...], c0=, c1=)` : une courbe lisse dont chaque nœud porte sa largeur | pinceau |
| geste à la plume plate | `g.pl([(point, direction[, tension]), ...])` : le bec ne tourne pas, le contraste vient tout seul | calame |
| caler | `g.cale(lambda dy: <tracé décalé de dy>, repère)` : tracer, mesurer, retracer pour tomber pile sur le repère | pinceau, calame |

## Les règles qui font qu'une recette marche à TOUTES les graisses

1. **Toute cote est une fonction linéaire de l'épaisseur du trait.** `x = 120 + 0.5*w`, jamais `min(a, b)`, `max`,
   `if w > 80`, `round`, `abs` : une cassure dans la formule fait un coude entre deux graisses (alerte FIDÉLITÉ).
   Si une forme doit bouger avec la graisse (une bouche qui s'ouvre, une lettre qui s'élargit), dis-le par une formule.
2. **Le même nombre de traits et de points à toutes les graisses.** Pas de trait ajouté « seulement en gras ».
3. **Un trait qui en rejoint un autre finit caché dedans**, et part de l'AXE de l'autre trait (pas de son bord) : son
   bout coupé est alors entièrement dans l'encre. Rien ne dépasse, rien ne flotte.
4. **Deux diagonales qui se rejoignent partagent leur pointe** (`g.zig`, ou un plat commun) : aucun coin ne dépasse.
5. **Une courbe est lisse ; un angle = deux traits.**
6. **Les cotes se donnent par les bords VISIBLES** (le haut du o est à `X + ov`), et la fonction retire la demi-épaisseur.
7. **Une fin de courbe se calcule, elle ne s'écrit pas à l'œil** : sa tangente fait deux fois l'angle de la corde depuis
   le sommet voisin (au pinceau : `sur_arc`, `ouvert`, `depart`). Sinon : un plat suivi d'un coude.

## Trois modifications types

**Changer une famille de terminaisons** (c, e, s, a, r, f, j, t, 2, 3, 5, 6, 9...). Trouve la fonction ou l'angle commun
(`aide.py recette … c s e`) : souvent un angle d'arrêt d'arc ou une coupe. Change-le au même endroit pour toutes les
lettres de la famille, en haut comme en bas, puis `peek.py … "c e s a r 2 3 5 6 9"` aux graisses extrêmes.

**Changer la forme d'une lettre** (a à un étage, g simple, y à queue droite, G sans barre). Lis la recette d'une lettre
VOISINE qui a déjà la forme voulue (un a à un étage est un o + un fût, comme le d sans son ascendante ; voir `q`, `d`).
Récris la recette avec les mêmes fonctions et les mêmes variables de largeur, garde la ligne `G('a', 0x61, ...)`.

**Changer le point, la ponctuation, les accents.** Ils forment UNE famille : point du i et du j, `.` `:` `;` `!` `?`,
tréma, et la virgule qui part du point. Change la fonction du point (`g.dot`, `point`, `nuqta`, `spot`…) une fois.
Un accent a la graisse du texte : mesure son épaisseur EN TRAVERS du trait, pas à l'horizontale.

## Après chaque modification

```
python3 peek.py <nom>.json /tmp/v.png "a n o"                 # toutes les graisses du style
python3 peek.py <nom>.json /tmp/v.png "a n o" 54,122 0.5      # deux ÉPAISSEURS DE FÛT (les valeurs de "weights",
                                                                # pas 300 ou 700), en grand ; --raw montre les traits
python3 check.py <nom>.json | tail                              # les alertes
```

Une erreur Python (`NameError`, `TypeError`) nomme la ligne : une variable utilisée avant d'être définie, ou une
fonction appelée avec le mauvais nombre d'arguments. Relis la recette d'une lettre voisine qui marche.
