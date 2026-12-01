# Base « gothique » — la lettre brisée à la plume plate (Psautier)

> **Base retirée du moteur le 1er décembre 2026, à la demande de l'auteur** (trop spécifique, trop compliquée à
> répliquer), avec sa police de démonstration Psautier : son code est dans l'historique Git (commit `31e01d5`,
> `forge/gothique.py`).

> Journal du chantier, tel qu'il a été rendu à la fusion (le fichier s'appelait `NOTES-gothique.md`, à la racine du
> dépôt). Son texte prêt à intégrer est maintenant dans les guides, les skills, `aide.py`, le README de la forge et le
> CHANGELOG (v0.3-alpha). Les principales images de preuve sont gardées dans `images/gothique/` : `capitales.png`, `coherence.png`, `confusions-24.png`, `epreuve.png`, `minuscules.png`.

Notes de chantier pour la fusion. Rien ici n'est encore dans les guides, le README de la forge, les skills ni le
CHANGELOG : le texte prêt à y coller est plus bas.

## Le choix : une textura modernisée

**Textura**, pas fraktur. Raisons :

- La textura est l'expression la plus pure du bec plat tenu à angle fixe : presque tout y est trait DROIT (des fûts,
  des losanges, des pans d'ogive). Elle se dessine avec l'outil du calame sans rien inventer, et elle se contrôle bien
  (géométrie linéaire, aucune courbe à approcher).
- C'est la gothique que tout le monde reconnaît (bière, métal, tatouage, menus, en-têtes de journaux) : le bon point
  de départ d'une base générique. Une rotunda (ogives arrondies) ou une fraktur (capitales courbes, minuscules en
  partie rondes) se tirent ensuite de cette base en changeant ses gestes ; l'inverse est plus dur.
- La fraktur demande des capitales très ornées (trompes, boucles) difficiles à garder lisibles et sobres, et mêle
  formes rondes et brisées : deux chartes à tenir en une. La textura n'en a qu'une.

**Modernisée et lisible** : contre-formes ouvertes (blanc du n ≈ 1,7 fût en regular, 0,9 en gras), hauteur d'x
haute (520 pour 700), et trois décisions de lisibilité prises contre la textura historique (voir la charte, points
3, 6 et 9).

## Ce que j'ai ajouté

### Fichiers nouveaux

| Fichier | Rôle |
|---|---|
| `forge/gothique.py` | le module de recettes de la base (150 glyphes, le jeu commun de 145 caractères + `hyphen.bdc`) ; il définit aussi son outil, `BecCarre` |
| `forge/psautier.json` | le style de la police de démonstration **Psautier** — c'est aussi le style de la base (`python3 nouveau.py gothique "…"` le copie) |
| `forge/polices/alpha-test/Psautier[wght].ttf`, `.woff2` | la police construite (wght 300–700, 150 glyphes, 108 ko / 40 ko) |
| `NOTES-gothique.md` | ce fichier |

### L'outil : le bec du calame aux coins vifs (`gothique.BecCarre`)

Le calame (`gestes.Nib`) est une ellipse : ses flancs sont des arcs. Dans une lettre brisée, le raccord d'un délié et
d'un fût devient alors un quart d'ovale mou (essayé, vu en grand : la textura y perd ses angles). `BecCarre` est le
même bec (largeur 2a, épaisseur 2b, angle fixe) dont le bord est un **super-ovale** |x/a|^p + |y/b|^p = 1 :
p = 2 redonne exactement l'ellipse du calame (testé point pour point), p = 6 (réglage `nib_coins`) donne un bec
presque rectangulaire. Seul `sup` (le point d'appui) change. Un fût fait toujours l'épaisseur demandée `w`.

### Le trait : une ligne brisée = UN polygone (`brisee`, `contour_geste`)

Ce que j'ai essayé et écarté, dans l'ordre (chaque essai est une leçon pour d'autres bases à coins vifs) :

1. **Traits séparés + `g.pose`** (comme Roseau) : les pieds en losange et les empreintes posées au pied droit des
   lettres sont des contours séparés qui ont la forme et la taille du point final → alerte FAUX POINT sur presque
   toutes les lettres.
2. **Un geste lisse aux coins arrondis d'un rayon minuscule** : le moteur exige un squelette lisse, mais dans un
   virage serré le point d'appui d'un bec plat court d'un bout à l'autre du bec ; l'approximation du bord par des
   cubiques s'effondre (écart mesuré jusqu'à 29 u avec le bec carré, 8 u avec l'ellipse).
3. **Traits droits prolongés en onglet** : juste quand le coin est formé par une pointe du bec (le haut d'une
   ogive), faux quand il l'est par un côté du bec — au coin d'une barre et d'un fût (haut du 5), la taille du fût,
   prolongée, dépasse au-dessus de la barre. La vraie plume y laisse un pan coupé le long du bec.
4. **Traits droits + polygone d'empreinte à chaque coin** : juste, mais des sommets partagés entre polygones, presque
   confondus, qui, arrondis à l'unité, se confondent dans un master et pas dans l'autre → fontmake refuse la police
   (« differing number of points »).

Retenu : **le contour exact de la trace du bec le long de la ligne brisée, en un seul polygone** — bord droit en
avançant, taille du bec au bout, bord gauche en revenant, taille au départ ; à chaque coin, du côté extérieur, le
bord du bec lui-même (lu sur une grille fixe de 32 directions, élagué à l'échelle du bec : même nombre de points à
toute graisse), du côté intérieur le croisement des deux bords. Le moteur soude les gestes d'une lettre
(`build.learn_welds`) : les 101 glyphes qui ont des traits droits (sur 108 dessinés ; les 42 lettres accentuées sont
assemblées) sont tous soudés, la même soudure à toutes les graisses ; les courbes ne servent qu'à la virgule, aux
guillemets ’ ‘ ” “ et à la cédille. Deux contraintes, écrites dans le code :

- **un geste ne repasse pas sur lui-même** (la soudure ne sait pas étiqueter le croisement d'un polygone avec
  lui-même) : b d g q e 6 9 B D & sont écrits en deux morceaux qui se recouvrent, coupés au milieu d'un trait droit ;
  un anneau (o O 0 8 ° %) en deux moitiés qui se recouvrent sur ses flancs verticaux ;
- **les pentes des traits sont fixes** (délié exactement dans l'angle du bec, plein d'ogive à `brisure`) : un trait
  dont la direction change avec la graisse change le nombre de points du bord du bec à son coin, et la police ne
  s'interpole plus (trouvé sur `°`, `« »`, `Œ` ; corrigé par la géométrie).

### Crochets posés dans les fichiers partagés (les seuls)

| Fichier | Changement |
|---|---|
| `forge/nouveau.py` | une entrée `'gothique'` dans `BASES` (style `psautier.json`, outil, usage, écarts possibles) |
| `forge/check.py` | une fonction `points_de_mesure(contour)` et son appel dans la mesure ÉPAISSEUR / PLUME / CONTRASTE (1 ligne changée) : un anneau fait surtout de côtés droits (lettre brisée) se mesure au milieu de ses côtés, coins exclus ; un anneau courbe se mesure exactement comme avant (`contour[::2]`). Sans cela, PLUME mesurait le o brisé à ses seuls sommets et lisait un délié de 16 u comme 29 u. Les 26 styles de la forge rendent une sortie de `check.py` **identique octet pour octet** avant et après. |
| `forge/tests.py` | 8 tests ajoutés juste avant `if __name__` (liste plus bas) ; le tuple `BASES` du fichier n'est pas touché (les tests des bases sont rejoués sur la gothique par `test_gothique_regles_des_bases`) |

`pen.py`, `build.py`, `style.py`, `gestes.py`, `glyphs.py` : inchangés.

### Clés de style lues par `gothique.py`

`nib_angle` (40), `nib_flat` (0,30), `nib_coins` (6, exposant du super-ovale), `brisure` (34 dans Psautier, 36 par défaut :
pente du plein d'une ogive, en degrés), `losange` (0,55 : longueur du losange de tête et de pied, en largeurs de bec),
`point` (0,90 : longueur du point, en largeurs de bec). Le reste est celui des autres bases (repères, graisses,
approche optique, boîtes de contact).

## La charte de Psautier (règle 42)

1. **Fûts** : verticaux ; tête = losange (le bec descend un instant en travers de lui-même, vers le bas à droite) qui
   déborde en haut à gauche ; pied = le même losange, en bas à droite. *Écart écrit* : le fût qui porte une épaule
   (n m r) n'a pas de tête, l'épaule naît de son coin comme le haut du o — avec une tête, le n est le u retourné et se
   lit u en petit corps (mesuré : 15 % d'écart d'encre n/u, contre 28 à 51 % dans les autres bases ; 37 % après).
2. **Ogive** : toute courbe se brise en deux pans qui se rejoignent en pointe — un délié qui monte exactement dans
   l'angle du bec (le plus fin possible), un plein qui descend (34°). Haut et bas du o, épaule de n m h r, cuve du u,
   crochet de g j y J, panses de a b d p q B D P R, rondes des chiffres, parenthèses, même le ° et le @.
3. **Pointes centrées** : la pointe d'une ogive est au milieu de la lettre (le haut au-dessus du bas : la ronde ne
   « tombe » pas — contrôle ÉQUILIBRE) ; la textura historique la décale.
4. **Diagonales** : « \ » pleines, « / » déliées, sans rien régler (A K M N V W X Y k v w x y z, 2 4 7, × / #).
5. **Bouts** : tout bout libre est coupé par le bec (une taille à 40°) ; aucune boule, aucune pointe.
6. **Point** : le carré du bec posé sur la pointe (le losange de tête sans fût), le même partout : i j . : ; ! ? · et
   le tréma (0,8). La virgule est ce point qui continue et tourne, d'une seule courbe (règle 9 bis) ; ’ ‘ ” “ en
   sont faits. Le point du i et du j est haut (son sommet sur l'ascendante) : il ne touche jamais la tête du fût.
7. **Coins** : ceux que fait le bec — un angle net quand les deux traits partent de ses deux pointes, un pan coupé le
   long du bec quand ils partent de ses deux côtés (haut du 5, coins du Z). Tous, ou aucun : tous.
8. **Signes** : le trait des lettres (`+ − = × – —` au bec entier ; `# % & @` avec les mêmes fûts et ogives).
   Allégés, avec le bec tenu plus léger (0,62) : le `°`, les chevrons de « », les barres du €.
9. **Capitales** : les minuscules en plus large et plus haut, avec les mêmes traits ; une seule parure, l'**épine** (un
   losange contre le flanc gauche du fût principal, à 60 % de la hauteur). N'en ont pas : les capitales sans fût
   vertical à gauche (A M N V W X Y Z S) et les anneaux fermés O Q Œ (l'anneau garde partout l'épaisseur du bec —
   contrôle PLUME). Formes : romaines brisées (lisibles) ; E et T sont les seules formes « gothiques » franches (E rond
   comme le C avec une langue, T à toit d'ogive).
10. **Accents** : des traits du même bec à pentes fixes — aigu = un délié redressé (70°), grave = un plein (60°, le
    losange étiré ; le bec le fait plus lourd que l'aigu), circonflexe = une petite ogive, tréma = deux points,
    cédille = une petite virgule.

## Les preuves

- **`python3 faire.py psautier.json`** : **LIVRABLE**, aucune alerte, aux 5 masters 300 / 400 / 500 / 600 / 700 (fûts
  50 / 62 / 74 / 86 / 98 u), sur les 145 caractères du jeu commun. Fidélité police / dessin direct ≤ 0,7 u.
  Graisse maximale du dessin (`check.py --limite`) : fût de 108 u (le 3 cède à 110), soit 10 u de marge.
- **`python3 check.py`** sur les 26 styles de la forge (7 bases + 19 styles d'essai) : sortie **identique** à celle
  d'avant le chantier (24 « OK — aucune alerte », 2 avec l'alerte RÉFÉRENCE `equal` qui existait déjà :
  `essai-faste-gy`, `essai-faste-texte`). `check.py psautier.json` : « OK — aucune alerte ».
- **`python3 tests.py`** : **16/16** (8 existants + 8 nouveaux).
- **`python3 empreinte.py --comparer`** sur sans, arpent, faste, sillage-texte, sillage-titre, roseau, encre :
  **IDENTIQUE** partout, « Aucun point n'a bougé ».
- **`python3 nouveau.py gothique "…"`** essayé dans une copie de la forge : la base se liste, la création copie
  `gothique.py`, `aide.py reglages` et `aide.py recette` marchent.

### Tests ajoutés (`forge/tests.py`)

| Test | Ce qu'il garde |
|---|---|
| `test_gothique_regles_des_bases` | rejoue sur la gothique les tests des bases : aucune dent, un seul axe pour les signes, trait d'union bas de casse (APRES), variantes déclarées |
| `test_gothique_amplitude` | règle 29 : la sortie du bas de c et e revient aussi loin en gras qu'en maigre (`proportions.retours` ne lit pas des lettres aussi étroites) |
| `test_gothique_bec_carre` | `BecCarre(p=2)` = l'ellipse du calame point pour point ; fût = w, plein = largeur du bec, délié = son épaisseur, en maigre et en gras |
| `test_gothique_un_contour_par_lettre` | toutes les lettres se soudent, la même soudure à toutes les graisses (sinon SOUDURE, et des morceaux qui se lisent comme des points) |
| `test_gothique_coins_nets` | le haut du 5 (pan coupé) ne dépasse pas la capitale ; les pointes du o sont sur leurs repères |
| `test_gothique_confusions_lisibles` | n-u, c-e, f-s, i-l, r-t, m-w, h-b, o-e : écart d'encre à 24 px au moins celui des autres bases ; la mesure voit le défaut (le n à tête = le u retourné reste sous le seuil) |
| `test_gothique_points_compatibles` | même nombre de points par contour à toutes les graisses APRÈS l'arrondi (ce que fontmake vérifie) ; la mesure voit un point fusionné |
| `test_plume_mesure_les_cotes` | le crochet de `check.py` : un anneau à côtés droits se mesure le long de ses côtés, un anneau courbe comme avant |

### Images de preuve

Dans `/tmp/claude-0/-home-user-font-forge-skill/59eb9dfa-46fe-57b9-95a5-d7e77e6614f7/scratchpad/bases/gothique/` :
`minuscules.png`, `capitales.png` (300 / 400 / 700), `chiffres-signes.png`, `accents.png`, `n-u-o-a-en-grand.png`
(traits en rouge), `coherence.png`, `hauteurs.png`, `epreuve.png`, `epreuve-petit.png`, `titre.png`,
`confusions-14.png`, `confusions-18.png`, `confusions-24.png` (+ agrandissements `-zoom`).

## Texte prêt à coller

### Skill font-forge, § 1, table des bases (et guide 03, table « Le brief demande… »)

```
| lettre brisée, gothique : bière, métal, tatouage, menus, affiches | `gothique` |
```
Guide 03, avec sa colonne « Pourquoi » :
```
| lettre brisée, gothique, blackletter : bière, métal, tatouage, menus, affiches | `gothique` | bec plat aux coins vifs à 40° : fûts à losanges, courbes brisées en ogive (textura modernisée) |
```
Et, dans le § 3 du skill (« Une base trop proche du brief ») : « gothique » sur `gothique` — la police doit s'en
distinguer par autre chose (les capitales, l'angle du bec, des ogives arrondies de rotunda, une fraktur…).

Le skill dit « six bases » à deux endroits (§ intro et § 3) : il y en a sept avec celle-ci.

### Skill font-forge-drawing-rules, tableau « Ce que chaque outil impose »

```
| bec plat aux coins vifs (gothique) | le bec du calame, mais rectangulaire : les brisures gardent leur angle net ; chaque courbe se brise en ogive (un délié dans l'angle du bec, un plein qui descend), la même partout ; chaque fût a un losange de tête et de pied, sauf celui qui porte une épaule (n m r : il se lirait u) ; à un coin, la plume fait un angle net entre ses deux pointes et un pan coupé le long d'un côté (haut du 5) — jamais un onglet ; le point est le carré du bec sur la pointe ; les pentes des traits sont fixes (une pente qui suivrait la graisse ferait varier le dessin du coin) ; n-u, m-w, i-l se vérifient en petit corps |
```

### Guide 04, « Le vocabulaire commun » (une ligne) et paragraphe « Plume plate »

```
| geste brisé (gothique) | `brisee(g, [nœuds…])` : une ligne brisée de traits droits, le bec posé à chaque coin, UN polygone ; `tete(x, y)` / `pied(x, y)` : les losanges ; `oh` / `ob` : le haut / le bas d'une ogive ; `vise` : des nœuds dont le bord visible tombe sur un repère | gothique |
```
Paragraphe : « Bec carré (gothique) : un geste est une ligne brisée, pas une courbe ; il ne repasse pas sur lui-même
(coupe-le en deux morceaux qui se recouvrent, au milieu d'un trait droit : `mi(p, q)`), et ses pentes ne dépendent
pas de la graisse. Une ogive se lit avec `oh(x1, x2, y)` (délié de x1 à la pointe, plein jusqu'à x2) et
`ob(x1, x2, y)` (le bas). »

### Guide 06, une ligne sous le tableau

« Une lettre faite de traits droits (base `gothique`) : PLUME la mesure au milieu de ses côtés, pas à ses coins
(`check.points_de_mesure`). Si fontmake refuse la police (« differing number of points »), deux sommets d'un contour
se confondent à l'arrondi dans un master : `python3 tests.py points_compatibles` nomme la lettre. »

### `aide.py`, dictionnaire des réglages (scope `gothique`, plus `'roseau gothique'` pour `nib_angle` et `nib_flat`)

```python
    'nib_angle': ("angle du bec plat, en degrés", "calame 40-65 ; gothique 35-45 ; plus bas = verticales plus fines, horizontales plus épaisses", 'roseau gothique'),
    'nib_flat': ("épaisseur du bec / sa largeur", "0.2-0.4 ; plus haut = moins de contraste ; sous 0.3, le délié passe sous 30 % de l'outil", 'roseau gothique'),
    'nib_coins': ("forme du bec : 2 = l'ellipse du calame, 6 = un bec presque rectangulaire (coins nets)", "4-8 ; laisser 6", 'gothique'),
    'brisure': ("pente du plein d'une ogive (le pan qui descend), en degrés", "30-45 ; plus haut = ogives plus pointues, épaules plus hautes", 'gothique'),
    'losange': ("longueur du losange de tête et de pied, en largeurs de bec", "0.4-0.8 ; 1.0 = le carré entier de la textura", 'gothique'),
    'point': ("longueur du point (i, j, ponctuation), en largeurs de bec", "0.7-1.0 ; laisser 0.9", 'gothique'),
```

### Skill generate-font — quand proposer la base `gothique`

À ajouter là où le skill parle de l'outil (question 7, « L'outil ou l'effet ») et des cultures citées :
« **Gothique** (base `gothique`) : quand le brief dit gothique, blackletter, médiéval, « old english », bière
artisanale, brasserie, métal, tatouage, enseigne de taverne, diplôme, faire-part ancien, en-tête de journal. C'est
une base de TITRAGE : elle tient en mots et en lignes courtes (18 px et plus ; 14 px en gras seulement), pas en
paragraphe. Deux DA au moins s'y cachent, à demander : la textura (droite, dense, solennelle — la base telle quelle)
ou la rotunda / fraktur (plus ronde, plus « allemande ») ; et l'époque : manuscrite (bec visible) ou gravée / imprimée
(coins plus durs). Signatures qui l'éloignent de Psautier : les capitales (Psautier les garde romaines brisées, à épine),
l'angle du bec, la pente des ogives, le losange. »

### README de la forge (journal), section à ajouter

« Septième base : la lettre brisée (`gothique.py`, `psautier.json`) » — le texte de « Le choix », « L'outil »,
« Le trait » et « La charte » ci-dessus en résume tout ; « Fichiers » : ajouter `gothique.py` et `psautier.json`.

### `forge/polices/README.md`, table alpha-test

```
| Psautier | `psautier.json` | gothique (bec plat aux coins vifs, lettre brisée) | wght 300–700 | 150 |
```
(et « Les six polices » → « Les sept polices » ; la ligne « `alpha-test/` ne reçoit plus rien » est contredite par ce
chantier, sur demande).

### `mk_atelier.py`, liste des polices de la forge

```python
    dict(name='Psautier', woff2=f'{DOSSIER}/Psautier[wght].woff2', group='Forge',
         desc="La lettre brisée : une textura modernisée, au bec plat tenu à 40°, aux coins vifs."),
```

### `nuancier.py`, table `BASES`

`'gothique': 'psautier.json'`, et une direction dans les univers « rock » (metal) et « londres » / « institution »
(gravure, diplôme) : `('gothique', "lettre brisée, bec plat à 40°", 'gothique', {}, …)`.

## Lignes de CHANGELOG

```
- **Une septième base, `gothique`** : la lettre brisée — une textura modernisée et lisible, au bec plat tenu à 40° —,
  et sa police de démonstration *Psautier* (`forge/polices/alpha-test/`, wght 300–700, LIVRABLE). L'outil est le bec du
  calame aux coins vifs (un super-ovale, `BecCarre` ; p = 2 redonne l'ellipse) ; un geste est une ligne brisée tracée
  en UN polygone, le bec posé à chaque coin (un angle net entre ses pointes, un pan coupé le long d'un côté). Fûts à
  losanges, courbes brisées en ogive, point = le carré du bec, capitales sobres à épine. `python3 nouveau.py gothique "…"`.
- **Lisibilité de la lettre brisée** : le n à tête de losange était le u retourné (15 % d'écart d'encre à 24 px) ; le
  fût qui porte une épaule n'a plus de tête (37 %). Test des confusions n-u, m-w, c-e, f-s, i-l, r-t en petit corps.
- **`check.py`** : un anneau fait de côtés droits se mesure au milieu de ses côtés (`points_de_mesure`) — la sortie
  des 26 styles existants est inchangée.
- **`tests.py`** : 8 tests (gothique, soudure, compatibilité des points après arrondi, mesure de PLUME).
```

## Limites

- **Une base de titrage.** Lisible en mots et en lignes courtes ; en paragraphe, c'est une textura (dense). À 14 px,
  le gras tient, le 300–400 se défait (déliés de 17 à 21 u, sans hinting) : 18 px et plus pour les maigres.
- **Capitales** : romaines brisées, sobres, à une seule parure (l'épine). Elles lisent bien mais sont moins
  « gothiques » que des capitales de textura historiques (pas de doubles traits, pas de lombardes) ; c'est le premier
  endroit où une police tirée de la base peut s'écarter. A V W X Y M N gardent la structure romaine.
- **Pas de pente**, pas d'italique ; pas de variantes de lettres (`VARIANTES = {}` : ni a à un étage, ni r rond, ni s
  long, ni ligatures de textura), pas de chiffres elzéviriens.
- **Jeu de caractères** : celui des autres bases (145 caractères). Pas de ß, ni de ſ.
- **Hauteur des signes** : la convention des bases (tirets et signes mathématiques centrés sur l'axe des chiffres,
  trait d'union bas de casse après une minuscule) ; non choisie avec une personne (skill font-forge-signs).
  L'axe des signes (350) est 6 u sous le milieu mesuré des chiffres (356), parce que les pointes des chiffres
  dépassent la capitale.
- **Le grave est plus lourd que l'aigu** (le bec le veut : un « \ » est en travers du bec) ; assumé, à revoir si une
  police de texte en demande l'égalité.
- **Les essais écartés** (onglets, coins arrondis, empreintes en polygone séparé) ne sont pas dans le code ; leurs
  raisons sont dans ce fichier, à reporter dans le README de la forge.
- **Pas regardé par la personne** : tout ce qui est « regardé » l'a été par moi (images ci-dessus). Les capitales et le
  & sont les dessins les plus discutables.
