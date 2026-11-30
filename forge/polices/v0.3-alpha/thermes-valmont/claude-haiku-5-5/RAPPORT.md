# Lapide — rapport de livraison

Police : Lapide (Thermes de Valmont), base sans, graisses 300 / 400 / 500 (variable, axe `wght`).
Fichiers : `Lapide[wght].ttf`, `Lapide[wght].woff2`. Sources : `sources/lapide.json`, `sources/lapide_recettes.py`.

## Statut
`faire.py` : LIVRABLE, aucun contrôle en alerte (39 alertes au départ de cette relance).
Lettres vérifiées dans le .ttf construit : ä ö ü Ä Ö Ü ß é è ê à ç É ° € « » — ← → ↑ ↓ — présentes.
Page d'essai et épreuves produites par `faire.py`.

## Charte (cadrage/DESSIN.md)
- Fût le plus fin à 0,84 de son épaisseur (taille de l'épaule), évasé aux bouts, plein au-delà de l'x-height.
- Coupes des fûts et des fins de courbes ouvertes : concaves, 0,05 du trait (fins de c e s 2 3 5 6 9 a g j f t y C G J S).
- Pointes V A M N W X K Y coupées à plat ; diagonales évasées sur leur longueur.
- Point rond ; capitales régulières (O non élargi).
- Rondes fermées à trait constant (décision de la relance, DESSIN.md).
- M : jambages écartés de 12 u (vers l'extérieur), diagonales partant du bord intérieur des fûts.
- Chiffres elzéviriens (onum) : zéro, un, deux sur la hauteur d'x ; trois, quatre, cinq, sept, neuf de l'x-height à la descendante ; six, huit jusqu'à l'ascendante.

## Critères de réussite (un par un, vérifiés à l'image)
1. VALMONT en capitales espacées : `../processus/02-dessin/haiku/images/critere1-valmont-espace.png` (graisses 300, 400, 500). TENU : lisible aux trois graisses, sans retouche. Le N garde une petite entaille à son sommet gauche (voir « reste faible »).
2. Texte courant 10 pt (13 px) et 16 px : `../processus/02-dessin/haiku/images/critere2-texte-10pt.png`, `../processus/02-dessin/haiku/images/critere2-texte-16px.png`. TENU en lecture, mais les espaces entre mots sont serrés à 13 px (« 1908dans »).
3. Évasement visible en grand, invisible en petit : `../processus/02-dessin/haiku/images/critere3-evasement-grand.png` (l et h à 300 et 500 : fûts visiblement évasés) ; `../processus/02-dessin/haiku/images/critere3-evasement-petit.png` (16 px). TENU en grand ; en petit l'évasement s'efface peu à 16 px à la graisse 500.
4. `34 °C · Bassin extérieur → 07:00–22:00` : `../processus/02-dessin/haiku/images/critere4-ligne-34C.png`. TENU : une ligne, chiffres et flèche alignés aux deux graisses.

Mots-tests allemands : `../processus/02-dessin/haiku/images/mots-allemands.png`. ß dessiné (boucle haute refermée sur le fût, panse basse) ; à la lecture, la forme du ß se confond encore avec un B. C'est le point le plus faible.

## Images
- `../processus/02-dessin/haiku/images/coherence.png` : charte, chaque point sur une ligne avec toutes ses lettres.
- `../processus/02-dessin/haiku/images/epreuve.png`, `../processus/02-dessin/haiku/images/epreuve-petit.png` : épreuves de `faire.py`.

## Ce qui reste faible
- ß : se lit comme un B à l'image (boucle haute trop proche du fût).
- k : un léger angle au sommet du bras, à la hauteur d'x, en gras.
- N : petite entaille au sommet gauche du fût en gras.
- Espaces entre mots serrés à 13 px.
- O, U, zéro et huit restent ceux de la base (rapport de faire.py : « dessin de la base »).
- Les masters Oblique sont produits malgré slant 0 (à vérifier).
