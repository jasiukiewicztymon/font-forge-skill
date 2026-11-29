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

Quand plusieurs directions sont défendables et que quelqu'un peut choisir : dessine 2 à 4 pistes sur QUELQUES lettres
(n a e g R k, plus un mot), montre-les côte à côte avec un nom et une phrase chacune, et attends le choix. On ne dessine
l'alphabet qu'après. Les pistes écartées sortent du code. Sans personne pour choisir : prends celle que tu aurais
recommandée et dis laquelle.

## 3. Régler le style (le `.json`)

`python3 aide.py reglages <nom>.json` donne, pour chaque réglage, ce qu'il change et sa plage sûre. Ordre conseillé :

1. **Proportions** : `xh`, `cap`, `asc`, `dsc`. Texte : `xh` 500-530. Élégance : `xh` 460-490 et ascendantes hautes.
2. **Graisses** : `weights` = {valeur wght : épaisseur du fût}. Cinq entrées. Garde l'écart entre voisines régulier.
   La plus grasse ne dépasse pas ce que le dessin supporte : `python3 check.py <nom>.json --limite` le mesure.
   `default_wght` doit être une des clés.
3. **Le caractère global** : rondeur (`roundness` / `squareness`), largeur (`width`, base course), contraste (`hair0`,
   `h_ratio`, `nib_flat`), angles (`cut_angle`, `rise`, `head`, `nib_angle`).
4. **L'approche** : voir le guide 07. Ne la touche qu'après le dessin.

Les réglages ne suffisent presque jamais à faire une police : ils déplacent la base, ils ne la changent pas. Le
contrôle IDENTITÉ de `faire.py` compte les lettres qui diffèrent de la base (il en faut 40 %) — mais 100 % de lettres
« différentes » parce qu'on a seulement changé la hauteur d'x n'est pas une police non plus. Ce sont les signatures,
dessinées dans les recettes (guide 04), qui font la police.
