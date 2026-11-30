# Notes — l'outil à largeur variable (`profil.py`) et la base « incise » (Linteau)

> Journal du chantier, tel qu'il a été rendu à la fusion (le fichier s'appelait `NOTES-incise.md`, à la racine du
> dépôt). Son texte prêt à intégrer est maintenant dans les guides, les skills, `aide.py`, le README de la forge et le
> CHANGELOG (v0.3-alpha). Les principales images de preuve sont gardées dans `images/incise/` : `01-epreuve.png`, `03-coherence.png`, `05-grand.png`, `10-chiffres-signes-grand.png`, `12-evasement-0-05-1.png`, `13-sans-contre-incise.png`. La règle proposée garde son numéro : 43.

Chantier : un outil dont la largeur change LE LONG du trait — plus fin au milieu, évasé vers ses bouts, bouts coupés
net en léger creux —, réglé par une clé (`evase`, de 0 à 1, nul à 0), et une base qui s'en sert, avec un alphabet
complet : la base `incise`, police de démonstration **Linteau**.

## 1. Ce qui est ajouté

### Fichiers nouveaux

| Fichier | Rôle |
|---|---|
| `forge/profil.py` | L'OUTIL, indépendant de toute recette : `Profil` (la loi w(t) et ses réglages), `trait(segs, w, prof, …)` (tracer un trait au profil sur n'importe quel squelette de segments droits et de cubiques), `bords_croises(tr)` (la règle 37 vérifiée), `Ligne` (la géométrie RÉELLE d'un trait droit tracé : axe, vrais coins, vrais bords), `outiller(Classe)` (une classe de glyphe à l'interface de `glyphs.Glyph` dont `seg stem bar diag zig band stroke` tracent au profil, plus `point()`). |
| `forge/incise.py` | Les recettes de la base `incise` : squelettes, proportions et variantes de la base `sans` (`glyphs.py`), annotés trait par trait (bouts libres, coins, bords sur un repère), le point et la virgule au profil, les bras du Y posés sur les vrais bords du fût. `VARIANTES`, `APRES`, `COMPOSITES` repris de `glyphs.py` (mêmes formes, mêmes noms). |
| `forge/linteau.json` | Le style de la base et de sa police de démonstration : famille **Linteau**, `"recipes": "incise"`, wght 300–700 (trait 50 → 122 u), usage titrage, pas de pente. |
| `forge/polices/alpha-test/Linteau[wght].ttf`, `.woff2` | La police construite (`faire.py linteau.json`, LIVRABLE). |
| `NOTES-incise.md` | Ce fichier. |

### La loi (en tête de `profil.py`)

Pour une largeur nominale w (la graisse) et un évasement e :

- taille (le plus fin d'un trait droit) : w_m = w·(1 − e·m) ; bout libre : w_b = w·(1 + e·b) ; bout tenu : w_m ;
- trait droit, de la taille (x = 0) à un bout libre (x = 1) : w(x) = w_m + (w_b − w_m)·x^p — une trompe, sans
  inflexion. Libre à ses deux bouts (fût du H) : taille au milieu ; libre à un bout (fût du T, bras du Y) : taille au
  bout tenu ; tenu à ses deux bouts (barre du H, du e, du A, diagonale du N, du M, du Z) : une liaison, à la taille ;
  partie droite d'un trait courbe qui finit par un bout libre (fût de droite du n, du u, hampe du j) : taille au
  raccord avec la courbe ;
- courbe : trait constant ; près d'un bout libre, w(s) = w + (w_b' − w)·(1 − s/ℓ)^p sur les `evase_angle` derniers
  degrés du tournant, w_b' étant réduit du côté creux du virage (`evase_dedans`) ; une courbe qui naît d'un trait (bout
  tenu ou raccord avec une partie droite creusée) part de w_m et rejoint w en 3u² − 2u³ sur 2 × `evase_angle` ;
- bout libre coupé en creux : flèche = `creux` × la largeur du bout ; bout tenu coupé droit ;
- les anneaux fermés (o O 0 8 °, % ) n'ont pas de bout : trait constant.

Avec m = 0,15, b = 0,30, p = 2, un fût libre à ses deux bouts vaut w en moyenne (la graisse ne bouge pas quand
l'évasement monte). À e = 0, tout trait est constant. Toutes les cotes sont linéaires en w ; la structure des points ne
dépend que du squelette et des bouts déclarés.

### Clés du style (lues par `profil.Profil.du_style`)

| Clé | Défaut | Ce qu'elle change | Plage conseillée |
|---|---|---|---|
| `evase` | 0,5 | l'évasement : 0 = trait constant (plume ronde), 0,5 = se voit en grand et disparaît en petit, 1 = fort (affiche) | 0–1 |
| `evase_taille` | 0,15 | de combien le milieu d'un trait droit s'amincit, en part du trait, à évasement 1 | laisser (avec `evase_bout` = 2 × `evase_taille`, la graisse moyenne ne bouge pas) |
| `evase_bout` | 0,30 | de combien un bout libre s'élargit, en part du trait, à évasement 1 | 0,2–0,4 |
| `evase_angle` | 28 | sur combien de degrés de son tournant le bout d'une courbe s'évase (la naissance d'une courbe : le double) | 20–40 |
| `evase_p` | 2 | la forme de l'évasement : 2 = trompe régulière, plus haut = évasement concentré près du bout | 1,5–3 |
| `evase_dedans` | 0,4 | la part de l'évasement du côté creux d'une courbe (au-delà, petite lèvre au bout des crochets j t f) | 0,3–0,6 |
| `creux` | 0,06 | la flèche de la coupe d'un bout libre, en part de sa largeur ; 0 = coupe droite | 0–0,1 |
| `dot` | 0,95 | (base incise) la largeur du point, en traits ; sa hauteur est celle de sa coupe évasée | 0,85–1,1 |

Dans les recettes : `libre` (bouts libres, défaut : ceux qui ne sont pas `hide`), `cote={bout: côté}` (à ce bout, seul
ce côté s'évase : pied d'un fût contre une panse ; ou coin d'un fût tenu par une barre), `plat='haut'|'bas'|…` (le
bord posé sur un repère reste droit), `g.point(cx, cy, d)`, `stroke(…, w=(w0, w1))` (largeur nominale qui va de w0 à
w1 : la virgule).

### Crochets posés dans les fichiers partagés

- `forge/nouveau.py` : une entrée `'incise'` dans `BASES` (style `linteau.json`, outil, usage et graisses, écarts).
- `forge/tests.py` : six tests ajoutés juste avant `if __name__` (`test_profil_evasement_nul`, `test_profil_loi_du_trait`,
  `test_profil_bords_ne_se_croisent_pas`, `test_profil_point_meme_coupe`, `test_incise_tient_les_tests_des_bases`,
  `test_profil_outil_pour_une_autre_base`). Le tuple `BASES` de `tests.py` n'est pas touché : le test
  `test_incise_tient_les_tests_des_bases` fait passer à `linteau.json` les tests communs (dent, axe des signes, trait
  d'union, amplitude du e, variantes). À la fusion, on peut aussi ajouter `'linteau.json'` à `BASES`.
- Rien dans `pen.py`, `build.py`, `style.py`, `check.py`, `faire.py`, `aide.py`, les guides, les skills, `README.md`,
  `CHANGELOG.md`. L'outil s'appuie sur les fonctions publiques et privées de `pen.py` telles qu'elles sont
  (`offset_var`, `offset_seg`, `repair_rail`, `_handles`, `_contour`, `_check_smooth`).

## 2. Les preuves

- **LIVRABLE** : `python3 faire.py linteau.json` — contrôles sans alerte (fidélité ≤ 2,0 u, sur le Q), construction,
  épreuves, page. Graisses contrôlées de 300 à 700 tous les 50. Graisse maximale du dessin (`check.py --limite`) :
  128 u de trait (la bouche du e cède à 130), le plus gras est à 122.
- **Même jeu de caractères que les autres bases** : 150 glyphes, contrôle JEU sans alerte.
- **`check.py`** : « OK — aucune alerte » sur sans, arpent, faste, sillage-texte, sillage-titre, roseau, encre et
  linteau. Aussi sur des styles d'essai (dans le dossier des preuves, non commités) : évasement 0 (creux 0),
  évasement 1, toutes les variantes de lettres à la fois, 0 pointé, et `"usage": "texte"` avec l à pied et 0 barré.
- **`tests.py`** : 14/14.
- **Les bases existantes ne bougent pas** : `empreinte.py --comparer` (écrite avant le premier changement) : les sept
  styles IDENTIQUE, « Aucun point n'a bougé ». Et trois bases construites avant et après (sans, faste, encre), comparées
  glyphe par glyphe avec fontTools (contours du master par défaut, variations gvar, chasses, GPOS, GSUB, fvar, cmap) :
  150, 150 et 157 glyphes, 0 différence, tables identiques (`compare_ttf.py` dans le dossier des preuves).
- **L'outil sert à une autre base** : `outiller(glyphs.Glyph)` trace les recettes de la base sans telles quelles ; à
  évasement nul il redonne la plume ronde (même encre à 0,5 % près), évasé, aucun trait n'a ses bords croisés (test).

Images, dans `/tmp/claude-0/-home-user-font-forge-skill/59eb9dfa-46fe-57b9-95a5-d7e77e6614f7/scratchpad/bases/incise/` :
`01-epreuve.png`, `02-epreuve-petit.png`, `03-coherence.png` (300 et 700), `04-hauteurs.png`, `05-grand.png` (Linteau à
300 px, 300 et 700), `06-petit.png` et `06b-petit-agrandi-x5.png` (14 px : l'évasement a disparu), `07-moyen.png`,
`08-bdc-grand.png`, `09-cap-grand.png`, `10-chiffres-signes-grand.png` (aux deux graisses extrêmes), `11-loupe-gras.png`
(n e Y E ? au plus gras, traits en rouge), `12-evasement-0-05-1.png` (la clé à 0, 0,5, 1), `13-sans-contre-incise.png`
(même charpente, deux outils), `14-variantes.png`.

## 3. Texte prêt pour les guides, `aide.py` et les skills

### `forge/aide.py` — entrées de `REGLAGES`

```python
    'evase': ("évasement du trait incisé : un trait droit plus fin au milieu, évasé vers ses bouts libres ; 0 = trait constant", "0.3-0.7 pour du texte et des titres ; 1 = fort (affiche) ; l'évasement se voit en grand et disparaît en petit", 'incise'),
    'evase_taille': ("de combien le milieu d'un trait droit s'amincit (part du trait, à évasement 1)", "laisser 0.15 : avec evase_bout = 2 × evase_taille, la graisse moyenne ne bouge pas", 'incise'),
    'evase_bout': ("de combien un bout libre s'élargit (part du trait, à évasement 1)", "0.2-0.4", 'incise'),
    'evase_angle': ("sur combien de degrés de son tournant le bout d'une courbe s'évase (sa naissance : le double)", "20-40", 'incise'),
    'evase_p': ("forme de l'évasement : 2 = trompe régulière, plus haut = concentré près du bout", "1.5-3", 'incise'),
    'evase_dedans': ("part de l'évasement du côté creux d'une courbe", "0.3-0.6 ; plus haut fait une lèvre au bout des crochets (j t f)", 'incise'),
    'creux': ("flèche de la coupe d'un bout libre, en part de sa largeur", "0 (coupe droite) à 0.1", 'incise'),
```

Et la recette `dot` de la base incise : « largeur du point en traits (sa hauteur est celle de sa coupe évasée) »,
plage 0.85–1.1.

### Skill font-forge — tables des bases (§ 1)

| Brief | Base |
|---|---|
| gravé, lapidaire, glyphique, signalétique, inscription, « taillé dans la pierre » | `incise` |

Et dans « Les six polices de la forge sont aussi les bases » : ajouter Linteau (base `incise`).

### Guide 03 — table « Choisir la base = choisir l'outil »

| Le brief demande… | Base | Pourquoi |
|---|---|---|
| gravé, lapidaire, glyphique, signalétique, inscription | `incise` | trait incisé : fûts creusés au milieu, bouts libres évasés et coupés en creux ; l'évasement se règle (`evase`) et disparaît en petit |

### Guide 04 — « Le trait incisé (base `incise`) »

> Dans la base `incise`, chaque trait dit ce que sont ses bouts. `libre='01'` : les bouts libres, qui s'évasent et sont
> coupés en creux (par défaut : ceux qui ne sont pas `hide`). Un bout tenu (caché dans un autre trait, ou posé contre
> lui) garde la taille du trait : `libre='0'` pour le fût du T, tenu en haut par sa barre. `cote={0: 'droite'}` : à ce
> bout, seul ce côté s'évase — le pied du fût du d (vers la panse, l'évasement ferait un éperon) ; sur un bout tenu,
> c'est un coin : le fût du E s'évase vers l'extérieur sous ses bras (`libre='', cote={0: 'gauche', 1: 'gauche'}`).
> `plat='haut'` : le bord posé sur un repère reste droit (bras du E, barres de f et t). Le point est `g.point(cx, cy,
> d)` : un petit trait droit libre à ses deux bouts, la coupe de tous les bouts. Un trait qui en rejoint un autre se
> pose sur son VRAI bord : un trait droit rend une `Ligne` dont `xat(y, 'w')`, `side('w')` et les coins lisent le bord
> creusé (le haut du 4, les bras du Y). Pour une autre base, l'outil s'emploie sans recettes nouvelles :
> `Classe = profil.outiller(glyphs.Glyph)` et `C.profil = profil.Profil.du_style(P)`.

### Guide 05 / skill font-forge-drawing-rules — règle et ligne du tableau « Ce que chaque outil impose »

Règle proposée (43) :

> **43. Un trait incisé ne s'évase que vers un bout libre.** Il est plus fin en son milieu et s'ouvre vers ses bouts
> libres, coupés net en léger creux ; là où il est tenu, il garde sa taille — un fût porte sa barre par sa taille, une
> arche sort du fût par sa taille. Un trait qui s'évaserait sous une barre ou dans une jonction ferait une bosse ou un
> éperon. Les traits qui le rejoignent se posent sur son VRAI bord (creusé), pas sur son bord nominal : sinon un coin
> dépasse (les bras du Y, la barre du 4).

| Outil | Ce qui en découle |
|---|---|
| trait incisé (gravé, glyphique) | un trait droit est plus fin au milieu et s'évase vers ses bouts libres, coupés net en léger creux ; un bout tenu garde la taille ; un fût qui porte une barre s'évase vers l'extérieur du coin seulement ; un bord posé sur un repère reste droit ; une courbe garde le trait, ses bouts libres s'évasent moins vers l'intérieur du virage ; les anneaux fermés n'ont pas de bout ; le point est un bout de trait sans longueur, la virgule en part ; les deux bords ne se croisent jamais (règle 37) |

### Skill font-forge-qa

> « On ne voit pas l'évasement » → c'est voulu en petit (il disparaît sous ~24 px) ; en grand, monter `evase` (0,7, 1).
> « Une petite bosse sous une barre, un éperon au pied d'un fût contre une panse » → un bout tenu déclaré libre :
> `libre='0'`, ou `cote={bout: côté}`. « Un coin dépasse à une jonction » → le trait est posé sur le bord nominal d'un
> fût creusé : lire le vrai bord (`Ligne.xat`, `side`, les coins).

### README de la forge — une section

> **Septième base : le trait incisé (`profil.py`, `incise.py`, `linteau.json`).** Une loi de largeur LE LONG du trait,
> à la place d'une largeur par direction (plume à contraste) ou d'une largeur constante (plume ronde) : le trait droit
> est plus fin au milieu et s'évase vers ses bouts libres ; un bout tenu garde la taille ; les courbes gardent le trait
> et s'évasent à leurs bouts. Une clé, `evase` (0 à 1). L'outil est séparé des recettes : `outiller(glyphs.Glyph)` le
> donne à toute base qui a l'interface de la base sans. Appris en route : (1) une loi lisse au raccord (3x² − 2x³)
> donne un bord en S, que le contrôle POINTE lit comme un repli — vers un bout, la loi est une trompe, sans
> inflexion ; (2) au-delà du bout d'un trait coupé en biais, la loi continue en ligne droite ; (3) un trait qui naît
> au bord nominal d'un fût creusé en sort (BOUT CACHÉ sur l'arche du n) : il naît de la taille ; (4) sur le bord
> intérieur d'un crochet serré, passer de la taille au trait en 28° fait un coude : la naissance prend le double ;
> (5) l'évasement plein vers l'intérieur d'une courbe fait une lèvre au bout des crochets : `evase_dedans`.

### `forge/polices/README.md` — table alpha-test

| Linteau | `linteau.json` | incise (trait incisé, `profil.py`) | wght 300–700 | 150 |

## 4. Lignes de CHANGELOG

- **Un outil à largeur variable le long du trait, `profil.py`** : la loi w(t) du trait incisé — un trait droit plus fin
  au milieu, évasé vers ses bouts libres, coupés net en léger creux ; un bout tenu garde la taille ; une clé, `evase`
  (0 = trait constant, 1 = fort). L'outil est séparé des recettes (`outiller(glyphs.Glyph)`), et vérifie la règle 37
  (`bords_croises`). Tests.
- **Une septième base, `incise`, et sa police Linteau** (`incise.py`, `linteau.json`, `polices/alpha-test/`) : des lettres
  gravées, glyphiques, sur la charpente de la base sans ; le point est un bout de trait sans longueur, la virgule en
  part (règle 42 bis) ; wght 300–700, LIVRABLE ; `nouveau.py incise "Nom"`.

## 5. Limites

- **La charpente est celle de la base sans** (géométrique) : l'esprit lapidaire s'arrête à l'outil. Des capitales
  romaines (O C D G larges, E F L S étroites) ou une charpente humaniste (Optima) sont un autre chantier (squelettes) —
  pas fait ici. Les proportions se changent dans une copie des recettes, comme pour la base sans.
- **Pas d'axe de pente** (`slant_max` 0) : l'outil passe la pente par `tf` comme les autres, mais la base n'a pas été
  essayée penchée.
- **Les anneaux sont à trait constant** (o O 0 8 °) : pas de contraste d'axe ; en grand, O et o font « linéale ».
- **La virgule s'affine** (`w=(w0, w1)`) : sa largeur nominale n'est pas le profil seul ; les guillemets en sont la copie.
- **Le ? au plus gras** : sa descente est courte, son pied évasé pèse ; le petit virage du ? garde le coin intérieur de
  la base sans.
- **Fidélité** : 2,0 u au plus (Q) au défaut, 2,3 u à `evase` 1 (& ) — sous le seuil (2,5) mais proche à évasement fort,
  à cause des poignées recalées sur le milieu des bords coupés en biais.
- **Pas d'alerte dédiée dans `check.py`** : la règle 37 sur le profil est gardée par un test (`bords_croises`), pas par
  un contrôle de police. Crochet possible : une alerte PROFIL qui appelle `profil.bords_croises` sur `g.traces`.
- **`outiller` ne couvre que l'interface de `glyphs.Glyph`** (sans, et ce que `serif.py` en hérite) ; les outils de
  `gestes.py` (pinceau, calame) et `course.py` ont d'autres primitives : l'outil s'y branche par `trait()` directement,
  pas par `outiller`.
- **`usage` texte** : avec les fûts nus de la base sans, l et I se confondent (CONFUSION) ; un style de texte choisit
  `"variantes": {"l": "pied", "0": "barre"}` (essayé : sans alerte). Linteau est réglée pour le titrage.
- **L'approche** est celle de la base sans (optique) ; les pieds évasés y entrent sans retouche paire par paire.
