# Base « attachée » (écriture attachée) — notes de fusion

Chantier : une nouvelle BASE de la forge, l'écriture attachée, où les minuscules se lient dans le mot. Code dans un
module nouveau (`forge/attachee.py`) ; crochets minimes dans les fichiers partagés ; README, CHANGELOG, skills et guides
non touchés : les textes à y reporter sont au § 6.

## 0. Où on en est : deux temps, et un arrêt entre les deux

Une première version (police **Sarment**, commit `6a907f7`) partait de la liaison : une écriture scolaire où chaque
minuscule entrait et sortait sur une droite commune. La personne l'a vue et demande de construire la base autrement ;
ses mots exacts :

> « le truc de la police liée utilise une font courbé normale et après trouve des racordement avec toutes les
> possibiilitées avec des petites adaptation de lettre si nécessaire mais valide avant déjà les lettre détachées »

D'où deux temps :

- **Temps 1 — fait dans ce commit, À VALIDER.** Une italique normale, monoligne, à la plume ronde, aux lettres
  DÉTACHÉES (police **Liseron**). Chaque lettre doit être bonne seule et dans les mots sans liaison. Elle passe
  LIVRABLE sans aucune variante contextuelle de lettre.
- **Temps 2 — pas commencé, attend la validation des lettres.** Trouver un raccord pour TOUTES les paires de
  minuscules, accents compris : de la sortie de la lettre de gauche à l'entrée de celle de droite. Là où une paire ne
  se raccorde pas proprement, une petite variante d'entrée ou de sortie (calt), sans redessiner la lettre. La lettre
  détachée validée doit rester reconnaissable dans le mot lié.

**Sarment est retiré de l'arbre** (`sarment.json`, `polices/alpha-test/Sarment[wght].*`) et reste dans l'historique
(commit `6a907f7`). Ses recettes n'existent plus dans `attachee.py`, qui dessine maintenant l'italique : garder le style
aurait construit, sous le nom Sarment, une autre police. Ce qui reste utile pour le temps 2 est gardé (§ 4).

## 1. Le style choisi, et pourquoi

**Une italique monoligne à la plume ronde, penchée de 12° par dessin.** C'est la base la plus robuste pour une
écriture qui se liera ensuite :

- la plume ronde (trait constant, bouts en demi-disque) est le seul outil où deux traits qui se recouvrent ne laissent
  aucune couture, quel que soit l'angle : les raccords du temps 2 pourront se poser n'importe où sans « marche » ;
- les formes sont celles d'une italique lisible (a et g à un étage, f à jambage, arches qui naissent haut dans le
  fût, u et y en arche retournée) : rien d'une écriture scolaire, pas de boucles, pas d'attaques ;
- chaque minuscule finit par une sortie naturelle et courte, la même partout : c'est d'elle que partiront les
  raccords, et elle se lit déjà comme le mouvement de la main sans rien lier ;
- un seul geste par forme (une arche, une panse, une sortie, un jambage) : chaque décision de la charte touche toute sa
  famille, ce qui garde la cohérence quand on ajoutera des formes contextuelles.

Usages visés : mariage et faire-part, pâtisserie, cosmétique, enseigne, signature (titrage), graisse 300 à 700.

## 2. La charte (une décision par point, tenue partout — règles 42 et 42 bis)

| point | décision |
|---|---|
| outil | plume RONDE : trait constant, chaque bout est un demi-disque ; aucune coupe droite |
| pente | `inclinaison` 12°, appliquée au squelette (les traits gardent leur épaisseur) |
| haut des fûts | un bout rond, sans attaque (i j m n p r u v w y ; montantes b d h k l) |
| arches | h m n r et la panse de b p naissent DANS le fût, haut (`branche` 0,56 x ; panse `branche_panse` 0,62 x), en biais (72°) : la branche de l'italique. u et y sont le n retourné |
| panses de a d g q | nées de même dans le fût de droite : a et g à un étage |
| pied d'un fût qui FINIT la lettre (a d h i l m n t u ı) | LA SORTIE : un crochet court qui tourne sur la ligne et remonte à 50°, identique partout (`crochet`) |
| pied d'un fût suivi d'une arche (h m n p r) | un bout rond |
| jambages | f g j y : le même crochet, en miroir et un peu plus grand (`jambage`) ; p q : un bout rond |
| courbes ouvertes | c e s, le haut du f, le bras du r : un bout rond, tangente à ~45° (c et e finissent au même point de leur ovale, 314°) |
| diagonales | k v w x z : droites, bouts ronds ; deux diagonales partagent leur pointe (angle net dedans, rond dehors) |
| rondes | o est un anneau ; c, e, la panse du œ en dérivent |
| e | un seul geste : la barre part de la gauche, monte, tourne dans la panse, qui repasse par son départ et finit comme le c |
| f | italique à jambage : le haut tourne à droite, le bas à gauche (le même crochet, retourné) |
| point, accents, ponctuation | la même plume ; le point est un disque de 1,25 trait (`dot`) ; le haut du point du i et du t sur le même repère |
| capitales | des romaines écrites à la même plume, penchées de même ; chiffres et signes : la même plume, axe des signes au milieu des chiffres, trait d'union bas de casse après une minuscule (règle 27) |

Proportions : x 450, capitales 680, montantes 760, descendantes −250 ; pas du n 0,50 x + 0,55 trait (`pas_n`).
Fût de 36 u (300) à 84 u (700) ; le dessin tient jusqu'à 110 u (`check.py --limite` : il reste 26 u de marge).

## 3. Ce que j'ai ajouté ou changé

### Fichiers

| fichier | contenu |
|---|---|
| `forge/attachee.py` | réécrit : les recettes de l'italique (minuscules, capitales, chiffres, signes, accents) ; les gestes communs `crochet`, `jambage`, `arche`, `cuvette`, `panse_gauche` ; `Chemin` (courbes d'Hermite), `capsule` (bouts ronds), `Plume` |
| `forge/liseron.json` | nouveau : le style de démonstration Liseron |
| `forge/polices/alpha-test/Liseron[wght].ttf`, `.woff2` | nouveaux : la police construite |
| `forge/sarment.json`, `forge/polices/alpha-test/Sarment[wght].*` | retirés (dans l'historique, commit `6a907f7`) |
| `forge/liaisons.py` | gardé tel quel pour le temps 2 ; docstring rendue générale (elle citait Sarment) |
| `forge/tests.py` | les 7 tests `test_attachee_*` remplacés par 7 tests du temps 1, toujours avant `if __name__` |

### Clés de style (lues par `attachee.py`)

| clé | rôle | Liseron |
|---|---|---|
| `inclinaison` | pente de DESSIN en degrés, appliquée au squelette ; mesures le long de la pente (ci-dessous) | 12 |
| `pas_n` | pas des fûts du n, en part de x (plus 0,55 trait) | 0,50 |
| `branche` | hauteur où l'arche naît dans le fût, en part de x | 0,56 |
| `branche_panse` | hauteur où la panse de a b d g p q naît dans le fût | 0,62 |
| `sb_stem` | approche d'un fût de MINUSCULE, [maigre, gras] (la clé existe ; ici elle ne règle plus que les minuscules) | [56, 36] |
| `sb_stem_uc` | approche d'un fût de CAPITALE, [maigre, gras] (nouvelle) | [100, 84] |
| `dot`, `espace` | point (en traits), chasse de l'espace | 1,25 ; 330 |

`sb_stem_uc` existe parce que le fût d'une minuscule porte déjà la sortie, qui avance vers la voisine, et celui d'une
capitale non : au rapport fixe de `sb_stem` (capitales = 1,18 × minuscules), « HIJKLMN » se touchait presque.
`attachee.py` pose les quatre unités dans `Ctx.sb`, que `build.spacing` lit déjà.

### Crochets dans les fichiers partagés

| fichier | crochet | effet sur les autres bases |
|---|---|---|
| `build.py` | **nouveau** : `redresse()` ; dans `spacing()`, un style à `inclinaison` est mesuré dans l'espace droit du dessin (le long de sa pente), comme on espace une italique | aucun : sans `inclinaison`, rien ne change |
| `build.py` | (temps 0, gardé pour le temps 2) chasse dessinée (`g.width`) qui garde son axe ; composé sans Unicode ; pas de crénage entre lettres `LIEES` ; `DEBUT_DE_MOT` (calt) | aucun (déclarations absentes ailleurs) |
| `check.py` | **nouveau** : `dans_la_pente()` ; les OUVERTURES d'un style à `inclinaison` se mesurent le long de sa pente (dans `run` et dans `cede`) | aucun : sans `inclinaison`, la fonction rend les mêmes polygones |
| `check.py` | (gardé) ÉQUILIBRE et jambes du M tiennent compte d'`inclinaison` ; CONTACT, SERRÉ, BLANCS (m w), ÉPAISSEUR et ÉQUILIBRE (o) ménagent les paires d'une base qui déclare `LIEES` | aucun ; et Liseron, qui ne déclare pas `LIEES`, passe TOUS les contrôles des lettres |
| `joints.py` | (gardé) appelle `liaisons.verifier` ; sur Liseron, il dit qu'il n'y a ni ligature ni liaison à vérifier | aucun |
| `nouveau.py` | `BASES['attachee']` pointe sur `liseron.json` (outil, usages, écarts possibles) | aucun |

Pourquoi les deux mesures « le long de la pente » : penchée, une colonne verticale à 12 % ou 88 % de la largeur ne
traverse plus le haut ET le bas de la lettre ; elle était aveugle (une seule tache d'encre : rien de mesuré sur le
côté ouvert de c, s, C, S, 2, 3, 5, 6, 9) ou tombait dans l'angle rentrant sous la barre du G (fausse alerte de 9 u). Et
l'espacement mesuré penché comptait comme blanc la pente du fût (son pied avance, sa tête recule) : l'approche obtenue
n'était plus celle qu'on règle, et en gras le plancher d'un flanc prenait le relais — le blanc entre deux n
grandissait avec la graisse (APPROCHE). Mesurée le long de la pente, l'approche d'un fût est celle qu'on règle, et le
blanc entre deux n décroît : 159, 159, 157, 155, 146 u de 300 à 700.

## 4. Ce qui reste de Sarment pour le temps 2

Gardé dans l'arbre : `liaisons.py` (sur la police construite, chaque paire de minuscules se lie-t-elle sans trou ni
marche, calt compris ; point de jonction mesuré au centre du recouvrement), son appel dans `joints.py`, `LIEES` (pas
de crénage entre lettres liées, contrôles ménagés), `DEBUT_DE_MOT` (forme posée quand aucune lettre ne précède), les
composés sans Unicode (`eacute.xxx`), les chasses dessinées.

Leçons à reprendre (vérifiées sur Sarment, à toutes les graisses) :

- un raccord ne se voit pas si, de part et d'autre de la jonction, les deux traits sont DROITS sur une longueur qui
  cache le bout rond de l'autre : `L ≥ 2 e + ½ trait` (e = recouvrement) ; un raccord courbe jusqu'à la jonction se
  voit en gras ;
- une lettre sort par son bord droit : une sortie qui part du milieu du bas (e, c) fait déborder le flanc droit ;
- une entrée qui épouse une panse arrive près de son sommet ; arrivée bas, elle colle la panse à la lettre d'avant ;
- un raccord haut (après o v w b r) ne se pose pas à plat sur la hauteur d'x (il barre le mot) : il redescend un peu ;
- c'est la lettre qui SUIT qui porte le raccord haut : sans calt, chaque lettre finit proprement.

Méthode prévue pour le temps 2 : classer les sorties (crochet bas a d h i l m n t u ; bas des courbes c e ; haut :
o v w b r ; jambages f g j y ; fins de diagonales k x z ; s) et les entrées (fût à bout rond i j m n p r u v w y ; panse
a c d g o q ; e ; s ; montantes b f h k l ; t ; x z), tracer pour chaque couple un raccord du crochet vers l'entrée,
puis faire passer `liaisons.py` sur la matrice complète (a–z et é è ê ë à â ç ô î ï ù û œ). Les paires qui ne se
raccordent pas proprement reçoivent une variante d'entrée ou de sortie posée par calt.

## 5. Preuves

- **LIVRABLE** : `python3 faire.py liseron.json` — « OK — aucune alerte », LIVRABLE, 5 masters de 300 à 700, 150
  glyphes (145 caractères : le jeu commun de la forge). Fidélité ≤ 1,0 u. Aucune variante contextuelle de lettre : la
  seule règle calt est le trait d'union bas de casse, commune à toutes les bases.
- **check.py** sur liseron.json, les 7 styles des bases et les 19 styles d'essai : « OK — aucune alerte » partout
  (25 styles), sauf `essai-faste-gy` et `essai-faste-texte` : 1 alerte RÉFÉRENCE sur « = », **préexistante** (la même
  avec le code d'origine, lancé à part), sans rapport avec ce chantier.
- **Bases existantes inchangées** : `empreinte.py --comparer` (empreinte écrite AVANT tout le chantier) sur sans,
  arpent, faste, sillage-texte, sillage-titre, roseau, encre : IDENTIQUE partout — contours, chasses, crénage, glyphe
  par glyphe, à tous les masters : « Aucun point n'a bougé ».
- **tests.py** : 15/15 (les 8 tests existants et les 7 `test_attachee_*` du temps 1).
- **nouveau.py** : `python3 nouveau.py attachee "Essai Vrille"` crée un style et une copie des recettes qui se
  construisent (fichiers d'essai retirés ensuite).
- **joints.py** sur Liseron : ni ligature ni liaison à vérifier (les lettres sont détachées).
- **coherence.py** : chaque ligne de la charte tenue (fins de courbes, têtes et pieds, angles vifs partout, diagonales,
  rondes, crochets, points et accents, signes). **hauteurs.py** : signes sur l'axe des chiffres, trait d'union bas de
  casse après une minuscule. **dents.py** : aucune dent.
- **À l'œil**, en grand et en petit (14, 18, 24 px), à 300, 400, 700 : chaque minuscule seule, l'alphabet, les
  capitales, chiffres et signes, les mots « bonjour », « pâtisserie », « mariage », « Élise & Noé », « ouvert ».

## 6. Texte prêt pour les guides, aide.py, les skills

À reporter une fois le temps 1 validé (le texte du temps 2 viendra avec les raccords).

### Guide 03 — tableau « Choisir la base »

```markdown
| écriture penchée puis attachée : mariage, pâtisserie, cosmétique, enseigne, signature | `attachee` | italique monoligne à la plume ronde, penchée par dessin ; titrage, 300-700 ; les raccords entre lettres viendront par calt |
```

### Guide 10 — nouvelle section, à placer après « Une forme à la demande »

```markdown
## Une écriture attachée : d'abord les lettres détachées, ensuite les raccords

Une écriture attachée se construit en deux temps. On dessine d'abord une italique normale, aux lettres DÉTACHÉES, et
on la fait valider seule et dans les mots : chaque lettre doit tenir sans liaison. Ensuite seulement on cherche un
raccord pour chaque paire de minuscules — de la sortie de l'une à l'entrée de l'autre — et une petite variante
d'entrée ou de sortie (calt) là où une paire ne se raccorde pas proprement. Partir de la liaison (une droite commune
où toutes les lettres entrent et sortent) donne une écriture scolaire : les lettres y sont déformées par la liaison,
et ne se lisent plus seules.

- **Une seule sortie.** Toutes les lettres qui finissent par un fût finissent par le même geste (base `attachee` :
  un crochet court qui tourne sur la ligne) ; c'est de lui que partiront les raccords.
- **Une pente de dessin se mesure le long de la pente** (`inclinaison`) : l'espacement et les ouvertures sont mesurés
  dans l'espace droit du dessin (`build.redresse`, `check.dans_la_pente`), comme on espace une italique.
- **Vérifier les raccords** : `python3 joints.py police.ttf` appelle `liaisons.py` dès que deux n se touchent.
```

### Guide 06 — sous le tableau des alertes

« Une pente de DESSIN (`inclinaison`, base `attachee`) : les OUVERTURES se mesurent le long de la pente (penchée, une
colonne verticale près du bord ne traverse plus le haut et le bas de la lettre), ÉQUILIBRE et les jambes du M en
tiennent compte, et l'espacement aussi (`build.spacing`). »

### aide.py — entrées de `REGLAGES`

```python
'inclinaison': ("pente de DESSIN en degrés, appliquée au squelette (les traits gardent leur épaisseur) ; l'espacement et les ouvertures se mesurent le long de cette pente", "8-14 pour une italique", 'attachee'),
'pas_n': ("pas des fûts du n, en part de x (plus 0,55 trait) : la largeur des minuscules", "0.44-0.56", 'attachee'),
'branche': ("hauteur où l'arche (n m h r) naît dans le fût, en part de x", "0.50-0.66 ; plus haut = plus italique", 'attachee'),
'branche_panse': ("hauteur où la panse de a b d g p q naît dans le fût, en part de x", "0.56-0.72", 'attachee'),
'sb_stem_uc': ("approche d'un fût de capitale [maigre, gras], quand la sortie des minuscules oblige à régler les deux à part", "[90, 75]-[105, 88]", 'attachee'),
```
Et ajouter `attachee` aux modules de `squareness`, `squareness_uc`, `dot`, `cap_ratio`, `sb_stem`, `espace`.

### Skill font-forge — tableau des bases (§ 1) et « Où trouver quoi » (§ 2)

```markdown
| écriture penchée puis attachée (cursive) : mariage, pâtisserie, cosmétique, enseigne, signature | `attachee` |
```
```markdown
| une écriture attachée : d'abord l'italique aux lettres détachées, validée ; puis les raccords paire par paire | base `attachee` ; `guides/10-joints-et-variantes-contextuelles.md`, « Une écriture attachée » ; `python3 joints.py police.ttf` |
```
Et dans l'introduction : « sept bases complètes » au lieu de « six » ; la liste des polices de la forge gagne Liseron.

### Skill font-forge-drawing-rules — « Ce que chaque outil impose »

```markdown
| plume ronde penchée (italique, écriture attachée) | trait constant, bouts ronds ; pente de dessin appliquée au squelette, mesures le long de la pente ; arches et panses nées haut dans le fût, en biais ; une seule sortie (le même crochet au pied de tous les fûts qui finissent la lettre) ; jambages en crochet miroir ; les lettres se valident détachées avant d'être liées |
```

### Skill font-forge-qa — à la ligne CONTRE-FORME et APPROCHE

« Style à `inclinaison` : ouvertures et approche se mesurent le long de la pente ; une ouverture qui « disparaît »
d'une lettre penchée (aucune mesure) était le signe d'une colonne verticale aveugle. »

### generate-font — liste des bases (où l'outil se choisit)

« écriture penchée puis attachée (italique monoligne à la plume ronde ; les raccords entre lettres viennent ensuite) :
base `attachee` — faire-part, pâtisserie, enseigne peinte, signature, cosmétique. À ne pas confondre avec `calame`
(plume plate) ni `pinceau`. »

### forge/README.md — « Les fichiers »

```markdown
- `attachee.py`, `liseron.json` : la base « écriture attachée » (police Liseron) — temps 1, l'italique aux lettres
  détachées. `liaisons.py` : la vérification des raccords sur la police construite (appelée par `joints.py`).
```

### forge/polices/README.md — tableau alpha-test

```markdown
| Liseron[wght] | attachee | italique monoligne à la plume ronde, lettres détachées (temps 1 de l'écriture attachée) | 300-700 |
```

## 7. CHANGELOG

```markdown
- **Une septième base : l'écriture attachée** (`attachee`, police Liseron), construite en deux temps. Temps 1 : une
  italique monoligne à la plume ronde, penchée de 12° par dessin, aux lettres détachées — a et g à un étage, f à
  jambage, arches nées haut dans le fût, une seule sortie (un crochet court) au pied des fûts qui finissent la lettre.
  LIVRABLE de 300 à 700, sans variante contextuelle. Temps 2 (à venir) : un raccord pour chaque paire de minuscules.
- **Pente de dessin mesurée le long de la pente** : un style à `inclinaison` est espacé (`build.spacing`) et ses
  ouvertures sont mesurées (`check.py`) dans l'espace droit du dessin. Sans effet sur les autres bases.
- **`liaisons.py`** (appelé par `joints.py`) : sur la police construite, chaque paire de minuscules se lie-t-elle sans
  trou ni marche ? Prêt pour les raccords du temps 2.
- **`build.py`** : un composé peut n'avoir pas de code Unicode ; une chasse dessinée garde l'axe des accents de sa
  recette ; `LIEES` et `DEBUT_DE_MOT` (déclarations de recettes) pour une écriture liée.
```

## 8. Les limites

- **Pas encore de liaisons** : c'est voulu (temps 1). Les lettres sont espacées et crénées comme dans toute base.
- **Capitales** : romaines à la même plume, sans boucles ni paraphes ; c'est la première piste d'écart pour une
  police tirée de cette base (des capitales cursives).
- **Gras** : à 700 (fût de 84 u), l'œil du e et le haut du s se resserrent ; c'est un gras d'enseigne. Le dessin cède
  à 112 u (l'œil du e).
- **Petit corps** : hauteur d'x de 450 sur 1 000 et pente de 12° : se lit à 14 px, mais c'est une base de titrage.
- **Les mesures le long de la pente** ne valent que pour la pente de DESSIN (`inclinaison`) ; un style penché par
  l'axe `slnt` garde ses mesures actuelles (son master droit est droit).
- **Les crochets d'une écriture liée** (LIEES : o, m, w, contacts) restent dans `check.py` pour le temps 2 ; ils ne
  servent à rien tant que la base ne déclare pas `LIEES`.
- **Le trait d'union bas de casse** est la seule règle calt de Liseron ; un logiciel qui ignore calt garde le tiret
  à l'axe des chiffres (comme dans toutes les bases).
