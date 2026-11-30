# Chantier « terminaisons » : les bouts ronds et les empattements égyptiens, options du moteur

> Journal du chantier, tel qu'il a été rendu à la fusion (le fichier s'appelait `NOTES-terminaisons.md`, à la racine
> du dépôt). Son texte prêt à intégrer est maintenant dans les guides, les skills, `aide.py`, le README de la forge et
> le CHANGELOG (v0.3-alpha). Les principales images de preuve sont gardées dans `images/terminaisons/` : `bouts-avant-apres.png`, `empattements-avant-apres.png`, `galet-coherence.png`, `galet-famille.png`, `madrier-coherence.png`, `madrier-famille.png`. Les règles proposées sous les numéros 43 et 44 sont devenues les règles 44 et 45 (la 43 est celle du trait
> incisé).

Deux traitements refaits jusqu'ici à la main, police par police (la pointe ronde de Calque, les dalles d'Enclume),
deviennent deux CLÉS DE STYLE, valables sur les bases à plume ronde : `sans`, `course` et `course-titre`.

```json
"bouts": "ronds"                 // défaut : "plats"
"empattements": "egyptiens"      // défaut : "aucun"
```

Sans ces clés, rien ne bouge : les sept styles de la forge et les 21 styles d'essai ont la même empreinte avant et
après (`empreinte.py --comparer` : « Aucun point n'a bougé »), et les polices construites avant / après ont les mêmes
contours, glyphe par glyphe (§ 5).

---

## 1. Ce qui a été ajouté

| Fichier | Quoi |
|---|---|
| `forge/opt_terminaisons.py` (nouveau) | les deux options : noter les traits pendant la recette, décider de chaque bout, redessiner les bouts ronds, poser les empattements |
| `forge/build.py` | crochet de 2 lignes dans `raw_master` (+ 1 ligne d'import) : `preparer(C)` avant la recette, `finir(C, glyphes)` après |
| `forge/check.py` | 4 lignes changées, 3 crochets (ci-dessous) ; ils lisent des attributs que seule l'option pose (`g.corps_x`, `g.bouts_libres`) ou la clé `empattements` |
| `forge/tests.py` | 4 tests : `test_terminaisons_sans_option_rien_ne_bouge`, `test_terminaisons_option_inconnue`, `test_bouts_ronds`, `test_empattements_egyptiens` |
| `forge/nouveau.py` | deux bases de plus : `sans-ronde` (style `galet.json`) et `mecane` (style `madrier.json`) |
| `forge/galet.json`, `forge/madrier.json` | les deux polices de démonstration : la base sans avec chaque option |
| `forge/polices/alpha-test/Galet[slnt,wght].ttf/.woff2`, `Madrier[slnt,wght].ttf/.woff2` | les deux polices construites |

Rien n'est touché dans `pen.py`, `glyphs.py`, `course.py`, `style.py`, ni dans les recettes des bases : les options
s'ajoutent au moteur sans réécrire une recette.

### Les clés de style

| Clé | Valeurs | Ce qu'elle fait |
|---|---|---|
| `bouts` | `"plats"` (défaut), `"ronds"` | `ronds` : la pointe ronde d'un stylo technique. Le squelette est le chemin du centre d'une pointe de diamètre w. Tout bout libre finit en demi-cercle de rayon w/2 ; un bout posé sur un repère le TOUCHE ; deux traits qui finissent au même centre font un angle extérieur rond et un angle intérieur vif ; une pointe (A V W M v w, chevrons, circonflexe) est la pointe qui tourne et dépasse comme une ronde ; le point est l'empreinte de la pointe (un disque de diamètre w) ; la virgule, l'apostrophe et les guillemets sont un arc de cercle de la même pointe, qui part de l'empreinte et tourne de 74°. |
| `empattements` | `"aucun"` (défaut), `"egyptiens"` | mécane : chaque fût ou diagonale d'une LETTRE ou d'un CHIFFRE qui finit libre sur un repère (ligne de base, hauteur d'x, capitales, ascendantes, descendantes) y pose un empattement rectangulaire. Des deux côtés là où il y a la place ; en bas de casse, la tête d'un fût n'a qu'une attaque, à gauche. Aucun empattement sur une pointe (deux traits qui finissent au même endroit : bas du V, haut du A, du 1, du 4, haut du M, coins du N), sur une ronde, sur les signes ni sur la ponctuation. |
| `empattements_epaisseur` | 0,85 (défaut), 0,7 à 1,0 | épaisseur de l'empattement, en part du fût |
| `empattements_debord` | `[maigre, gras]` en unités ; défaut `[0,11 x, 0,08 x]`, mais jamais moins de 0,36 fût au plus gras | débord vers l'extérieur, au plus maigre et au plus gras du style, linéaire entre les deux (il raccourcit en gras, sinon deux empattements voisins écartent les lettres). Vers une contre-forme : 0,7 de ce débord. Capitales et chiffres : × `cap_ratio`. Sous 0,3 fût au plus gras, l'approche lit le côté du fût comme un flanc plein et fait un bond (alerte APPROCHE). |
| `empattements_conge` | 0 (défaut) ; 0,4 à 0,6 = congé léger | un congé entre le trait et l'empattement, en part de ce qui reste de l'empattement sur sa face : il n'en sort jamais. Seulement dans un angle droit ou obtus (≥ 80°) : dans l'angle aigu d'une diagonale (dedans du A, du K, du Y), il n'a pas la place (essayé : dents en penché, trous de 0 u²). |

Une valeur inconnue arrête tout, avec les valeurs possibles (`"bouts": "rond"` → « Valeurs possibles : "plats",
"ronds" »). Sur une base qui dessine avec un autre outil (serif, pinceau, calame), les clés arrêtent tout aussi, en le
disant. Les deux options se combinent (des empattements tracés à la pointe ronde : leurs bouts sont arrondis).

### Comment c'est fait (et pourquoi ainsi)

- **Rien n'est réécrit dans les recettes.** `preparer` équipe chaque glyphe, au moment où la recette le crée, de gestes
  qui tracent EXACTEMENT comme la base (`seg`, `stroke`, `dot`, `poly`, `diag`, `zig`, et `spot`, `taper` de course)
  et qui notent ce qu'ils font : le squelette, la coupe de chaque bout, les bouts cachés, les coins d'ancrage d'une
  diagonale, les pointes partagées d'un zig. Les recettes lisent donc la même géométrie qu'avant (un `TL(st)`, un
  `dl.xat(y)`) ; une copie de recettes faite par `nouveau.py` est équipée de la même façon.
- **Après la recette, `finir` décide de chaque bout**, une fois par style, sur le master droit le plus gras (les
  longueurs disponibles sont lues aussi au plus maigre) ; les décisions s'appliquent à tous les masters : même
  structure de points partout. Un bout caché reste coupé ; un bout qui s'appuie contre un autre trait (de l'encre à
  2 u au-delà de sa coupe) reste coupé ; les autres sont libres.
- **Un bout rond garde l'étendue de la base.** Sur un repère (ou contre une ligne), le centre recule jusqu'à ce que le
  demi-cercle touche la coupe ; au bout d'une courbe libre, la courbe est raccourcie de w/2 (son demi-cercle prend la
  place) : la lettre garde ses proportions et ses ouvertures (premier essai, demi-cercle ajouté au bout : la bouche du e
  et l'ouverture du 2 se fermaient en gras). Si le segment droit est trop court pour reculer à toutes les graisses, le
  recul est réduit d'une même part partout (le dessin reste linéaire en w), ou, s'il est toujours trop court, le recul
  continue dans la courbe qui suit (le départ du e, sous sa barre).
- **Le coin du stylo** : un bout coupé (caché ou appuyé) dont l'axe passe par le centre d'un bout devenu rond y est
  prolongé. Sans cela, la panse du B, la barre du E, du G, du e et le bas du 2 dépassaient en coin du demi-cercle du
  fût (alerte BOUT CACHÉ, 70 cas sur B et D).
- **Une diagonale ancrée par un coin** (`diag(.., 'l', ..)`, zig) finit au centre qui touche le repère et le coin
  donné : deux traits ancrés au même coin (le M de la base sans, le N, le 1, le 7, le z) finissent au MÊME centre.
- **Un fût coupé en biais** (le haut du t et du 1 de course) : le bout rond touche le repère du coin le plus haut, pas
  la ligne du biseau (sinon REPÈRE : le haut du t descendait de 14 à 21 u).
- **Les empattements** sont décidés de la même façon : candidats = bouts libres de fûts et de diagonales, coupés à
  l'horizontale sur un repère, dans une lettre ou un chiffre ; un côté n'a d'empattement que si la place est libre
  (aucune encre d'un autre trait dans le débord le plus long, plus un tiers de fût de blanc) ; deux empattements qui se
  font face dans la même lettre gardent un demi-fût de blanc, sinon leurs côtés sautent. Ils sont notés comme
  ornements (`g.orn`) : `analyse.py` compare la structure à la référence sans eux, comme pour les empattements de la
  base serif.

### Les crochets dans les fichiers partagés

| Fichier | Lignes | Pourquoi |
|---|---|---|
| `build.py` | `import opt_terminaisons as _T` ; dans `raw_master` : `_T.preparer(C)` et `return C, _T.finir(C, R.build_glyphs(C))` | le seul passage commun de toutes les commandes (check, faire, peek, coherence, empreinte, tests) entre une recette et ses contours |
| `check.py`, BLANCS (M) | `f0, f1 = (0.30, 0.70)` aussi quand le style a des empattements | la jambe du M se mesurait à 0,12 capitale, dans l'empattement du pied (0,85 fût de haut) : « la jambe gauche change d'inclinaison » (+0° à +5°) alors que la jambe ne bouge pas. Même exception que la plume plate. |
| `check.py`, ouvertures (`run` et `cede`) | `x0_, x1_ = getattr(g, 'corps_x', (min(xs_), max(xs_)))` | les colonnes de mesure des ouvertures se placent en parts de la largeur de la lettre ; un empattement au pied (a, 5) ou un coin arrondi (2) déplaçait la colonne de 6 à 10 u et elle frôlait une contre-forme (ouverture de 4 u lue dans un 2 grand ouvert). `corps_x` est l'étendue de la lettre telle que la base la trace ; sans option, l'attribut n'existe pas et rien ne change. |
| `check.py`, ÉQUILIBRE | les points à moins d'un rayon d'un bout libre arrondi (`g.bouts_libres`) ne comptent pas | le 6 et le 9 de course finissent par un bras à plat : dans la base, son bout coupé ne compte qu'un coin parmi les points du bas ; arrondi, il en compte quatre et la mesure lisait « sommet à +69 u du point bas ». L'équilibre se lit sur la panse, pas sur le bout du bras. Sans option : aucun attribut, rien ne change. |

## 2. Les polices de démonstration

| Police | Style | Base | Option | Axes |
|---|---|---|---|---|
| Galet | `galet.json` | sans | `"bouts": "ronds"` | wght 100–700, slnt −12–0 |
| Madrier | `madrier.json` | sans | `"empattements": "egyptiens"` | wght 100–700, slnt −12–0 |

Ce sont des polices d'essai de l'option (la base sans + une clé), comme Arpent l'est de la base sans : elles servent de
base à `nouveau.py` (`sans-ronde`, `mecane`). Une police faite sur ces bases reste mesurée par IDENTITÉ contre la base
AVEC l'option : l'option est un réglage, il faut toujours 12 lettres redessinées.

RÉSULTATS : voir § 5.

## 3. Textes prêts à intégrer

### Guide 03 (« Régler le style »), après le point 4 « Les variantes de lettres »

> 5. **Les options du moteur** : `"bouts": "ronds"` (la pointe ronde : tout bout libre en demi-cercle, le point est
>    l'empreinte de la pointe, les pointes tournent) et `"empattements": "egyptiens"` (une mécane : un empattement
>    rectangulaire sur chaque fût et diagonale qui finit libre sur un repère), sur les bases `sans`, `course`,
>    `course-titre`. Elles changent l'OUTIL, pas les squelettes : toute la famille d'un coup, signes et ponctuation
>    compris. Ce sont des réglages : elles ne comptent pas parmi les 12 lettres redessinées. Les bases `sans-ronde`
>    (Galet) et `mecane` (Madrier) de `nouveau.py` les ont déjà.

(Renuméroter « L'approche » en 6.) Et dans le tableau du § 1 :

> | linéale arrondie, douce, signalétique, enfance | `sans-ronde` | la pointe ronde : bouts en demi-cercle, angles extérieurs ronds |
> | égyptienne, mécane, presse, affiche, western | `mecane` | empattements rectangulaires épais, sans congé |

### Guide 04 (« Lire et modifier une recette »), nouvelle section avant « Ajouter un signe qui manque »

> ## Les options de terminaison : bouts ronds, empattements égyptiens
>
> Deux traitements touchent toute la famille sans changer une recette : on les choisit dans le style.
>
> ```json
> "bouts": "ronds"
> "empattements": "egyptiens", "empattements_epaisseur": 0.85, "empattements_debord": [55, 43], "empattements_conge": 0
> ```
>
> - **Ce que fait le moteur.** Il note chaque trait que la recette pose, puis décide de chaque bout : un bout caché
>   (`hide`) reste coupé, un bout qui s'appuie contre un autre trait reste coupé, un bout LIBRE s'arrondit (ou reçoit
>   un empattement s'il est sur un repère). Ta recette n'a rien à savoir ; elle doit seulement déclarer ses bouts
>   cachés, comme toujours (règle 3).
> - **Ce qui en découle pour une recette.** Un trait qui part de l'AXE d'un autre (règle 3) finit, avec les bouts
>   ronds, au centre du bout rond de l'autre : le coin du stylo (dehors rond, dedans vif). Une diagonale ancrée par un
>   coin (`'l'`, `'r'`) sur le coin d'un fût finit au même centre que lui. Un bout libre garde l'étendue qu'il avait :
>   le demi-cercle prend la place du bout coupé.
> - **Les signes.** Bouts ronds : tous les signes, la ponctuation, les accents, la cédille (règle 42 bis) ; le point
>   devient l'empreinte de la pointe ; la virgule, l'apostrophe, les guillemets, un arc de la même pointe. Seule
>   exception : une forme fermée sans bout (°, o). Empattements : les lettres et les chiffres seulement ; un signe ne se
>   pose pas sur la ligne comme une lettre (un + ou un / à empattements se lit comme un ornement).
> - **Une pointe n'a pas d'empattement.** Deux traits qui finissent au même endroit (bas du V, haut du A, haut du M de
>   la base sans, coins du N, haut du 1 et du 4) forment une pointe : l'empattement irait d'un côté dans le blanc de
>   la lettre. Si tu veux une pointe empattée (le haut du M), dessine-la dans tes recettes.
> - **Regarde, puis contrôle** : `peek.py <nom>.json out_<nom>/x.png "n a e s k x A K M R 1 4" <maigre>,<gras> 0.4 --raw`
>   (`--raw` montre les traits : un bout caché ou un coin du stylo s'y lisent), puis `check.py`, puis
>   `coherence.py` : une seule fin de trait sur chaque ligne.
> - **Ce que les options ne font pas** : des becs au bout des bras de E F L T Z, un empattement sur une pointe, une
>   goutte au bout des courbes ouvertes. Cela se dessine dans tes recettes ; la mesure IDENTITÉ le compte comme du dessin.

### `aide.py reglages` (entrées de `REGLAGES`)

```python
'bouts': ("la fin des traits : \"plats\" (ceux de la base) ou \"ronds\" (la pointe ronde : demi-cercle de rayon w/2, "
          "angle extérieur rond, point = empreinte de la pointe, virgule = un arc de la même pointe)",
          "\"plats\" (défaut) ou \"ronds\" ; toute la famille, signes compris ; un réglage, pas un dessin", 'glyphs course'),
'empattements': ("des empattements égyptiens (mécane) sur chaque fût et diagonale d'une lettre ou d'un chiffre qui finit "
                 "libre sur un repère", "\"aucun\" (défaut) ou \"egyptiens\" ; ni sur les pointes, ni sur les signes", 'glyphs course'),
'empattements_epaisseur': ("épaisseur d'un empattement égyptien, en part du fût", "0.7-1.0 (défaut 0.85)", 'glyphs course'),
'empattements_debord': ("débord d'un empattement vers l'extérieur [au plus maigre, au plus gras], en unités ; vers une "
                        "contre-forme : 0,7 de cela", "défaut [0.11 x, 0.08 x], jamais moins de 0,36 fût au plus gras ; le gras plus "
                        "court, sinon les lettres s'écartent", 'glyphs course'),
'empattements_conge': ("un congé entre le trait et l'empattement, en part de ce qui reste de l'empattement sur sa face ; "
                       "seulement dans les angles droits ou obtus", "0 (angle vif, défaut) ; 0.4-0.6 = congé léger", 'glyphs course'),
```

Ces clés sont lues par `opt_terminaisons.py`, pas par les recettes : pour que `aide.py reglages` les montre même quand
le style ne les a pas, ajouter dans la boucle qui collecte les clés lues (`lus`) : `if mod in ('glyphs', 'course') or
"class Glyph" in src: lus |= {'bouts', 'empattements'}`.

### Skill font-forge (§ 1, tableau des bases ; § 2 « Où trouver quoi »)

> | linéale arrondie, douce, signalétique | `sans-ronde` |
> | égyptienne, mécane, presse, western | `mecane` |

> | des bouts ronds (pointe ronde de stylo technique) ou des empattements égyptiens sur toute la famille | clés `"bouts": "ronds"`, `"empattements": "egyptiens"` du style (bases sans, course, course-titre) ; `guides/04-modifier-une-recette.md`, « Les options de terminaison » |

Et au § 6, après « Ajouter une variante de lettre » :

> **Ajouter une option du moteur** (un traitement qui touche toute la famille : bouts, empattements) : un module à part
> (`opt_terminaisons.py`), un crochet dans `build.raw_master`, aucune recette réécrite ; sans la clé, l'empreinte des
> sept styles est IDENTIQUE ; les décisions (quel bout, quel côté) se prennent une fois par style, sur un master de
> référence, et valent pour tous (même structure partout) ; un test qui fabrique l'option et un qui vérifie que rien
> ne bouge sans elle.

### Skill font-forge-drawing-rules : deux règles nées du chantier

> 43. **Un outil change les bouts, pas l'étendue.** Quand on remplace une coupe par un bout rond (ou par tout autre
>     bout), le nouveau bout tient dans la longueur de l'ancien : sur un repère il le touche, au bout d'une courbe il
>     prend la place de ce qu'on retire. Ajouté au bout du trait, un demi-cercle allonge chaque courbe de w/2 : la
>     bouche du e et l'ouverture du 2 se ferment en gras. Et un trait qui partait de l'axe d'un autre finit au centre du
>     bout rond de l'autre (le coin du stylo : dehors rond, dedans vif), sinon son coin dépasse du demi-cercle.
> 44. **Un empattement se pose sur un bout libre, sur un repère.** Pied d'un fût : des deux côtés, là où il y a la
>     place ; tête d'un fût de bas de casse : une attaque à gauche ; diagonale libre : des deux côtés. Jamais sur une
>     pointe (deux traits qui finissent au même endroit : l'empattement irait dans le blanc de la lettre), jamais dans
>     une contre-forme qu'il fermerait, plus court vers une contre-forme que vers l'extérieur, et il raccourcit en
>     gras (sinon les lettres s'écartent). Les signes et la ponctuation n'en ont pas : la charte le dit (règle 42 bis).

(La règle 1 « Le trait » du tableau « Ce que chaque outil impose » reçoit une ligne :)

> | pointe ronde (stylo technique) | le squelette est le chemin du centre de la pointe : bouts en demi-cercle qui touchent leur repère ; angle extérieur rond, angle intérieur vif ; les pointes tournent et dépassent comme une ronde ; le point est l'empreinte de la pointe ; la virgule un arc de la même pointe |

### Skill font-forge-qa (tableau des alertes, ou liste des retours)

> - une alerte BOUT CACHÉ ou un petit coin qui dépasse d'un bout rond, avec `"bouts": "ronds"` → un trait qui part de
>   l'axe d'un autre doit finir au centre du bout rond de l'autre (le moteur le fait quand l'axe y passe ; sinon, fais
>   partir le trait de l'axe, règle 3) ;
> - une alerte REPÈRE sur un fût coupé en biais, avec les bouts ronds → le bout rond touche le repère du coin le plus
>   haut (le moteur le fait pour un fût presque vertical) ;
> - une alerte FORME ou CONTRE-FORME sur une lettre à empattements → deux empattements se touchent : réduis
>   `empattements_debord`, ou dessine cette lettre sans (dans tes recettes, déclare le bout caché).

## 4. Lignes de CHANGELOG

```markdown
- **Deux options du moteur : les bouts ronds et les empattements égyptiens** (`opt_terminaisons.py`). Deux clés de
  style, sur les bases `sans`, `course` et `course-titre` : `"bouts": "ronds"` (la pointe ronde d'un stylo technique :
  demi-cercle qui touche son repère, coin du stylo, pointes qui tournent, point = empreinte, virgule = un arc) et
  `"empattements": "egyptiens"` (une mécane : un empattement rectangulaire de 0,85 fût sur chaque fût et diagonale
  libre posé sur un repère ; attaque à gauche en tête du bas de casse ; ni sur une pointe, ni sur les signes ; débord,
  épaisseur et congé léger réglables). Aucune recette réécrite : un crochet dans `build.raw_master`. Sans les clés,
  l'empreinte des sept styles et des 21 styles d'essai est identique. Deux bases de plus dans `nouveau.py`,
  `sans-ronde` (Galet) et `mecane` (Madrier), dans `polices/alpha-test/`. Règles 43 et 44 ; quatre tests.
- **`check.py`** : la jambe du M se mesure au-dessus des empattements épais ; les ouvertures se mesurent sur la lettre
  sans ses empattements ni ses coins arrondis ; l'équilibre d'une ronde ne compte pas le bout rond de son bras.
```

## 5. Les preuves

**Sans l'option, rien ne bouge.**

- `empreinte.py --comparer` (empreinte écrite AVANT le chantier, recomparée avec le code final) sur `sans.json
  arpent.json faste.json sillage-texte.json sillage-titre.json encre.json roseau.json` et les 21 `essai-*.json` :
  IDENTIQUE partout, « Aucun point n'a bougé » (contours de chaque glyphe à chaque master, chasses, crénage).
- Polices construites avant le chantier puis avec le code final, comparées avec fontTools glyphe par glyphe (contours
  du master par défaut, deltas gvar de chaque master, chasses, et les tables GPOS, GSUB, cmap, fvar) : `Sans de
  base[slnt,wght].ttf`, `Sillage Texte[wght].ttf`, `Sillage Titre[slnt,wght].ttf` — « 150 glyphes comparés :
  IDENTIQUE » pour les trois (les fichiers ne diffèrent que par la date de l'en-tête).
- `test_terminaisons_sans_option_rien_ne_bouge` le vérifie à chaque `tests.py`.

**Contrôles.**

| Style | Résultat |
|---|---|
| `sans.json`, `arpent.json`, `faste.json`, `sillage-texte.json`, `sillage-titre.json`, `encre.json`, `roseau.json` | `check.py` : « OK — aucune alerte » (les sept) |
| `galet.json` (sans + bouts ronds) | `faire.py` : **LIVRABLE** ; fidélité ≤ 2,1 u (K) ; blanc entre deux fûts 142 → 96 u |
| `madrier.json` (sans + empattements) | `faire.py` : **LIVRABLE** ; fidélité ≤ 2,2 u (K) ; blanc entre deux fûts 156 → 134 u |
| essais : sans + bouts ronds + empattements ensemble | `check.py` : OK — aucune alerte |
| essais : course (Sillage Texte) + bouts ronds ; course + empattements | OK — aucune alerte (référence Titillium comparée, dalles hors structure) |
| essai : course-titre (Sillage Titre) + bouts ronds | OK — aucune alerte (pente 12° comprise) |
| essai : course-titre + empattements | 1 alerte APPROCHE au plus gras (voir limites) |
| essai : sans + empattements + congé 0,5 | OK — aucune alerte (pente 12° comprise) |
| `tests.py` | 12/12 (les 8 d'avant et les 4 nouveaux) |

Hauteurs des signes (`hauteurs.py`) : Madrier a exactement les hauteurs de la base. Galet a les mêmes centres pour
tous les signes ; seuls les points rétrécissent à l'empreinte (le point : 83 → 72 u au 400 ; point haut de « : »
417–500 → 428–500, son haut reste sur la hauteur d'x), et les bouts des parenthèses et du × arrondis rentrent de 15 à
17 u.

**Images** (dans `/tmp/claude-0/-home-user-font-forge-skill/59eb9dfa-46fe-57b9-95a5-d7e77e6614f7/scratchpad/bases/terminaisons/`) :

- `bouts-avant-apres.png`, `empattements-avant-apres.png` : la base, puis l'option, en 300 / 400 / 700 (la seconde avec
  Enclume, l'égyptienne faite à la main en v0.1, pour mémoire) ;
- `galet-famille.png`, `madrier-famille.png` : bas de casse, capitales, chiffres, signes, ponctuation, accents, en
  300 / 400 / 700 ; `galet-penche.png` : les deux polices penchées ;
- `galet-coherence.png`, `madrier-coherence.png` : la charte, ligne par ligne (100 / 400 / 700) ;
- `galet-details-gras.png`, `madrier-details-gras.png` : les détails au plus gras, traits en rouge (coins du stylo,
  pointes, bouts cachés ; attaques, pieds, côtés sautés) ; `galet-virgules.png` : la virgule et les guillemets,
  avant / après ;
- `galet-epreuve.png`, `galet-epreuve-petit.png`, `madrier-epreuve.png`, `madrier-epreuve-petit.png` : les épreuves de
  `faire.py` ; `galet-hauteurs.png`, `madrier-hauteurs.png` : la hauteur des signes ;
- `course-bouts-ronds.png`, `course-empattements.png`, `course-titre-bouts-ronds.png` : les options sur course ;
  `madrier-conge-option.png` : le congé léger (0,5).

## 6. Limites honnêtes

- **Les options changent l'outil, pas le dessin.** Une police à bouts ronds faite sur la base sans reste la base sans
  arrondie : son air « arrondie géométrique » vient des squelettes de la base. La mesure IDENTITÉ le sait (l'option est
  un réglage, il faut toujours 12 lettres redessinées).
- **Pas de becs aux bras** de E F L T Z (ni au bout de la barre du 7, du drapeau du 5) : une mécane classique en a
  souvent. Ils ne sont pas sur un repère ; ils se dessinent dans les recettes d'une police.
- **Pas d'empattement sur une pointe** : le M de la base sans (ses diagonales partent du coin des fûts) n'a d'empattements
  qu'à ses pieds, le N au pied gauche et en haut à droite, le 1 et le 4 au pied. C'est la règle, tenue partout ; une
  mécane à M empatté en haut se dessine.
- **Des choix de la règle discutables** : le 5 de la base sans reçoit une attaque en haut à gauche (son fût finit libre
  sur la capitale, comme celui du E) ; le 7 un pied ; le b un pied à gauche, le d à droite (là où il y a la place).
  Cohérent, mais à regarder avec la personne.
- **course-titre + empattements** : la base de titrage est très serrée (approche d'un fût 58 → 40 u) ; avec les dalles,
  le blanc entre deux fûts grandit de 1 à 2 u d'une graisse à l'autre (alerte APPROCHE au plus gras). Il faut reprendre
  l'approche du style (`sb_stem`) : c'est le travail de la police, pas de l'option. Les bouts ronds, eux, passent sur
  course-titre sans retouche.
- **Le congé** ne se pose que dans les angles droits ou obtus ; l'angle aigu intérieur d'une diagonale reste vif.
- **Deux mesures de `check.py` lisent maintenant des attributs posés par l'option** (`corps_x`, `bouts_libres`) : sans
  option elles ne changent rien, mais une recette qui poserait elle-même un bout rond (à la main, comme Calque) n'en
  profite pas.
- **Les bouts ronds gardent l'étendue de la base** : sur un repère, le demi-cercle le touche ; au bout libre d'une
  courbe, il prend la place de ce qui est retiré. Une police qui voudrait la logique stricte du stylo (le centre de la
  pointe au bout du squelette, les courbes plus longues de w/2) doit raccourcir ses courbes dans ses recettes (Calque
  l'a fait à la main). Les parenthèses et le × arrondis sont 15 à 17 u plus courts que leurs versions coupées.
- **La virgule** devient un arc de 74° qui part de l'empreinte, dans les deux bases ; sa longueur suit celle de la
  queue de la base (plus courte que celle de Calque).
- **Une copie de recettes qui dessinerait avec d'autres gestes** que `seg`, `stroke`, `dot`, `poly`, `diag`, `zig`
  (`spot`, `taper` en course) — un contour posé directement dans `g.curves` — garde ses bouts tels quels.
- **Base serif, pinceau, calame** : les clés y sont refusées (avec un message) ; ces outils ont déjà leurs bouts.
- Pas vérifié dans un navigateur ; rendu vérifié en PIL + raqm et dans les épreuves de `faire.py`.
