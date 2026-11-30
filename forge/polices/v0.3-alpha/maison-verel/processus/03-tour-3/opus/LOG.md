# Journal de bord — Maison Vérel (opus)

Brief reçu, tel quel : « Maison Vérel — parfumerie de luxe parisienne ».
Dossier de travail : `verel2/opus/` ; forge : `verel2/opus/forge/` ; skills : `verel2/opus/skills/`.

## 08:17 — Lecture

- Lu `GABARIT-TOURS.md` : trois tours (Écouter, Traduire et préciser, Valider), un fichier par tour, ce journal.
- Lu `skills/generate-font/SKILL.md` en entier, puis `fiche-da.md` et `lexique.md` (univers « Luxe, hôtellerie,
  mode », adjectifs « élégant, luxe », questions précises pour le tour 2).
- Lu `skills/font-forge/SKILL.md` : pour savoir ce que la forge fait et ne fait pas (effets, dorure, couleur : « à dire
  tôt », generate-font § 11) et quelles bases existent. Les guides de la forge ne sont pas lus à ce stade : ils servent
  à partir de l'étape 2 (choisir l'outil), après la fiche validée.
- Petit accroc : une première commande de listing s'est arrêtée sur `wc` (le dossier `evals/` de generate-font est un
  dossier, pas un fichier) ; j'ai lu `fiche-da.md` directement. Sans effet sur la suite.

## 08:17 — Choix de l'entrée : C, brainstorming guidé

- La demande tient en une phrase : un nom, un objet (parfumerie), un rang (luxe), un lieu (Paris). Moins de cinq
  rubriques de la fiche sont dites → ni l'entrée A (vérifier) ni la B (fiche à remplir) ; l'entrée C (§ 1, § 5).
- Rubriques de la fiche à ce stade :
  - donné : le nom « Maison Vérel » (deux mots, un É accentué au milieu du nom) ; l'objet (parfumerie) ; « luxe » ;
    « parisienne ».
  - déduit (provisoire, à vérifier) : un logo / nom de marque au moins → du titrage ; une base `serif` probable
    (lexique, univers luxe), mais pas certaine (la linéale fine est sur la base `sans`, la calligraphie sur `calame`).
  - manque : l'usage et la taille, la casse du nom, l'histoire et l'objet de la maison, la sensation, les références
    aimées et détestées, le geste, la lettre qui compte, les caractères et graisses.
- Ambiguïtés repérées (§ 7), qui empêchent de déduire la DA seul :
  1. « luxe » est un mot large : le lexique donne quatre DA qui ne font pas la même police (didone au contraste
     extrême, garalde gravée au contraste doux, linéale fine aux grandes capitales, calligraphie à la plume plate).
  2. « parisienne » couvre plusieurs époques et styles (Belle Époque, Art déco, couture d'après-guerre, contemporain).
  3. deux usages peuvent se cacher dans une police : le nom en grand (enseigne, logo) et du petit (étiquette de flacon,
     notes olfactives sur le site). Ça décide le contraste possible (un contraste didone casse en petit à l'écran) et
     peut-être deux styles.
  → Règle § 7 : demander d'abord ce que la personne met dans « luxe parisien », en question ouverte, avec les
  directions possibles comme exemples, pas comme cases.

## 08:17 — Ce que la forge sait esquisser pour « luxe »

- Commande : `python3 nuancier.py` puis `python3 nuancier.py luxe` (dans `forge/`). Rien n'est construit, aucune image.
- Résultat : quatre directions — `luxe:didone` (serif, hair_k=0.0, stress=0, xh=460), `luxe:garalde` (serif,
  hair_k=0.12, stress=12, xh=480), `luxe:lineale-fine` (sans, squareness=0.5523, xh=460), `luxe:calligraphie` (calame,
  nib_angle=30, nib_flat=0.2, xh=470).
- Pourquoi : que les exemples de la question 4 (références) et 5 (geste) recouvrent des directions qu'on pourra
  esquisser au tour 2 — sans s'y limiter : les directions du tour 2 viendront des mots de la personne (§ 6, sur
  mesure), pas de ces presets. Les exemples « taillé comme le cristal d'un bouchon » et « moulé dans le verre » sont
  là exprès : ils n'ont pas de preset et mèneraient à des signatures (pans coupés, facettes).
- `ls forge/polices/` : `alpha-test`, `v0.1-alpha` (pour plus tard : le nom de la police ne devra reprendre ni le
  client, ni une police déjà faite).

## 08:18 — Les questions du tour 1, et le test du § 2

Six questions ouvertes, une par rubrique du gabarit, réécrites avec le nom, l'objet et les lettres du projet. Pas
d'image (aucune question n'en a besoin). Le test du § 2 — deux réponses probables par question et ce que chacune
change au dessin ; une question qui donnerait la même police dans les deux cas ne serait pas posée :

| Question | Réponse probable 1 → dessin | Réponse probable 2 → dessin |
|---|---|---|
| 1. Maison Vérel racontée | maison ancienne, flacons en cristal taillé → base serif, pans ou facettes sur les rondes | jeune maison de niche, flacon brut minimal → linéale fine ou sérif contemporaine à peine contrastée |
| 2. Usage et taille, casse | enseigne + logo en capitales seulement → titrage, contraste fort, capitales amples, hauteur d'x basse | aussi étiquettes et notes du site → texte, contraste doux, hauteur d'x plus haute, peut-être deux styles |
| 3. Sensation (3 oui, 3 non) | « sensuel, précieux, chaud » → courbes, gouttes, axe incliné | « net, architectural, silencieux » → coupes droites, axe vertical, peu de décor |
| 4. « Luxe parisien » : références, et un rejet | titres de magazine de mode → didone, filiformes | plaque gravée, carte de visite → garalde, empattements en triangle ; ou capitales fines espacées → base sans |
| 5. Le geste | burin, gravure → coupes nettes, empattements taillés | plume → base calame, contraste incliné ; ou cristal taillé → pans coupés partout |
| 6. La lettre qui compte | le É : l'accent devient la signature (goutte, éclat, trait) → accents et points de toute la police | le V : la pointe (aiguë, coupée, sous la ligne) → A V W M N, et la tête des diagonales |

- Écarté : une question sur la couleur ou le prix (ne change pas le dessin, § 2) ; une liste « didone / garalde /
  linéale » (cases de style interdites : la catégorie se déduit, puis se montre au tour 2).
- Ajouté en bas du tour une ligne « à savoir » (§ 11) : la police porte les formes ; dorure, relief, couleur se
  posent ensuite sur le logo. Elle est là parce que les questions 2 et 5 citent la dorure et la frappe à chaud.
- Fichier écrit : `TOUR-1.md`. Arrêt : j'attends les réponses de la personne (transmises par la session qui orchestre).

---

# Tour 2 — Traduire et préciser

## 08:34 — Lecture des réponses du tour 1

- Lu `REPONSES-TOUR-1.md` en entier. Les réponses sont précises : la maison (1927, Hélène Vérel, Grasse, arcades du
  Palais-Royal, flacon de cristal épais et facetté, nom gravé à la main en fines capitales), quatre usages chiffrés
  (gravure 3–4 mm en capitales ; étiquettes et coffrets 8–14 pt ; cartes 9–10 pt en minuscules ; enseigne 2 m), la
  sensation (« une forme solide et calme, dans laquelle des traits très fins apparaissent » ; « précise, lumineuse,
  retenue » ; « jamais clinquante, jamais froide, jamais rétro »), les références tranchées (« une didone, pas une
  Didot de magazine » ; gravure = référence principale ; plume pour la logique des pleins et déliés seulement ; Art
  déco : non), le geste (burin principal, plume pointue pour l'axe vertical, cristal pour « quelques facettes
  discrètes », compas non, frappe à chaud et verre moulé non), et six lettres décrites (O, S, V, É, R, M).
- Conséquence sur la méthode : la DA ne se discute plus (une seule s'impose : une didone adoucie, gravée au burin,
  axe vertical). Le tour 2 ne propose donc pas des DA concurrentes mais (§ 5 tour 2, point 2) les intensités de
  l'idée, et pose les 4 questions sur ce qu'elle n'a PAS dit : où vont les facettes et combien, le sens et l'angle du
  triangle de l'É, la fin des traits en petit (gravure), et les formes à variantes du bas de casse (cartes 9–10 pt).
- Ce qui ne se repose pas : le O, le S, le V, le R (jambe en délié), le M, l'axe vertical, le non à l'Art déco, les
  capitales espacées pour la marque.

## 08:36 — Ce que la forge donne pour ces mots (lecture)

- `python3 nouveau.py` : la base `serif` (« plume à deux largeurs, empattements, gouttes ; luxe, édition ; graisse
  300-800 ») est la seule qui porte des empattements et un contraste plein/délié → base `serif`. `calame` écarté :
  elle donne l'axe incliné du bec plat, et la personne veut l'axe vertical de la plume pointue et « pas l'aspect
  manuscrit ». `sans` écarté : la marque est en « fines capitales » mais d'une police à contraste.
- `python3 aide.py reglages faste.json` (le nuancier part de `faste.json` pour la base serif, `BASES` dans
  `nuancier.py`) : délié `hair0 + hair_k × plein`, ×`hair_cap` (1,06) sur les capitales ; empattement épais comme le
  délié ; goutte `ball0 + ball_k × plein` ; `stress` = axe des rondes ; `roundness`, `roundness_uc`. **Pas de clé de
  largeur** dans cette base : la condensation des capitales (le O « ovale vertical légèrement condensé ») sera une
  signature à dessiner, pas un réglage.
- `python3 aide.py variantes faste.json` : a (2 formes), g (2), y (2), 0 (3), 7 (2), t (2), R (jambe-droite, queue),
  4 (2), 1 (drapeau, bec). Le R « queue » (« la même jambe, sans empattement : elle finit par une queue en délié qui
  file à droite et se relève ») est proche de « le R a une jambe qui finit en délié » sans être sûr d'être la même
  chose → à montrer.
- Lu `guides/03-reglages-et-signatures.md` et le skill `font-forge-drawing-rules`. Deux tensions entre ses mots et
  les règles par défaut, à dire dans le tour (sa demande passe avant, mais la gravure les rend réelles) :
  1. règle 4 « ni pointe ni cheveu » (rien sous 30 % de l'outil) ↔ « le trait finit en pointe », « presque un
     cheveu », « pointe basse très aiguë » : tenable à 2 m, pas à 3–4 mm gravés.
  2. tableau « plume à contraste » : « un bout de courbe finit par une goutte (bas de casse) ou un plein interrompu
     (capitales) » ↔ « S… terminaisons coupées net, sans goutte » : à étendre ou non au bas de casse (c a f r g j y).
- Calcul : à 3,5 mm de hauteur de capitale (716 unités), 1 unité ≈ 0,0049 mm. Le délié de la base Faste (≈ 17 u en
  capitale à 400) ferait ≈ 0,08 mm gravé ; un délié « cheveu » de 6 u, ≈ 0,03 mm. À 2 m, 6 u ≈ 17 mm. → Une seule
  police ne peut pas être « gravable à 3–4 mm » et « contraste au maximum à 2 m » : je déduis **deux styles d'une
  même famille** (Texte : gravure, étiquettes, cartes ; Titre : enseigne, marque en grand), à dire dans « ce que j'ai
  compris » pour qu'elle corrige.

## 08:40 — Les directions : esquisses sur mesure (nuancier)

- Une seule DA s'impose (didone adoucie gravée au burin, axe vertical) : pas de DA concurrentes à montrer. Ce qui
  varie avec ses mots, c'est le contraste selon la taille (« déliés gravables » à 3–4 mm ; « contraste poussé au
  maximum » à 2 m). Les directions sont donc les deux tailles de la même idée, plus une troisième pour montrer ce que
  coûterait un seul style. Aucun preset `luxe:*` repris tel quel : `luxe:didone` (hair_k 0, xh 460) est trop proche
  de la « Didot de magazine » qu'elle refuse pour le petit corps.
- Commande (dans `forge/`) :
  `python3 nuancier.py out_cadrage/t2-directions.png "MAISON VÉREL · Iris des Arcades 1927"`
  `"gravure=serif:stress=0,hair0=20,hair_k=0.03,ball0=9,ball_k=0.15,xh=490,roundness_uc=0.58"`
  `"enseigne=serif:stress=0,hair0=6,hair_k=0.0,ball0=9,ball_k=0.15,xh=460,roundness_uc=0.56"`
  `"un-seul-style=serif:stress=0,hair0=12,hair_k=0.015,ball0=9,ball_k=0.15,xh=475,roundness_uc=0.57"`
  → « nuancier -> out_cadrage/t2-directions.png (3 directions, chacune à sa graisse par défaut puis à la plus grasse) ».
  (Un premier essai, dans un autre ordre, `t2-directions-essai.png`, a été effacé.)
- Pourquoi ces réglages : `stress=0` = l'axe vertical de la plume pointue ; `hair0/hair_k` = le délié voulu à chaque
  taille ; `ball0=9, ball_k=0.15` = gouttes réduites, pour ne pas montrer les gouttes de mode qu'elle refuse (elles
  seront remplacées par des coupes ou des pointes, à dessiner) ; `roundness_uc` 0,56–0,58 = des capitales rondes plus
  elliptiques (le O « jamais un cercle ») ; `xh` 490 pour les cartes en 9–10 pt, 460 pour l'enseigne.
- Délié des capitales à 400 (délié × 1,06) : A 24 u (≈ 0,12 mm à 3,5 mm de capitale) ; B 6,4 u (≈ 0,03 mm gravé ;
  ≈ 18 mm sur 2 m) ; C 14 u (≈ 0,07 mm gravé, ≈ 39 mm sur 2 m).
- Regardé `images/t2-directions.png` : A garde un délié net en 400 et une allure calme ; B fait vraiment
  « le cheveu » (les barres du E, la diagonale fine du M disparaissent presque à l'échelle de la planche) ; C perd les
  deux. Ce que l'esquisse montre encore de la BASE, à dessiner ensuite : capitales larges aux chasses d'Arial (O presque
  rond, M large), M classique (une seule diagonale pleine), petites gouttes sur a r s 2 9, accent de la base. En 800
  (la plus grasse), l'allure devient « affiche » : à écarter pour la marque, la question des graisses est pour le tour 3.

## 08:43 — Les images des questions (script `images/esquisses_t2.py`)

- Écrit `images/esquisses_t2.py` : il part des MÊMES styles que la planche (base serif + réglages
  « gravure » / « enseigne »), lit les contours fusionnés de la forge (`planche_variantes.Fonte.forme`) et dessine
  dessus. Rien n'est construit, aucun fichier de la forge n'est modifié.
- Q1, facettes (`python3 out_cadrage/esquisses_t2.py facettes`, 3 s) → `out_cadrage/t2-q1-facettes.png`. Méthode : les
  sommets convexes du contour (l'extérieur des courbes) sont gardés ; chaque suite de sommets creux (le creux des
  courbes, les jonctions intérieures) et chaque contre-forme est simplifiée par Douglas-Peucker à une tolérance donnée
  → des pans. Niveaux : 0 (lisse), 1 discret (3 u), 2 franc (9 u), 3 poussé (9 u, contour extérieur compris).
  Regardé : au niveau 1, les pans se devinent dans les contre-formes et au creux de l'arche du n (« jonctions
  légèrement anguleuses à l'intérieur des courbes ») ; au 2 on les compte, le O se lit déjà « cristal » ; au 3 tout est
  taillé, la goutte du a aussi. À la taille du nom (≈ 60 px de capitale), seul le niveau 3 se voit vraiment : à dire
  dans la question.
- Q2, accent (`… accents`) → `out_cadrage/t2-q2-accent.png`. Le E et le i viennent de l'esquisse « Enseigne » ;
  l'accent est un triangle effilé (base 0,85 × fût de capitale, longueur 280 u), à 55 u au-dessus de la capitale,
  quatre options (plein en haut / près de la lettre × dressé 62° / couché 34°) ; dessous, le point du i et le point
  final : rond, losange, triangle. Premier rendu raté (triangles calés sur la boîte de l'accent de la base, trop petits
  et collés au E ; point du i sur le titre) → agrandis, décollés, mise en page refaite. Regardé : les quatre se
  distinguent nettement ; le couché (B, D) tient moins de hauteur, utile pour l'interligne des capitales.
- Q3, fins de traits (`… fins`) → `out_cadrage/t2-q3-fins.png`. Un SCHÉMA (un trait de courbe à axe vertical, un pied
  de fût), pas les contours de la forge : la base ne sait pas encore faire de coupe ni de pointe, il faudrait les
  dessiner. Options : goutte (la base), coupe nette (plein interrompu, son S), pointe de burin, pointe tronquée ; fil
  plat, coin taillé, coin tronqué. Deux reprises : le bas de l'arc finissait en coupe brute (prise pour une option) →
  fondu ; le renflement de la pointe faisait une bosse au sommet et la coupe nette restait fine → lissé, renflé
  (vérifié sur un recadrage agrandi, effacé ensuite).
- Q4, variantes : `python3 nuancier.py variantes out_cadrage/t2-q4-variantes.png "gravure=serif:…"` (mêmes réglages
  que A) → « variantes -> … (9 lettres) ». Regardé : a, g, y, 0, 7, t, R, 4, 1 dans le style des cartes. Le R « queue »
  finit en délié qui file et se relève ; sa phrase « une jambe qui finit en délié » peut aussi être une jambe droite
  qui s'affine en pointe, sans empattement (hors planche) → les deux dans la question.

## 08:47 — `TOUR-2.md` écrit

- Contenu : 1) ce que j'ai compris (ses mots cités → dessin) ; 2) les directions (A Gravure → style Texte, B Enseigne →
  style Titre, C un seul style pour comparer ; je recommande A + B) avec ce qui se dessinera ensuite ; 3) quatre
  questions, chacune avec son image, des exemples et « ou décris ce que tu vois » ; 4) la fiche DA en brouillon,
  rubrique 0 avec ses mots cités.
- Les 4 questions et ce que chacune décide :
  - Q1 idée forte (facettes) : intensité 0–3, étendue (toutes les courbes / rondes fermées), styles (Texte, Titre)
    → signature 2 et ses lettres. La réponse audacieuse (3) est décrite avec son coût (§ 8).
  - Q2 lettre du nom (É) : sens du triangle (plein en haut / près de la lettre), angle (dressé / couché), extension aux
    autres accents et au point → signature 4.
  - Q3 fin des traits : bout des courbes du bas de casse (coupe / pointe / goutte en petit), forme des empattements
    (fil plat / coin taillé), largeur minimale de gravure (un fait : celle de son graveur) → signature 1 et réglage
    du délié du style Texte.
  - Q4 formes à variantes : le R (jambe droite / queue / pointe de burin hors planche), a g y 0 1 7 t 4 pour les cartes.
- Déduit sans le demander, et dit pour qu'elle corrige : deux styles (Texte, Titre) ; capitales au rythme régulier
  de didone autour du O ovale ; V qui passe un peu sous la ligne ; M « inversé » (je le reformule, car c'est l'inverse
  de la logique de plume du M classique) ; graisse légère pour la marque, interlettrage à la mise en page ; pas de
  chiffres alignés.
- Pas reposé : O, S, V, M, l'axe vertical, l'Art déco, la casse de la marque, les usages.
- Noms proposés dans la fiche (§ 5 tour 2, point 5) : Intaille (recommandé), Pampille, Biseau. Vérifiés contre les
  polices de la forge (`forge/polices/` : Arpent, Faste, Sillage, Encre, Roseau, et Brumell… Sumi, Terreau, Estampe,
  Lueur) : aucune collision. À vérifier contre les polices publiées avant livraison.
- Arrêt : pas de police créée (`nouveau.py` non lancé). J'attends ses réponses pour le tour 3.

---

# Tour 3 — Valider

## 08:59 — Lecture des réponses du tour 2, et de la lecture du coordinateur

- Sa réponse, telle quelle : « B, Q1: 0, Q2: B et point rond, Q3, a, f (mais arroundi avec pas des pente droites, mais
  arrondis, pour les lettres: a1, g1, y2, 01, 72, t2,R2, 42, 12 ».
- Lecture des codes de lettres vérifiée sur MA planche `images/t2-q4-variantes.png` (colonnes de gauche à
  droite, défaut en premier) : a1 = deux étages ; g1 = simple ; y2 = queue courbe ; 01 = plein ; 72 = barré ; t2 =
  droit ; R2 = queue ; 42 = ouvert ; 12 = bec. **Elle correspond** à celle du coordinateur.
- « B » en tête : la direction B (Enseigne → style Titre), pas A + B que je recommandais. Q1 : 0, pas de facettes.
  Q2 : accent B (plein en haut, pointe vers la lettre, couché) et point rond ; je le lis comme l'exemple que j'avais
  donné (« B pour tous les accents, le point reste rond »). Q3 : (a) goutte gardée en petit ; (f) coin taillé, « mais
  arrondi », pas en pentes droites. Pas de réponse sur la largeur du graveur, ni sur le nom.
- Ce que ça change à la fiche :
  - plus de facettes → la signature 2 du brouillon tombe, et l'idée forte passe au coin de burin (il touche chaque
    fût : plus de lettres qu'aucune autre signature) ;
  - (a) : les minuscules ne servent qu'en petit (étiquettes, cartes), donc « goutte en petit » = goutte au bout des
    courbes du bas de casse ; les capitales gardent le plein interrompu coupé net (son S) ;
  - « arrondi » : je décide un flanc CREUX (concave, qui se creuse vers l'angle entre le fût et la ligne), pas bombé
    (règle 32 du skill drawing-rules : dire le sens d'une courbe demandée en mots). Un flanc bombé ferait un pied
    gonflé, à l'opposé du « coup de burin » ;
  - « B seul » : à dire honnêtement (gravure 3–4 mm, cartes 9–10 pt), et une proposition.

## 09:00–09:04 — L'esquisse retenue (script `images/esquisse_t3.py`)

- Le coin et l'accent B ne sont pas des réglages : pour les montrer sur de vraies lettres sans créer la police, le
  script remplace EN MÉMOIRE `serif.SGlyph.serif` (toutes les recettes de la base passent par elle pour leurs
  empattements, `grep` : aucune n'utilise sa valeur de retour) par un coin : plein contre le fût (hauteur délié +
  0,70 × fût), long de 1,45 × le débord de la base, flanc en courbe creuse (Bézier, point de contrôle à 55 % vers
  l'angle), bout arrêté au délié. L'accent B est posé sur les lettres accentuées à la place de celui de la base (aigu,
  grave en miroir, circonflexe en deux triangles pleins au sommet ; 34°, base 0,85 × fût). Aucun fichier de la forge
  n'est modifié. Réglages : ceux de B, avec des gouttes plus pleines (ball0 12, ball_k 0,3 au lieu de 9 / 0,15 : elle a
  choisi la goutte) et les variantes choisies.
- Premier rendu → `out_cadrage/t3-esquisse.png`. Vu : coin lisible, formes choisies toutes présentes. Défauts : accent
  des capitales trop haut (L 280 u, repris de la planche Q2) qui mordait les légendes ; lignes du bloc 2 coupées à
  droite ; pieds des diagonales pas montrés de près.
- Deuxième rendu : accent ramené à 205 u en capitale, 180 u en bas de casse ; lignes réduites si elles dépassent ;
  bloc « de près » HEnl AMVRkvy ; bloc « en petit » (capitale ≈ 20 px) Titre seul / même dessin au délié gravable,
  agrandi au pixel. Vu : les coins se posent proprement au bout des diagonales (A, M, V, k, v, y) ; en petit, le Titre
  seul perd presque la diagonale fine du A, pâlit les bras du E et la jambe du R ; le délié gravable les garde.
  Troisième rendu : agrandissement recadré (le L final était coupé), hauteur ajustée. Recadrage de contrôle
  `_bas.png` effacé.
- Ce que l'esquisse montre ENCORE de la base, à dessiner : capitales aux chasses d'Arial (O presque rond), M classique
  (une seule diagonale pleine), V posé sur la ligne. Le titre de l'image le dit.

## 09:05 — Mesures pour la signature des capitales

- Mesuré dans l'esquisse (style Titre, 400), largeur de l'encre / hauteur : O 0,92 ; Q 0,83 ; C 0,78 ; G 0,84 ; D 0,90 ;
  H 0,94 ; N 0,94 ; U 0,82 ; A 1,05 ; V 1,05 ; M 1,17 ; W 1,44 ; E 0,73 ; S 0,72 ; R 0,91 ; 0 (zéro) 0,65 ; o 0,99.
- Décidé : O à 0,78 (ovale vertical, « légèrement condensé ») ; rondes O Q C G D resserrées de 12 à 15 % ; H N U R A V
  d'environ 10 % ; M ramené vers 1,0 ; E S presque inchangés. Le 0 plein (choisi) reste plus étroit que le O (0,65
  contre 0,78) : 0 et O ne se confondent pas (règle 17).

## 09:07 — `TOUR-3.md` écrit

- Contenu :
  1) ce que ses réponses ont décidé ;
  2) « B seul » dit honnêtement, avec les chiffres du délié de B (≈ 18 mm sur l'enseigne ; ≈ 0,03 mm gravé à 3,5 mm ;
     ≈ 0,02 mm en 8–10 pt). Le risque principal : son M aux jambages en délié se lit V en petit (« VAISON »), visible
     au bloc 4 de l'esquisse sur le A et le E. B seul tient à partir d'≈ 9 mm de capitale imprimée (≈ 36 pt, délié
     0,08 mm) ou ≈ 13,5 mm gravée (délié 0,12 mm). Proposition : Intaille Titre = B, plus Intaille Texte, même dessin
     (mêmes recettes), seuls le délié et la hauteur d'x changent ; sinon B seul, avec ces limites ;
  3) ce que je choisis à sa place, avec la raison de chacun ;
  4) l'esquisse retenue ;
  5) la fiche DA complète (rubrique 0 : ses mots des tours 1 et 2) ;
  6) le résumé en 8 lignes et « Je pars là-dessus ? ».
- Choix faits à sa place, et pourquoi :
  - largeur du graveur 0,12 mm à 3,5 mm (= délié de l'esquisse A ; hypothèse prudente au-dessus de 0,05–0,1 mm ;
    ≈ 0,085 mm à 10 pt imprimé ; un seul réglage, hair0, à changer quand le graveur donne son chiffre) ;
  - flanc du coin creux (règle 32) ;
  - triangle B sur tous les accents, tréma et cédille de la base ;
  - gouttes sur le bas de casse et les chiffres qui en ont, plein interrompu coupé net sur C G J S ;
  - capitales chiffrées (O 0,92 → 0,78…), 0 plus étroit que le O ;
  - V et fond du M sous la ligne ;
  - graisses 300–700, défaut 400, marque en 300, 800 retiré ;
  - nom Intaille.
- Relu et corrigé avant de rendre : le seuil « B seul gravé » était calculé pour 0,1 mm alors que je choisis
  0,12 mm (11 → 13,5 mm) ; z et Z retirés de la liste du coin (ils ont des becs, pas des empattements, dans cette
  base) ; la liste des chiffres à goutte ramenée à ce que j'ai vu dans l'esquisse (2, 9).
- Arrêt : pas de police créée (`nouveau.py` non lancé). J'attends le oui (et la réponse sur le fichier Texte).
