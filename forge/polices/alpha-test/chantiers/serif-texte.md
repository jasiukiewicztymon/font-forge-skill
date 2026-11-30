# Base « serif-texte » — une garalde à la plume biaise (notes de fusion)

> Journal du chantier, tel qu'il a été rendu à la fusion (le fichier s'appelait `NOTES-serif-texte.md`, à la racine du
> dépôt). Son texte prêt à intégrer est maintenant dans les guides, les skills, `aide.py`, le README de la forge et le
> CHANGELOG (v0.3-alpha). Les principales images de preuve sont gardées dans `images/serif-texte/` : `01-epreuve.png`, `04-outil-plume-biaise.png`, `05-coherence.png`, `07-texte-courant-compare.png`, `10-elzeviriens-grand.png`. La remarque sur `stress` (§ 3) a été corrigée à la fusion : aide.py le décrit comme l'exposant qu'il est,
> et les directions garalde, géorgien et sérif d'édition de nuancier.py partent de cette base.

Chantier : une nouvelle base de la forge, le **sérif de texte** (une garalde dans l'esprit de Garamond ou de Sabon),
pour les livres, les sites et le texte long. Police de démonstration : **Lutrin** (le pupitre qui tient le livre
ouvert ; nom choisi pour l'essai, pas celui d'une police connue à ma connaissance).

## 1. Ce qui a été ajouté

### Fichiers nouveaux

| Fichier | Rôle |
|---|---|
| `forge/garalde.py` | les recettes de la base `serif-texte` : l'outil (plume biaise, congés, têtes en biais) et l'alphabet complet |
| `forge/lutrin.json` | le style de la base, et la police de démonstration Lutrin (usage « texte », `wght` 300–700) |
| `forge/essai-lutrin-variantes.json` | style d'essai : les variantes (a un étage, g simple, y à queue courbe, 0 pointé, 7 barré) |
| `forge/polices/alpha-test/Lutrin[wght].ttf`, `.woff2` | la police construite (159 glyphes : les 145 caractères des autres bases + 10 elzéviriens ; `onum`) |
| `NOTES-serif-texte.md` | ce fichier |

`garalde.py` importe `serif.py` (Ctx, SGlyph, `tangent_angle`, `tangent_slope`) et `glyphs.py` (COMPOSITES,
`s_geometry`, `_diag_geom`, `angle_tangente`) sans les modifier.

### L'outil : la plume biaise (dans `garalde.py`)

- **Les rondes** : `contre_forme(ov, rot, S, H | appuis, ci)` et la classe `Double`. Le DEHORS est un ovale droit et
  exact (celui des autres bases, `pen._quadrant`) ; le DEDANS, la contre-forme, est un ovale de même tension **penché
  de l'angle de la plume** (`biais`, 11° ; moins pour une ronde étroite ou plate : `biais × min(Rx/Ry, Ry/Rx)`). Ses
  deux rayons sont cherchés par Newton (pas bornés) pour que le trait vaille **exactement** S au plus plein et H au plus
  délié (fonction d'appui tabulée de l'ovale de la forge, `appui`). Ou bien, pour une ronde qui entre dans un fût ou
  qui en part, pour que le dedans touche deux tangentes données (`appuis`) : il arrive alors sur le bord du fût. Une
  ronde impossible lève une erreur (plutôt qu'une forme fausse). Résultat : plein vers 2 h et 8 h, délié en haut à
  gauche et en bas à droite ; les deux bords restent des ovales à toutes les graisses.
- `TGlyph.rails(fR, fL, n, c0, c1, hide, closed)` : un trait courbe donné par ses deux bords (ajustés par n cubiques,
  mêmes tangentes aux bouts, même point au milieu), avec des coupes droites (`c0`, `c1`) où chaque bord file dans sa
  tangente — c'est ainsi qu'une ronde entre dans un fût. Il rend un objet compatible avec `SGlyph.ball` (gouttes) et
  les bouts cachés. `ronde(D, a0, a1, b0, b1, …)` en tire un arc d'un `Double` ; `panse(D)` une panse fermée.
- **Les traits droits** gardent la graisse de leur rôle (fût et descente pleins, barre et montée déliées), comme
  `serif.py`. Les crochets (f t j, queue du y, J, U) et les traits à inflexion (s S 2 3 5 ? @ &) restent ceux de
  `serif.py` (loi par cardinaux), adaptés.
- **Congés** : `conge(Cn, u0, d0, u1, d1)` — un congé creux dans l'angle de deux bords, tangent aux deux ; `serif`
  (fûts) et `dserif` (diagonales, biais compris) le posent de chaque côté où l'empattement dépasse (règle 39).
- **Tête en biais** : `tete(x0, x1, y1)` — le haut d'un fût du bas de casse coupé dans la pente `tete` (24°), prolongé
  à gauche en un coin raccordé par le même congé ; `vstem(..., head='l')` l'appelle pour le bas de casse.
- **Pourquoi pas le calame** (`gestes.Nib`) : tenu à 20–30°, le bec plat donne aux barres 0,39 à 0,64 du fût, aux
  montées « / » 0,75 à 0,82 et aux descentes 1,06 à 1,13 (mesuré avec `gestes.Nib.half`). C'est l'humanistique ; la
  garalde a rationalisé le contraste (montées et barres en délié) et n'a gardé de la plume que l'axe oblique des
  rondes et l'attaque en biais des fûts. Une première version « largeur selon la direction » (w = H + (S−H)·sin²(φ−biais),
  décalée du bord) donnait des contre-formes bosselées au plus gras : remplacée par les deux ovales.

### Clés du style (lues par `garalde.py`)

| Clé | Rôle | Valeur de Lutrin | Plage conseillée |
|---|---|---|---|
| `biais` | angle de la plume : la contre-forme des rondes penche d'autant | 11 | 0 (axe droit) – 14 (très penché) |
| `tete` | pente de la tête des fûts du bas de casse, en degrés | 24 | 15–30 |
| `serif_t` | épaisseur d'un empattement, en part du délié | 0.95 | 0.8–1.2 |
| `conge` | taille des congés (part du débord de l'empattement) | 1.0 | 0.6–1.4 ; 0 n'est pas prévu (prendre la base `serif`) |

Et, comme `serif.py` : `hair0`, `hair_k`, `hair_cap` (délié), `serif0`, `serif_k` (débord), `ball0`, `ball_k`
(gouttes), `roundness`, `roundness_uc`, `cap_ratio`, `w_ref`, `contrast` (à laisser à `true` : contrôle CONTRASTE).
`stress` n'est pas lu. Attributs du contexte : `C.reperes` (repères déclarés à `check.py`), `C.sb` (les quatre
unités d'approche : capitales et chiffres à 1,16 × le fût, au lieu de 1,32 — une police de texte), `C.sb_n`.

### Crochets dans les fichiers partagés

| Fichier | Changement |
|---|---|
| `forge/check.py` | REPÈRE lit aussi les repères que les recettes déclarent : `gm = guides+list(getattr(raw[m['name']][0], 'reperes', ()))` (2 lignes). Sert au bas des chiffres elzéviriens descendants (−0,42 x), qui n'est sur aucun repère de la forge. Sans `reperes`, rien ne change. |
| `forge/nouveau.py` | une entrée `'serif-texte'` dans `BASES` (style `lutrin.json`, outil, usage, écarts possibles) |
| `forge/tests.py` | 7 tests `test_serif_texte_*`, juste avant `if __name__` |

Rien dans `pen.py`, `build.py`, `style.py`, `aide.py`, les guides, les skills, `README.md`, `CHANGELOG.md`.

### Choix de dessin (la charte de la base)

- **Fins des courbes ouvertes** : goutte en haut et aux chiffres (a c f g j r s y 2 3 5 6 9 ?) ; coupe d'équerre et
  déliée en bas du c et du e (vers 5 h, là où la plume est déliée) ; coupe nette au bout des capitales (C G S €).
- **Têtes et pieds des fûts** : bas de casse, tête en biais à 24° et empattement en congé au pied ; capitales,
  empattements en congé en haut et en bas ; q et a sans tête (elle tomberait dans le délié de la panse), b sans pied.
- **Angles intérieurs** : vifs partout (E F L T Z z 2 4 5 7).
- **Diagonales** : montée « / » en délié, descente en plein, empattements en congé qui suivent leur bord.
- **Rondes** : dehors droit, contre-forme penchée de 11° (o c e b d p q a g O C G D Q 0 6 8 9 %, panses de D P R B).
- **Point** rond, un peu plus large que le fût ; virgule et guillemets à partir du point.
- **Proportions** : x 440, capitales 650, ascendantes 720 (plus hautes que les capitales), descendantes −230 ;
  capitales romaines (encre : O ≈ 1,0 cap, M ≈ 1,2 cap ; E ≈ 0,6, S ≈ 0,65 cap ; F L B P étroites) ; a et g à deux étages ; e à barre droite, haute
  (œil petit) ; chiffres alignés à la hauteur des capitales, elzéviriens à la demande.
- **Graisses** : fût 64 / 82 / 98 / 114 / 130 u pour 300–700 ; délié 31 → 46 u ; graisse maximale du dessin : 140 u
  (`check.py --limite` : à 142 u, c'est l'ouverture du 3 qui cède).

### La hauteur des signes (skill font-forge-signs § 3 et § 4)

Personne à qui poser les questions : j'ai choisi les pratiques admises pour une police de livre et de site, mesurées
sur trois sérifs de texte (`hauteurs.py` : EB Garamond, Liberation Serif, Caladea).

- **§ 3 (une seule pratique)** appliqué : un seul axe pour + − = × ; - – — à la même hauteur ; « : ; » sur la ligne,
  point haut à la hauteur d'x ; ° en haut des chiffres ; « » centrés sur la hauteur d'x (52 %).
- **4.1 Axe des signes mathématiques : option b, 0,44 cap** (286 u). Les chiffres sont alignés par défaut (des prix,
  des dates), mais le texte est surtout en minuscules : un peu sous le milieu des chiffres est le compromis de
  Microsoft et de Caladea (0,43). EB Garamond est plus bas (c, 0,36–0,39), Liberation au milieu (a, 0,51).
- **4.2 Tirets : option a**, - – — à 0,53 x (234 u), comme les trois références (0,51–0,55 x). Pas de `hyphen.bdc`
  ni d'`APRES` : avec une seule hauteur, le trait d'union n'a pas à redescendre après une minuscule. (Les autres bases
  centrent les tirets sur les chiffres ; le skill signale que c'est une question, pas une règle.)
- **4.3 Deux-points : option a** (forme standard) : une police de livre n'affiche pas d'horaires en série.
- **4.4 Point médian : option a**, à la hauteur du trait d'union (écriture inclusive, catalan), comme EB Garamond.
- **4.5 Parenthèses** : de l'ascendante aux deux tiers de la descendante (comme EB Garamond) ; **barre oblique qui
  descend** (b), comme EB Garamond et Caladea.
- **4.6 Guillemets anglais : option a**, en haut des capitales (650), comme Caladea et Liberation ; l'ascendante
  (720) est nettement plus haute.
- Le **#** n'est pas un opérateur : ses barres sont centrées sur lui-même (0,5 cap), pas sur l'axe des signes.

## 2. Preuves

- `python3 faire.py lutrin.json` → **LIVRABLE : aucun contrôle en alerte** (5 masters, 300–700, contrôles à 9
  graisses ; CONFUSION, CONTRASTE, ÉQUILIBRE, GOUTTE, FAUX POINT, SIGNES, ESPACE compris). Fidélité : 1,1 u au plus (g).
- `check.py` → « OK — aucune alerte » sur les 8 styles de bases (sans, arpent, faste, sillage-texte, sillage-titre,
  encre, roseau, lutrin), sur `essai-lutrin-variantes.json` et sur un essai « 0 barré ». Sur les styles d'essai des
  autres bases : OK, sauf `essai-faste-gy.json` et `essai-faste-texte.json` (RÉFÉRENCE sur `=`), **déjà présent avant
  mon changement** (vérifié avec le `check.py` de HEAD).
- `python3 tests.py` → tous les tests passent (15/15 : les 8 d'avant et 7 nouveaux).
- **Les bases existantes n'ont pas bougé** : `empreinte.py --ecrire` avant tout changement, `--comparer` après →
  « IDENTIQUE » pour sans, arpent, faste, sillage-texte, sillage-titre, roseau, encre (contours, chasses et crénage,
  à tous les masters) : « Aucun point n'a bougé. » Les variantes ajoutées ensuite à `garalde.py` n'ont pas bougé la
  forme par défaut de Lutrin (empreinte identique avant / après, 804de2b9b103ccb8).
- Une police créée par `nouveau.py serif-texte "…"` : IDENTITÉ à 0 % et 0 lettre redessinée (la base est bien
  reconnue), et `faire.py` demande `usage` et `mots` comme pour les autres bases.
- **Texte courant** (`blancs.py`, à 400) : fût 82 u, blanc n-n 160 u (1,95 fût ; 0,36 x), espace 230 u ; références :
  Liberation Serif 149 u (1,84), Caladea 190 u (2,24), EB Garamond 179 u (2,56). Au plus gras : 147 u (1,13 fût),
  Liberation Bold 133 (0,94), Caladea Bold 171 (1,20). Largeur moyenne du bas de casse : 1,075 × x (EB Garamond 1,09,
  Caladea 1,00) ; à 20 px, un paragraphe se coupe aux mêmes endroits que dans Liberation Serif et Caladea.

Images (dans `/tmp/claude-0/-home-user-font-forge-skill/59eb9dfa-46fe-57b9-95a5-d7e77e6614f7/scratchpad/bases/serif-texte/`) :
`01-epreuve.png`, `02-epreuve-petit.png`, `03-epreuve-petit-en-grand-x2.png`, `04-outil-plume-biaise.png` (traits
au plus maigre et au plus gras), `05-coherence.png`, `06-hauteurs-des-signes.png`, `07-texte-courant-compare.png`
(Lutrin, Liberation Serif, Caladea, EB Garamond à 13, 16, 20 px), `08-texte-courant-gras.png`,
`09-elzeviriens-texte.png`, `10-elzeviriens-grand.png`, `11-faste-et-lutrin.png`, `12-blancs.txt`, `13-variantes.png`.

## 3. Texte prêt à reporter

### `skills/font-forge/SKILL.md` — table des bases (§ 1) et texte voisin

« six bases complètes » → « sept bases complètes ». Ligne à ajouter dans la table « Brief | Base » :

```
| livre, site, texte long, édition sobre ; sérif lisible de 9 à 14 pt | `serif-texte` |
```

Dans le § 3 (« Les six polices de la forge sont aussi les bases ») : ajouter Lutrin à la liste. Outils cités dans
la phrase d'ouverture : « (plume ronde, plume à contraste, plume biaise, pinceau, calame) ».

### `skills/font-forge-drawing-rules/SKILL.md` — tableau « Ce que chaque outil impose »

```
| plume biaise (sérif de texte) | les rondes ont un dehors droit et une contre-forme penchée de l'angle de la plume : plein vers 2 h et 8 h, délié en haut à gauche et en bas à droite, la même pente pour toutes les rondes (o c e b d p q a g O C G D Q 0 6 8 9) ; les traits droits ont la graisse de leur rôle (montée et barre déliées, même si la plume les ferait plus pleines) ; une ronde qui part d'un fût s'y appuie, une ronde qui y entre en prend la graisse ; chaque empattement est raccordé par un congé creux qui suit le bord du trait, diagonale comprise ; la tête des fûts du bas de casse est coupée dans la pente de l'attaque ; goutte en haut des courbes ouvertes, coupe déliée en bas |
```

### `skills/generate-font/SKILL.md` — quand proposer cette base

« Proposer `serif-texte` dès que la police doit se LIRE longtemps avec des empattements : un livre, un journal, le
texte d'un site, une revue, un rapport ; ou un ton « classique, littéraire, cultivé, institutionnel ». Le contraste
modéré et l'axe oblique tiennent à 9–14 pt. Pour des titres de luxe à fort contraste, `serif` (didone) ; pour une
écriture visible, `calame` ; pour du texte sans empattement, `course` ou `sans`. Si la personne hésite entre une
garalde et une didone, montrer les deux (`nuancier.py`, univers luxe / londres / édition). »

Dans `forge/nuancier.py` (non modifié ici, pour la fusion) : ajouter `'serif-texte': 'lutrin.json'` à `BASES`, et
faire pointer les directions `garalde`, `georgien`, `serif-edition` sur cette base, par exemple
`('garalde', "contraste doux, axe incliné", 'serif-texte', {'biais': 11.0, 'xh': 440}, …)`. Remarque : dans ces
presets, `'stress': 12.0` sur la base `serif` ne penche PAS l'axe : `stress` est l'exposant de la loi de largeur de
`serif.py` (`p`), pas un angle ; `aide.py` le décrit pourtant comme « inclinaison de l'axe des rondes ». Une valeur
de 12 rend le contraste très abrupt. À corriger à part (hors de ce chantier).

### `forge/aide.py` — dictionnaire `REGLAGES`

```python
    'biais': ("angle de la plume : la contre-forme des rondes penche d'autant (plein vers 2 h et 8 h)", "0-14 ; 0 = axe droit, 11 = garalde, 14 = très penché", 'garalde'),
    'tete': ("pente de la tête en biais des fûts du bas de casse, en degrés", "15-30", 'garalde'),
    'serif_t': ("épaisseur d'un empattement, en part du délié", "0.8-1.2", 'garalde'),
    'conge': ("taille des congés qui raccordent les empattements aux traits", "0.6-1.4", 'garalde'),
```

et ajouter `garalde` à la colonne des modules de `hair0`, `hair_k`, `hair_cap`, `serif0`, `serif_k`, `ball0`,
`ball_k`, `roundness`, `roundness_uc`, `cap_ratio`, `contrast`.

### `forge/guides/03-reglages-et-signatures.md` — table « Le brief demande… »

```
| livre, site, texte long, édition sobre | `serif-texte` | une garalde : axe oblique, contraste modéré, empattements en congé, chiffres elzéviriens à la demande |
```

Et au § 3, point 3 « Le caractère global » : « …angles (`cut_angle`, `rise`, `head`, `nib_angle`, `biais`, `tete`) ».

### `forge/guides/04-modifier-une-recette.md`

- Vocabulaire commun, une ligne :
  `| ronde à la plume biaise | g.panse(contre_forme(ovale, C.th, S, H)) ; un arc : g.ronde(D, a0, a1) ; une ronde qui entre dans un fût : contre_forme(..., appuis=[(0, Rx-S), (90, Ry-H)]) | sérif de texte |`
- Les LARGEURS : « Sérif de texte : `Wo` (o), `Wc`, `We` (parts de `Wo`), `c_n`, `c_b`, `c_a`, `c_m` (contre-formes). »
- Les tables de variantes : ajouter la base `serif-texte` — a `deux-etages` (défaut) / `un-etage` (la panse et le fût
  du d) ; g **`deux-etages` par défaut** (œil et boucle fermée à la plume biaise, oreille à goutte, lien tangent à la
  boucle) / `simple` (la panse du q, crochet à goutte) ; y `queue-droite` / `queue-courbe` (le crochet du j) ; 0
  `plein` / `barre` / `pointe` ; 7 `simple` / `barre`. Corriger « Le g — partout la forme par défaut est `simple` »
  en « … sauf `serif-texte` (deux étages, comme les garaldes) ».
- Point : « `g.dot(cx, cy, rayon)` (sans, sérif, sérif de texte) ».

### `forge/guides/07-graisses-et-approche.md`

Dernier paragraphe : « Trois bases fixent elles-mêmes leurs unités d'approche… » → quatre : « … sérif (`C.sb_n`),
sérif de texte (`C.sb`, capitales et chiffres à 1,16 × le fût) ».

### `forge/guides/10-joints-et-variantes-contextuelles.md` — « Une forme à la demande »

« La base `serif-texte` déclare déjà `onum` : ses chiffres sont dessinés dans un cadre (bas, hauteur), une seule
recette pour les deux jeux — 0 1 2 à la hauteur d'x, 6 8 à la capitale, 3 4 5 7 9 sous la ligne (−0,42 x), avec le
trait du bas de casse. Le bas des descendants n'est sur aucun repère de la forge : les recettes le déclarent
(`C.reperes`), `check.py` le lit (REPÈRE). »

### `forge/README.md` — une section « Septième style : un sérif de texte (`garalde.py`, `lutrin.json`) »

Reprendre le § 1 ci-dessus (l'outil, pourquoi pas le calame, la contre-forme cherchée par Newton, les congés, la tête
en biais), la hauteur des signes, et « ce qui a été appris en route » :
- une largeur réglée selon la direction du trait, décalée du bord, gondole au plus gras (le bord intérieur se replie
  là où la largeur change vite) ; deux ovales, l'un penché, ne gondolent jamais ;
- une contre-forme penchée de 11° dans une ronde étroite (le 0) ou plate (la boucle du g) n'a pas de solution : la
  pente se réduit avec le rapport des rayons ;
- une ronde qui part d'un fût s'y APPUIE : son dedans touche le bord du fût 5 u en deçà ; sinon ses bouts cachés
  sortent du fût (alerte BOUT CACHÉ) ou la panse a un « talon » dans la contre-forme ;
- une police de texte se compare à des références sur le même paragraphe et au même corps (`blancs.py`, et un
  paragraphe à 13, 16, 20 px) : la première version composait 13 % plus large que Caladea.

### `forge/polices/README.md` — table alpha-test

```
| Lutrin | `lutrin.json` | serif-texte (plume biaise) | wght 300–700, `onum` | 159 (145 caractères + 10 elzéviriens à la demande) |
```

## 4. Lignes de CHANGELOG

```
- **Base `serif-texte` : un sérif de texte, une garalde** (`garalde.py`, style et police de démonstration Lutrin,
  `wght` 300–700). Un outil : la plume biaise — le dehors des rondes est un ovale droit, la contre-forme un ovale
  penché de l'angle de la plume, cherché pour que le trait vaille exactement le plein et le délié ; les traits droits
  ont la graisse de leur rôle. Empattements raccordés par un congé creux qui suit le bord du trait (règle 39), têtes
  du bas de casse en biais, gouttes, a et g à deux étages, proportions anciennes, chiffres alignés et elzéviriens à la
  demande (`onum`), variantes a g y 0 7. LIVRABLE ; comparée sur un paragraphe à Liberation Serif, Caladea et
  EB Garamond (`blancs.py`).
- **`check.py`** : REPÈRE lit les repères que les recettes déclarent (`C.reperes`) — le bas des chiffres elzéviriens.
- **`nouveau.py`** : la base `serif-texte`. **`tests.py`** : sept tests (contre-forme exacte et axe oblique, dehors
  droit, congés tangents et creux, elzéviriens et repères, hauteur des signes, variantes, dents et amplitude du e).
```

## 5. Limites

- **Pas d'italique** (hors sujet) ni de pente ; pas de petites capitales, pas de ligatures (fi, fl : le f et le i se
  tiennent à distance par le crénage), pas de chiffres tabulaires elzéviriens (les alignés deviennent tabulaires
  avec `"tabular_figures": true`).
- **Jeu de caractères** : celui des autres bases (145 caractères : latin de base, français, `& @ % # × − €`) ; pas de
  `hyphen.bdc` (une seule hauteur de tirets, voir 4.2).
- **Les crochets et les traits à inflexion** (f t j J U, s S 2 3 5 ?, @ &) gardent l'axe vertical de `serif.py` : leur
  contraste est par cardinaux, pas par la contre-forme penchée. À l'œil c'est discret en texte ; en très grand, le s et
  le S sont moins « garalde » que le o.
- **La queue du Q** est un délié droit qui s'épaissit, pas la queue en vague des garaldes ; le **R** a une jambe droite ;
  le **g** à deux étages tient jusqu'au plus gras mais son œil devient étroit en 700 ; le **lien** du g est un trait
  libre (une cubique), pas un arc de la boucle.
- **Proportions entre maigre et gras** (`proportions.py`) : le 3 et le € dérivent de 4,6 à 4,9 % ; F, L, J, 4 changent
  d'amplitude (barres et empattements qui s'allongent) — repris de `serif.py`, non retouché.
- **Approche** : relevée à l'œil et sur trois références, pas paire par paire ; Q+j et q+j se frôlent (6 à 22 u).
- **Hinting** : aucun (comme les autres bases) ; à 13–14 px sous Windows, le délié de 35 u peut s'éclaircir.
- **La police de démonstration** est un essai de la base, pas une police finie : elle sert de point de départ
  (`python3 nouveau.py serif-texte "Nom"`), et une police tirée de cette base doit s'en distinguer par ses signatures.
