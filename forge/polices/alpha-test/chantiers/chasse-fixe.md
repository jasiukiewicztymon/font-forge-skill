# Chantier : la chasse fixe (police de code), une option du moteur

> Journal du chantier, tel qu'il a été rendu à la fusion (le fichier s'appelait `NOTES-chasse-fixe.md`, à la racine du
> dépôt). Son texte prêt à intégrer est maintenant dans les guides, les skills, `aide.py`, le README de la forge et le
> CHANGELOG (v0.3-alpha). Les principales images de preuve sont gardées dans `images/chasse-fixe/` : `code-reglette-et-references.png`, `confusions-reglette.png`, `hauteurs-reglette.png`, `reglette-epreuve.png`. Le défaut de `faire.py` signalé à la fin (« out_réglette/ ») a été corrigé à la fusion, comme le conflit
> entre les deux sens de « cellule » (la grille de la base modulaire, la cellule de la chasse fixe).

La chasse fixe (monospace) est une OPTION du style, pas une base : `"chasse_fixe": true` sur un style de la base
`sans`, `course` ou `course-titre` (ou sur une copie de leurs recettes faite par `nouveau.py`) donne une police de code
et de terminal où chaque caractère, espace compris, occupe une cellule de même largeur.

## 1. Ce qui a été ajouté

### Fichiers nouveaux

| Fichier | Rôle |
|---|---|
| `forge/opt_chasse_fixe.py` | tout le code de l'option : lois de largeur, resserrement du squelette, lettres remplies et signes du code (une fonction par base), chasses, drapeaux, contrôle CHASSE, validation du style |
| `forge/essai-sans-chasse-fixe.json` | la base `sans` avec l'option (pente comprise, `slant_mid`) : style d'essai |
| `forge/essai-sillage-texte-chasse-fixe.json` | la base `course` (Sillage Texte) avec l'option : style d'essai (sans `reference_ttf` : la référence est proportionnelle) |
| `forge/reglette.json` | **Réglette**, la police de démonstration : une police de code tirée de `course`, wght 300–700 |
| `forge/polices/alpha-test/Réglette[wght].ttf`, `.woff2` | la police construite (`faire.py` : LIVRABLE) |

### Clés du style

| Clé | Valeur | Effet |
|---|---|---|
| `"chasse_fixe"` | `true` | toutes les chasses valent la cellule ; aucun crénage ; post.isFixedPitch ; formes de code |
| `"cellule"` | nombre, `600` par défaut | largeur de la cellule en unités (sur 1000). Entre 0,45 et 1,2 fois la capitale (`faire.py` le vérifie) |

Avec l'option, deux variantes ont un autre défaut (une variante choisie dans le style l'emporte) : `"0": "pointe"` (zéro
pointé) et `"4": "ouvert"` (resserré, le triangle d'un 4 fermé se bouche en gras).

### Crochets posés dans les fichiers partagés (tous gardés par `P.get('chasse_fixe')`)

| Fichier | Où | Lignes | Ce qu'il fait |
|---|---|---|---|
| `build.py` | `raw_master` | 2 | le master passe par `opt_chasse_fixe.master` (resserrement, lettres remplies, signes du code) |
| `build.py` | fin de `spacing` | 2 | `opt_chasse_fixe.chasses` : toutes les chasses à la cellule |
| `build.py` | `family` | 2 | crénage vide |
| `build.py` | `apres` | 1 | pas de `hyphen.bdc` : en code, « x-1 » est une soustraction, le trait d'union reste au niveau du moins |
| `build.py` | `main`, après fontmake | 2 | `opt_chasse_fixe.drapeaux` : post.isFixedPitch = 1, panose bProportion = 9, xAvgCharWidth, advanceWidthMax |
| `check.py` | contrôle SIGNES | 3 | seuil 0,70 au lieu de 0,80 en chasse fixe (voir § 3) |
| `check.py` | avant APPROCHE | 3 | nouveau contrôle CHASSE (`opt_chasse_fixe.controle`) |
| `faire.py` | `valider` | 2 | `opt_chasse_fixe.valider` : base possible, cellule plausible, `"cellule"` sans `"chasse_fixe"` |
| `faire.py` | `variantes_du_style` | 2 | la ligne « variantes de lettres » dit ce que l'option impose (0 pointé, 4 ouvert, lettres redessinées) |
| `tests.py` | avant `if __name__` | 1 test | `test_chasse_fixe` |

Rien d'autre n'a été touché : ni les recettes des bases (`glyphs.py`, `course.py`, `serif.py`…), ni `pen.py`, ni les
guides, ni les skills, ni README.md, ni CHANGELOG.md.

## 2. Comment l'option dessine

1. **Resserrer sur le squelette.** Une lettre trop large pour sa cellule est resserrée AVANT la plume, comme la pente :
   le moteur multiplie l'abscisse de chaque point du squelette par un facteur propre à la lettre (`C.tf`), puis la plume
   pose le trait. Les traits gardent leur épaisseur ; seuls les blancs cèdent. Une homothétie de l'image finie, elle,
   amincirait les fûts et garderait les horizontales : c'est le défaut des faux monospaces.
2. **Une loi de largeur douce** (`cible`) : sous un seuil de confort (0,70 cellule en bas de casse, 0,66 en capitale,
   un peu plus en gras) la lettre ne bouge pas ; au-delà, une lettre ordinaire garde un quart de son excédent (capitale
   0,2, chiffre 0,35), une lettre LARGE (m w M W @ & % # œ Œ —) la moitié ; rien ne dépasse 0,80–0,84 cellule (lettre
   ordinaire) ou 0,86–0,89 (lettre large). Les seuils grandissent un peu avec la graisse, comme dans JetBrains Mono et
   DejaVu Sans Mono (mesurés : n 0,70 → 0,75 de la cellule, m 0,80 → 0,84, H 0,69 → 0,74).
3. **Facteur exact à chaque master, linéaire entre deux masters** (`facteurs`) : une position resserrée vaut facteur ×
   (fonction linéaire du trait), presque droite entre deux masters. Une loi recalculée à chaque graisse faisait des
   coudes (FIDÉLITÉ à 7 u sur W en penché) ; une seule droite du maigre au gras resserrait trop le milieu (le coin de
   l'œil du e tombait à 6 u à 250).
4. **Compenser le trait des lettres larges** (`ALLEGEES`) : m w M W @ sont tracés à 0,92 du fût en maigre, 0,80 en gras ;
   œ Œ à 0,70 en gras. Mesuré dans les polices de code de référence, en gras : m 0,80 à 0,88 du fût de n, # 0,70,
   % 0,72, @ 0,85 (JetBrains Mono), % 0,63, @ 0,70 (DejaVu Sans Mono). Le m garde au plus gras deux contre-formes de
   plus d'un demi-fût (le test le vérifie).
5. **Remplir les lettres étroites** (`_dessins_sans`, `_dessins_course`) : i et ı (empattement de tête à gauche, barre
   de pied), j (empattement, fût à droite du milieu, crochet élargi), l (empattement, queue vers la droite), f et t
   (barre longue des deux côtés, crochet ou pied élargi), r (épaule de la base, bras qui remplit la droite), I (deux
   barres), J (bras de tête, crochet élargi), 1 (drapeau et pied). Chaque base les écrit avec ses outils : barres
   coupées d'aplomb et points ronds pour `sans` ; bras à coupe de vitesse, crochets à plat et points en
   parallélogramme pour `course`. Ces lettres sont dessinées à leur place dans la cellule (`cf_cellule`).
6. **Redessiner ce qui ne tient pas resserré** : A (deux jambes sur toute la largeur d'une lettre large, barre plus
   basse : avec sa barre à 0,28 capitale le triangle se fermait en gras), % (deux zéros ovales dans les coins opposés,
   une barre raide entre eux, trait 0,92 → 0,72), # (fûts redressés, barres de toute la largeur), la jambe du R de
   `sans` (elle mordait sur le fût en gras, la soudure était refusée).
7. **Ajouter les signes du code** : `| [ ] { } < > \ _ ~ ^ * $`. `( [ { |` ont la même étendue (lue sur la parenthèse
   de la base) ; `< > ~ *` sont centrés sur l'axe des signes ; `^` a sa pointe sur la capitale ; `_` est sous la ligne ;
   `$` est le S de la police avec deux tiges qui sortent du haut et du bas ; `*` a cinq branches (six se fondaient en
   gras).
8. **Placer dans la cellule** (`chasses`) : une lettre resserrée ou ordinaire est placée selon l'équilibre de ses
   approches optiques (un r, un L penchent vers leur côté ouvert), jamais à moins d'une marge du bord (0,06 cellule en
   maigre, 0,045 en gras) ; l'axe des accents d'une lettre resserrée est resserré avec elle (sinon Ô, Ö débordaient).
9. **Deux pièges des recettes `course`, corrigés sans y toucher** (`_tracer`) : `zig_solve` rend des largeurs de plat
   en espace final que `stems_zig` repose comme des cotes de l'espace droit (fûts du M et du N plus d'aplomb : alerte
   BLANCS) ; `path` calcule la longueur d'un bras dans l'espace droit et la pose dans l'espace final (bras de œ trop
   long, contact avec la voisine). Le module rapporte ces cotes dans le bon espace pour les lettres resserrées.

## 3. Les contrôles

- **Nouveau : CHASSE** (option seulement) — toutes les chasses valent la cellule, aucune paire n'est crénée, aucune
  encre ne sort de sa cellule (masters droits). Le test fabrique les trois défauts et vérifie que CHASSE les voit.
- **SIGNES** : en chasse fixe, `& @ % #` doivent avoir 0,70 du fût de H au lieu de 0,80. La règle « un signe a le
  trait des lettres ; en gras c'est sa largeur qui s'adapte » ne peut pas tenir quand la largeur est fixe : le signe
  s'allège, comme dans les polices de code de référence (mesures au § 2.4).
- **Les contrôles d'espacement gardent tous leur sens** et n'ont pas été changés : CONTACT (deux cellules voisines ne
  doivent pas se toucher : c'est ce qui fixe la marge), SERRÉ (deux flancs à moins d'un tiers de fût font tache, en
  chasse fixe aussi), ESPACE (l'espace vaut une cellule : largement au-dessus du seuil), APPROCHE (le blanc entre deux
  n diminue avec la graisse, puisque l'encre du n grandit dans une cellule fixe). CHIFFRES est vrai d'office.
- **RÉFÉRENCE** : une police à chasse fixe n'a plus la structure de sa référence proportionnelle (i à barre, l à queue)
  — les styles d'essai et Réglette n'ont pas de `reference_ttf`.
- **IDENTITÉ** (`faire.py`) : l'option est un réglage ; la base est tracée avec la même option, ses lettres de code ne
  comptent donc pas parmi les 12 lettres redessinées. Réglette n'a pas de `base_de` (comme les styles d'essai) : elle
  montre l'option, elle ne prétend pas être une police à part entière.

## 4. Preuves

(Détail et images : `/tmp/claude-0/-home-user-font-forge-skill/59eb9dfa-46fe-57b9-95a5-d7e77e6614f7/scratchpad/bases/chasse-fixe/`.)

- **Sans l'option, rien ne bouge.** `empreinte.py --comparer` sur les sept styles de la forge (sans, arpent, faste,
  sillage-texte, sillage-titre, roseau, encre) : IDENTIQUE partout, « Aucun point n'a bougé ». Et trois bases
  construites avant et après (sans, sillage-texte, faste), comparées glyphe par glyphe avec fontTools (contours du
  master par défaut, gvar, hmtx, tables GPOS, GSUB, HVAR, fvar, STAT, post.isFixedPitch) : 150/150 identiques.
- **Avec l'option** : `python3 faire.py reglette.json` → LIVRABLE (« OK — aucune alerte », 0 paire de crénage).
  Dans le fichier construit : 163 glyphes, chasse 600 pour tous, au master et aux instances wght 300 à 700 de 50 en 50 ;
  post.isFixedPitch = 1, panose bProportion = 9, xAvgCharWidth = hhea.advanceWidthMax = 600, pas de feature kern.
- `check.py essai-sans-chasse-fixe.json` (15 masters, pente) et `check.py essai-sillage-texte-chasse-fixe.json` :
  « OK — aucune alerte ». L'essai `sans` construit (axe de pente) : chasse 600 partout, instances penchées à −12°
  comprises. `check.py` sur les sept styles de la forge : « OK — aucune alerte », comme avant.
- `python3 tests.py` : tous les tests passent, dont `test_chasse_fixe` (il a d'ailleurs trouvé un vrai défaut en
  route : le crochet du J de `sans` sortait de 2 u de sa cellule en gras).
- Nouveau style à la main : `nouveau.py course "…"` puis `"chasse_fixe": true` — la copie des recettes passe par
  l'option (`base_de`), chasses 600 et signes du code compris.

Images (regardées en grand) :

| Image | Ce qu'elle montre |
|---|---|
| `code-reglette-et-references.png` | une ligne de code et la ligne des confusions, Réglette 300 / 400 / 700 contre JetBrains Mono Regular et Bold et DejaVu Sans Mono, grille des cellules |
| `confusions-reglette.png` | 0 O, l 1 I \|, rn m, ; : , ., ` ' ", - – — en très grand, à 300 et 700 |
| `hauteurs-reglette.png` | `hauteurs.py` : les signes dans leurs contextes, repères tracés |
| `reglette-epreuve.png`, `reglette-epreuve-petit.png` | les épreuves de `faire.py` |
| `sans-chasse-fixe-code.png` | la base `sans` avec l'option, depuis les recettes, fût 24 / 72 / 120, grille des cellules |
| `sans-chasse-fixe-construite.png` | l'essai `sans` construit, droit et penché |

## 5. Texte prêt pour les guides, l'aide et les skills

### `forge/guides/03-reglages-et-signatures.md`, § 3, après le point 4 (variantes)

> 4 bis. **La chasse fixe** (police de code, de terminal, de tableaux) : `"chasse_fixe": true` et `"cellule": 600`
> (largeur de la cellule en unités). Toutes les lettres, chiffres, signes et l'espace prennent la même chasse ; les
> lettres larges se resserrent sur leur squelette (les traits gardent leur épaisseur), m w M W @ œ Œ s'allègent, les
> lettres étroites prennent la forme du code (i à barre de pied, l à queue, 1 à pied, I à deux barres…), le zéro est
> pointé, et la police reçoit les signes du code `| [ ] { } < > \ _ ~ ^ * $`. Bases : `sans`, `course`, `course-titre`.
> C'est un réglage : il ne compte pas parmi les lettres redessinées. Guide 07, « La chasse fixe ».

### `forge/guides/07-graisses-et-approche.md`, nouvelle section en fin de guide

> ## La chasse fixe (police de code)
>
> `"chasse_fixe": true` remplace l'approche et le crénage par une seule règle : chaque glyphe occupe une cellule de
> `"cellule"` unités (600 par défaut, pour une capitale de 690 à 730). Rien à régler dans `sb_stem` ni `kern_*` : la
> place d'une lettre dans sa cellule suit l'équilibre de ses approches optiques, avec une marge minimale de chaque côté
> (0,06 cellule en maigre, 0,045 en gras). `kern_floor` garde son rôle : CONTACT vérifie que deux cellules voisines ne
> se touchent pas.
>
> - **Cellule** : 600 est l'usage (JetBrains Mono, Liberation Mono, DejaVu Sans Mono ≈ 602). Plus étroite (550), les
>   lettres se resserrent davantage et le gras se bouche plus tôt ; plus large (650-700), elles gardent leur dessin.
>   Mesure la graisse maximale avec `check.py --limite` : le resserrement la fait baisser.
> - **La pente** se garde (`sans`, `course-titre`) ; avec des traits épais, ajoute `"slant_mid": true`.
> - **Les signes de la police de code** suivent les choix du skill font-forge-signs pour le code : trait d'union au
>   niveau du moins (4.2 d), `*` centré comme un opérateur (4.7 b), `~` sur l'axe et `^` en haut (4.9 b).
> - **Contrôle CHASSE** : même chasse partout, aucune paire crénée, aucune encre hors de sa cellule.
> - Ce qui ne marche pas encore : les bases `serif`, `pinceau` et `calame` (le style le dit dès `faire.py`).

### `forge/guides/06-controles.md`, tableau des alertes

> | CHASSE | (`"chasse_fixe": true`) une chasse n'est pas celle de la cellule, une paire est crénée, ou l'encre d'un glyphe sort de sa cellule | une retouche (`g.width`, `sb_adj`) ou un glyphe ajouté trop large | redessiner le glyphe dans la cellule ; un signe ajouté se pose dans la cellule (`g.cf_cellule = True`, coordonnées de 0 à la cellule) |
>
> Et dans la ligne SIGNES, ajouter : « en chasse fixe, le seuil est 0,70 : un signe ne peut plus s'élargir, il
> s'allège (polices de code de référence : % 0,63 à 0,72, # 0,70) ».

### `forge/guides/04-modifier-une-recette.md`, après « Variantes de lettres »

> **En chasse fixe**, les lettres i ı j l f r t I J 1 A % # sont dessinées par l'option elle-même
> (`opt_chasse_fixe.py`), à leur place dans la cellule ; leurs variantes (`l`, `I`, `t`, `1`) ne s'y appliquent pas.
> Pour leur donner la main de ta police, recopie leur fonction (`_dessins_course` ou `_dessins_sans`) dans tes recettes
> et appelle-la à la fin de `build_glyphs` quand `C.P.get('chasse_fixe')` : un glyphe recréé avec `G(nom, …)` remplace
> celui de l'option. Une lettre dessinée trop large pour la cellule est resserrée toute seule, sur son squelette.

### `forge/aide.py`, dictionnaire `REGLAGES`

```python
    'chasse_fixe': ("police à chasse fixe (code, terminal, tableaux) : toutes les chasses égales, aucun crénage, formes "
                    "de code pour les lettres étroites, signes | [ ] { } < > \\ _ ~ ^ * $", "true ou absent ; bases sans, course, course-titre", '*'),
    'cellule': ("largeur de la cellule d'une police à chasse fixe, en unités", "600 (l'usage) ; 550-700 ; seulement avec chasse_fixe", '*'),
```

(`aide.py reglages` ne lit les clés que dans le fichier des recettes : ces deux clés y apparaissent aujourd'hui comme
« réglage non documenté » tant que ces lignes ne sont pas ajoutées.)

### Skill font-forge (`skills/font-forge/SKILL.md`)

Dans le tableau des bases du § 1, une ligne :

> | police de code, terminal, tableaux de chiffres | `sans` ou `course`, avec `"chasse_fixe": true` (guide 07) |

Dans le tableau « Où trouver quoi » du § 2 :

> | une police de code ou de terminal (chasse fixe, `"chasse_fixe": true`, `"cellule"`) | `guides/07-graisses-et-approche.md`, « La chasse fixe » ; `opt_chasse_fixe.py` |

### Skill font-forge-signs (`skills/font-forge-signs/SKILL.md`)

Après le § 4.9, un paragraphe :

> ### 4.10 Une police de code (`"chasse_fixe": true`)
>
> L'option choisit d'elle-même les pratiques du code, et le dit : trait d'union au niveau du moins, sans forme basse
> après une minuscule (4.2 d — « x-1 » est une soustraction) ; astérisque centré sur l'axe, comme un opérateur
> (4.7 b) ; `~` sur l'axe et `^` en haut, sa pointe sur la capitale (4.9 b) ; `< >` sur l'axe des signes ; `| [ {` à
> l'étendue des parenthèses ; `_` sous la ligne. Une police de code se lit avec ces signes-là : on ne pose la question
> que si la personne veut une autre pratique (un astérisque d'appel de note pour une police de terminal qui sert
> aussi au texte).

### Skill font-forge-qa (`skills/font-forge-qa/SKILL.md`)

Une ligne du tableau du § 2 :

> | CHASSE | (police à chasse fixe) une chasse n'est pas la cellule, une paire est crénée, une encre sort de sa cellule | un glyphe ajouté ou retouché sans passer par la cellule | le poser dans la cellule ; ne jamais créner une police à chasse fixe |

Et dans la revue à l'œil (§ 3) :

> - **Une police de code** : compose un vrai bout de code (`if (x != 0) { return l1 + I0; }  // rn m`) aux graisses
>   extrêmes, la grille des cellules visible : 0 O, l I 1 |, rn m, ; : , . et ` ' " doivent rester distincts, et aucune
>   lettre ne doit laisser un trou dans la ligne (j, J, r).

## 6. Lignes de CHANGELOG

> - **La chasse fixe, une option du moteur** (`"chasse_fixe": true`, `"cellule": 600`) : une police de code et de
>   terminal à partir des bases `sans`, `course` et `course-titre`. Les lettres larges se resserrent sur leur
>   squelette (les traits gardent leur épaisseur), m w M W @ œ Œ s'allègent comme dans les polices de code de
>   référence, i j l f r t I J 1 prennent les formes du code, A % # sont redessinés pour la cellule, le zéro est pointé ;
>   les signes du code `| [ ] { } < > \ _ ~ ^ * $` s'ajoutent ; aucun crénage ; la police se déclare à chasse fixe
>   (post.isFixedPitch). Tout le code est dans `opt_chasse_fixe.py` ; sans la clé, aucun point ne bouge (empreinte des
>   sept styles, et comparaison fontTools de trois bases construites).
> - **Contrôle CHASSE** (même chasse partout, aucun crénage, l'encre dans sa cellule) ; en chasse fixe, le seuil de
>   SIGNES passe à 0,70 du fût de H. Test `test_chasse_fixe`.
> - **Réglette** : `forge/polices/alpha-test/Réglette[wght].ttf`, une police de code tirée de `course` (wght 300–700),
>   LIVRABLE, pour montrer l'option. Styles d'essai : `essai-sans-chasse-fixe.json`, `essai-sillage-texte-chasse-fixe.json`.

## 7. Limites

- **Bases** : `sans`, `course`, `course-titre` et leurs copies. Pas `serif` : ses panses sont deux ovales calculés dans
  l'espace droit (`oval=True`), un resserrement du squelette amincirait leurs pleins ; et une police de code à fort
  contraste demanderait un autre dessin (empattements de machine à écrire, contraste faible) plutôt qu'une option. Pas
  `pinceau` ni `calame` (leurs lettres étroites n'ont pas de forme de code écrite). `faire.py` le dit.
- **Formes imposées** : en chasse fixe, i j l f r t I J 1 A % # sont ceux de l'option ; les variantes `l`, `I`, `t`, `1`
  du style ne s'y appliquent pas (`faire.py` l'affiche). Le y à queue courbe n'est pas resserré (sa recette défait la
  pente à la main : un resserrement s'y appliquerait deux fois) ; il tient dans la cellule tel quel.
- **Gras** : en gras, œ Œ sont très allégés (0,70 du fût) et encore serrés ; W et w sont les lettres les plus noires.
  Au plus gras de `sans` (fût 120), les zéros de `%` n'ont qu'un œil étroit.
- **Les points** (. , : ; ! ? et le point du i) restent ceux de la base : au plus maigre de `sans` (fût 24), ils sont
  petits pour une police de code, où l'on grossit d'habitude le point aux graisses maigres. Distincts, mais à revoir
  pour un usage en terminal à petite taille et graisse maigre.
- **Pas de ligatures de code** (`->`, `!=`, `<=`), pas de forme `case`, pas de deux-points relevé entre chiffres.
- **Réglette** n'a pas de signatures à elle : c'est la base `course` avec l'option (et une hauteur d'x de 520) ; elle
  n'a pas de `base_de`, donc pas de mesure IDENTITÉ. Pour une vraie police de code, partir de `nouveau.py course
  "Nom"`, ajouter l'option, puis dessiner les signatures comme pour toute police.
- **Coût** : un master en chasse fixe trace les recettes trois fois (le dessin, deux niveaux d'allègement) et une fois
  par graisse pour mesurer les largeurs naturelles (mis en cache) : `check.py` prend environ deux fois plus de temps.
- `faire.py` (déjà avant ce chantier) annonce `out_réglette/` au lieu de `out_reglette/` dans sa dernière ligne quand
  le nom de famille a un accent : la variable `nom` y est réutilisée pour le nom de famille.
