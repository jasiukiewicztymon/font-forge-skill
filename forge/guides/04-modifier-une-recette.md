# Lire et modifier une recette

Une recette est le code qui écrit une lettre. On ne modifie que SA copie (`<nom>_recettes.py`), jamais une base.

## Lire avant d'écrire

```
python3 aide.py recette <nom>.json n a e      # le code de ces lettres + les variables dont il dépend
python3 aide.py outils <nom>.json             # les fonctions de dessin disponibles pour ce style
python3 aide.py glyphes <nom>.json            # tous les glyphes ; les lettres accentuées sont assemblées, pas dessinées
python3 aide.py variantes <nom>.json          # les lettres qui existent déjà en plusieurs formes (a, g, y)
```

Une police de la base `sans` sur un autre squelette (`"squelette": "humaniste"` ou `"grotesque"`) est dessinée par
`sans_humaniste.py` ou `sans_grotesque.py` : `aide.py recette` le sait et montre la bonne recette. Pour la modifier,
il faut SA copie : démarre la police avec `python3 nouveau.py sans-humaniste "Nom"` (ou `sans-grotesque`). Une copie
de glyphs.py à qui l'on ajoute la clé s'arrête avec un message : elle dessine le squelette géométrique, et changer de
charpente en silence effacerait ses retouches.

Quatre bases ne s'écrivent pas avec les traits ordinaires : `modulaire` (un dessin en cases), `incise` (des traits qui
disent ce que sont leurs bouts), `gothique` (des lignes brisées) et `attachee` (des gestes à la plume ronde penchée, et
douze formes liées par minuscule). Leurs sections sont plus bas.

Une ligne de recette se lit ainsi : `g = G('n', 0x6E)` crée le glyphe (nom, code Unicode), puis chaque appel pose UN
trait : `g.stem(...)` un fût, `arch(g, ...)` une arche. Les noms courts sont des repères : `X` hauteur d'x, `CAP`,
`ASC`, `DSC`, `ov` dépassement des rondes, `w` ou `W` épaisseur du trait (elle change avec la graisse).

Certaines lettres sont dessinées dans une BOUCLE (`for name, uni in (('i', 0x69), ('dotlessi', 0x131)):`) : la même
recette sert à plusieurs glyphes. `aide.py recette` le dit et montre la boucle. Pour n'en changer qu'une, ajoute un
test sur son nom dans la boucle (`if name == 'i': …`) ou sors-la de la boucle avec sa propre ligne `G(...)`.

Les LARGEURS des lettres sont des variables définies avant les recettes, par famille : cherche-les avec
`aide.py recette <nom>.json o n` (section « dépend de »). Pinceau et calame : `Wo` (largeur du o, d'où partent c e),
`Wa`, `Wn` (n h u), `Wc`, `Ws`… Sérif et sans : la contre-forme du o, `c_o` (le blanc intérieur ; les autres rondes en
sont une part : `0.95*c_o`). Sérif de texte : `Wo` (o), `Wc`, `We` (parts de `Wo`), `c_n`, `c_b`, `c_a`, `c_m`
(contre-formes). Course : la fonction `wid('o')`, qui lit les proportions de `"base"` et le réglage
`"width"`. Pour élargir une famille, change SA variable, par une formule linéaire de `w` — pas chaque lettre.

Plume plate (calame) : le bec a une largeur et une épaisseur. `vx, vy` sont les demi-étendues d'un fût coupé (son bout
finit à `± vy` de son nœud) ; `hx, hy` celles de l'empreinte du bec posé (`g.pose` : elle monte et descend de `hy`).
Un nœud suivi d'une empreinte se place donc à `repère − hy`, pas à `repère − vy`.

Bec carré (gothique) : un geste est une ligne brisée, pas une courbe ; il ne repasse pas sur lui-même (coupe-le en deux
morceaux qui se recouvrent, au milieu d'un trait droit : `mi(p, q)`), et ses pentes ne dépendent pas de la graisse (une
pente qui suivrait la graisse changerait le nombre de points du coin, et la police ne s'interpolerait plus). Une ogive
se lit avec `oh(x1, x2, y)` (délié de x1 à la pointe, plein jusqu'à x2) et `ob(x1, x2, y)` (le bas).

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
| ronde à la plume biaise | `g.panse(contre_forme(ovale, C.th, S, H))` ; un arc : `g.ronde(D, a0, a1)` ; une ronde qui entre dans un fût : `contre_forme(..., appuis=[(0, Rx-S), (90, Ry-H)])` | sérif de texte |
| geste brisé | `brisee(g, [nœuds…])` : une ligne brisée de traits droits, le bec posé à chaque coin, UN polygone ; `tete(x, y)` / `pied(x, y)` : les losanges ; `oh` / `ob` : le haut / le bas d'une ogive ; `vise` : des nœuds dont le bord visible tombe sur un repère | gothique |
| bouts d'un trait incisé | `libre='01'` (bouts qui s'évasent), `cote={bout: côté}`, `plat='haut'` ; `g.point(cx, cy, d)` | incise |
| dessin en cases | `G('a', 0x61, """…""")` : un rang par ligne, « # » plein, « . » vide ; `bas`, `ancre`, `debord` | modulaire |
| geste à la plume ronde penchée | `ch = g.chemin(x, y, a)` puis `ch.droite(x, y)`, `ch.vers(x, y, a)` (une courbe tangente) ; `g.trait(ch)` : bouts en demi-disque ; `crochet`, `jambage`, `arche` : les gestes communs ; `entrer`, `sortie_basse`, `sortie_creux` : les liaisons | attachee |

## Les règles qui font qu'une recette marche à TOUTES les graisses

1. **Toute cote est une fonction linéaire de l'épaisseur du trait.** `x = 120 + 0.5*w`, jamais `min(a, b)`, `max`,
   `if w > 80`, `round`, `abs` : une cassure dans la formule fait un coude entre deux graisses (alerte FIDÉLITÉ).
   Si une forme doit bouger avec la graisse (une bouche qui s'ouvre, une lettre qui s'élargit), dis-le par une formule.
   Si une cote doit prendre le plus grand de deux termes qui dépendent de la graisse (l'un baisse, l'autre monte), elle
   change de régime entre deux masters et l'interpolation ne suit pas le coude : prends un max adouci
   (`max_doux(a, b)`, dans `attachee.py` : au plus 4 u au-dessus des deux termes quand ils sont égaux).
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
Squelette grotesque : les bouts sont coupés sur un axe par la fonction `coupe(g, P, T, w, u)` — `P` le bout de la
courbe, `T` la direction qui en sort, `u` = `HORIZ` (à l'horizontale) ou `C.vdir` (à la verticale) ; `fin(...)` et
`ouvert(...)` l'appliquent à un trait courbe. Change l'angle d'arrêt (`A_C`, `A_E`…), jamais la coupe à la main : le
trait se prolonge juste assez pour que la coupe le traverse, à toutes les graisses et à toutes les pentes.

**Changer la forme d'une lettre** (a à un étage, g simple, y à queue droite, R à queue). Lis la recette d'une lettre
VOISINE qui a déjà la forme voulue (un a à un étage est un o + un fût, comme le d sans son ascendante ; voir `q`, `d`).
Récris la recette avec les mêmes fonctions et les mêmes variables de largeur, garde la ligne `G('a', 0x61, ...)`.
Vérifie d'abord que la forme n'existe pas déjà : le a à un étage et le a à deux étages sont dans toutes les bases ; le
g simple et le g à deux étages, le y à queue droite et le y à queue courbe, aussi. Il suffit alors
de choisir (section « Variantes de lettres », plus bas).

**Changer le point, la ponctuation, les accents.** Ils forment UNE famille : point du i et du j, `.` `:` `;` `!` `?`,
tréma, et la virgule qui part du point. Change la fonction du point une fois, pour toute la famille. Elle s'appelle
`g.dot(cx, cy, rayon)` (sans, sérif, sérif de texte), `g.spot(cx, cy, largeur, hauteur)` (course), `point(g, x0, ybas)`
(pinceau), `nuqta(g, cx, cy)` (calame), `point(g, cx, yhaut)` (gothique : le carré du bec sur la pointe), `g.point(cx,
cy, d)` (incise : un bout de trait sans longueur) : `grep -n "dot(\|spot(\|point(\|nuqta(" <nom>_recettes.py` montre
tous les appels. Dans la base modulaire, le point est une case pleine, comme le reste.
Un accent a la graisse du texte : mesure son épaisseur EN TRAVERS du trait, pas à l'horizontale.

## Trois exemples écrits, vérifiés sur la base `sans` (à adapter aux noms de ta base)

Un point en losange — une fonction, puis tous les appels du point la prennent. Le losange a le même HAUT que le point
rond qu'il remplace (sinon alerte REPÈRE) et la même surface (demi-diagonale 0,62 × le diamètre) :

```python
def losange(g, cx, cy, rr):
    g.poly([(cx-rr, cy), (cx, cy-rr), (cx+rr, cy), (cx, cy+rr)])          # sens anti-horaire
g = G('i', 0x69); g.stem(w/2, 0, X); losange(g, w/2, ydot-0.12*dd, 0.62*dd)   # avant : g.dot(w/2, ydot, dd/2)
```

(Le l à pied et le zéro barré qui suivent existent aussi comme VARIANTES dans les bases — `"variantes": {"l": "pied",
"0": "barre"}`, voir plus bas : choisis-les là si tu veux seulement lever une confusion. Les écrire toi-même, avec la
main de ta police, est un dessin : il compte parmi les lettres redessinées.)

Un l à pied (il ne se confond plus avec I) — le pied est le crochet du t, déjà dessiné dans la base : mêmes variables
`r` et `cyt`. Le côté droit devient un côté ouvert, d'où `sb=('S', 0.3)` :

```python
g = G('l', 0x6C, sb=('S', 0.3))
g.stroke(g.sk().move(w/2, ASC).line(w/2, cyt).arc(w/2+r, cyt, r, r, 180, 322), w, c0='h')   # avant : g.stem(w/2, 0, ASC)
```

Un zéro barré (il ne se confond plus avec O) — un trait AJOUTÉ à une recette. Ses deux bouts sont déclarés cachés
(`hide='01'`) : ils doivent tomber sur l'AXE de l'anneau à toutes les graisses, donc on les calcule depuis les rayons
de l'anneau (0,6² + 0,8² = 1 : le point est sur l'ellipse), jamais « à l'œil ». La barre a le trait du chiffre (`W`) :
on ne l'allège pas pour qu'elle tienne, on élargit le zéro d'un demi-trait :

```python
W0b = W0+0.5*W; rx0 = (W0b-W)/2
g = fig('zero', 0x30, ('R', 'R'), W0b/2); g.ring(W0b/2, cyC, rx0, ryC, W, sqc)
g.seg((W0b/2-0.60*rx0, cyC-0.80*ryC), (W0b/2+0.60*rx0, cyC+0.80*ryC), W, hide='01')
```

Sur un rond carré (bases `course`), la formule de l'ellipse ne tombe plus sur l'axe de l'anneau : le point se lit sur le
tracé, `signes.sur_rayon((cx, cy, rx, ry), k, direction)` (c'est ce que font les variantes des bases).

Premier essai de ce zéro, avec des bouts posés à l'œil à l'intérieur de l'anneau : deux alertes (BOUT CACHÉ, MORCEAUX),
parce qu'en maigre la barre ne touchait plus l'anneau. C'est le cas d'école : une cote posée à l'œil marche à UNE
graisse ; une cote calculée depuis la géométrie voisine marche à toutes.

## Variantes de lettres

Une même lettre peut exister en plusieurs formes dans les recettes. Aujourd'hui : le **a** (à deux étages ou à un
étage), le **g** (simple ou à deux étages) et le **y** (queue droite ou queue courbe), dans toutes les bases sauf
`gothique` et `attachee` (qui n'ont pas encore de variantes) ; le **0** (plein, barré ou pointé) et le **7** (simple
ou barré), dans les mêmes ; le **l** (droit ou à pied) et le **I** (bâton ou à empattements) dans les bases où ils se confondent
(`sans` et ses charpentes, `course`, `pinceau`, `modulaire`, `incise`). Les bases tirées de `sans` (`sans-humaniste`,
`sans-grotesque`, `sans-ronde`, `mecane`), `modulaire` et `incise` ont les mêmes lettres et les mêmes noms de variantes
que `sans`, redessinées avec leur charpente ou leur outil ; `serif-texte` a celles du a, du g, du y, du 0 et du 7. La
forme se CHOISIT dans le style ; on ne touche pas aux recettes. Les variantes se combinent librement.

```
python3 aide.py variantes <nom>.json      # les lettres à variantes, leurs noms, leur description, celle qui est choisie
```

```json
"variantes": {"a": "un-etage", "g": "deux-etages", "y": "queue-courbe"}
```

Le **a** :

| Base | Forme par défaut | L'autre forme |
|---|---|---|
| `sans` | `deux-etages` | `un-etage` : l'anneau et le fût du d, arrêté à la hauteur d'x |
| `serif` | `deux-etages` (épaule à goutte) | `un-etage` : la panse du d, l'empattement du d au pied, tête nue comme le q |
| `serif-texte` | `deux-etages` (l'épaule du n en petit, goutte au départ, petite panse appuyée au fût) | `un-etage` : la panse et le fût du d, empattement au pied, sans tête |
| `course`, `course-titre` | `deux-etages` (bras à plat, toit plat) | `un-etage` : le rond carré pincé du d, fût coupé à plat |
| `pinceau` | `un-etage` | `deux-etages` : tête et fût d'un seul geste, petite panse en bas |
| `calame` | `un-etage` | `deux-etages` : tête et hampe d'un geste, cuve du u, barre du e |

Le **g** — partout la forme par défaut est `simple` (une panse, une descendante en crochet), sauf `serif-texte` (deux
étages, comme les garaldes) :

| Base | L'autre forme : `deux-etages` |
|---|---|
| `sans` | un œil et une boucle fermée (deux anneaux), un lien à gauche, une oreille à plat sur la hauteur d'x |
| `serif` | un œil à deux pleins, une oreille en délié à goutte, un lien en délié, puis une cuvette OUVERTE à gauche : le crochet du g simple (plein à droite, délié en bas, même goutte) |
| `serif-texte` | (à l'inverse : `deux-etages` par défaut — un œil et une boucle fermée à la plume biaise, une oreille en délié à goutte, un lien en délié tangent à la boucle) ; l'autre forme est `simple` : la panse et le fût du q, un crochet en délié, goutte au bout |
| `course`, `course-titre` | un œil en rond carré dont le toit se prolonge en oreille (un bras à plat, coupé en biais), un lien à gauche, une boucle fermée large et plate — la forme de la police de base |
| `pinceau` | un œil (une panse plus petite, calée à gauche), une boucle large et plate, un lien léger qui arrive en travers de la boucle, une oreille qui monte de 6° comme une barre de t |
| `calame` | un œil et une boucle qui partagent le plein de la taille (trois pleins, comme le 8), une oreille à plat ; pas de lien |

Le **y** :

| Base | Forme par défaut | L'autre forme |
|---|---|---|
| `sans` | `queue-droite` | `queue-courbe` : la branche droite tourne à gauche par le crochet du j |
| `serif` | `queue-droite` (délié et goutte) | `queue-courbe` : le crochet du j, d'un bout à l'autre en délié, même goutte |
| `serif-texte` | `queue-droite` (le délié file tout droit, goutte au bout) | `queue-courbe` : le crochet du j, sa goutte au bout |
| `course`, `course-titre` | `queue-droite` | `queue-courbe` : le crochet à plat du j (même rond carré, même bras, même coupe en biais) |
| `pinceau` | `queue-droite` (la montée légère file jusqu'aux descendantes) | `queue-courbe` : la montée tourne sous la ligne et file à plat, coupée en biais — la fin du j |
| `calame` | `queue-courbe` (la cuve du u, la cuvette du g) | `queue-droite` : le v, dont le délié file jusqu'aux descendantes |

Le **l**, le **I**, le **0**, le **7** — les formes qui lèvent une confusion (contrôle CONFUSION des polices de texte :
l ≠ I ≠ 1, 0 ≠ O) ou qui servent un usage (code, tableaux, écriture à la main du 7) :

| Lettre | Forme par défaut | Autres formes | Bases |
|---|---|---|---|
| `l` | `droit` : un fût nu | `pied` : le fût tourne sur la ligne et repart à droite — le pied du t de la base | `sans` et les bases qui en sont tirées, `course`, `pinceau`, `modulaire`, `incise` (le l de `serif` et de `serif-texte` a ses empattements, celui de `calame` se couche déjà sur la ligne) |
| `I` | `baton` : un fût nu | `empattements` : le fût entre deux barres (des bras à coupe de vitesse en `course`, deux barres qui montent au `pinceau`) | les mêmes (`serif`, `serif-texte` et `calame` les ont déjà) |
| `0` | `plein` | `barre` : une barre oblique dans l'œil, ses deux bouts cachés sur l'axe de l'anneau ; `pointe` : le point de la police au centre | toutes sauf `gothique` et `attachee` |
| `7` | `simple` | `barre` : une courte barre à mi-hauteur, centrée sur la diagonale | toutes sauf `gothique` et `attachee` |

```json
"variantes": {"l": "pied", "I": "empattements", "0": "barre", "7": "barre"}
```

Dans `course`, l'ancien réglage `"l_tail": true` choisit toujours le l à pied (Sillage Texte l'écrit maintenant
`"variantes": {"l": "pied"}`). Le zéro barré des bases à trait constant est plus large d'un demi-trait que le zéro
plein : sa barre a le trait des chiffres, elle n'est pas allégée.

Ce qu'il faut savoir :

- **Sans la clé, rien ne change** : chaque lettre garde la forme par défaut de ses recettes (la première de la liste).
- **Le choix vaut pour toutes les graisses.** Il dépend du style, jamais de l'épaisseur du trait : une forme en maigre et
  une autre en gras ne s'interpolent pas (alerte STRUCTURE).
- **Les lettres accentuées suivent** : à â ä sont assemblées depuis le a, ÿ depuis le y ; les accents se posent sur la
  forme choisie.
- **Un nom inconnu arrête tout**, avec la liste des noms possibles (`"a": "un-etages"` → « Formes possibles :
  deux-etages (défaut), un-etage »). Une faute de frappe ne passe jamais en silence.
- **Une variante est un réglage, pas un dessin** : pour `faire.py`, elle ne compte pas parmi les 12 lettres redessinées
  (la base est tracée avec le même choix). Elle déplace seulement l'« écart à la base ».
- **Après le choix, regarde et contrôle** : `python3 peek.py <nom>.json out_<nom>/a.png "a d q o n e"` aux graisses
  extrêmes, puis `python3 check.py <nom>.json`. Une lettre dessinée avec les fonctions de ses voisines reste dans leur
  famille ; elle ne se juge quand même qu'à l'œil, dans un mot.
- **Si le style nomme une police de référence** (`reference_ttf`), une lettre qui n'a plus la structure de la référence
  déclenche l'alerte RÉFÉRENCE : c'est son rôle. Une variante CHOISIE dans le style est une décision de dessin : le
  contrôle la compte comme un écart voulu, sans rien déclarer (ses lettres accentuées aussi). Les autres écarts se
  déclarent, avec leur raison, dans `"reference_ecarts"`. Dans l'autre sens, une variante peut RAMENER la lettre à la
  référence : la base `course` a un g simple alors que sa police de base a un g à deux étages (écart déclaré dans le
  style) ; avec `"g": "deux-etages"`, retire `"g"` de `reference_ecarts` — l'écart n'existe plus.
- **En chasse fixe**, les lettres i ı j l f r t I J 1 A % # sont dessinées par l'option elle-même
  (`opt_chasse_fixe.py`), à leur place dans la cellule ; leurs variantes (`l`, `I`, `t`, `1`) ne s'y appliquent pas.
  Pour leur donner la main de ta police, recopie leur fonction (`_dessins_course` ou `_dessins_sans`) dans tes recettes
  et appelle-la à la fin de `build_glyphs` quand `C.P.get('chasse_fixe')` : un glyphe recréé avec `G(nom, …)` remplace
  celui de l'option. Une lettre dessinée trop large pour la cellule est resserrée toute seule, sur son squelette.

### Ajouter une variante à tes recettes

Trois endroits, dans TA copie des recettes (`<nom>_recettes.py`). L'exemple est le vrai a de la base `sans`.

1. **Déclare-la en tête du fichier.** La première entrée est la forme par défaut : celle que la recette dessine
   aujourd'hui. Les noms sont en minuscules, avec des tirets, et disent la forme (`un-etage`, `queue-droite`,
   `jambe-courbe`) — jamais un nom de marque ni de police.

```python
VARIANTES = {
    'a': {'deux-etages': "fût et épaule d'un seul geste, petite panse tangente au fût",
          'un-etage': "la panse et le fût du d, arrêté à la hauteur d'x (même anneau que b d p q)"},
}
```

2. **L'accès existe déjà** au début de `build_glyphs` : `var = variantes.acces(C.P, VARIANTES, __name__)`.
   `var('a')` rend le nom choisi par le style, ou la forme par défaut. (Recettes copiées avant l'arrivée des variantes :
   ajoute `import variantes` en tête du fichier, le dictionnaire `VARIANTES`, et cette ligne.)

3. **Entoure la recette.** La forme par défaut passe telle quelle dans le `else`, décalée d'un cran, sans qu'on y
   change un caractère ; la nouvelle forme s'écrit au-dessus, avec les fonctions et les largeurs des lettres voisines :

```python
    if var('a') == 'un-etage':
        cxa = rxb+w/2; xsa = cxa+rxb                       # rxb : le rayon de la panse de b d p q
        g = G('a', 0x61, sb=('R', 'S'), ax=cxa)            # côté gauche rond, côté droit fût ; ax : l'axe des accents
        g.ring(cxa, cy, rxb, ry, w, sq); g.stem(xsa, 0, X) # l'anneau du d, tangent au fût ; le fût s'arrête à la hauteur d'x
    else:
        c_ab = C.cnt(200, 1.3)                             # ... la recette d'avant, inchangée
        ...
```

Les règles qui évitent les pièges rencontrés en ajoutant le a aux cinq bases :

- **Le `if` porte sur `var(...)`, jamais sur la graisse.** Dans chaque branche, les règles habituelles : cotes linéaires
  de l'épaisseur du trait, même nombre de traits à toutes les graisses.
- **Une variante est une lettre de la famille, pas un collage.** Le a à un étage reprend la FONCTION de panse du d
  (`g.ring` avec `rxb`, `bowl(g, 0)`, `bowl_l(g)`), son raccord et ses terminaisons ; le a à deux étages au pinceau
  reprend l'épaule du n et la fin de courbe du c. Un rond posé contre un bâton ne passe pas à l'œil, même s'il passe
  les contrôles.
- **Des noms de variables à elle.** La nouvelle branche ne réutilise pas les noms de la branche par défaut (`xs`, `Wa`…),
  et aucune recette placée plus bas ne doit lire une variable que seule une des deux branches définit. La preuve se
  fait par la mesure, pas à l'œil (ci-dessous).
- **`sb` et `ax` sont ceux de la nouvelle forme** : ses côtés (`'R'` rond, `'S'` fût) et l'axe où se posent les accents.
  Regarde à â ä : `peek.py` ne montre pas les lettres composées, `planche_variantes.py` oui.
- **Les mesures propres à une forme restent dans sa branche** (`C.apertures['gorge du a']` n'a de sens qu'à deux étages).
- **Plume plate : compte les pleins horizontaux.** Un a à deux étages avec une panse fermée à toit plat en empile trois
  sur la hauteur d'x ; en gras, les deux contre-formes deviennent des fentes. Celui de la base `calame` est écrit
  autrement : la cuve du u, fermée par le délié montant du e. Et sa remontée dans la hampe est exactement celle du u :
  plus serrée, le bord intérieur du trait se repliait à partir d'une certaine graisse (alerte FIDÉLITÉ, 3,2 u).
- **Une lettre dessinée dans une boucle** (b d p q de la base `sans`) : teste le nom dans la boucle
  (`if name == 'q' and var('q') == '...'`) ou sors la lettre de la boucle.

- **Une cote commune aux deux formes se définit une fois, AVANT le `if`** (la hauteur du crochet sous la ligne, dans
  la base `serif`) : c'est ce qui garantit que la variante reprend le crochet de la forme par défaut au lieu d'en
  inventer un autre. Tout le reste de la forme par défaut reste dans son `else`.
- **Un trait courbe et un trait droit ne sont pas soudés : ils doivent se RECOUVRIR.** Le y à queue droite est fait de
  deux droites, que le moteur soude ; elles peuvent se toucher bord à bord. Dès que la queue devient courbe, le trait de
  gauche doit finir DANS celui de droite, coupé le long de son axe (`cb=axe.cline, hide='0'`) : bord à bord, les deux
  morceaux se décollent entre deux masters penchés (alerte MORCEAUX, 18 cas sur la base `course-titre`).
- **Un crochet au bout d'une diagonale part du point de son ovale où la tangente a la pente de la diagonale**
  (`angle_tangente(rx, ry, tension, direction)`) : droite et courbe font alors un seul trait, sans coude. Le calcul se
  fait dans l'espace droit, avant la pente ; l'ovale, lui, est celui du j (mêmes rayons, même hauteur de centre, même
  angle d'arrêt, même terminaison).

### Les pièges du g à deux étages

C'est la lettre la plus difficile à tenir en gras : un œil, un lien, une boucle, une oreille, dans la hauteur d'un p.

- **Compte les traits horizontaux, et écris le budget.** Un œil et une boucle fermés empilent QUATRE traits entre la
  ligne des descendantes et la hauteur d'x. Ce qui reste se partage entre trois blancs : l'œil, la gorge (entre l'œil
  et la boucle), la boucle. Base `sans` : 730 − 4 traits, soit 634 u en maigre et 250 u en gras (œil 100, gorge 50,
  boucle 100). Chaque blanc est une formule linéaire du trait ; le bas de l'œil ne bouge pas, c'est le haut de la boucle
  qui remonte au-dessus de la ligne de base. La gorge se déclare : `C.apertures['gorge du g'] = gorge`.
- **Si quatre traits ne tiennent pas, n'en écris pas quatre.** Plume plate : une horizontale fait 1,5 fût, quatre
  laisseraient des fentes en gras. Le g du `calame` n'en a que trois : l'œil et la boucle partagent le plein de la
  taille, comme le 8 ; il n'a pas de lien, et l'encoche à droite tient lieu de gorge. Pleins et déliés : le g du `serif`
  n'a pas de boucle fermée mais une cuvette ouverte à gauche — rien ne peut se boucher, et son bas est le crochet du g
  simple.
- **Le lien part de l'AXE de l'œil et arrive sur l'AXE de la boucle, tangent aux deux** : deux quarts d'ovale de même
  hauteur, l'un centré sur l'axe de l'œil, l'autre sur celui de la boucle (ils se rejoignent au point le plus à gauche).
  Ses deux bouts sont alors cachés à toutes les graisses, sans rien poser à l'œil.
- **Un lien qui se couche dans le sens de la boucle laisse un coin de blanc aigu** entre elle et lui (base `pinceau`,
  premier dessin : un éclat blanc en maigre, une encoche en gras). Quand le lien est un trait à part posé sur une boucle
  fermée, il arrive EN TRAVERS de son haut, comme une petite montée ; ses bouts restent posés sur l'axe des deux panses
  (`bez(quart, u)` sur leur tracé, `g.skel`).
- **L'œil posé sur la boucle, sans gorge, se lit comme un 8** dès que les deux ont des largeurs voisines (essayé au
  pinceau, écarté). Au pinceau les horizontales sont légères (0,46 fût) : quatre traits tiennent, la gorge garde
  0,17 hauteur d'x à toutes les graisses.
- **Le lien est le virage le plus serré de l'alphabet.** Avec la tension des rondes (un rond carré), son bord intérieur
  se replie à partir d'une certaine graisse : le moteur pose un coin, et la police ne s'interpole plus tout à fait
  (FIDÉLITÉ à 2,1 puis 2,5 u sur les bases `course`, juste sous le seuil). Remède : un lien plus rond que les rondes
  (`k_ln = KC+0.3*(k-KC)`) ; écart retombé à 0,2 u.
- **L'oreille part de l'axe de l'œil, pas de son sommet.** Une barre dont le haut est sur la hauteur d'x, posée au
  sommet de l'œil (qui dépasse), laisse un liseré dans la contre-forme. Elle part du point de l'anneau qui est à la
  hauteur de son axe à elle : `x_sur_ovale(cx, cy, rx, ry, tension, y)` le lit par dichotomie. Base `course` : l'oreille
  est le toit de l'œil prolongé, à la hauteur du dépassement comme tous les bras.
- **Sérif : la goutte de l'oreille reste loin de l'œil.** L'oreille s'allonge avec la graisse (`rx_or = 24+0.63*S`), et
  le blanc se MESURE, de la goutte au bord de l'œil : `C.apertures['oreille du g'] = dist_ovale(...)-r_or`.
- **Sous la ligne, la boucle est ce que la lettre a de plus large.** Dans un style qui ne crène pas les contacts
  (Arpent), le crochet d'un j venait la toucher (alerte CONTACT `g j`). Remède de dessin, pas de réglage : la boucle se
  resserre en gras et l'oreille, elle, garde la largeur du o — c'est elle qui tient la lettre suivante à distance.
- **Regarde-la dans un mot, aux deux graisses extrêmes** (« yoga », « gypse », « bagage ») et à côté du 8 : un g à deux
  étages se juge à sa silhouette, pas à ses contrôles. `check.py` admet une ou deux contre-formes fermées pour le g.

Prouve ensuite que la forme par défaut n'a pas bougé d'un point, et que la variante ne touche qu'à sa lettre :

```
python3 empreinte.py --ecrire out_<nom>/avant.json <nom>.json      # AVANT de modifier les recettes
python3 empreinte.py --comparer out_<nom>/avant.json <nom>.json    # après : « IDENTIQUE », ou la liste des glyphes changés
```

Avec `"variantes": {"a": "un-etage"}` dans le style, la même comparaison doit nommer `a aacute acircumflex adieresis
agrave` et rien d'autre (avec le g et le y : `g y ydieresis`). Puis `aide.py variantes`, `peek.py` aux graisses
extrêmes, `check.py`, et une planche à montrer : `python3 planche_variantes.py out_<nom>/planche.png a "hamac à la
plage" <nom>.json` (une lettre), ou `python3 planche_variantes_gy.py out_<nom>/planche.png "g y" "yoga gypse bagage"
<nom>.json` (plusieurs lettres sur la même planche).

## Une recette en cases (base `modulaire`)

Dans la base modulaire, une recette n'est pas un geste : c'est un dessin en cases, une ligne par rang, du haut vers
le bas, « # » plein et « . » vide. Le moteur pose un module dans chaque case pleine.

    G('a', 0x61, """
        .###.
        ....#
        .####
        #...#
        .####""")

`bas` donne le rang de la dernière ligne (0 sur la ligne de base, -2 au fond des descendantes, 6 et 8 pour les
accents), `ancre` la colonne où se posent les accents, `debord` les colonnes de gauche qui passent sous la lettre
d'avant (le crochet du j). Rien n'est à calculer : les cotes sont des cases. Les règles :

- une diagonale est un escalier à 45°, une case par rang ; plus raide, elle se fait droite puis à 45° ;
- une ronde est un anneau dont on retire le module de chaque coin ; une courbe ouverte finit à plat, au bout du plat ;
- deux cases pleines qui se touchent par un coin font UN trait (au plus gras, les modules s'y soudent) ; deux cases
  qu'on veut séparées gardent une case vide entre elles, coins compris ;
- entre deux lettres, une case vide : le crénage l'assure, en cases entières ;
- le haut et le bas d'une lettre sont sur un rang-repère (REPÈRE le vérifie).

Réglages : `python3 aide.py reglages <nom>.json` ; la forme du module (`"module"`, `"arrondi"`, `"arrondi_bouts"`),
la cellule (`"cellule"`, `"proportion"`), la taille du module à chaque graisse (`"weights"`). Les repères (`xh`, `cap`,
`asc`, `dsc`) sont des multiples de la cellule. Changer le nombre de rangs veut dire redessiner l'alphabet.

## Le trait incisé (base `incise`)

Dans la base `incise`, chaque trait dit ce que sont ses bouts. `libre='01'` : les bouts libres, qui s'évasent et sont
coupés en creux (par défaut : ceux qui ne sont pas `hide`). Un bout tenu (caché dans un autre trait, ou posé contre
lui) garde la taille du trait : `libre='0'` pour le fût du T, tenu en haut par sa barre. `cote={0: 'droite'}` : à ce
bout, seul ce côté s'évase — le pied du fût du d (vers la panse, l'évasement ferait un éperon) ; sur un bout tenu,
c'est un coin : le fût du E s'évase vers l'extérieur sous ses bras (`libre='', cote={0: 'gauche', 1: 'gauche'}`).
`plat='haut'` : le bord posé sur un repère reste droit (bras du E, barres de f et t). Le point est `g.point(cx, cy,
d)` : un petit trait droit libre à ses deux bouts, la coupe de tous les bouts. Un trait qui en rejoint un autre se
pose sur son VRAI bord : un trait droit rend une `Ligne` dont `xat(y, 'w')`, `side('w')` et les coins lisent le bord
creusé (le haut du 4, les bras du Y). Pour une autre base, l'outil s'emploie sans recettes nouvelles :
`Classe = profil.outiller(glyphs.Glyph)` et `C.profil = profil.Profil.du_style(P)`. La loi de largeur et ses réglages
(`evase`, `evase_bout`, `creux`…) sont en tête de `profil.py` et dans `aide.py reglages`.

## Une écriture liée (base `attachee`)

Dans la base `attachee`, une lettre est un geste à la plume ronde : `ch = g.chemin(x, y, a)` part de (x, y) dans la
direction a (en degrés), `ch.droite(x, y)` file tout droit, `ch.vers(x, y, a)` tourne en courbe tangente jusqu'au point
donné, où elle arrive dans la direction a ; `g.trait(ch)` l'épaissit, chaque bout en demi-disque. Les cotes se donnent
dans l'espace DROIT du dessin : la pente (`inclinaison`) s'applique ensuite au squelette. Les gestes communs sont des
fonctions, une décision de la charte chacune : `crochet` (la sortie, la même partout), `jambage`, `arche`, `cuvette`,
`noeuds_panse_gauche` (la panse de a d g q).

Chaque minuscule est dessinée une fois par FORME : `minuscules(C, sfx)` est appelée pour chaque suffixe de `FORMES`
(`''` la lettre seule, `.s` début de mot, `.eb` … `.ek` fin de mot, `.ebs` … `.eks` milieu de mot). Une forme ne change
pas la lettre seule, qui est la lettre validée ; elle lui ajoute :
- une SORTIE prolongée jusqu'à la frontière droite, selon la famille de la lettre (`SORTIES`) : `sortie_basse`,
  `vers_sortie`, `boucle` (g j y), `queue_q`, `pied_sortie` (k x), ou `sortie_creux` (la liaison haute de o b p f r v w) ;
- une ENTRÉE qui part de la frontière gauche et finit SUR la lettre : `entrer(g, ent, cible)`, où les `cibles` de la
  lettre donnent, pour chaque groupe d'entrée (après un fût, après c e s, après une liaison haute), le point où
  l'entrée arrive et sa direction (`None` : en pointe).
La place de la lettre (`place`) tient le blanc de l'écriture liée (`blanc_lie`), et prend le plus grand de deux termes
par `max_doux` (règle 1). calt pose les formes selon les deux voisines : la déclaration `LIAISONS`, au niveau du module
comme `LIGATURES` (guide 10) ; `LIEES(gauche, droite)` dit quelles paires se touchent par construction (le crénage ne
joue pas entre elles, CONTACT et SERRÉ ne les comptent pas).

Pour une police tirée de la base : retouche d'abord la lettre seule, regarde-la détachée et dans les mots, fais-la
valider ; ensuite seulement les liaisons (règle 50). Un trait changé dans la lettre seule change ses douze formes. On ne
rogne pas une lettre pour la lier : on règle l'ENTRÉE de la suivante, dans ses `cibles` (règle 49). Vérifie toujours
sur la police construite : `python3 joints.py police.ttf` (chaque paire, sans trou ni marche) et
`python3 liaisons.py police.ttf --rythme "minimum mariage bonjour"` (le blanc entre les lettres).

## Les options de terminaison : bouts ronds, empattements égyptiens

Deux traitements touchent toute la famille sans changer une recette : on les choisit dans le style (bases `sans`,
`course`, `course-titre` et les copies de leurs recettes).

```json
"bouts": "ronds"
"empattements": "egyptiens", "empattements_epaisseur": 0.85, "empattements_debord": [55, 43], "empattements_conge": 0
```

- **Ce que fait le moteur.** Il note chaque trait que la recette pose, puis décide de chaque bout : un bout caché
  (`hide`) reste coupé, un bout qui s'appuie contre un autre trait reste coupé, un bout LIBRE s'arrondit (ou reçoit
  un empattement s'il est sur un repère). Ta recette n'a rien à savoir ; elle doit seulement déclarer ses bouts
  cachés, comme toujours (règle 3).
- **Ce qui en découle pour une recette.** Un trait qui part de l'AXE d'un autre (règle 3) finit, avec les bouts
  ronds, au centre du bout rond de l'autre : le coin du stylo (dehors rond, dedans vif). Une diagonale ancrée par un
  coin (`'l'`, `'r'`) sur le coin d'un fût finit au même centre que lui. Un bout libre garde l'étendue qu'il avait :
  le demi-cercle prend la place du bout coupé.
- **Les signes.** Bouts ronds : tous les signes, la ponctuation, les accents, la cédille (règle 42 bis) ; le point
  devient l'empreinte de la pointe ; la virgule, l'apostrophe, les guillemets, un arc de la même pointe. Seule
  exception : une forme fermée sans bout (°, o). Empattements : les lettres et les chiffres seulement ; un signe ne se
  pose pas sur la ligne comme une lettre (un + ou un / à empattements se lit comme un ornement).
- **Une pointe n'a pas d'empattement.** Deux traits qui finissent au même endroit (bas du V, haut du A, haut du M de
  la base sans, coins du N, haut du 1 et du 4) forment une pointe : l'empattement irait d'un côté dans le blanc de
  la lettre. Si tu veux une pointe empattée (le haut du M), dessine-la dans tes recettes.
- **Regarde, puis contrôle** : `peek.py <nom>.json out_<nom>/x.png "n a e s k x A K M R 1 4" <maigre>,<gras> 0.4 --raw`
  (`--raw` montre les traits : un bout caché ou un coin du stylo s'y lisent), puis `check.py`, puis
  `coherence.py` : une seule fin de trait sur chaque ligne.
- **Ce que les options ne font pas** : des becs au bout des bras de E F L T Z, un empattement sur une pointe, une
  goutte au bout des courbes ouvertes. Cela se dessine dans tes recettes ; la mesure IDENTITÉ le compte comme du dessin.
- **Une recette qui pose un contour à la main** (directement dans `g.curves`, sans `seg`, `stroke`, `dot`, `poly`,
  `diag`, `zig`, `spot` ni `taper`) garde ses bouts tels quels : l'option ne voit que les traits qu'elle a notés.

## Ajouter un signe qui manque

Les bases ont le même jeu de 143 caractères (le moins `−` s'y est ajouté) : latin de base, français, chiffres, ponctuation, et les signes des noms
et des prix `&`, `@`, `%`, `#`, `×`. Si le projet a besoin d'un autre signe (`§`, `÷`, `™`), `faire.py` le dit dès que
le texte est dans `"mots"`. Un signe se dessine comme une lettre : une ligne qui le crée, puis ses traits.

**Un signe a le trait des lettres.** Retour d'usage sur `& @ % # ×` : dessinés un par un, chacun allégé « pour tenir
en gras » (de 1,0 à 0,72 trait), ils n'avaient plus la même épaisseur entre eux ni celle des lettres, et cela se voit
avant tout le reste. La règle : le plein d'un signe est celui des lettres (leurs pleins ET leurs déliés dans une police
à contraste, le bec des lettres au calame) ; quand la graisse monte, c'est la LARGEUR du signe et ses blancs qui
s'adaptent, écrits un par un comme un budget (le `@` : à gauche du a, dans son œil, sous son fût). Le contrôle SIGNES
le vérifie. Seuls restent allégés les très petits signes qui se boucheraient (le `°`, les chevrons des guillemets).

Exemple, tel qu'il est écrit dans la base `sans` — le signe × :

```python
sx = 0.36*pwid                                                # le + tourné d'un huitième de tour, bras un peu plus courts
g = pun('multiply', 0xD7, (0.8, 0.8))                         # nom du glyphe, code Unicode, approche (gauche, droite)
g.seg((0, pc-sx), (2*sx, pc+sx), w); g.seg((0, pc+sx), (2*sx, pc-sx), w)   # pc : la hauteur du centre du +, w : le trait
```

L'esperluette des bases est UN geste : la jambe part du pied, entre tangente dans la boucle du haut, en sort par la
traverse qui la croise, fait la panse du bas et finit par le bras. Les points de tangence ne se posent pas à l'œil (un
coude se voit en gras) : `signes.esperluette(pied, boucle, panse, k)` les cherche sur le tracé des ovales, et le
squelette n'a plus qu'à enchaîner `move → arc → arc → line` (lis `aide.py recette <nom>.json ampersand`). Pour lui donner
la main de ta police, change ses proportions, ses coupes, son bras — pas sa mécanique. Un signe que tu n'arrives pas à
rendre propre en quelques essais : garde celui de la base, ou dis clairement qu'il manque ; un signe absent déclaré
vaut mieux qu'un pavé noir découvert par le client.

## Deux détails d'outillage

- `g.dot(cx, cy, rayon)` (un disque) et `g.poly([...])` (un polygone) existent dans toutes les bases à traits, même
  celles qui ont leur propre fonction de point : ce sont les formes les plus simples pour un point rond ou anguleux. La
  base modulaire n'a que des cases.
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
