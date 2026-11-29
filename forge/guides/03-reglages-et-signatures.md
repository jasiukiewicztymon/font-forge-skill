# Choisir la base, décider les signatures, régler le style

## 1. Choisir la base = choisir l'outil

`python3 nouveau.py` liste les bases. Choisis par l'OUTIL que le brief appelle, pas par ressemblance de surface :

| Le brief demande… | Base | Pourquoi |
|---|---|---|
| neutre, géométrique, interface, texte court | `sans` | plume ronde à trait constant ; graisse 100-700 et pente |
| élégance, luxe, édition, couverture, fort contraste | `serif` | plein et délié, empattements, gouttes |
| technique, sport, industrie, tech ; texte lisible | `course` | ronds carrés, bras à plat, jonctions pincées |
| affiche, titre large et dynamique, penché | `course-titre` | la même, plus large, avec une pente |
| chaleur, geste, artisanat, restauration, culture | `pinceau` | fûts pleins, barres légères, contraste doux |
| calligraphie, identité forte, plume plate | `calame` | pleins et déliés donnés par l'angle du bec |

`nouveau.py` affiche, à la création, ce que la base est DÉJÀ (la police de la forge faite avec elle) et les points où
une nouvelle police peut s'en écarter. Lis ces lignes. Si ton brief recoupe la raison d'être de la base (un brief
« calligraphie arabe » sur la base `calame`, « course automobile » sur `course`), les signatures évidentes existent
déjà : ta police doit s'en distinguer par AUTRE CHOSE (un autre angle de bec, d'autres attaques, d'autres proportions,
des capitales qui portent le geste), sinon tu livres la police de la forge sous un autre nom.

Aucune base ne convient ? Prends la plus proche par l'outil et dis-le. Créer un outil nouveau est possible (voir
`gestes.py` : `Nib`, `flow`) mais c'est un autre travail : ne le fais que si le brief l'exige.

## 2. Décider les signatures AVANT de dessiner

Une signature est une règle de dessin qui s'applique à TOUTE une famille de lettres et qui distingue la police de sa
base. Trois à cinq suffisent. Écris-les dans `"brief"`. Exemples :

- « toutes les rondes ouvertes (c e s a 2 3 5 6 9) finissent par une coupe verticale »
- « le point du i, la ponctuation et le tréma sont des losanges »
- « a et g à un étage ; y à queue droite »
- « les capitales sont étroites (largeur × 0,9), les minuscules larges »
- « les barres du t et du f ne dépassent qu'à droite »

Une signature qui ne touche qu'une lettre est une fantaisie, pas une signature. Une signature appliquée en haut mais
pas en bas, ou sur c mais pas sur e, se voit comme une erreur : **la même règle partout, ou nulle part.**

« Partout » veut dire : partout dans la FAMILLE que la signature nomme. Une signature peut s'arrêter à une casse ou à
une famille de lettres si la limite est une règle et qu'elle est écrite (« tête d'attaque sur les fûts du bas de casse ;
pas sur les capitales, où elle fait lire H comme 11 »). Quand une signature se heurte à une règle de lisibilité (l ≠ I ≠ 1,
contre-forme ouverte), c'est la lisibilité qui gagne : on restreint la signature, on le dit dans le compte rendu.

Les signatures se DESSINENT : `faire.py` compte les lettres et chiffres dont la recette a changé et en demande au moins
12. Les signatures à fort rendement, celles qui passent par une fonction commune :

| Signature | Où la dessiner | Lettres touchées |
|---|---|---|
| la fin des courbes ouvertes (coupe, boule, bec, retour) | la fonction des rondes ouvertes ou l'angle d'arrêt commun | a c e f j r s t y C G S 2 3 5 6 9 |
| la tête ou le pied des fûts (bec, empattement, attaque, pied courbe) | une petite fonction `tete(g, x, y)` appelée après chaque fût | b d h i k l m n p r u, puis H I K L… |
| la forme des crochets | la fonction du crochet | f g j t J |
| les diagonales (cambrure, appui, coupe des pointes) | la fonction des diagonales | k v w x y z A K M N V W X Y Z 4 7 |

Le point et la ponctuation forment une signature utile mais ne comptent presque pas dans les 12 (seuls i et j sont des
lettres). Un réglage (`cut_angle`, `width`, `roundness`) ne compte pas : il déplace la base, il ne dessine rien. Une
forme que la base a déjà (le pied du l de la base `course`) non plus. Deux vraies signatures suffisent ; vise 15 à 20
lettres plutôt que 12 tout juste, capitales et chiffres compris.

Quand plusieurs directions sont défendables et que quelqu'un peut choisir : dessine 2 à 4 pistes sur QUELQUES lettres
(n a e g R k, plus un mot), montre-les côte à côte avec un nom et une phrase chacune, et attends le choix. On ne dessine
l'alphabet qu'après. Les pistes écartées sortent du code. Sans personne pour choisir : prends celle que tu aurais
recommandée et dis laquelle.

## 3. Régler le style (le `.json`)

`python3 aide.py reglages <nom>.json` donne, pour chaque réglage, ce qu'il change et sa plage conseillée. Les plages
sont des conseils de lisibilité, pas des limites techniques : tu peux en sortir si le brief le demande (une hauteur d'x
à 440 pour un titrage à grandes ascendantes), les contrôles diront si quelque chose casse. Seuls « ne pas changer » et
« laisser » sont à prendre au pied de la lettre. Ordre conseillé :

0. **L'usage** : `"usage": "texte"` ou `"titrage"` (guide 02). Il décide du reste.

1. **Proportions** : `xh`, `cap`, `asc`, `dsc`. Texte : `xh` 500-530. Élégance : `xh` 460-490 et ascendantes hautes.
2. **Graisses** : `weights` = {valeur wght : épaisseur du fût}. Cinq entrées. Garde l'écart entre voisines régulier.
   La plus grasse ne dépasse pas ce que le dessin supporte : `python3 check.py <nom>.json --limite` le mesure en
   quelques secondes et nomme la lettre qui cède. `default_wght` doit être une des clés de `weights` (un master).
3. **Le caractère global** : rondeur (`roundness` / `squareness`), largeur (`width`, base course), contraste (`hair0`,
   `h_ratio`, `nib_flat`), angles (`cut_angle`, `rise`, `head`, `nib_angle`).
4. **Les variantes de lettres** : `"variantes": {"a": "un-etage"}` choisit la forme des lettres qui en ont plusieurs (le a
   et le g à un ou deux étages, le y à queue droite ou courbe, le l à pied, le I à empattements, le 0 barré ou pointé,
   le 7 barré) ; `python3 aide.py variantes <nom>.json` les liste. C'est un réglage : il
   ne compte pas parmi les 12 lettres redessinées (guide 04, « Variantes de lettres »).
5. **L'approche** : voir le guide 07. Ne la touche qu'après le dessin.

Les réglages ne suffisent jamais à faire une police : ils déplacent la base, ils ne la changent pas. Le contrôle
IDENTITÉ de `faire.py` fait donc deux mesures. « Écart à la base » : la part des lettres qui diffèrent de la base
livrée (il en faut 40 %) — une largeur ou une hauteur d'x changée suffit à l'atteindre, elle ne prouve rien seule.
« Dessin » : les lettres et chiffres dont la RECETTE a changé, la police étant comparée à ce que les recettes de la
base donnent avec tes réglages (il en faut 12). C'est la seconde qui dit si tes signatures existent. Elle liste les
lettres redessinées et celles qui sont restées celles de la base : relis cette liste, elle montre où la police est
encore la base (souvent : toutes les capitales, tous les chiffres).
