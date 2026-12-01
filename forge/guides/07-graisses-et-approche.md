# Graisses, masters, pente, approche et crénage

## Les graisses

`"weights": {"300": 54, "400": 76, "500": 92, "600": 107, "700": 122}` : à gauche la valeur de l'axe `wght`, à droite
l'épaisseur du fût en unités (sur 1000). Chaque entrée devient un master : la police interpole entre eux.

- **Cinq masters** conviennent presque toujours. Trois ne suffisent pas dès qu'une forme bouge avec la graisse.
- **La graisse maximale se mesure** : `python3 check.py <nom>.json --limite` épaissit le plus gras jusqu'à ce qu'une
  contre-forme cède, et nomme la lettre qui cède (quelques secondes). Règle le gras quelques unités en dessous.
- **`default_wght` est une des clés de `weights`** : la graisse par défaut doit être un master. Elle dépend du dessin :
  une police large supporte plus qu'une étroite ; un contraste fort supporte plus qu'un trait constant.
- **Pour aller plus gras** que la limite, c'est le DESSIN qu'on change (lettres plus larges en gras, horizontales plus
  fines que les verticales), pas le réglage.
- Repères d'épaisseur pour une hauteur d'x de 500 : maigre 40-55, normal 70-90, gras 110-125.
- **Base `modulaire`** : `"weights"` donne le côté du MODULE à chaque graisse, pas l'épaisseur d'un fût. Le plus maigre
  reste sous la cellule (des modules séparés), le plus gras la dépasse de quelques unités (les modules se chevauchent :
  des traits pleins, sans liseré au rendu). La chasse ne change pas avec la graisse ; le crénage est en cases entières.

## La pente

`"slant_max": 12` ajoute un axe `slnt` (bases `sans` et celles qui en sont tirées — `sans-humaniste`, `sans-grotesque`,
`sans-ronde`, `mecane` —, et `course-titre`). La base `modulaire` n'en a pas : un module penché n'est plus sur la
grille (`slant_max` reste 0). La pente s'applique au squelette, avant la
plume : les traits gardent leur épaisseur. Avec un trait épais, ajoute `"slant_mid": true` (un master à mi-pente).
L'axe est DROIT par défaut (`slnt` 0) : la police s'ouvre droite, et la pente se demande à l'usage
(`font-variation-settings: "slnt" -12` en CSS). Si le brief veut une police penchée, dis-le dans le compte rendu avec
la ligne CSS, et regarde les lignes penchées de l'épreuve (elles y sont dès que l'axe existe).
Un sérif ou un pinceau penché n'est pas une italique : n'ajoute pas de pente à ces bases sans demande explicite.
La base `attachee` est penchée par DESSIN : `"inclinaison": 12` (8 à 14 pour une italique) penche le squelette de toutes
ses lettres, et l'espacement (`build.spacing`) comme les ouvertures (`check.py`) se mesurent le long de cette pente,
dans l'espace droit du dessin. C'est une italique, pas un axe : `slant_max` y reste 0.

## L'approche (le blanc entre les lettres)

Le mode `"spacing_mode": "optique"` fait le travail : approche d'un côté = approche d'un fût − blanc que ce côté porte
déjà. Tu ne règles que l'approche d'un fût, et sa variation avec la graisse.

| Réglage | Effet | Repères |
|---|---|---|
| `sb_stem` [maigre, gras] | approche d'un fût aux deux graisses extrêmes | texte 75-85 → 58-62 ; titrage 55-60 → 38-45 |
| `spacing` | facteur global | 1.0 ; < 1 pour serrer un titrage |
| `sb_depth` | jusqu'où compte le blanc d'un côté ouvert (r, c, T, L) | 0.14-0.20 de la hauteur d'x |
| `kern_strength` | part du blanc en trop retirée par le crénage (T V Y A + minuscule) | 0.6 texte, 0.85 titrage |
| `kern_floor` | distance minimale entre deux lettres, en traits | 0.25-0.36 |
| `tabular_figures` | les dix chiffres ont la même chasse, sans crénage | `true` pour interface, tableaux, heures, prix |

`check.py` affiche la ligne « approche — blanc entre deux fûts de n » à chaque graisse : elle doit DÉCROÎTRE.
`python3 rythme.py <nom>.json 700` liste les côtés et les paires les plus lâches et les plus serrés ;
`python3 rythme.py <nom>.json 700 out_<nom>/r.png "minimum"` dessine les blancs chiffrés.
Une lettre qui reste trop lâche ou trop serrée après cela : `g.sb_adj = (gauche, droite)` dans sa recette, en parts
d'approche de fût (ex. `(0, -0.2)`).

## Quand les lettres « bavent » : les boîtes de contact

De loin, en petit corps ou en gras, deux lettres séparées par un blanc bien plus fin que leurs traits font une seule
tache. La cause : en gras, l'approche d'un fût rétrécit, mais le blanc qu'une ronde porte dans ses coins, lui, ne change
pas ; l'approche optique le déduit quand même, et deux panses finissent presque collées. Mesuré sur Encre à 700 avant
correction : 0,26 à 0,31 fût de blanc entre deux rondes (o o, o e, b o), contre 0,55 dans une linéale grasse de référence.

Le remède est de donner à chaque lettre une BOÎTE DE CONTACT, son encre épaissie d'une marge, et de ne jamais laisser
deux boîtes se toucher. La marge dépend de ce qui se fait face :

- **deux flancs** (deux panses, deux fûts, une panse et un fût : des côtés pleins) gardent une vraie distance ;
- **un bout** qui avance vers la voisine (le pied d'un t, le bras d'un r, la pointe d'un v) peut s'en approcher : le
  blanc au-dessus ou au-dessous de lui sépare déjà les deux lettres. Deux t se rapprochent, leurs barres s'emboîtent.

| Réglage | Effet | Valeur |
|---|---|---|
| `kern_floor` | distance minimale d'encre à encre entre deux flancs, en fûts (biais compris) | 0.5 |
| `kern_tip` | part de cette distance qui vaut pour un simple bout | 0.5 |
| `sb_flanc` | blanc qu'un côté plein garde devant lui, en fûts : deux flancs voisins ne passent jamais sous `kern_floor` | 0.25 |
| `kern_ouvert_droit` | lettres dont le côté droit porte du blanc et que le crénage peut resserrer, en plus de r f k v w x y | `"t z c e E C Z"` |

`python3 blancs.py police.ttf` mesure tout cela sur une police construite, la tienne ou une référence : épaisseur du
fût, espace entre les mots, blanc entre deux fûts, plus petit blanc entre deux lettres, paires les plus serrées.
Relève d'abord une référence du même genre, puis compare. Le contrôle `SERRÉ` lève une alerte quand plus de 5 % des
paires de minuscules ont moins d'un tiers de fût entre deux flancs ; `ESPACE` quand le blanc visible entre deux mots
tombe sous 2,1 fois le blanc entre deux fûts (les références sont entre 2,3 et 2,7) : c'est le cas d'une police dont
les lettres finissent par une sortie qui entre dans l'espace, et il faut alors élargir l'espace lui-même.

Plusieurs bases fixent elles-mêmes leurs unités d'approche dans leurs recettes, par une formule linéaire de
l'épaisseur : pinceau, calame et gothique (`C.sb = dict(lc_S=…, lc_R=…, uc_S=…, uc_R=…)` au début de `build_glyphs`),
sérif (`C.sb_n`), sérif de texte (`C.sb`, capitales et chiffres à 1,16 × le fût : une police de texte). Pour elles,
`sb_stem` est sans effet : change la formule (cherche `C.sb` dans `<nom>_recettes.py`), ou règle `spacing`. La base
modulaire a sa propre approche : une demi-case de chaque côté de la lettre, et un crénage en cases entières. La base
`attachee` pose aussi `C.sb` elle-même (dans son `Ctx`), mais depuis deux réglages : `sb_stem` pour un fût de
minuscule et `sb_stem_uc` pour un fût de capitale, [maigre, gras] chacun, réglés à part — le fût d'une minuscule porte
la sortie, qui avance déjà vers la voisine ; celui d'une capitale n'a rien. Ils ne règlent que la lettre seule : entre
deux lettres liées, l'espacement est celui de l'écriture liée (plus bas).

## L'écriture liée (base `attachee`)

Dans une écriture attachée, l'approche optique ne sert plus entre deux minuscules liées : elle mesure des approches,
pas des liaisons (« e r » s'y collait, « i e » et « r i » s'y écartaient). C'est la longueur de chaque liaison qui fixe
l'espacement (guide 05, règle 47) : entre le dernier flanc d'une lettre (à mi-hauteur d'x) et le premier de la
suivante, le MÊME blanc, quelle que soit la liaison, `blanc_lie` × le blanc intérieur du n (0,85 dans Liseron). Chaque
sortie finit à une distance connue de son dernier flanc, une par famille ; la lettre suivante est posée à ce blanc-là
de la jonction, et son entrée s'adapte à la distance. Deux exceptions, écrites dans les recettes : après un bras ou une
barre (f r v w), la lettre suivante vient aussi près que la liaison le permet ; et jamais plus près que la place qu'il
faut à l'entrée pour monter ou redescendre sans revenir en arrière (en gras, le blanc grandit un peu).

- **Régler** : `blanc_lie` (0,75 à 1,0 ; plus petit = plus serré) ; `creux` (la profondeur de la liaison haute, après
  o b p f r v w). Le crénage ne joue pas entre deux lettres liées (`LIEES`) : la place de chaque lettre est celle de sa
  liaison. Les capitales, les chiffres et les signes gardent l'approche optique et le crénage.
- **Mesurer** : `python3 liaisons.py police.ttf --rythme "minimum mariage bonjour"`, sur la police construite : à
  mi-hauteur d'x, les blancs successifs entre les traits qui portent les lettres (fûts, flancs des rondes), dans la
  lettre et entre deux lettres. Liseron, à 400 : « nn » 164 u, « minimum » 160 à 164, er · ie · ri 183 · 163 · 204 (le
  bras du r couvre déjà le blanc qui suit : plus lâche à la mesure, pas à l'œil). Le « ss » cursif reste la paire la
  plus serrée.
- **L'interlettrage** (`letter-spacing`, l'approche d'un logiciel de mise en page) écarte les lettres et ouvre les
  jonctions : une écriture liée se compose à l'interlettrage 0 (guide 10, « Les limites »).

## La chasse fixe (police de code)

`"chasse_fixe": true` remplace l'approche et le crénage par une seule règle : chaque glyphe occupe une cellule de
`"cellule"` unités (600 par défaut, pour une capitale de 690 à 730). Rien à régler dans `sb_stem` ni `kern_*` : la
place d'une lettre dans sa cellule suit l'équilibre de ses approches optiques, avec une marge minimale de chaque côté
(0,06 cellule en maigre, 0,045 en gras). `kern_floor` garde son rôle : CONTACT vérifie que deux cellules voisines ne
se touchent pas.

- **Cellule** : 600 est l'usage (JetBrains Mono, Liberation Mono, DejaVu Sans Mono ≈ 602). Plus étroite (550), les
  lettres se resserrent davantage et le gras se bouche plus tôt ; plus large (650-700), elles gardent leur dessin.
  Mesure la graisse maximale avec `check.py --limite` : le resserrement la fait baisser.
- **Le resserrement** se fait sur le squelette, avant la plume, comme la pente : les traits gardent leur épaisseur,
  seuls les blancs cèdent. Les lettres larges (m w M W @ œ Œ) s'allègent en gras, comme dans les polices de code de
  référence ; les étroites (i j l f r t I J 1) prennent les formes du code.
- **La pente** se garde (`sans`, `course-titre`) ; avec des traits épais, ajoute `"slant_mid": true`.
- **Les signes de la police de code** suivent les choix du skill font-forge-signs pour le code : trait d'union au
  niveau du moins (4.2 d), `*` centré comme un opérateur (4.7 b), `~` sur l'axe et `^` en haut (4.9 b).
- **Contrôle CHASSE** : même chasse partout, aucune paire crénée, aucune encre hors de sa cellule. SIGNES y demande
  0,70 du fût de H au lieu de 0,80.
- Ce qui ne marche pas encore : les bases `serif`, `serif-texte`, `pinceau`, `calame`, `gothique`, `incise`,
  `modulaire` et `attachee` (le style le dit dès `faire.py`) ; les autres options du moteur avec la chasse fixe ; des
  ligatures de code (`->`, `!=`, `<=`), une forme `case`, un deux-points relevé entre chiffres.
