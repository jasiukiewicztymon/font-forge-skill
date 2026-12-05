# Chantier : une écriture semi-liée (option du moteur sur la base attachée) — Glycine

Demande de l'auteur (1er décembre 2026) : remplacer la gothique par une police **semi-liée** — seules certaines lettres
se lient —, en s'inspirant de Telma (Fontshare), et de trois écritures liées : Pencerio, Rosaline (Fontshare) et
Dancing Script (Google Fonts, OFL). « Analyser vraiment comment on lit les lettres, quelles sont leurs courbes, leurs
tendances de courbes, et réutiliser ces tendances pour créer ta fonte à toi. »

Les quatre polices ont été téléchargées pour être MESURÉES seulement (hors du dépôt : la licence Fontshare n'est pas
libre, la forge ne garde que des références OFL) ; aucun contour n'est repris, aucun nom n'est donné à la police.

## 1. L'outil : `courbes.py`

Pour chaque lettre : la vraie forme (pathops), l'AXE du trait (amincissement de Zhang-Suen), l'ÉPAISSEUR en chaque point
de l'axe (distance au bord), la DIRECTION locale du trait. On en lit la pente, la plume (épaisseur selon la direction),
le contraste, la panse du o (largeur/hauteur, ses tournants serrés), l'arche du n (où elle quitte le fût, où est son
sommet), les boucles, et — en composant toutes les paires « n·ab·n » avec HarfBuzz, calt compris — quelles paires se
touchent, à quelle hauteur, quelles lettres sortent vers la suivante et lesquelles reçoivent la précédente.

## 2. Le relevé

| | Telma | Pencerio | Rosaline | Dancing | Liseron (nous) |
|---|---|---|---|---|---|
| hauteur d'x (corps) | 0,50 | 0,49 | 0,37 | 0,33 | 0,46 |
| chasse n / o (en x) | 1,16 / 1,02 | 1,11 / 0,93 | 1,62 / 1,35 | 1,40 / 1,10 | 1,00 / 0,74 |
| pente | 16° | 27° | 20° | 18° | 10° |
| pleins vers | 90–105° | (trait constant) | 60–75° | 75–90° | (trait constant) |
| déliés vers | 30–45° | — | 15–30° | 45–60° | — |
| contraste | 4,1 | 2,3 (filet) | 6,3 | 3,4 | 1,3 |
| o : largeur/hauteur | 1,10 | 1,06 | 1,43 | 1,04 | 0,61 |
| o : tournants serrés (rayon) | 0,02–0,08 x | 0,05 x | 0,04 x | 0,04–0,09 x | 0,11–0,13 x |
| n : l'arche naît à | 0,20 x | 0,20 x | 0,21 x | 0,38 x | 0,77 x |
| n : sommet (part de la largeur) | 0,66 | 0,71 | 0,70 | 0,55 | 0,55 |
| boucles | h k b y | g y | h k l f j y d g | h k l f j y b | aucune |
| paires qui se touchent | **60 % (semi-liée)** | 92 % | 100 % | 96 % | 100 % |
| hauteur des jonctions (corps) | 0,13 | 0,24 | 0,18 | 0,15 | 0,06 |

**Ce qui revient partout (les tendances)** :
1. **La pente** : 16 à 20° (27° pour la cursive anglaise filée). Liseron, à 10°, est plus droite que toutes.
2. **La plume** : les pleins sont les traits proches de la pente ; les déliés sont les traits qui montent vers la droite
   à 15–45° (le sens même des liaisons) et les horizontales. Une plume « pointue » (ou un pinceau) dont la largeur ne
   dépend que de la DIRECTION du trait : le geste qui descend appuie, celui qui remonte file.
3. **L'arche naît BAS** : le n remonte le long de son fût et s'en détache vers 0,2 x (Dancing : 0,38) ; son sommet est
   poussé à droite (0,55–0,71 de la largeur). Chez nous elle naît à 0,77 x : c'est l'italique, pas le script.
4. **La panse est ronde et tourne en deux points** : un o presque aussi large que haut (1,0–1,4), qui tourne serré
   (rayon 0,02–0,09 x) en deux points opposés et file entre eux — une goutte couchée dans l'axe de la pente plutôt
   qu'un ovale régulier. Le nôtre est étroit (0,61) et régulier.
5. **Les liaisons sont basses** (0,13–0,24 corps, environ un quart à la moitié de x).

**Ce qui fait la semi-liée (Telma)** : 60 % des paires se touchent. Sortent vers la suivante : a c d e i l m n t u
(toujours), b o v w (presque toujours, par le haut), j f (souvent). Ne sortent pas : **g p q y** (le geste finit sous la
ligne), **k x z** (il finit en angle), **r s** (un trait à eux), **h** (le plus souvent). Toutes reçoivent la précédente
quand elle sort (57–69 %), sauf x et z (38–42 %). La règle : *une lettre se lie quand son geste finit naturellement vers
la suivante, à la ligne ou au sommet ; elle reste libre quand il finit sous la ligne, en angle, ou par un trait propre.*

## 3. Le plan (ce que la forge en fait, avec ses outils)

- **`"liaison": "semi"`** (option de la base attachée) : les lettres « libres » (`"libres"`, par défaut g j p q y k x z
  r s) gardent leur entrée mais ne sortent pas ; la lettre suivante commence alors à neuf (calt).
- **`"pression"`** (option de la base attachée) : la largeur du trait suit sa direction — plein dans la pente, délié vers
  la direction des liaisons —, d'un geste à l'autre, comme une plume pointue ; le contraste se règle d'une clé.
- **Réglages** : pente 17°, arche née à 0,25 x (`branche`), panse ronde (`ronde`), largeur (`pas_n`), hauteur d'x.
- **Une police de démonstration** : Glycine (la glycine grimpe et ne s'enroule qu'à moitié).

## 4. Ce qui a été fait (premier tour)

- `attachee.py` : `LIAISONS(P)` (option semi), `LIBRES`, `largeur_plume`, `_subdiviser`, `_tangentes`, `Plume.trait` et
  `Plume.rond` à pression, `C.hw` (le délié d'une horizontale) pour poser les rondes, `ligne` et les pointes du v et du w
  posées sur leurs repères, `"ronde"`. Signes et accents au plein trait.
- `glycine.json` : pente 17°, pression 0,75 (p = 4), ronde 0,68, branche 0,25, sortie 45°, neuf masters.
- Remesure (courbes.py) du premier jet : pente 16,2°, pleins vers 60–75°, déliés vers 0–15°, contraste 3,0, 62 % de
  paires liées — dans les tendances des scripts relevés. Écarts corrigés ensuite : o trop étroit (0,76 → ronde 0,68),
  arche née trop haut (0,66 x → branche 0,25), jonctions sur la ligne (sortie 35° → 45°).
- Défauts trouvés et corrigés en route : une classe de calt vide (la famille du r, toute libre) faisait échouer fontmake ;
  le haut et le bas des rondes, des déliés, n'atteignaient plus les repères ; l'arche née bas commençait par un bout rond
  qui sortait du fût ; une longue courbe du plein au délié tordait son bord (m en cinq morceaux) — coupée en trois.

## 5. Deuxième tour : plume pointue, boucles, graisse plus pleine

- **Plume pointue** (`"pression_sens"`) : seul le trait qui DESCEND dans la pente appuie ; le même trait qui remonte
  reste en délié (le o a son plein à gauche, son délié à droite). Les traits droits (`ligne`) n'ont pas de sens.
- **Boucles** (`"boucles"`) : b h k l montent en délié à droite du fût, tournent, redescendent en plein ; le h part de
  l'arche (sinon, en gras, un petit trou entre le fût, l'arche et la boucle). check.py attend la contre-forme de la
  boucle (`formes_du_style`).
- **Graisses** 44 à 100 (au lieu de 36 à 84), neuf masters. En gras, le e s'étroitise sous sa panse large (sa boucle
  passait au-dessus de x) ; les hauts des boucles et les bas des jambages se posent sur l'ENCRE (le délié s'épaissit
  juste après l'extrême : on mesure, on corrige, deux fois).
- Construite : **LIVRABLE, aucun contrôle en alerte**.

Remesure (`courbes.py`, graisse 400) :

| | premier tour | deuxième tour | scripts relevés |
|---|---|---|---|
| pente | 16,2° | 17,3° | 16–20° |
| pleins / déliés | 60–75° / 0–15° | 60–75° / 0–15° | Rosaline 60–75° / 15–30° |
| contraste | 3,0 | 3,5 | 3,4 (Dancing) – 4,1 (Telma) |
| o : largeur/hauteur | 0,76 | 0,88 | 1,0–1,4 |
| boucles | aucune | h k l b | Telma h k b y |
| paires qui se touchent | 62 % | 62 % | Telma 60 % |
| hauteur des jonctions | — | 0,07 corps | 0,13–0,24 |

Écarts qui restent, pour un troisième tour : le o encore plus étroit que les scripts (ronde 0,68 → 0,75 ?), des
liaisons plus basses (sortie plus montante ?), et l'arche qui, à la plume pointue, paraît naître à 0,50 x (le délié de
la montée se fond dans le plein du fût : c'est la mesure, pas le dessin, qui la voit plus haut).

## 6. Troisième tour : les épaisseurs, puis les transitions

Deux retours : « les jointures sont bonnes mais les largeurs de traits pas du tout », puis « on a un saut […] la
transition du large au fin doit être plus fluide », et « des arrondis qui […] essaient de faire des imperfections un
peu humaines […] du bruit » (règles 65 et 66).

- **Mesuré à même hauteur d'x** contre Telma, Rosaline et Dancing : le plein de Glycine 400 était celui d'un Light
  (0,14 x contre 0,20–0,22). Graisses 66 à 120 (le 400 à 88), loi en cosinus écrêté (`"pression_seuil"` 62°).
- **Sans saut** : la largeur se lisse le long du trait (`"pression_douceur"` 0,07 x), six nœuds par courbe au milieu
  d'un trait (`"pression_noeuds"`), l'encre posée sur les repères (`attachee.poser`), une courbe serrée bornée par son
  rayon (pas de dent). Contrôle SAUT : au plus 2 u de largeur gagnés par unité de longueur (pire lettre : 1,4).
- **Sans bruit** : la boule au départ du s, l'effilage des bouts et la bosse ronde de la sortie d'épaule (o b p liés,
  qui naît maintenant en délié) sont retirés.
- Construite : **LIVRABLE, aucun contrôle en alerte, aucune dent**.

| | deuxième tour | troisième tour (400) | troisième tour (700) | scripts relevés |
|---|---|---|---|---|
| plein | 0,14 x | 0,21 x | 0,28 x | 0,20–0,22 x |
| contraste | 3,5 | 4,6 | 4,2 | 3,4 (Dancing) – 4,1 (Telma) |
| o : largeur/hauteur | 0,88 | 0,93 | 1,00 | 1,0–1,4 |
| pente | 17,3° | 18,0° | 17,3° | 16–20° |
| paires qui se touchent | 62 % | 62 % | 62 % | Telma 60 % |

## 7. Quatrième tour : bords lisses, jonctions en délié

Retour : « il y a encore des moments où, par exemple, le 9 passe d'un très fin vers un gros sans transition, et les
courbes ne sont pas toutes lisses ».

- **Jonctions** : un trait qui part d'un autre trait ou d'un coin y naît en délié — la queue du 9 sort du délié de sa
  panse, le 6 s'écrit en descendant (sa tige se fond dans le plein), les fûts du 1 4 7 et des capitales partent fins de
  leur barre, le milieu du 3 et le coin du 5 se rejoignent en délié, la pointe du s et les diagonales du z et du Z
  naissent fines.
- **Bords** : calculés point par point puis ajustés (`pen._stroke_lisse`) ; la pression lissée sur le trait entier
  (0,11 x) ; les panses fermées dessinées par deux ovales ; les bords suivent leur trait.
- **Squelettes** : des virages cachés presque en coin (le sommet de l'arche à 6 u de rayon, moins de 1 dans le m, le pied
  du k à 2 u, le crochet du z à 1 u) sont redessinés : l'arche et la cuvette partent à 84°, plus près du fût — l'arche
  du n naît donc plus haut (0,79 x au lieu de 0,64).
- Construite : **LIVRABLE, aucun contrôle en alerte, aucune dent**.

| | troisième tour (400) | quatrième tour (400) | quatrième tour (700) | scripts relevés |
|---|---|---|---|---|
| plein | 0,21 x | 0,205 x | 0,28 x | 0,20–0,22 x |
| contraste | 4,6 | 4,4 | 4,2 | 3,4 – 4,1 |
| o : largeur/hauteur | 0,93 | 0,94 | 0,99 | 1,0–1,4 |
| arche du n : naissance | 0,64 x | 0,79 x | 0,79 x | — |
| saut de largeur max. | 1,4 | 1,9 (limite 2) | | |

Reste : un petit cran (4 u en gras) à l'angle intérieur du crochet du z et de sa barre.

## 8. Cinquième tour : capitales droites, crochets progressifs, bords ajustés

Retour : « si c'est pas nécessaire, pourquoi le faire ? […] on fait ça progressif vers la fin […] c'est pas binaire,
une écriture liée ».

- **Capitales** : celles qui ne se lient à rien sont des barres droites coupées à plat (I H K R F P T…), sans crochet ;
  la jambe du R et du K est une droite ; la barre du T est un demi-plein ; le Y joint son bras plein et son fût en
  onglet. Les formes liées (A.s H.s K.s R.s…) gardent leur crochet.
- **Crochets** : relevé sur Telma et Dancing Script (observés, rien de copié) — le trait reste plein jusque dans le
  bas du virage, puis s'affine sur la remontée. Glycine garde au bas du crochet une part du plein (jusqu'à 0,4 au-dessus du
  délié, bornée par la hauteur de la remontée), posée dans la courbe (le bord extérieur reste sur la ligne), et s'affine
  jusqu'au délié au rythme où le crochet monte. Quatre essais écartés : 0,45 du plein sans borne (une vague avant la
  pointe), une seule rampe jusqu'au bout (genou au bas du fût), la largeur bornée par la direction au bas du virage
  (rampe coupée net : un genou), la largeur tenue sur tout le virage (le fût faisait un S).
- **Bords** : ajustés par kurbo (Raph Levien : la cubique garde l'aire et le moment du bord vrai) au lieu des
  moindres carrés — au pire 0,4 u du bord vrai au lieu de 1,8 u, toujours une cubique par segment.

## 9. Sixième tour : le polish

Retour : « il y a toujours des soucis, il manque un polish ». Revue à l'œil de tout le jeu (300 et 700, grand corps),
puis comparaison des signes avec les références : ce qui faisait tache, c'étaient les traits tracés SANS la plume —
v, w et bras du k (deux pleins à bouts ronds), base du 2 (sans pression), & @ % # ( ) (trait constant) — et trois
capitales (le J en boule, la queue du Q droite et monoligne, le moignon du W). Tous reprennent la plume.

## 10. Septième tour : la passe au propre

Retour : « les courbes sont très bizarres, elles ne sont pas lisses […] il faut repasser par-dessus au propre ».
Mesuré sur toute la police (700) : 607 petites vagues visibles, 596 inflexions parasites, des sauts de courbure à
chaque nœud. Nouveau réglage `"au_propre"` (règle 67) : chaque bord sans vague, puis ses courbures raccordées ; à 700,
368 vagues et 287 inflexions restent — surtout des virages trop serrés (boucle du e de œ æ, bas des crochets du g et
du j) et des jonctions entre traits, qui demandent de reprendre la forme elle-même.

## 11. Huitième tour : la plume au beau lissage

Retours : « il reste vraiment peu […] ça se joue sur les détails », « l'entonnoir de Ab », « la barre du t arrondie »,
et l'idée de l'auteur : un tracé extérieur et un tracé intérieur plutôt que des largeurs. Trouvé en mesurant la police
CONSTRUITE (pas seulement les masters) : l'arrondi TrueType à l'unité cassait les tangentes des courts morceaux — un
escalier ; `simplifier.py` le supprime presque (angles de plus de 5° : 271 → 66). Le pied en crochet est désormais
tracé par ses deux bords (`"pied_trace"`). Recherche sur le changement de graisse fluide : la proposition W3C des
traits à largeur variable (quintique), PowerStroke d'Inkscape (largeurs sur la longueur), Metafont (`penpos`) ; retenu :
la largeur selon la longueur ; écarté : la quintique (elle faisait onduler la largeur).

## 12. Neuvième tour : le croquis de l'auteur

Proposition de l'auteur : « je vais te faire un croquis de comment moi j'écris, et à base de ça, tu vas essayer de
déduire une fonte, mais juste pour les mouvements, les courbes. Après, tu mets ça au propre. » Les mouvements de la
liée viendront donc de son écriture, pas de recettes inventées. Ce qui est prêt :

- les planches (`gabarit_ecriture.py`, rangées dans `croquis/`) : minuscules seules ×3, chaque lettre entre deux n
  (l'entrée basse et la sortie vers un n) et entre deux o (l'entrée haute), des mots et des lettres répétées (eeee,
  llll : la liaison seule), les capitales et leur lien à la minuscule, chiffres et signes, grandes lettres dessinées,
  un texte libre à taille naturelle ; une page de capture au stylet pour qui écrit sur tablette (sens, temps, pression) ;
- la lecture des scans (`lire_ecriture.py`) : redressée, reconnue, découpée case par case, l'encre seule.

La suite, quand les planches reviennent : réduire chaque trait à sa ligne centrale (scan) ou le prendre tel quel
(tablette), le ramener à l'échelle de Glycine (base 0, hauteur d'x 450, pente mesurée puis redressée à 17° ou gardée),
superposer les essais et garder le mouvement qui revient, le refaire au propre (peu de points, extrêmes nets, sans
bosse : la règle 67 appliquée au squelette), en tirer les squelettes des lettres et des liaisons — entrée basse,
entrée haute, sortie — que la plume de Glycine habille ; et montrer côte à côte le croquis et la lettre au propre.

## 13. Dixième tour : les croquis reviennent, en lettres détachées

L'auteur a écrit ses minuscules dans la page de capture (deux ou trois versions par lettre, et un « nan »). Lu dans sa
main : une écriture droite (0°), des ronds qui tournent vers la gauche depuis le haut à droite, des arches qui naissent
bas sur un fût remonté, deux versions de presque chaque lettre (simple, ou d'écriture avec entrée et boucles), et des
formes à lui (f qui descend sous la ligne, a à deux étages, x en deux demi-ronds, k à jambe en cuvette, r sans fût).

Puis : « enlève les trucs des polices liées et juste quand tu me présentes la police je dois pouvoir modifier le tracé
avec l'outil plume ». Les liaisons sont donc mises de côté : les lettres sont présentées détachées, sans leurs traits
de liaison, dans une page où chaque tracé se retouche à l'outil plume (`mk_plume.py`, voir le README de la forge). La
suite part des tracés que l'auteur aura retouchés (collection `lettres` de la page).
