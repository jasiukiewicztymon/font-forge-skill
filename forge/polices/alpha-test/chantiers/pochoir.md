# Le pochoir, option du moteur — notes pour la fusion

> Journal du chantier, tel qu'il a été rendu à la fusion (le fichier s'appelait `NOTES-pochoir.md`, à la racine du
> dépôt). Son texte prêt à intégrer est maintenant dans les guides, les skills, `aide.py`, le README de la forge et le
> CHANGELOG (v0.3-alpha). Les principales images de preuve sont gardées dans `images/pochoir/` : `ajour-famille.png`, `persienne-famille.png`, `signes-avant-apres.png`. La règle proposée pour remplacer la 35 est devenue la règle 46, avec les mots de la personne ; la 35 garde
> le pochoir minimal de Crampon, et la 46 dit quand prendre l'un ou l'autre.

Chantier : faire du POCHOIR (des ponts coupés dans les traits) une OPTION du moteur, valable sur plusieurs bases, sans
toucher à leurs recettes. Fait et vérifié sur `sans`, `course`, `course-titre` et `serif`.

## 0. Ce que la personne a dit, dans l'ordre (cité tel quel)

1. Sur le premier jet (un pont « à 1 h » dans chaque contre-forme) :
   > « les placement des ouverture dans pochoir ne sont pas réflechis ils sont trop aléatoire »
2. Avec la photo de référence (un pochoir Stencil, plaque Meyco ; la page n'était pas joignable, la photo est dans le
   dossier de travail, `ref-pochoir/t_6413563.jpg`) :
   > « et pour le pochoir https://www.vbs-hobby.ch/fr/pochoir-police-d-ecriture-saloon-a298131/ regarde cette photo tu dois
   > choisir une règle par exemple ici c'est avant toute intersections »
3. Sur la version « avant chaque intersection » (deux règles qui passent AVANT celle des intersections) :
   > « Ok, pour le pochoir, on va ajouter une règle, c'est que on ne met pas de trucs dans les courbes, du coup on ne coupe
   > pas les courbes. Parfois, ça nous fait apparaître des points qui ne sont connectés à rien. Et puis les symboles un peu
   > plus complexes, comme le hashtag, le plus, la multiplication, etc., ils doivent garder tout de même la forme. C'est-à-dire
   > un hashtag doit ressembler à un hashtag. On peut juste éventuellement rajouter une coupure quelque part, mais dans
   > l'ensemble, ça doit rester un hashtag. Parce que là, typiquement, un hashtag ne ressemble plus du tout à un hashtag, un
   > plus, on ne le croit non plus. Du coup, il faut fixer ça. »

La version livrée applique 3 (prioritaire), puis 2. Le placement « à l'horloge » (1 h, 12 h / 6 h) a disparu du code.

## 1. La règle (texte prêt pour les règles de dessin)

> **Dans un pochoir, une règle unique place les ponts : ici, avant chaque intersection.** Deux règles passent avant elle :
> **on ne coupe jamais une courbe**, et **un signe garde sa forme**.
>
> 1. **On ne coupe jamais une courbe.** Aucun pont au milieu d'une courbe, ni au bout d'une courbe ouverte : les bouts de
>    C G S J 2 3 5 6 9 & restent attachés à leur courbe. Un anneau tout en courbe (o O 0 Q °, les boucles du 8, les zéros
>    du %) n'est pas coupé : sa contre-forme reste fermée. Seule exception : une PANSE qui arrive sur un fût ou le longe
>    (b d p q B D P R, l'épaule du n h m) s'en sépare — le jour suit le fût, la courbe reste entière.
> 2. **Un pont, seulement là où un trait s'arrête devant un trait DROIT** (un fût, une diagonale, une barre). L'un reste
>    entier — le trait CONTINU —, l'autre s'arrête juste avant de le toucher. Le trait continu : le PLEIN sur une base à
>    contraste, puis le FÛT (droit et vertical) ; ces deux-là l'emportent toujours, même quand ce sont eux qui arrivent (le
>    fût du T monte dans la barre : la barre s'arrête des deux côtés). Sinon le trait qui ne fait qu'ARRIVER s'arrête (la
>    jambe du K sur le bras) ; sinon, à une pointe ou un croisement, le plus vertical continue, puis la diagonale
>    DESCENDANTE (de haut à gauche vers bas à droite) : le / s'arrête devant le \ (A V W X Y). Dans un croisement, le trait
>    qui s'arrête est coupé des deux côtés ; son bout d'en face, s'il est trop court pour tenir à toutes les graisses, est
>    ôté (la barre du 4 ne dépasse plus du fût).
> 3. **Le jour longe le bord du trait continu** : la coupe est parallèle à ce bord (verticale le long d'un fût, oblique le
>    long d'une diagonale) et sa largeur est constante, une part fixe du trait (0,45 × trait + 22 u). Un autre trait droit
>    qui passerait dans ce jour s'arrête avec le premier : seul le trait continu traverse un jour.
> 4. **Aucun morceau qui ne tient à rien.** Après la coupe, pas de pièce d'encre ramassée plus petite qu'un point et demi
>    (un bras de E didone, long et fin, n'en est pas une ; un bout de barre gros comme un point, si). Un pont qui en
>    laisserait une n'est pas posé : le trait reste attaché. C'est pourquoi la barre du T et du t, l'x, le z restent
>    entiers en `sans` (au plus gras, leurs morceaux seraient des points), et pourquoi un trait trop court pour s'arrêter
>    deux fois s'arrête devant le fût et reste attaché à l'autre trait (le 4 : barre et diagonale ensemble, détachées du
>    fût, comme sur la photo ; la barre du A reste au trait de gauche, comme sur la photo).
> 5. **Un signe garde sa forme** (# + × ÷ = ± * % @ & < > € « »…) : UNE coupure au plus, d'un seul côté d'un croisement,
>    là où elle ne casse pas la lecture — ou aucune. Le # a une seule barre entaillée près d'un fût ; le + et le × restent
>    entiers (la coupure y laisserait un point) ; € @ & % ne sont que courbes : rien.
>
> Les empattements et les becs restent à leur trait ; les points, les virgules, les guillemets et les accents restent
> pleins (la cédille aussi : ç est un composé, c + cédille, rien ne s'y coupe).

### Les deux règles de pochoir, et quand prendre chacune

- **La règle de Crampon** (le premier jet, « une ouverture par contre-forme, désaxée vers 1 h, un pont au plus par
  lettre ») : un pochoir *minimal*, qui ne coupe que là où une contre-forme tomberait. Les lettres sans contre-forme (E F
  H L T k) restent entières ; la lettre garde presque son dessin. À prendre quand la police doit rester une linéale
  lisible en texte court, avec un clin d'œil « pochoir » discret (signalétique douce, marque). Elle n'est plus dans le
  moteur ; elle reste une pratique légitime, à décrire au lexique.
- **La règle classique, « avant chaque intersection »** (le Stencil de 1937, les plaques de caisse, la photo) : un
  pochoir *franc*, où la coupe est un motif — toutes les jonctions droites sont ouvertes, au même endroit d'une lettre à
  l'autre (le long du fût). À prendre pour le titrage, le marquage, l'affiche, quand le pochoir est le sujet. C'est la
  règle du moteur, avec les deux règles de la personne par-dessus (pas de coupe dans les courbes, signes entiers).

### Point à signaler à la personne : les anneaux tout en courbe restent fermés

Avec « on ne coupe pas les courbes », o O 0 Q °, les boucles du 8, les zéros du %, le e (sa barre arrive sur une
courbe), le @, le & gardent leurs contre-formes FERMÉES. Dans un vrai pochoir découpé, ces contre-formes tomberaient : la
police se lit comme un pochoir, mais ne se découpe pas telle quelle. Les lettres qui ont une partie droite où couper (D,
à sa jonction avec le fût ; b d p q P R) sont, elles, ouvertes. FORME attend ces contre-formes fermées, lettre par lettre.

## 2. Ce que j'ai ajouté

| Fichier | Quoi |
|---|---|
| `forge/opt_pochoir.py` (nouveau) | l'option : décider les ponts (une fois par style), les couper sur chaque master, le rapport (`python3 opt_pochoir.py <style>.json`) et la planche (`--planche sortie.png` : toute la famille en 400 et 700, « POCHOIR CARGO 2048 », « pochoir débarqué », « SALOON ») |
| `forge/ajour.json` (nouveau) | démonstration sur la base `sans` (trait constant, 100-700, pente 0-12°) |
| `forge/persienne.json` (nouveau) | démonstration sur la base `serif` (pleins et déliés, 300-800) |
| `forge/polices/alpha-test/Ajour[slnt,wght].ttf` + `.woff2` | construite par `faire.py ajour.json` (LIVRABLE) |
| `forge/polices/alpha-test/Persienne[wght].ttf` + `.woff2` | construite par `faire.py persienne.json` (LIVRABLE) |
| `forge/tests.py` | deux tests, juste avant le bloc `if __name__` : `test_pochoir_ponts`, `test_pochoir_avant_chaque_intersection_droite` |

Les styles de démonstration n'ont pas de `"base_de"` : ce sont les bases avec l'option (comme les `essai-*.json`), pas des
polices à signatures. Ajour ajoute `"slant_mid": true` (un master à mi-pente, remède du guide 06 pour FIDÉLITÉ).

### Crochets posés dans les fichiers partagés (rien d'autre n'y change ; tous inertes sans la clé)

- `forge/build.py`, `raw_master` — 3 lignes : si le style a `"pochoir"`, `opt_pochoir.appliquer(P, C, gl)` coupe les ponts
  dans les glyphes du master. Tous les outils passent par `raw_master` (build, check, peek, faire, planches, tests…).
- `forge/check.py` — 7 lignes :
  - FORME (dans `run` et dans `cede`) : la table attendue devient `opt_pochoir.formes(P, FORME)` — pour chaque lettre
    coupée, le nombre de morceaux et de contre-formes que donnent ses ponts (mesuré sur le master de référence ; MORCEAUX
    vérifie qu'il ne change pas d'une graisse à l'autre) ; les autres lettres gardent la table d'origine.
  - RÉFÉRENCE : la structure se compare à la lettre sans ses ponts (`our_polys` reçoit le style sans la clé).
  - ÉQUILIBRE : l'aplomb d'une ronde se mesure sur la lettre sans ses ponts.
  - REPÈRE et BLANCS (M W m w) : mesurés sur la lettre sans ses ponts (`g.sans_ponts`, posé par `opt_pochoir`) — un jour
    ôte le haut d'une panse ou ajoute un blanc entre deux traits ; la lettre, elle, n'a pas bougé.
  - BOUT CACHÉ n'a pas de crochet : `opt_pochoir` retire de la liste des bouts cachés ceux que la coupe découvre (le haut
    du fût du T, du Y : le trait qui les couvrait s'arrête avant) ; ce sont des bouts visibles, voulus.
- Aucun changement dans `pen.py`, `glyphs.py`, `course.py`, `serif.py`, `style.py`, ni dans README.md, CHANGELOG.md,
  `skills/*`, les guides.

## 3. La clé

```json
"pochoir": true                                         (réglages par défaut)
"pochoir": {"largeur": [0.45, 22], "garder": {"degree": "la raison"}}
```

- `largeur` : le blanc d'un pont = a × trait + b (trait des capitales pour capitales et chiffres ; le plein pour une base à
  contraste) ; il suit la graisse. Défaut 0,45 × trait + 22 : 33 u au plus maigre de `sans`, 76 u à 700.
- `garder` : des lettres laissées entières exprès, avec leur raison (FORME les attend alors comme sans pochoir).
- Toute autre clé (`systeme`, `place` de la version précédente) est refusée avec un message.
- Sans la clé : `opt_pochoir` n'est jamais appelé.

## 4. Comment le moteur coupe (pour qui retouchera)

- Chaque trait d'une lettre est retrouvé depuis ses contours : son AXE et sa demi-largeur (un trait droit est un
  quadrilatère ; un trait courbe, « bord, bout, bord à l'envers, bout » ; un anneau, deux contours).
- Sur un master de référence (graisse moyenne, droit), on cherche où l'axe d'un trait entre dans l'encre d'un autre : les
  intersections. `_coupable` applique les règles 1 et 2 (le trait continu droit à la jonction ; le trait qui s'arrête
  droit, ou une panse devant un fût).
- Le pont est une BANDE qui longe le bord du trait continu (ancre : un point de ce bord ; direction : sa tangente), du bord
  jusqu'à un jour plus loin, et qui s'enfonce dans le trait continu (le bout caché du trait qui s'arrête y disparaît ;
  dans un croisement, elle ressort d'un jour de l'autre côté, ou avale le bout d'en face). Seul le trait qui s'arrête (et
  les traits droits qui passeraient dans le jour) est coupé, le long des deux bords de la bande.
- Les ponts sont ordonnés : devant le plein et le fût d'abord. Une intersection que les ponts d'avant ont déjà séparée
  n'en reçoit pas (les deux bras du Y, coupés devant le fût).
- Sur chaque master, les ancres redonnent les bandes ; chaque coupe garde sa FENÊTRE de segments (mêmes points à toutes
  les graisses : la police s'interpole) ; une coupe dans un trait droit ne passe jamais un coin d'une graisse à l'autre.
- Tout est vérifié sur les masters d'essai (référence, plus maigre, plus gras, penchés, mi-pente, et celui où build.py
  apprend ses soudures) : même structure, mêmes morceaux et contre-formes, le trait qui s'arrête ne touche plus le trait
  continu, pas de coupe rasante, pas de miette (règle 4), aucun bout caché qui ressort, aucun trait qui disparaît, la
  soudure des traits droits garde sa topologie. Sinon : un pont plus étroit (× 0,8, 0,65, 0,5), sinon l'intersection
  reste entière — le rapport le dit, lettre par lettre.

## 5. Preuves

- **Sans l'option, rien ne bouge.** Avant tout changement : les 7 bases construites (`build.py`) et l'empreinte de 26
  styles (`empreinte.py --ecrire`). Après : `empreinte.py --comparer` → « IDENTIQUE » pour les 26 styles, « Aucun point n'a
  bougé » ; et les 7 polices de base comparées glyphe par glyphe avec fontTools (contours, points, drapeaux, fins de
  contours, variations gvar, chasses, cmap, GPOS, GSUB, fvar, HVAR, STAT, OS/2, hhea, maxp) → IDENTIQUES.
- **Avec l'option** : `faire.py ajour.json` et `faire.py persienne.json` → LIVRABLE ; `check.py` → OK, aucune alerte, sur
  `sans` (Ajour), `serif` (Persienne), `course` (Sillage Texte + pochoir) et `course-titre` (Sillage Titre + pochoir).
- `python3 tests.py` : tous les tests passent (les deux tests du pochoir compris). Le second vérifie, sur `sans` et
  `faste` : chaque pont est à une intersection que la règle laisse couper (ancre sur le bord du trait continu, à moins
  d'un demi-trait du trait qui s'arrête ; le trait continu droit ; une courbe ne s'arrête que devant un fût) ; aucun pont
  dans o O 0 ° 8 ; un signe a une coupure au plus ; en maigre et en gras, aucun morceau ramassé de moins d'un point et demi.
- `check.py` sur les 7 styles de base (sans, faste, sillage-texte, sillage-titre, arpent, encre, roseau) : OK.

## 6. Texte prêt pour les guides, l'aide et les skills

### `aide.py`, table `REGLAGES`

```python
'pochoir': ("option du moteur : des ponts coupés dans les traits (opt_pochoir.py) : true, ou "
            "{\"largeur\": [a, b], \"garder\": {glyphe: raison}}",
            "un pont avant chaque intersection droite, le long du trait continu (plein, fût…) ; jamais dans une courbe ; "
            "aucun morceau plus petit qu'un point et demi ; un signe : une coupure au plus. Largeur 0.45 × trait + 22 par "
            "défaut ; python3 opt_pochoir.py <style>.json liste les ponts, --planche les montre", '*'),
```

### Guide 03 (réglages et signatures), après « 4. Les variantes de lettres »

> **4 bis. Le pochoir** : `"pochoir": true` coupe des ponts dans les traits, sans toucher aux recettes, sur toutes les
> bases à traits (sans, course, course-titre, serif). Une règle unique : un pont AVANT CHAQUE INTERSECTION DROITE — le
> trait continu (le plein, puis le fût) reste entier, l'autre s'arrête à un jour de lui, coupé parallèlement à son bord.
> On ne coupe jamais une courbe (o, 0, 8 restent fermés ; une panse se sépare du fût), aucun morceau ne doit être plus
> petit qu'un point et demi, et un signe garde sa forme (une coupure au plus). `python3 opt_pochoir.py <nom>.json` liste
> les ponts et les intersections laissées entières ; `--planche out_<nom>/pochoir.png` montre la famille. Comme une
> variante, c'est un réglage : il ne compte pas parmi les lettres redessinées.

### Guide 06 (contrôles), ligne FORME

> … Forme voulue (barre interrompue) : la déclarer, `"formes_voulues"`. **Pochoir** (`"pochoir"` dans le style) : FORME
> attend, pour chaque lettre coupée, les morceaux et les contre-formes que donnent ses ponts (`python3 opt_pochoir.py
> <nom>.json` les liste) ; REPÈRE, BLANCS, ÉQUILIBRE et RÉFÉRENCE mesurent la lettre sans ses ponts. Un style penché :
> `"slant_mid": true` si FIDÉLITÉ lève sur un petit signe.

### Skill font-forge, tableau « Où trouver quoi »

> | un pochoir (des ponts dans les traits), sur n'importe quelle base à traits | clé `"pochoir"` ; `python3 opt_pochoir.py <nom>.json` (les ponts) et `--planche` (la famille) ; règle 35 |

### Skill font-forge-drawing-rules, règle 35 (à remplacer)

> 35. **Dans un pochoir, une règle unique place les ponts : ici, avant chaque intersection.** À chaque jonction DROITE, un
>     trait reste entier (le plein, puis le fût ; sinon celui sur lequel l'autre arrive ; sinon le plus vertical, puis la
>     diagonale descendante) et l'autre s'arrête juste avant lui ; le jour longe son bord, parallèle, d'une largeur fixe
>     (une part du trait). Deux règles passent avant : **on ne coupe jamais une courbe** (un anneau tout en courbe reste
>     fermé ; une panse se sépare seulement du fût, le jour le long du fût) et **un signe garde sa forme** (une coupure au
>     plus, ou aucune). Aucune coupe ne laisse un morceau plus petit qu'un point et demi : le trait reste alors attaché.
>     Une place « d'horloge » posée sur chaque contre-forme se lit comme un semis au hasard (« les placement des ouverture
>     dans pochoir ne sont pas réflechis ils sont trop aléatoire ») ; couper les courbes fait des points qui ne tiennent à
>     rien, et un # coupé partout n'est plus un # (« un hashtag doit ressembler à un hashtag »). Le pochoir minimal (une
>     ouverture par contre-forme) est une autre pratique, plus discrète : à choisir pour du texte court, pas pour du titrage.

### Skill font-forge-qa, retours déjà reçus

> - « les placement des ouverture dans pochoir ne sont pas réflechis ils sont trop aléatoire » → les ponts suivent une
>   règle unique (avant chaque intersection, le long du trait continu), la même pour toutes les lettres (règle 35).
> - « on ne coupe pas les courbes … un hashtag doit ressembler à un hashtag » → pas de pont dans une courbe, aucun
>   morceau plus petit qu'un point et demi (MIETTE dans `opt_pochoir.py`), un signe : une coupure au plus ;
>   `python3 opt_pochoir.py <nom>.json` liste ce qui reste entier et pourquoi.

### Skill generate-font, `lexique.md`, ligne « le pochoir »

> | le pochoir | pas de pochoir · minimal : une ouverture par contre-forme, le reste entier (texte court, clin d'œil) · classique : un pont avant chaque intersection droite, le long du trait continu, courbes et signes entiers (titrage, marquage, affiche) |

### README de la forge, une section

> **Le pochoir, option du moteur (`opt_pochoir.py`).** `"pochoir"` dans le style coupe des ponts dans les traits de
> n'importe quelle base à traits, sans toucher aux recettes : le crochet est dans `build.raw_master`. Une règle unique :
> un pont avant chaque intersection droite, le long du trait continu ; jamais dans une courbe ; aucun morceau plus petit
> qu'un point et demi ; un signe, une coupure au plus. Les ponts sont décidés une fois par style sur un master de
> référence, retenus comme des ancres sur les contours, et coupés sur chaque master le long des deux bords d'une bande ;
> chaque coupe garde sa fenêtre de segments, la police s'interpole. Démonstrations : Ajour (sans) et Persienne (serif),
> `polices/alpha-test/`.

## 7. Lignes de CHANGELOG

```
- **Le pochoir devient une option du moteur** (`forge/opt_pochoir.py`) : `"pochoir": true` coupe des ponts dans les
  traits, sur les bases sans, course, course-titre et serif, sans toucher aux recettes (un crochet dans
  `build.raw_master`). Une règle unique, celle de la photo de référence : un pont AVANT CHAQUE INTERSECTION DROITE — le
  trait continu (plein, fût) reste entier, l'autre s'arrête à un jour de lui, coupé parallèlement à son bord. Par-dessus,
  les deux règles de la personne : on ne coupe jamais une courbe, et un signe garde sa forme (une coupure au plus) ;
  aucun morceau plus petit qu'un point et demi. FORME attend les morceaux et contre-formes que donnent les ponts ; REPÈRE,
  BLANCS, ÉQUILIBRE et RÉFÉRENCE mesurent la lettre sans ses ponts. Sans la clé, aucun point ne bouge (empreinte,
  fontTools). Deux tests.
- **Polices** : Ajour (base sans, 100–700 et pente) et Persienne (base serif, 300–800), LIVRABLE, dans
  `forge/polices/alpha-test/`.
- **Règle 35 réécrite** : dans un pochoir, une règle unique place les ponts — ici, avant chaque intersection ; jamais dans
  une courbe ; un signe garde sa forme.
```

## 8. Images (dossier de travail, `bases/pochoir/`)

- `photo-et-pochoir.png` : la photo de référence à gauche ; à droite Persienne (serif) et Ajour (sans) en 700, capitales,
  chiffres, &, SALOON.
- `ajour-famille.png`, `persienne-famille.png`, `sillage-texte-famille.png`, `sillage-titre-famille.png` : toute la
  famille en 400 et 700, « POCHOIR CARGO 2048 », « pochoir débarqué », « SALOON ».
- `signes-avant-apres.png` : # + × € = % @ & « » / − en grand, la base sans pochoir puis avec, en 400 et 700 (Ajour,
  Persienne) : ils se lisent pareil.
- `rapport-ajour.txt`, `rapport-persienne.txt` : les ponts lettre par lettre, et les intersections laissées entières.

## 9. Limites

- **Contre-formes fermées** : o O 0 Q ° 8 % @ & e (et ce que la règle des courbes laisse fermé) : la police n'est pas
  découpable telle quelle (§ 1). C'est la règle demandée ; à signaler.
- **Intersections laissées entières** par la règle 4 (un morceau serait un point) ou parce que le pont ne tient pas à
  toutes les graisses : en `sans`, T t f x z r k et la barre du A (attachée au trait de gauche), le 4 (barre + diagonale
  attachées), une jonction du w ; en `serif`, k, une jonction du K et du R, Y, e, quelques chiffres (2 5 7). Elles sont
  listées par `python3 opt_pochoir.py <style>.json`, avec la raison. La règle reste la même pour toutes les lettres ; seule
  la taille du morceau qui resterait décide.
- **Le A** : la barre reste au trait de gauche quand la règle 4 l'empêche de s'arrêter deux fois — c'est aussi ce que
  montre la photo ; le H, lui, a sa barre détachée des deux fûts en `sans` (pas sur la photo, où une seule coupe la libère).
- **Becs et empattements** restent à leur trait (la photo les détache) : un bec détaché serait un morceau qui ne tient à rien.
- **Bases au pinceau et au calame** (`encre`, `roseau`) : non essayées.
- Décider les ponts coûte 8 tracés de l'alphabet (quelques secondes) au début de chaque processus ; `check.py` et
  `faire.py` sont un peu plus longs avec l'option.
- `check.py --limite` épaissit au-delà des graisses du style : les ponts y sont rejoués hors de la plage vérifiée.
