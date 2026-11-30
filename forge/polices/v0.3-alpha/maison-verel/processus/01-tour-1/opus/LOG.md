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
