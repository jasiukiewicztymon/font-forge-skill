# Intaille — compte rendu (Maison Vérel)

Police : **Intaille**, en deux fichiers d'un même dessin (mêmes recettes, `intaille_recettes.py`) :
- **Intaille Titre** — base serif — graisses 300–700 (défaut 400) — l'enseigne et la marque en grand ;
- **Intaille Texte** — base serif — graisses 300–700 (défaut 400) — la gravure des flacons, les étiquettes, les cartes.

Chacun a 150 glyphes (latin de base, français, signes `& @ % # ×`, `·`, `€`) et un axe `wght`.

## Lecture du brief

La fiche DA validée est dans `TOUR-3.md` (§ 5). En une phrase : une **didone gravée au burin**, contraste au maximum
(« une didone, pas une Didot de magazine » ; « Burin : c'est le geste principal. Le trait part plein et finit en
pointe, et les empattements sont des coupes nettes »). La personne a choisi le style B (contraste maximal), pas de
facettes, l'accent B (triangle couché, plein en haut, pointe vers la lettre), le point rond, la goutte en petit,
l'empattement en coin « mais arrondi, pas des pentes droites », et les formes a deux étages, g simple, y à queue
courbe, 0 plein, 7 barré, t droit, R à queue, 4 ouvert, 1 à bec.

Ce que j'ai tranché seul, avec la raison (déjà annoncé au tour 3, puis rencontré dans le dessin) :

- **Deux fichiers.** Elle a validé ma proposition. Le délié de B (≈ 6 u) ferait ≈ 0,03 mm gravé à 3,5 mm et ≈ 0,02 mm
  en 8–10 pt. Intaille Texte est le même dessin, avec seulement un délié gravable et une hauteur d'x de 490.
- **La largeur de gravure : 0,12 mm** pour une capitale de 3,5 mm (le délié du Texte, ≈ 24 u en capitale à 400). La
  personne n'avait pas le chiffre de son graveur. C'est une marge au-dessus des 0,05–0,1 mm des traits les plus fins
  couramment tenus, et il fait encore ≈ 0,085 mm à 10 pt imprimé. Un seul réglage le change (`hair0` dans
  `intaille-texte.json` : ≈ 13 pour 0,08 mm, ≈ 26 pour 0,15 mm).
- **Le flanc du coin est CREUX** (concave), pas bombé. Un flanc bombé ferait un pied gonflé, à l'opposé du « trait qui
  finit en pointe ».
- **Les graisses s'arrêtent à 700, à 130 u de fût.** La 700 de la base (150 u) refermait le 3 dès les réglages
  (`check.py --limite` : 134 u). Le 800 est retiré (« jamais clinquante »).
- **Les pointes passent sous la ligne de la valeur du dépassement des rondes**, comme le bas du O. Un premier essai, plus
  profond, sortait des repères (alerte REPÈRE).
- **Le nom.** Intaille est une pierre gravée en creux. Il n'est ni celui de la maison ni celui d'une police de la forge,
  et une recherche rapide n'a trouvé aucune police publiée de ce nom.

## Signatures

1. **Empattement en coin de burin.** Plein contre le fût, il s'amincit jusqu'au délié. Son flanc est une courbe creuse
   qui finit tangente au fût. Côté où une diagonale surplombe, le coin est plus court et bute à la verticale. Il touche
   b d h i j k l m n p q r u v w x y, A B D E F H I J K L M N P R T U V W X Y, et le pied du 1 et du 4. **Prolongé aux
   becs** : un bec en coin au bout des barres en délié, pour E F L T Z z, la base du 2, le drapeau du 5 et le 7. Le bras
   du milieu de E F Œ porte un double coin.
2. **Accent en coup de burin.** Un triangle effilé couché à 34°, plein en haut (0,8 fût, non réduit sur les
   capitales), pointe vers la lettre et arrêtée au délié. Le grave est en miroir ; le circonflexe est fait de deux
   triangles pleins joints en pointe au sommet. Il touche é è ê à â ù û ô î, É È Ê À Â Ù Û Ô Î. Le tréma, la cédille et
   le point restent ronds (choix de la personne).
3. **Capitales resserrées autour d'un O ovale vertical.** Le rapport largeur/hauteur du O passe de 0,92 à 0,78 ;
   C G Q Œ D suivent, H N U A V R P B K X Y W perdent ≈ 10 %, M ≈ 15 %, T Z un peu. E F L S I J ne bougent pas. Le 0
   (0,65) reste plus étroit que le O.
4. **Pointes vraies, et M inversé.**
   - V v W w, le fond du M et le sommet du A finissent en vraie pointe (nouvelle fonction `zigp` : les deux bords
     extérieurs se rejoignent au point, sans le plat de la base). Les pointes passent sous la ligne, ou au-dessus de
     la capitale pour le A.
   - Le M prend ses mots à elle : « jambages extérieurs fins et diagonales pleines, avec un fond pointu ». Il est
     symétrique, avec deux blancs égaux.

L'approche a aussi changé : formule linéaire `C.sb_n = 0.30*c_n+12-0.08*dS`, sans le `max()` de la base, pour que
le blanc entre deux fûts diminue avec la graisse malgré les coins.

## Contrôles

- `python3 faire.py intaille-titre.json` → **LIVRABLE : aucun contrôle en alerte.**
- `python3 faire.py intaille-texte.json` → **LIVRABLE : aucun contrôle en alerte** (CONFUSION comprise : l I 1, 0 O).
- **Identité** :
  - écart à la base 99 % (Titre) et 98 % (Texte) ;
  - **51 lettres et chiffres redessinés** : a b d f h i j k l m n p q r t u v w x y z A B C D E F G H I J K L M N O P
    Q R T U V W X Y Z, 1 2 4 5 7 ;
  - restés ceux de la base : c e g o s S et 0 3 6 8 9. Ce sont les rondes à goutte (goutte choisie par elle), et le S de
    la base correspond déjà à sa description.
- **Alertes rencontrées et résolues en chemin** :
  - CONTRE-FORME du 3 en 700 : graisses abaissées ;
  - APPROCHE : coin d'une longueur constante, puis approche linéaire ;
  - REPÈRE : pointes sur la ligne de dépassement des rondes.
- **Base intacte** : `check.py faste.json` → « OK — aucune alerte ». `serif.py` et les autres fichiers de la forge sont
  à leur heure d'installation. Seuls `intaille-titre.json`, `intaille-texte.json` et `intaille_recettes.py` ont été
  écrits.
- **Métriques verticales** : yMax 894 (Titre) et 904 (Texte), sous l'ascendante 950. Les accents des capitales ne sont
  pas coupés.

## Regardé à l'œil

- **Épreuve grand corps du Titre** : le dessin est juste. On y voit les coins, les accents couchés, le M inversé, le O
  ovale et les formes choisies. **Mais à la taille de l'épreuve (capitale ≈ 60 px), son délié fait moins d'un pixel.**
  - Les barres du e, du t et du f disparaissent : « Rêvcric », « lhéâlrc ».
  - En 700, les jambages du M s'effacent : MAISON tend vers « VAISON ».
  - Même en corps 160 px (`titre.png`), la barre du e de bas de casse reste sous le pixel. Les capitales, elles, sont
    belles en 300 espacées.
- **Épreuve en petit du Titre** : un pochoir. C'est attendu, et c'est la raison du fichier Texte.
- **Épreuve grand corps du Texte** : se lit bien. Le M inversé garde ses jambages, les barres du t et du e tiennent, les
  accents et toutes les formes choisies sont visibles.
- **Épreuve en petit du Texte** : lisible à 18 et 24 px, en 400 et en 700. À 14 px, la barre en délié du t droit et du
  e s'amincit ; il faut un second regard sur « atelier », « tolérée ».

## Usage

- **Intaille Titre** : l'enseigne et MAISON VÉREL en grand, en capitales, avec les capitales espacées réglées à la mise
  en page (`letter-spacing`). Graisse 300 pour la marque (« fines capitales »), jusqu'à 700 pour un titre. **Pas
  en dessous d'≈ 36 pt imprimé (capitale ≈ 9 mm), ni d'un corps ≈ 150 px à l'écran.** Pour des minuscules en titre à
  l'écran, prendre Intaille Texte.
- **Intaille Texte** : gravure des flacons (capitales de 3–4 mm), étiquettes et coffrets en 8–14 pt, cartes en 9–10 pt,
  titres du site. Graisses 300–400 pour le texte, 600–700 pour l'emphase.
- **Pas d'axe de pente**, pas de chiffres tabulaires (dates et contenances, pas de tableaux).

## Limites et ce qui me paraît encore faible

- **Le Titre est un style de grandes tailles, et il l'est vraiment.** Sous ≈ 150 px à l'écran, ses barres en délié
  disparaissent. C'est le prix du contraste maximal choisi. Si l'on voulait qu'il serve aussi aux titres moyens à
  l'écran, il faudrait monter `hair0` vers 9–10 (≈ 1 px à 100 px de capitale), ce qui adoucit le « cheveu ».
- **Le t droit (choisi) est la lettre la plus fragile en petit.** Sa barre en délié est sa seule différence avec le l.
  Dans le Texte à 14 px à l'écran, il demande un second regard ; le t à crochet de la base serait plus sûr pour les
  cartes lues à l'écran.
- **Les rondes c e o s et les chiffres 0 3 6 8 9 restent le dessin de la base** (gouttes, choisies). Le coup de burin
  ne les touche que par l'accent. C'est voulu (« pas de facettes ») mais c'est là que la police ressemble le plus à
  Faste.
- **Le coin du côté en surplomb d'une diagonale** (pied droit du A, jambe du k et du K) suit une autre règle, plus
  courte et à arrivée verticale. Elle est voulue et propre en 300 comme en 700, mais moins « creusée » qu'ailleurs.
- **La largeur de gravure de 0,12 mm est une hypothèse.** Il faut le chiffre du graveur.
- **Pas d'italique, pas d'écritures autres que le latin**, et la forge ne fait ni dorure, ni relief, ni couleur : ce
  sont des effets à poser sur le logo.
- **Le nom n'a été vérifié que par une recherche web rapide** (aucun résultat « Intaille » parmi des polices gravées :
  [MyFonts, Eingraviert](https://www.myfonts.com/collections/eingraviert-font-intellecta-design),
  [Fontspring, Engravia](https://www.fontspring.com/fonts/k-type/engravia),
  [1001fonts, Engraving CC](https://www.1001fonts.com/engraving-cc-font.html)). Ce n'est pas une recherche
  d'antériorité.

## Fichiers

Dans `forge/` :

- **Polices** :
  - `out_intaille-titre/Intaille Titre[wght].ttf` et `.woff2`
  - `out_intaille-texte/Intaille Texte[wght].ttf` et `.woff2`
- **Épreuves** :
  - `out_intaille-titre/epreuve.png` et `epreuve-petit.png`
  - `out_intaille-texte/epreuve.png` et `epreuve-petit.png`
  - le nom en grand : `out_intaille-titre/titre.png` et `out_intaille-texte/titre.png`
- **Pages d'essai** : `out_intaille-titre/page.html` et `out_intaille-texte/page.html`
- **Sources** : `intaille-titre.json`, `intaille-texte.json`, `intaille_recettes.py`
- **Images de travail** (dans `out_intaille-titre/`) : `coin.png`, `coin-diag.png`, `accents.png`, `caps.png`,
  `pointes.png`, `pointes-zoom.png`, `pointes-lc.png`, `becs.png`
- **Cadrage** : `out_cadrage/` (esquisses des tours 2 et 3)

Le journal complet, du premier fichier lu à la livraison, est dans `LOG.md`.
