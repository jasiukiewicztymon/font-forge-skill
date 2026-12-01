# Choisir la base, décider les signatures, régler le style

## 1. Choisir la base = choisir l'outil

`python3 nouveau.py` liste les quinze bases. Choisis par l'OUTIL que le brief appelle, pas par ressemblance de
surface :

| Le brief demande… | Base | Pourquoi |
|---|---|---|
| neutre, géométrique, interface, texte court | `sans` | plume ronde à trait constant ; graisse 100-700 et pente |
| humaniste, chaleureux, lisible : édition, texte courant, signalétique | `sans-humaniste` | la plume ronde de `sans` sur une charpente humaniste : ovales tendus, ouvertures larges, arches en biais, largeurs variées |
| neutre, institutionnel, interface : « à la Helvetica » | `sans-grotesque` | la plume ronde de `sans` sur une charpente néo-grotesque : ouvertures fermées, courbes coupées à l'horizontale, largeurs régulières |
| linéale arrondie, douce, signalétique, enfance | `sans-ronde` | la pointe ronde : bouts en demi-cercle, angles extérieurs ronds (la base `sans` avec l'option `"bouts": "ronds"`) |
| égyptienne, mécane, presse, affiche, western | `mecane` | empattements rectangulaires épais, sans congé (la base `sans` avec l'option `"empattements": "egyptiens"`) |
| élégance, luxe, édition, couverture, fort contraste | `serif` | plein et délié, empattements, gouttes |
| livre, site, texte long, édition sobre | `serif-texte` | une garalde : axe oblique, contraste modéré, empattements en congé, chiffres elzéviriens à la demande |
| technique, sport, industrie, tech ; texte lisible | `course` | ronds carrés, bras à plat, jonctions pincées |
| affiche, titre large et dynamique, penché | `course-titre` | la même, plus large, avec une pente |
| chaleur, geste, artisanat, restauration, culture | `pinceau` | fûts pleins, barres légères, contraste doux |
| calligraphie, identité forte, plume plate | `calame` | pleins et déliés donnés par l'angle du bec |
| lettre brisée, gothique, blackletter : bière, métal, tatouage, menus, affiches | `gothique` | bec plat aux coins vifs à 40° : fûts à losanges, courbes brisées en ogive (textura modernisée) |
| gravé, lapidaire, glyphique, signalétique, inscription | `incise` | trait incisé : fûts creusés au milieu, bouts libres évasés et coupés en creux ; l'évasement se règle (`evase`) et disparaît en petit |
| signalétique, écrans, jeux, tech, affiches ; une grille visible | `modulaire` | un module (carré, rond ou arrondi) par case pleine ; la graisse est la taille du module : modules séparés en 300, traits pleins en 700 |
| écriture attachée (cursive) : mariage, pâtisserie, cosmétique, enseigne, signature | `attachee` | italique monoligne à la plume ronde, penchée par dessin, dont les minuscules se lient (calt) ; titrage, 300-700 |
| code, terminal, tableaux de chiffres | `sans`, `course` ou `course-titre`, avec l'option `"chasse_fixe": true` | une cellule de même largeur pour chaque caractère, formes de code (§ 3, point 4 ter ; guide 07) |
| pochoir, marquage, caisse, affiche | une base à traits (`sans`, `course`, `course-titre`, `serif`), avec l'option `"pochoir": true` | des ponts avant chaque intersection droite (§ 3, point 4 ter ; guide 05, règle 46) |

`nouveau.py` affiche, à la création, ce que la base est DÉJÀ (la police de la forge faite avec elle) et les points où
une nouvelle police peut s'en écarter. Lis ces lignes. Si ton brief recoupe la raison d'être de la base (un brief
« calligraphie arabe » sur la base `calame`, « course automobile » sur `course`), les signatures évidentes existent
déjà : ta police doit s'en distinguer par AUTRE CHOSE (un autre angle de bec, d'autres attaques, d'autres proportions,
des capitales qui portent le geste), sinon tu livres la police de la forge sous un autre nom.

**La charpente se choisit aussi.** La base `sans` a trois SQUELETTES sur le même outil : `"squelette": "geometrique"`
(le défaut, rondes presque circulaires), `"humaniste"` (ovales tendus, ouvertures larges, coupes qui suivent le geste,
arches qui partent du fût en biais, a à deux étages, g à un étage ouvert, largeurs variées) et `"grotesque"`
(ouvertures fermées, bouts des courbes coupés à l'horizontale, largeurs régulières, R à jambe droite, G à éperon, a à
deux étages à queue). Le squelette est un choix de direction artistique, à faire avant de dessiner : il change la
charpente de toutes les lettres (et la façon de couper les bouts des courbes), pas l'outil. Pour REDESSINER sur une
charpente, démarre sur sa base (`python3 nouveau.py sans-humaniste "Nom"`, `sans-grotesque`) : tu reçois une copie de
SES recettes. Sur un style de la base `sans` qui n'a pas encore été copié, la clé seule suffit pour essayer
(`essai-sans-humaniste.json`). Comme une variante, c'est un réglage : faire.py compare la police à la base tracée avec
le même squelette, il ne compte pas parmi les lettres redessinées.

**Une option du moteur se pose sur une base** (§ 3, point 4 ter) : la chasse fixe, les bouts ronds, les empattements
égyptiens, le pochoir. `sans-ronde` et `mecane` sont la base `sans` avec une option déjà posée ; la même option vaut
sur `course` et `course-titre` (et le pochoir aussi sur `serif`).

**Une écriture attachée** (base `attachee`) se règle en deux temps, comme elle a été faite : d'abord la lettre seule
(`inclinaison`, `pas_n`, `branche`, la sortie), regardée détachée, dans les mots, et validée ; ensuite seulement les
liaisons et leur espacement (`blanc_lie`, `creux` ; guide 10, « Une écriture attachée »). Seule, ou dans un logiciel
qui ignore calt, chaque lettre reste l'italique validée.

Aucune base ne convient ? Prends la plus proche par l'outil et dis-le. Créer un outil nouveau est possible (voir
`gestes.py` : `Nib`, `flow` ; `gothique.py` : `BecCarre` ; `profil.py` ; `modulaire.py` ; `attachee.py` : la plume
ronde penchée et ses liaisons, et comment chacun a été fait dans `polices/alpha-test/chantiers/`) mais c'est un autre
travail : ne le fais que si le brief l'exige.

## 2. Décider les signatures AVANT de dessiner

Une signature est une règle de dessin qui s'applique à TOUTE une famille de lettres et qui distingue la police de sa
base. Trois à cinq suffisent. Écris-les dans `"brief"`. Exemples :

- « toutes les rondes ouvertes (c e s a 2 3 5 6 9) finissent par une coupe verticale »
- « le point du i, la ponctuation et le tréma sont des losanges »
- « a et g à un étage ; y à queue droite »
- « les capitales sont étroites (largeur × 0,9), les minuscules larges »
- « les barres du t et du f ne dépassent qu'à droite »

Une signature qui ne touche qu'une lettre est une fantaisie, pas une signature. Une signature appliquée en haut mais
pas en bas, ou sur c mais pas sur e, se voit comme une erreur : **la même règle partout, ou nulle part.**

« Partout » veut dire : partout dans la FAMILLE que la signature nomme. Une signature peut s'arrêter à une casse ou à
une famille de lettres si la limite est une règle et qu'elle est écrite (« tête d'attaque sur les fûts du bas de casse ;
pas sur les capitales, où elle fait lire H comme 11 »). Quand une signature se heurte à une règle de lisibilité (l ≠ I ≠ 1,
contre-forme ouverte), c'est la lisibilité qui gagne : on restreint la signature, on le dit dans le compte rendu.

Les signatures se DESSINENT : `faire.py` compte les lettres et chiffres dont la recette a changé et en demande au moins
12. Les signatures à fort rendement, celles qui passent par une fonction commune :

| Signature | Où la dessiner | Lettres touchées |
|---|---|---|
| la fin des courbes ouvertes (coupe, boule, bec, retour) | la fonction des rondes ouvertes ou l'angle d'arrêt commun | a c e f j r s t y C G S 2 3 5 6 9 |
| la tête ou le pied des fûts (bec, empattement, attaque, pied courbe) | une petite fonction `tete(g, x, y)` appelée après chaque fût | b d h i k l m n p r u, puis H I K L… |
| la forme des crochets | la fonction du crochet | f g j t J |
| les diagonales (cambrure, appui, coupe des pointes) | la fonction des diagonales | k v w x y z A K M N V W X Y Z 4 7 |

Le point et la ponctuation forment une signature utile mais ne comptent presque pas dans les 12 (seuls i et j sont des
lettres). Un réglage (`cut_angle`, `width`, `roundness`) ne compte pas : il déplace la base, il ne dessine rien. Une
forme que la base a déjà (le pied du l de la base `course`) non plus. Deux vraies signatures suffisent ; vise 15 à 20
lettres plutôt que 12 tout juste, capitales et chiffres compris.

Quand plusieurs directions sont défendables et que quelqu'un peut choisir : dessine 2 à 4 pistes sur QUELQUES lettres
(n a e g R k, plus un mot), montre-les côte à côte avec un nom et une phrase chacune, et attends le choix. On ne dessine
l'alphabet qu'après. Les pistes écartées sortent du code. Sans personne pour choisir : prends celle que tu aurais
recommandée et dis laquelle.

## 3. Régler le style (le `.json`)

`python3 aide.py reglages <nom>.json` donne, pour chaque réglage, ce qu'il change et sa plage conseillée. Les plages
sont des conseils de lisibilité, pas des limites techniques : tu peux en sortir si le brief le demande (une hauteur d'x
à 440 pour un titrage à grandes ascendantes), les contrôles diront si quelque chose casse. Seuls « ne pas changer » et
« laisser » sont à prendre au pied de la lettre. Ordre conseillé :

0. **L'usage** : `"usage": "texte"` ou `"titrage"` (guide 02). Il décide du reste.

1. **Proportions** : `xh`, `cap`, `asc`, `dsc`. Texte : `xh` 500-530. Élégance : `xh` 460-490 et ascendantes hautes.
2. **Graisses** : `weights` = {valeur wght : épaisseur du fût}. Cinq entrées. Garde l'écart entre voisines régulier.
   La plus grasse ne dépasse pas ce que le dessin supporte : `python3 check.py <nom>.json --limite` le mesure en
   quelques secondes et nomme la lettre qui cède. `default_wght` doit être une des clés de `weights` (un master).
3. **Le caractère global** : rondeur (`roundness` / `squareness`), largeur (`width`, base course), contraste (`hair0`,
   `h_ratio`, `nib_flat`), angles (`cut_angle`, `rise`, `head`, `nib_angle`, `biais`, `tete`, `inclinaison`).
4. **Les variantes de lettres** : `"variantes": {"a": "un-etage"}` choisit la forme des lettres qui en ont plusieurs (le a
   et le g à un ou deux étages, le y à queue droite ou courbe, le l à pied, le I à empattements, le 0 barré ou pointé,
   le 7 barré) ; `python3 aide.py variantes <nom>.json` les liste. C'est un réglage : il
   ne compte pas parmi les 12 lettres redessinées (guide 04, « Variantes de lettres »).
4 bis. **Le squelette** (base `sans`) : `"squelette": "geometrique"`, `"humaniste"` ou `"grotesque"` — la charpente
   de toutes les lettres (§ 1). Il se décide avec la DA, avant les signatures ; une police copiée d'une base garde la
   charpente de sa copie (`nouveau.py sans-humaniste` / `sans-grotesque` pour en changer).
4 ter. **Les options du moteur** : elles changent l'OUTIL ou la chasse, pas les squelettes, et touchent toute la famille
   d'un coup, signes et ponctuation compris. Ce sont des réglages : elles ne comptent pas parmi les 12 lettres
   redessinées.
   - `"bouts": "ronds"` (la pointe ronde : tout bout libre en demi-cercle, le point est l'empreinte de la pointe, les
     pointes tournent) et `"empattements": "egyptiens"` (une mécane : un empattement rectangulaire sur chaque fût et
     diagonale qui finit libre sur un repère), sur les bases `sans`, `course`, `course-titre`. Les bases `sans-ronde`
     (Galet) et `mecane` (Madrier) de `nouveau.py` les ont déjà. Guide 04, « Les options de terminaison ».
   - `"pochoir": true` coupe des ponts dans les traits, sans toucher aux recettes, sur toutes les bases à traits (sans,
     course, course-titre, serif). La structure d'abord : la lettre coupée se lit comme l'entière (pointes et
     croisements entiers). Les coupes sont verticales ou horizontales, avant chaque intersection droite (le trait
     continu reste entier, une panse se sépare de son fût) et aux méplats des courbes (le haut et le bas d'un O, d'un
     S, d'un 3) ; jamais deux à moins de 0,75 hauteur d'x ; aucun morceau plus petit qu'un point et demi ; un signe
     garde sa forme (une coupure au plus). `"largeur": "constante"` pour un pochoir géométrique (Ajour), `"variable"`
     pour une base à contraste (Persienne). `python3 opt_pochoir.py <nom>.json` liste
     les ponts et les intersections laissées entières ; `--planche out_<nom>/pochoir.png` montre la famille. Le pochoir
     minimal (une ouverture par contre-forme) n'est pas une option : il se dessine (guide 05, règles 35 et 46).
   - `"chasse_fixe": true` et `"cellule": 600` (largeur de la cellule en unités) : une police de code, de terminal, de
     tableaux. Toutes les lettres, chiffres, signes et l'espace prennent la même chasse ; les lettres larges se
     resserrent sur leur squelette (les traits gardent leur épaisseur), m w M W @ œ Œ s'allègent, les lettres étroites
     prennent la forme du code (i à barre de pied, l à queue, 1 à pied, I à deux barres…), le zéro est pointé, et la
     police reçoit les signes du code `| [ ] { } < > \ _ ~ ^ * $`. Bases : `sans`, `course`, `course-titre`. Guide 07,
     « La chasse fixe ».
   Les bouts ronds et les empattements se combinent (des empattements tracés à la pointe ronde) ; le pochoir posé sur
   l'une ou l'autre n'a pas encore été essayé : contrôle tout, et regarde. La chasse fixe ne se combine encore avec
   aucune autre option : build.py refuse, avec un message, les bouts ronds, les empattements et le pochoir.
5. **L'approche** : voir le guide 07. Ne la touche qu'après le dessin.

Les réglages ne suffisent jamais à faire une police : ils déplacent la base, ils ne la changent pas. Le contrôle
IDENTITÉ de `faire.py` fait donc deux mesures. « Écart à la base » : la part des lettres qui diffèrent de la base
livrée (il en faut 40 %) — une largeur ou une hauteur d'x changée suffit à l'atteindre, elle ne prouve rien seule.
« Dessin » : les lettres et chiffres dont la RECETTE a changé, la police étant comparée à ce que les recettes de la
base donnent avec tes réglages (il en faut 12). C'est la seconde qui dit si tes signatures existent. Elle liste les
lettres redessinées et celles qui sont restées celles de la base : relis cette liste, elle montre où la police est
encore la base (souvent : toutes les capitales, tous les chiffres).
