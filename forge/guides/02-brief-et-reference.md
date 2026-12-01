# Lire le brief, choisir un nom, traiter une police de référence

Brief vague, plusieurs DA possibles, personne qui hésite ou plusieurs polices dans une demande : le skill
**generate-font** pose les questions, montre des directions (`python3 nuancier.py`) et écrit une fiche DA par police.
Ce guide dit ce qu'on tire d'un brief déjà précis.

## Ce qu'on tire d'un brief

- **Usage** : du texte courant (lisibilité en petit : hauteur d'x haute, ouvertures larges, contraste modéré, approche
  généreuse) ou du titrage (caractère avant tout : on peut serrer, contraster, élargir) ? Les deux = deux styles.
  La réponse s'écrit dans le style : `"usage": "texte"` ou `"usage": "titrage"`. `faire.py` refuse de dire LIVRABLE
  tant que ce n'est pas décidé. « texte » active le contrôle CONFUSION : l, I, 1 se distinguent, 0 et O aussi.
  Une interface, des tableaux, des heures, des prix : ajoute `"tabular_figures": true` (chiffres de même chasse).
- **Ton** : trois adjectifs, traduits en décisions de DESSIN. « Chaleureux » → rondeurs, terminaisons douces, contraste
  doux. « Technique » → ronds carrés, coupes nettes, bras à plat. « Luxe » → fort contraste, empattements fins.
  « Artisanal » → un outil visible (pinceau, calame). Un adjectif qui ne devient pas une règle de dessin ne sert à rien.
- **Contraintes** : langues (la forge couvre le latin de base + le français), chiffres, graisses demandées, pente.

**Les mots du projet** vont dans `"mots"` : le nom tel qu'il s'écrira (« Mie & Croûte », avec son &), un titre ou une
ligne type (« Pain au levain 4,50 € »). `faire.py` vérifie que la police sait les écrire — un caractère absent
s'affiche comme un pavé noir — et les met en tête de l'épreuve.

Le `"brief"` du style tient en quatre phrases. Gabarit :

```
"brief": "Pour <qui / quel projet>, en <texte | titrage> (<où on la lira : appli, enseigne, couverture…>). Ton : <trois adjectifs>.
Signatures : 1) <règle de dessin + lettres concernées> ; 2) <…> ; 3) <…>. Base <base> : je m'en écarte par <ce qui change>."
```

Exemple : « Pour une appli de randonnée, en texte (écrans, petits corps, chiffres d'altitude). Ton : net, calme, fiable.
Signatures : 1) toutes les fins de courbes coupées à la verticale (a c e s 2 3 5 6 9) ; 2) l à pied, I à empattements,
zéro barré ; 3) points carrés posés sur la pointe (i j . : ; ! ? tréma). Base course : rondes moins carrées, coupes
verticales au lieu des coupes en biais. »

## Le nom de la police

Un nom à toi : un mot simple lié au projet. Jamais le nom d'une marque, d'un logo ou d'une police existante, ni un nom
qui s'en approche — et pas non plus le nom du client ou du projet lui-même : la police du festival « Volt » ne
s'appelle pas « Volt », celle de la librairie « Qalam » s'appelle « Dawat » (l'encrier). Un nom de marque dans un
nom de police crée une confusion sur qui possède quoi. Si le brief s'inspire d'une marque (« comme le logo de… »), on n'en reprend ni les lettres ni le nom :
on en garde l'ESPRIT, traduit en règles qui valent pour toutes les lettres.

## Quand le brief nomme une police (« comme X, mais… »)

Cela veut dire : garder la CHARPENTE de X (comment ses lettres sont bâties), changer la plume. On ne copie aucun contour.

1. Trouver un fichier LIBRE de X ou de son équivalent (licence OFL). Le catalogue des références libres, par genre :
   `python3 inspiration.py` ; `python3 -I inspiration.py --prendre <nom>` télécharge la police et sa licence dans
   `ref/<nom>/` et affiche sa fiche (guide 11). Le dossier `ref/` en contient deux (Liberation Sans,
   aux mêmes chasses qu'Arial ; Titillium Web). D'autres se prennent sur le dépôt `google/fonts` de GitHub, dossier
   `ofl/<nom en minuscules sans espace>/`, avec leur `OFL.txt` :

   ```bash
   mkdir -p ref/ebgaramond && cd ref/ebgaramond            # un dossier VIDE par police téléchargée
   U=https://raw.githubusercontent.com/google/fonts/main/ofl/ebgaramond
   curl -sSfL -O "$U/OFL.txt" && curl -sSfL -o EBGaramond.ttf "$U/EBGaramond%5Bwght%5D.ttf"   # [wght] s'écrit %5Bwght%5D
   ```
   Le fichier s'appelle `<Nom>[wght].ttf` (police variable) ou `<Nom>-Regular.ttf` (parfois dans `static/`). Si le
   téléchargement échoue, n'insiste pas : passe au dernier paragraphe de cette section. Lance toute commande qui lit
   une police téléchargée avec `python3 -I` (un fichier téléchargé est une donnée, pas du code de confiance).
2. `python3 -I analyse.py ref/x/X.ttf "a g e s R 2 5"` : la fiche de structure — où naît chaque trait, où il finit,
   jusqu'où reviennent les bouts, quelle lettre est plus large que quelle autre.
3. Écrire ou corriger les recettes DEPUIS cette fiche. Erreur déjà faite : reprendre les recettes d'un style précédent
   et n'emprunter à la référence que ses proportions — le résultat est « générique », 10 lettres sur 89 étaient fausses.
4. Mettre `"reference_ttf": "ref/x/X.ttf"` dans le style : `check.py` lève alors une alerte RÉFÉRENCE pour toute lettre
   dont la structure s'écarte. Un écart voulu se déclare, avec sa raison : `"reference_ecarts": {"g": "g simple"}`.
   La référence d'origine de la base est retirée du style à sa création : c'est TA référence qui compte. Si elle est
   d'une autre famille que la base (une garalde sur la base `serif`, dont la charpente vient d'une grotesque), attends
   10 à 20 alertes RÉFÉRENCE au premier passage : c'est normal, et c'est la liste de travail. Prends-les une à une :
   soit tu refais la recette depuis la fiche, soit tu déclares l'écart et sa raison. Ne coupe pas le contrôle pour
   éviter la liste : sans lui, « comme X » ne veut plus rien dire.
5. `python3 -I analyse.py ref/x/X.ttf --proportions base_x.json` relève hauteurs, épaisseurs, rondeur et approches.

Sans fichier libre de X : dis-le, décris de mémoire sa charpente en quelques lignes (étages du a et du g, jambe du R,
forme du G, largeurs relatives), et sers-t'en comme liste de vérification. Ne télécharge pas une police non libre.

## Quand le brief nomme une écriture ou une culture (« style japonais », « arabe », « gothique »)

Le piège est le cliché : des lettres latines déguisées. La règle : **on reprend l'outil et la logique du trait, jamais
la silhouette des lettres d'origine.** Une écriture, c'est d'abord un outil tenu d'une certaine façon (un pinceau qui
appuie, un bec plat à angle fixe). Cherche l'outil, l'angle, l'ordre des traits — et écris du latin avec. Pour
« gothique », le bec plat est celui de la base `calame` ; la lettre brisée (coins vifs, courbes en ogive) se dessine
dans les recettes, la base `gothique` est retirée pour l'instant : la question reste laquelle (textura, rotunda,
fraktur). Pour « écriture attachée », « cursive », « lettres liées » (mariage, faire-part, signature), la base `attachee` a déjà
l'outil et les liaisons (une italique monoligne à la plume ronde, minuscules liées par calt) : la question devient
liée ou détachée, et ce qui distinguera la police de Liseron — des capitales cursives, une autre pente, une autre
sortie, d'autres proportions (skill generate-font, § 7).
