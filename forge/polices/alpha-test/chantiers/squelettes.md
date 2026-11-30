# Des squelettes interchangeables pour la base `sans`

> Journal du chantier, tel qu'il a été rendu à la fusion (le fichier s'appelait `NOTES-squelettes.md`, à la racine du
> dépôt). Son texte prêt à intégrer est maintenant dans les guides, les skills, `aide.py`, le README de la forge et le
> CHANGELOG (v0.3-alpha). Les principales images de preuve sont gardées dans `images/squelettes/` : `1-cle-seule-mots-300-400-700.png`, `2-cle-seule-lettres-300-400-700.png`, `4-demos-mots-300-400-700.png`, `6-socle-liberation.png`, `coherence-lisiere.png`, `coherence-socle.png`. L'alerte RÉFÉRENCE sur « = » de `essai-faste-gy.json` et `essai-faste-texte.json` (§ 3) a été corrigée à la
> fusion : il manquait à ces deux styles l'écart que `faste.json` déclare.

Le chantier : choisir, par une clé du style, une autre CHARPENTE de lettres sur le même OUTIL que la base `sans`
(plume ronde, trait constant, bouts coupés droit). Trois charpentes :

    "squelette": "geometrique"   (défaut)  glyphs.py, la base sans telle qu'elle est — rien ne bouge sans la clé
    "squelette": "humaniste"               sans_humaniste.py
    "squelette": "grotesque"               sans_grotesque.py

## 1. Ce qui a été ajouté

### Fichiers nouveaux (`forge/`)

| Fichier | Rôle |
|---|---|
| `squelettes.py` | le registre des charpentes (`SQUELETTES`), la résolution de la clé (`nom`, `charpente`, `module_du_style`, `verifier`), l'erreur `SqueletteInconnu`, et les deux bases de `nouveau.py` (`BASES`) |
| `sans_humaniste.py` | les recettes complètes du squelette humaniste : bas de casse, capitales, chiffres redessinés ; ponctuation, signes et accents repris de glyphs.py ; mêmes variantes que glyphs.py |
| `sans_grotesque.py` | les recettes complètes du squelette néo-grotesque, avec la fonction `coupe` (un bout de courbe coupé sur un axe) |
| `lisiere.json` | **Lisière**, la police de démonstration du squelette humaniste (`"recipes": "sans_humaniste"`, `"squelette": "humaniste"`, usage texte, l à pied) |
| `socle.json` | **Socle**, la police de démonstration du squelette grotesque (`"recipes": "sans_grotesque"`, `"squelette": "grotesque"`, usage texte, I à empattements) |
| `essai-sans-humaniste.json`, `essai-sans-grotesque.json` | styles d'essai : `sans.json` tel quel + la seule clé `"squelette"` (preuve que la clé suffit, avec les réglages de la base : 100–700, pente 0–12°) |
| `polices/alpha-test/Lisière[slnt,wght].ttf` / `.woff2`, `polices/alpha-test/Socle[slnt,wght].ttf` / `.woff2` | les deux polices de démonstration construites |

Les deux modules de squelette importent l'OUTIL de glyphs.py (`Ctx`, `Glyph`, `s_geometry`, `x_sur_ovale`,
`_diag_geom`, `COMPOSITES`, `APRES`) : seule la fonction `build_glyphs` (la charpente) et `VARIANTES` leur sont
propres. Une police démarrée sur un squelette reçoit donc une copie complète de ses recettes (comme pour les autres
bases), qu'elle peut redessiner.

### Clé ajoutée

`"squelette"` : `"geometrique"` (défaut) | `"humaniste"` | `"grotesque"`. Un nom inconnu arrête tout avec la liste
des noms possibles (comme `"variantes"`).

### Crochets posés dans les fichiers partagés

| Fichier | Crochet | Pourquoi |
|---|---|---|
| `glyphs.py` | `import squelettes` ; deux lignes en tête de `build_glyphs` : `autre = squelettes.charpente(C.P, __name__)` puis `if autre: return autre.build_glyphs(C)` | la clé agit sur tout style dessiné par glyphs.py. Sans la clé : `charpente` rend None, la suite de la fonction est inchangée (contours identiques, prouvé § 3). Dans une COPIE de glyphs.py (une police démarrée avant), la clé lève une erreur qui dit quoi faire : une copie ne change pas de charpente en silence (ses retouches seraient perdues). |
| `nouveau.py` | une ligne après `A_RETIRER` : `import squelettes; BASES.update(squelettes.BASES)` | deux bases de plus, `sans-humaniste` (style `lisiere.json`) et `sans-grotesque` (style `socle.json`) : `nouveau.py sans-humaniste "Nom"` copie `sans_humaniste.py`, et le style garde `"squelette"` (c'est ce que `faire.py` compare pour l'identité : vérifié, une copie neuve mesure 0 % d'écart et 0 lettre redessinée). |
| `aide.py` | une fonction `_mod(P)` (3 lignes) qui appelle `squelettes.module_du_style(P)`, utilisée par `module(P)` et à la place de `P.get('recipes', 'glyphs')` dans `reglages`, `recette`, `outils`, `variantes_` | `aide.py recette essai-sans-humaniste.json n` montre la recette humaniste (sans le crochet, il montrait celle de glyphs.py, qui ne dessine pas cette lettre). |
| `tests.py` | quatre fonctions `test_squelette*` et leurs aides, ajoutées juste avant `if __name__` | voir § 3 |

Aucun autre fichier partagé n'est touché (ni build.py, ni style.py, ni variantes.py, ni check.py) : les squelettes
ont les mêmes `COMPOSITES` et `APRES` que glyphs.py, et les mêmes lettres et noms de variantes, donc tout ce qui lit
ces tables sur glyphs.py reste juste.

## 2. Les trois charpentes, sur le même outil

| | géométrique (`glyphs.py`) | humaniste (`sans_humaniste.py`) | grotesque (`sans_grotesque.py`) |
|---|---|---|---|
| rondes (mesures sur `sans.json` + la clé, Regular) | presque des cercles : o 1,12 fois plus haut que large, 1,19 fois plus large que n | ovales tendus : o 1,19 fois plus haut que large, à peine plus large que n (1,09) | ovales réguliers : o 1,15 fois plus haut que large, 1,15 fois plus large que n ; un peu carrés dans Socle (squareness 0,60) |
| ouvertures | moyennes (c arrêté à 40°) | larges (c à 50° de l'horizontale, bas du e à 44°) | fermées (c à 34°, bas du e à 30°, s à 22°) |
| fin des courbes ouvertes | coupe perpendiculaire au trait | coupe perpendiculaire, plus tard sur la courbe : en biais, « elle suit le geste » | coupe sur un AXE : horizontale (c e s a g C G J S 2 3 5 6 9 € ? ( ) & cédille, drapeau du 1), verticale pour ce qui finit à plat (f j t r, queue courbe du y, pied du l, tour de @) |
| arches et panses | nées dans le fût, à la verticale | partent du fût en biais, bas (A_N = 142°) : fourche vive (le « second passage » de Calque) | quittent le fût sous sa tête (A_N = 130°) : la tête du fût reste plate au-dessus de la fourche |
| a | deux étages (épaule + petite panse) | deux étages, panse partie du fût en biais, épaule qui finit comme le c | deux étages À QUEUE (le fût tourne vers la droite au pied), panse à toit plat |
| g | un étage, crochet long | un étage OUVERT (crochet arrêté tôt) | un étage, crochet qui revient sous la panse, coupé à l'horizontale |
| e | barre au milieu | barre haute (0,555 x), bouche large | barre au milieu, flanc droit vertical le long de la barre (l'œil y garde un angle droit), bouche étroite |
| largeurs des capitales | très contrastées : O = 2,4 E, O = 1,46 H | variées, romaines (O C D G larges ; E F L S étroits) : O = 2,2 E, O = 1,27 H | régulières (E F L P S T presque aussi larges que H) : O = 1,4 E, O = 1,24 H, E = 0,9 H |
| G | barre, sans éperon | barre, sans éperon, courbe basse plus tendue | À ÉPERON : un fût droit de la ligne à la barre, la courbe entre dedans bas |
| R | jambe droite partie de la jonction | jambe droite | jambe droite partie du milieu de la panse |
| Q | queue qui part de l'anneau | queue qui part de l'anneau | queue droite qui traverse la panse |
| diagonales, signes, accents | — | ceux de la base | ceux de la base, bouts de courbes coupés sur les axes (règle 42 bis) |

Les variantes de lettres (`"variantes"`) sont les mêmes dans les trois charpentes : a, g, y, l, I, 0, 7, t, R, 4, 1,
mêmes noms ; chacune est redessinée dans la charpente (le l à pied prend le pied du t de SA charpente, etc.).

## 3. Preuves

### Sans la clé, rien ne bouge

- **Polices construites, avant / après** : `sans.json` construit depuis le commit de départ (`git archive HEAD forge`,
  avant tout changement) puis depuis cette copie, et comparé glyphe par glyphe avec fontTools (`glyf` : points,
  drapeaux et contours ; `gvar` : toutes les variations ; `hmtx`, `HVAR`, `GPOS`, `GSUB`, `cmap`, `fvar`) :
  **IDENTIQUES** — 150 glyphes (149 avec contours), 1 343 variations. Au niveau des octets, seule la table `head`
  diffère (sa date de modification).
- **Empreinte** (`empreinte.py --ecrire` sur le commit de départ, `--comparer` après) sur les sept styles des bases
  (sans, arpent, faste, sillage-texte, sillage-titre, encre, roseau) : **IDENTIQUE** pour les sept, « Aucun point n'a bougé » (contours de tous les masters, chasses,
  crénage).
- `tests.py` : `test_squelette_sans_cle_rien_ne_bouge` — avec `"squelette": "geometrique"`, chaque glyphe de `sans.json`
  a exactement les mêmes contours que sans la clé.

### LIVRABLE

| Style | `faire.py` | Glyphes | Graisse maximale (`check.py --limite`) |
|---|---|---|---|
| `lisiere.json` (Lisière, humaniste) | **LIVRABLE**, aucun contrôle en alerte | 150 glyphes, 145 caractères (le jeu de la base, accents et signes compris) | fût de 130 u (cède au 4, comme la base géométrique) ; le 700 est à 120 u |
| `socle.json` (Socle, grotesque) | **LIVRABLE**, aucun contrôle en alerte | 150 glyphes, 145 caractères | fût de 128 u (cède à l'ouverture du G) ; le 700 est à 120 u |

Les deux à toutes leurs graisses (100–700, cinq masters) et à leurs deux pentes (0 et −12°), avec `"usage": "texte"` :
le contrôle CONFUSION est actif (l ≠ I ≠ 1, 0 ≠ O) et passe — Lisière par le l à pied, Socle par le I à empattements,
et les deux par un 0 étroit (les deux tiers du O).

### `check.py` sur tous les styles de `forge/`

`python3 check.py` sur les **30 styles** de `forge/` (les 7 bases, les 19 styles d'essai déjà là, les 4 nouveaux :
`lisiere`, `socle`, `essai-sans-humaniste`, `essai-sans-grotesque`) : **28 « OK — aucune alerte. »**. Les deux autres,
`essai-faste-gy.json` et `essai-faste-texte.json`, lèvent `RÉFÉRENCE equal` — la même alerte sur une copie du commit
de départ (`git archive HEAD`), sans lien avec ce chantier (base `serif`) : ces deux styles d'essai n'ont pas l'écart
« = » que `faste.json` déclare dans `reference_ecarts`. Une tâche séparée est proposée pour l'ajouter.

### `tests.py`

`python3 tests.py` : **12/12 tests passent** (les huit d'avant et les quatre nouveaux).

Les quatre tests ajoutés :
- `test_squelette_sans_cle_rien_ne_bouge` — la clé `"geometrique"` ne déplace aucun point ; `"humaniste"` /
  `"grotesque"` sur `sans.json` donnent exactement les glyphes de `sans_humaniste.py` / `sans_grotesque.py`, avec le même
  jeu de glyphes que la base ; un nom inconnu (`"humanist"`) arrête tout avec les noms possibles ; une copie de
  glyphs.py refuse la clé en disant quoi faire ; les recettes humanistes refusent `"squelette": "grotesque"`.
- `test_squelette_humaniste` — sur Lisière et `essai-sans-humaniste.json` : o plus haut que large (> 1,12 et au moins
  0,05 de plus que la géométrique), c plus ouvert (> 1,15 fois l'ouverture géométrique), pas de coupe horizontale au
  bout du c, a et g à une seule contre-forme fermée, a à deux étages (épaule au-dessus de la hauteur d'x), O > 1,7 E.
- `test_squelette_grotesque` — sur Socle et `essai-sans-grotesque.json` : c plus fermé (< 0,85 fois l'ouverture
  géométrique), bouts du c et du C coupés à l'horizontale (un bord horizontal d'au moins 0,8 trait), O < 1,45 E, jambe
  du R sur la ligne à droite, éperon du G (de l'encre sur la ligne sous son flanc droit), queue du a (le fût sort vers
  la droite au pied).
- `test_squelettes_regles_des_bases` — les règles que `tests.py` garde sur les bases, sur les quatre styles : axe des
  signes, amplitude du bas du e (règle 29), mêmes lettres et mêmes noms de variantes que glyphs.py, chaque variante
  dessinable au plus maigre et au plus gras, aucune dent (`dents.py`).

Les mesures ont été vérifiées sur la base géométrique (`sans.json`) : pas de coupe horizontale au c ni au C, pas
d'éperon au G, pas de queue au a, O = 2,39 E ; ouverture du c : 280 u (géométrique), 343 u (Lisière, × 1,23), 236 u
(Socle, × 0,84) — chaque mesure sépare bien les trois charpentes.

### Regardé en grand

`peek.py` lettre par lettre aux deux extrêmes (24 et 120 u) pendant le dessin, `coherence.py` des deux polices (les
huit lignes de la charte tiennent : coupes perpendiculaires partout dans Lisière, coupes sur les axes partout dans Socle,
signes compris), `epreuve.png` et `epreuve-petit.png` des deux, et les planches ci-dessous.

### Images (dans `/tmp/claude-0/-home-user-font-forge-skill/59eb9dfa-46fe-57b9-95a5-d7e77e6614f7/scratchpad/bases/squelettes/`)

| Image | Ce qu'elle montre |
|---|---|
| `1-cle-seule-mots-300-400-700.png` | **la preuve principale** : `sans.json` construit trois fois, la clé seule change (géométrique, humaniste, grotesque), les mêmes mots, en 300, 400 et 700 |
| `2-cle-seule-lettres-300-400-700.png` | les lettres qui portent la charpente (a c e g s n m r t f j, O C G R Q E S 2 3 5 9), en grand, 300 / 400 / 700 |
| `3-cle-seule-texte-300-400-700.png` | un paragraphe en petit corps, 300 / 400 / 700 |
| `4-demos-mots-300-400-700.png` | la base, Lisière et Socle, les mêmes mots, 300 / 400 / 700 |
| `5-nuancier-trois-charpentes.png` | `nuancier.py` avec `"huma=sans:squelette=humaniste"` : les trois charpentes comme trois directions |
| `6-socle-liberation.png` | Socle à côté de Liberation Sans (la référence grotesque de `forge/ref/`), Regular |
| `7-lisiere-calque-titillium.png`, `7b-titillium-regular-bold.png` | Lisière à côté de Calque (la même charpente, à bouts ronds), en 400 et 700 ; Titillium (`forge/ref/`) en Regular et Bold |
| `coherence-lisiere.png`, `coherence-socle.png` | la charte de chaque police, 400 et 700 |

### Les blancs (`blancs.py`, polices construites)

Blanc entre deux fûts (n n), plus petit blanc entre deux lettres, médiane des paires, à 400 (police construite) :

| Police | fût | blanc n-n | médiane des paires | espace |
|---|---|---|---|---|
| Sans de base (géométrique) | 72 | 121 u (1,68 fût) | 85 u | 234 |
| Lisière (humaniste) | 72 | 121 u (1,68 fût) | 84 u | 234 |
| Socle (grotesque) | 72 | 123 u (1,71 fût) | 85 u | 234 |
| Liberation Sans Regular (`forge/ref/`) | 88 | 134 u (1,53 fût) | 107 u | 278 |
| Titillium Regular (`forge/ref/`) | 75 | 139 u (1,85 fût) | 113 u | 220 |

Le squelette ne change pas l'approche (c'est la même règle optique, mesurée sur chaque lettre) : les trois charpentes
ont le gris et le rythme de la base. Socle est plus étroit que Liberation (les largeurs de la base sans, plus serrées
que celles d'Arial) : la comparaison `6-socle-liberation.png` montre la même charpente — ouvertures fermées, coupes
horizontales, R, G, Q, a, g — sur des lettres plus étroites. `CONTACT` et `SERRÉ` (`check.py`) passent sur les deux
polices de démonstration ; les blancs négatifs de `blancs.py` (« c- », « f- » à 700, comme dans la base) sont le trait
d'union qui entre dans la bouche du c ou sous le bras du f sans les toucher.

## 4. Texte prêt à intégrer

### `forge/guides/03-reglages-et-signatures.md`

Dans le tableau du § 1 (« Choisir la base = choisir l'outil »), deux lignes après `sans` :

```markdown
| humaniste, chaleureux, lisible : édition, texte courant, signalétique | `sans-humaniste` | la plume ronde de `sans` sur une charpente humaniste : ovales tendus, ouvertures larges, arches en biais, largeurs variées |
| neutre, institutionnel, interface : « à la Helvetica » | `sans-grotesque` | la plume ronde de `sans` sur une charpente néo-grotesque : ouvertures fermées, courbes coupées à l'horizontale, largeurs régulières |
```

Puis, à la fin du § 1 :

```markdown
**La charpente se choisit aussi.** La base `sans` a trois SQUELETTES sur le même outil : `"squelette": "geometrique"`
(le défaut, rondes presque circulaires), `"humaniste"` (ovales tendus, ouvertures larges, coupes qui suivent le geste,
arches qui partent du fût en biais, a à deux étages, g à un étage ouvert, largeurs variées) et `"grotesque"`
(ouvertures fermées, bouts des courbes coupés à l'horizontale, largeurs régulières, R à jambe droite, G à éperon, a à
deux étages à queue). Le squelette est un choix de direction artistique, à faire avant de dessiner : il change la
charpente de toutes les lettres (et la façon de couper les bouts des courbes), pas l'outil. Pour REDESSINER sur une charpente, démarre sur sa base
(`python3 nouveau.py sans-humaniste "Nom"`, `sans-grotesque`) : tu reçois une copie de SES recettes. Sur un style de la
base `sans` qui n'a pas encore été copié, la clé seule suffit pour essayer (`essai-sans-humaniste.json`). Comme une
variante, c'est un réglage : faire.py compare la police à la base tracée avec le même squelette, il ne compte pas
parmi les lettres redessinées.
```

Dans le § 3 (« Régler le style »), après le point 4 (« Les variantes de lettres ») :

```markdown
4 bis. **Le squelette** (base `sans`) : `"squelette": "geometrique"`, `"humaniste"` ou `"grotesque"` — la charpente
   de toutes les lettres (guide 03 § 1). Il se décide avec la DA, avant les signatures ; une police copiée d'une base
   garde la charpente de sa copie (`nouveau.py sans-humaniste` / `sans-grotesque` pour en changer).
```

### `forge/guides/04-modifier-une-recette.md`

Au début de « Lire avant d'écrire » :

```markdown
Une police de la base `sans` sur un autre squelette (`"squelette": "humaniste"` ou `"grotesque"`) est dessinée par
`sans_humaniste.py` ou `sans_grotesque.py` : `aide.py recette` le sait et montre la bonne recette. Pour la modifier,
il faut SA copie : démarre la police avec `python3 nouveau.py sans-humaniste "Nom"` (ou `sans-grotesque`). Une copie
de glyphs.py à qui l'on ajoute la clé s'arrête avec un message : elle dessine le squelette géométrique, et changer de
charpente en silence effacerait ses retouches.
```

Dans « Trois modifications types », au point « Changer une famille de terminaisons » :

```markdown
Squelette grotesque : les bouts sont coupés sur un axe par la fonction `coupe(g, P, T, w, u)` — `P` le bout de la
courbe, `T` la direction qui en sort, `u` = `HORIZ` (à l'horizontale) ou `C.vdir` (à la verticale) ; `fin(...)` et
`ouvert(...)` l'appliquent à un trait courbe. Change l'angle d'arrêt (`A_C`, `A_E`…), jamais la coupe à la main : le
trait se prolonge juste assez pour que la coupe le traverse, à toutes les graisses et à toutes les pentes.
```

### `aide.py reglages` (dictionnaire `REGLAGES`)

```python
    'squelette': ("la charpente des lettres de la base sans, sur le même outil : \"geometrique\" (défaut), \"humaniste\" "
                  "(ovales tendus, ouvertures larges, arches en biais, a deux étages, g ouvert, largeurs variées) ou "
                  "\"grotesque\" (ouvertures fermées, courbes coupées à l'horizontale, largeurs régulières, G à éperon, a à queue)",
                  "un choix de DA, à décider avant les signatures ; pour redessiner sur une charpente : nouveau.py sans-humaniste / "
                  "sans-grotesque (une copie de glyphs.py ne change pas de charpente)", 'glyphs sans_humaniste sans_grotesque'),
```

Et, dans la docstring d'`aide.py`, à la ligne « Les recettes d'un style sont dans le module nommé par "recipes"… » :
« (glyphs.py si absent ; sans_humaniste.py ou sans_grotesque.py si le style choisit ce "squelette") ».

### `skills/font-forge/SKILL.md`

Sous la phrase « Les bases (étape 2) se choisissent par l'OUTIL que le brief appelle » : « … et, pour la plume ronde de
`sans`, par la CHARPENTE : géométrique (`sans`), humaniste (`sans-humaniste`) ou néo-grotesque (`sans-grotesque`) ».
Le décompte de l'introduction (« six bases complètes ») gagne ces deux bases (à additionner avec celles des autres
chantiers). Dans le tableau des bases (§ 1), deux lignes :

```markdown
| humaniste, chaleureux, lisible ; édition, texte courant | `sans-humaniste` |
| neutre, institutionnel, interface, « à la Helvetica » | `sans-grotesque` |
```

Dans le tableau « Où trouver quoi » (§ 2) :

```markdown
| changer la CHARPENTE de la base sans sur le même outil : géométrique, humaniste, grotesque | clé `"squelette"` ; `python3 nouveau.py sans-humaniste "Nom"` / `sans-grotesque` ; guide 03 § 1 |
```

Dans le § 6, « Retoucher la forge elle-même », après le paragraphe sur les variantes :

```markdown
**Un squelette de la base sans** (`squelettes.py`, `sans_humaniste.py`, `sans_grotesque.py`) : il garde l'outil de
glyphs.py (il l'importe) et les mêmes lettres et noms de variantes ; sans la clé, glyphs.py ne bouge pas d'un point
(empreinte). Il se montre sur `sans.json` + la seule clé (`essai-sans-<squelette>.json`) et dans sa police de
démonstration (Lisière, Socle), et `tests.py squelette` garde ce que chaque charpente promet.
```

### `skills/generate-font/SKILL.md` (le squelette devient un choix de direction artistique)

Dans le tour 2, point 3, une question de plus :

```markdown
   - la **charpente**, dès que la base est `sans` : géométrique (rondes au compas, O rond, E étroit), humaniste
     (ovales tendus, ouvertures larges, coupes qui suivent le geste, a à deux étages et g ouvert, largeurs variées) ou
     grotesque (ouvertures fermées, bouts coupés à l'horizontale, largeurs régulières, G à éperon, a à queue). Montre
     les trois sur SES mots, côte à côte (`nuancier.py … "geo=sans" "huma=sans:squelette=humaniste"
     "grot=sans:squelette=grotesque"`) : c'est la question qui sépare « une linéale » en trois directions.
```

Dans la fiche DA (rubrique 7, « Outil / base ») : « base `sans`, squelette humaniste » (ou grotesque, géométrique) :
le squelette se nomme avec la base. Et dans « Deux polices d'un coup » : deux polices sur la base `sans` qui n'ont
pas le même squelette diffèrent déjà par la charpente de toutes leurs lettres ; il leur faut quand même chacune ses
signatures.

Dans la table de correspondance (fiche → style) :

```markdown
| outil, base, charpente | `python3 nouveau.py <base> "<Nom>"` — base `sans`, `sans-humaniste` ou `sans-grotesque` |
```

### `forge/README.md` (le journal), une section

```markdown
## Trois charpentes sur la même plume : le squelette (`squelettes.py`)

« Une linéale » n'est pas une direction : géométrique, humaniste et grotesque sont trois charpentes différentes sur
le même outil. La base `sans` les a toutes les trois : `"squelette": "geometrique"` (glyphs.py, le défaut),
`"humaniste"` (sans_humaniste.py) et `"grotesque"` (sans_grotesque.py). Ce qui a été appris en les dessinant :
- **La charpente tient dans peu de décisions** : la largeur des rondes, l'angle où s'arrêtent les courbes ouvertes,
  la coupe de leurs bouts, l'angle où l'arche quitte le fût, les formes de a, g, G, R, et les largeurs des
  capitales. Les diagonales, les signes et les accents ne bougent pas.
- **Une coupe sur un axe se calcule** (`coupe`) : le moteur ne coupe qu'un segment droit ; le trait se prolonge donc
  tout droit au-delà de la courbe, juste assez pour que la coupe le traverse (un coin au bout de la courbe, l'autre
  sur le prolongement). Sur un trait presque couché, une coupe horizontale fait une corne : la parenthèse grotesque a
  des bouts plus redressés, et le tour de @, qui finit presque à plat, est coupé à la verticale comme f et j.
- **Une ouverture fermée se paie en gras** : la bouche du e grotesque tombait à 23 u au plus gras de sans.json ; elle
  reste ouverte parce que la barre ne descend pas (elle monte même un peu) et que le bas s'arrête un peu plus tôt en
  gras (30° → 34°).
- **Le coin de l'œil du e** : quand le flanc droit penche au-dessus de la barre, l'œil finit en lame dans son coin, et
  la mesure des ouvertures (colonne à 88 % de la largeur) la voit à une graisse précise (2 u au 250 de Socle). Le e
  grotesque monte donc tout droit le long de la barre, puis tourne par un quart d'ovale plus court : un angle droit,
  comme dans les néo-grotesques.
- **Le m d'une arche en biais** part de l'axe de la première arche, sur son épaule, à la même hauteur que la première
  quitte le fût (la construction de Calque) ; un m à trois fûts reste à essayer.
- **Une copie ne change pas de charpente en silence** : la clé sur une copie de glyphs.py lève une erreur ; on
  démarre sur la base du squelette (`nouveau.py sans-humaniste`).
```

### `forge/polices/README.md`, tableau `alpha-test`

```markdown
| Lisière | `lisiere.json` | sans, squelette humaniste (`sans_humaniste.py`) | wght 100–700, slnt −12–0 | 150 |
| Socle | `socle.json` | sans, squelette grotesque (`sans_grotesque.py`) | wght 100–700, slnt −12–0 | 150 |
```

(et la phrase « `alpha-test/` ne reçoit plus rien » est à nuancer : ces deux polices de démonstration y ont été
mises à la demande.)

## 5. Lignes de CHANGELOG

```markdown
- **Trois squelettes pour la base `sans`** : la clé `"squelette"` choisit la charpente des lettres sur le même outil —
  `"geometrique"` (défaut, rien ne bouge sans la clé : empreinte identique), `"humaniste"` (ovales tendus, ouvertures
  larges, coupes qui suivent le geste, arches en biais, a à deux étages, g à un étage ouvert, largeurs variées ; la
  charpente de Calque sans ses bouts ronds) et `"grotesque"` (ouvertures fermées, courbes coupées à l'horizontale,
  largeurs régulières, R à jambe droite, G à éperon, a à deux étages à queue). `squelettes.py`, `sans_humaniste.py`,
  `sans_grotesque.py` ; deux bases de `nouveau.py`, `sans-humaniste` et `sans-grotesque` ; mêmes variantes de lettres
  sur les trois ; quatre tests.
- **Polices de démonstration** : Lisière (humaniste) et Socle (grotesque), `wght` 100–700 et `slnt`, LIVRABLE, dans
  `polices/alpha-test/` ; et `essai-sans-humaniste.json`, `essai-sans-grotesque.json` (sans.json + la seule clé).
```

## 6. Limites

- **Graisse maximale.** Le dessin humaniste tient jusqu'à un fût de 130 u (il cède au 4, comme la base), le grotesque
  jusqu'à 128 u (il cède à l'ouverture du G) (`check.py --limite` ; la base géométrique : 130 u). Le 700 des deux
  démonstrations, comme celui de `sans.json`, est à 120 u. En gras, les blancs qui cèdent les premiers sont ceux que la charpente resserre : la bouche du e et la gorge du a
  grotesques (fermées par dessin), l'œil du a humaniste (trois horizontales dans la hauteur d'x).
- **Ce que le squelette ne change pas.** Les diagonales (k v w x y z A K M N V W X Y Z) sont celles de la base, avec
  des largeurs ajustées ; un K humaniste à bras et jambe joints au fût, un M grotesque à pieds écartés, un t à tête
  coupée en biais, des points carrés (la plupart des néo-grotesques en ont) ne sont pas dessinés : l'outil est une plume
  ronde, le point reste rond.
- **Le m** des deux charpentes à arches en biais fait partir sa seconde arche de l'axe de la première, sur son épaule
  (la construction de Calque) ; en maigre, le haut du m grotesque est un peu long. Un m à trois fûts n'a pas été
  essayé jusqu'au bout.
- **La coupe sur un axe se fait par un prolongement droit** (le moteur ne coupe qu'un segment droit) : sur une
  longueur d'environ un demi-trait à un trait, le bord du bout grotesque est droit au lieu de suivre la courbe. Sur les traits presque couchés,
  une coupe horizontale ferait une corne : la parenthèse grotesque est plus redressée que celle de la base, et le tour
  de @ est coupé à la verticale (écrit dans la charte).
- **Le code commun est copié, pas partagé.** La ponctuation, les signes, les accents et les branches de variantes des
  deux squelettes sont la copie de ceux de glyphs.py (environ 300 lignes chacun) : une retouche d'un signe de la base
  ne passe pas d'elle-même dans les squelettes. C'est le parti de la forge (chaque base a ses recettes, chaque police
  sa copie) ; un test pourrait comparer les signes des trois modules.
- **Les copies de glyphs.py faites avant ce chantier** (les `*_recettes.py` des polices déjà rangées) n'ont pas le
  crochet : la clé `"squelette"` y est ignorée sans message. Les copies faites après lèvent l'erreur prévue.
- **Socle est plus étroit que Liberation Sans** : il garde les largeurs de la base sans (les lettres d'un
  néo-grotesque « à la Helvetica » sont plus larges) ; c'est la charpente qui est grotesque, pas la chasse.
- **La clé n'existe que pour la base `sans`.** Les bases `course`, `serif`, `pinceau`, `calame` gardent leur charpente.
- **`aide.py reglages` ne documente pas encore la clé** (le texte est au § 4) ; `nuancier.py` la prend déjà :
  `"huma=sans:squelette=humaniste"` (image `5-nuancier-trois-charpentes.png`).
- **Les deux polices de démonstration** sont des essais, pas des polices de projet : elles reprennent les réglages de
  `sans.json` (100–700, pente 0–12°), le crénage automatique n'a pas été relu paire par paire, et le rendu n'a été
  vérifié qu'en PIL + raqm. Lisière reprend la charpente de Calque (arches et panses à 142°, a, g, f, proportions) sans
  ses bouts ronds ni ses signes : ce n'est pas Calque.
- **`polices/alpha-test/`** « ne reçoit plus rien » d'après `polices/README.md` : les deux démonstrations y sont mises
  parce que la consigne le demande ; leurs lignes de tableau sont au § 4.
