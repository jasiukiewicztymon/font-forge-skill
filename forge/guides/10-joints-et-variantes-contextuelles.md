# Joints et variantes contextuelles : ligatures, bouts qui épousent la voisine

Deux lettres peuvent se dessiner ENSEMBLE : une barre commune à deux t (une **ligature**), un r dont le bras change
devant une ronde (une **variante contextuelle**). La police fait la substitution toute seule, à l'usage : on tape
« tt », elle affiche le glyphe `t_t`. C'est un choix de dessin, donc on le fait choisir (guide 03) : 2 à 4 pistes sur
quelques paires, en vraies polices, témoin en premier (`planche_joints.py`), et on ne généralise qu'après.

## Le mécanisme, en trois gestes

**1. Dessiner le glyphe, sans code Unicode.** Dans les recettes, comme une lettre : `g = G('t_t', None)` puis ses
traits. Le nom dit ce qu'il est : `t_t` (les lettres de la ligature, jointes par `_`), `r.rond` (la lettre, un point,
la variante). Il existe dans tous les masters, avec les mêmes points (mêmes règles que toute recette : guide 04).

**2. Déclarer la substitution**, au niveau du module de recettes, à côté de `COMPOSITES` :

```python
LIGATURES = [('f f i', 'f_f_i'), ('t t', 't_t'), ('f i', 'f_i')]     # cette suite de lettres devient ce glyphe
CONTEXTUELLES = [('r', 'a c d e g o q oe', 'r.rond')]                # r devient r.rond DEVANT une de ces lettres
```

**3. Construire.** `build.py` écrit dans chaque UFO un texte de features (`features.fea`) : `liga` pour les ligatures,
`calt` pour les variantes. Les deux sont actives par défaut dans les navigateurs (les limites sont plus bas).
`fontmake` y ajoute `kern` depuis le crénage des UFO, comme avant. Un module qui ne déclare rien ne change rien : pas
de fichier de features, mêmes glyphes, mêmes paires. `build.py` dit ce qu'il a fait :
`substitutions : 5 ligature(s) (liga), 3 variante(s) contextuelle(s) (calt) | glyphes sans code Unicode : …`
et s'arrête en nommant le glyphe si une règle cite un nom qui n'est pas dessiné.

Ce que le moteur fait pour toi :

- **Les accents suivent.** « Devant e » vaut devant é è ê ë : les lettres assemblées (`COMPOSITES`) dont la base est
  dans la liste y entrent d'office. Un glyphe à part (œ) se cite : `oe`.
- **La plus longue ligature d'abord** (`f f i` avant `f f`), quel que soit l'ordre de ta liste.
- **Les ligatures passent avant les variantes.** `calt` voit donc `t_t`, plus ses deux t : dans « tte », le second t
  ne devient pas `t.rond`. Si l'on retient à la fois un joint et un bout, il faut la variante croisée, et elle se
  déclare comme les autres : `('t_t', RONDES, 't_t.rond')`.
- **Espacés et crénés comme des lettres.** L'approche est optique comme pour toute lettre. Pour le crénage, une
  ligature a le côté gauche de sa première lettre et le côté droit de sa dernière ; une variante a les côtés de la
  lettre qu'elle remplace (`r.rond` est crénée comme un r : un bras qui avance). Rien à déclarer.
- **`g.chasse_de = 'r'`** (facultatif, dans la recette de la variante) : elle garde l'approche gauche et la chasse de
  r, quoi que fasse son bout. À poser quand le bout va VERS la voisine ; voir « l'approche suit le bout » plus bas.

## Vérifier

```
python3 build.py <nom>.json out_<nom>            # la ligne « substitutions : … »
python3 check.py <nom>.json | tail -1            # les glyphes nouveaux passent TOUS les contrôles, comme des lettres
python3 epreuve.py "out_<nom>/<Famille>[wght].ttf" out_<nom>/epreuve.png
```

L'épreuve standard montre alors, après les mots du projet, les suites qui déclenchent une substitution (lues dans la
police : « ffi ff tt ra rc rd… ») : avec les features, puis sans (ligne marquée `-liga -calt`), puis en gras. Une ligne au choix :
`python3 epreuve.py police.ttf out.png 150 "400|attendre" "400|attendre|-liga,-calt"`.
`peek.py` prend les noms de glyphes : `python3 peek.py <nom>.json out_<nom>/j.png "t_t r.rond" 64,122 0.4`.
Regarde chaque glyphe nouveau aux deux graisses extrêmes, puis la paire en vrai texte, en grand ET en petit corps :
un canal net à 300 px peut se lire comme une soudure à 16 px.

À vérifier sur la police construite (HarfBuzz, ou PIL avec raqm : c'est ce que fait l'épreuve) : « tt » donne `t_t`,
« ra » donne `r.rond a`, « rn » garde `r`, « ré » prend la variante, et le crénage s'applique encore (« AV », « To »),
y compris après une ligature (« ttv »).

## Dessiner une ligature

- **Avec les pièces des lettres.** Découpe d'abord les lettres en fonctions qui prennent un décalage (`t_fut(g, xo)`,
  `f_fut(g, xo)`, la barre à part) et dessine les LETTRES avec ces mêmes fonctions : la ligature et la lettre ne
  peuvent plus diverger. Vérifie que le dessin des lettres n'a pas bougé (mêmes contours avant et après).
- **Le pas entre les lettres est celui d'aujourd'hui** : chasse + crénage de la paire, relevés aux graisses extrêmes
  et écrits en formule linéaire (`p_tt = 0.88*X-0.14*W`). Le joint change, pas le rythme du mot. Une cote posée à
  l'œil dans une ligature se voit tout de suite : le mot « respire » autrement.
- **Une barre se lit sur le tracé** (`axe_de`) : pour faire naître un fût dans une barre ou finir une barre dans une
  tête, on lit l'axe de la barre qu'on vient de tracer, on ne le recalcule pas.

Ce qu'Encre a appris (ses barres montent de 6°) :

- **Barre commune** : une barre longue de deux lettres monte de 80 u. On la fait passer à la hauteur nominale au
  MILIEU des deux fûts (plus bas sur la première lettre, plus haut sur la seconde, d'un demi-pas × tan 6°).
- **Barres bout à bout** : deux barres qui montent n'arrivent pas à la même hauteur ; l'écart (pas × tan 6°, 45 u)
  dépasse l'épaisseur d'une barre maigre (39 u). « Bout à bout, chaque lettre intacte » n'existe donc pas tel quel :
  on baisse l'une et on monte l'autre du strict nécessaire pour qu'elles se recouvrent d'une demi-épaisseur à toutes
  les graisses (formule linéaire), et le joint est une marche d'escalier assumée.
- **Devant un i** : une barre qui arrive à sa hauteur nominale dépasse au-dessus de la tête en biais du i. Deux
  issues propres : la barre passe PAR-DESSUS le fût (qui naît alors dans la barre, bout caché, sans sa tête) et le
  dépasse comme la barre du 7 ; ou elle est coupée le long de la tête du i (`c1=g.cutd((xi, X), HEAD)`), barre et tête
  ne faisant qu'une coupe. Ne jamais la laisser finir « à peu près » dans le fût.

## Dessiner un bout qui épouse la ronde qui suit

On dessine la variante en REGARDANT la voisine : son contour se lit sur le tracé (`st_a = bowl(...)` puis
`st_a.contours[0]`, contour extérieur en quatre quarts), on le pose où le crénage place la ronde (bord gauche à
l'abscisse `D`, relevée sur la police construite aux cinq graisses puis écrite en formule linéaire), et le bout
s'arrête à une distance `d` de ce contour, coupé dans sa direction (`le_long_de`, `taille`).

- **La distance est la boîte de contact** (guide 07) : un bout s'approche à un tiers de fût, une face parallèle à la
  panse (un petit flanc) reste à un demi-fût — plus une part fixe, car en maigre un blanc de moins de 30 u ne se lit
  plus et le bout paraît soudé (Encre : `20 + 0,20 fût` pour un bout, `24 + 0,28 fût` pour une face). Dessine plus
  près que cela et le crénage rouvrira la paire : le canal ne sera plus celui que tu as dessiné.
- **L'approche suit le bout.** La chasse d'une lettre part de son point le plus à droite : un bras qu'on allonge
  vers la ronde la repousse d'autant, et le blanc ne se referme pas. `g.sb_adj` n'y peut rien (avec `sb_flanc`, un
  côté ne descend pas sous zéro). C'est le rôle de `g.chasse_de = 'r'` : la variante garde la place de sa lettre, la
  ronde ne bouge pas, le crénage règle le reste. À l'inverse, pour une piste où c'est la ronde qui vient (bout
  raccourci), ne pose rien.
- **Une coupe le long de la panse se pose au COIN le plus proche**, pas sur l'axe du trait. Une barre ou un pied à
  plat rencontrent la panse haut sur l'épaule (ou bas sur le talon), là où elle est presque à plat : la parallèle
  prise au niveau de l'axe fait une lame de 30°. Prise au coin qui regarde la ronde, elle fait 42° (maigre) à 58°
  (gras) : le biais ordinaire d'une coupe.
- **Un bras courbe finit d'équerre, pas coupé.** `flow` avec une coupe prend 0,9 largeur de droit sur la courbe : sur
  un bras court et gras, il n'y a plus de courbe (une bosse). On cherche plutôt, sur la parallèle à la panse, le
  point où l'arc du bras arrive EN TRAVERS d'elle : sa fin ordinaire, d'équerre, est alors parallèle à la ronde.
- **Un arc ou sa tangente ?** Sur une face d'un fût de large, la parallèle à une panse et sa tangente diffèrent de 2
  à 4 u. La coupe droite suffit ; ce qui se voit, c'est le canal constant, pas la courbure de la coupe.
- **Toutes les rondes n'ont pas la même épaule** : a, d, g, o, q, œ se valent à 2 u près ; e et c, dont l'épaule
  fuit davantage, gardent 5 à 11 u de blanc en plus. Un seul dessin tient pour toutes ; pour un canal identique devant
  e et c, il faut une seconde variante (une par famille de rondes).
- **Mesure, ne devine pas** : `python3 paire.py <nom>.json "r a" "r.rond a" "t.rond o"` donne, à chaque graisse, le
  pas de la paire, `D` (où le crénage pose la seconde lettre, dans les cotes de la recette de la première) et le plus
  petit blanc réel, d'encre à encre et en biais. C'est avec lui qu'on relève `D` et qu'on vérifie le canal obtenu.

## Les limites, à dire au commanditaire

- **Ça ne s'active pas partout.** `liga` et `calt` sont actives par défaut dans les navigateurs et, en général, dans
  les logiciels de mise en page ; dans Word, les ligatures se cochent (Police › Paramètres avancés) ; d'anciens
  logiciels, des terminaux, des champs de saisie les ignorent. À vérifier dans les outils du projet — et le dessin de
  base doit rester bon seul : c'est lui qu'on verra là où rien ne s'active.
- **L'interlettrage casse un joint.** Avec un `letter-spacing` non nul, la norme CSS demande aux navigateurs de ne
  plus appliquer les ligatures : une barre commune disparaît. Une variante contextuelle reste, mais son bout ne tombe
  plus en face de la ronde. Un titre interlettré ne doit pas compter sur ces formes.
- **Le coût monte vite.** Trois lettres à bout (r, t, f) devant une famille de rondes : 3 glyphes ; avec les rondes
  en deux familles, 6 ; avec les capitales à bras (F, T, L, E, K…), 15 à 20 ; chaque ligature qui précède une ronde
  veut sa variante croisée. Chaque glyphe ajoute une centaine de paires de crénage (Encre : 5 808 paires pour 143
  glyphes, 6 692 pour 151), et se contrôle comme une lettre.
- **Le texte reste du texte** : la recherche, la copie, la césure et les correcteurs voient « tt », pas la ligature.
- **L'espacement** : une ligature fige le pas entre ses lettres (pas de crénage à l'intérieur) ; une variante qui
  garde la chasse de sa lettre ne change pas la longueur des mots, une variante laissée à l'approche optique la
  change (un bout raccourci resserre « ra » de 40 à 65 u : les lignes ne se coupent plus au même endroit).

## L'exemple : les pistes d'Encre

`pistes_encre_recettes.py` (les recettes d'Encre + les pistes) et trois styles d'essai `pistes-encre*.json`, qui
disent laquelle dessiner (`"piste_joints": "J1" | "J2"`, `"piste_bouts": "B1" | "B2" | "B3"`). Le témoin est la même
police, features coupées. `python3 planche_joints.py <préfixe> --construire` refait les polices et la planche.
Une fois la piste choisie : ses glyphes et ses deux listes entrent dans les recettes de la police, les autres
sortent du code, les styles d'essai se suppriment.
