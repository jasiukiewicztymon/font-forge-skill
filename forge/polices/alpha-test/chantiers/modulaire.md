# Base « modulaire » — notes du chantier

> Journal du chantier, tel qu'il a été rendu à la fusion (le fichier s'appelait `NOTES-modulaire.md`, à la racine du
> dépôt). Son texte prêt à intégrer est maintenant dans les guides, les skills, `aide.py`, le README de la forge et le
> CHANGELOG (v0.3-alpha). Les principales images de preuve sont gardées dans `images/modulaire/` : `coherence.png`, `difficiles.png`, `epreuve.png`, `graisses-rond.png`, `hauteurs.png`, `titre.png`.

Une nouvelle base pour la forge : des lettres dessinées en cases sur une grille, un module (carré, rond ou carré aux
coins arrondis) par case pleine. La graisse est la taille du module dans sa cellule : en 300 des modules séparés
(pixels ou points), en 700 des modules qui débordent un peu de leur cellule et se touchent (traits pleins). Police de
démonstration : **Trame** (`forge/trame.json`, recettes `forge/trame.py`), construite dans
`forge/polices/alpha-test/Trame[wght].ttf` et `.woff2`.

## 1. Ce qui a été ajouté

### Fichiers nouveaux

| Fichier | Rôle |
|---|---|
| `forge/modulaire.py` | l'outil : la grille (`rangs`), le module et ses coins (`Ctx.module`), le glyphe en cases (`Glyphe`), la topologie d'un dessin en cases (`topologie`), l'approche (`approche`), le crénage en cases entières (`crenage`), les contrôles refaits sur la grille (`controles`, table `REMPLACES`) |
| `forge/trame.py` | les recettes de la base : un dessin en cases par glyphe (150 glyphes avec les composés ; les 145 caractères des autres bases, et `hyphen.bdc`), `VARIANTES` (a g y l I 0 7 t R 4 1, les mêmes noms que les autres bases), `APRES` (trait d'union après une minuscule), `COMPOSITES` repris de `glyphs.py` |
| `forge/trame.json` | le style de Trame, police de démonstration et base de `nouveau.py modulaire` |
| `forge/essai-trame-rond.json` | style d'essai : module rond (des points en maigre, des traits pleins aux bouts ronds en gras) |
| `forge/essai-trame-arrondi.json` | style d'essai : module carré aux coins arrondis |
| `forge/essai-trame-variantes.json` | style d'essai : l'autre forme de chaque lettre à variantes, `"usage": "texte"` (passe CONFUSION) |
| `forge/polices/alpha-test/Trame[wght].ttf`, `.woff2` | la police construite (wght 300–700) |

### Clés de style nouvelles (lues par `modulaire.py`)

| Clé | Ce qu'elle change | Valeur de Trame, plage |
|---|---|---|
| `cellule` | le pas de la grille en unités : le côté d'une case, la hauteur d'un rang | 90 ; 80–110. `xh`, `cap`, `asc`, `dsc` doivent en être des multiples (sinon `GrilleErreur`, en français) |
| `proportion` | largeur d'une case / sa hauteur ; le module suit la case | 1.0 ; 0.75–1.0. Au-dessus de 1 les horizontales deviennent plus fines que les fûts et `%` (que des diagonales) paraît plus maigre : SIGNES le signale |
| `module` | la forme du module : `carre`, `rond`, `arrondi` | `carre` |
| `arrondi` | [au plus maigre, au plus gras] : arrondi des coins de JONCTION, en part du demi-module (0 vif, 1 rond) ; linéaire en graisse | défaut de la forme (`rond` : [1, 0] ; `arrondi` : [0.5, 0]) ; garder 0 au plus gras, sinon les modules ne se soudent pas (MORCEAUX) |
| `arrondi_bouts` | arrondi des coins LIBRES (bout d'un trait, coin d'une ronde), à toutes les graisses | défaut de la forme (`rond` : 1 ; `arrondi` : 0.5) |
| `weights` | {wght : côté du module en unités} (et non plus l'épaisseur d'un fût) | 50, 64, 74, 84, 94 : 0,56 → 1,04 cellule. Le plus gras doit dépasser la cellule (les modules s'y chevauchent de 4 u : pas de liseré au rendu) ; le plus maigre doit rester en dessous |
| `ov` | 0 : une grille n'a pas de dépassement | 0 |
| `cap_ratio` | 1.0 : le même module partout (sinon check.py gonfle ses seuils de 8 % sur les capitales) | 1.0 |
| `kern_strength` | part du blanc en trop retirée par le crénage, arrondie à la case | 0.85 (titrage) |
| `slant_max` | 0 : pas de pente (un module penché n'est plus sur la grille ; `GrilleErreur` sinon) | 0 |

Clés des recettes : `G(nom, code, dessin, bas=0, casse=None, ancre=None, debord=0)` — `bas` le rang de la dernière ligne
du dessin, `ancre` la colonne où se posent les accents, `debord` les colonnes de gauche qui passent sous la lettre
d'avant (le crochet du j : une approche négative, en cases entières ; le crénage l'écarte s'il touche).

### Crochets posés dans les fichiers partagés (rien d'autre n'y change)

| Fichier | Crochet | Effet pour les autres bases |
|---|---|---|
| `build.py`, `spacing()` | 2 lignes en tête : si le module de recettes a une fonction `approche`, elle rend `(chasses, unités)` | aucun : aucune autre recette n'a `approche` (test `test_modulaire_crochets_inertes_pour_les_autres_bases`) |
| `build.py`, `family()` | 2 lignes : si le module de recettes a `crenage`, elle rend le crénage du master à la place de `kerning()` | aucun (même test) |
| `check.py`, `run()` | 3 lignes avant l'affichage : si le module de recettes a `controles`, elle reçoit les alertes et rend la liste complète (elle retire celles des contrôles de `REMPLACES` et ajoute leur version sur la grille) | aucun (même test) |
| `nouveau.py`, `BASES` | une entrée `modulaire` (style `trame.json`, outil, usages, écarts) | la liste des bases a une ligne de plus |
| `tests.py` | 6 tests avant le bloc `if __name__` ; `BASES` n'est pas touché (les tests communs sont rejoués sur `trame.json` dans `test_modulaire_tests_communs`) | aucun |

Pas de crochet dans `pen.py` ni `style.py` : le moteur de traits n'est pas utilisé, les contours viennent des modules.

### Comment la base fournit ses contours

Une recette ne trace pas de traits : `Glyphe` lit le dessin en cases et pose dans chaque case pleine un module centré
(`Ctx.module`), un contour à lui (`g.curves`), sans soudure (`g.lines` est vide, donc `learn_welds` n'apprend rien).
Le contour d'un module a toujours la même structure à toutes les graisses : 4 segments droits pour un module carré ;
4 côtés et 4 coins courbes pour un module arrondi (un côté qui serait de longueur nulle à TOUTES les graisses est
omis, ce qui se décide sur le style et le dessin, jamais sur la graisse). Toutes les cotes sont linéaires dans la
taille du module (le rayon d'un coin de jonction aussi) : FIDÉLITÉ vaut 0,0 u partout. Les modules se chevauchent au
plus gras ; le drapeau `OVERLAP_SIMPLE` posé par `build.py` les fait remplir en « non nul ».

Coins : un coin de module est LIBRE si aucune des trois cases qui le touchent n'est pleine (le coin extérieur d'un
trait), sinon c'est une JONCTION (le flanc d'un trait, ou le coin par où deux modules d'un escalier se touchent). Les
jonctions se ferment au plus gras (les modules se soudent, l'escalier tient), les coins libres gardent leur arrondi :
en `rond`, le point reste un disque et le gras a des traits pleins aux bouts ronds.

Approche : une demi-case de chaque côté de la lettre ; la chasse est un nombre entier de cases et ne change pas avec la
graisse. Toutes les lettres et tous les accents tombent sur la même grille (l'axe des accents est une colonne). Le
blanc entre deux fûts vaut 2 cases − module : il diminue quand la graisse monte (APPROCHE).

Crénage : en cases entières, le même à toutes les graisses. (1) Contact : une case vide au moins entre deux lettres,
sur chaque rang et en biais ; sinon la paire est écartée (î après l, j après g). (2) Blanc optique, pour les paires
que la forge crène (`build.LSET`, `build.RSET`) : le blanc moyen rang par rang, borné à 2 cases, comparé à « n n » ou
« H H », retiré à 85 % et arrondi à la case, sans passer sous le point (1). T o, L T, T a, r . gagnent une case.

### Les contrôles sur la grille (`modulaire.REMPLACES`)

Chaque contrôle qui suppose un TRAIT a sa version sur la grille ; les autres (JEU, STRUCTURE, FIDÉLITÉ, BOUT CACHÉ,
POINTE, GOUTTE, BLANCS, POINT, CONFUSION, SIGNES, CHIFFRES, CONTACT, SERRÉ, ESPACE, APPROCHE, ÉQUILIBRE, DENT,
RÉFÉRENCE) s'appliquent tels quels. `check.py` le dit en deux lignes (« grille : … », « contrôles refaits sur la
grille : … »). Aucun seuil n'est changé pour les autres bases.

| Contrôle | Pourquoi il n'a pas de sens tel quel | Sa version sur la grille |
|---|---|---|
| FORME | en maigre, les modules sont séparés : un o a 12 morceaux | la forme comptée sur le dessin en cases (cases pleines voisines par un côté OU un coin ; blancs voisins par un côté), avec la table FORME de `check.py` ; puis la même forme au plus gras (MORCEAUX) |
| MORCEAUX | le nombre de morceaux change exprès avec la graisse (des points qui deviennent des traits) | en montant en graisse, aucun morceau ne se détache, aucun trou ne se bouche ; au plus gras, la forme de la grille (sinon : « les modules ne se touchent pas assez pour faire des traits pleins ») |
| CONTRE-FORME | en maigre, le jour entre deux modules d'un même trait n'est pas une ouverture (il passe sous 0,22 module juste avant que les modules se touchent) | trous et ouvertures mesurés au plus gras, là où ils sont le plus petits, avec les mêmes seuils (`(0,55 × module)²`, `aperture_min`, table OUVERTURES) |
| ÉPAISSEUR | dans un escalier, deux modules se touchent par un coin : l'épaisseur y est nulle par construction | GRILLE (ci-dessous) |
| FÛT | mesuré entre deux rangs, le fût de p vaudrait 0 | GRILLE : le fût de p et q est fait des mêmes modules que celui de b et d |
| REPÈRE | le bord d'un module est en retrait de son repère de (cellule − module)/2 | le rang du haut et le rang du bas de chaque lettre et chiffre sont des rangs-repères (x, capitales, ascendantes ; ligne, descendantes) |
| FAUX POINT | tout bout de trait est un module, comme le point | rien de plus : un module DÉTACHÉ se lirait comme un point, et FORME le voit |
| **GRILLE** (nouveau) | — | chaque contour est UN module, le même partout (lettres, chiffres, ponctuation, accents, signes), centré dans sa case, un seul par case : la charte d'une police modulaire (règles 42 et 42 bis) |

`check.py --limite` marche sans adaptation (il ne regarde que le plus gras, où les modules se touchent) : module de
116 u au plus (à 118 u, l'œil du ° se bouche).

## 2. La grille de Trame, et pourquoi

| Repère | Rangs | Pourquoi |
|---|---|---|
| hauteur d'x | 5 | le moins qu'il faut pour trois horizontales séparées par deux blancs d'une case (a e s, l'œil du g) ; impair, la barre du e est au milieu |
| capitales | 7 | trois horizontales et deux blancs de deux cases (B E S 3 8) ; la barre du H, du B, du E au milieu exact ; 7/5 = 1,4 : la hauteur d'x à 71 % de la capitale, celle d'une linéale |
| ascendantes | 8 | un rang au-dessus des capitales : b d h k l dépassent les capitales (l ≠ I), et les accents des minuscules (rangs 6 et 7) finissent sur la ligne des ascendantes |
| descendantes | 2 | un crochet : une case de descente, une case de retour (g j y p q) |
| accents | un rang vide, puis deux rangs | aigu, grave, circonflexe se lisent sur deux rangs ; collés à la lettre ils se souderaient en gras. Minuscules : rangs 6-7 ; capitales : rangs 8-9 (900 u avec une cellule de 90) |
| largeur | 5 colonnes le plus souvent | o, n, a, e, H, O… ; c, r, t, k, f, C, L, 0 : 4 (le zéro a une colonne de moins que le O : 0 ≠ O dans un horaire ou un code) ; i, l, ı, I : 1 ; m, w, M, W, % : 7 ; Œ 8, œ 9 |

Avec une cellule de 90 u : x 450, capitales 630, ascendantes 720, descendantes −180 ; les accents des capitales montent à
900, sous l'ascendante de la police (950).

La charte (écrite en tête de `trame.py`) : un seul module partout, signes compris ; les ronds sont un anneau dont on
retire le module de chaque coin (un biseau d'une case), carré du côté d'un fût ; les diagonales sont des escaliers à
45°, une case par rang, toujours — ce qui doit être plus raide se fait droit puis à 45° (v w y V W A X Y 7), jamais de
marches de longueurs différentes ; les courbes ouvertes finissent à plat, au bout du plat de l'anneau (un retour d'une
case fermerait les minuscules) ; un crochet est un biseau puis une case à plat (f t j, l à pied) ; le point du i, du j
et du tréma sont sur le même rang ; les signes des chiffres sont centrés sur le rang du milieu des capitales.

Les lettres difficiles : a (tête à plat, petite panse en bas), e (œil d'une case, barre au milieu), s (épine qui se
tient par les coins), g (anneau du q, crochet = bas de l'anneau ; à deux étages en variante : œil à oreille plate,
lien, boucle fermée), k (bras et jambe à 45° depuis une case contre le fût), x et z (45° purs), M et W sur 7
colonnes (diagonales à 45° jusqu'au milieu, W fait de deux V), @ (un a carré dans un anneau ouvert en bas à droite),
& (deux boucles, la jambe à 45°), % (deux losanges de quatre modules et une oblique à 45° qui passe entre eux sans les
toucher).

## 3. Les preuves

- **Les bases existantes ne bougent pas** : `python3 empreinte.py --ecrire` avant le chantier, `--comparer` après, sur
  sans, arpent, faste, sillage-texte, sillage-titre, roseau, encre et les 19 styles d'essai : IDENTIQUE partout
  (« Aucun point n'a bougé. »). `check.py` sur les sept styles : la même sortie qu'avant, mot pour mot.
- `python3 faire.py trame.json` : LIVRABLE (« OK — aucune alerte », 150 glyphes, 145 caractères, 1199 paires de crénage, wght 300–700, défaut 700).
- `python3 check.py` : « OK — aucune alerte » sur trame.json, les trois styles d'essai de Trame (et `faire.py` :
  LIVRABLE pour les quatre), et sur les sept styles de bases — sortie identique à celle d'avant le chantier, ligne
  « fidélité » comprise. Styles d'essai existants : relancés seulement en partie (essai-arpent-gy, essai-encre-gy,
  essai-encre-texte : OK), la machine étant partagée ; leurs contours, chasses et crénages sont identiques au point
  près (empreinte) et le crochet de check.py ne s'ouvre pas pour eux, leur sortie ne peut donc pas avoir changé.
- `python3 tests.py` : 14/14, dont les six nouveaux (`python3 tests.py modulaire`, une douzaine de secondes). Les
  contrôles de la grille ont été vérifiés sur des défauts fabriqués : un e fermé (FORME), un n décollé de la ligne
  (REPÈRE), deux modules dans une case (GRILLE), des modules plus petits que la cellule au plus gras (MORCEAUX).
- Une police faite depuis la base (`nouveau.py modulaire "…"`, 13 lettres redessinées case par case) : `faire.py`
  compte bien les lettres redessinées (IDENTITÉ), `aide.py recette` montre les dessins en cases, `aide.py glyphes`,
  `aide.py variantes`, `peek.py`, `coherence.py`, `planche_texte.py`, `rythme.py`, `dents.py` marchent tels quels.
  (Fichiers d'essai retirés ensuite.)
- D'autres grilles passent check.py sans alerte : cellule de 100 (x 500, cap 700), proportion 0.8, proportion 0.8 en
  module arrondi, chiffres tabulaires.
- Images, dans `/tmp/claude-0/-home-user-font-forge-skill/59eb9dfa-46fe-57b9-95a5-d7e77e6614f7/scratchpad/bases/modulaire/` :
  `epreuve.png` et `epreuve-petit.png` (faire.py), `titre.png` (en grand, 300 et 700), `mots.png` (approche, crénage,
  j sous la lettre d'avant), `accents.png` et `accents-cap.png`, `peek-lc.png`, `peek-uc.png`, `peek-fig.png`,
  `difficiles.png` (a e s g k x z M W @ & sur leur grille, 300 et 700), `variantes.png`, `zero.png` (0 ≠ O),
  `graisses-carre.png`, `graisses-rond.png`, `graisses-arrondi.png` (une ligne aux cinq graisses, trois modules),
  `rond.png`, `arrondi.png`, `planche-texte.png`, `coherence.png`, `hauteurs.png` ; les sorties de la comparaison dans
  `avant/` et `apres/`.

## 4. Texte prêt pour la documentation

### Skill font-forge, table « Les bases (étape 2) » — une ligne à ajouter

```
| signalétique, écran, jeu, tech, affiche en cases ; lettres sur une grille | `modulaire` |
```

### Guide 03, table « Choisir la base = choisir l'outil » — une ligne à ajouter

```
| signalétique, écrans, jeux, tech, affiches ; une grille visible | `modulaire` | un module (carré, rond ou arrondi) par case pleine ; la graisse est la taille du module : modules séparés en 300, traits pleins en 700 |
```

### Guide 04, une section à ajouter : « Une recette en cases (base modulaire) »

```
## Une recette en cases (base `modulaire`)

Dans la base modulaire, une recette n'est pas un geste : c'est un dessin en cases, une ligne par rang, du haut vers
le bas, « # » plein et « . » vide. Le moteur pose un module dans chaque case pleine.

    G('a', 0x61, """
        .###.
        ....#
        .####
        #...#
        .####""")

`bas` donne le rang de la dernière ligne (0 sur la ligne de base, -2 au fond des descendantes, 6 et 8 pour les
accents), `ancre` la colonne où se posent les accents, `debord` les colonnes de gauche qui passent sous la lettre
d'avant (le crochet du j). Rien n'est à calculer : les cotes sont des cases. Les règles :

- une diagonale est un escalier à 45°, une case par rang ; plus raide, elle se fait droite puis à 45° ;
- une ronde est un anneau dont on retire le module de chaque coin ; une courbe ouverte finit à plat, au bout du plat ;
- deux cases pleines qui se touchent par un coin font UN trait (au plus gras, les modules s'y soudent) ; deux cases
  qu'on veut séparées gardent une case vide entre elles, coins compris ;
- entre deux lettres, une case vide : le crénage l'assure, en cases entières ;
- le haut et le bas d'une lettre sont sur un rang-repère (REPÈRE le vérifie).

Réglages : `python3 aide.py reglages <nom>.json` ; la forme du module (`"module"`, `"arrondi"`, `"arrondi_bouts"`),
la cellule (`"cellule"`, `"proportion"`), la taille du module à chaque graisse (`"weights"`). Les repères (`xh`, `cap`,
`asc`, `dsc`) sont des multiples de la cellule. Changer le nombre de rangs veut dire redessiner l'alphabet.
```

### Guide 06, une ligne sous le tableau des alertes

```
Base `modulaire` : FORME, MORCEAUX, CONTRE-FORME, REPÈRE se mesurent sur la grille (les modules sont séparés en
maigre), ÉPAISSEUR, FÛT et FAUX POINT sont remplacés par GRILLE (chaque contour est un module, le même partout, un par
case). `check.py` le dit en tête de sa sortie ; la raison de chaque remplacement est dans `modulaire.REMPLACES`.
| GRILLE | (base modulaire) un contour n'est pas un module de la graisse, n'est pas centré dans sa case, ou deux modules sont dans la même case | un module posé à la main dans une recette | ne poser des modules que par le dessin en cases |
```

### Guide 07, un paragraphe « Les graisses »

```
Base `modulaire` : "weights" donne le côté du MODULE à chaque graisse, pas l'épaisseur d'un fût. Le plus maigre reste
sous la cellule (des modules séparés), le plus gras la dépasse de quelques unités (les modules se chevauchent : des
traits pleins, sans liseré au rendu). La chasse ne change pas avec la graisse ; le crénage est en cases entières.
```

### `aide.py`, entrées de `REGLAGES`

```python
    'cellule': ("le pas de la grille, en unités : le côté d'une case et la hauteur d'un rang (base modulaire)",
                "80-110 ; xh, cap, asc, dsc en sont des multiples", 'trame'),
    'proportion': ("largeur d'une case / sa hauteur ; le module suit la case (base modulaire)", "0.75-1.0 ; au-dessus de 1, les horizontales s'amincissent", 'trame'),
    'module': ("la forme du module : carre, rond (des points en maigre), arrondi (base modulaire)", "carre, rond ou arrondi", 'trame'),
    'arrondi': ("arrondi des coins de jonction [au plus maigre, au plus gras], en part du demi-module (base modulaire)",
                "0-1 en maigre ; 0 au plus gras, sinon les modules ne se soudent pas", 'trame'),
    'arrondi_bouts': ("arrondi des coins libres (bouts des traits, coins des rondes), à toutes les graisses (base modulaire)", "0 (vif) à 1 (rond)", 'trame'),
```

et, dans l'accueil, une commande : `python3 nouveau.py modulaire "Nom"` n'a besoin de rien de plus. Dans `REGLAGES`, la
ligne de `weights` peut dire : « base modulaire : le côté du module, du plus maigre (sous la cellule) au plus gras
(au-dessus) ».

### Skill font-forge-drawing-rules, table « Ce que chaque outil impose » — une ligne

```
| module sur une grille (modulaire) | un seul module partout, signes, point et accents compris ; les ronds sont un anneau à biseau d'une case ; les diagonales sont des escaliers à 45° (une case par rang), et ce qui est plus raide se fait droit puis à 45° — jamais de marches inégales ; une courbe ouverte finit à plat, au bout du plat de l'anneau ; deux cases qui se touchent par un coin font un trait, deux traits voulus séparés gardent une case vide ; une case vide entre deux lettres ; la graisse est la taille du module, la grille ne bouge pas |
```

### Skill generate-font

Rubrique 7 de la fiche (« L'outil ou l'effet ») : ajouter « modulaire (des cases, une grille visible) » à la liste.
Dans la table « Fiche → style » : `| module carré, rond ou arrondi ; grille | "module", "cellule" (base modulaire) |`.
Une phrase pour le § sur les clichés : « Une grille de modules n'est pas un effet « pixel » : sans demande, pas de
glitch, de néon ni d'écran ; elle se dessine comme une police (escaliers réguliers, ronds lisibles, une charte). »

### README de la forge, une section « Sixième outil : le module sur une grille (`modulaire.py`, `trame.py`) »

Reprendre le § 1 (« Comment la base fournit ses contours », « Les contrôles sur la grille ») et le § 2 de ces notes ;
dans « Les fichiers », deux lignes : `modulaire.py` (l'outil : grille, module, approche et crénage en cases,
contrôles refaits sur la grille) et `trame.py` / `trame.json` (Trame, la base modulaire).

### `forge/polices/README.md`, table alpha-test — une ligne

```
| Trame | `trame.json` | modulaire (un module par case d'une grille) | wght 300–700 | 150 |
```

## 5. CHANGELOG

```
- **Une septième base, `modulaire`** : des lettres dessinées en cases sur une grille (5 rangs de hauteur d'x, 7 de
  capitales, 8 d'ascendantes, 2 de descendantes), un module par case pleine — carré, rond ou carré aux coins arrondis
  (`"module"`). La graisse est la taille du module dans sa cellule : des modules séparés en 300, des traits pleins en
  700. Police de démonstration : Trame (`trame.json`, `trame.py`, `polices/alpha-test/`), LIVRABLE.
- **`modulaire.py`** : la grille, le module (coins libres et coins de jonction), l'approche et le crénage en cases
  entières, et les contrôles qui supposent un trait refaits sur la grille (FORME, MORCEAUX, CONTRE-FORME, REPÈRE ;
  GRILLE remplace ÉPAISSEUR, FÛT et FAUX POINT). Crochets dans `build.py` (`approche`, `crenage`) et `check.py`
  (`controles`) : sans effet pour les autres bases (empreinte identique).
- **Tests** : six tests de la base modulaire (`python3 tests.py modulaire`), dont les tests communs rejoués sur Trame.
```

## 6. Limites

- **Le nombre de rangs est celui des dessins.** La grille se règle (cellule, proportion, forme du module, graisses),
  mais une hauteur d'x de 7 rangs ou des capitales de 9 demandent un autre alphabet : les dessins ne s'étirent pas
  (un escalier étiré n'est plus régulier). REPÈRE le dit si le style et les dessins ne s'accordent pas.
- **Pas de pente.** Un module penché n'est plus sur la grille : `slant_max` doit rester 0.
- **`proportion` au-dessus de 1** donne des horizontales plus fines que les fûts : SIGNES lève une alerte sur `%`.
- **La transition** : entre la graisse où le module atteint la cellule et le plus gras (vers 650 pour Trame), les
  modules sont séparés par un liseré de quelques unités ; c'est le principe de la base (la graisse est la taille du
  module), mais un usage à ces graisses-là montre des traits « rayés » en grand.
- **`proportions.py`** lit mal une lettre aux modules séparés (une ligne de mesure peut passer entre deux rangs) :
  sur la grille, les proportions ne bougent pas avec la graisse par construction ; l'outil montre des écarts
  d'amplitude qui n'en sont pas (V, €, #).
- **Le crénage est en cases entières** : il ne fait que resserrer d'une case (T o, L T) ou écarter d'une case ou deux
  (î après l, j après g) ; « g j » et « y j » restent lâches (le crochet du j ne peut pas passer sous celui du g).
- **`hauteurs.py`** : les deux-points sont aux rangs 0 et 4 (bas et haut des minuscules), plus bas que les chiffres
  dans « 10:30 » ; la hauteur des signes a plusieurs pratiques (skill font-forge-signs) et se décide avec la personne
  pour une police réelle. Pas de `→ ← ≤ ≥ ÷ ± * [ ] _ |` : le jeu est celui des autres bases.
- **Pas de taille optique** ni de vérification en très petit corps : c'est une police d'affichage ; en dessous de
  14 px, la grille se mêle à celle des pixels de l'écran.
- `aide.py reglages` dit « réglage non documenté » pour les clés nouvelles tant que les entrées du § 4 ne sont pas
  ajoutées à `REGLAGES`.
