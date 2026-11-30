# Base « attachée » (écriture attachée) — notes de fusion

Chantier : une nouvelle base de la forge, l'ÉCRITURE ATTACHÉE, où les minuscules se lient dans le mot. Police de
démonstration : **Sarment** (`forge/sarment.json`, recettes `forge/attachee.py`), construite dans
`forge/polices/alpha-test/Sarment[wght].ttf` et `.woff2`.

## 1. Le style choisi, et pourquoi

**Une cursive monoligne à la plume ronde, penchée de 13°, aux liaisons régulières** — l'écriture scolaire moderne, ou
celle d'un peintre en lettres. Pas l'anglaise à la plume pointue.

- **Une liaison invisible à toutes les graisses ne s'obtient qu'avec un trait constant.** Une liaison, ici, c'est deux
  traits droits identiques (la sortie d'une lettre, l'entrée de la suivante) posés sur la même droite et qui se
  recouvrent : la réunion est un seul trait, sans couture, quelle que soit l'épaisseur. À la plume pointue, la liaison
  est un délié dont l'épaisseur dépend de la direction du trait et doit être la même des deux côtés de la frontière,
  alors que la graisse épaissit les pleins et presque pas les déliés : chaque paire devient un cas.
- **Le moteur sait déjà le faire** : le trait constant de `pen.Stroke` (base `sans`), auquel la base ajoute seulement
  des bouts ronds (le demi-disque de la plume, dans le contour même du trait).
- **Lisibilité en petit et en gras** : pas de déliés qui disparaissent à 14 px ; les contre-formes se règlent comme
  celles des autres bases (`check.py --limite` : 88 u de fût, le gras est à 84).
- **Usages visés** (mariage, pâtisserie, cosmétique, enseignes, signatures) : c'est l'écriture des enseignes peintes et
  des faire-part modernes ; une anglaise reste possible plus tard comme autre base (outil `gestes` à largeur variable).

## 2. Comment elle est construite (la charte)

1. **Une seule droite de liaison.** Chaque minuscule entre et sort sur la même droite : hauteur `yj`, angle
   `liaison_angle` (68° dans l'espace droit, avant la pente). La frontière entre deux lettres coupe cette droite ; de part
   et d'autre, sur `Lj = 16 + 0,5 w` unités, la sortie et l'entrée sont DROITES et se recouvrent de 2 × `e` (5 u) : le
   bout rond de chacune est caché dans l'autre (`Lj ≥ 2e + ½ w`, testé).
2. **Les chasses sont dessinées** (`g.width`) : une minuscule commence sur la frontière gauche et finit sur la droite.
   Aucune paire de lettres qui se lient n'est crénée (`LIEES`).
3. **La liaison haute.** b o v w r finissent en haut par un court bout de pont, à plat, au sommet. La lettre qui les
   suit prend sa forme **« .haute »** (calt, `APRES`) : c'est ELLE qui porte le pont, qui file à plat puis redescend en
   douceur sous la hauteur d'x et tourne dans son premier trait (ou fléchit et remonte sur une panse, plonge dans l'œil
   du e, monte dans une boucle). Son corps est dessiné plus à gauche (`Ctx.decale`) pour que le pont reste court.
   Conséquence voulue : **en fin de mot, b o v w r n'ont rien qui pende** ; et un logiciel sans calt les montre finies
   proprement, la lettre suivante gardant son entrée basse (une coupure, jamais un trait qui en heurte un autre).
4. **Le début de mot.** a c d g o q reçoivent, dans le mot, une liaison qui monte près du sommet de leur panse ; en
   début de mot (et après une capitale, une espace, une ponctuation), leur forme **« .debut »** commence la panse seule,
   sans attaque (calt, nouvelle déclaration `DEBUT_DE_MOT`). Les autres lettres gardent leur attaque, comme à l'école.
5. **Bouts ronds partout** ; **pointes arrondies** en haut des fûts (l'entrée monte jusqu'au sommet, la plume repart du
   même point : deux traits, un angle net dedans, rond dehors) ; arches nées dans le fût ; **boucles** aux montantes
   (b f h k l, croisées au-dessus de la hauteur d'x pour ne pas traverser la panse du b ni l'arche du h) et aux jambages
   (g j y, qui recroisent le fût sur la ligne) ; jambage ouvert à droite pour q et f ; p = fût à jambage + arche du n.
6. **Capitales** : des romaines écrites à la même plume ronde, penchées, aux mêmes panses ; elles ne se lient pas (la
   minuscule qui suit prend sa forme de début de mot si c'est une panse, garde son attaque sinon).
7. Point : un disque de 1,25 trait ; virgule et guillemets : un seul trait qui part du point (large comme lui) et
   s'affine en tournant (règle 9 bis). Signes sur l'axe des chiffres (règle 27), trait d'union bas après une minuscule.

Jeu : les 143 caractères du jeu commun (contrôle JEU), 213 glyphes construits (142 dessinés + composés), dont 50
formes « .haute » (lettres accentuées comprises) et 14 formes « .debut ».

## 3. Ce que j'ai ajouté

### Fichiers nouveaux
| Fichier | Rôle |
|---|---|
| `forge/attachee.py` | les recettes de la base : plume ronde à bouts ronds (`capsule`, `Chemin` : gestes en cubiques d'Hermite), liaisons (`depart_bas`, `depart_haut`, `fut`, `panse`, `sortie_*`, boucles), minuscules dans trois formes d'entrée, capitales, chiffres, signes, accents ; déclarations `APRES`, `DEBUT_DE_MOT`, `LIEES`, `COMPOSITES` (+ `.haute`, `.debut`), `OUVERTURES`, `MOTS_JOINTS` |
| `forge/sarment.json` | le style de la base (police Sarment), `usage` titrage, `mots` du chantier |
| `forge/liaisons.py` | vérifie sur la police CONSTRUITE que chaque paire de minuscules se lie sans trou ni marche (HarfBuzz, calt compris) ; appelé par `joints.py` ; planche en grand |
| `forge/polices/alpha-test/Sarment[wght].ttf`, `.woff2` | la police de démonstration |
| `NOTES-attachee.md` | ce fichier |

### Clés de style (lues par `attachee.py`)
`inclinaison` (pente de dessin, degrés, appliquée au squelette ; s'ajoute à l'axe `slnt` s'il y en a un),
`liaison_angle` (angle de la droite de liaison basse, espace droit), `liaison_arrivee` (angle d'arrivée de l'entrée sur
la pointe d'un fût), `ecart_pont` (blanc entre le bord droit d'un o et le premier trait d'une forme « .haute », en x),
`espace` (chasse de l'espace, sans la part qui suit le trait), `dot` (diamètre du point, en traits). Les clés communes
(`squareness`, `w_ref`, `weights`, `formes_voulues`…) gardent leur sens.

### Déclarations de module (nouvelles)
- `LIEES(gauche, droite)` → vrai si les deux glyphes se lient (sortie et entrée à la même hauteur). build.py ne crène
  pas ces paires ; check.py ne les compte pas comme des lettres qui se touchent.
- `DEBUT_DE_MOT = ("lettres du mot", [(glyphe, forme de début), …])` : la forme est posée quand AUCUNE de ces lettres
  ne précède. Écrit dans `calt` après `APRES` : `ignore sub @mot a'; sub a' by a.debut;`.
- `COMPOSITES` accepte un code Unicode `None` : une lettre accentuée posée par substitution (`eacute.haute`).

### Crochets dans les fichiers partagés
| Fichier | Changement | Effet sur les bases existantes |
|---|---|---|
| `build.py` `spacing` | une chasse dessinée (`g.width`) garde l'axe d'accent de la recette (`ax=g.ax` au lieu de `None`) | aucun : seule l'espace avait une chasse dessinée, sans axe |
| `build.py` `assemble` | `uni=[uni] if uni else []` | aucun (tous leurs composés ont un code) |
| `build.py` `family` | les paires `LIEES` ne sont pas crénées (3 lignes) | aucun (aucune base ne déclare `LIEES`) |
| `build.py` | `debut_de_mot()`, et dans `features_fea` / `cotes` / la ligne « substitutions » | aucun sans `DEBUT_DE_MOT` |
| `check.py` CONTACT, SERRÉ | une paire `LIEES` est sautée | aucun |
| `check.py` BLANCS | inclinaison des jambes du M mesurée hors `inclinaison` ; m et w sautés si `LIEES` | aucun (`inclinaison` = 0, pas de `LIEES`) |
| `check.py` ÉPAISSEUR, ÉQUILIBRE | le o sauté si `LIEES` (il porte son entrée et son pont) ; l'axe attendu d'une ronde tient compte d'`inclinaison` | aucun |
| `joints.py` | appelle `liaisons.verifier` (section LIAISONS) et conclut aussi quand la police n'a que des liaisons | aucun : `liaisons` rend `None` pour une police non attachée |
| `nouveau.py` | `BASES['attachee']` | une base de plus dans la liste |
| `tests.py` | 7 tests `test_attachee_*` avant `if __name__` | — |

Aucun changement dans `pen.py`, `style.py`, `gestes.py`, `glyphs.py` ni dans les autres recettes.

## 4. Preuves

- **LIVRABLE** : `python3 faire.py sarment.json` — « OK — aucune alerte », LIVRABLE, à toutes les graisses de 300 à
  700 (5 masters, fût 36 → 84), sur tout le jeu (143 caractères + 70 formes contextuelles). Fidélité ≤ 2,0 u.
- **joints.py / liaisons.py** : `python3 joints.py "forge/polices/alpha-test/Sarment[wght].ttf"` — 32 × 32 paires de
  minuscules (a–z, é è à ç ô œ), calt compris, à 300, 400 et 700 : 1 024 / 1 024 liées sans trou ni marche à chaque
  graisse ; épaisseur du trait à la jonction = le fût (35,5–36,0 u à 300, 47,9–48,0 à 400, 84,0–84,1 à 700).
- **check.py** sur les 7 styles des bases (sans, arpent, faste, sillage-texte, sillage-titre, roseau, encre) et les 19
  styles d'essai `essai-*.json` : « OK — aucune alerte » partout, sauf `essai-faste-gy` et `essai-faste-texte` (1 alerte
  RÉFÉRENCE sur « = », structure différente de la référence) : alerte **préexistante**, identique avec le code d'origine
  (HEAD) lancé à part, sans rapport avec ce chantier.
- **Bases existantes inchangées** : `empreinte.py --comparer` (empreinte écrite AVANT tout changement) sur sans, arpent,
  faste, sillage-texte, sillage-titre, roseau, encre : IDENTIQUE partout, contours, chasses et crénage, glyphe par
  glyphe, à tous les masters — « Aucun point n'a bougé ». En plus, Encre construite avant / après : les 18 autres
  tables du .ttf que `head` (qui porte la date) sont identiques octet pour octet, même ordre des glyphes.
- **tests.py** : 15/15 (les 8 tests existants et les 7 `test_attachee_*`).
- **Mise en forme** vérifiée avec HarfBuzz : « bonjour » → b o.haute n.haute j o u.haute r ; « a » → a.debut ; « Noé »
  → N o.debut eacute.haute ; « peut-être » → hyphen.bdc.
- **À l'œil**, en grand et en petit : « bonjour », « pâtisserie », « mariage », « Élise & Noé », « ouvert », avec et
  sans calt, toutes les paires liées, les hauteurs et la cohérence capitales / minuscules.

## 5. Texte prêt pour les guides, aide.py, les skills

### Guide 10 — nouvelle section, à placer après « Une forme à la demande »

```markdown
## Une écriture attachée : les liaisons (base `attachee`)

Dans une écriture attachée, ce n'est plus une paire qu'on joint : TOUTES les minuscules se lient. Le mécanisme est le
même (glyphes sans Unicode, `APRES`), mais le dessin part de la liaison.

- **Une seule droite de liaison.** Chaque minuscule entre et sort sur la même droite (hauteur `yj`, angle
  `liaison_angle`). La frontière entre deux lettres la coupe ; de part et d'autre, sur `Lj` unités, la sortie et
  l'entrée sont DROITES et se recouvrent de 2 e : le bout rond de chacune est caché dans l'autre. Règle : `Lj ≥ 2e + ½
  trait`, sinon un bout rond dépasse (une bosse). Une liaison courbe jusqu'à la frontière ne se recouvre jamais
  exactement : la couture se voit en gras.
- **Les chasses sont dessinées** (`g.width`) et les lettres liées ne se crénent pas : `LIEES(gauche, droite)` dans les
  recettes. Le crénage optique des autres paires (capitale + minuscule, minuscule + ponctuation) reste.
- **Les sorties hautes (b o v w r) : c'est la lettre SUIVANTE qui porte le pont** (forme « .haute », posée par `APRES`).
  b o v w r ne gardent qu'un court bout de pont au sommet : en fin de mot rien ne pend, et sans calt la liaison est
  coupée proprement au lieu de heurter l'entrée basse de la suivante. Le corps d'une forme « .haute » est dessiné plus
  à gauche (`Ctx.decale`) : sinon le pont fait un pas entier et se lit comme une barre posée sur les lettres.
- **Le début de mot** : `DEBUT_DE_MOT = ("lettres du mot", [("a", "a.debut"), …])` pose une forme quand AUCUNE lettre
  ne précède (`ignore sub @mot a'; sub a' by a.debut;`, dans calt, après `APRES`). Sarment l'emploie pour a c d g o q :
  dans le mot, la liaison monte près du sommet de leur panse ; en début de mot, la panse commence seule.
- **Un pont ne se pose pas sur les lettres.** Un pont à plat à la hauteur d'x se lit comme un trait barrant le mot
  (« b̄on ») : il redescend en douceur sous la hauteur d'x avant de tourner dans le premier trait. Une entrée qui épouse
  une panse arrive près de son sommet (l'entrée reste une seule courbe, la panse garde sa place) ; arrivée bas sur le
  flanc, elle colle la panse à la lettre d'avant (« ea », « ao » en gras).
- **Une lettre sort par son bord droit.** Le e et le c sortent par le bas à droite, pas par le bas au milieu : sinon
  leur flanc droit déborde de la chasse et touche la lettre suivante.
- **Vérifier** : `python3 joints.py police.ttf` appelle `liaisons.py` dès que deux n se touchent : pour chaque paire de
  minuscules, mise en forme par HarfBuzz (calt compris), à chaque graisse, le point de jonction (le centre du
  recouvrement, le même pour toutes les liaisons basses), puis les bords des deux traits en travers de la liaison :
  ils coïncident (au moins d'un côté : l'autre peut longer un autre trait de la lettre), et la liaison ne s'interrompt
  pas. `python3 liaisons.py police.ttf planche.png` dessine en grand les paires en défaut.
- **Les limites** : voir ci-dessous (interlettrage, logiciels sans calt).
```

### Guide 06 — lignes à ajouter au tableau des alertes

```markdown
| LIAISONS (joints.py) | écriture attachée : deux minuscules ne se rejoignent pas (TROU) ou se rejoignent décalées (MARCHE) | une chasse qui ne tombe pas sur la droite de liaison ; une entrée ou une sortie qui n'est pas droite sur `Lj` ; une forme « .haute » non posée | finir chaque sortie et commencer chaque entrée sur la droite de liaison (base `attachee` : `sortie_*`, `depart_*`) ; `python3 liaisons.py police.ttf planche.png` |
```

Et sous le tableau : « Écriture attachée (`LIEES` dans les recettes) : CONTACT et SERRÉ ne comptent pas les paires qui se
lient ; BLANCS ne lit pas m et w (leur entrée et leurs pointes sont là où il mesure) ; ÉPAISSEUR et ÉQUILIBRE ne lisent
pas le o (il porte son entrée et son pont) ; la pente de dessin (`inclinaison`) est déduite d'ÉQUILIBRE et des jambes
du M. Les recettes donnent leur table `OUVERTURES` (les minuscules se mesurent au milieu : leurs bords portent les
liaisons). »

### Guide 03 — tableau « Choisir la base »

```markdown
| écriture attachée, cursive : mariage, pâtisserie, cosmétique, enseigne, signature | `attachee` | plume ronde à bouts ronds, penchée ; les minuscules se lient (calt) ; titrage, 300-700 |
```

### aide.py — entrées de `REGLAGES`

```python
'inclinaison': ("pente de DESSIN en degrés, appliquée au squelette (les traits gardent leur épaisseur) ; s'ajoute à l'axe slnt", "10-16 pour une cursive ; ne pas mettre 0 sans redessiner les liaisons", 'attachee'),
'liaison_angle': ("angle de la droite de liaison basse (espace droit, avant la pente) : toutes les minuscules y entrent et en sortent", "60-72 ; plus bas = lettres plus larges, liaisons plus couchées", 'attachee'),
'liaison_arrivee': ("angle sous lequel l'entrée arrive sur la pointe d'un fût", "40-60 ; plus bas = pointes plus ouvertes en gras, lettres plus larges", 'attachee'),
'ecart_pont': ("blanc entre le bord droit d'un o et le premier trait de la lettre qui reçoit le pont, en part de x", "0.22-0.32", 'attachee'),
'espace': ("chasse de l'espace, hors la part qui suit le trait", "300-360 : une écriture attachée a besoin de mots bien séparés (sorties et attaques entrent dans l'espace)", 'attachee'),
```
Et ajouter `attachee` aux modules de `squareness`, `squareness_uc`, `dot`, `cap_ratio`.

### Skill font-forge — tableau des bases (§ 1) et « Où trouver quoi » (§ 2)

```markdown
| écriture attachée, cursive : mariage, pâtisserie, cosmétique, enseigne, signature | `attachee` |
```
```markdown
| une écriture attachée (cursive) : les liaisons, les ponts après b o v w r, les débuts de mot ; vérifier qu'elles se lient | base `attachee` ; `guides/10-joints-et-variantes-contextuelles.md`, « Une écriture attachée » ; `python3 joints.py police.ttf` (section LIAISONS), `python3 liaisons.py police.ttf planche.png` |
```
Et dans le texte d'introduction : « sept bases complètes » au lieu de « six » ; la liste des polices de la forge
(§ 3, garde-fous) gagne Sarment.

### Skill font-forge-drawing-rules — « Ce que chaque outil impose »

```markdown
| plume ronde attachée (cursive) | trait constant, bouts ronds ; UNE droite de liaison pour toutes les minuscules, droite et recouvrante de part et d'autre de la frontière ; pointes arrondies en haut des fûts (deux traits qui partent d'un même point) ; un pont ne se pose pas sur les lettres : il redescend sous la hauteur d'x ; une entrée épouse une panse près de son sommet ; une lettre sort par son bord droit ; boucles des montantes croisées au-dessus de la hauteur d'x |
```

### Skill font-forge-qa — tableau des alertes

```markdown
| LIAISONS (joints.py) | écriture attachée : une paire ne se lie pas (TROU) ou se lie décalée (MARCHE) | sortie ou entrée hors de la droite de liaison, partie droite trop courte, forme « .haute » ou « .debut » non posée | `python3 liaisons.py police.ttf planche.png` : regarder la paire en grand ; finir chaque sortie, commencer chaque entrée sur la droite de liaison |
```

### generate-font — liste des bases (où l'outil se choisit)

« écriture attachée (cursive à la plume ronde, minuscules liées) : base `attachee` — faire-part, pâtisserie, enseigne
peinte, signature, cosmétique. À ne pas confondre avec `calame` (plume plate, lettres séparées) ni `pinceau`. »

### forge/README.md — « Les fichiers » et une section

```markdown
- `attachee.py`, `sarment.json`, `liaisons.py` : la base « écriture attachée » (police Sarment) et la vérification de
  ses liaisons sur la police construite (appelée par `joints.py`).
```
Section : reprendre le § 2 ci-dessus (la charte) et les « pièges » du § 6.

### forge/polices/README.md — tableau alpha-test

```markdown
| Sarment | `sarment.json` | attachee (plume ronde, écriture attachée) | wght 300–700 | 213 (50 formes « .haute », 14 « .debut ») |
```

## 6. CHANGELOG

```markdown
- **Une septième base : l'écriture attachée** (`attachee`, police Sarment) — une cursive monoligne à la plume ronde,
  penchée, dont les minuscules se lient : une seule droite de liaison, droite et recouvrante de part et d'autre de la
  frontière (le bout rond de chaque lettre est caché dans l'autre, à toutes les graisses), chasses dessinées et pas de
  crénage entre lettres liées (`LIEES`) ; pont posé par la lettre qui suit b o v w r (forme « .haute », calt) ; formes
  de début de mot pour a c d g o q (`DEBUT_DE_MOT`, nouvelle déclaration de `build.py`). LIVRABLE de 300 à 700.
- **`liaisons.py`** (appelé par `joints.py`) : sur la police construite, chaque paire de minuscules se lie-t-elle sans
  trou ni marche ? Point de jonction mesuré, bords des deux traits comparés en travers de la liaison.
- **`check.py`** : une écriture attachée (`LIEES`) n'est pas accusée de lettres qui se touchent (CONTACT, SERRÉ) ;
  ÉQUILIBRE et les jambes du M tiennent compte d'une pente de dessin (`inclinaison`). Sans effet sur les autres bases
  (empreinte identique, mêmes contrôles).
- **`build.py`** : un composé peut n'avoir pas de code Unicode (lettre accentuée posée par substitution) ; une chasse
  dessinée garde l'axe des accents de sa recette.
```

## 7. Les limites

- **Interlettrage** : avec un `letter-spacing` non nul, les lettres s'écartent et chaque liaison se coupe (on voit les
  bouts ronds). Une écriture attachée ne s'interlettre pas ; un titre « aéré » se fait en changeant de corps.
- **Logiciels qui ignorent calt** (Word par défaut, certains champs de saisie, d'anciens logiciels) : après b o v w r la
  liaison est coupée (la lettre suivante garde son entrée basse, rien ne se heurte : le crénage écarte la paire), et
  les panses de début de mot gardent leur attaque. Le texte reste lisible et lié partout ailleurs.
- **Justification et césure** : un mot justifié ne doit pas être étiré par l'espacement des lettres (même effet que
  l'interlettrage) ; une césure laisse la sortie du dernier fragment en l'air (normal en écriture).
- **Capitales** : romaines à la même plume, sans boucles ni paraphes ; elles ne se lient pas. C'est la première piste
  d'écart pour une police tirée de cette base (des capitales cursives, une attaque bouclée).
- **Pas de ligatures** ni de formes de fin de mot pour les sorties basses (la sortie d'une fin de mot est le délié
  naturel de l'écriture) ; pas de variantes de lettres (`VARIANTES` vide : r et s ont une seule forme).
- **Gras** : à 700 (fût de 84 u, 0,2 x), les pointes et la bouche du e s'empâtent ; c'est un gras d'enseigne, pas de
  texte. La graisse maximale du dessin est 88 u (`check.py --limite`, le jambage du j cède).
- **Chiffres et signes** : ceux d'une linéale penchée à la même plume, pas de chiffres « écrits » ; pas de `§ ÷ ™`.
- **joints.py, section LIAISONS** : elle reconnaît une écriture attachée à « nn » qui se touche, mesure les paires de
  a–z et de é è à ç ô œ (pas toutes les lettres accentuées), aux graisses mini, défaut et maxi.
- **`aide.py`** ne documente pas encore les nouvelles clés (texte prêt au § 5) ; `nuancier.py` ne propose pas la base.
- **Formes les plus faibles** : le s après b o v w r (« rs », « os ») — le pont doit redescendre sur la pointe du s, la
  liaison est juste mais la forme est la moins naturelle du jeu ; à revoir à l'œil dans une police dérivée.
- **Ponctuation après b o v w r** : la sortie haute, à hauteur d'x, laisse un blanc avant la virgule et le point ; le crénage le
  réduit (−25 à −35 u) mais le plancher de contact l'arrête, « bravo, » reste un peu lâche.
- **Petit corps** : hauteur d'x de 420 sur 1 000 (petite, comme toute écriture) : à 14 px le texte se lit mais paraît
  petit ; c'est une base de titrage, pas de texte courant.
- **`joints.py AVANT APRES`** n'est pas l'outil pour prouver qu'une police n'a pas bougé : il compare les formes avec
  et sans features ; c'est `empreinte.py --comparer` qui fait foi.
