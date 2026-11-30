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
- Regardé `forge/out_cadrage/t2-directions.png` : A garde un délié net en 400 et une allure calme ; B fait vraiment
  « le cheveu » (les barres du E, la diagonale fine du M disparaissent presque à l'échelle de la planche) ; C perd les
  deux. Ce que l'esquisse montre encore de la BASE, à dessiner ensuite : capitales larges aux chasses d'Arial (O presque
  rond, M large), M classique (une seule diagonale pleine), petites gouttes sur a r s 2 9, accent de la base. En 800
  (la plus grasse), l'allure devient « affiche » : à écarter pour la marque, la question des graisses est pour le tour 3.

## 08:43 — Les images des questions (script `forge/out_cadrage/esquisses_t2.py`)

- Écrit `forge/out_cadrage/esquisses_t2.py` : il part des MÊMES styles que la planche (base serif + réglages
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
- Lecture des codes de lettres vérifiée sur MA planche `forge/out_cadrage/t2-q4-variantes.png` (colonnes de gauche à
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

## 09:00–09:04 — L'esquisse retenue (script `forge/out_cadrage/esquisse_t3.py`)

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

---

# Construction — Intaille Titre et Intaille Texte

Fiche du tour 3 validée par la personne (« considère ta fiche comme validée, avec ta proposition ») ; les points non
confirmés sont tranchés dans `TOUR-3.md` § 3 et repris ici quand ils deviennent du code.

## 09:33 — Étape 2 : l'outil

- Lu `nouveau.py` (ce qu'il crée) et `faire.py` (en-tête) : le module de recettes est chargé par son nom (`"recipes"`),
  l'identité se mesure contre `"base_de"`. Deux styles peuvent donc partager UN fichier de recettes.
- Lu `guides/04-modifier-une-recette.md` en entier, `guides/02` (gabarit du brief), `guides/07` (graisses, approche).
- `python3 nouveau.py serif "Intaille Titre"` → `intaille-titre.json` + `intaille_titre_recettes.py` (copie de
  `serif.py`). Ce que la base est déjà : Faste, « Arial, mais en sérif de luxe… empattements filiformes et gouttes ».
  Où s'écarter : la forme des empattements, gouttes ou coupes, l'axe, le contraste. Mon écart : le coin, l'accent, les
  capitales, les pointes.
- Renommé `intaille_titre_recettes.py` → `intaille_recettes.py` (il servira aux deux styles), `"recipes"` mis à jour.
  `python3 check.py faste.json | tail -1` → « OK — aucune alerte. » (la base est saine avant que je commence).

## 09:34 — Étapes 3 et 4 : le style Titre (brief, usage, mots, réglages)

- `"usage": "titrage"` ; `"mots"` : « MAISON VÉREL », « Rêverie gravée au Palais-Royal, été 1927 · 40 ml », « Iris des
  Arcades » ; `"brief"` au gabarit du guide 02 (4 signatures avec leurs lettres).
- Réglages de l'esquisse retenue : xh 460, stress 0, hair0 6, hair_k 0, ball0 12, ball_k 0,3, roundness_uc 0,56 ;
  variantes a deux-etages, g simple, y queue-courbe, 0 plein, 7 barre, t droit, R queue, 4 ouvert, 1 bec. Graisses
  300–700 (800 retiré).
- `python3 check.py intaille-titre.json` → « ⚠ CONTRE-FORME three 2× ex. [650/-0] ouverture de 3 u pour un trait de
  150 u ». Les réglages seuls (délié de 6 u au lieu de 17) ferment le 3 en 700.
- `python3 check.py intaille-titre.json --limite` → « graisse maximale de ce dessin : fût de 134 u (à 136 u :
  CONTRE-FORME three) ; le plus gras du style est à 150 u : au-dessus de la limite, à baisser ».
- Décidé : graisses à pas égal sous la limite, 300 : 62, 400 : 79, 500 : 96, 600 : 113, 700 : 130 (pas de 17 u ; 4 u
  sous la limite). La 400 s'allège un peu (79 au lieu de 88) : cohérent avec les « fines capitales » de la marque. Pas
  de dessin pour aller plus gras : le brief ne demande pas de gras (« jamais clinquante »).

## 09:36–09:42 — Étape 5, signature 1 : l'empattement en coin de burin

- `python3 empreinte.py --ecrire out_intaille-titre/avant.json intaille-titre.json` (avant toute recette) →
  « 5 masters, 150 glyphes, empreinte da920515e040b7f4 ».
- `grep` : 51 appels à `serif()` / `dserif()` / `vstem()`, aucun n'utilise la valeur de retour → je remplace
  `SGlyph.serif` (et `dserif`, qui lui passe les bords réels de la diagonale via `Line.xat` et l'épaisseur en travers)
  dans `intaille_recettes.py`. Un coin = un polygone (`g.poly`) : bout coupé à la hauteur du délié, flanc creux, intérieur
  caché d'un quart de fût dans le fût, cotes linéaires du trait, même nombre de points à toutes les graisses.
- Essai 1 (Bézier quadratique, longueur × 1,45 le débord de la base) : `peek.py … "H n l A M V k y"` →
  `out_intaille-titre/coin.png`. Fûts droits : bon. Diagonales : une petite boucle au pied droit du A, à la jambe du k,
  à la tête droite du V. `check.py` → « ⚠ APPROCHE n n : le blanc entre deux fûts grandit avec la graisse (186 u à 500,
  193 u à 600) ».
- Essai 2 : longueur = débord de la base + 0,45 × serif0 (constante) ; flanc en Bézier cubique qui finit TANGENT au bord.
  `peek.py … "A k V H n" 130 0.75` → `coin-diag.png` : les fûts droits sont beaux (un coin creusé qui se fond dans le
  fût), mais du côté où une diagonale SURPLOMBE le coin, la courbe tangente doit faire demi-tour : une poche ronde.
- Essai 3 : côté en surplomb (test sur le sens de la pente, continu à pente nulle) : coin moitié moins haut, flanc qui
  arrive à la verticale contre la diagonale (l'angle aigu d'un pied de didone). Regardé `coin-diag.png` : plus de poche ;
  petits coins francs au pied droit du A, à la jambe du k, à la tête droite du V.
- `check.py` → encore « ⚠ APPROCHE n n (182 u à 500, 183 u à 600) » : le coin grandit avec le fût et l'approche optique
  le compte au bord. La base fixe elle-même son approche (`C.sb_n = 0.30*c_n+12+0.10*max(0.0, dS)`, avec un coude à
  88 u, entre mes masters 79 et 96). Remplacée par une formule linéaire qui serre doucement : `0.30*c_n+12-0.08*dS`.
  Prévu 187 → 170 ; mesuré « 300 : 188 u, 400 : 183, 500 : 179, 600 : 174, 700 : 170 » → « OK — aucune alerte. »
- `empreinte.py --comparer` : 73 glyphes changés, tous à empattements (A B D E F H I J K L M N P R T U…, leurs
  accentuées, et le bas de casse à empattements), plus le crénage. Rien d'autre.

## 09:42–09:44 — Signature 2 : l'accent B

- Lu `marks()` : l'aigu de la base est déjà un trait effilé (fin en bas, plein en haut), mais dressé (58°) et réduit en
  épaisseur sur les capitales (× 0,86), contre la règle 12. `grep` dans `check.py` : pas de contrôle propre aux accents.
- Réécrit : triangle couché à 34° (`ANG_ACC`), plein 0,8 fût sans réduction sur les capitales (seule la hauteur se
  réduit), pointe arrêtée au délié (1,25 H) ; grave en miroir ; circonflexe = deux triangles pleins au sommet.
- Rendu `out_intaille-titre/accents.png` (300 et 700, « ÉVÊÈ éêèà îô Rêverie été ») : aigu et grave justes. Le
  circonflexe, coupé à l'horizontale au sommet, faisait un long toit plat en 700 (à 34°, une coupe horizontale mesure
  0,65 fût / sin 34° par bras) → coupé à la verticale sur l'axe : chevron pointu. J'ai cru l'aigu des capitales plus
  dressé : mesuré (boîtes 163 × 122 contre 187 × 138 en bas de casse), même angle ; c'était la taille de l'image.
- `check.py` → « OK — aucune alerte. »

## 09:44–09:47 — Signatures 3 et 4 : capitales resserrées, pointes, M inversé

- Lu la section CAPITALES : les largeurs sont des formules par lettre. Changé les constantes, gardé la pente en
  fonction du trait : O `ccap(493)` → `ccap(390)` (C G Q Œ suivent par `rx_O`), H N `373 → 306`, D `402 → 310`,
  P R `338 → 285`, B `332 → 290`, U `388 → 328`, K `400 → 340`, A V `590 → 515`, W `780 → 700`, X `500 → 450`,
  Y `540 → 490`, T `500 → 470`, Z `470 → 445` ; E F L S I J inchangés. `peek.py … "MAISON VEREL HUAKXY"` →
  `caps.png` : O ovale vertical, rythme régulier, de la 300 à la 700.
- M inversé : deux jambes en délié, un V plein (deux diagonales pleines depuis les coins du haut), symétrique ;
  `C.M_blancs` recalculé sur les bords réels (contrôle ÉQUILIBRE). Pointes : V, v, W, w, fond du M, sommet du A
  décalés sous la ligne ou au-dessus de la capitale.
- `peek.py … "V M A" 130 0.8` → `pointes-zoom.png` : `zigw` fait de chaque sommet un PLAT (« plat commun ») ; le V et
  le M finissaient sur un plat large, contraire à « pointe basse très aiguë » et « fond pointu ». Ajouté `zigp` aux
  recettes : à chaque sommet intérieur, le bord gauche du trait d'avant et le bord droit du trait d'après passent par
  le point, chaque trait est coupé le long du bord extérieur de son voisin. Regardé `pointes-zoom.png` (V M A W) et
  `pointes-lc.png` (v w en 300 et 700) : vraies pointes, nettes en maigre et en gras.
- `check.py` → « ⚠ REPÈRE A / M / V / W 5× : bas à -21.5, à 7.2 u du repère le plus proche ». Mes pointes à 0,03 × la
  hauteur tombaient entre deux repères → posées sur la ligne de dépassement des rondes (`ov`, `ovc`), comme le bas du
  O. → « OK — aucune alerte. »

## 09:48 — `faire.py intaille-titre.json` (premier passage)

- « LIVRABLE : aucun contrôle en alerte ». Identité : écart à la base 99 % ; dessin : 47 lettres ou chiffres
  redessinés (a b d f h i j k l m n p q r t u v w x y A B C D E F G H I J K L M N O P Q R T U V W X Y Z one four).
  Restés ceux de la base : c e g o s z S zero two three five six seven eight nine.
- Je ne m'arrête pas là : les chiffres et le S sont restés la base. Prolongement naturel du coin : les BECS au bout des
  barres en délié (E F L T Z, base du 2, drapeaux du 5 et du 7), aujourd'hui de minces traits verticaux.

## 09:49–09:50 — Prolongement de la signature 1 : les becs en coin

- Lu `abeak` (13 appels) : un bec est un fût vertical d'épaisseur constante. Réécrit en coin de burin : bord extérieur
  droit, plein contre la barre (délié du bec + 0,30 fût), flanc intérieur creux qui arrive tangent au bord de la barre,
  bout au délié du bec ; `mid=True` pour les deux becs centrés sur une barre (bras du milieu de E F et du Œ) : double
  coin, plein au centre.
- `peek.py … "E F L T Z z 2 5 7" 62,130 0.55` → `out_intaille-titre/becs.png` : les bras du E s'évasent vers la barre,
  le bras du milieu est un double coin ; T Z z, base du 2, drapeau du 5, 7 portent le même coup de burin.
- `check.py intaille-titre.json` → « OK — aucune alerte. »

## 09:51 — Le style Texte

- `intaille-texte.json` = copie du Titre : `"family": "Intaille Texte"`, `"usage": "texte"` (contrôle CONFUSION
  actif), mêmes recettes (`intaille_recettes`), délié hair0 20 + hair_k 0,03 (≈ 24 u en capitale à 400 ≈ 0,12 mm à
  3,5 mm de capitale : la largeur de gravure choisie au tour 3), xh 490, roundness_uc 0,58 ; ses mots (cartes).
- `check.py intaille-texte.json` → « OK — aucune alerte. » (CONFUSION comprise : l I 1, 0 O distincts).
  `--limite` → « fût de 168 u (gorge du a) ; il reste 38 u de marge ». Mêmes graisses que le Titre (300–700) : la même
  famille, et pas de gras demandé.

## 09:51 — `faire.py` sur les deux styles

- Titre : « LIVRABLE : aucun contrôle en alerte » ; écart à la base 99 % ; dessin : 51 lettres ou chiffres redessinés
  (a b d f h i j k l m n p q r t u v w x y z A B C D E F G H I J K L M N O P Q R T U V W X Y Z one two four five
  seven) ; restés la base : c e g o s S zero three six eight nine.
- Texte : « LIVRABLE » ; écart 98 % ; les mêmes 51 lettres.

## 09:52–09:55 — Les épreuves, regardées en entier

- `out_intaille-titre/epreuve.png` : le dessin est juste (coins, accents couchés, M inversé, O ovale, 7 barré, 4 ouvert,
  1 à bec, y à queue courbe, g simple, t droit). Mais à cette taille (capitale ≈ 60 px), le délié de 6 u fait moins
  d'un pixel : les barres du e, du t et du f disparaissent (« Rêvcric », « lhéâlrc », « lêlé »), et en 700 les jambages
  du M de MAISON s'effacent. C'est la limite annoncée au tour 3 : le délié du Titre n'atteint un pixel qu'à partir d'une
  capitale d'≈ 112 px (corps ≈ 150 px), et à l'impression qu'à partir d'≈ 36 pt. Je ne change pas le contraste qu'elle
  a choisi (« B ») ; je l'écris dans le rapport : Titre au-dessus de ces tailles, Texte en dessous.
- `out_intaille-titre/epreuve-petit.png` : en 14–24 px, le Titre fait un pochoir (déliés perdus) — attendu, c'est le rôle
  du Texte.
- `out_intaille-texte/epreuve.png` : se lit bien ; M inversé lisible avec ses jambages, barres du t et du e présentes,
  formes choisies visibles, accents couchés. Défaut de mise en page seulement : ma ligne de mots est trop longue pour
  l'épreuve (« depuis 19… » coupé) → raccourcie.
- `out_intaille-texte/epreuve-petit.png` : lisible à 18 et 24 px, 400 et 700. À 14 px, la barre en délié du t droit et
  du e s'amincit (« atelier », « tolérée » demandent un second regard) : limite d'un texte à fort contraste à l'écran,
  à noter. À l'impression en 9–10 pt, le délié fait ≈ 0,08 mm.

## 09:53–09:56 — Reprises et vérifications avant de livrer

- Mots du Texte raccourcis (« Composé au Palais-Royal depuis 1927. ») ; `faire.py intaille-texte.json` → « LIVRABLE ».
  Regardé le haut de la nouvelle épreuve (recadrage effacé ensuite) : la ligne tient.
- `epreuve.py` → `out_intaille-titre/titre.png` (corps 160 : « M A I S O N V É R E L » en 300, « Rêverie gravée »,
  « Iris des Arcades » en 700) et `out_intaille-texte/titre.png` (corps 96). Vu : la marque en 300 espacée a l'allure
  voulue ; dans le Titre, même à 160 px, la barre du e de bas de casse reste sous le pixel (« Rêvcric ») → le Titre est
  un style de capitales en grand ; écrit dans le rapport, avec la piste (hair0 9–10) si l'on veut des minuscules en
  titre à l'écran. Le Texte, lui, tient en grand comme en titre.
- Bases intactes : `check.py faste.json` → « OK — aucune alerte » ; `serif.py`, `faste.json`, `glyphs.py`,
  `build.py`, `check.py` à leur heure d'installation (08:12) ; `diff serif.py intaille_recettes.py` : mes 8 blocs
  INTAILLE. Dossier sans dépôt Git (rien à committer, rien committé).
- Métriques verticales (fontTools) : yMax 894 / 904, ascendante 950 : les accents des capitales ne sont pas coupés ;
  150 glyphes, axe wght 300–700, dans les deux polices.
- Nom : recherche web « "Intaille" typeface font » → aucune police de ce nom dans les résultats (polices « gravées » :
  Eingraviert, Engravia, Engraving CC…). Pas une recherche d'antériorité : dit dans le rapport.

## 09:56 — `RAPPORT.md` écrit

- Au format du § 5 du skill font-forge (guide 08) : police, lecture du brief et choix faits seul, signatures avec
  leurs lettres, contrôles (LIVRABLE × 2, 51 lettres redessinées, ce qui reste la base), regardé à l'œil, usage (tailles
  minimales du Titre), limites et faiblesses, fichiers.
- Fin : les deux styles sont LIVRABLE et leurs épreuves ont été regardées en entier.

---

# Version 2 — « juste refais proprement à partir de ces bases-là la fonte »

## 10:05 — Lecture des retours

- Lu `RETOURS.md` (ses remarques citées) et les images de `retours/` :
  - `epreuve-intaille-annotee.png` : sur mon Intaille Texte, le bec du 1 redessiné en rouge (court, collé au fût), un
    arrondi dans l'angle intérieur du 5 (barre / fût) et du 2 (descente / base) ;
  - `A-coins-annote.png` : mon A, recadré et agrandi (`forge/out_v2/_A_pied_*.png`). Au pied droit, une petite dent au
    bord de la diagonale au-dessus du coin, et en rouge un flanc qui part HAUT du bord du trait et descend en courbe
    jusqu'au bout. Au pied gauche (délié), en rouge, un coin creusé des deux côtés, qui monte le long du délié avec de
    la hauteur ;
  - `fins-de-traits-annotees.webp` : dans mes propositions b, c, d du tour 2, les bords vert (extérieur) et rouge
    (intérieur) se croisaient au sommet de la courbe ; sur le coin f, en cyan, des flancs courbes tangents au fût ;
  - `un-a-bec-annote.png` : le bec du 1 réduit à un petit élargissement collé au fût.
- Lu les règles 37 à 41 (skill font-forge-drawing-rules, mis à jour à 10:04) : bords qui ne se croisent pas ;
  raccord proposé aussi en courbe et congé dans les angles intérieurs (5, 2) ; un empattement part du trait qu'il
  termine, et un délié peut avoir un pied qui s'évase ; un bec tient à son fût ; deux lettres qui partagent un trait
  se distinguent ailleurs (t droit / f).
- `diff serif.py` (base mise à jour à 10:04) avec ma copie v1 : hors de mes blocs INTAILLE, seuls le 1 à bec (court,
  pris dans le fût par un congé), le t droit (sans empattement au pied) et leurs descriptions ont changé. `check.py`
  n'a pas changé : pas de nouveau contrôle automatique, tout se vérifie à l'œil.
- Sauvegardé la v1 : `forge/out_v2/intaille_recettes_v1.py`, `intaille-titre_v1.json`, `intaille-texte_v1.json`.
- `peek.py … "A" 62,79 1.6` (v1) → `out_v2/_A_v1.png` : du côté où une diagonale surplombe le coin (droite du pied du
  délié, intérieur du pied plein), ma règle v1 « arrivée verticale » donnait un petit bloc à face verticale et sommet
  rond, posé à côté du trait : le « détaché ». Le pied du délié n'avait qu'un fil plat.

## 10:09–10:11 — Le coin en congé (règles 38, 39)

- Réécrit `serif()` : le flanc est un congé (Bézier cubique) qui quitte le bout du coin à l'horizontale et arrive
  tangent au bord de SON trait, diagonale comprise, avec la même règle partout (plus de cas « surplomb »). Hauteur
  contre le trait : t + 0,35 × trait + 0,35 × fût de la police (sur un plein, la même qu'en v1 ; sur un délié, un pied
  qui s'évase, avec de la hauteur).
- `peek.py intaille-texte.json out_v2/coin2.png "A H n" 62,130 0.9`, puis `coin2-A-pieds.png` (A en 700, × 2,2) : H et
  n ont un vrai congé ; le pied du délié du A monte et s'épaissit des deux côtés comme sur son dessin ; au pied plein,
  le flanc extérieur part haut sur la diagonale et descend en longue courbe (son trait rouge). Dans l'angle aigu sous
  une diagonale (intérieur des pieds), le congé fait une petite anse arrondie qui part du trait : gardé, c'est la
  même règle partout et ce que dessinent ses traits rouges.
- Les becs (E F L T Z z, 2 5 7) : même congé, parallèle au bord extérieur au bout, tangent à la barre.

## 10:11–10:13 — Le 1, le t, les congés intérieurs, les rondes

- 1 à bec : la recette corrigée de la base, reprise telle quelle (bec court, pris dans le fût par un congé, sans trou).
  t droit : sans empattement au pied, coupé net (règle 41, base corrigée). `peek.py … "1 t f l E 2"` → `out_v2/un-t.png` :
  1 court et lié, t et f distincts.
- Congé intérieur (`conge()`, Bézier tangente aux deux bords, rayon 0,03 × hauteur + 0,25 × fût) dans les angles
  barre / trait : 2 (descente / base), 5 (fût / barre), et par la même fonction 7 (barre / diagonale), Z et z (deux
  angles). `peek.py … "2 5 7 Z z" 62,130` → `out_v2/conges.png` : arrondis visibles, lettres pas ramollies.
- Rondes du bas de casse (faible en v1 : « restées celles de la base ») : son « compas : non, les courbes ne sont pas des
  cercles purs » étendu au bas de casse. Le o était à 0,99 (presque rond) → `c_o` 296 → 252 (o ≈ 0,90 ; c e œ suivent),
  `c_b` 274 → 238 (b d p q, a, g), s 352 → 330. `peek.py … "o c e s b d p q a g"` → `out_v2/rondes.png` : ovales légers,
  accordés aux capitales ; en 700 l'œil du e et la panse du a restent ouverts.
- `check.py intaille-texte.json` → « ⚠ CONFUSION one 9× : le 1 a la silhouette du l ». Avec le bec court qu'elle
  demande, la tête du 1 a la forme de celle du l (un coin à gauche). Règle 41 : ils se distinguent ailleurs → le 1 à bec
  perd son pied (coupé net, comme le t droit) ; le l garde ses coins. `out_v2/un-l.png` : 1, l, I distincts.
  → « OK — aucune alerte. »

## 10:14 — Le Titre en petit (faible en v1)

- `hair0` du Titre 6 → 10. Le délié des capitales passe de ≈ 6,4 à ≈ 10,6 u. Il atteint 1 px dès une capitale d'≈ 67 px
  (contre 112 px en v1), ≈ 0,09 mm à 6 mm de capitale imprimée ; sur l'enseigne de 2 m, ≈ 3 cm au lieu de 1,8. Il reste
  plus de 8 fois plus fin que le plein : le contraste reste le plus fort de la famille (le Texte est à ≈ 3,5 fois).
- `check.py` des deux styles → « OK — aucune alerte » ; `--limite` : Titre 150 u (marge 20 u ; la v1 était à 134),
  Texte 168 u (marge 38 u).

## 10:15–10:17 — Tour des diagonales

- `peek.py intaille-titre.json out_v2/diagonales.png "AKkMNVWXYvwxy" 62,130` puis `vy.png` (× 1,4, 700) : en tête du
  bras fin du y, le coin se détachait (liseré blanc, petite pointe) : il était appelé avec des bords VERTICAUX sur un
  délié en diagonale (branche « queue courbe »). → bords réels du délié passés à `serif()`. En corrigeant, j'ai
  supprimé par erreur le coin du gros bras (tête plate) ; remis. `vy-haut.png` : têtes du v et du y identiques,
  attachées.
- Règle 37 vérifiée sur la police : les bouts de courbe ont des gouttes (bas de casse, chiffres) ou un plein
  interrompu dont le bord extérieur reste l'ovale (C G S) ; coins, becs et accents finissent sur une coupe de la
  hauteur du délié ; aucun bout n'amincit par croisement de ses bords (le croisement était dans mes schémas b, c, d
  du tour 2, pas dans la police).

## 10:16 — `faire.py` v2 sur les deux styles

- `python3 faire.py intaille-titre.json` → « LIVRABLE : aucun contrôle en alerte » ; écart à la base 99 % ; dessin :
  55 lettres ou chiffres redessinés (a b c d e f g h i j k l m n o p q r s u v w x y z, A B C D E F G H I J K L M N O P Q
  R T U V W X Y Z, 1 2 4 5 7) ; restés la base : t S 0 3 6 8 9 (le t est celui de la base corrigée, repris tel quel).
- `python3 faire.py intaille-texte.json` → « LIVRABLE » ; écart 98 % ; les mêmes 55.

## 10:16–10:18 — Épreuves v2, regardées en entier

- `out_intaille-titre/epreuve.png` : se lit à la taille de l'épreuve (en v1 : « Rêvcric », « lhéâlrc ») ; barres du e,
  du t, du f présentes ; le M de MAISON garde ses jambages en 700 ; 1 court sans pied, congés du 2, du 5, du 7 visibles.
- `out_intaille-titre/epreuve-petit.png` : plus un pochoir ; se lit à 18 et 24 px en 400 et 700 ; 14 px reste fragile.
- `out_intaille-texte/epreuve.png` : se lit bien ; rondes ovales accordées aux capitales ; t (pied coupé) et f distincts.
- `out_intaille-texte/epreuve-petit.png` : bien à 18 et 24 px, correct à 14 px ; « 1 250 » se lit.
- `epreuve.py` depuis les polices CONSTRUITES : `out_v2/retours-v2.png` (A 1 2 5 7, corps 240, 400 et 700) : pieds du A en
  congé partant de leurs traits, 1 court lié au fût sans trou, arrondis intérieurs du 2, du 5, du 7 ;
  `out_intaille-titre/titre.png` : « Rêverie gravée » lisible en grand, la marque en 300 garde son contraste ;
  `out_intaille-texte/titre.png` refait.
- Vérifications : `check.py faste.json` → « OK — aucune alerte » ; base inchangée par moi (`serif.py` daté 10:04 : la mise
  à jour du coordinateur) ; métriques : yMax 894 / 904 sous l'ascendante 950, 150 glyphes, wght 300–700. Réglages du
  Titre : seul `hair0` a changé (6 → 10).

## 10:19 — `RAPPORT.md` mis à jour (section « Version 2 »)
- Section « Version 2 » ajoutée en tête de `RAPPORT.md` : tableau retour → correction → règle, contrôles v2 (LIVRABLE ×
  2, 55 lettres redessinées), regardé à l'œil, usage mis à jour (Titre dès ≈ 94 px / ≈ 21 pt), ce qui reste faible.
  Les sections v1 restent dessous, sous « Version 1 ».
- Fin de la version 2 : les deux styles sont LIVRABLE, épreuves regardées en entier.
