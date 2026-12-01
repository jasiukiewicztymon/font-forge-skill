# Le pochoir, option du moteur — notes pour la fusion

> **Option retirée du moteur le 1er décembre 2026, à la demande de l'auteur**, avec ses polices de démonstration (Ajour,
> Persienne) : son code est dans l'historique Git (commit `1a3a39d`, `forge/opt_pochoir.py`).

> Journal du chantier, tel qu'il a été rendu à la fusion (le fichier s'appelait `NOTES-pochoir.md`, à la racine du
> dépôt). Son texte prêt à intégrer est maintenant dans les guides, les skills, `aide.py`, le README de la forge et le
> CHANGELOG (v0.3-alpha). Les principales images de preuve sont gardées dans `images/pochoir/` : `ajour-famille.png`, `lecture-MNWVAXK-ajour.png`, `lecture-MNWVAXK-persienne.png`, `lettres-S0O237-ajour.png`, `lettres-S0O237-persienne.png`, `persienne-famille.png`, `saloon-2048-ajour.png`, `saloon-2048-persienne.png`, `signes-avant-apres.png`.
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
3. Sur la version « avant chaque intersection » :
   > « Ok, pour le pochoir, on va ajouter une règle, c'est que on ne met pas de trucs dans les courbes, du coup on ne coupe
   > pas les courbes. Parfois, ça nous fait apparaître des points qui ne sont connectés à rien. Et puis les symboles un peu
   > plus complexes, comme le hashtag, le plus, la multiplication, etc., ils doivent garder tout de même la forme. C'est-à-dire
   > un hashtag doit ressembler à un hashtag. On peut juste éventuellement rajouter une coupure quelque part, mais dans
   > l'ensemble, ça doit rester un hashtag. Parce que là, typiquement, un hashtag ne ressemble plus du tout à un hashtag, un
   > plus, on ne le croit non plus. Du coup, il faut fixer ça. »
4. Après avoir vu Ajour et Persienne :
   > « OK, maintenant on fait que les coupures dans pochoir, qu'elles peuvent pas être trop proches, parce que s'il y a trop
   > de coupures à un endroit, ça nous crée un vide indésiré. Du coup, fait que justement d'éviter qu'ils soient trop
   > proches. Typiquement le 3, tu coupes quand même sur une courbe. Alors coupe plutôt soit en vertical, soit en
   > horizontal. Genre privilégie des coupures soit sur l'axe X, soit sur l'axe Y, pour garder des coupures relativement
   > simples. Et puis il faut aussi définir si toutes les coupures ont la même largeur ou si on a deux largeurs.
   > Typiquement là c'est un truc très géométrique ce que tu me proposes dans ta démo, surtout dans à jour. Alors là il
   > faudrait que ce soit plutôt un truc géométrique. Alors que persienne, ça allait un peu moins, du coup là on peut un
   > peu plus varier les largeurs des coupures. Puis toutes les lettres elles sont pas obligatoirement coupées quelque part
   > quoi. Même si ça serait bien dans l'idée, mais il faut trouver où on pourrait le couper. Peut-être à la jointure de des
   > deux courbes où c'est un peu plat. Par exemple, en haut d'un S et en bas d'un S, ou bien en haut d'un 0 et en bas d'un
   > 0, ou d'un 2 et à la connexion de la base du 2, en haut du 3 et en bas du 3, à la jointure de la tête et de la base du
   > 7, etc. Ainsi de suite, des trucs comme ça. »
5. Et, une règle qui passe avant les autres :
   > « Pour le pochoir, il faudrait que les coupures ne cassent pas la structure ni la lecture de la lettre. C'est-à-dire
   > qu'on doit toujours pouvoir visualiser la lettre et sa structure. Si par exemple tu coupes tout le bas du M au milieu
   > et tu laisses juste deux colonnes sur les côtés et puis avec des 2 lignes qui descendent vers le centre mais rien au
   > centre, bon, on peut pas forcément comprendre que c'est un M, on peut s'imaginer que c'est un 1 retourné, un 1 à
   > l'endroit. Du coup, il faut qu'on garde quand même la structure des lettres. »

## 1. La règle (texte prêt pour les règles de dessin)

> **Dans un pochoir, une règle unique place les ponts : ici, avant chaque intersection droite, et aux méplats des
> courbes.** Par ordre de priorité :
>
> 0. **La structure d'abord.** La lettre coupée se lit comme la lettre entière : ses traits porteurs restent à leur
>    place. Deux traits en biais qui se rejoignent ne se séparent jamais : la pointe du M, du V, du W, le sommet du A, le
>    croisement du X, le bras et la jambe du K restent entiers. On coupe éventuellement une diagonale contre un fût, en
>    haut (le M), jamais les deux diagonales l'une de l'autre. Une coupe qui rapprocherait la lettre d'une autre lettre à
>    24 px n'est pas faite. La lecture passe avant le nombre de ponts.
> 1. **Des coupes droites.** Chaque coupe est verticale ou horizontale (penchée avec la lettre dans l'italique). Contre un
>    fût ou une barre, elle longe ce trait ; contre une diagonale, elle prend l'axe le plus proche de la perpendiculaire au
>    trait coupé (une diagonale raide se coupe à l'horizontale : la base du 7 sous sa tête).
> 2. **Une courbe ne se coupe qu'à un méplat** : en haut ou en bas, là où sa tangente est horizontale (coupe verticale),
>    à gauche ou à droite, là où elle est verticale (coupe horizontale) — le haut et le bas du S, du 0, du O, du 3, le
>    haut du 2, le sommet de l'arche du n. Jamais dans sa pente. Le méplat peut glisser sur le plat de la courbe (là où sa
>    tangente ne penche que de 10 ou 20°) pour qu'un bout de trait ne devienne pas un point. Une courbe ne se coupe à
>    gauche ou à droite que si elle n'a ni haut ni bas où le faire : le 3 est coupé en haut et en bas, JAMAIS au milieu,
>    là où ses deux lobes se rejoignent. Une courbe qui arrive sur un trait droit à part entière (la panse du D, du P sur
>    le fût ; le cou du 2 sur sa base) s'en sépare si la coupe la traverse presque d'équerre ; deux courbes ne se séparent
>    jamais l'une de l'autre, même là où l'une a un passage droit (le milieu du 3).
> 3. **Un pont avant chaque intersection droite.** Le trait continu (le plein, puis le fût ; sinon celui sur lequel
>    l'autre arrive ; sinon le plus vertical) reste entier, l'autre s'arrête à un jour de lui — un blanc franc, mesuré
>    entre les deux encres. Dans un croisement, il est coupé des deux côtés (un bout d'en face trop court est ôté).
> 4. **Jamais deux coupes trop près** : au moins 0,75 hauteur d'x entre deux ponts d'une lettre (1,5 × x / 2 : la moitié
>    d'une lettre de bas de casse et demie). Plus près, les deux jours se lisent comme un seul trou ; on garde le plus
>    structurant : les jonctions d'abord (devant le plein, le fût), puis les méplats du haut et du bas ; ceux de gauche et
>    de droite seulement pour une lettre encore sans coupe.
> 5. **Aucun morceau qui ne tient à rien** : pas de pièce d'encre ramassée plus petite qu'un point et demi. « Ramassée » :
>    à peu près aussi large que longue, comme un point (aire > 0,6 × étendue²) ; un bout de trait plus long que 1,7 fois
>    sa largeur (le crochet du 3, un bras) n'est pas un point.
> 6. **Un signe garde sa forme** (# + × € = % @ & « »…) : une coupure au plus, d'un seul côté d'un croisement, ou aucune.
>
> Les empattements et les becs restent à leur trait ; points, virgules, guillemets et accents restent pleins.
> Toutes les lettres ne sont pas coupées : pour chacune, on cherche une jonction droite ou un méplat ; on laisse entière
> celle où rien ne tient, et on dit pourquoi.

### La largeur des coupes : constante ou variable

- **`"largeur": "constante"`** — toutes les coupes ont la même largeur, à une graisse donnée (0,45 × trait du bas de
  casse + 22 u, capitales comprises). C'est le pochoir GÉOMÉTRIQUE : à prendre sur une base à trait constant, une linéale
  géométrique, un marquage industriel (Ajour, sur `sans`).
- **`"largeur": "variable"`** — la coupe suit le trait coupé : pleine largeur dans un plein, 0,6 dans un délié (deux
  paliers, `"paliers": [0.6, 1.0]` ; trois possibles, seuils 0,4 et 0,75 du plein). À prendre sur une base à contraste
  (didone, serif) : un jour plein dans un délié l'écraserait, un jour de délié dans un plein ne se verrait pas
  (Persienne, sur `serif`). Jamais plus de trois valeurs, pour rester simple.

### Les deux grandes règles de pochoir, et quand prendre chacune

- **La règle de Crampon** (le premier jet, « une ouverture par contre-forme, désaxée vers 1 h, un pont au plus par
  lettre ») : un pochoir *minimal*, qui ne coupe que là où une contre-forme tomberait. À prendre quand la police doit
  rester une linéale lisible en texte court, avec un clin d'œil « pochoir » discret. Elle n'est plus dans le moteur.
- **La règle classique, « avant chaque intersection »** (le Stencil de 1937, les plaques de caisse, la photo) : un
  pochoir *franc*, où la coupe est un motif. À prendre pour le titrage, le marquage, l'affiche. C'est la règle du moteur,
  avec les règles de la personne par-dessus (structure, coupes droites, méplats, distance, signes).

### Lettres laissées entières (aucun endroit ne tient), avec la raison

Les listes exactes sont dans `rapport-ajour.txt` et `rapport-persienne.txt` (« Sans coupe » et « Ce qui n'a pas été
coupé, et pourquoi »).
- **Ajour** (sans, 81 ponts sur 50 glyphes) — sans coupe : I J K L T V W X f i j k l s t v w x y, °, et les signes
  simples (- – — = − / + × €). Raisons : que des traits en biais (V W X v w x, et la jambe du K sur le bras) ; le
  morceau serait un point au plus gras (L T t f s j J) ; la soudure des traits droits changeait selon la graisse (K, k) ;
  aucune jonction droite ni méplat (I i l, les signes simples).
- **Persienne** (serif, 79 ponts sur 51 glyphes) — sans coupe : I K R T V W X Y b f i j k l t v w x y, et les signes
  simples. Mêmes raisons ; le R garde sa panse (sa coupe la plus sûre laissait ressortir un bout caché de la jambe) ; le
  b, son seul méplat le rapprochait du h à 24 px.

### Revue à l'œil des lettres à pointe et à croisement (A M N V W X Y K Z 4 7), en grand et à 24 px

Images `lecture-MNWVAXK-ajour.png`, `lecture-MNWVAXK-persienne.png` (sans pochoir, puis avec ; 400 et 700 ; en grand, à
24 px et à 24 px agrandi trois fois) :
- **M** : les diagonales se détachent des fûts EN HAUT (jour vertical en `sans`, horizontal sur les déliés en `serif`) ;
  la pointe du bas est entière. Se lit M à 24 px, maigre et gras.
- **N** : une seule coupe, la diagonale détachée du fût gauche en haut (la seconde le rapprochait du H : refusée).
- **V W X** : entiers. **A** : le sommet entier, la barre détachée d'un seul côté (comme sur la photo).
- **K** : entier (bras et jambe en biais). **Y** : en `sans`, un bras détaché du fût ; en `serif`, entier. **Z** : les
  barres détachées de la diagonale (jours horizontaux) ; **4** : la diagonale détachée du fût ; **7** : la tête détachée
  de la base (jour horizontal).
- À 24 px, toutes se lisent comme la lettre entière (contrôle LECTURE, et à l'œil).

### Le 3, le 5, le 6, le 8 et le 9 (retour : « en haut du 3 et en bas du 3 »)

Le 3 de Persienne était coupé horizontalement au milieu à droite, là où ses deux lobes se rejoignent : un méplat de
droite, pris faute de haut et de bas (le crochet du haut devenait un « point » au plus gras), et un pont entre les deux
lobes. Corrigé :
- une courbe qui a un méplat en haut ou en bas n'est jamais coupée à gauche ou à droite ;
- deux courbes ne se séparent jamais l'une de l'autre (le milieu du 3, même là où le lobe a un passage droit) ;
- le méplat peut glisser sur le plat de la courbe (tangente à 10 ou 20°), et un « point » est une pièce ramassée
  (aire > 0,6 × étendue²) : le crochet du 3 n'en est pas un.

Résultat, dans Ajour comme dans Persienne : le 3 est coupé en haut et en bas, verticalement, comme le S et le 0 ; le 6 et
le 9, en haut et en bas ; le 8, en haut et en bas (pas à la taille) ; le 5, son drapeau détaché de la barre et le bas de
sa panse. Images : `lettres-S0O237-ajour.png`, `lettres-S0O237-persienne.png`, et les familles.

## 2. Ce que j'ai ajouté

| Fichier | Quoi |
|---|---|
| `forge/opt_pochoir.py` (nouveau) | l'option : décider les ponts (une fois par style), les couper sur chaque master, le rapport (`python3 opt_pochoir.py <style>.json`) et la planche (`--planche sortie.png`) |
| `forge/ajour.json` (nouveau) | démonstration sur `sans`, `"pochoir": {"largeur": "constante", "jour": [0.45, 22]}` |
| `forge/persienne.json` (nouveau) | démonstration sur `serif`, `"pochoir": {"largeur": "variable", "jour": [0.45, 22], "paliers": [0.6, 1.0]}` |
| `forge/polices/alpha-test/Ajour[slnt,wght].ttf` + `.woff2`, `Persienne[wght].ttf` + `.woff2` | construites par `faire.py` (LIVRABLE) |
| `forge/tests.py` | deux tests, juste avant le bloc `if __name__` : `test_pochoir_ponts`, `test_pochoir_avant_chaque_intersection_droite` |

### Crochets dans les fichiers partagés (tous inertes sans la clé)

- `forge/build.py`, `raw_master` — 3 lignes : si le style a `"pochoir"`, `opt_pochoir.appliquer(P, C, gl)`.
- `forge/check.py` — FORME (dans `run` et dans `cede`) attend les morceaux et contre-formes que donnent les ponts ;
  RÉFÉRENCE, ÉQUILIBRE, REPÈRE et BLANCS mesurent la lettre sans ses ponts. (BOUT CACHÉ : `opt_pochoir` retire les bouts
  que la coupe découvre.)
- Rien dans `pen.py`, `glyphs.py`, `course.py`, `serif.py`, `style.py`, README.md, CHANGELOG.md, `skills/*`, les guides.

## 3. La clé

```json
"pochoir": true
"pochoir": {"largeur": "constante" | "variable", "jour": [0.45, 22], "paliers": [0.6, 1.0], "garder": {"degree": "la raison"}}
```

- `largeur` : `"constante"` (défaut) ou `"variable"` (§ 1). Une liste `[a, b]` (l'écriture d'avant) vaut `"constante"`.
- `jour` : le blanc = a × trait + b.  `paliers` : en largeur variable, deux ou trois parts du jour, du délié au plein.
- `garder` : des lettres laissées entières exprès, avec leur raison.
- Toute autre clé, ou une largeur inconnue, est refusée avec un message.

## 4. Comment le moteur coupe (pour qui retouchera)

- Chaque trait est retrouvé depuis ses contours (axe, demi-largeur). Sur le master de référence, on cherche les
  intersections (où l'axe d'un trait entre dans l'encre d'un autre) et les méplats de chaque courbe (le point le plus
  haut, bas, à gauche, à droite de son contour extérieur, dans un segment courbe).
- **Pont d'intersection** : une bande aux bords verticaux ou horizontaux, ancrée sur le bord du trait continu. Son bord
  côté gardé est placé là où le trait qui s'arrête garde un jour d'au moins `g` avec le trait continu (recherche par
  dichotomie sur les contours échantillonnés, numpy), aux trois masters droits d'essai ; entre eux, il suit l'épaisseur
  linéairement — la police s'interpole. Il ne recule jamais de plus d'un trait et demi (sinon pas de pont).
- **Pont de méplat** : une bande perpendiculaire au trait à son extremum, d'un demi-jour de chaque côté, retrouvée sur
  chaque master (l'extremum suit la graisse et la pente).
- Seul le trait coupé est coupé (et les traits droits qui passeraient dans le jour). Chaque coupe garde sa FENÊTRE de
  segments (mêmes points à toutes les graisses).
- Tout est vérifié sur les masters d'essai (référence, maigre, gras, penchés, mi-pente, et celui où build.py apprend ses
  soudures) : structure, morceaux et contre-formes constants, coupe franche (24° sur un droit, 53° pour une courbe qui
  arrive), le trait qui s'arrête ne touche plus le trait continu, aucun autre trait dans un jour de méplat, pas de miette,
  aucun bout caché qui ressort, aucun trait qui disparaît, soudure stable — puis LECTURE à 24 px.
- **LECTURE** : la lettre est rendue à 24 px (un peu floue), coupée et entière, ainsi que les autres lettres de sa casse
  (et les chiffres pour les capitales). Distance = 1 − corrélation des images (la forme, pas la quantité d'encre). La
  lettre coupée doit rester plus proche de l'entière que de toute autre, et sa distance à la lettre la plus proche ne doit
  pas tomber sous 85 % de celle de l'entière. Au master de référence et au plus gras.

## 5. Preuves

- **Sans l'option, rien ne bouge** : `empreinte.py --comparer` → IDENTIQUE sur les 26 styles, « Aucun point n'a bougé ».
  Les 7 polices de base ont été comparées glyphe par glyphe avec fontTools au premier tour ; `build.py` n'a pas changé
  depuis.
- **Avec l'option** : `faire.py ajour.json`, `faire.py persienne.json` → LIVRABLE ; `check.py` → OK sur Ajour (sans),
  Persienne (serif), Sillage Texte + pochoir (course), Sillage Titre + pochoir (course-titre).
- `python3 tests.py` : tous les tests passent ; `check.py` sur les 7 styles de base : OK.

## 6. Texte prêt pour les guides, l'aide et les skills

### `aide.py`, table `REGLAGES`

```python
'pochoir': ("option du moteur : des ponts coupés dans les traits (opt_pochoir.py) : true, ou {\"largeur\": "
            "\"constante\" | \"variable\", \"jour\": [a, b], \"paliers\": [...], \"garder\": {glyphe: raison}}",
            "coupes droites (verticales ou horizontales), avant chaque intersection droite et aux méplats des courbes ; la "
            "structure d'abord (pointes et croisements entiers, lecture à 24 px) ; deux ponts à 0,75 x au moins ; largeur "
            "constante (géométrique) ou variable (pleins et déliés) ; python3 opt_pochoir.py <style>.json dit ce qui "
            "reste entier et pourquoi", '*'),
```

### Guide 03 (réglages et signatures), après « 4. Les variantes de lettres »

> **4 bis. Le pochoir** : `"pochoir": {"largeur": "constante"}` (une linéale, un marquage) ou `{"largeur": "variable"}`
> (une base à contraste) coupe des ponts dans les traits, sans toucher aux recettes. La structure d'abord : la lettre
> coupée se lit comme l'entière (pointes et croisements entiers). Les coupes sont verticales ou horizontales, avant chaque
> intersection droite (le trait continu reste entier) et aux méplats des courbes (le haut et le bas d'un O, d'un S) ;
> jamais deux à moins de 0,75 hauteur d'x. `python3 opt_pochoir.py <nom>.json` liste les ponts et les lettres laissées
> entières, avec la raison.

### Guide 06 (contrôles), ligne FORME

> … **Pochoir** : FORME attend, pour chaque lettre coupée, les morceaux et contre-formes que donnent ses ponts ;
> REPÈRE, BLANCS, ÉQUILIBRE et RÉFÉRENCE mesurent la lettre sans ses ponts. La lecture à 24 px est vérifiée au moment de
> décider les ponts (`opt_pochoir.py`, LECTURE).

### Skill font-forge, tableau « Où trouver quoi »

> | un pochoir, sur n'importe quelle base à traits | clé `"pochoir"` (largeur constante ou variable) ; `python3 opt_pochoir.py <nom>.json` (les ponts, ce qui reste entier) et `--planche` ; règle 35 |

### Skill font-forge-drawing-rules, règle 35 (à remplacer)

> 35. **Dans un pochoir, une règle unique place les ponts : ici, avant chaque intersection.** La structure d'abord : la
>     lettre coupée se lit comme l'entière — on ne sépare jamais deux traits en biais (la pointe du M, du V, du W, le
>     sommet du A, le croisement du X) ; « si tu coupes tout le bas du M … on peut s'imaginer que c'est un 1 retourné ».
>     Les coupes sont droites, verticales ou horizontales : contre un fût ou une barre, elles le longent ; contre une
>     diagonale, elles prennent l'axe le plus proche de la perpendiculaire. Une courbe ne se coupe qu'à un méplat (en
>     haut, en bas, à gauche, à droite), jamais dans sa pente. Deux coupes d'une lettre restent à 0,75 hauteur d'x au
>     moins (« s'il y a trop de coupures à un endroit, ça nous crée un vide indésiré »). Aucun morceau plus petit qu'un
>     point et demi ; un signe garde sa forme (une coupure au plus). Largeur constante pour un pochoir géométrique,
>     variable (pleine dans un plein, réduite dans un délié) pour une base à contraste. Toutes les lettres ne sont pas
>     coupées : on cherche une jonction droite ou un méplat, et on laisse entière celle où rien ne tient.

### Skill font-forge-qa, retours déjà reçus

> - « les placement des ouverture dans pochoir ne sont pas réflechis ils sont trop aléatoire » → une règle unique (35).
> - « on ne coupe pas les courbes … un hashtag doit ressembler à un hashtag » → méplats seulement, signes : une coupure.
> - « qu'elles peuvent pas être trop proches … privilégie des coupures soit sur l'axe X, soit sur l'axe Y » → DISTANCE
>   (0,75 x) et coupes droites ; largeur constante ou variable.
> - « il faut qu'on garde quand même la structure des lettres » → pas de pont entre deux traits en biais ; LECTURE à 24 px.

### Skill generate-font, `lexique.md`, ligne « le pochoir »

> | le pochoir | pas de pochoir · minimal : une ouverture par contre-forme (texte court) · classique : coupes droites avant chaque intersection droite et aux méplats, structure entière ; largeur constante (géométrique) ou variable (pleins et déliés) |

### README de la forge, une section

> **Le pochoir, option du moteur (`opt_pochoir.py`).** `"pochoir"` dans le style coupe des ponts dans les traits de
> n'importe quelle base à traits, sans toucher aux recettes (un crochet dans `build.raw_master`). Coupes verticales ou
> horizontales, avant chaque intersection droite et aux méplats des courbes ; la structure et la lecture d'abord ; deux
> ponts jamais trop près ; largeur constante ou variable. Démonstrations : Ajour (sans) et Persienne (serif).

## 7. Lignes de CHANGELOG

```
- **Le pochoir devient une option du moteur** (`forge/opt_pochoir.py`) : `"pochoir"` coupe des ponts dans les traits,
  sur les bases sans, course, course-titre et serif, sans toucher aux recettes (un crochet dans `build.raw_master`).
  Coupes VERTICALES OU HORIZONTALES, avant chaque intersection droite (le trait continu reste entier) et aux MÉPLATS des
  courbes (le haut et le bas d'un O, d'un S, d'un 3) ; la STRUCTURE d'abord : pointes et croisements entiers, lecture
  vérifiée à 24 px ; deux ponts à au moins 0,75 hauteur d'x ; aucun morceau plus petit qu'un point et demi ; un signe,
  une coupure au plus. Largeur `"constante"` (géométrique) ou `"variable"` (pleins et déliés). FORME attend les morceaux
  que donnent les ponts ; REPÈRE, BLANCS, ÉQUILIBRE, RÉFÉRENCE mesurent la lettre sans ses ponts. Sans la clé, aucun
  point ne bouge. Deux tests.
- **Polices** : Ajour (sans, largeur constante, 100–700 et pente) et Persienne (serif, largeur variable, 300–800),
  LIVRABLE, dans `forge/polices/alpha-test/`.
- **Règle 35 réécrite** : dans un pochoir, une règle unique place les ponts — la structure d'abord, coupes droites,
  méplats, distance minimale.
```

## 8. Images (dossier de travail, `bases/pochoir/`)

- `ajour-famille.png`, `persienne-famille.png` : toute la famille en 400 et 700, « POCHOIR CARGO 2048 », « pochoir
  débarqué », « SALOON » — APRÈS ; `avant-v4/ajour-famille-avant.png`, `avant-v4/persienne-famille-avant.png` : AVANT
  (la version précédente).
- `lecture-MNWVAXK-ajour.png`, `lecture-MNWVAXK-persienne.png` : M N W V A X K sans pochoir puis avec, en grand et à
  24 px, 400 et 700.
- `lettres-S0O237-ajour.png`, `lettres-S0O237-persienne.png`, `saloon-2048-ajour.png`, `saloon-2048-persienne.png` : les
  lettres citées et « SALOON 2048 », en grand et à 24 px, sans pochoir puis avec.
- `signes-avant-apres.png`, `photo-et-pochoir.png`, `sillage-texte-famille.png`, `sillage-titre-famille.png`.
- `rapport-*.txt` : les ponts lettre par lettre, les lettres sans coupe et pourquoi.

## 9. Limites

- **Contre-formes** : une lettre peut garder une contre-forme fermée quand aucun méplat ni jonction ne tient (e en
  `sans`, a…) : la police se lit comme un pochoir, elle n'est pas forcément découpable telle quelle.
- **Moins de ponts** qu'avant : la structure, la distance et la règle du point passent avant (§ 1, liste des lettres
  entières). En gras, beaucoup de petits morceaux deviendraient des points : la décision étant la même à toutes les
  graisses, la lettre reste alors entière partout.
- LECTURE est une mesure d'image simple (corrélation à 24 px) : elle repère une lettre qui glisse vers une autre, pas
  toutes les gênes ; la revue à l'œil (§ 1) la complète.
- Becs et empattements restent à leur trait (la photo les détache). Bases `encre` et `roseau` non essayées.
- Décider les ponts coûte une vingtaine de secondes par style et par processus (mesures numpy, rendus à 24 px).
