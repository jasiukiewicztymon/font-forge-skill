# Joints et variantes contextuelles : ligatures, bouts qui épousent la voisine

> **Un joint change l'espacement.** Côte à côte, deux lettres à barre se tiennent à distance par leurs barres. Une fois
> les barres réunies, cette distance n'a plus de raison : dans la ligature, le second fût se place là où se placerait
> un fût NU après la première lettre (un ı après un t, un l après un f), sans passer sous la boîte de contact des
> parts restées libres (pied du t, crochet du f, point du i). Le mot raccourcit donc un peu : c'est voulu, et
> `joints.py` le signale comme « resserré par le joint ». Relevé à faire à chaque nouveau joint (crénage compris, aux
> graisses extrêmes), puis écrit en formule linéaire de l'épaisseur du trait.
>
> **Un joint ne change pas la lettre qu'il rejoint.** Une barre qui arrive sur un fût meurt DANS son flanc, sous sa tête
> (bout caché) : elle ne le coiffe pas, ne le raccourcit pas, ne le dépasse pas de l'autre côté. Premier dessin du
> « fi » d'Encre : la barre du f passait par-dessus le fût du i et le dépassait à droite ; le i se lisait comme un T.
> Corrigé : le i garde sa hauteur, sa tête en biais et son point, et la barre entre dans son flanc gauche.

Deux lettres peuvent se dessiner ENSEMBLE : une barre commune à deux t (une **ligature**), un r dont le bras change
devant une ronde (une **variante contextuelle**). La police fait la substitution toute seule, à l'usage : on tape
« tt », elle affiche le glyphe `t_t`. C'est un choix de dessin, donc on le fait choisir (guide 03) : 2 à 4 pistes sur
quelques paires, en vraies polices, témoin en premier, et on ne généralise qu'après. Encre porte les deux pistes que
son commanditaire a retenues ; c'est l'exemple de ce guide (dernière section).

## Le mécanisme, en trois gestes

**1. Dessiner le glyphe, sans code Unicode.** Dans les recettes, comme une lettre : `g = G('t_t', None)` puis ses
traits. Le nom dit ce qu'il est : `t_t` (les lettres de la ligature, jointes par `_`), `r.rond` (la lettre, un point,
la variante). Il existe dans tous les masters, avec les mêmes points (mêmes règles que toute recette : guide 04).
Une ligne par glyphe, même si une seule fonction les dessine tous : `aide.py recette <style> t_t` la retrouve.

**2. Déclarer la substitution**, au niveau du module de recettes, à côté de `COMPOSITES` :

```python
LIGATURES = [('f f i', 'f_f_i'), ('t t', 't_t'), ('f i', 'f_i')]     # cette suite de lettres devient ce glyphe
CONTEXTUELLES = [('r', 'a c d e g o q oe', 'r.rond')]                # r devient r.rond DEVANT une de ces lettres
```

Chacune des deux peut être une **fonction du style** quand la liste dépend d'un choix du style — une variante de
lettre qui change le côté d'une voisine (plus bas, « Quand une lettre a des variantes ») :

```python
def CONTEXTUELLES(P):
    var = variantes.acces(P, VARIANTES, __name__)
    rondes = [n for n in RONDES.split() if n not in SANS_PANSE or var(n) not in SANS_PANSE[n]]
    return [('r', ' '.join(rondes), 'r.rond')]
```

**3. Construire.** `build.py` écrit dans chaque UFO un texte de features (`features.fea`) : `liga` pour les ligatures,
`calt` pour les variantes. Les deux sont actives par défaut dans les navigateurs (les limites sont plus bas).
`fontmake` y ajoute `kern` depuis le crénage des UFO, comme avant. Un module qui ne déclare rien ne change rien : pas
de fichier de features, mêmes glyphes, mêmes paires. `build.py` dit ce qu'il a fait :
`substitutions : 12 ligature(s) (liga), 1 variante(s) contextuelle(s) (calt) | glyphes sans code Unicode : …`
(`faire.py` reprend cette ligne dans son compte rendu) et s'arrête en nommant le glyphe si une règle cite un nom qui
n'est pas dessiné.

Ce que le moteur fait pour toi :

- **Les accents suivent.** « Devant e » vaut devant é è ê ë : les lettres assemblées (`COMPOSITES`) dont la base est
  dans la liste y entrent d'office. Un glyphe à part (œ) se cite : `oe`.
- **La plus longue ligature d'abord** (`f f i` avant `f f`), quel que soit l'ordre de ta liste.
- **Les ligatures passent avant les variantes.** `calt` voit donc `t_t`, plus ses deux t : dans « tte », le second t
  ne devient pas `t.rond`. Si l'on retient à la fois un joint et un bout pour la même lettre, il faut la variante
  croisée, et elle se déclare comme les autres : `('t_t', RONDES, 't_t.rond')`.
- **Espacés et crénés comme des lettres.** L'approche est optique comme pour toute lettre. Pour le crénage, une
  ligature a le côté gauche de sa première lettre et le côté droit de sa dernière ; une variante a les côtés de la
  lettre qu'elle remplace (`r.rond` est crénée comme un r : un bras qui avance). Rien à déclarer.
- **`g.chasse_de = 'r'`** (facultatif, dans la recette de la variante) : elle garde LA PLACE de r — son approche
  gauche, sa chasse, et son crénage devant les lettres pour lesquelles elle est déclarée. La lettre qui suit reste
  donc exactement où elle serait après un r, et la longueur des mots ne change pas d'une unité. À poser quand le bout
  va VERS la voisine ; voir « l'approche suit le bout » plus bas. Devant les autres lettres (paires qui ne se
  rencontrent pas : `r.rond` + n), elle est crénée d'après sa forme, comme toute lettre.

## Vérifier

```
python3 aide.py glyphes <nom>.json               # les glyphes sans code Unicode et les substitutions déclarées
python3 check.py <nom>.json | tail -1            # les glyphes nouveaux passent TOUS les contrôles, comme des lettres
python3 build.py <nom>.json out_<nom>            # la ligne « substitutions : … »
python3 joints.py "out_<nom>/<Famille>[wght].ttf" "polices/alpha-test/<Famille>[wght].ttf"
python3 epreuve.py "out_<nom>/<Famille>[wght].ttf" out_<nom>/epreuve.png
python3 planche_construites.py out_<nom>/avant-apres.png "attendre lettre effort — rare travail" "polices/alpha-test/<Famille>[wght].ttf" "out_<nom>/<Famille>[wght].ttf"
```

- **`check.py`** contrôle les glyphes sans Unicode comme des lettres (fidélité, bouts cachés, trait, contact…). La
  table `FORME`, en tête de `check.py`, dit en plus ce qu'on attend d'un joint : une ligature à barre commune fait UN
  morceau et ne ferme rien, le point d'un i reste à part (`f_i` : deux morceaux). Un glyphe nouveau s'y ajoute par son
  nom. Une variante dessinée trop près de sa voisine lève CONTACT (`r.rond a`) : c'est le dessin qu'on corrige.
- **`joints.py`** met le texte en forme avec HarfBuzz, sur la police construite, et dit : chaque suite donne-t-elle
  son glyphe ; la variante se pose-t-elle devant chacune de ses lettres, accents compris, et nulle part ailleurs
  (« rn », « ri », fin de mot) ; de combien un mot s'allonge ou raccourcit quand la substitution s'applique (0 pour
  une variante qui garde sa place ; quelques unités pour une ligature ; au-delà de 20 u, c'est signalé) ; le crénage
  s'applique-t-il toujours (« AV », « ttv », « Tra »). Avec la police d'avant en second argument : features coupées,
  mêmes glyphes, mêmes contours, même crénage pour toutes les paires — ce que verra un logiciel qui n'active rien.
- **`empreinte.py`** (avant de commencer : `--ecrire`, après : `--comparer`) prouve que les lettres existantes n'ont
  pas bougé : seuls les glyphes nouveaux sortent en « différent ». Le crénage, lui, change de hash dès qu'un glyphe
  s'ajoute (ses paires) ; ce qui compte est que `joints.py … avant.ttf` retrouve les paires d'avant à l'identique.
- **L'épreuve standard** montre, en tête, les suites qui déclenchent une substitution (lues dans la police : « ffi ff
  tt ra rc rd… ») : avec les features, puis sans (ligne marquée `-liga -calt`), puis en gras. Une ligne au choix :
  `python3 epreuve.py police.ttf out.png 150 "400|attendre" "400|attendre|-liga,-calt"`. La **page d'essai** de
  `faire.py` reçoit un texte d'exemple « Joints » : les mots que les recettes proposent (`MOTS_JOINTS = "attendre
  lettre effort — rare travail"`, au niveau du module), sinon ces mêmes suites.
- **`planche_construites.py`** fait la planche à montrer : la même ligne dans la police livrée, puis dans la nouvelle
  (dans l'ordre des arguments : l'image d'abord, le texte, puis les polices), à la graisse par défaut et à la plus
  grasse, ligatures et variantes appliquées. Les deux polices portent le même nom : l'étiquette dit leur dossier
  (`alpha-test/<Famille>`, `out_<nom>/<Famille>`). Le texte : les mots de `MOTS_JOINTS`, ou d'autres où chaque
  substitution se pose. Regarde-la toi-même d'abord ; le petit corps se regarde sur `epreuve.py … --petit`.
- `peek.py` prend les noms de glyphes : `python3 peek.py <nom>.json out_<nom>/j.png "t_t r.rond" 64,122 0.4`.
  Regarde chaque glyphe nouveau aux deux graisses extrêmes, puis la paire en vrai texte, en grand ET en petit corps :
  un canal net à 300 px peut se lire comme une soudure à 16 px.

## Dessiner une ligature

- **Avec les pièces des lettres.** Découpe d'abord les lettres en fonctions qui prennent un décalage (`t_fut(g, xo)`,
  `f_fut(g, xo)`, la barre à part) et dessine les LETTRES avec ces mêmes fonctions : la ligature et la lettre ne
  peuvent plus diverger. Vérifie que le dessin des lettres n'a pas bougé (`empreinte.py`).
- **Le pas entre les lettres est celui d'aujourd'hui** : chasse + crénage de la paire, relevés aux cinq graisses
  (`paire.py <nom>.json "t t" "f f" "f i"`) et écrits en formule linéaire (`0.88*X-0.14*W`). Le joint change, pas le
  rythme du mot. Une cote posée à l'œil dans une ligature se voit tout de suite : le mot « respire » autrement.
  Le crénage avance par pas de 5 u et n'est pas linéaire : la formule suit la tendance, à 4 u près en général. Quand
  une paire est tenue par un contact (le bras du f contre le point du i : au plus près à 400, plus lâche à 300), la
  droite passe par les extrêmes pour ne jamais serrer plus qu'aujourd'hui, et la ligature est plus large au milieu
  (Encre, `f_i` : 13 u de plus à 400). On le mesure (`joints.py`) et on le dit.
- **Une barre se lit sur le tracé** (`axe_de`) : pour faire naître un fût dans une barre ou finir une barre dans une
  tête, on lit l'axe de la barre qu'on vient de tracer, on ne le recalcule pas.
- **Le côté droit d'une ligature doit rester celui de sa dernière lettre.** L'approche optique ne regarde que la bande
  de la hauteur d'x. Un bout qui en sort (une barre commune qui finit 45 u plus haut qu'une barre ordinaire, en
  maigre) n'est plus vu : la chasse se compte du fût, et la lettre suivante vient jusqu'à 95 u trop près — à 300 et
  350 seulement, ce qu'aucun contrôle de dessin ne lève. `joints.py` le montre (longueur du mot, par graisse).

Ce qu'Encre a appris (ses barres montent de 6°) :

- **Barre commune** : une barre longue de deux lettres monte de 80 u. On la fait passer à la hauteur nominale au
  MILIEU des deux fûts (22 u plus bas sur la première lettre, 22 u plus haut sur la seconde : un demi-pas × tan 6°).
- **À trois lettres** (ttt, fft…), ce sont les deux DERNIÈRES qui la reçoivent ainsi ; la première la reçoit un pas
  plus bas encore (67 u). La barre finit donc toujours à la même hauteur, dans la bande : voir le point précédent.
- **Barres bout à bout** : deux barres qui montent n'arrivent pas à la même hauteur ; l'écart (pas × tan 6°, 45 u)
  dépasse l'épaisseur d'une barre maigre (39 u). « Bout à bout, chaque lettre intacte » n'existe donc pas tel quel :
  on baisse l'une et on monte l'autre du strict nécessaire pour qu'elles se recouvrent d'une demi-épaisseur à toutes
  les graisses (formule linéaire), et le joint est une marche d'escalier assumée. (Piste non retenue pour Encre.)
- **Devant un i** : une barre qui arrive à sa hauteur nominale dépasse au-dessus de la tête en biais du i. Deux
  issues propres : la barre passe PAR-DESSUS le fût (qui naît alors dans la barre, bout caché, sans sa tête) et le
  dépasse comme la barre du 7 (retenu pour Encre) ; ou elle est coupée le long de la tête du i
  (`c1=g.cutd((xi, X), HEAD)`), barre et tête ne faisant qu'une coupe. Ne jamais la laisser finir « à peu près » dans
  le fût. Le petit bout qui dépasse compte dans l'approche : la lettre qui suit « fi » se tient 2 à 14 u plus loin
  qu'après un i (14 en gras).
- **Le pied d'un t reste où il était.** Devant un autre t, il garde 100 u de blanc en gras. Devant un f (`t_f`,
  `t_t_f`, `f_t_f`), il arrive à 37 u du fût à 700 (0,30 fût) : sous la barre commune, le blanc entre les deux
  lettres est presque clos. C'est l'écart d'aujourd'hui (le crénage de « tf »), mais la barre le fait remarquer.

## Dessiner un bout qui épouse la ronde qui suit

On dessine la variante en REGARDANT la voisine : son contour se lit sur le tracé (`st_d = bowl(...)` puis
`st_d.contours[0]`, contour extérieur en quatre quarts), on le pose où le crénage place la ronde (bord gauche à
l'abscisse `D`, relevée sur la police construite aux cinq graisses puis écrite en formule linéaire), et le bout
s'arrête à une distance `d` de ce contour, coupé dans sa direction (`le_long_de`).

- **La distance est la boîte de contact** (guide 07) : un bout s'approche à un tiers de fût, une face parallèle à la
  panse (un petit flanc) reste à un demi-fût — plus une part fixe, car en maigre un blanc de moins de 30 u ne se lit
  plus et le bout paraît soudé (Encre : `20 + 0,20 fût` pour un bout, `24 + 0,28 fût` pour une face). Une variante
  qui garde sa place garde aussi le crénage de sa lettre : c'est TON dessin qui fixe le blanc, plus le crénage.
  Dessine trop près et le contrôle CONTACT le dit ; dessine d'après un `D` périmé et le canal n'est plus constant.
- **`D` se relève de nouveau** dès que l'approche ou le crénage du style changent (`spacing`, `sb_*`, `kern_*`, une
  lettre redessinée) : c'est une mesure de la police, pas une constante du dessin.
- **L'approche suit le bout.** La chasse d'une lettre part de son point le plus à droite : un bras qu'on allonge
  vers la ronde la repousse d'autant, et le blanc ne se referme pas. `g.sb_adj` n'y peut rien (avec `sb_flanc`, un
  côté ne descend pas sous zéro). C'est le rôle de `g.chasse_de = 'r'` : la variante garde la place de sa lettre, la
  ronde ne bouge pas. À l'inverse, pour une piste où c'est la ronde qui vient (bout raccourci), ne pose rien.
- **Une coupe le long de la panse se pose au COIN le plus proche**, pas sur l'axe du trait. Une barre ou un pied à
  plat rencontrent la panse haut sur l'épaule (ou bas sur le talon), là où elle est presque à plat : la parallèle
  prise au niveau de l'axe fait une lame de 30°. Prise au coin qui regarde la ronde, elle fait 42° (maigre) à 58°
  (gras) : le biais ordinaire d'une coupe.
- **Un bras courbe finit d'équerre, pas coupé.** `flow` avec une coupe prend 0,9 largeur de droit sur la courbe : sur
  un bras court et gras, il n'y a plus de courbe (une bosse). On cherche plutôt, sur la parallèle à la panse, le
  point où l'arc du bras arrive EN TRAVERS d'elle : sa fin ordinaire, d'équerre, est alors parallèle à la ronde.
  La lettre et la variante partagent la fonction du bras (`r_bras(g, fin)`) : seule la fin change.
- **Un arc ou sa tangente ?** Sur une face d'un fût de large, la parallèle à une panse et sa tangente diffèrent de 2
  à 4 u. La coupe droite suffit ; ce qui se voit, c'est le canal constant, pas la courbure de la coupe.
- **Toutes les rondes n'ont pas la même épaule** : a, d, g, o, q, œ se valent à 2 u près ; e et c, dont l'épaule
  fuit davantage, gardent 5 à 11 u de blanc en plus. Un seul dessin tient pour toutes ; pour un canal identique devant
  e et c, il faut une seconde variante (une par famille de rondes).
- **Mesure, ne devine pas** : `python3 paire.py <nom>.json "r a" "r.rond a" "r.rond o"` donne, à chaque graisse, le
  pas de la paire, `D` (où le crénage pose la seconde lettre, dans les cotes de la recette de la première) et le plus
  petit blanc réel, d'encre à encre et en biais. C'est avec lui qu'on relève `D` et qu'on vérifie le canal obtenu.

## Quand une lettre a des variantes (le a à deux étages)

Une variante contextuelle est taillée pour une FORME de voisine. Si le style choisit une autre forme de cette voisine
(`"variantes": {"a": "deux-etages"}`, guide 04), la question se pose lettre par lettre : la forme choisie a-t-elle
encore, là où le bout arrive, ce que le bout épouse ?

- **Le a à deux étages d'Encre n'a plus de panse en haut à gauche** : à la hauteur du bras du r, il présente le départ
  de sa tête, une fin de courbe en retrait. Il n'y a rien à longer. Poussé jusque-là, le bras du r viendrait nez à nez
  avec cette fin de courbe (45 u en maigre), deux bouts de pinceau coupés chacun à sa façon : un accident, pas un
  canal. Encre retire donc le a (et à â ä á) de la liste dans ce style : « ra » garde le r ordinaire, comme « rs » ou
  « rn » ; « ro », « ré », « rœ », « rd »… gardent `r.rond`. Tailler le bras autrement devant cette tête serait un
  dessin nouveau, donc une piste à faire choisir.
- **Comment** : la liste devient une fonction du style (plus haut) et un petit dictionnaire dit quelles formes sortent
  de la liste : `SANS_PANSE = {'a': ('deux-etages',)}`. Rien d'autre ne change : `r.rond` est le même glyphe dans les
  deux styles.
- **Ne lis pas le contour sur la lettre qui varie.** `r.rond` lit la panse sur le d (`st_d`), qui est la même que
  celle du a à un étage et ne dépend d'aucune variante. Lue sur le a, la variante changerait de forme avec lui.
- **À vérifier dans les deux styles** : les contrôles (`check.py` sur un style d'essai qui choisit l'autre forme),
  `aide.py glyphes` (la liste « devant » affichée est celle du style), et `joints.py` sur la police construite.

## Un signe qui se règle sur la lettre d'AVANT (`APRES`)

`CONTEXTUELLES` regarde la lettre qui SUIT. `APRES` est son pendant : le glyphe change selon la lettre qui PRÉCÈDE.

    APRES = [('hyphen', 'a b c d … z oe', 'hyphen.bdc')]      # hyphen devient hyphen.bdc APRÈS une de ces lettres

C'est ce qui permet de centrer les tirets sur l'axe des chiffres (règle 27 du guide 05) sans abîmer les mots : seul,
entre deux chiffres (5-3, -20 %) ou entre deux capitales (A-B), le trait d'union est centré sur la hauteur des
chiffres ; collé à une minuscule (peut-être, Jean-Luc, La Chaux-de-Fonds) il redescend au milieu des minuscules.
Le glyphe d'arrivée se dessine comme les autres, sans code Unicode (`pun('hyphen.bdc', None, …)`) ; build.py écrit
la règle dans la feature `calt` (`sub @apres_1 hyphen' by hyphen.bdc;`), lui donne les côtés et le crénage du trait
d'union, et ajoute les lettres accentuées. Liste ou fonction du style, comme `CONTEXTUELLES`. Pour le voir :
`python3 epreuve.py police.ttf out.png 96 "400|peut-être 5-3 A-B"` (planche_texte.py n'applique pas les substitutions).

## Une forme à la demande : chiffres elzéviriens, jeux de formes (`FONCTIONS`)

`liga` et `calt` sont actives par défaut. D'autres formes ne doivent venir que si le logiciel les demande : les
chiffres elzéviriens d'un texte courant (`onum`), un jeu de formes (`ss01`…). Dessine les glyphes d'arrivée sans code
Unicode (`G('zero.onum', None)`…), puis déclare-les dans les recettes, au niveau du module :

```python
FONCTIONS = {"onum": [(c, c+".onum") for c in ("zero", "one", "two", "three", "four",
                                               "five", "six", "seven", "eight", "nine")]}
```

`build.py` écrit la fonction (`feature onum { sub zero by zero.onum; … } onum;`). `"tabular_figures": true` ne touche
que les chiffres par défaut : les elzéviriens, faits pour le texte courant, gardent leur chasse et leur crénage (des
elzéviriens tabulaires feraient lire « 1908 » comme « 1 908 »). À l'usage : CSS
`font-variant-numeric: oldstyle-nums`, ou la case « chiffres elzéviriens » du logiciel de mise en page. Les chiffres
alignés restent ceux par défaut (signalétique, horaires, prix). Vérifie avec une police CONSTRUITE (`epreuve.py`,
`planche_construites.py`) : `peek.py` dessine les glyphes un à un.

La base `serif-texte` déclare déjà `onum` : ses chiffres sont dessinés dans un cadre (bas, hauteur), une seule
recette pour les deux jeux — 0 1 2 à la hauteur d'x, 6 8 à la capitale, 3 4 5 7 9 sous la ligne (−0,42 x), avec le
trait du bas de casse. Le bas des descendants n'est sur aucun repère de la forge : les recettes le déclarent
(`C.reperes`), `check.py` le lit (REPÈRE).

## Une écriture attachée : d'abord les lettres détachées, ensuite les liaisons

Une écriture attachée se construit en deux temps (guide 05, règle 50). On dessine d'abord une italique normale, aux
lettres DÉTACHÉES, et on la fait valider seule et dans les mots : chaque lettre doit tenir sans liaison. Ensuite
seulement on lie chaque paire de minuscules — de la sortie de l'une à l'entrée de l'autre — par de petites formes
d'entrée et de sortie posées par calt, sans redessiner la lettre. Partir de la liaison (une droite commune où toutes
les lettres entrent et sortent) donne une écriture scolaire, aux lettres déformées. La base `attachee` (Liseron) est
faite ainsi ; son journal raconte les deux temps (`polices/alpha-test/chantiers/attachee.md`).

- **Douze formes par minuscule, posées selon les DEUX voisines** : seule, début, fin et milieu de mot, selon la famille de
  la sortie d'avant. La déclaration `LIAISONS` des recettes (règles « classe derrière, glyphe, classe devant →
  forme ») les écrit en tête de calt. Ni `CONTEXTUELLES` (la lettre qui suit) ni `APRES` (celle qui précède) ne
  suffisent seules : un glyphe n'y reçoit qu'une forme par passage. Seule, ou sans calt, la lettre est la lettre
  validée. Après une lettre liée, la ponctuation et l'espace ne changent rien (la lettre prend sa forme de fin de mot) ;
  les capitales ne se lient pas.
- **Une jonction invisible** : sur la frontière, les deux traits sont droits et se recouvrent ; cinq familles de
  sortie (le crochet d'un fût, le bas d'une ronde, l'épaule d'une ronde, le bout d'un bras, la barre du f), chacune à
  sa hauteur.
- **Une liaison reste hors des formes** (règle 48) : après un fût, une petite boucle ouverte entre par l'extrême gauche
  d'une ronde ; d'une ronde à l'autre, la liaison quitte la panse à son épaule, tangente, descend en arrondi et entre
  dans la suivante à son épaule — elle n'entre dans aucune des deux, et les rondes se rapprochent.
- **On ne rogne pas** (règle 49) : la lettre de gauche garde toute sa forme, c'est l'entrée de la suivante qui
  s'adapte — la barre du f file droit sur le haut d'un fût ; la sortie d'une ronde par le bas (c e œ æ s) prolonge son
  arrondi, large et bas, et un fût se rejoint de côté, en bas ; d'en bas, la liaison file dans la languette du e, qui part
  d'un croisement bas dans sa direction (une boucle d'écriture). Une courbe tourne d'un seul sens (règle 51) : les
  poignées vont vers le sommet des deux tangentes ; `vagues.py` trouve les vaguelettes sur le squelette. Le x est fait
  de deux arrondis (« ɔc »), le z entre par un crochet arrondi, le q se lie par le haut. Un seul s, seul ou lié : le s cursif OUVERT des écritures scolaires (une montée en courbe jusqu'à la
  pointe, le ventre à droite, un crochet court à gauche) ; d'en haut, la liaison va droit à sa pointe et le s
  redescend. Le r descend une seule fois : sa propre famille de jonction, la liaison arrive presque à plat dans le
  flanc de la lettre suivante, sous son sommet ; devant un s, calt lui donne une sortie à plat qui file à la pointe. Les liaisons basses finissent à 35° (`sortie`) et l'air entre les lettres
  est plus large (`blanc_lie` 1,0) : des liaisons longues et douces. La boucle de g j y remonte en une diagonale
  droite, tangente à son demi-tour.
- **L'espacement est celui de l'écriture liée** (règle 47) : le même blanc de flanc à flanc entre deux lettres
  (`blanc_lie`), tenu par la place de chaque jonction ; l'approche optique des lettres détachées ne sert plus, le
  crénage ne joue pas entre deux lettres liées (`LIEES`). Guide 07, « L'écriture liée ».
- **Vérifier** : `python3 joints.py police.ttf` (toutes les paires, calt compris, sans trou ni marche ; il appelle
  `liaisons.py`) et `python3 liaisons.py police.ttf --rythme "minimum mariage bonjour"` (le rythme). La mesure essaie
  tous les points de jonction de la police où les deux lettres ont de l'encre (un bras gardé entier peut passer
  au-dessus de la lettre suivante à l'un d'eux) et retient le premier où la paire se lie. `peek.py` ne montre que des
  glyphes isolés : les liaisons se regardent sur la police construite (`epreuve.py`, `planche_construites.py`), en
  grand et en petit.

## Les limites, à dire au commanditaire

- **Ça ne s'active pas partout.** `liga` et `calt` sont actives par défaut dans les navigateurs et, en général, dans
  les logiciels de mise en page ; dans Word, les ligatures se cochent (Police › Paramètres avancés) ; d'anciens
  logiciels, des terminaux, des champs de saisie les ignorent. À vérifier dans les outils du projet — et le dessin de
  base doit rester bon seul : c'est lui qu'on verra là où rien ne s'active.
- **L'interlettrage casse un joint.** Avec un `letter-spacing` non nul, la norme CSS demande aux navigateurs de ne
  plus appliquer les ligatures : une barre commune disparaît. Une variante contextuelle reste, mais son bout ne tombe
  plus en face de la ronde (resserré, le canal se ferme ; écarté, il redevient un trou). Un titre
  interlettré ne doit pas compter sur ces formes : `font-feature-settings: "liga" 0, "calt" 0` les coupe proprement.
- **Le coût monte vite.** Trois lettres à bout (r, t, f) devant une famille de rondes : 3 glyphes ; avec les rondes
  en deux familles, 6 ; avec les capitales à bras (F, T, L, E, K…), 15 à 20 ; chaque ligature qui précède une ronde
  veut sa variante croisée. Chaque glyphe ajoute 120 à 130 paires de crénage et se contrôle comme une lettre. Encre :
  5 808 paires pour 143 glyphes, 7 353 pour 156 (12 ligatures, 1 variante) ; le fichier .woff2 passe de 39 à 47 ko.
- **Le texte reste du texte** : la recherche, la copie, la césure et les correcteurs voient « tt », pas la ligature.
- **L'espacement** : une ligature fige le pas entre ses lettres (pas de crénage à l'intérieur) ; une variante qui
  garde la place de sa lettre ne change pas la longueur des mots, une variante laissée à l'approche optique la
  change (un bout raccourci resserre « ra » de 40 à 65 u : les lignes ne se coupent plus au même endroit).
- **Écriture attachée** : un interlettrage (`letter-spacing`) écarte les lettres et coupe les liaisons — une écriture
  liée se compose à l'interlettrage 0 ; un logiciel qui ignore calt (certains traitements de texte, un champ de
  formulaire) montre les lettres détachées — la police reste lisible, c'est l'italique validée. Ce qui reste ouvert
  dans Liseron : le « ss » cursif est la paire la plus serrée (lisible, mais la plus proche) ; les capitales, romaines,
  ne se lient pas (choix tenu : il faudrait des capitales cursives, qui sortent vers la minuscule) ; à 700, l'écriture devient dense et la boucle d'entrée se ferme presque (un gras d'enseigne) ;
  c'est une base de titrage.
- **Une police tirée de cette base en hérite.** `nouveau.py pinceau "…"` copie les recettes d'Encre, joints compris.
  Si la nouvelle police change l'approche, le crénage, la montée ou la longueur des barres, les pas des ligatures et
  `D_r` sont à relever de nouveau (`paire.py`, `joints.py`) ; si elle n'en veut pas, retirer `LIGATURES`,
  `CONTEXTUELLES` et les deux sections de glyphes à la fin de ses recettes.

## L'exemple : Encre

Deux pistes ont été retenues sur planche (deux joints et trois bouts proposés, témoin en tête) ; elles sont dans
`encre.py`.

- **Barre commune** (`LIGATURES`, feature `liga`) : `t_t f_f f_t t_f`, `f_i f_f_i` (la barre du f fait un toit au i),
  et les suites de trois qu'on rencontre dans des mots, surtout allemands : `t_t_t t_t_f f_t_t f_t_f f_f_t f_f_f`.
  Une suite qui n'est pas dans la liste se découpe (« tft » donne `t_f` puis t ; « tti » donne `t_t` puis i) et ses
  morceaux sont crénés entre eux comme des lettres. Une seule fonction, `barre_commune(g)`, les dessine toutes avec
  `t_fut`, `f_fut` et les pas `PAS`. « ti », « fl », « ffl » ne sont pas des joints : la piste ne les demandait pas.
- **Bout taillé** (`CONTEXTUELLES`, feature `calt`) : `r.rond`, devant a c d e g o q œ et leurs accents. Le bras
  gagne 46 u à 300, 22 u à 400, 8 u à 550, et recule de 8 u à 700 (le bras ordinaire, un simple bout, s'y approchait
  à un tiers de fût ; une face parallèle à la panse reste à un demi-fût). Canal mesuré : 42 à 62 u devant a d g o q
  œ, 48 à 71 devant c et e. La ronde ne bouge pas : mêmes chasses avec et sans `calt`, à toutes les graisses.
- **Les lettres d'Encre n'ont pas bougé** : t, f et r sont découpés en pièces (`t_fut`, `f_fut`, `r_bras`), leurs
  contours et tout le crénage d'avant sont identiques (empreinte, puis `joints.py` contre la police livrée).

Pour étendre, dans l'ordre où cela coûte :

- **Le bout taillé au t et au f** (dessinés à l'essai, non retenus « pour commencer ») : le pied du t file à plat
  jusqu'au TALON de la ronde, la barre du f jusqu'à son ÉPAULE, coupés le long d'elle au coin le plus proche
  (`taille`, distance d'un bout : `20 + 0,20 fût`) ; `D` relevé pour chaque lettre ; `g.chasse_de`. Ils changent bien
  plus la silhouette que le r (à 400 : pied +55 u, barre +75 ; à 300 : +95 et +120). Il faut avec eux les variantes
  croisées des ligatures qui finissent par t ou f (`t_t.rond`, `f_f.rond`, `f_t.rond`, `t_f.rond`, et celles des
  suites de trois) : sans elles, « cette » et « effort » gardent un bout ordinaire à côté de « tête » et « fort »
  taillés. Et la question du a à deux étages se repose pour chacun : sa petite panse a un talon (le pied du t peut
  s'y tailler, sur un contour à lire à part), elle n'a pas d'épaule à la hauteur de la barre du f.
- **À une autre police** : le mécanisme, les contrôles et les outils sont communs ; le dessin ne l'est pas. Il faut
  découper t et f en pièces dans ses recettes (empreinte à l'appui), relever ses pas et ses `D`, et surtout refaire
  le choix sur planche : une barre commune va de soi quand les barres sont des traits de pinceau qui montent ; dans
  une linéale à barres plates, le joint n'est qu'un blanc comblé ; dans un sérif à gouttes, « fi » est d'abord la
  rencontre d'une goutte et d'un point. Une police à axe de pente doit en plus vérifier ses variantes penchées.
