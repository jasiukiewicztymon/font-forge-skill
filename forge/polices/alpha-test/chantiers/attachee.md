# Base « attachée » (écriture attachée) — notes de fusion

> Journal du chantier, tel qu'il a été rendu à la fusion (le fichier s'appelait `NOTES-attachee.md`, à la racine du
> dépôt). Son texte prêt à intégrer est maintenant dans les guides, les skills, `aide.py`, le README de la forge et le
> CHANGELOG (v0.3-alpha). Les images de preuve sont gardées dans `images/attachee/` : `epreuve-finale.png`, `tour10-espacement-avant-apres.png`, `tour9-avant-apres.png`, `tour9-essai-avant-apres.png`, `tour8-verification.png`, `s-0-avant-val-noy.png` à `s-5-retenu.png`, `temps1-alphabet.png`, `temps1-lettres-seules.png`, `temps1-mots.png`, `temps1-epreuve.png`, `temps1-epreuve-petit-corps.png`, `temps1-hauteurs.png`, `temps1-coherence.png`.

Chantier : une nouvelle BASE de la forge, l'écriture attachée, où les minuscules se lient dans le mot. Code dans un
module nouveau (`forge/attachee.py`) ; crochets minimes dans les fichiers partagés ; README, CHANGELOG, skills et guides
non touchés : les textes à y reporter sont au § 7 et au § 8.

## 0. Où on en est : deux temps, puis un troisième tour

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
- **Troisième tour — les liaisons reprises (§ 10).** Après avoir vu la police livrée, la personne a demandé des
  liaisons qui restent hors des rondes, des s d'une seule largeur et mieux tracés, une languette du e jamais
  déformée, et la barre du f droit sur le haut d'un fût. Le § 10 dit ce qui a changé ; il passe devant les § 3.3 à
  3.5 là où ils diffèrent (cinq familles de sortie au lieu de quatre, douze formes au lieu de dix).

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
| s | le s CURSIF : en pointe, à son sommet | le s cursif, en pointe | le s VALIDÉ (l'italique) : elle épouse son haut, comme celui d'une ronde |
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
- **Le s cursif.** Lié après une sortie basse (un fût, c e s) ou en début de mot, le s est celui de l'écriture
  (« utilise des S liés ») : la liaison monte en pointe — c'est son côté gauche —, le trait redescend en ventre à droite,
  tourne en bas et finit en crochet vers la gauche ; il sort par le bas, comme le c. **Après o b p f r v w, le s reste le
  s validé** (l'italique du temps 1), dont la liaison épouse le haut comme celui d'une ronde, et qui sort par le bas de
  même. Venu d'en haut, le s cursif n'a plus de côté gauche, et aucune liaison ne le rend lisible : montée à la pointe,
  « nos » se lit « noɔ » ; un val avant la pointe, « noy » ; une descente jusqu'en bas, « nous » ; refermé en bas,
  « noo » (les quatre ont été essayés à la reprise, images `s-*.png`). Seul (sans calt, ou s isolé), le s est le s
  validé : c'est le glyphe par défaut `s`, et le texte détaché garde l'italique validée tout entière. **C'est la seule
  lettre prise sous une autre forme** ; les autres se lient en gardant leur forme.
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
sans revenir en arrière — en gras, où le crochet s'allonge, le blanc grandit un peu ; après un bras, le s validé laisse libre la partie
droite de la liaison.

Mesure (`python3 liaisons.py police.ttf --rythme "mots"`, nouvelle fonction `liaisons.rythme`) : à mi-hauteur d'x,
les blancs successifs entre les traits qui portent les lettres (fûts, flancs des rondes), dans la lettre et entre deux
lettres ; un raccord ne compte pas (il n'est pas dans la pente des fûts).

Résultats sur la police livrée (`liaisons.py --rythme`, le blanc VU entre deux lettres, en unités) :

| mot ou paire | 400 | 700 | lecture |
|---|---|---|---|
| nn | 164 | 161 | la référence |
| minimum | 160 – 164 | 154 – 166 | régulier |
| bonjour | 161 – 178 | 155 – 204 | régulier ; en gras, j→o s'ouvre (la boucle du j s'allonge) |
| er · ie · ri | 183 · 163 · 204 | 162 · 171 · 188 | « er » n'est plus collé, « ie » n'est plus lâche ; « ri » reste un peu plus ouvert (le bras du r, voulu) |
| bo · pa · ou | 176 · 176 · 176 | 163 · 163 · 162 | les liaisons hautes au même blanc que les autres |
| nos · vers | 169 191 · 189 183 236 | 181 155 · 194 161 211 | r→s le plus ouvert : le bras du r, puis la panse du s validé |
| assis | 141 85 169 140 | 125 66 169 125 | **s→s serré** (85 et 66) : la montée du s cursif est son flanc, elle part de la jonction |

Le test `test_attachee_rythme_regulier` tient « minimum », « bonjour », « nanon » à 1,25 près, et er, ie, ri, bo, pa, ou
entre 0,8 et 1,3 fois « nn » (à 400). **Reste ouvert** : le « ss » cursif, serré (lisible, mais c'est la paire la plus
proche) — première piste pour un prochain tour.

**Un max adouci (FIDÉLITÉ).** La place d'une lettre liée est le plus grand de deux termes qui dépendent de la graisse :
le blanc voulu (il diminue quand la graisse monte) et le plancher où l'entrée a la place de monter (il augmente). Un `max`
franc fait un coude ; tombé entre deux masters (« e.eb », vers 450), l'interpolation ne le suit pas : 3,2 u d'écart,
FIDÉLITÉ en alerte. `max_doux` (attachee.py) arrondit le coude (au plus 4 u au-dessus des deux termes quand ils sont
égaux) : le pire écart de linéarité tombe à 1,5 u. Une leçon générale pour le contrôle FIDÉLITÉ : une valeur qui dépend de
la graisse ne doit pas changer de régime entre deux masters ; si elle doit choisir entre deux règles, sans coude.

**La place du s validé après un bras.** Après r f v, la lettre suivante vient aussi près que la liaison le permet.
Le s validé y est placé depuis son flanc à mi-hauteur (le rythme), mais le bord de sa panse du haut, plus à gauche,
avalait alors la partie droite de la liaison (`liaisons.py` : « les deux traits ne se recouvrent pas à la jonction »,
r.s s.ek, f.s s.ek, v.s s.ek). Un plancher le tient à 0,04 x de la fin de cette partie droite.

### 3.7 Les paires reprises

| retour de la personne | ce qui a changé |
|---|---|
| entrer dans les rondes (p, o, a…) par une petite boucle ou un lien qui descend | après un fût, la petite boucle ouverte entre par l'extrême gauche ; d'en haut, le lien descend un peu et remonte épouser le haut |
| b→o, p→a, o→u : « une ligne qui descend un tout petit peu, puis qui remonte vers le haut » | la liaison haute : le creux (0,06 x sous la hauteur d'x), puis l'entrée remonte au haut de la lettre |
| r→z, r→i : « le R pourrait faire son arrondi complet », « le I à la place de limiter la courbe du R » | le r garde tout son bras ; le z part en diagonale, le i remonte en pointe au haut de son fût |
| jointures trop proches, imperfections à la taille | jonctions droites et recouvrantes sur la frontière ; 2500 paires sur 2500 sans trou ni marche, à 300, 400 et 700 |
| « lisser un peu plus les lignes », le j trop courbé | jambages en courbe tendue (f g j y), aussi dans la lettre seule |
| « utilise des S liés » | le s cursif après un fût, c e s et en début de mot ; après o b p f r v w, le s validé, lié par le haut (le s cursif venu d'en haut se lisait « ɔ », « y » ou « u » : § 3.5) |
| l'espacement : « e r collés », « i e » et « r i » trop espacés | l'espacement de l'écriture liée (§ 3.6) : le même blanc de flanc à flanc, tenu par la place de chaque jonction |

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
| `liaisons.py`, `joints.py` | `liaisons.verifier` mesure chaque paire liée, calt compris, sans trou ni marche ; `joints.py` l'appelle. À la reprise : la mesure essaie TOUS les points de jonction de la police où les deux lettres ont de l'encre (un bras gardé entier peut passer au-dessus de la lettre suivante à l'un d'eux) et retient le premier où la paire se lie | aucun |
| `nouveau.py` | `BASES['attachee']` : la description de l'écriture liée et ses écarts possibles (`blanc_lie`, `creux`) | aucun |

## 5. Preuves

| commande | résultat |
|---|---|
| `python3 faire.py liseron.json` | **LIVRABLE** : aucun contrôle en alerte (FIDÉLITÉ : 2,3 u au plus, après `max_doux`) ; 602 glyphes, 450 règles de liaison |
| `python3 liaisons.py "polices/alpha-test/Liseron[wght].ttf"` | 2500 paires liées sans trou ni marche sur 2500, à 300, 400 et 700 (trait à la jonction : 35,8–36,5 u ; 48,0–48,7 u ; 84,0–84,2 u) |
| `python3 tests.py attachee` | 10/10 |
| `python3 joints.py "polices/alpha-test/Liseron[wght].ttf"` | les liaisons comme ci-dessus ; ses lignes LONGUEUR (« normal pour une variante laissée à l'approche optique ») sont attendues : la place d'une lettre liée est celle de sa liaison |

## 6. Images de preuve

Dans `images/attachee/` :

- `epreuve-finale.png` : les liaisons demandées, des mots, le s, les jambages, les rondes, les liaisons hautes et un
  texte, à 300, 400 et 700 (rendu par Chromium, calt actif) ;
- `s-0-avant-val-noy.png` … `s-5-retenu.png` : le s après o b p f r v w, les cinq essais de la reprise (val : « noy » ;
  pointe : « noɔ » ; descente : « nous » ; s fermé : « noo » ; retenu : le s validé, lié par le haut) ;
- `tour8-verification.png` : « ie se rs vers assis ax az os » à 400 et 700, après la vérification du huitième tour
  (§ 14.4) ;
- `temps1-*.png` : le temps 1 validé (l'alphabet, les lettres seules, les mots, les hauteurs, la cohérence, les épreuves).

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
  flanc ; lié, le s est le s cursif (après o b p f r v w, le s validé, lié par le haut) ; seule ou sans calt, la lettre est l'italique validée. LIVRABLE de 300 à 700.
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
  Le s validé, après o b p f r v w, garde libre la partie droite de la liaison : r→s est la paire la plus ouverte.
- **Gras** : à 700 (fût de 84 u), l'écriture devient dense, la boucle d'entrée se ferme presque, et le « ss » cursif est la paire la plus serrée ; c'est
  un gras d'enseigne. Le petit corps (18 px) se lit, mais c'est une base de titrage.
- **Les ligatures et les variantes à la demande** (ss01…) ne sont pas faites : une liaison les remplace.
- **La taille de la police** : 602 glyphes (450 formes liées) ; woff2 de [WOFF2].

## 10. Le troisième retour : les liaisons reprises

### 10.1 Ce que la personne a demandé (ses mots)

> « Les S que tu as fait, les S liés là, parfois ils sont fins, parfois ils sont pas fins. Il faut que y ait à peu près
> tout le temps la même largeur, que ce soit plutôt la largeur plus large que la moins large. Ensuite, la liaison entre
> le B et le O, ou justement des formes rondes, fait qu'elle soit un arrondi mais qui rentre pas à l'intérieur de ces
> formes, pas seulement à l'extérieur. Comme ça, on réduit aussi un peu la distance entre les deux formes rondes.
> Ensuite, par exemple, si on a un E et un R, fait que le E se voit en bas du R, quelque part en bas, comme ça, il n'y
> a pas cette déformation de la languette du E, comme ça fait avec le I et le E. Ouais, même la même chose pour par
> exemple, le O, le U. Il faudra que la liaison ne rentre pas à l'intérieur du O et vienne sur le haut du U. Sinon,
> c'est surtout les S qui sont à retravailler parce qu'ils sont inconstants, leurs tracés sont moches. […] Puis il y a
> certaines lettres, par exemple, comme le F et le I, ils sont pas obligatoirement collés si t'as pas de moyen de le
> coller facilement. T'enlèves le petit arrondi en haut du I et tu colles directement le F, honnêtement. Après, par
> exemple, tu peux aussi faire des variantes où les majuscules ne se collent pas aux minuscules ou bien se collent,
> c'est à toi de voir. »

### 10.2 Ce qui a changé

| retour | ce qui a changé | où |
|---|---|---|
| « parfois ils sont fins, parfois ils sont pas fins […] la largeur plus large » ; « leurs tracés sont moches » | le s cursif prend la largeur du s validé (0,70 pas du n) et sa panse du bas, nœud pour nœud : seule sa tête change (une pointe au lieu de la panse du haut). Son dos est en S : il tombe raide sous la pointe, puis s'ouvre en ventre (un dos d'un seul arrondi faisait un « δ »). Son crochet est plus court : il ne referme pas la panse sur la montée, même en gras (sinon un trou à 500, MORCEAUX) | `attachee.py`, le s |
| « la liaison entre le B et le O […] un arrondi mais qui rentre pas à l'intérieur de ces formes […] on réduit aussi un peu la distance » ; « que la liaison ne rentre pas à l'intérieur du O et vienne sur le haut du U » | la sortie de o b p partait du sommet et descendait aussitôt : elle coupait l'épaule de la ronde. Elle part maintenant de l'ÉPAULE, tangente (45° sous l'horizontale, `epaule`), descend en arrondi jusqu'au fond de la liaison (`creux_rond`, 0,15 x sous la hauteur d'x) ; l'entrée dans une ronde remonte, symétrique, jusqu'à son épaule gauche. La liaison reste dehors, et les rondes se rapprochent (« oo » : 177 u entre les lettres, comme « nn »). Devant un fût (« ou »), l'entrée remonte en pointe au haut du fût | une famille de sortie par hauteur : `C.haut` ; `sortie_epaule`, `tangente`, `tangente_arc` |
| « si on a un E et un R, fait que le E se voit en bas du R […] pas cette déformation de la languette du E, comme ça fait avec le I et le E » | après c e s, un fût de la hauteur d'x se rejoint de côté, en bas (comme après un fût), au lieu d'une montée jusqu'en haut qui longeait le e (« er », « en », « ei ») ; après un fût, la liaison entre dans le flanc gauche du e SOUS la languette, tangente, au lieu de la petite boucle qui entrait dans le départ de la languette (« ie ») | `fut()`, `cibles_e` |
| « le F et le I […] T'enlèves le petit arrondi en haut du I et tu colles directement le F » | la barre du f a sa propre famille de sortie, `f`, à sa hauteur (sans creux) : devant un fût, elle file droit sur son haut, qui perd son bout rond dans le coin (« fi », « fn », « fu ») ; devant une barre, elle file dedans (« ft », « fz ») ; devant ce qui est à sa hauteur (v w x, le haut du s), elle arrive à plat. Douze formes par minuscule au lieu de dix, 550 règles de liaison, 702 glyphes | `SORTIES['f']`, groupe d'entrée `F` |
| « tu peux aussi faire des variantes où les majuscules ne se collent pas aux minuscules ou bien se collent, c'est à toi de voir » | gardées non liées : des capitales romaines n'ont pas de sortie ; les lier demanderait des capitales cursives, qui sortent vers la minuscule — la première piste d'un prochain tour | — |

Deux contrôles ont aidé à finir : DENT sur b h k l après le f (la barre arrivait sous sa hauteur sur une montante : elle y arrive maintenant à plat, à la hauteur d'x) ; `liaisons.py` sur f+v et f+w (le premier bras tombait sur la jonction : un peu de barre droite avant son coin, `recul`).

### 10.3 Preuves

Cette version n'a pas été livrée : les § 11 et 12 l'ont remplacée.

## 11. Le quatrième tour : un seul s, l'arrondi du e prolongé

### 11.1 Ce que la personne a demandé (ses mots)

> « J'ai pas envie d'avoir deux styles de S dans la même police. […] Alors, décide-toi lequel tu veux. Et puis, le S,
> la liée que t'as fait, les courbes, elles sont dégueulasses. […] Ensuite, le E, quand il se joint à une lettre qui a
> une barre verticale, par exemple le N, le R, etc., sa courbe, elle est déformée. Moi, j'ai envie que ça joigne la
> lettre naturellement sans déformer la courbe. C'est-à-dire, soit tu prolonges un peu l'arrondi en bas du E pour que
> ça fasse pas un je viens en haut et après je m'aplatis. Mais ce que tu fais, tu allonges l'arrondi comme ça,
> naturellement, il arrive facilement à là où il doit arriver. Ensuite, la même chose avec le S. Allonge, parce
> qu'après, le souci c'est quoi ? Il est trop proche de la barre horizontale de son trou en haut là. […] si on
> n'allonge pas assez, qu'on n'arrondit pas assez la courbe du bas du E, ils sont trop proches et c'est bizarre et
> c'est moche. Alors, faut trouver une solution à ça, puis il faut que ça soit dans un mouvement naturel, lisse,
> propre. Un humain, quand il écrit, il fait pas des trucs comme ça, tu vois. »

### 11.2 Ce qui a changé (il passe devant le § 10 pour le s et la sortie du e)

| retour | ce qui a changé | où |
|---|---|---|
| « deux styles de S » ; « décide-toi » ; « les courbes […] dégueulasses » | **un seul s : le s validé** (l'italique du temps 1), seul ou lié. Le s cursif est retiré : redessiné deux fois, il restait un second dessin dans la même police, et venu d'en haut il se lisait mal (« noɔ », « noy », « nous », § 3.5). Le s validé entre comme une ronde : après un fût et après c e s, la liaison monte AVANT lui (0,25 x au moins avant le bord de sa panse du haut) et y entre à 60°, à gauche du sommet — plus près, elle croisait son crochet du bas ; après o b p r v w, à son épaule ; la barre du f file dans son haut. Il sort par le bas, en prolongeant sa panse comme le c et le e. Aucune lettre ne change plus de forme pour se lier | `attachee.py`, le s ; règle 49 |
| « le E […] sa courbe, elle est déformée » ; « tu allonges l'arrondi comme ça, naturellement » ; « trop proche de la barre horizontale de son trou en haut » | la sortie d'une ronde par le bas (c e œ æ s) a sa famille à elle : son arrondi se PROLONGE, large et bas (rayon 2,2 crochets, jusqu'à 30°, `sortie_ronde`), puis file sur sa jonction, plus basse et plus couchée que celle du crochet d'un fût. La liaison monte loin de la languette du e ; un fût se rejoint de côté, en bas (« en », « er ») ; le s, une ronde, de même par le haut | `sortie_ronde`, `C.yJc`, `C.S0c` ; règles 48 et 49 |
| « un mouvement naturel, lisse, propre. Un humain, quand il écrit, il fait pas des trucs comme ça » | écrit dans la règle 48 : une liaison prolonge la courbe d'où elle part, sans coude ni aplat | règle 48 |

### 11.3 Preuves

Cette version n'a pas été livrée : le cinquième tour (§ 12) l'a remplacée avant la fin de sa vérification.

## 12. Le cinquième tour : le s cursif, seul s ; « ie » ; l'espacement

### 12.1 Ce que la personne a demandé (ses mots)

> « les espacements entre les lettres sont pas encore top. Il y a certaines jointures qui ne sont pas complètes, genre
> le I et le E. Genre ça se touche mais ça se joint pas. Et puis ce S-là que tu as choisi d'utiliser, il est très
> compliqué à faire les jointures avec. […] Alors soit le changer, soit faire, je sais pas trop […] l'autre il est
> beaucoup plus simple à utiliser. »

### 12.2 Ce qui a changé (il passe devant le § 11 pour le s)

| retour | ce qui a changé | où |
|---|---|---|
| « ce S-là […] très compliqué à faire les jointures avec » ; « l'autre il est beaucoup plus simple » | **un seul s : le s CURSIF**, seul ou lié, et c'est aussi le glyphe `s` par défaut : une montée jusqu'à la pointe (seul, la sienne, depuis la ligne ; lié, l'entrée), un seul arrondi de la pointe au ventre, à la largeur du s italique (0,70 pas du n), un crochet ouvert. Un dos en S faisait un coude sous la pointe (quatre dessins comparés, le plus lisse gardé). Il sort en prolongeant l'arrondi de son ventre (`sortie_ronde`). Le s italique, qui demandait une montée croisant son crochet du bas, est retiré | `attachee.py`, le s ; règle 49 |
| « le I et le E […] ça se touche mais ça se joint pas » | d'en bas (après un fût, après c e s), la liaison FILE DANS la languette du e, dans sa direction (20°), et la prolonge vers la gauche, comme quand on écrit un e attaché ; l'entrée sous la languette, de biais dans le flanc, touchait sans se fondre | `cibles_e` ; règle 49 |
| « les espacements entre les lettres sont pas encore top » | mesuré (`liaisons.py --rythme`, blanc vu entre les lettres à 400, « nn » = 164 u) : après un bras, « ri » 204 → 191, « ra » 218 → 201, « re » 214 → 197, « vo » 194 → 186 ; « os » 213 → 178. La cause n'était pas la marge mais deux planchers : le bout du bras du r est à la hauteur du creux, sa sortie n'a plus de longueur de descente à ménager ; une lettre entrée d'en haut peut venir à 0,02 x (au lieu de 0,04) de la fin de la liaison ; le s entré d'en haut se place depuis le dos de son ventre, pas depuis sa pointe. Un premier essai (un creux moins profond) avait ÉLARGI « ri » : le bout du bras, sous la nouvelle jonction, devait remonter | `sortie_creux`, `G()`, le s |

Reste plus ouvert que le reste : « rs » (237 à 400 ; le bras du r, puis la pointe du s, haute). Les capitales ne se
lient toujours pas (§ 10).

### 12.3 Preuves

Cette version n'a pas été livrée : le sixième tour (§ 13) a refait le s avant la fin de sa vérification.

## 13. Le sixième tour : le s fermé des modèles d'écriture

### 13.1 Ce que la personne a demandé (ses mots)

> « Il y a des jointures de S bizarres, par exemple, le O et le S bizarre, le R et le S c'est très bizarre. Le A et le
> S n'est pas fluide, le S et le E n'est pas fluide, le N et le S est déformé, le I et le S est déformé. Mais c'est
> surtout encore le S qui m'embête […]. Le S, il est vraiment catastrophique. Essaye de t'informer comment ça marche le
> S enlié et comment faire les jointures, etc. »

### 13.2 Ce que disent les sources

Recherche faite par moteur de recherche ; les documents eux-mêmes (PDF d'Éduscol et de circonscriptions) n'étaient pas
joignables depuis la session (réseau), seuls leurs extraits l'étaient :

- le s est une lettre « à trait d'attaque » montant : Zaner-Bloser le range parmi les lettres qui commencent par une
  « undercurve » (i, t, u, w, e, l, b, h, f, k, r, s, j, p) — [groupements Zaner-Bloser](https://www.zaner-bloser.com/sites/default/files/texas/RG0123N_download_groupings.pdf) ;
- Éduscol (ressources maternelle, *Graphisme et écriture*) : la lettre s « est d'un tracé complexe : la courbure se trace
  dans le sens horaire, et si elle s'éloigne trop du trait d'attaque, le « s » peut alors s'ouvrir au point d'être
  méconnaissable » ; le choix de son ductus peut se faire selon « les conditions qui permettent de faciliter les
  ligatures de cette lettre avec la lettre précédente » — [document](https://ien-chatou.ac-versailles.fr/IMG/pdf/l_ecriture.pdf) ;
- le s cursif doit rester suffisamment fermé pour être reconnaissable — [Une tête bien faite, écriture cursive](https://www.unetetebienfaite.fr/ecriture-cursive/).

D'où le s retenu : une montée DROITE jusqu'à la pointe, un ventre qui reste près d'elle et revient la FERMER, la sortie
qui repart du bas. (Un message de commit du même jour cite aussi D'Nealian et Zaner-Bloser mot pour mot : ces
formules venaient de mémoire, pas des sources lues ; elles ont été retirées du code.)

### 13.3 Ce qui a changé

| retour | ce qui a changé |
|---|---|
| « le N et le S est déformé, le I et le S est déformé », « le A et le S n'est pas fluide » | le s est FERMÉ : une montée droite à 65° (dans le squelette ; un peu moins, penchée) jusqu'à la pointe, sur le repère des rondes ; le ventre descend, se gonfle (0,21 x à droite de la pointe), revient sur la ligne et ferme sur la montée à 0,2 x ; la sortie repart du bas. Lié d'en bas, l'ENTRÉE EST LA MONTÉE : la lettre est placée pour que la liaison monte droit, à 65°, de la jonction à la pointe (elle se courbait de 50° à 76° : la montée ondulait). Un s de voile mince (70°, ventre collé) avait été essayé : il se couchait en trait et faisait une tache en gras |
| « le O et le S bizarre, le R et le S c'est très bizarre » | d'en haut (après o b p r v w f), la liaison arrive à la pointe et le s garde SA montée : il est fermé, le même qu'ailleurs. Trois façons comparées sur « os rs nos vers » : descendre au pied du s puis remonter par la montée (la vague se lit comme une lettre de plus, « novs ») ; arriver à la pointe sans montée (le s ne ferme plus, « noɔ ») ; arriver à la pointe, montée gardée (retenue) |
| « le S et le E n'est pas fluide » | la sortie du s repart du bas de son ventre et prolonge l'arrondi (sortie_ronde), comme celle du c et du e ; elle file dans la languette du e |
| (contrôles) | `FORME_ATTENDUE` : une base peut déclarer la forme qu'elle attend d'une lettre (le s fermé a une contre-forme), lue par `check.py` ; la pointe du s est sur le repère des rondes (REPÈRE) ; le côté d'un fût rejoint d'en bas a des bornes adoucies (FIDÉLITÉ de « u.ec », « y.ec ») ; `liaisons.py` sonde la jonction d'une ronde par le bas (« en ») |

### 13.4 Preuves

Cette version n'a pas été livrée : le s fermé a été remplacé au tour suivant (§ 14), sur les références données par la personne.

## 14. Les septième et huitième tours : apprendre d'une écriture scolaire

### 14.1 Ce que la personne a donné et demandé (ses mots)

Deux images (le spécimen d'une cursive scolaire, « NE FR Typo Libre Courant », et un texte composé dans une autre) et
la police **Belle Allure** (Jean Boyault, JBFoundry ; archive `belleallurev32008-18.zip`). Sa licence, lue avant tout
usage : « Utilisation gratuite pour les enseignants et leurs élèves. Pas de modification sans l'accord de l'auteur. »
Elle a donc été **rendue et observée**, jamais copiée : aucun de ses contours n'entre dans Liseron, qui reste construite
par ses recettes ; elle n'est pas versée au dépôt.

> « Ok, on se rapproche de plus en plus, mais c'est pas encore ça. Là, je te donne une police d'écriture de référence
> ainsi que quelques images de référence afin de optimiser tes courbes. C'est surtout les courbes maintenant qui me
> dérangent, comment les polices sont jointes, etc. »

Puis, sur le résultat :

> « OK, là, tu deviens à commencer à être pas mal. Juste regarde les G, les J, les Y, leur courbe après pour se joindre,
> elle est toute bizarre, elle est toute bossue. Moi, j'ai envie d'une ligne droite […] bien lisses. J'ai pas envie des
> petites vaguelettes en plein milieu. […] les doubles jointures. Par exemple, le O et le S. […] utilise celle du haut,
> mais […] qui descend un peu plus vers le bas. Pas plate, mais un peu plus pour joindre la courbe du S à peu près au
> milieu. Puis merge ces deux courbes. […] le I et le E. Le I il commence à vagueler un peu. Ben, laisse et fais-le
> rentrer dans le tracé du E […] Le R et le S aussi […] que le R descende un peu plus bas et que ça continue avec le S. »

### 14.2 Ce que montre la référence (rendue à côté de Liseron, mêmes mots)

- **Le s** est ouvert : la liaison monte en courbe — couchée au départ, raide à la fin — jusqu'à une pointe haute ; le
  ventre descend à droite, tourne sous la pointe, et un crochet court remonte à gauche, loin de la montée. Il est plus
  large que le o.
- **Les liaisons basses** sont longues et douces : le pied de la lettre tourne en une seule courbe qui remonte.
- **D'en haut** (après o), la liaison part du haut, descend jusqu'à mi-hauteur, puis remonte raide à la pointe du s :
  cette remontée fait le côté gauche du s.
- Les lettres sont plus espacées : les liaisons ont la place d'être douces.

### 14.3 Ce qui a changé

| retour ou observation | ce qui a changé |
|---|---|
| le s de la référence | un seul s, le s cursif OUVERT : la pointe sur le repère des rondes, le ventre le plus large à 0,40 x (0,50 x à droite de la pointe), le bas sous la pointe, un crochet court qui remonte à 0,13 x, loin de la montée (à 0,24 x, il la touchait : voir § 14.4). Seul ou en début de mot, sa propre montée (couchée au départ) ; lié d'en bas, l'entrée est sa montée. Le s fermé du § 13 est retiré |
| les liaisons de la référence | les sorties basses finissent à 35° (`sortie`, au lieu de 50°), le crochet suit l'angle ; plus d'air entre les lettres liées (`blanc_lie` 1,0 au lieu de 0,85 : « nn » de 164 à environ 200 u) |
| « les G, les J, les Y […] toute bossue » | la boucle de g j y : le demi-tour est un arc de cercle (le bas, l'extrême gauche, puis le point où sa tangente est l'axe de la liaison), puis UNE diagonale droite, tangente à l'arc, qui croise le fût sous la ligne et file jusqu'à la jonction. La bosse venait d'une courbe dont la corde était plus raide que ses deux tangentes |
| « les doubles jointures […] le O et le S » ; « que le R descende un peu plus bas et que ça continue avec le S » | d'en haut, la liaison descend jusqu'au milieu du s (0,42 x) puis remonte à la pointe : une seule courbe, qui fait son côté gauche ; le s n'y garde plus sa propre montée (qui faisait la double jointure) |
| « le I il commence à vagueler […] fais-le rentrer dans le tracé du E » | d'en bas, la liaison monte en ARC (de 35° à 52°, une courbe d'un seul sens) et la languette du e lié part à 52°, dans la direction où la liaison arrive : elle la prolonge, comme une boucle d'écriture ; le e est placé pour que la corde de l'arc tombe sur le départ de la languette. (Une première version arrivait droite à 35° : sans vague, mais « ie » s'écartait de moitié plus que « nn ».) |

### 14.4 Ce que la vérification a fait changer, et les preuves

La première vérification de cette version n'était pas livrable. Ce qu'elle a trouvé, et ce qui a changé :

| alerte | cause | correction |
|---|---|---|
| FORME / MORCEAUX : le s seul et lié ferme une contre-forme dès la graisse 400 (lié d'en haut, dès 660 ; d'en bas, à 700) | le crochet remontait à 0,24 x : il touchait la montée, la liaison d'en haut au creux de sa descente, ou l'entrée d'en bas | le crochet ne remonte plus qu'à 0,13 x, plus près de la pointe (finit à 110°) ; la montée du s seul part un peu plus à gauche et plus couchée (15°) ; d'en bas, le s recule (l'entrée passe à gauche du crochet). Mesuré au banc : plus aucun trou jusqu'à un trait de 90 u (le plus gras est à 84) |
| CONTRE-FORME / MORCEAUX : « ax », « az » ferment un petit triangle | l'entrée d'en bas monte au coin du haut en passant sur le pied du second bras du x, sur le coin du bas du z ; l'approche optique (le x et le z sont ouverts à mi-hauteur) les rapprochait encore | d'en bas, x et z reculent (0,16 x de place pour monter) |
| FIDÉLITÉ : « t » lié d'en bas, 2,8 u entre 300 et 400 | la place d'une lettre à barre (t, f) prenait un `max` franc : un coude entre deux masters | `max_doux`, comme les autres bornes de la place ; écart ramené à 1,0 u |
| rythme : « ie » 298 u contre 201 pour « nn » | la liaison droite à 35° prenait trop de place pour monter à la languette | la liaison monte en arc (35° → 52°) et la languette du e lié part à 52° : « ie » 260 u |
| deux tests | écrits pour l'ancien s (italique, deux ouvertures, montée propre) | le s lié ne garde jamais sa montée ; l'ouverture mesurée le long de la pente se lit sur le S capital |

Résultat (police construite, `faire.py liseron.json` puis `liaisons.py`, `tests.py attachee`) :

- **LIVRABLE** : aucun contrôle en alerte (FIDÉLITÉ, FORME, MORCEAUX, CONTRE-FORME, REPÈRE, DENT…).
- **Liaisons** : 2 500 paires liées sans trou ni marche sur 2 500, à 300, 400 et 700 (trait à la jonction : 35,8 à
  36,2 u, 48,0 à 48,3 u, 83,6 à 84,0 u).
- **Tests** : 10 sur 10.
- **Rythme** (blanc vu entre deux lettres, à 400, en unités) : « nn » 201 ; « minimum » 197 à 201 ; « bonjour » 197 à
  208 ; « er » 200, « ie » 260, « ri » 191 ; « bo » 206, « pa » 207, « ou » 207 ; « as » 176, « is » 177, « ns » 180,
  « se » 189, « os » 213, « ss » 141 ; plus ouverts : « rs » 257, « ax » 247, « az » 264.
- **Comparée à la référence** (rendue à côté, mêmes mots : « bonjour ie vers », « assis rose mariage »,
  « pâtisserie jardin ») : même s ouvert, même boucle de e, liaisons aussi longues ; Liseron reste plus serrée et
  garde ses capitales romaines, ses jambages sans boucle (sauf g j y) et son z sans jambage. L'image de la comparaison
  n'est pas versée au dépôt (elle montre la police de référence).

Images : `images/attachee/epreuve-finale.png` (refaite sur cette version) et `images/attachee/tour8-verification.png`
(« ie se rs vers assis ax az os » à 400 et 700, les paires que la vérification visait).

## 15. Le neuvième tour : une ligne continue (essai)

### 15.1 Ce que la personne a demandé (ses mots)

> « il y a surtout les soucis avec les X, les Z. En gros, ça casse la structure de la lettre. Alors, soit tu utilises des
> formes arrondies qu'est droites pour le Z et le X, pour les utiliser afin de faire les jointures. Le E aussi, la
> boucle, elle devrait être plus après, genre partir plus en horizontal, faire la boucle et revenir en bas. […] à
> l'intersection, la ligne […] en diagonale, elle est coupée en deux, genre elle est pas fluide. Il faut vraiment
> s'imaginer une ligne continue. Une ligne continue qui trace les lettres. Peut-être essayer d'abord faire un test, puis
> après essayer de lisser d'un seul trait le tout et trouver des moyennes pour le lissage de chaque intersection, chaque
> combinaison de lettres. Par exemple le V et le R, et tu trouves un moyen par itération de lier les lettres. »

Plan convenu : (1) un essai du x, du z et du e, montré avant de toucher au reste ; (2) une mesure de la continuité de
chaque paire liée (coudes, vaguelettes, croisements qui coupent un trait) et l'itération des réglages de chaque famille
de liaison, une forme propre là où la moyenne ne suffit pas ; (3) la vérification complète.

### 15.2 L'essai (étape 1)

| lettre | avant | essai |
|---|---|---|
| x | deux diagonales droites ; la liaison plantée au coin du haut | deux arrondis dos à dos, « ɔc » (écritures scolaires) : d'en bas, la liaison entre dans le premier à sa tangente ; d'en haut, elle l'épouse à l'épaule, comme une ronde ; la sortie part du bas du second, comme celle du c (famille 'c') |
| z | trois traits droits ; la liaison plantée au coin du haut | les deux angles vifs gardés (ils font le z) ; l'attaque devient un crochet qui monte et file dans la barre du haut : d'en bas, la liaison arrive dans ce crochet à sa tangente, une seule ligne jusqu'au bout de la barre ; la barre du bas file dans la sortie |
| e | le croisement (départ de la languette) à 0,42 x, la languette à 20° (seul) ou 52° (lié) | une boucle d'écriture : le croisement descend (0,26 x + 0,6 trait), la languette part à 24°, presque à plat, file loin à droite, monte, fait la boucle et redescend en recoupant son départ ; liée, la liaison arrive au croisement dans la direction de la languette : une seule ligne, qui traverse le côté gauche du e |

Essayés et écartés pour le z : le jambage à boucle de g j y (sa boucle recoupait le pied du z sur la ligne : un nœud
en gras) ; un jambage à queue ouverte, comme le q (« ze » se lisait « ʋe ») ; une arche à la place de la barre du haut
(le z devenait un 2 : « ze » se lisait « 2e »).

Contrôles de l'essai (police d'essai à trois masters) : 2 500 paires liées sans trou ni marche à 300, 400 et 700 ;
aucune contre-forme fermée ni changement de topologie de 300 à 700 dans x, z, e ; les tests des formes passent. Blanc
vu à 400 : « nn » 201, « oe » 207, « oz » 204, « ie » 241 ; plus ouverts, à régler à l'étape 2 : « ze » 262, « xi »
269, « xe » 274, « ex » 276, « ax » 297, « az » 298, « zz » 297.

Image : `images/attachee/tour9-essai-avant-apres.png` (avant / après, à 400 et 700).

### 15.3 Ce que la personne a ajouté (ses mots)

Sur l'essai :

> « Le Q, je le joindrai par en haut avec les autres lettres, pas par en bas. Et puis le Z, pour lui donner parfois un
> peu plus d'espace avec la jointure, je rallongerai sa partie du haut […]. Ensuite, le X, justement, avec les deux CC,
> ça c'est pas mal. Juste, il faudrait lisser encore les courbes. […] Il y a certaines jointures, les courbes, elles
> font des vaguelettes. Il faudrait que ce soit vraiment lissé, arrondi. […] J'avais très bien fait avec le J quand je
> t'avais demandé de lisser, d'éviter les vaguelettes. Il faudrait l'appliquer partout. Sinon, c'est du très bon
> travail. On commence à avoir une bonne police là. »

Puis, pendant le travail :

> « le R, parfois, quand il se connecte à une autre lettre, ça fait une sorte de cœur bizarre, une courbure bizarre.
> Essaye que le R, après, il descende en une seule fois […] ou descendre une seule fois et puis avec une ligne smooth
> reliée à un autre point possible de la lettre suivante. Et puis le X, après […] ça casse la structure du X. Alors
> soit […] fais chaque C qui construit le X un peu plus rond, soit fait que le C après le deuxième C du X soit un peu
> plus lisse après, parce que par exemple X, I, ça fait une ligne après un peu bizarre. »

> « Il y a juste encore le RS qui me dérange un peu. […] c'est pas fluide […] soit […] tu fais pas la petite descente,
> puis tu commences le S directement en haut, et juste tu reviens en bas. […] Là, c'est le S le souci maintenant. »

### 15.4 Ce qui a changé (étape 2)

| retour | ce qui a changé |
|---|---|
| « lissé, arrondi […] l'appliquer partout » | un DÉTECTEUR, `vagues.py` : il suit chaque trait sur le squelette, découpe ses tours en lobes (tours d'un même sens) et signale un petit lobe (flèche > 1,5 u) collé à un lobe contraire plus grand — une vaguelette — et les coudes. Au premier passage : 142 glyphes touchés (départ des arches de m n h r, creux de u y, languette du e, attaque du z, entrées d'en haut, entrée d'après c e s dans la panse de a d g q…). La cause commune : des poignées ÉGALES sur une courbe dont les deux tangentes ne sont pas symétriques autour de sa corde — elle part un peu à l'envers. `Chemin.vers` envoie désormais les poignées vers le sommet où se croisent les tangentes (pour un arc symétrique, la courbe ne change pas) : 0 vaguelette. Là où la courbe devait onduler, le point ou la direction visés ont changé (languette du e, entrée d'après c e s dans une ronde, entrée d'en bas du v et du w) |
| (contrôles) | les recherches de point de tangence avançaient par pas : le point sautait d'une graisse à l'autre (FIDÉLITÉ) ; elles s'affinent maintenant jusqu'au point exact. Le s cursif n'a pas d'ouverture à droite (un ventre rond) : ses ouvertures déclarées pour cette base sont à gauche et au milieu. La boucle de sortie du y est un peu plus étroite (en gras, son croisement pinçait le raccord du creux) |
| le q | il se lie PAR LE HAUT : du haut de son fût, un départ à plat descend au creux, comme les bras de v w (famille 'k') ; son jambage reste droit |
| le z | sa barre du haut s'allonge à gauche, avec le crochet de son attaque : la liaison la rejoint plus tôt, loin du coin du bas |
| le x | deux c RONDS (0,85 du c au lieu de 0,62) : étroits, leur sommet tournait plus serré que le trait en gras (le bord se repliait, une dent) ; il sort par l'arrondi large du c (serré, il faisait « une ligne bizarre » dans « xi ») |
| le r, « une sorte de cœur » | le r a sa PROPRE jonction (une sixième famille, deux formes de plus par minuscule) : son bras continue tout droit sa descente (38°) jusqu'à la jonction ; la liaison s'arrondit en un arc équilibré et arrive PRESQUE À PLAT DANS LE FLANC de la lettre suivante, nettement sous son sommet — fût, premier bras du v w, sous la barre du t f ; dans une ronde, à un point fixe de son flanc gauche, assez loin pour un seul arc ; le e se prend par son côté gauche, en descendant. Essais écartés : filer à plat dans le haut du fût suivant — le bras du r devenait l'arche d'un n (« rn » se lisait « m », « ri » un n pointé) ; remonter raide dans le flanc (64°) — l'arc tournait serré au bout et son bord se repliait en gras (DENT) |
| « le RS […] c'est pas fluide » | d'en haut (après o b p, v w q, f), la liaison va DROIT À LA POINTE du s, qui redescend ; plus de descente au milieu du s. Devant un s, le r sort à plat sous le sommet (comme un bras) : calt lui donne des formes à part (`r.sk`, `r.e…sk`), choisies quand la lettre suivante est un s |

### 15.5 Preuves

Vérification complète de la police (`faire.py liseron.json`, puis `liaisons.py`, `tests.py attachee`, `vagues.py`) :

- **LIVRABLE** : aucun contrôle en alerte (le plus grand écart police / dessin direct : 2,5 u, sur le s lié d'en haut).
- **Liaisons** : 2 500 paires liées sans trou ni marche sur 2 500, à 300, 400 et 700 ; six points de jonction.
- **Tests** : 11 sur 11, dont le nouveau « sans vaguelette ».
- **Vaguelettes** : aucune, dans aucune minuscule, au plus maigre, par défaut, au plus gras.
- **La police** : 809 glyphes, 657 règles de liaison (quatorze formes par minuscule, plus les formes du r devant un s).
- **Rythme** (blanc vu à 400, en unités) : « nn » 201 ; « minimum » 197 à 201 ; « bonjour » 197 à 208 ; « er » 195,
  « ie » 235, « ri » 255 ; « qu » 207, « aqua » 200 à 207 ; « os » 247, « rs » 274, « re » 244 ; plus aérés, comme
  voulu ou à regarder : « ro » 294, « rt » 290, « ax » 295, « az » 300, « zz » 299.

Images : `images/attachee/tour9-avant-apres.png` (avant / après, à 400 et 700 : x z e, rs os fs, ri rn rire tourner
ro, qu aqua quoi lexique, pizza azur zéro bonjour) et `images/attachee/epreuve-finale.png` (refaite).

## 16. Le dixième tour : l'espacement de toutes les paires, et toutes les bases au lissage

### 16.1 Ce que la personne a demandé (ses mots)

> « okay maintenant fixe les espacement souvant le z après une lettre est trop loin etc, c'est pas le seul mais un
> exemple puis mets au propre, finalement mets à jours bases sur les site, chacun doit être encore retravaillé avec
> les nouvelle connaissances que t'as et mets à jour les skills »

### 16.2 L'espacement, mesuré sur les 676 paires

`liaisons.rythme` sur toutes les paires de minuscules liées, à 400 (le blanc vu, de 0,1 à 0,9 x ; « nn » : 201 u).
Ce qui s'écartait avait une cause par lettre, commune à toutes ses paires :

| lettre (moyenne avant → après) | cause | correction |
|---|---|---|
| avant le z (278 → 253) | la liaison montait jusqu'à une attaque haute (0,8 x) et loin à gauche, qui poussait le corps du z à droite | une attaque plus basse (0,64 x), presque droite (87°), moins à gauche ; le coin du bas reculé de 0,10 du z, pour que la liaison passe à sa gauche (sinon elle le touchait en gras). Plus bas, le coin du haut s'arrondirait et le z se lirait 2 : la limite est là |
| avant le x (286 → 276) | une entrée haute dans le premier arrondi | au plus à gauche de l'arrondi (178°) |
| après le c (264 → 251) | une sortie longue, et le côté droit du c ouvert | un arrondi de sortie plus court (0,6), le bas du c gardé sur son repère (partie avant le bas, la sortie le relevait : REPÈRE) |
| après le x (268 → 259) | même cause (le second c du x) | sa sortie part un peu avant le bas (le premier arrondi tient le repère) |
| après le r (271 → 261) | la jonction dans le fût suivant, très basse | un peu plus haut (encore nettement sous le sommet) |
| après c e s, avant z x | une précaution (ne pas barrer l'œil du e) qui éloignait le z et le x | retirée pour eux : le e est une boucle qui sort par le bas, la liaison ne le barre plus |

Essais écartés : raccourcir les parties droites de la jonction du r (la liaison partait plus haut et devait aller
plus loin pour descendre : « ri » de 255 à 280) ; viser plus haut dans les rondes après un r (l'arc tournait trop serré :
une dent en gras). Ce qui reste large : après un r devant une ronde (« ro » 294), un bras devant un t ou un f (« vt »
279), et le blanc vu des lettres au côté ouvert (z, x), que la mesure surestime — regardées une à une, ces paires se
lisent serrées.

### 16.3 Les autres bases, au lissage

`vagues.py --tout` sur les dix-huit polices de démonstration du site : seize sans vaguelette. Corrigés : le 2 d'Encre
(sa diagonale, d'une seule courbe du flanc à la base ; avec un nœud au milieu, les trois points tournaient à l'envers
à certaines graisses) et le lien du g de Lutrin (son départ pris d'après sa corde). `vagues.py` ne lit plus un trait
fait seulement de droites : c'est une ligne brisée voulue (celle de la gothique, retirée depuis), ou le squelette de
construction de la plume biaise (Lutrin), pas la forme dessinée.

### 16.4 Preuves

Liseron, Encre et Lutrin reconstruits : LIVRABLE tous les trois. Liseron : 2 500 paires liées sans trou ni marche sur
2 500 à 300, 400 et 700, aucune vaguelette, aucune dent. Tests de la forge : 61 sur 61. Image :
`images/attachee/tour10-espacement-avant-apres.png` (avant / après, à 400 et 700).

## 17. Les capitales se lient (1er décembre 2026)

Demande de l'auteur : « on va plutôt se concentrer sur le truc de lier ». En texte, Liseron liait toutes ses
minuscules mais laissait chaque capitale détachée de la lettre qui la suit (« Anne », « Henri »).

- **Lesquelles** : A H K M N R, celles qui finissent en bas à droite sur un trait qui descend vers la ligne
  (`attachee.CAP_LIEES`). Les autres finissent en haut (N avant, U, V, W), au milieu (G, K sans jambe), à plat (E L Z) ou
  sur une panse (B D O P Q S) : une liaison les déformerait. Elles restent détachées.
- **Comment** : une forme `.s` par capitale, dessinée à côté de la lettre seule (rien n'est rogné, règle 49) : seul le
  dernier trait change, il tourne sur la ligne par `crochet` (le fût de H M N) ou `pied_sortie` (la jambe de A K R) et
  finit par `sortie_basse`, sur la jonction de la famille 'b' — la même que celle d'un n. `forme()` la déclare
  `(None, 'b')` ; calt la pose devant une minuscule (`(None, X, 'suivante', X.s)`), et la classe `sortie_b` la
  contient : la minuscule qui suit prend son entrée 'b', exactement comme après un n, et le blanc qui suit est celui du
  texte. La diagonale du N rejoint le fût au-dessus du crochet : dans son coin, son bout rond faisait une bosse sous
  l'arrondi.
- **Preuves** : `faire.py liseron.json` LIVRABLE ; `joints.py` donne le même relevé avant et après (aucune jonction de
  plus en défaut) ; `test_attachee_capitales_liees` ; épreuve « Anne Henri Marie Nicolas Rose Karine Hélène Mathis »
  en 400 et 700.
