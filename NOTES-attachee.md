# Base « attachée » (écriture attachée) — notes de fusion

Chantier : une nouvelle BASE de la forge, l'écriture attachée, où les minuscules se lient dans le mot. Code dans un
module nouveau (`forge/attachee.py`) ; crochets minimes dans les fichiers partagés ; README, CHANGELOG, skills et guides
non touchés : les textes à y reporter sont au § 7 et au § 8.

## 0. Où on en est : deux temps, le second est fait

Une première version (police **Sarment**, commit `6a907f7`) partait de la liaison : une écriture scolaire où chaque
minuscule entrait et sortait sur une droite commune. La personne l'a vue et a demandé de construire la base autrement ;
ses mots exacts :

> « le truc de la police liée utilise une font courbé normale et après trouve des racordement avec toutes les
> possibiilitées avec des petites adaptation de lettre si nécessaire mais valide avant déjà les lettre détachées »

D'où deux temps :

- **Temps 1 — commit `20ec0b1`, VALIDÉ.** Une italique normale, monoligne, à la plume ronde, aux lettres DÉTACHÉES
  (police **Liseron**). La personne l'a validée telle quelle : « go pour l'écriture attachée » (crochet court de
  sortie, e à barre montante, f à descendante, v et w en pointe : gardés).
- **Temps 2 — ce commit.** Les liaisons : toutes les paires de minuscules (accents, œ, æ compris) se lient, de la
  sortie de la lettre de gauche à l'entrée de celle de droite, par de petites formes d'entrée et de sortie posées par
  calt ; les lettres validées ne sont pas redessinées. Deux retours de la personne en cours de route (§ 3.1) ont fixé
  l'entrée dans les rondes, la liaison haute, le s cursif, les lignes lissées et un espacement propre à l'écriture
  liée.

Seule (sans voisine, ou dans un logiciel qui ignore calt), chaque lettre est EXACTEMENT celle du temps 1 : le glyphe
par défaut n'a pas bougé (`test_attachee_la_lettre_ne_change_pas`). Sarment reste dans l'historique (`6a907f7`).

## 1. Le style choisi, et pourquoi

**Une italique monoligne à la plume ronde, penchée de 12° par dessin.** C'est la base la plus robuste pour une
écriture qui se lie :

- la plume ronde (trait constant, bouts en demi-disque) est le seul outil où deux traits qui se recouvrent ne laissent
  aucune couture, quel que soit l'angle : une liaison se pose n'importe où sans « marche » ;
- les formes sont celles d'une italique lisible (a et g à un étage, f à jambage, arches qui naissent haut dans le
  fût, u et y en arche retournée) : rien d'une écriture scolaire ;
- chaque minuscule finit par une sortie naturelle et courte, la même partout : c'est d'elle que partent les liaisons ;
- un seul geste par forme (une arche, une panse, une sortie, un jambage) : chaque décision de la charte touche toute sa
  famille, et les formes liées la gardent.

Usages visés : mariage et faire-part, pâtisserie, cosmétique, enseigne, signature (titrage), graisse 300 à 700.

## 2. La charte (une décision par point, tenue partout — règles 42 et 42 bis)

| point | décision |
|---|---|
| outil | plume RONDE : trait constant, chaque bout est un demi-disque ; aucune coupe droite |
| pente | `inclinaison` 12°, appliquée au squelette (les traits gardent leur épaisseur) |
| haut des fûts | un bout rond, sans attaque (i j m n p r u v w y ; montantes b d h k l) |
| arches | h m n r et la panse de b p naissent DANS le fût, haut (`branche` 0,56 x ; panse `branche_panse` 0,62 x), en biais (72°) : la branche de l'italique. u et y sont le n retourné |
| panses de a d g q | nées de même dans le fût de droite : a et g à un étage |
| pied d'un fût qui FINIT la lettre (a d h i l m n t u ı) | LA SORTIE : un crochet court qui tourne sur la ligne et remonte à 50°, identique partout (`crochet`) |
| pied d'un fût suivi d'une arche (h m n p r) | un bout rond |
| jambages | f g j y : le même crochet, en miroir et un peu plus grand, en courbe tendue (`jambage`) ; p q : un bout rond |
| courbes ouvertes | c e s, le haut du f, le bras du r : un bout rond, tangente à ~45° |
| diagonales | k v w x z : droites, bouts ronds ; deux diagonales partagent leur pointe |
| rondes | o est un anneau ; c, e, la panse du œ en dérivent |
| e | un seul geste : la barre part de la gauche, monte, tourne dans la panse, qui repasse par son départ et finit comme le c |
| f | italique à jambage : le haut tourne à droite, le bas à gauche (le même crochet, retourné) |
| point, accents, ponctuation | la même plume ; le point est un disque de 1,25 trait (`dot`) ; le haut du point du i et du t sur le même repère |
| capitales | des romaines écrites à la même plume, penchées de même (Æ ajouté) ; chiffres et signes : la même plume |
| **liaison** (temps 2) | une jonction sur la frontière, droite et recouvrante ; quatre familles de sortie (§ 3.3) ; l'entrée s'adapte à la lettre (§ 3.4) ; le même blanc de flanc à flanc (§ 3.6) |

Proportions : x 450, capitales 680, montantes 760, descendantes −250 ; pas du n 0,50 x + 0,55 trait (`pas_n`).
Fût de 36 u (300) à 84 u (700).

## 3. Le temps 2 : les liaisons

### 3.1 Ce que la personne a demandé (ses mots)

Validation des lettres détachées :

> « go pour l'écriture attachée »

Premier retour sur les liaisons :

> « La jointure des formes arrondies comme un P, un O, un A, etc. Tu peux rajouter une petite boucle qui se boucle pour
> rentrer, voilà pour sortir, et se joint à l'extrême gauche de la nouvelle forme ronde, ou par exemple par un lien qui
> descend. Et puis ainsi on peut avoir une belle jointure, je pense. Et puis en ce qui concerne certaines jointures,
> elles sont trop proches les unes des autres, ou bien elles ont des petites imperfections à cause de la taille. Par
> exemple le Z et le R, mais le R il pourrait faire son arrondi complet, puis après le Z il part un peu en diagonale par
> exemple, ou le I à la place de limiter la courbe du R dans l'écriture attachée. »

Second retour (il passe devant le premier en cas de conflit) :

> « En ce qui concerne, l'écriture liée, la jointure, elle est pas obligée de partir du haut, elle peut partir, par
> exemple, elle doit pas aller vers le haut forcément. Elle peut, par exemple, dans la liaison entre un B et un O, bien
> un P et un A. Ça peut juste être une ligne qui descend presque vers le haut, qui descend, et qui remonte vers le haut
> du A. Par exemple, la liaison entre le O et le U, ça peut être une ligne qui descend un tout petit peu, puis qui
> remonte vers le haut du U. Comme ça, on casse pas la structure. Et puis, essaye de lisser un peu plus les lignes. Par
> exemple, le J, il a une ligne très courbue. Et puis, en ce qui concerne les lettres, par exemple, le S, utilise des S
> liés. Pas les S normaux, parce qu'ils sont très durs à lier. Facilite-toi aussi les tâches. Et puis, les espacements
> ne sont pas du tout bons. Par exemple, le E et le R, ils sont collés presque. Et le I et le E, ils sont trop espacés.
> Le R et le I aussi. Et ainsi de suite. Il faut vraiment travailler aussi l'espacement de cette écriture liée. Elle
> n'est pas comme pour les écritures détachées. »

### 3.2 Les formes, et qui les pose

Chaque minuscule (a–z, ı, œ, æ, et leurs lettres accentuées, assemblées) existe en DIX formes :

| forme | quand | ce qu'elle a de plus que la lettre seule |
|---|---|---|
| `x` | seule (aucune minuscule autour), ou logiciel sans calt | rien : c'est la lettre validée du temps 1 |
| `x.s` | début de mot (une minuscule suit) | sa sortie, prolongée jusqu'à sa frontière droite |
| `x.eb`, `x.ec`, `x.eh`, `x.ek` | fin de mot, selon la famille de la sortie d'avant | une entrée, qui part de sa frontière gauche |
| `x.ebs` … `x.eks` | milieu de mot | l'entrée et la sortie |

calt les pose selon les DEUX voisines : une nouvelle déclaration de recettes, `LIAISONS` (règles « classe derrière,
glyphe, classe devant → forme », écrites en tête de calt ; build.py). Ni `CONTEXTUELLES` (devant) ni `APRES` (derrière)
ne le font seules : un glyphe n'y reçoit qu'une forme par passage. 450 règles, 451 formes liées ; la police passe de
150 à 602 glyphes.

Après une lettre liée, la ponctuation et l'espace ne changent rien : la lettre prend sa forme de fin de mot (sans
sortie), le point, la virgule, l'apostrophe gardent leur place. Le trait d'union bas de casse suit aussi les formes
liées (`APRES`). Les capitales ne se lient pas : « Noé » donne N, puis o en début de mot.

### 3.3 Les jonctions : quatre familles de sortie

Toute sortie finit sur une JONCTION posée sur la frontière droite (la chasse) ; l'entrée de la lettre suivante en part,
sur sa frontière gauche. De part et d'autre, les deux traits sont DROITS et se recouvrent de 2 e : le bout rond de
chacun est caché dans l'autre, la jonction ne se voit pas, à toutes les graisses.

| famille | lettres | la sortie | la jonction |
|---|---|---|---|
| `b` : le crochet d'un fût | a d h i l m n t u ı, g j y (boucle), q (queue), k x (jambe), z (barre) | le crochet continue tout droit à 50° | basse : hauteur `yJ`, direction 50° |
| `c` : le bas d'une ronde | c e œ æ s | le bas de la ronde tourne en crochet, puis tout droit | la même (basse), mais le flanc de la lettre est loin à droite de la jonction |
| `h` : le sommet d'une ronde | o b p | du sommet, elle descend un peu (le CREUX) et file à plat | haute : au fond du creux (`creux` 0,06 x sous la hauteur d'x), à plat |
| `k` : le bout d'un bras ou d'une barre | f r v w | du bout (bras du r entier, barre du f entière, coin du v w), le creux, à plat | la même (haute) |

Les familles `b`/`c` et `h`/`k` ont la même jonction ; elles diffèrent par la place du dernier flanc de la lettre,
dont dépend où mettre la suivante (§ 3.6). La liaison haute « descend un tout petit peu, puis remonte vers le haut » de
la lettre suivante (second retour) : elle ne part plus du haut pour monter, et rien ne barre la hauteur d'x.

### 3.4 Les entrées : où et comment on entre dans une lettre

La lettre suivante ne change pas : son entrée est un trait ajouté, qui part de la jonction et finit SUR elle (un bout
rond caché dans un de ses traits). Après une sortie haute, l'entrée remonte vers le HAUT de la lettre (« comme ça, on
casse pas la structure ») ; après une sortie basse, elle monte.

| premier trait de la lettre | après un fût (`b`) | après c e s (`c`), de loin | après o b p f r v w (`h`, `k`) : le creux, puis on remonte |
|---|---|---|---|
| fût à la hauteur d'x (i j m n p r u y) | de côté, en biais (comme une arche en naît) | en pointe, au haut du fût | en pointe, au haut du fût |
| montante (b h k l) | de côté | de côté, près de la hauteur d'x | de côté, près de la hauteur d'x |
| RONDE (a c d g o q œ æ) | la petite boucle : elle monte et s'enroule dans la ronde par son EXTRÊME GAUCHE, à la tangente verticale | elle épouse le haut de la ronde, à gauche du sommet | elle épouse le haut de la ronde (« remonte vers le haut du A ») |
| e | la petite boucle, dans le départ de sa barre (son extrême gauche) | le haut de l'œil | le haut de l'œil |
| s (cursif, lié) | en pointe, à son sommet | en pointe | elle descend dans un petit val, à mi-hauteur d'x, et remonte raide à la pointe |
| t f | de côté, sous la barre | dans la barre | dans la barre |
| v w | de côté, dans le premier bras | en pointe, au sommet du bras | en pointe |
| x | en pointe, au sommet gauche | en pointe | en pointe |
| z | en pointe, au coin du haut | en pointe | il remonte en diagonale et file dans la barre du haut (« après le r, le z part un peu en diagonale ») |

**Entrer dans une ronde (règle 42 : la même pour toutes).** Jamais un raccord droit dans le flanc d'une rondeur.

- Après un fût (a d h i l m n t u, g j y q k x z), la liaison vient de près et d'en bas : **la petite boucle** du
  premier retour. Elle monte et entre par l'extrême gauche de la ronde à la tangente verticale, et se fond dans le flanc
  qui remonte vers le sommet. C'est une boucle OUVERTE (le flanc de la ronde la ferme à l'œil) : une boucle fermée, en
  monoligne jusqu'au gras (84 u), aurait un œil plus petit que le trait — il se boucherait. Paires : « ao », « no »,
  « mariage » (i→a), « ia », « ue », « do », « ng »…
- Après o b p f r v w, la liaison vient d'en haut : elle descend un peu, puis **remonte épouser le haut de la ronde**
  (« b→o », « p→a », « o→u » du second retour, qui passe devant le « lien qui descend » du premier). Ainsi le a, le o, le
  u gardent leur structure ; rien n'entre dans leur flanc. Paires : « bo », « pa », « vo », « ra », « oa », « wo »…
- Après c e s, la liaison vient de loin et d'en bas : elle monte épouser le haut de la ronde (même arrivée qu'après un
  creux). Paires : « ca », « ea », « so »…

### 3.5 Petites adaptations, lettres cursives, lignes lissées

- **On ne rogne pas.** Le r garde tout son bras, retombée comprise ; sa sortie part du bout du bras, descend un peu et
  file (le creux) — c'est la lettre suivante qui s'adapte : après le r, le i remonte en pointe au haut de son fût
  (« le I à la place de limiter la courbe du R ») et le z part en diagonale. De même : la barre du f reste entière, la
  sortie la prolonge ; le dernier bras de v w tourne à plat en haut sans être raccourci ; le bas du c et du e tourne en
  crochet au lieu de finir en pointe (il est prolongé, pas coupé) ; la jambe du k et du x tourne sur la ligne ; la
  barre du bas du z se prolonge ; g j y ferment leur crochet en boucle, sous la ligne ; le q remonte sa queue.
- **Le s cursif.** Lié, le s est celui de l'écriture (« utilise des S liés ») : la liaison monte en pointe, le trait
  redescend en ventre à droite, tourne en bas et finit en crochet vers la gauche ; il sort par le bas, comme le c.
  Après o b p f r v w, la liaison arrive à plat : elle descend d'abord dans un petit val (jusqu'à mi-hauteur d'x) puis
  remonte raide à la pointe — venue à plat, elle effaçait la pointe et le s se lisait « ɔ » (« nos », « vers »,
  « bosse »). Seul (sans calt, ou s isolé), le s reste le s validé du temps 1 : c'est le glyphe par défaut `s`, et le
  texte détaché garde l'italique validée tout entière. **C'est la seule lettre prise sous sa forme cursive** ; les
  autres se lient en gardant leur forme.
- **Des lignes lissées.** Les jambages (f g j y) tournent en courbe tendue : le fût commence à tourner plus tôt (sur
  1,6 rayon de haut) et le crochet s'ouvre en douceur, sans brusque changement de courbure — dans la lettre seule aussi
  (« le J, il a une ligne très courbue »). La boucle de sortie de g j y croise le fût SOUS la ligne. Les liaisons sont
  des courbes d'un seul tenant, tangentes à la partie droite de la jonction ; une descente (le creux) a toujours une
  longueur d'au moins 1,6 fois sa profondeur (`run`), pour rester sans coude en gras.

### 3.6 L'espacement de l'écriture liée (une règle de dessin nouvelle pour la forge)

> **Dans une écriture liée, c'est la longueur de chaque liaison qui fixe l'espacement.** On vise un rythme régulier :
> entre le dernier flanc d'une lettre (à mi-hauteur d'x) et le premier de la suivante, le MÊME blanc, quelle que soit la
> liaison qui les joint — `blanc_lie` × le blanc intérieur du n (0,85). Pour le tenir, chaque sortie finit à une
> distance connue de son dernier flanc, une par famille (§ 3.3) ; la lettre suivante est posée à ce blanc-là de la
> jonction, et son entrée s'adapte à la distance. L'espacement optique des lettres détachées ne sert plus : il mesure
> des approches, pas des liaisons.

Deux exceptions, écrites : (1) après un bras ou une barre (f r v w), la lettre suivante vient aussi près que la liaison
le permet (le bras couvre déjà le blanc qui suit : r et f, dont le flanc à mi-hauteur est le fût, restent un peu plus
lâches à la mesure, pas à l'œil) ; (2) jamais plus près que la place qu'il faut à l'entrée pour monter ou redescendre
sans revenir en arrière — en gras, où le crochet s'allonge, le blanc grandit un peu ; le s après une sortie haute
prend la place de son val.

Mesure (`python3 liaisons.py police.ttf --rythme "mots"`, nouvelle fonction `liaisons.rythme`) : à mi-hauteur d'x,
les blancs successifs entre les traits qui portent les lettres (fûts, flancs des rondes), dans la lettre et entre deux
lettres ; un raccord ne compte pas (il n'est pas dans la pente des fûts).

[RÉSULTATS]

### 3.7 Les paires reprises

[PAIRES]

## 4. Ce que j'ai ajouté ou changé

### Fichiers

| fichier | contenu |
|---|---|
| `forge/attachee.py` | temps 1 : les recettes de l'italique ; temps 2 : les raccords (`sortie_basse`, `vers_sortie`, `sortie_creux`, `boucle`, `queue_q`, `pied_sortie` ; `depart`, `entrer`, `place`, `cote`), les dix formes de chaque minuscule (`FORMES`), le s cursif, l'æ, les déclarations `LIEES`, `LIAISONS`, `APRES`, `COMPOSITES` des formes accentuées, `MOTS_JOINTS` |
| `forge/liseron.json` | le brief et deux clés : `blanc_lie`, `creux` |
| `forge/polices/alpha-test/Liseron[wght].ttf`, `.woff2` | la police liée |
| `forge/liaisons.py` | `LETTRES` gagne œ æ ı ; nouvelle `rythme()` et l'option `--rythme "mots"` |
| `forge/tests.py` | les tests `test_attachee_*` du temps 1 remplacés par 10 tests (formes et règles, jonctions sur la frontière, la lettre ne change pas, liaisons dans la police construite, rythme régulier, une seule sortie, formes italiques, mesures dans la pente, contrôles adaptés sans affaiblir, signes et trait d'union), toujours avant `if __name__` |

### Clés de style (lues par `attachee.py`)

| clé | rôle | Liseron |
|---|---|---|
| `inclinaison` | pente de DESSIN en degrés, appliquée au squelette ; mesures le long de la pente | 12 |
| `pas_n` | pas des fûts du n, en part de x (plus 0,55 trait) | 0,50 |
| `branche`, `branche_panse` | hauteur où l'arche, la panse naissent dans le fût, en part de x | 0,56 ; 0,62 |
| `sb_stem`, `sb_stem_uc` | approche d'un fût de minuscule, de capitale, [maigre, gras] | [56, 36] ; [100, 84] |
| **`blanc_lie`** (temps 2) | le blanc entre deux lettres liées, de flanc à flanc, en part du blanc intérieur du n | 0,85 |
| **`creux`** (temps 2) | la profondeur du creux d'une liaison haute, sous la hauteur d'x, en part de x | 0,06 |
| `dot`, `espace` | point (en traits), chasse de l'espace | 1,25 ; 330 |

### Crochets dans les fichiers partagés

| fichier | crochet | effet sur les autres bases |
|---|---|---|
| `build.py` | **nouveau** : déclaration `LIAISONS` (`liaisons()`) : classes `@liaison_*` et règles à deux voisines, en tête de calt ; comptées dans le résumé ; leurs formes héritent des cotes de leur lettre (`cotes`) | aucun : sans déclaration, rien n'est écrit |
| `build.py` | **nouveau** : dans `spacing()`, `g.bord_gauche` / `g.bord_droit` : une forme liée commence à sa frontière gauche (son entrée) et finit sur sa jonction (sa sortie) ; l'autre côté reste optique | aucun : attributs absents ailleurs |
| `build.py` | (temps 1) `redresse()` et l'espacement le long de la pente ; (temps 0) `LIEES`, `DEBUT_DE_MOT`, composés sans Unicode, chasses dessinées | aucun |
| `check.py` | **retiré** : les ménagements du temps 0 pour une base `LIEES` sur m et w (BLANCS) et sur o (ÉPAISSEUR, ÉQUILIBRE) — inutiles, puisque le glyphe par défaut est la lettre validée : elle est de nouveau mesurée comme dans toute base | aucun ; Liseron est contrôlé plus strictement qu'au temps 0 |
| `check.py` | (gardé) CONTACT et SERRÉ ne comptent pas comme contact deux minuscules `LIEES` (elles se touchent par construction) ; (temps 1) `dans_la_pente()` | aucun |
| `liaisons.py`, `joints.py` | `liaisons.verifier` mesure chaque paire liée, calt compris, sans trou ni marche ; `joints.py` l'appelle | aucun |
| `nouveau.py` | `BASES['attachee']` : la description de l'écriture liée et ses écarts possibles (`blanc_lie`, `creux`) | aucun |

## 5. Preuves

[PREUVES]

## 6. Images de preuve

Dans `/tmp/claude-0/-home-user-font-forge-skill/59eb9dfa-46fe-57b9-95a5-d7e77e6614f7/scratchpad/bases/attachee/` :

[IMAGES]

## 7. Texte prêt pour les guides, aide.py, les skills

### Guide 03 — tableau « Choisir la base »

```markdown
| écriture attachée (cursive) : mariage, pâtisserie, cosmétique, enseigne, signature | `attachee` | italique monoligne à la plume ronde, penchée par dessin, dont les minuscules se lient (calt) ; titrage, 300-700 |
```

### Guide 10 — nouvelle section, à placer après « Une forme à la demande »

```markdown
## Une écriture attachée : d'abord les lettres détachées, ensuite les liaisons

Une écriture attachée se construit en deux temps. On dessine d'abord une italique normale, aux lettres DÉTACHÉES, et
on la fait valider seule et dans les mots : chaque lettre doit tenir sans liaison. Ensuite seulement on lie chaque
paire de minuscules — de la sortie de l'une à l'entrée de l'autre — par de petites formes d'entrée et de sortie posées
par calt, sans redessiner la lettre. Partir de la liaison (une droite commune où toutes les lettres entrent et
sortent) donne une écriture scolaire, aux lettres déformées.

- **Dix formes par minuscule, posées selon les DEUX voisines** : seule, début, fin et milieu de mot, selon la famille de
  la sortie d'avant. La déclaration `LIAISONS` des recettes (règles « classe derrière, glyphe, classe devant → forme »)
  les écrit en tête de calt. Seule, ou sans calt, la lettre est la lettre validée.
- **Une jonction invisible** : sur la frontière, les deux traits sont droits et se recouvrent ; quatre familles de
  sortie (le crochet d'un fût, le bas d'une ronde, le sommet d'une ronde, le bout d'un bras ou d'une barre).
- **On n'entre jamais dans le flanc d'une ronde** : après un fût, une petite boucle ouverte entre par son extrême
  gauche ; après une liaison haute, l'entrée descend un peu puis remonte épouser le haut de la lettre.
- **On ne rogne pas** : la lettre de gauche garde toute sa forme, c'est l'entrée de la suivante qui s'adapte.
- **L'espacement est celui de l'écriture liée** : le même blanc de flanc à flanc entre deux lettres (`blanc_lie`),
  tenu par la place de chaque jonction ; l'approche optique des lettres détachées ne sert plus.
- **Vérifier** : `python3 joints.py police.ttf` (toutes les paires, sans trou ni marche) et
  `python3 liaisons.py police.ttf --rythme "minimum mariage bonjour"` (le rythme).
```

### Guide 10 — « Les limites », à compléter

« Écriture attachée : un interlettrage (letter-spacing) écarte les lettres et coupe les liaisons ; un logiciel qui
ignore calt montre les lettres détachées — la police reste lisible, c'est l'italique validée. »

### Guide 06 — sous le tableau des alertes

« Une base `attachee` : CONTACT et SERRÉ ne comptent pas deux minuscules liées (elles se touchent par construction) ;
tout le reste mesure la lettre seule, qui est la lettre validée. Les liaisons se vérifient avec `joints.py` (trous,
marches) et `liaisons.py --rythme` (le blanc entre les lettres). »

### aide.py — entrées de `REGLAGES`

```python
'inclinaison': ("pente de DESSIN en degrés, appliquée au squelette (les traits gardent leur épaisseur) ; l'espacement et les ouvertures se mesurent le long de cette pente", "8-14 pour une italique", 'attachee'),
'pas_n': ("pas des fûts du n, en part de x (plus 0,55 trait) : la largeur des minuscules", "0.44-0.56", 'attachee'),
'branche': ("hauteur où l'arche (n m h r) naît dans le fût, en part de x", "0.50-0.66 ; plus haut = plus italique", 'attachee'),
'branche_panse': ("hauteur où la panse de a b d g p q naît dans le fût, en part de x", "0.56-0.72", 'attachee'),
'sb_stem_uc': ("approche d'un fût de capitale [maigre, gras], quand la sortie des minuscules oblige à régler les deux à part", "[90, 75]-[105, 88]", 'attachee'),
'blanc_lie': ("écriture liée : le blanc entre deux lettres, de flanc à flanc, en part du blanc intérieur du n ; il fixe la place de chaque jonction", "0.75-1.0 ; plus petit = plus serré", 'attachee'),
'creux': ("écriture liée : la profondeur du creux d'une liaison haute (après o b p f r v w), sous la hauteur d'x, en part de x", "0.04-0.10", 'attachee'),
```
Et ajouter `attachee` aux modules de `squareness`, `squareness_uc`, `dot`, `cap_ratio`, `sb_stem`, `espace`.

### Skill font-forge — tableau des bases (§ 1) et « Où trouver quoi » (§ 2)

```markdown
| écriture attachée (cursive) : mariage, pâtisserie, cosmétique, enseigne, signature | `attachee` |
```
```markdown
| une écriture attachée : d'abord l'italique aux lettres détachées, validée ; puis les liaisons, paire par paire | base `attachee` ; `guides/10-joints-et-variantes-contextuelles.md`, « Une écriture attachée » ; `python3 joints.py police.ttf` ; `python3 liaisons.py police.ttf --rythme "mots"` |
```
Et dans l'introduction : « sept bases complètes » au lieu de « six » ; la liste des polices de la forge gagne Liseron.

### Skill font-forge-drawing-rules — « Ce que chaque outil impose » et une règle

```markdown
| plume ronde penchée (italique, écriture attachée) | trait constant, bouts ronds ; pente de dessin appliquée au squelette, mesures le long de la pente ; arches et panses nées haut dans le fût, en biais ; une seule sortie par famille ; jambages en crochet miroir, en courbe tendue ; les lettres se valident détachées avant d'être liées |
```
Règle nouvelle, à la suite des règles d'espacement :

```markdown
**L'espacement d'une écriture liée.** Dans une écriture liée, c'est la longueur de chaque liaison qui fixe
l'espacement : entre le dernier flanc d'une lettre et le premier de la suivante, à mi-hauteur d'x, le même blanc,
quelle que soit la liaison (0,85 fois le blanc intérieur du n dans Liseron). Chaque sortie finit à une distance connue
de son dernier flanc ; la lettre suivante est posée à ce blanc-là, et son entrée s'adapte. L'approche optique des
lettres détachées ne s'applique pas : « e r » s'y colle, « i e » et « r i » s'y écartent. Sources : retours de la
personne sur Liseron (« Il faut vraiment travailler aussi l'espacement de cette écriture liée. Elle n'est pas comme
pour les écritures détachées. »).
**Entrer dans une ronde.** Jamais de raccord droit dans le flanc d'une rondeur : après un fût, une petite boucle
ouverte entre par son extrême gauche ; d'en haut, l'entrée descend un peu puis remonte épouser le haut de la lettre.
**On ne rogne pas une lettre pour la lier** : c'est l'entrée de la suivante qui s'adapte (le r garde son bras).
```

### Skill font-forge-qa — à la ligne CONTACT et APPROCHE

« Écriture attachée (`LIEES`) : deux minuscules liées se touchent par construction, CONTACT et SERRÉ ne les comptent
pas ; leurs défauts se lisent avec `joints.py` (trou, marche) et `liaisons.py --rythme` (un blanc qui s'écarte du
rythme : la jonction de la famille est mal placée, ou l'entrée manque de place). »

### generate-font — liste des bases (où l'outil se choisit)

« écriture attachée (italique monoligne à la plume ronde, minuscules liées par calt) : base `attachee` — faire-part,
pâtisserie, enseigne peinte, signature, cosmétique. À ne pas confondre avec `calame` (plume plate) ni `pinceau`. »

### forge/README.md — « Les fichiers »

```markdown
- `attachee.py`, `liseron.json` : la base « écriture attachée » (police Liseron) : l'italique aux lettres détachées,
  et ses liaisons (dix formes par minuscule, posées par calt). `liaisons.py` : la vérification des liaisons sur la
  police construite (appelée par `joints.py`) et leur rythme (`--rythme`).
```

### forge/polices/README.md — tableau alpha-test

```markdown
| Liseron[wght] | attachee | écriture attachée : italique monoligne à la plume ronde, minuscules liées (calt) | 300-700 |
```

## 8. CHANGELOG

```markdown
- **Une septième base : l'écriture attachée** (`attachee`, police Liseron), construite en deux temps. D'abord une
  italique monoligne à la plume ronde, penchée de 12° par dessin, aux lettres détachées — a et g à un étage, f à
  jambage, arches nées haut dans le fût, une seule sortie (un crochet court). Puis les liaisons : chaque minuscule
  (accents, œ, æ compris) a dix formes, posées par calt selon ses deux voisines ; quatre familles de sortie, une
  jonction invisible sur la frontière ; on entre dans une ronde par une petite boucle ou par le haut, jamais par le
  flanc ; le s lié est le s cursif ; seule ou sans calt, la lettre est l'italique validée. LIVRABLE de 300 à 700.
- **L'espacement d'une écriture liée** : le même blanc de flanc à flanc entre deux lettres (`blanc_lie`), tenu par la
  place de chaque jonction ; mesuré par `liaisons.py --rythme`.
- **`LIAISONS`** (déclaration de recettes, `build.py`) : des formes posées selon les deux voisines, en tête de calt ;
  `bord_gauche` / `bord_droit` : une forme liée commence et finit sur ses jonctions.
- **Pente de dessin mesurée le long de la pente** : un style à `inclinaison` est espacé (`build.spacing`) et ses
  ouvertures sont mesurées (`check.py`) dans l'espace droit du dessin. Sans effet sur les autres bases.
- **`liaisons.py`** (appelé par `joints.py`) : sur la police construite, chaque paire de minuscules se lie-t-elle sans
  trou ni marche ; et le rythme (`--rythme`).
```

## 9. Les limites

- **Un interlettrage coupe les liaisons.** `letter-spacing` (CSS) ou l'approche d'un logiciel de mise en page écarte
  les lettres : les jonctions s'ouvrent. Une écriture liée se compose à l'interlettrage 0.
- **Un logiciel qui ignore calt** (certains traitements de texte, un champ de formulaire, un rendu sans mise en forme
  OpenType) montre les lettres détachées : c'est l'italique validée, lisible, mais non liée. Les navigateurs activent
  calt par défaut ; `font-feature-settings: "calt" 0` le coupe.
- **Le crénage ne joue pas entre deux lettres liées** (`LIEES`) : la place de chaque lettre est celle de sa liaison.
- **Les capitales ne se lient pas** : romaines à la même plume ; la minuscule qui suit prend sa forme de début de mot.
  Des capitales cursives liées sont la première piste d'écart.
- **Après r et f, le blanc mesuré est plus grand** : leur bras ou leur barre couvre le blanc qui suit (voulu, § 3.6).
  Le s après o b p f r v w prend un peu plus de place, celle de son val.
- **Gras** : à 700 (fût de 84 u), l'écriture devient dense, la boucle d'entrée et le val du s se ferment presque ; c'est
  un gras d'enseigne. Le petit corps (18 px) se lit, mais c'est une base de titrage.
- **Les ligatures et les variantes à la demande** (ss01…) ne sont pas faites : une liaison les remplace.
- **La taille de la police** : 602 glyphes (450 formes liées) ; woff2 de [WOFF2].
