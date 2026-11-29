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

Certaines lettres sont dessinées dans une BOUCLE (`for name, uni in (('i', 0x69), ('dotlessi', 0x131)):`) : la même
recette sert à plusieurs glyphes. `aide.py recette` le dit et montre la boucle. Pour n'en changer qu'une, ajoute un
test sur son nom dans la boucle (`if name == 'i': …`) ou sors-la de la boucle avec sa propre ligne `G(...)`.

Les LARGEURS des lettres sont des variables définies avant les recettes, par famille : cherche-les avec
`aide.py recette <nom>.json o n` (section « dépend de »). Pinceau et calame : `Wo` (largeur du o, d'où partent c e),
`Wa`, `Wn` (n h u), `Wc`, `Ws`… Sérif et sans : la contre-forme du o, `c_o` (le blanc intérieur ; les autres rondes en
sont une part : `0.95*c_o`). Course : la fonction `wid('o')`, qui lit les proportions de `"base"` et le réglage
`"width"`. Pour élargir une famille, change SA variable, par une formule linéaire de `w` — pas chaque lettre.

Plume plate (calame) : le bec a une largeur et une épaisseur. `vx, vy` sont les demi-étendues d'un fût coupé (son bout
finit à `± vy` de son nœud) ; `hx, hy` celles de l'empreinte du bec posé (`g.pose` : elle monte et descend de `hy`).
Un nœud suivi d'une empreinte se place donc à `repère − hy`, pas à `repère − vy`.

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
tréma, et la virgule qui part du point. Change la fonction du point une fois, pour toute la famille. Elle s'appelle
`g.dot(cx, cy, rayon)` (sans, sérif), `g.spot(cx, cy, largeur, hauteur)` (course), `point(g, x0, ybas)` (pinceau),
`nuqta(g, cx, cy)` (calame) : `grep -n "dot(\|spot(\|point(\|nuqta(" <nom>_recettes.py` montre tous les appels.
Un accent a la graisse du texte : mesure son épaisseur EN TRAVERS du trait, pas à l'horizontale.

## Trois exemples écrits, vérifiés sur la base `sans` (à adapter aux noms de ta base)

Un point en losange — une fonction, puis tous les appels du point la prennent. Le losange a le même HAUT que le point
rond qu'il remplace (sinon alerte REPÈRE) et la même surface (demi-diagonale 0,62 × le diamètre) :

```python
def losange(g, cx, cy, rr):
    g.poly([(cx-rr, cy), (cx, cy-rr), (cx+rr, cy), (cx, cy+rr)])          # sens anti-horaire
g = G('i', 0x69); g.stem(w/2, 0, X); losange(g, w/2, ydot-0.12*dd, 0.62*dd)   # avant : g.dot(w/2, ydot, dd/2)
```

Un l à pied (il ne se confond plus avec I) — le pied est le crochet du t, déjà dessiné dans la base : mêmes variables
`r` et `cyt`. Le côté droit devient un côté ouvert, d'où `sb=('S', 0.3)` :

```python
g = G('l', 0x6C, sb=('S', 0.3))
g.stroke(g.sk().move(w/2, ASC).line(w/2, cyt).arc(w/2+r, cyt, r, r, 180, 322), w, c0='h')   # avant : g.stem(w/2, 0, ASC)
```

Un zéro barré (il ne se confond plus avec O) — un trait AJOUTÉ à une recette. Ses deux bouts sont déclarés cachés
(`hide='01'`) : ils doivent tomber sur l'AXE de l'anneau à toutes les graisses, donc on les calcule depuis les rayons
de l'anneau (0,6² + 0,8² = 1 : le point est sur l'ellipse), jamais « à l'œil » :

```python
g = fig('zero', 0x30, ('R', 'R'), W0/2); g.ring(W0/2, cyC, (W0-W)/2, ryC, W, sqc)
rx0 = (W0-W)/2
g.seg((W0/2-0.60*rx0, cyC-0.80*ryC), (W0/2+0.60*rx0, cyC+0.80*ryC), 0.7*W, hide='01')
```

Premier essai de ce zéro, avec des bouts posés à l'œil à l'intérieur de l'anneau : deux alertes (BOUT CACHÉ, MORCEAUX),
parce qu'en maigre la barre ne touchait plus l'anneau. C'est le cas d'école : une cote posée à l'œil marche à UNE
graisse ; une cote calculée depuis la géométrie voisine marche à toutes.

## Ajouter un signe qui manque

Les bases ont le même jeu de 137 caractères (latin de base, français, chiffres, ponctuation). Il n'a pas `&`, `@`, `%`,
`#`, `×`. Si le projet en a besoin (un nom « Mie & Croûte », des prix en %), `faire.py` le dit dès que le texte est dans
`"mots"`. Un signe se dessine comme une lettre : une ligne qui le crée, puis ses traits. Exemple vérifié, le signe × :

```python
cx_ = 0.30*X; hx_ = 0.26*X; my_ = 0.46*CAP                    # un carré posé à mi-hauteur des capitales
g = pun('multiply', 0xD7, (0.7, 0.7))                         # nom du glyphe, code Unicode, approche (gauche, droite)
g.seg((cx_-hx_, my_-hx_), (cx_+hx_, my_+hx_), w); g.seg((cx_-hx_, my_+hx_), (cx_+hx_, my_-hx_), w)
```

Une esperluette est un vrai dessin (une boucle, un croisement, une queue) : commence par sa forme la plus simple pour
ton outil, regarde-la aux graisses extrêmes (`peek.py … "ampersand"`), et si tu n'arrives pas à une forme propre en
quelques essais, ne livre pas un signe bancal : dis dans le compte rendu que le « & » manque et que le nom s'écrit
« et » en attendant. Un signe absent déclaré vaut mieux qu'un pavé noir découvert par le client.

## Deux détails d'outillage

- `g.dot(cx, cy, rayon)` (un disque) et `g.poly([...])` (un polygone) existent dans toutes les bases, même celles qui ont
  leur propre fonction de point : ce sont les formes les plus simples pour un point rond ou anguleux.
- `g.cale(trace, repère)` appelle ta fonction `trace(dy)` plusieurs fois et ne garde que le dernier tracé : tout ce que
  `trace` pose (y compris un `g.dot` au bout d'une courbe) est donc refait à chaque appel, sans doublon. Une recette
  écrite en `lambda` se transforme en fonction (`def trace(dy): …`) dès qu'elle doit poser deux choses.

## Après chaque modification

```
python3 peek.py <nom>.json out_<nom>/v.png "a n o"               # toutes les graisses du style
python3 peek.py <nom>.json out_<nom>/v.png "Il1 0O" 54,122 0.5   # noms de glyphes OU caractères ; deux ÉPAISSEURS DE
                                                                 # FÛT (les valeurs de "weights", pas 300 ou 700), en
                                                                 # grand ; --raw montre les traits
python3 peek.py <nom>.json out_<nom>/v.png "s" --mesure          # où la lettre commence et finit, à chaque graisse
python3 check.py <nom>.json | tail                               # les alertes
```

Écris tes images dans `out_<nom>/` (le dossier de sortie de la police), pas ailleurs.

Une erreur Python (`NameError`, `TypeError`) nomme la ligne : une variable utilisée avant d'être définie, ou une
fonction appelée avec le mauvais nombre d'arguments. Relis la recette d'une lettre voisine qui marche.

Deux erreurs du moteur reviennent souvent et se lisent ainsi (la ligne fautive est dans la trace, juste au-dessus) :

- « squelette anguleux : un trait courbe doit être lisse » — deux morceaux du squelette se rejoignent en faisant un
  angle. Un angle voulu = deux traits ; sinon, fais partir le morceau suivant dans la direction où finit le précédent.
- « coupe sur repère : le trait doit finir par un segment droit » — tu coupes à la verticale ou à l'horizontale
  (`c0='v'`, `c1='h'`) un trait qui finit en courbe. Ajoute un court segment droit, tangent à la fin de l'arc
  (`.line(x, y)` dans la direction de sortie), et coupe ce segment.
