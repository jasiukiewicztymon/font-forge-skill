# forge — dessiner une police variable par le code, comme un dessinateur

## Démarrer (pour une personne ou pour n'importe quel modèle)

    pip install -r requirements.txt            # fontTools, fontmake, ufoLib2, skia-pathops, numpy, Pillow, kurbopy
    python3 aide.py                            # les guides et les commandes
    python3 nouveau.py                         # les bases (un outil d'écriture + un alphabet complet qui passe les contrôles)
    python3 nouveau.py pinceau "Ma Police"     # crée ma-police.json et ma_police_recettes.py
    python3 faire.py ma-police.json            # style + contrôles + identité + construction + épreuves + page d'essai

On ne repart jamais d'une page blanche : on choisit une base par son OUTIL, on décide 3 à 5 signatures, on règle le
style, on dessine les signatures dans la copie des recettes, on contrôle, on regarde. Les guides (`guides/01` à `11`)
tiennent chacun sur une page ; la suite de ce fichier est le journal de ce qui a été appris, police après police.
Les polices d'essai et de démonstration des bases sont dans `polices/alpha-test/` (`polices/README.md`) ;
`python3 mk_atelier.py` fabrique la page qui les fait essayer.

## Les bases et les options

`python3 nouveau.py` propose **quatorze bases** : un outil d'écriture et un alphabet complet qui passe tous les
contrôles, avec la police de la forge faite avec lui.

| Base | Outil | Recettes | Police |
|---|---|---|---|
| `sans` | plume ronde, trait constant (charpente géométrique) | `glyphs.py` | Sans de base (`sans.json`) ; Arpent |
| `sans-humaniste` | la même plume, charpente humaniste (`"squelette": "humaniste"`) | `sans_humaniste.py` | Lisière |
| `sans-grotesque` | la même plume, charpente néo-grotesque (`"squelette": "grotesque"`) | `sans_grotesque.py` | Socle |
| `sans-ronde` | la base sans avec l'option `"bouts": "ronds"` | `glyphs.py` | Galet |
| `mecane` | la base sans avec l'option `"empattements": "egyptiens"` | `glyphs.py` | Madrier |
| `serif` | plume à contraste (plein et délié), empattements, gouttes | `serif.py` | Faste |
| `serif-texte` | plume biaise : axe oblique, empattements en congé | `garalde.py` | Lutrin |
| `course` | plume ronde, ronds carrés, bras à plat | `course.py` | Sillage Texte |
| `course-titre` | la même, plus large, avec une pente | `course.py` | Sillage Titre |
| `pinceau` | pinceau à largeur maximale | `encre.py` | Encre |
| `calame` | bec plat tenu à angle fixe | `roseau.py` | Roseau |
| `incise` | trait incisé, à largeur variable le long du trait (`profil.py`) | `incise.py` | Linteau |
| `modulaire` | un module par case d'une grille | `trame.py` (`modulaire.py`) | Trame |
| `attachee` | plume ronde penchée par dessin : une italique dont les minuscules se lient (calt) | `attachee.py` | Liseron |

Et **trois options du moteur**, qui se posent sur une base sans réécrire ses recettes (un crochet dans
`build.raw_master`) : la chasse fixe (`"chasse_fixe": true`, `opt_chasse_fixe.py` ; police de démonstration Réglette),
les bouts ronds (`"bouts": "ronds"`) et les empattements égyptiens (`"empattements": "egyptiens"`, `opt_terminaisons.py` ;
Galet, Madrier). Une option, comme une charpente ou une variante, est un réglage : elle ne compte pas parmi les lettres
redessinées. Le choix : guide 03.

---

Sortie : une police variable à deux axes, **graisse** (`wght`) et **pente** (`slnt`), sans empattement,
à trait constant. Exemple fourni : *Arpent* (139 glyphes, latin de base + français).

    python3 build.py arpent.json out/        # construit out/Arpent[slnt,wght].ttf et .woff2
    python3 check.py arpent.json             # contrôles automatiques (ajouter --limite : graisse maximale)
    python3 proof.py "out/Arpent[slnt,wght].ttf" epreuve.png "Texte|2e ligne" 120 100,400,700 0,-12
    python3 sheet.py arpent.json planche.svg n,a,e,s,R,K,two,y

Dépendances : fontTools, fontmake, ufoLib2, skia-pathops, numpy, Pillow, kurbopy (l'ajustement des bords lisses ; sans lui, les moindres carrés).

## Le principe, en une phrase

Une lettre est une liste de **traits** ; un trait est un **squelette** épaissi par une **plume** ; les traits
se **chevauchent** au lieu d'être fusionnés ; les points sont **les mêmes** à toutes les graisses et à
toutes les pentes.

C'est la pratique des dessinateurs de polices variables : une police variable garde ses chevauchements,
parce que les supprimer casserait la compatibilité entre masters. La fusion (« pathfinder ») ne sert que
pour exporter une police statique.

## Pourquoi l'ancienne méthode échouait

L'ancien moteur fabriquait chaque graisse en découpant et fusionnant des formes (anneau − secteur + barre),
puis un second programme tentait de faire correspondre les points des différents masters. Trois familles
d'erreurs en découlaient, toutes structurelles :

| Symptôme | Cause |
|---|---|
| lettre cassée aux graisses intermédiaires (e, bouts du S) | deux masters avec des points différents, appariés de force |
| trait « pas vraiment rattaché », petit carré qui dépasse (R, K, 2) | fusion ratée, ou bout de trait posé à côté de l'encre |
| épaisseur irrégulière (N, arrondis, terminaisons) | chaque trait avait sa recette ; deux ovales décalés ne sont pas parallèles |

Ici, aucune de ces erreurs ne peut exister : il n'y a ni fusion de courbes, ni appariement, ni recette
d'épaisseur par trait.

## Le processus de création (à suivre pour chaque lettre)

1. **Repères.** Ligne de base, hauteur d'x, capitales, ascendantes, descendantes, dépassement des rondes,
   naissance des arches, ligne des barres. Tout bout de trait se pose sur un repère ou dans un autre trait.
2. **Squelette.** Écrire la lettre comme un geste : `move → line → arc → line`. Primitives partagées :
   fût, barre, diagonale, panse, arche (demi-panse), crochet (quart de panse). Toutes les rondes d'une
   casse dérivent d'une panse de référence (le o, le O). Un trait courbe est toujours **lisse** ; un angle
   = deux traits.
3. **Plume.** `stroke(squelette, épaisseur)`. L'épaisseur est la même partout (`"taper": 0`). La graisse
   de la famille n'est que cette valeur. Les **contre-formes** (le blanc) fixent où va le squelette :
   `cnt(c0, k)` rétrécit linéairement quand le trait grossit.
4. **Jonctions.** Un trait qui en rejoint un autre finit **caché** dans l'encre de l'autre, coupé le long
   d'un repère (`'h'`, `'v'`) ou du bord de l'autre trait. Deux diagonales qui se rejoignent **partagent
   leur pointe** (`zig`) : la pointe est un plat de la largeur du trait le plus large, donc aucun coin ne
   dépasse, même penché. Les traits droits d'une lettre sont soudés en un seul polygone (`weld`).
5. **Pente.** Elle s'applique au squelette, avant la plume. Les traits gardent leur épaisseur, les
   horizontales restent horizontales, les coupes restent sur leurs repères. (Incliner l'image finie
   amincit les fûts et épaissit certaines diagonales : c'est le défaut classique des faux italiques.)
6. **Contrôler, puis regarder.** `check.py`, puis des épreuves à plusieurs graisses et pentes, en grand.

Règle d'or : toute position est une fonction **linéaire** (ou presque) de l'épaisseur du trait. C'est ce
qui rend une graisse intermédiaire identique au dessin direct. Quand une forme doit bouger avec la
graisse (la bouche du e s'ouvre, l'épaule du a s'enroule moins), on le dit par une formule linéaire.

## Les fichiers

(`serif.py`, `faste.json`, `peek.py`, `mk_tester.py` : voir « Deuxième style » plus bas ;
`course.py`, `sillage-texte.json`, `sillage-titre.json`, `base_titillium.json`, `mk_sillage.py` : voir « Troisième style ».)

| Fichier | Rôle |
|---|---|
| `pen.py` | le moteur : squelette (`Sk`), plume (`Stroke`, `Line`), courbe parallèle, soudure (`weld_*`) |
| `glyphs.py` | les lettres, écrites comme des gestes ; `Ctx` = un master (trait, pente, repères) |
| `build.py` | masters → approche → crénage → accents → UFO → designspace → fontmake → drapeaux |
| `check.py` | contrôles : fidélité, structure, bouts cachés, pointes, gouttes, blancs jumeaux, contact, approche, morceaux, contre-formes et fentes, repères, épaisseur, équilibre, référence ; grille (base modulaire), chasse (chasse fixe) |
| `proof.py`, `sheet.py` | épreuves et planche de construction |
| `rythme.py` | le rythme des blancs : côtés de lettres et paires trop lâches ou trop serrés |
| `arpent.json` | le style : repères, tension des panses, graisses (`wght` → épaisseur du trait), pente maximale |

- `gestes.py` : deux outils d'écriture en plus de la plume ronde, la plume plate (calame) et le pinceau.
- `encre.py`, `encre.json`, `roseau.py`, `roseau.json` : recettes et réglages des deux styles « écritures ».
- `pistes.py`, `mk_pistes.py`, `pistes_tpl.html` : esquisses de pistes et page de choix (avant de dessiner).
- `mk_duo.py`, `duo_tpl.html` : page d'essai commune d'Encre et de Roseau.
- `squelettes.py`, `sans_humaniste.py`, `sans_grotesque.py`, `lisiere.json`, `socle.json` : les trois charpentes de la
  base sans (clé `"squelette"`) et les polices de démonstration des deux nouvelles.
- `garalde.py`, `lutrin.json` : la base `serif-texte` (la plume biaise) et Lutrin.
- `attachee.py`, `liseron.json` : la base « écriture attachée » (police Liseron) : l'italique aux lettres détachées,
  et ses liaisons (quatorze formes par minuscule, posées par calt). `liaisons.py` : la vérification des liaisons sur la
  police construite (appelée par `joints.py`) et leur rythme (`--rythme`). `vagues.py` : les vaguelettes et les
  coudes de chaque trait, lus sur le squelette (règle 51).
- `profil.py`, `incise.py`, `linteau.json` : l'outil à largeur variable le long du trait, la base `incise` et Linteau.
- `modulaire.py`, `trame.py`, `trame.json` : l'outil de la base `modulaire` (grille, module, approche et crénage en
  cases, contrôles refaits sur la grille), ses recettes en cases et Trame.
- `opt_chasse_fixe.py`, `reglette.json` : l'option chasse fixe et Réglette ; `opt_terminaisons.py`, `galet.json`,
  `madrier.json` : les options bouts ronds et empattements égyptiens, Galet et Madrier.

## Détails techniques qui comptent

- **Courbe parallèle.** Chaque cubique du squelette donne une cubique de chaque côté : mêmes tangentes
  aux extrémités, passage par le vrai point décalé au milieu. Chaque courbe est d'abord coupée en deux :
  l'épaisseur est alors constante à 0,3 unité près (jusqu'à 4 unités d'erreur sinon, en gras penché).
- **Soudure rejouée.** L'union des traits droits est calculée une fois (pathops) sur un master quelconque ;
  on en retient la *recette* de chaque sommet (« coin n° j du trait i » ou « croisement de deux bords »),
  puis on rejoue la recette sur chaque master. Si la recette ne redonne pas la vraie union sur un master,
  la soudure est abandonnée et les traits restent superposés (toujours valide).
- **Masters.** Le code est la source de vérité, les masters n'en sont que des échantillons. On en met
  autant qu'il faut pour que l'écart entre police et dessin direct reste sous 2,5 unités (ici 5 graisses
  × 2 pentes). Ajouter un master ne coûte rien : il sort du même code.
- **Chevauchements.** Le drapeau `OVERLAP_SIMPLE` est posé sur chaque glyphe pour que tous les moteurs
  de rendu remplissent en « non nul ».
- **Axe de pente.** `slnt` est en degrés anti-horaires : une police penchée à droite de 12° a `slnt = −12`.
- **Graisse maximale.** `check.py --limite` épaissit le master le plus gras jusqu'à ce qu'une contre-forme
  devienne trop petite. Pour Arpent : trait de 126 unités (le triangle du 4 cède en premier) ; le Bold
  est réglé à 120.

## Pour aller plus loin (prévu dans le moteur, réglé à zéro)

- **Largeur variable le long du tracé** : `Stroke(sk, [w0, w1, ...])` accepte une épaisseur par nœud.
- **Pièges à encre** : amincir un trait là où il entre dans un autre (`"taper"` du style) ; à brancher
  dans `arch()` et les panses de b d p q. Peut devenir un troisième axe.
- **Empattements** : un empattement est un trait de plus (une barre courte posée sur le repère), avec son
  propre paramètre de longueur et d'épaisseur.
- **Polices statiques** : instancier la police variable puis fusionner les chevauchements
  (`fontTools.ttLib.removeOverlaps`).

## Quand le brief nomme une police : relever sa structure AVANT de dessiner (`analyse.py`)

« Fais-moi X, mais en… » veut dire : garder la CHARPENTE de X, changer la plume. On ne copie aucun contour ;
on relève comment chaque lettre est bâtie, et on vérifie ensuite que les nôtres sont bâties pareil.

1. `python3 analyse.py REF.ttf "S s 5 M 2"` : la fiche de structure de la référence — un dessin en caractères,
   les traits traversés ligne par ligne (en % du cadre), les ouvertures. On y lit : où naît chaque trait, où il
   finit, jusqu'où reviennent les bouts, où sont les jonctions, quelle lettre est plus large que quelle autre.
2. Écrire la recette DEPUIS cette fiche (jamais depuis les recettes d'un style précédent), puis l'habiller.
3. `python3 analyse.py REF.ttf --compare style.json` : nos lettres ont-elles la structure de la référence ?
   La comparaison se fait à plume égale (la lettre la plus fine est épaissie) et sans nos ornements.
   `python3 analyse.py REF.ttf --cote style.json out.png "S s 5"` : les deux côte à côte, pour l'œil.
4. Mettre `"reference_ttf"` dans le style : `check.py` lève alors une alerte RÉFÉRENCE pour toute lettre qui
   s'écarte. Un écart voulu se déclare, avec sa raison, dans `"reference_ecarts"`.
5. La rondeur des panses se mesure aussi (`roundness`, `roundness_uc`) : sur la référence d'ici, les rondes sont
   nettement plus carrées qu'une ellipse — c'est une grande part de son caractère.

Ce que cette étape a trouvé sur la première version du sérif (10 lettres sur 89) : le 5 était un rond posé sous
un fût (dans la référence, la panse naît au pied du fût, part à plat et n'a pas de côté gauche) ; les bouts du S
et du s s'arrêtaient trop tôt et finissaient par un bec posé à côté de la courbe ; le 3 n'avait pas de barre de
taille ; la barre du f et du t était plus courte que le crochet ; le crochet du g ne revenait pas assez ;
le bras du milieu du F était trop court ; le fût du ? était décalé. Cause : les proportions venaient bien de la
référence, mais les recettes avaient été reprises du style précédent.

Limite : ici la référence est Liberation Sans (mêmes chasses qu'Arial, fichier libre). Elle s'en écarte sur le 1
(pied), le J (barre en haut) et le Q (queue courbe) : ces trois écarts sont déclarés. Avec le vrai fichier de la
police, on remplace simplement le chemin.

## Deuxième style : un sérif à fort contraste (`serif.py`, `faste.json`)

Brief : « une linéale grotesque, mais en sérif de luxe ». On garde le SQUELETTE et les PROPORTIONS de la
linéale (hauteurs 519 / 716 / −210, largeurs de lettres, a à deux étages, g simple, R à jambe droite, G à barre,
1 à drapeau) et on change la PLUME. Rien n'est copié d'un contour existant : seules des proportions servent de repère.

**La plume a deux largeurs.** `S` = plein (ce qui descend, les côtés des rondes), `H` = délié (ce qui monte,
les horizontales, le haut et le bas des rondes). Une recette dit seulement où est le plein et où est le délié.

| Primitive | Ce que c'est | Dans le code |
|---|---|---|
| fût / délié droit | trait droit de largeur S ou H | `vstem`, `bar`, `diag`, `zigw` (pointes partagées, largeurs différentes) |
| trait effilé | trait droit qui passe d'une largeur à l'autre (7, !, accents, queue du Q) | `taper` |
| panse | **un ovale dans un ovale** : on donne la largeur aux 4 points cardinaux, les deux bords sont des ovales exacts | `sk.arc(..., wq={0:…,90:…,180:…,270:…})` |
| trait à épine | squelette + largeur par nœud, bord décalé (S, s, descente du 2) | `sk.arc(..., wq, oval=False)` |
| empattement | un délié posé sur le repère, au bout du fût ; d'un seul côté, il part de l'axe du fût | `serif`, `dserif` |
| goutte | cercle tangent au bord extérieur du trait, qui avale son bout | `ball` |
| bec | petit trait vertical au bout d'un délié DROIT (E F L T Z, base du 2, drapeau du 5 et du 7) | `abeak` |
| plein interrompu | bout d'un délié COURBE de capitale (C G S €) : le trait s'épaissit vers l'intérieur et s'arrête net ; le bord extérieur reste l'ovale, donc le bout est aligné sur la courbe | `sk.arc(..., wq={0: épaisseur, ...})` arrêté avant le cardinal |

**Règles de jonction propres au contraste**
- Un délié naît sur l'AXE du fût (arche du n, panse du b) : son bout est caché, il sort du fût en biais.
- Deux traits de largeurs différentes qui se rejoignent en pointe partagent un plat large comme le plus épais (`zigw`).
- Un trait épais ne peut pas se cacher dans un délié : on le coupe LE LONG de l'axe du délié (jambe du k, du R)
  ou le long du bord de l'autre trait (Y, 4, base du 2, barre du 7) — jamais d'angle qui dépasse.
- Graisse : seul S change (H presque pas). Les contre-formes cèdent 45 % de ce que le plein gagne ; le reste
  élargit la lettre. Les rayons des gouttes et les débords d'empattement sont des fonctions linéaires de S.

**Ce qui a été appris en route (erreurs et corrections)**
- Un style ne se déduit pas d'un autre : repartir des recettes de la linéale a donné un sérif « générique ».
  Chaque recette part de la fiche de structure de la référence.
- Un bec vertical au bout d'une courbe n'est pas « sur » la courbe : il crée une marche. Soit la courbe finit
  par un plein interrompu (capitales), soit par une goutte (bas de casse, chiffres).
- Le s n'est pas un S réduit : goutte aux deux bouts, épine moins couchée.
- M à fûts verticaux + contraste = un N suivi d'un fût. Jambes légèrement ouvertes : un V entre deux jambes.
- Les bords d'un trait doivent TOUJOURS être recollés d'une pièce à la suivante : un seuil (« recoller si
  l'écart < 0,5 ») fait apparaître un point de plus à certaines graisses, et la police ne s'interpole plus.
- Décaler un squelette ovale avec une loi de largeur donne un contour extérieur en losange dès que le contraste
  est fort : pour une panse, il faut poser les DEUX bords comme des ovales (d'où `oval=True`).
- `min(a, b)` dans une recette crée un coude entre deux masters (écart police / dessin de 8 u sur le c) :
  n'écrire que des fonctions linéaires de S.
- Goutte du r collée au fût en gras, gorge du a fermée, triangle du k bouché : trouvés par `check.py`,
  réglés en laissant la géométrie bouger avec la graisse (bras du r plus long, panse du a plus basse, k plus large).
- f + i, f + l, ( + j se touchent : le crénage peut maintenant ÉCARTER une paire (`"kern_open": true`).
- Approche : un fût à empattements se mesure au fût, pas au bout de l'empattement (`C.sb_n`, `C.serif_out`).

**Outils** : `python3 analyse.py REF.ttf --compare faste.json` (structure comparée à la référence),
`python3 peek.py faste.json apercu.png "n a e s" 62,172 0.5 --raw` (aperçu direct, sans compiler),
`python3 check.py faste.json --limite`, `python3 build.py faste.json out/`, `python3 mk_tester.py` (page de test).

**Limites de cette première version** : pas d'italique ni de pente (un sérif penché n'est pas une italique) ;
empattements sans congé (raccord à angle droit) ; pas de `&` ; pas de taille optique (les déliés de 16 u
disparaissent sous ~20 px : c'est une police de titrage).

## Troisième style : une famille « course », un style de texte + un style de titrage (`course.py`)

Brief : « une police inspirée d'un logo de course automobile, adaptée au texte courant, avec une version de
titrage, sur la base d'une police existante ». Un logo n'est pas un alphabet et il appartient à sa marque : on ne
le redessine pas, on n'en reprend ni les lettres ni le nom. On en garde l'ESPRIT (vitesse, technique) et on le
traduit en règles de dessin qui valent pour toutes les lettres.

**1. Choisir la base et la relever.** Base : Titillium Web (licence OFL), une linéale à ronds carrés lisible en
texte. `python3 analyse.py REF.ttf --proportions base_titillium.json` relève : hauteurs, épaisseur de la plume
(horizontale et verticale), rondeur des panses (`k_o`), et pour chaque lettre sa largeur d'encre et ses approches.
Les recettes lisent ce fichier (`"base"` dans le style) : `C.wid('n', 2)` = largeur du n de la base, corrigée de
la graisse et du facteur `width` du style. Puis `"reference_ttf"` : `check.py` vérifie la structure lettre par lettre.

**2. Le vocabulaire (ce qui fait que ce n'est PAS la base).**
- ronds carrés (`roundness` 0,72 texte / 0,76 titrage) ;
- toute courbe ouverte finit par un BRAS À PLAT (c, e, s, a, 2, 3, 5, 6, 9, G, S, J…), jamais par un crochet ;
- « coupe de vitesse » : le bout libre d'un trait horizontal est coupé en biais vers l'avant (`cut_angle`) ;
- jonctions pincées : là où une courbe rejoint un fût, le trait s'amincit (`joint`) — une entaille nette ;
- points en parallélogramme (`spot`), u = n retourné, 6 = 9 retourné, 4 ouvert, S / s / 2 / Z à pans droits.

**3. Deux styles, les mêmes recettes.** Seuls les réglages changent :

| | `sillage-texte.json` | `sillage-titre.json` |
|---|---|---|
| usage | paragraphe (dès 11 px) | titres |
| largeur (`width`) | 1,03 | 1,26 |
| rondeur | 0,72 | 0,76 (plus carré) |
| coupe de vitesse | 9° | 14° |
| pincement (`joint`) | 0,40 (entaille marquée : garde le blanc en petit) | 0,62 |
| approche d'un fût (`sb_stem`, maigre → gras) | 79 → 60 u | 58 → 40 u |
| graisses (trait) | 300–700 (54–122 u) | 400–800 (84–134 u) |
| pente | — | 0–12°, avec un master à mi-pente (`slant_mid`) |
| pied du l | oui (l ≠ I ≠ 1 en texte) | non |

**Ce qui a été appris en route**
- *Fente ≠ trou bouché.* En gras, une contre-forme peut garder assez d'aire et n'être plus qu'une fente. Trois
  réglages par style : `hole_min` (épaisseur d'un trou, en traits), `aperture_min` (ouvertures), et dans les
  recettes `OUVERTURES = {lettre: côtés}` : 'g' / 'd' mesurent l'ouverture près du bord, 'm' au milieu (la fente
  entre le bras et la ronde du 6 et du 9 n'était visible qu'au milieu : le test au bord ne voyait rien).
  Correction de dessin : la ronde du 6 / 9 rétrécit quand le trait grossit (`ry9 = 0,37·CAP − 0,61·W`).
- *Coin intérieur d'un trait très épais.* Quand la plume est plus épaisse que le rayon d'un virage, le bord
  intérieur « mathématique » se replie : petite pointe dans la contre-forme (8, B, a, ? en gras penché). Une vraie
  plume laisse un coin net. Dans `pen.py` : (a) une poignée ne dépasse jamais le point où les deux tangentes se
  croisent (`_handles`) ; (b) si le bord se replie vraiment, le nœud du virage devient le coin, à l'endroit où
  les deux pans se croisent (`repair_rail`). Même nombre de points à toutes les graisses. Test : POINTE.
- *Mesurer la forme, pas le rang des points.* Près d'un coin intérieur, un point glisse le long de sa courbe
  d'une graisse à l'autre sans la déformer : FIDÉLITÉ mesure alors la distance réelle entre les deux tracés.
- *Pente + trait épais = interpolation moins droite* : un master à mi-pente (`"slant_mid": true`) et cinq
  graisses ; `check.py` teste au milieu de chaque intervalle de pente.
- *La graisse maximale dépend du style* : 124 u pour le texte, 136 u pour le titrage (plus large, donc plus de
  blanc à remplir) — donnée par `python3 check.py style.json --limite`. Pour un vrai « Black », il faudrait des
  horizontales plus fines que les verticales (la base le fait) : c'est une décision de dessin, pas un réglage.
- Un 4 fermé donne un triangle minuscule en gras : 4 ouvert (comme la base). Le bras du k part du bord du fût.

**Outils** : `python3 check.py sillage-titre.json`, `python3 build.py sillage-texte.json out_sillage`,
`python3 mk_sillage.py` (page de test : un titre en Sillage Titre, un paragraphe en Sillage Texte).
Le chemin `"reference_ttf"` des deux styles pointe vers `ref/titillium/TitilliumWeb-Regular.ttf` (joint, avec sa
licence OFL) ; sans ce fichier, le test RÉFÉRENCE est simplement sauté.

**Limites** : pas de `&`, `@`, `%`, `#` ; pas de vraie italique pour le texte (la pente n'existe que dans le
titrage) ; pas de chiffres tabulaires ; crénage calculé, non relu paire par paire.

## L'approche (l'espacement) : une règle optique, relevée sur la base

Retour d'usage sur la famille « course » : « les espacements sont trop larges, surtout en gras ; ça dépend des
lettres, surtout autour des i ». Quatre causes, quatre corrections.

1. **Le blanc d'un fût ne bougeait pas avec la graisse.** Le trait doublait, le blanc entre deux fûts restait de
   146 u : en gras, les lettres paraissent étirées. Le relevé de la base le dit : elle passe de 75 u (Regular) à
   65 u (Bold). → `"sb_stem": [maigre, gras]` dans le style : l'approche d'un fût, donnée aux deux graisses
   extrêmes, linéaire entre les deux. Texte : 79 → 60. Titrage : 58 → 40 (un titre se serre plus qu'un texte).
2. **L'approche se mesurait au bord de la boîte de la lettre**, pas au fût : le point du i (plus large que son
   fût) écartait le i de ses voisines. → la mesure se fait dans la BANDE de la lettre (ligne de base → hauteur d'x
   ou de capitale).
3. **Des facteurs fixes par lettre (r : 0,2 ; c : 0,35 ; T : 0,3…) ne suivent pas la graisse** : quand le fût se
   serre, le blanc que portent déjà un r ou un T ne change pas, et ces lettres deviennent les plus lâches.
   → règle optique (`"spacing_mode": "optique"`) : **approche d'un côté = approche d'un fût − blanc moyen que ce côté
   porte déjà**, compté dans la bande jusqu'à une profondeur limite (`"sb_depth"`, en part de la hauteur d'x).
   Cette règle n'est pas inventée : `python3 analyse.py REF.ttf --proportions base.json` la relève sur la police de
   base (clé `approche`). Sur Titillium Web : profondeur 0,14 ; elle retrouve les approches réelles à 3 u près en
   médiane (9 u pour 90 % des côtés), en Regular comme en Bold. Une retouche voulue reste possible : `g.sb_adj`.
4. **Le crénage ne regardait que certaines paires, rang par rang.** En serré, tout peut se toucher : bras du f et
   point du i, accents larges, crochet du j ; et un point glissé sous la diagonale d'un 4 « ne se voit pas » rang par
   rang. → `"kern_open": true` + `"kern_floor"` (distance minimale, en part du trait) : TOUTES les paires sont
   mesurées, y compris en biais (`build.near_all`), et écartées de ce qui manque. `"kern_strength"` : part du blanc
   en trop que le crénage retire (0,6 par défaut ; 0,85 pour un titrage).

**Tests ajoutés** : APPROCHE (le blanc entre deux fûts ne grandit pas avec la graisse), CONTACT (aucune paire ne se
touche). `check.py` affiche le rythme à chaque graisse. **Outil** : `python3 rythme.py style.json 800` (côtés de
lettres et paires les plus lâches / serrés) ; `python3 rythme.py style.json 800 image.png "mots"` (les blancs chiffrés).

Ces deux tests lèvent maintenant des alertes sur le PREMIER style (`arpent.json`) : son blanc de fût grandit avec la
graisse et quelques paires rares se touchent (î î, j j, q j). Non corrigé ici — même remède : `sb_stem`, mode optique.

**La même règle sur le sérif** (`faste.json` : `"spacing_mode": "optique"`). Rien à écrire pour les empattements : dans
la bande, le bout de l'empattement est le bord extrême, et le blanc entre ce bout et le fût est compté — le fût
retrouve donc son approche pleine. Profondeur relevée sur la référence du sérif : 0,15. Trois réglages en plus :
- `"sb_overhang"` — débord HORS bande : le crochet du j ou du y sous la ligne de base, la goutte du f au-dessus de la
  hauteur d'x avancent chez la voisine sans être vus par la bande ; l'œil les compte (« au juge » paraissait collé).
  Leur surface, ramenée à la hauteur de la bande, s'ajoute à l'approche (1,0 = toute la surface).
- `"sb_depth_fig"` — les chiffres comptent moins profond (0,55 × la profondeur) : dates et prix gardent un rythme
  régulier, et un 1 en début de nombre ne colle pas au mot précédent.
- `"kern_strength": 0.8` — T, V, Y, A suivis d'une minuscule étaient trop lâches à 0,6.
Effet mesuré (400) : chiffres 73/73 partout → 1 : 63/63, 4 : 63/63, 7 : 72/66 ; f à droite 8 → −26 (sa goutte passe
au-dessus de la voisine, le crénage écarte f + l, f + b) ; j à gauche +35 ; v, w, y, x, z, t resserrés de 10 à 17 u.

## Retouches du sérif après usage : gouttes, M, W

- **Goutte posée « à côté » de la courbe** (r, c, f, s…). Le centre de la goutte était sur la COUPE du bout du trait ;
  au bout d'un arc d'ovale, cette coupe n'est pas d'équerre avec le bord (20° sur le r, 12° sur le c, 5 à 6° sur
  f, s, a). → le centre se place sur la perpendiculaire au BORD lui-même : le bord de la courbe devient le bord de
  la goutte, sans cassure. Test GOUTTE (angle < 2°, bout du trait entièrement dans la goutte).
- **M déséquilibré en gras.** Les jambes sortaient d'un calcul de pointes partagées : leur inclinaison changeait avec
  la graisse et s'inversait (pieds rentrants), et la pointe du V restait au milieu de la lettre — la contre-forme de
  droite, bordée par le plein, disparaissait. → quatre traits posés explicitement : jambes presque droites
  (ouverture 1,7°, la même partout), pointe du V centrée entre les BORDS INTÉRIEURS des deux jambes.
- **W, w : même défaut**, trouvé par le test et non à l'œil : la pointe du milieu était au milieu de la lettre, le
  blanc de droite plus large de « plein − délié » (270 / 347 u). → pointe décalée (`w_points`).
- Test BLANCS : M, W, m, w — deux contre-formes sœurs à ±20 % ; jambes du M stables, pieds jamais rentrants.

## Quatrième et cinquième styles : deux écritures, deux OUTILS (`gestes.py`, `encre.py`, `roseau.py`)

Brief : une police inspirée de l'écriture chinoise et japonaise, une autre inspirée de l'écriture arabe. Le piège est
le cliché (des lettres latines déguisées en caractères). La règle suivie : **on reprend l'outil et la logique du trait,
jamais la silhouette des lettres d'origine**. Une écriture, c'est d'abord un outil tenu d'une certaine façon.

**Choisir avant de dessiner.** Chaque écriture se traduit de plusieurs façons (pinceau ou caractères d'imprimerie ;
calame ou koufique géométrique). `pistes.py` esquisse quelques lettres par piste, `mk_pistes.py` les compose en mots et
fabrique une page de choix. On ne dessine l'alphabet qu'une fois la piste choisie ; les pistes écartées sont jetées.

**Le calame (Roseau) : `gestes.Nib` + `gestes.NibStroke`.** Le bec est une ellipse très aplatie (demi-largeur a,
demi-épaisseur b, angle 58°) qui glisse le long du squelette **sans jamais tourner**. Le bord du trait est la trace
exacte du bec : point du squelette ± point du bec le plus avancé dans la direction normale. Conséquences, toutes
gratuites : pleins quand le geste traverse le bec (horizontales, « \ »), déliés quand il file le long du bec (« / »),
bouts taillés dans l'angle du bec, contre-formes en amande avec un angle net au délié.
- Un bord par segment du squelette (chaque courbe coupée en 4) : la structure est la même à toutes les graisses.
- Première tentative, abandonnée : un bec rectangulaire découpé aux « retournements » du geste. Juste, mais le nombre de
  morceaux dépend de la géométrie (donc de la graisse) et le bord garde des facettes. L'ellipse donne des courbes lisses.
- **Règle de jonction** : un trait qui naît d'un autre part d'un nœud posé sur l'AXE de cet autre trait (sa taille en
  biais est alors contenue dans l'encre). À un sommet où deux traits se rejoignent sans que l'un contienne l'autre
  (V, A, N, M, Y), on pose l'empreinte du bec (`g.pose`) : elle contient les deux tailles.
- Les cotes sont données par les bords VISIBLES ; les fonctions (`fut`, `barre`, `bowl`, `libre`) retirent ce que le bec
  ajoute (`vx, vy` pour un fût, `hx, hy` pour une horizontale).
- La liaison couchée sur la ligne de base a une avancée fixe (`reach`) : si elle suivait la largeur du bec, le blanc
  entre deux fûts grandirait avec la graisse.

**Le pinceau (Encre) : `flow`, `geste`, `cale`.** Un geste dont chaque nœud porte sa largeur. Les traits de base de
l'écriture régulière deviennent des fonctions : `heng` (horizontale légère qui monte de 6°, bouts coupés en biais),
`shu` (fût plein, tête en biais, pied net), `gras` (descente « \ » pleine), `leger` et `monte` (montée « / »
légère), `diag` (le geste commun des diagonales), `crochet` (un fût qui fait un quart de tour puis file à plat),
`ouvert` (une ronde ouverte), `point` (un carré penché).

Les quatre premières versions suivaient le pinceau à la lettre : traits qui s'effilent en pointe, pieds qui gonflent,
gouttes. Retour d'usage, net : ça déséquilibre la police. D'où **les règles d'équilibre du trait**, à appliquer à tout
style sauf demande contraire (`"trait_rules": true`, contrôle `TRAIT`) :

1. **Un outil a une largeur** (`brush_max`). La pleine pression la donne, rien ne la dépasse : `gestes.path` rabote
   toute largeur demandée au-delà, `gestes.largeur` mesure la largeur RÉELLE en travers du geste. Contrôle `PINCEAU`.
2. **Un trait droit garde sa graisse.** Pas de moitié grosse et de moitié fine le long d'un même axe. La variation vient
   du RÔLE du trait (fût plein, barre légère, descente pleine, montée légère) ; elle ne change en cours de trait que
   DANS un virage (flancs pleins, haut et bas légers). `TRAIT` refuse plus de 30 % d'écart sur un trait droit.
3. **Rien ne finit en pointe, rien ne devient un cheveu.** Jamais moins de 30 % de l'outil. Les accents sont de petits
   parallélogrammes, la cédille un petit crochet de graisse constante, les parenthèses varient de 0,50 à 0,66.
4. **Pas d'ondulation.** La fin d'un trait tourne dans le même sens que le virage qui précède (`TRAIT` cherche une
   inversion de courbure dans le dernier segment). Un S voulu se déclare : `flow(..., ondule=True)` (le « ? »).
5. **La même fin partout.** « Soit tu suis la courbe partout, soit nulle part. » Deux familles, chacune tenue en haut
   COMME en bas : une ronde ouverte (c, e, s, r, 2, 3, 5, 6, 9) suit sa courbe jusqu'au bout, avec la même graisse de
   fin en haut et en bas ; un crochet au bout d'un fût (f en haut ; g, j, t, J en bas) fait un quart de tour puis file
   à plat. Une barre qui dépasse la montée d'un côté (Z, z, 2, 4, 7) la dépasse autant de l'autre.
6. **Un fût porteur ne s'effile pas** (lisibilité). Le fût de p et de q garde sous la ligne l'épaisseur de celui de b
   et de d. Contrôle `FÛT` : au milieu de la descendante, au moins 85 % du fût de b et d.

**Les diagonales portent le caractère** (`diag_bow`, `diag_appui`). La v5 appliquait les règles ci-dessus jusqu'au
bout : diagonales droites, de graisse constante, coupées à plat. Retour d'usage : k, v, A, K, R « perdent de la
personnalité, ça devient trop géométrique ». Leçon : **enlever un défaut (les pointes) ne doit pas enlever le geste**.
Quatre pistes ont été esquissées sur k v w y A K R V et montrées côte à côte (crochets, gestes courbes, appuis, les
deux derniers ensemble) ; la piste retenue est « gestes courbes + appuis », les autres sont sorties du code.
- **Chaque diagonale est UN arc** : `diag` trace deux nœuds, tangentes tournées de ± 4 × cambrure. Avec un nœud au
  milieu (l'ancien `geste(..., bow=)`) et des bouts coupés, le trait ondulait en S.
- **Où regarde le ventre** (`vers`) se décide lettre par lettre, vers le blanc que le trait enferme : le A s'ouvre vers
  ses pieds comme 人, le x comme 乂, les V (v, w, y, V, W, Y) s'évasent vers le haut, les jambes de k, K, R et la queue
  du Q se couchent vers leur pied, la jambe du 7 se redresse vers son pied. Une diagonale tenue aux deux bouts entre
  deux fûts ou deux barres (N, M, Z, z, 4) reste droite : c'est une liaison, pas un geste.
- **L'appui** (`libre`) : le pinceau s'appuie à UN bout (plein), l'autre est plus léger de 20 à 25 %. Descente « \ » :
  appuyée à son pied s'il est libre (A, k, K, R, x, Q), sinon à sa tête (v, w, y, V, W, Y). Montée « / » : tête
  appuyée (`monte`), sauf la jambe gauche du A, appuyée à son pied. Les jonctions s'en trouvent allégées.
- **Tête de pinceau sur les montées** (`monte`) : coupe dans le biais de la tête des fûts, presque en travers du trait,
  donc sans pointe. Une descente « \ » part à plat : le pinceau y entre dans le sens du trait, la même coupe y ferait
  une pointe de 35°. Le coin de la tête est calé sur le repère (`g.cale`), le trait ne partant plus dans l'axe de sa corde.
- **Une jonction sur une diagonale cambrée se LIT sur le tracé** (`axe_y` : barre du A, jambe du k, descente du y). Le
  point n'est plus sur la corde. La lecture se fait par dichotomie, pas par échantillons : au plus proche échantillon,
  le point sautait d'une graisse à l'autre (écart police / dessin de 4,3 u sur le A).

**Les accents ont la graisse du texte.** Retour d'usage : « les accents ne correspondent pas à la graisse du texte, ils
sont trop fins ». Deux causes, à ne pas refaire : (1) l'épaisseur d'un accent se mesure EN TRAVERS du trait, pas à
l'horizontale — un parallélogramme couché large de 0,66 w ne fait que 0,57 w en travers, et les bras d'un circonflexe
de 0,62 w de large n'en faisaient que 0,36 ; (2) elle ne se réduit pas sur les capitales, seule la hauteur se réduit.
Valeurs retenues, en travers : aigu et grave 0,78 w ; bras du circonflexe 0,60 w + 9 u (il s'élargit et monte quand
il s'engraisse, sinon son creux se bouche) ; points du tréma 0,82 du point du i ; cédille 0,60 w.

**Le e.** Retour d'usage : « la barre monte puis redescend bizarrement » et « la courbe en bas n'est pas fluide ».
- La barre monte de 6° comme toutes les barres ; la panse la rejoignait par un bout coupé à l'horizontale, d'où une
  marche sous la barre. La panse part maintenant du bord BAS de la barre, en travers d'elle (direction `(-r, 1)`) : le
  dessous de la barre et le bout de la panse ne font qu'une seule droite jusqu'à la pointe.
- La fin du bas était écrite à l'œil (72° pour une corde à 27°) : un plat suivi d'un coude. **Une fin de courbe ne
  s'écrit plus, elle se calcule** : `sur_arc` donne la direction de l'arc qui part du nœud voisin (la corde fait le
  même angle avec les deux tangentes) ; `ouvert` l'applique à toutes les rondes ouvertes, `depart` aux fins du haut
  (c, s, C, G, S, 2, 3, 6, ?). Contrôle `TRAIT` : une fin de courbe visible dont les deux angles diffèrent de plus de
  15° lève une alerte (un quart d'ovale passe). Un bout qui est une jonction se déclare : `flow(..., lie='0')`.

**Le point** : un carré un peu penché (`point`). Flancs verticaux écartés de la largeur du pinceau, haut et bas dans le
biais de la tête des fûts (`head`, 22°) : le i est un fût dans lequel on a taillé un blanc. Essais écartés : le rond
(ne se fait pas d'un geste au pinceau), le carré droit (cassait la direction artistique), le parallélogramme couché
(trop fin). La virgule part de ce point : une queue courte (`g.forme`) prolonge son flanc droit, se courbe vers la
gauche et finit par une petite coupe, pas par une pointe. Les guillemets ’ ‘ ” “ sont la même forme, retournée.

Pièges rencontrés, à ne pas refaire :
- **`flow` avec une coupe (`c0`/`c1`)** : la partie droite avant la coupe (0,9 × la largeur) est prise SUR la courbe.
  Le nœud de fin doit donc être posé sur la coupe elle-même, sinon le virage est écrasé aux graisses fortes (le bas du
  G ondulait, le « ? » faisait un coude).
- **Une fin de courbe reste sur son arc** : sa tangente fait deux fois l'angle de la corde depuis le sommet
  (`a = 2·atan2(dy, dx)`). Une direction écrite « à l'œil » donne un plat suivi d'un coude (le bras du r).
- **Un trait qui naît d'un fût naît DANS le fût** (5, arches) : son bout serait sinon visible sous le pied.
- **L'arrivée d'une diagonale contre un fût** tombe dans le coin du pied (`au_pied`), elle ne déborde pas (N).
- **`g.cale(fn, repère)`** : le point bas d'une courbe ou le coin d'une barre coupée en biais ne se calculent pas de
  tête. On trace, on mesure, on retrace décalé pour tomber pile sur le repère.
- **`smooth_handles`** : poignées d'Hermite (dérivée exacte du bord aux deux bouts) pour les traits dont la largeur
  varie ; sans elles un point de contrôle sautait entre deux masters (écart police / dessin jusqu'à 28 u, puis 0,8 u).

**Contrôles adaptés** (`check.py`) : `PLUME` (à toute graisse, le plein du o vaut la largeur du bec et le délié son
épaisseur), `ÉQUILIBRE` (l'axe d'un o à la plume penche de ce que le bec impose, pas plus), `CONTRASTE` pour tout
style qui déclare `"contrast": true`, `POINTE` version pinceau (on cherche un vrai demi-tour du bord, pas une poignée
qui dépasse le croisement de deux tangentes presque parallèles), jambes du M mesurées hors des tailles en biais.

Résultats : Roseau, 5 masters, écart ≤ 2,4 u, graisse maximale 88 u de fût (au-delà le y se bouche) ; Encre, 5 masters,
écart ≤ 0,4 u, graisse maximale 148 u de fût mesurée sur la v5 (la police s'arrête à 122). Page d'essai commune : `mk_duo.py`.

## Essais par d'autres modèles : ce que cinq polices fictives ont appris

La forge a été confiée, avec ses trois skills et rien d'autre, à cinq agents de trois tailles de modèle, chacun avec un
brief fictif (une appli de randonnée, une maison d'édition « comme une garalde », une boulangerie, un festival, une
librairie-café). Les cinq ont rendu une police qui passait les contrôles. Leurs journaux ont montré ce qui manquait :

- **L'identité se contournait par un réglage.** Deux polices sur cinq n'avaient que 2 lettres redessinées : tout le
  reste était la base, élargie ou arrondie. `faire.py` mesure maintenant le DESSIN à part : la police est comparée à ce
  que les recettes de la base donnent avec les mêmes réglages, et il faut au moins 12 lettres ou chiffres redessinés.
- **Un caractère absent passait.** La base sérif n'avait pas de °, la base sans ni °, ni ·, ni “ ” : l'épreuve montrait
  un pavé noir et aucun contrôle ne le voyait. Les six bases ont maintenant le même jeu de 137 caractères, le contrôle
  `JEU` lève une alerte dès qu'il en manque un, et l'épreuve le dit en toutes lettres.
- **Un signe cassé passerait aussi.** Contrôle `FORME` : chaque lettre a le nombre de morceaux et de contre-formes
  fermées que sa forme exige (un o bouché, un point soudé à son fût, un trait qui déborde). Une forme voulue (pochoir,
  barre interrompue) se déclare : `"formes_voulues": {"A": "barre interrompue"}`.
- **Une police « livrable » ne savait pas écrire le nom de son projet.** « Mie & Croûte » : le jeu commun n'a pas de &,
  et rien ne le disait. Le style porte maintenant `"mots"` (le nom du projet tel qu'il s'écrira, un titre type) :
  `faire.py` refuse LIVRABLE si un de leurs caractères manque, et les met en tête de l'épreuve. Le jeu commun n'a
  toujours ni & ni @ % # × : c'est le prochain chantier des bases.
- **Le nom du client donné à la police** (« Volt », « Cairn »). `nouveau.py` le rappelle au moment où le nom se choisit,
  et `faire.py` s'arrête si le nom de la police est un des mots du projet (sauf `"nom_demande": true`).
- **`"usage"`** (`texte` ou `titrage`) se décide dans le style. « texte » active `CONFUSION` : l, I, 1 se distinguent
  par leur silhouette (ce qui dépasse du fût en tête et au pied), 0 et O par la largeur ou une barre.
- **`POINT`** : le point final n'est jamais plus fin que le fût.
- **Chiffres tabulaires** (`"tabular_figures": true`, contrôle `CHIFFRES`) : même chasse pour les dix chiffres, aucun
  crénage entre chiffres et ponctuation. Une heure ou une altitude qui change ne fait plus bouger la ligne.
- **`check.py --limite`** prenait plus de deux minutes (tous les contrôles à chaque pas) : il ne teste plus que ce qui
  cède (contre-formes, ouvertures, forme) sur le master droit, et répond en quelques secondes.
- **`faire.py`** vérifie d'abord le style (une `default_wght` absente de `weights` donnait une erreur obscure de
  fontmake), tire deux épreuves (grand corps, avec les lignes penchées si la police a une pente ; petit corps à
  l'échelle 1) et une page d'essai avec la police seule (`--comparer` y ajoute celles de la forge).
- **`peek.py`** accepte des caractères (« Il1 0O »), dit où il a écrit, et `--mesure` donne les bords en chiffres.
- **`aide.py recette`** montre les lettres dessinées dans une boucle ; **`nouveau.py`** dit ce que la base est déjà et
  où une police peut s'en écarter.
- **Guides** : gabarit de brief (02), plages = conseils et non limites, signature limitée à une casse (03), trois
  exemples écrits et vérifiés — point en losange, l à pied, zéro barré —, largeurs par famille, `vx/vy/hx/hy` (04),
  seuil de FIDÉLITÉ et calage (06), pente droite par défaut (07).

Une deuxième série a repris, avec la forge corrigée, les trois cas les plus faibles de la première (mêmes modèles) :
13, 14 et 17 lettres redessinées au lieu de 2, 9 et 2, aucun contrôle en alerte, trois à neuf minutes par police. Elle
a montré à son tour ce qui manquait (le « & », le nom du client), corrigé ci-dessus.

**Retours après les essais.** Deux remarques de lecture « de loin ». (1) *Des ronds au bout du t, du c, du e, du s* :
ce n'était pas un défaut de rendu mais la signature d'une police d'essai, une boule en fin de courbe, posée sur la ligne
de base à droite, là où tombe le point final. Contrôle `FAUX POINT`. (2) *Les lettres bavent selon la graisse* : mesuré
avec `blancs.py` contre des références, deux rondes voisines n'avaient plus que 0,26 à 0,31 fût de blanc en gras (0,55
dans la référence), et les mots de Roseau se collaient (blanc visible entre deux mots : 1,8 à 2 fois le blanc entre deux
fûts, contre 2,3 à 2,7). Remède : des boîtes de contact qui dépendent de ce qui se fait face — entières entre deux
flancs, réduites pour un bout, ce qui laisse deux t s'emboîter — (`kern_floor`, `kern_tip`, `sb_flanc`), un espace plus
large pour Roseau, et les contrôles `SERRÉ` et `ESPACE`.

Ce que ces essais ne disent pas : ils jugent si la démarche tient debout et si les contrôles attrapent les défauts, pas
si la police est belle. Ce jugement-là reste celui de la personne qui la commande.

## Variantes de lettres : le a à un ou à deux étages (29 novembre 2026)

Une même lettre peut maintenant exister en plusieurs formes dans les recettes ; le style en choisit une. Première
lettre : le **a**, dans les cinq modules de recettes.

```json
"variantes": {"a": "un-etage"}
```

| Recettes | Polices | Forme par défaut (inchangée) | Variante ajoutée |
|---|---|---|---|
| `glyphs.py` | base sans, Arpent | `deux-etages` | `un-etage` : l'anneau et le fût du d, arrêté à la hauteur d'x |
| `serif.py` | Faste | `deux-etages` | `un-etage` : la panse du d (plein à gauche), empattement du d au pied, tête nue comme le q |
| `course.py` | Sillage Texte, Sillage Titre | `deux-etages` | `un-etage` : le rond carré pincé du d, fût coupé à plat |
| `encre.py` | Encre | `un-etage` | `deux-etages` : tête et fût d'un seul geste (fin de courbe du c, épaule du n, fût plein), petite panse |
| `roseau.py` | Roseau | `un-etage` | `deux-etages` : tête et hampe d'un geste, cuve du u, barre du e, sortie sur la ligne |

**Ce qui a été ajouté.**

- `variantes.py` : le mécanisme. Chaque module de recettes déclare `VARIANTES = {'a': {nom: description, ...}}` (la
  première entrée est sa forme par défaut) et lit le choix par `var('a')` dans `build_glyphs`. Un nom ou une lettre
  inconnus lèvent `VarianteInconnue`, en français, avec la liste des noms possibles. Le choix dépend du style, jamais
  de la graisse.
- `python3 aide.py variantes <style>.json` : lettres, noms, descriptions, forme choisie. `aide.py reglages` connaît la
  clé `variantes` ; `aide.py recette <style>.json a` montre les deux branches, chacune avec son en-tête.
- `nouveau.py` cite la commande à la création ; `faire.py` vérifie la clé dès l'étape STYLE et affiche les variantes
  choisies dans IDENTITÉ. Une variante est un réglage : pour la mesure « dessin », la base est tracée avec le même
  choix, la lettre ne compte donc pas parmi les lettres redessinées (vérifié sur des copies des bases sans et pinceau :
  0 lettre redessinée avec la variante choisie ; 1 si la police ajoute à ses recettes une variante que la base n'a pas).
- `empreinte.py` : un hash de tous les contours, chasses et crénages d'un style, à tous ses masters, pour PROUVER qu'un
  changement n'a pas déplacé un point. Les sept styles de la forge ont la même empreinte avant et après ce chantier, et
  `check.py` rend la même sortie, ligne « fidélité » comprise. Avec la variante, seuls `a aacute acircumflex adieresis
  agrave` changent.
- `planche_variantes.py` : la planche à montrer (les deux formes, maigre et gras, puis un texte avec à â ä), dessinée
  depuis les recettes.
- Sept styles d'essai, `essai-<police>-un-etage.json` et `essai-<police>-deux-etages.json` : le style de la police avec
  l'autre forme du a. Tous passent `check.py` sans alerte (celui d'Arpent garde les 13 alertes connues d'Arpent, les
  mêmes, aucune sur le a).
- Guides 03 (une ligne) et 04 (section « Variantes de lettres » : choisir, puis ajouter une variante à ses recettes).

**Les pièges rencontrés.**

- **Une variante ne doit toucher qu'à sa lettre.** Dans `glyphs.py`, les noms `xs` et `rx_b` du a servent aussi à
  d'autres recettes (g, s, Œ) : la branche de la variante a ses propres noms (`cxa`, `xsa`), et la preuve se fait par
  l'empreinte, glyphe par glyphe — pas en relisant le code.
- **Police de référence.** Faste et Sillage comparent leurs lettres à une référence dont le a est à deux étages : le a à
  un étage déclenche l'alerte RÉFÉRENCE, à juste titre. Les styles d'essai déclarent l'écart
  (`"reference_ecarts": {"a": "variante …"}`), comme Sillage Texte le fait déjà pour son g. `check.py` n'a pas été
  touché ; il pourrait un jour lire lui-même la clé `variantes`.
- **Calame : trois pleins horizontaux ne tiennent pas dans une hauteur d'x.** Un a à deux étages avec une panse fermée à
  toit plat (comme le 6 et le 9) laisse, en gras, environ 56 unités de contre-forme pour un fût de 86 : une fente. Le a de
  Roseau est donc écrit comme le ferait la plume : la cuve du u, fermée par le délié montant du e (même logique que la
  barre du e : une pente, donc un trait plus fin qu'une horizontale).
- **Calame : un virage serré se replie à partir d'une certaine graisse.** Première cuve, remontée dans la hampe à
  0,34 X : alerte FIDÉLITÉ, 3,2 u à 550. Le bord intérieur du trait se repliait entre deux masters (le moteur pose alors
  un coin net, et le dessin n'est plus linéaire). Remède : la remontée exacte du u (0,50 X) ; écart retombé à 0,2 u.
- **Pinceau : pas de tête en biais sur un fût qui vient d'une courbe.** Le a à deux étages d'Encre n'a pas la tête du
  fût du d : son fût est la fin d'un geste (fin de courbe, épaule, fût), comme l'arche du n. Le flanc de la petite
  panse est allégé à 0,9 pinceau, sinon elle fait tache en gras.
- **Sérif : pas d'empattement de tête sur le a à un étage.** Celui du d (à gauche, en haut de l'ascendante) tomberait
  dans le délié de la panse ; la tête reste nue, comme celle du q.
- **`peek.py` ne montre pas les lettres composées** (« agrave » y est lu comme six lettres). Pour voir où tombent les
  accents sur une variante : `planche_variantes.py`, qui passe par `build.family` (approche, crénage, accents).
- **`aide.py recette`** : dans une branche `if`, le bloc d'une lettre courait jusqu'à la lettre suivante (toute la
  fonction du s). Un bloc s'arrête maintenant quand le retrait diminue.

Ce qui reste à faire : les autres lettres à variantes (g, y, t, G, R, 1, 4, 7…), une par une, avec la même preuve.

## Variantes de lettres : le g à deux étages, le y à queue courbe ou droite (29 novembre 2026)

Le mécanisme des variantes (section précédente) est prolongé à deux lettres, dans les cinq modules de recettes. Chaque
module reçoit la forme qu'il n'avait pas (`encre.py` en dernier, à la main, avec la même preuve).

```json
"variantes": {"g": "deux-etages", "y": "queue-courbe"}
```

| Recettes | Polices | g : défaut (inchangé) → variante ajoutée | y : défaut (inchangé) → variante ajoutée |
|---|---|---|---|
| `glyphs.py` | base sans, Arpent | `simple` → `deux-etages` : œil et boucle fermée (deux anneaux), lien à gauche, oreille à plat sur la hauteur d'x | `queue-droite` → `queue-courbe` : le crochet du j (même rayon, même centre, même angle d'arrêt) |
| `serif.py` | Faste | `simple` → `deux-etages` : œil à deux pleins, oreille en délié à goutte, lien en délié, cuvette ouverte à gauche (le crochet du g simple : plein à droite, délié en bas, même goutte) | `queue-droite` → `queue-courbe` : le crochet du j, tout en délié, même goutte |
| `course.py` | Sillage Texte, Sillage Titre | `simple` → `deux-etages` : œil en rond carré dont le toit devient l'oreille (bras à plat, coupe en biais), lien à gauche, boucle fermée large et plate — la forme de la police de base | `queue-droite` → `queue-courbe` : le crochet à plat du j (même rond carré, même bras, même coupe) |
| `roseau.py` | Roseau | `simple` → `deux-etages` : œil et boucle qui partagent le plein de la taille (trois pleins, comme le 8), oreille à plat ; pas de lien | `queue-courbe` → `queue-droite` : le v, dont le délié file jusqu'aux descendantes |
| `encre.py` | Encre | `simple` → `deux-etages` : œil calé à gauche, boucle large et plate, lien léger en travers de la boucle, oreille qui monte de 6° comme une barre de t | `queue-droite` → `queue-courbe` : la montée légère tourne sous la ligne et file à plat, coupée en biais (la fin du j) |

**Ce qui a été ajouté.**

- Les deux branches de g et de y dans `glyphs.py`, `serif.py`, `course.py`, `roseau.py`, et leurs entrées dans
  `VARIANTES`. Trois petites fonctions de lecture exacte, là où une cote ne se pose pas à l'œil : `glyphs.x_sur_ovale`
  (le point d'un anneau à une hauteur donnée : départ de l'oreille), `glyphs.angle_tangente` (le point d'un ovale où la
  tangente a une pente donnée : départ du crochet du y), `serif.dist_ovale` (le blanc entre une goutte et une panse).
- Sept styles d'essai, `essai-<police>-gy.json` (sans, arpent, faste, sillage-texte, sillage-titre, roseau, encre) : le style de
  la police, avec les deux nouvelles formes et un autre nom de famille.
- `planche_variantes_gy.py` : la planche à montrer pour plusieurs lettres à la fois (les deux g et les deux y en maigre
  et en gras, puis « yoga gypse bagage ÿ » dans les deux jeux de formes).
- Guide 04, section « Variantes de lettres » : les lettres disponibles base par base, et « Les pièges du g à deux étages ».

**Les preuves.**

- `empreinte.py --comparer` sur sans, arpent, faste, sillage-texte, sillage-titre, roseau, encre : IDENTIQUE partout, « Aucun
  point n'a bougé ». Avec les variantes, seuls `g y ydieresis` changent, et seules les paires de crénage qui les
  contiennent.
- `check.py` sur les sept styles d'essai : « OK — aucune alerte » (Arpent : ses 13 alertes connues, les mêmes), à toutes
  les graisses et aux pentes de sans, Arpent et Sillage Titre. Même résultat avec la variante du a en plus, et avec le g
  seul ou le y seul. La graisse maximale de chaque dessin (`--limite`) ne baisse dans aucun style.
- Référence : le g à deux étages de `course.py` a la structure de la police de base — les styles d'essai de Sillage
  RETIRENT l'écart « g simple » que Sillage déclare, et déclarent le y à queue courbe ; celui de Faste déclare son g.

**Les pièges rencontrés** (détail et remèdes dans le guide 04).

- **Quatre traits horizontaux dans la hauteur d'un p.** Le g à deux étages à trait constant ne tient en gras que si ses
  trois blancs (œil, gorge, boucle) sont écrits comme un budget : 250 u en tout au gras de la base sans, pour quatre
  traits de 120. Au calame, où une horizontale vaut 1,5 fût, quatre pleins ne laissent que des fentes : le g de Roseau
  n'en a que trois (œil et boucle partagent la taille). Premier essai, une cuvette ouverte accrochée sous l'œil : elle
  passait les contrôles mais se lisait comme un s à tête fermée ; la boucle fermée se lit comme un g.
- **Le lien est le virage le plus serré de l'alphabet.** Avec la tension des ronds carrés, son bord intérieur se repliait
  en gras : FIDÉLITÉ à 2,1 u (Sillage Texte) et 2,5 u (Sillage Titre) sur une grille fine, sous le seuil de justesse.
  Un lien plus rond que les rondes : 0,2 u.
- **Un trait courbe et un trait droit ne sont pas soudés.** Le y à queue courbe de `course.py`, avec son trait de gauche
  posé bord à bord contre la queue : alerte MORCEAUX (18 cas) entre deux masters penchés. Le trait de gauche finit
  maintenant dans la queue, coupé le long de son axe.
- **La boucle touche le crochet du j** dans un style qui ne crène pas les contacts : nouvelle alerte CONTACT `g j` sur
  Arpent. Remède de dessin : la boucle se resserre en gras, l'oreille garde la largeur du o et tient la lettre suivante.

**Ce que valent les dessins** (avis de l'atelier, graisses extrêmes comprises).

- Faste : le plus abouti. Rien ne peut se boucher (cuvette ouverte, traits horizontaux en délié) ; l'oreille est courte
  en maigre.
- Sillage : fidèle à la police de base. Au plus gras de Sillage Titre l'œil est une fente de 70 u pour un trait de 134,
  comme la panse de son a ; sa FIDÉLITÉ (2,2 u) est au niveau de a et de B (2,3 et 2,4).
- Base sans, Arpent : juste en maigre et en normal ; au plus gras la lettre est la plus noire de l'alphabet (quatre
  traits pleins), ses deux contre-formes font 100 u de haut pour un trait de 120. Un style très gras gardera le g simple.
- Roseau : un g sans lien, plus proche d'un 8 à oreille que d'un g d'imprimerie ; il se lit bien dans un mot, et il
  reste très ouvert en gras. Sa FIDÉLITÉ (2,4 u) est celle des autres courbes serrées de Roseau (j, s, 3).
- Encre : un g d'imprimerie, lisible aux trois graisses ; l'oreille en barre montante est le trait de la police. La
  boucle est aussi large que le o : c'est la lettre la plus large sous la ligne. Le lien, en gras, est court et un peu
  raide. Le y à queue courbe reprend la fin du j ; sa queue passe de 47 u à gauche de la lettre, sous la précédente.
  Devant ce g, le r garde son bras ordinaire (le bras taillé est dessiné pour la panse du d, plus grande que l'œil).

**Ce qui reste à faire.** Les autres lettres à variantes (t, G, R, 1, 4, 7…). `check.py` pourrait lire lui-même la clé `variantes` pour les écarts à la référence.

## Signes des noms et des prix, trait des signes, variantes l I 0 7, Arpent (29 novembre 2026)

**Les 13 alertes d'Arpent.** Arpent avait gardé l'espacement des débuts (approche fixe, pas de crénage des contacts) :
12 alertes CONTACT (accents du i, crochet du j) et une alerte APPROCHE (blanc entre deux fûts qui grandit avec la
graisse). Son style reçoit l'approche optique et les boîtes de contact de la base `sans` (`spacing_mode`, `sb_stem`,
`sb_depth`, `sb_flanc`, `kern_open`, `kern_floor`, `kern_tip`…) : « OK — aucune alerte ». Aucun dessin n'a changé.

**Les signes `& @ % # ×`** sont dans les cinq modules de recettes ; le jeu commun (contrôle JEU) passe de 137 à 142
caractères. Un essai avait buté sur un nom « … & … » : la police ne savait pas l'écrire.

- `signes.py` : la géométrie commune. L'esperluette est UN geste (jambe, boucle du haut, traverse, panse du bas, bras) ;
  les droites doivent être tangentes aux ovales, ce qui ne se pose pas à l'œil. `signes.esperluette(pied, boucle,
  panse, k)` cherche les trois angles sur le tracé des ovales (dichotomie : le même point à toutes les graisses, ronds
  carrés compris). `signes.sur_rayon` pose le bout d'une barre sur l'axe d'un anneau (zéro barré).
- Chaque base écrit les signes avec son outil : trait constant (`glyphs.py`), bras à coupe de vitesse et rond carré
  (`course.py`), pleins et déliés (`serif.py` : la jambe de l'esperluette est le plein, la traverse le délié), pinceau
  (`encre.py`), calame (`roseau.py` : le bec fait le contraste tout seul).
- Le `@` : un a à un étage dont le fût tourne sous la lettre, remonte à droite et l'entoure d'un seul geste.

**Retour d'usage : « les symboles spéciaux n'ont pas la même épaisseur entre eux ».** Premier jet : chaque signe allégé
à part pour tenir en gras (`&` 1,0 trait, `×` 0,88, `%` et `#` 0,80, `@` 0,72). Règle (guide 05, règle 1 ; skill
font-forge-drawing-rules) : **un signe a le trait des lettres** — leurs pleins et leurs déliés dans une police à
contraste, le bec des lettres au calame —, le même pour tous ; en gras, c'est la largeur du signe et ses blancs qui
s'adaptent (le `@` et le `%` s'élargissent avec le trait). Dans les bases à trait constant, `+ = − – — /` passent eux
aussi au trait plein (ils étaient à 0,88 ou 0,92) ; le fût du `+` d'Encre devient un plein. Restent allégés, par
nécessité : le `°` et les chevrons des guillemets (ils se bouchent sinon), les barres du `€`.
Contrôle : **SIGNES** (`check.py`). Le plein d'un glyphe se mesure sur son encre : en chaque point, la plus courte des
quatre cordes (horizontale, verticale, diagonales) ; le plein est le 85e centile. `& @ % #` doivent atteindre 0,8 fût
de capitale (médiane du H : en gras, les carrés où sa barre croise ses fûts gonflent un centile haut). Vérifié : des
signes allégés à 0,72 et 0,80 lèvent l'alerte, les sept styles n'en lèvent aucune. Deux premières mesures (longueurs
traversées par des lignes horizontales) ne valaient rien : elles rataient le `@` allégé et accusaient Roseau à tort.

**Variantes `l`, `I`, `0`, `7`** (guide 04) : `l` à pied et `I` à empattements dans les bases où ils se confondent
(`sans`, `course`, `pinceau`), `0` barré ou pointé et `7` barré dans les cinq. Avec `"usage": "texte"`, les styles
d'essai `essai-<police>-texte.json` passent le contrôle CONFUSION par simple réglage. `empreinte.py` : les sept styles
IDENTIQUES sans la clé `variantes`. Dans `course`, l'ancien réglage `l_tail` devient la variante `l: pied`.
Le zéro barré à trait constant est plus large d'un demi-trait : sa barre a le trait des chiffres.

**Outillage corrigé en route.**

- `peek.py` et `planche_variantes.py` peignaient les contre-formes par-dessus tout : le point d'un zéro pointé
  disparaissait de l'aperçu alors qu'il était dans la police. Ils peignent maintenant du plus grand au plus petit.
- `check.py` : une variante choisie dans le style compte comme écart voulu à la référence (plus besoin de la déclarer).
- Un contrôle ajouté au mauvais endroit a fait planter `check.py` sans que je le voie : je ne lisais que le nombre de
  « ⚠ ». Depuis : lire aussi la DERNIÈRE ligne (« OK — aucune alerte. »).

**Retour d'usage : « la barre verticale du 5 est trop petite, le blanc est trop petit en haut ».** Au plus gras, le 5
de la base `sans` ne gardait que 20 u de blanc entre son drapeau et sa panse, pour un trait de 130 : le cou valait
« 280 − 2 traits », le reste d'une soustraction. Aucun contrôle ne le voyait : la table des ouvertures à mesurer
n'existait que dans `course.py`. Elle est maintenant dans `check.py` (`OUVERTURES`) et vaut pour toutes les bases ;
`serif.py` donne la sienne (au milieu des lettres seulement : près des bords, une goutte est toujours à quelques unités
de son délié). Règle 12 du guide 05 : un blanc entre deux traits d'une même lettre s'écrit, il ne se subit pas.

**Retour d'usage : « les proportions sont les meilleures au plus gras ; je les veux partout ».** Mesuré sur les chiffres
de la base `sans` : la boucle du 6 et du 9 valait 51 % de la hauteur du squelette en maigre et 62 % en gras (elle était
écrite « 1,02 × son rayon »), la panse du 5 64 % et 59 %, la boucle du 2 25 % et 36 %. Règle 19 bis : les proportions
s'écrivent en parts de la hauteur du squelette, les mêmes à toutes les graisses, et se règlent au plus gras. Les
recettes de 5, 6 et 9 sont récrites ainsi (parts du plus gras). Le 2 est le contre-exemple, signalé juste après :
avec la grande boucle du gras, « il tourne trop tôt » — sa diagonale doit rester raide et la courbe finir haut ;
sa boucle prend un quart du squelette à toutes les graisses (diagonale à 56°, règle 19 ter).
Outil : `proportions.py`. Il lit, sur la lettre finie, la place des traits intermédiaires entre l'axe du trait du bas
et l'axe du trait du haut, au plus maigre et au plus gras. Une première version lisait les niveaux du squelette et
accusait toutes les lettres à fût (un fût finit sur un repère, pas sur un axe) : inutilisable. Dérives encore
présentes dans les autres bases, relevées et non corrigées : 6 et 9 de `course` (68 → 62 %), son 5 (59 → 54 %), son a
(61 → 54 %) ; 6, 9 et 5 de `roseau` (4 %) ; le a de `serif` (4 %).

**Ce qui reste à faire.** Les variantes de t, G, R, 4 et 1. Le `÷`, le `§`. Aligner les proportions des chiffres des
autres bases (liste ci-dessus).

## Axe des signes, trait d'union bas de casse, variantes t G R 4 1, amplitude du e (29 novembre 2026)

Retours du commanditaire sur les planches de signes et de variantes, et ce qu'ils ont changé dans la forge.

- **Un seul axe pour les signes des chiffres** (`axe = 0,5 × hauteur des chiffres` dans les cinq modules) : `+ − = ×`,
  `– —` et le trait d'union s'y centrent, comme `#` et `%`. Avant, l'axe valait le milieu des minuscules (sans), 0,46
  capitale (course, empattements) ou 0,36 (pinceau, calame) : un tiret tombait sur la barre basse du `#`.
  Le moins `−` (U+2212) entre dans le jeu commun (143 caractères).
- **`APRES`** (build.py, guide 10) : une variante posée après une lettre. Premier emploi : `hyphen.bdc`, le trait
  d'union au milieu des minuscules quand il suit une minuscule. `aide.py` les liste.
- **Signes de Faste** : `+ − = × – —` et les barres du `#` ont le trait du trait d'union (`th`), plus le délié.
- **`@`** : plus large, retour plus ample, fût du a qui commence plus bas — le blanc se mesure au haut du fût.
- **Encre** : la base du 2 et du Z (z) est à plat sur la ligne ; E, L, 4 gardent leurs barres montantes.
- **e de la base sans** : la fin de la courbe garde 35° à 40° à toutes les graisses (elle allait de 24° à 51°) ; la
  barre descend moins vite pour garder la bouche ouverte. Loi droite : la première version, bornée par `min`, levait
  FIDÉLITÉ.
- **proportions.py** lit aussi l'amplitude des courbes ouvertes (retour de l'encre dans le tiers du bas et du haut,
  mesuré sur les axes des traits). Base course : le toit du a, le haut de la panse du 5, la ronde du 6 et du 9 sont
  écrits en parts du squelette (52 %, 53 %, 60,5 %). La barre du G reste au-dessus du milieu : sa courbe finit à
  mi-hauteur et un fût court monte jusqu'à elle (dérive voulue).
- **Variantes** (clé `"variantes"`, caractères `t R 4 1`) : t droit ; R à jambe courbe (sans, course,
  pinceau, calame) ou à queue (empattements : la jambe droite garde sa naissance, seul le pied change) ; 4 ouvert
  (fermé dans la base course, dont le 4 est ouvert par défaut) ; 1 à pied, ou à bec dans la base à empattements (un
  quart d'ovale creux dessus, fin à la pointe, large au fût). Les formes par défaut n'ont pas bougé (empreinte.py).
  Styles d'essai : `essai-<police>-tgr41.json`. Le G sans barre, essayé puis refusé (« un flop » : la lettre moins un
  morceau, règle 33), a été retiré des cinq bases.
- **e de Roseau** : le bas de la courbe revient jusqu'à 342° (il s'arrêtait à 318°, au délié). Entre 320° et 337°, au
  plus gras, le trait gardait une petite dent : son bord se replie après le délié, et le trait était coupé dans le repli.
- **DENT** : `dents.py` repère ces dents (trois coins dans 9 u, dont un demi-tour) ; `check.py` en fait une alerte. Elle
  a trouvé deux dents que personne n'avait vues, au départ du 2 et du ? de Roseau : corrigées (départ juste après le délié).
- **`planche_construites.py`** : une même ligne dans plusieurs polices construites, substitutions appliquées. C'est
  aussi la planche avant / après du guide 10 (la police livrée, puis la nouvelle) : deux polices du même nom s'y
  distinguent par leur dossier. Le guide citait un `planche_avant_apres.py` qui n'a jamais existé.
- **Skills** : le skill font-forge a un § 6 « Retoucher la forge elle-même » (empreinte avant et après, lire chaque
  recette, un regard par modification, tous les styles, règle + contrôle + test, ce qui n'est pas fait) ; le skill de
  contrôle explique les erreurs « squelette anguleux » et « coupe sur repère ».
- **`tests.py`** : les tests automatisés de la forge (dent, axe des signes, trait d'union après une minuscule, amplitude
  du e, variantes). À relancer après toute modification du moteur, des contrôles ou d'une recette de base (guide 09).

## Un même prompt, trois modèles : cadrer la direction artistique

Un prompt de sept briefs (festival rock années 80, motocross, studio web, magasin bio, hôtel londonien, restaurant de
sushi, la police du projet), confié tel quel à trois modèles avec les skills (`polices/v0.1-alpha/`). Les 21 polices
ont fini LIVRABLE, mais LIVRABLE ne dit pas si la police répond au brief :

- **Un brief vague donne une police générique.** Le plus petit modèle a repris la base qu'il savait modifier pour trois
  briefs sans rapport (motocross, studio web, magasin bio) : trois polices cousines, et un dessin technique pour un
  magasin bio. Les polices réussies partaient d'UNE idée précise, décidée avant de dessiner (le pochoir des numéros de
  paddock, les pistes d'un circuit imprimé, une égyptienne dont les empattements sont des enclumes).
- **Plusieurs DA se cachent dans un mot.** « Londres, à l'époque » : la gravure du XVIIIᵉ, les affiches victoriennes
  ou le métro de 1916. « Rock années 80 » : metal, new wave ou punk. Le choix change tout le dessin ; il se demande.
- **Le skill `generate-font`** fait ce travail avant la forge : il vérifie une description détaillée, donne une fiche
  à compléter ou guide un brainstorming, pose une question par ambiguïté, et écrit une fiche DA par police (base,
  signatures AVEC les lettres touchées, réglages, à éviter). Sans personne pour répondre, le modèle remplit la fiche
  lui-même, DA écartées comprises. Plusieurs polices d'une demande diffèrent par la base ou par deux signatures.
- **`nuancier.py`** esquisse des directions pour LE projet, avec ses mots : une base, des réglages (contraste,
  largeur, hauteur d'x, angle du bec, pente) et des formes de lettres, dessinés depuis les recettes en quelques
  secondes ; chaque direction dit aussi ce qui se dessinera ensuite. Neuf univers (rock, moto, tech, bio, luxe,
  londres, japon, enfance, institution) en proposent 3 ou 4, et une direction se compose sur mesure
  (`nom=base:clé=valeur`). `nuancier.py variantes` dessine les formes au choix de chaque lettre dans la direction
  retenue. Une première version montrait des polices finies d'autres projets : « des styles pas du tout
  correspondants » ; on montre maintenant des pistes pour CE projet.
- **Deux retours de l'auteur sur ces polices** : le pochoir de Crampon avait trop de ponts, trop fins (règle 35 : un
  pont par contre-forme fermée, large) ; Estampe finissait toutes les jambes en bas à droite par une vaguelette (règle
  36 : un geste appuyé se dose, ce n'est pas une forme par défaut). Les deux polices sont retouchées : Crampon n'a plus
  qu'une ouverture par contre-forme, deux fois plus large, désaxée vers 1 h, et un pont au plus par lettre ; les jambes
  d'Estampe se posent à plat, la vague devient une variante.

## Maison Vérel : ce que les propositions ont appris

Le processus complet (trois tours de questions, puis le dessin) mené avec trois modèles pour une parfumerie de luxe
(`polices/v0.3-alpha/maison-verel/`, tout est journalisé). Les retours de la personne sur ce qu'on lui a MONTRÉ :

- **Des questions à cases brident** et ne changent que des détails : on écoute d'abord (questions ouvertes), on
  précise ensuite (une question par décision qui différencie la police), et chaque tour se pose dans une page
  (`questionnaire.py`), pas en texte à recopier.
- **Une option mal dessinée fausse la réponse.** Trois fins de courbe sur quatre avaient leurs deux bords qui se
  croisent, d'où un pincement avant la fin (règle 37). Le coin taillé n'était proposé qu'à pans droits : la version
  aux flancs courbes, c'était à nous de la montrer (règle 38). Les coins d'une esquisse ne partaient pas de leur trait
  (règle 39).
- **Le 1 à bec** de la base serif était un crochet détaché du fût : il tient maintenant au fût par un congé (règle 40).

## Neuf chantiers : de nouvelles bases et des options du moteur (30 novembre et 1er décembre 2026)

Neuf chantiers menés chacun dans sa copie du dépôt, puis fusionnés. Chacun a gardé son journal de fabrication, avec
les essais écartés, les preuves et les limites : `polices/alpha-test/chantiers/<sujet>.md`. Une règle commune : aucune
base existante ne bouge. Après chaque chantier, `empreinte.py --comparer` sur les sept styles d'origine (sans, arpent,
faste, sillage-texte, sillage-titre, encre, roseau) dit IDENTIQUE, et plusieurs polices construites avant et après ont
été comparées glyphe par glyphe avec fontTools. Les polices de démonstration sont dans `polices/alpha-test/`.

### Le module sur une grille : la base `modulaire` (`modulaire.py`, `trame.py`, Trame)

Des lettres dessinées en cases, un module (carré, rond ou carré aux coins arrondis : `"module"`) par case pleine. La
graisse est la taille du module dans sa cellule : des modules séparés en 300, des traits pleins en 700. La grille de
Trame : 5 rangs de hauteur d'x (trois horizontales et deux blancs), 7 de capitales (la barre du H au milieu exact),
8 d'ascendantes (l ≠ I), 2 de descendantes ; cellule de 90 u.
- **Une recette est un dessin en cases** ; le moteur pose un module centré dans chaque case pleine, un contour à lui,
  sans soudure. Toutes les cotes sont linéaires dans la taille du module : FIDÉLITÉ vaut 0,0 u. Un coin LIBRE garde son
  arrondi, un coin de JONCTION se ferme au plus gras (les modules se soudent, l'escalier tient).
- **L'approche et le crénage se comptent en cases** : une demi-case de chaque côté, une chasse qui ne change pas avec
  la graisse, une case vide entre deux lettres (crochets `approche` et `crenage` dans `build.py`).
- **Les contrôles qui supposent un trait sont refaits sur la grille** (`modulaire.REMPLACES`, crochet `controles` dans
  `check.py`) : FORME, MORCEAUX, CONTRE-FORME et REPÈRE ; ÉPAISSEUR, FÛT et FAUX POINT sont remplacés par GRILLE (un
  module, le même partout, un par case : la charte d'une police modulaire). Aucun seuil n'a changé pour les autres bases.
- **Ce qui ne marche pas** : la pente (un module penché n'est plus sur la grille) ; un autre nombre de rangs (les
  dessins ne s'étirent pas) ; entre la graisse où le module atteint la cellule et le plus gras, des traits « rayés ».

### La chasse fixe, une option du moteur (`opt_chasse_fixe.py`, Réglette)

`"chasse_fixe": true` sur `sans`, `course` ou `course-titre` : une police de code où chaque caractère occupe une
cellule de `"cellule"` unités (600 par défaut).
- **Resserrer sur le squelette, pas sur l'image** : une lettre trop large est resserrée AVANT la plume, comme la pente ;
  les traits gardent leur épaisseur, seuls les blancs cèdent. Une homothétie de l'image finie amincirait les fûts :
  c'est le défaut des faux monospaces.
- **Une loi douce, exacte à chaque master et linéaire entre deux** : une loi recalculée à chaque graisse faisait des
  coudes (FIDÉLITÉ à 7 u sur W penché) ; une seule droite du maigre au gras resserrait trop le milieu.
- **Ce que font les polices de code de référence, mesuré** (JetBrains Mono, DejaVu Sans Mono) : les lettres larges
  s'allègent en gras (m 0,80 à 0,88 du fût), les étroites se remplissent (i à barre, l à queue, 1 à pied), A % # sont
  redessinés, le zéro est pointé ; les signes du code `| [ ] { } < > \ _ ~ ^ * $` s'ajoutent.
- **Deux pièges des recettes `course`** (une largeur de plat ou une longueur de bras calculée dans un espace et posée
  dans l'autre) sont rattrapés dans le module, sans toucher aux recettes.
- Contrôle CHASSE ; SIGNES y demande 0,70 du fût de H au lieu de 0,80 (règle 1). Pas encore : `serif`, `pinceau`,
  `calame`, les ligatures de code, le deux-points relevé entre chiffres.

### Trois charpentes sur la même plume : le squelette (`squelettes.py`, Lisière, Socle)

« Une linéale » n'est pas une direction : géométrique, humaniste et grotesque sont trois charpentes différentes sur
le même outil. La base `sans` les a toutes les trois : `"squelette": "geometrique"` (glyphs.py, le défaut),
`"humaniste"` (sans_humaniste.py) et `"grotesque"` (sans_grotesque.py). Ce qui a été appris en les dessinant :
- **La charpente tient dans peu de décisions** : la largeur des rondes, l'angle où s'arrêtent les courbes ouvertes,
  la coupe de leurs bouts, l'angle où l'arche quitte le fût, les formes de a, g, G, R, et les largeurs des
  capitales. Les diagonales, les signes et les accents ne bougent pas.
- **Une coupe sur un axe se calcule** (`coupe`) : le moteur ne coupe qu'un segment droit ; le trait se prolonge donc
  tout droit au-delà de la courbe, juste assez pour que la coupe le traverse (un coin au bout de la courbe, l'autre
  sur le prolongement). Sur un trait presque couché, une coupe horizontale fait une corne : la parenthèse grotesque a
  des bouts plus redressés, et le tour de @, qui finit presque à plat, est coupé à la verticale comme f et j.
- **Une ouverture fermée se paie en gras** : la bouche du e grotesque tombait à 23 u au plus gras de sans.json ; elle
  reste ouverte parce que la barre ne descend pas (elle monte même un peu) et que le bas s'arrête un peu plus tôt en
  gras (30° → 34°).
- **Le coin de l'œil du e** : quand le flanc droit penche au-dessus de la barre, l'œil finit en lame dans son coin, et
  la mesure des ouvertures (colonne à 88 % de la largeur) la voit à une graisse précise (2 u au 250 de Socle). Le e
  grotesque monte donc tout droit le long de la barre, puis tourne par un quart d'ovale plus court : un angle droit,
  comme dans les néo-grotesques.
- **Le m d'une arche en biais** part de l'axe de la première arche, sur son épaule, à la même hauteur que la première
  quitte le fût (la construction de Calque) ; un m à trois fûts reste à essayer.
- **Une copie ne change pas de charpente en silence** : la clé sur une copie de glyphs.py lève une erreur ; on
  démarre sur la base du squelette (`nouveau.py sans-humaniste`).

### Le trait incisé : `profil.py` et la base `incise` (Linteau)

Une loi de largeur LE LONG du trait, à la place d'une largeur par direction (plume à contraste) ou d'une largeur
constante (plume ronde) : le trait droit est plus fin au milieu et s'évase vers ses bouts libres, coupés net en léger
creux ; un bout tenu garde la taille ; les courbes gardent le trait et s'évasent à leurs bouts. Une clé, `evase` (0 à
1) ; à 0, la plume ronde revient. L'outil est séparé des recettes : `outiller(glyphs.Glyph)` le donne à toute base qui
a l'interface de la base sans. Appris en route : (1) une loi lisse au raccord (3x² − 2x³) donne un bord en S, que le
contrôle POINTE lit comme un repli — vers un bout, la loi est une trompe, sans inflexion ; (2) au-delà du bout d'un
trait coupé en biais, la loi continue en ligne droite ; (3) un trait qui naît au bord nominal d'un fût creusé en sort
(BOUT CACHÉ sur l'arche du n) : il naît de la taille (règle 43) ; (4) sur le bord intérieur d'un crochet serré, passer
de la taille au trait en 28° fait un coude : la naissance prend le double ; (5) l'évasement plein vers l'intérieur
d'une courbe fait une lèvre au bout des crochets : `evase_dedans`. La charpente reste celle de la base sans ; des
capitales romaines sont un autre chantier.

### Les bouts ronds et les empattements égyptiens, options du moteur (`opt_terminaisons.py`, Galet, Madrier)

Deux traitements refaits jusqu'ici à la main, police par police (la pointe ronde de Calque, les dalles d'Enclume),
deviennent deux clés, sur les bases à plume ronde : `"bouts": "ronds"` et `"empattements": "egyptiens"`.
- **Rien n'est réécrit dans les recettes** : chaque glyphe reçoit des gestes qui tracent exactement comme la base et
  notent ce qu'ils font (squelette, coupe de chaque bout, bouts cachés, coins d'ancrage) ; après la recette, chaque
  bout est décidé une fois par style, sur le master le plus gras, et la décision vaut pour tous les masters.
- **Un bout rond garde l'étendue de la base** : premier essai, un demi-cercle ajouté au bout ; la bouche du e et
  l'ouverture du 2 se fermaient en gras. Le demi-cercle prend la place du bout coupé (règle 44).
- **Le coin du stylo** : un bout coupé dont l'axe passe par le centre d'un bout devenu rond y est prolongé ; sans cela,
  la panse du B et la barre du E dépassaient du demi-cercle du fût (70 alertes BOUT CACHÉ sur B et D).
- **Un empattement se pose là où il y a la place** : sur un bout libre posé sur un repère, des deux côtés au pied, une
  attaque à gauche en tête du bas de casse, jamais sur une pointe, plus court vers une contre-forme, plus court en gras
  (règle 45). Ils sont notés comme ornements : `analyse.py` compare la structure sans eux.
- **Trois mesures de `check.py`** apprennent à ignorer ce que l'option ajoute : la jambe du M se mesure au-dessus des
  empattements, les ouvertures sur la lettre sans ses empattements (`corps_x`), l'équilibre d'une ronde sans le bout
  rond de son bras. Sans option, rien ne change.
- Limites : pas de becs aux bras de E F L T Z ; course-titre avec empattements lève APPROCHE au plus gras (son approche
  est à reprendre).

### Un sérif de texte : la base `serif-texte` (`garalde.py`, Lutrin)

Une garalde, pour lire longtemps. L'outil est la plume biaise : le dehors des rondes est un ovale droit, la
contre-forme un ovale de même tension penché de l'angle de la plume (`biais`, 11°), cherché par Newton pour que le trait
vaille exactement le plein et le délié ; les traits droits ont la graisse de leur rôle ; chaque empattement est raccordé
par un congé creux ; la tête des fûts du bas de casse est coupée en biais ; les chiffres elzéviriens viennent à la
demande (`onum`). Pourquoi pas le calame : tenu à 20–30°, le bec plat donne aux barres 0,39 à 0,64 du fût et aux
montées 0,75 à 0,82 — l'humanistique ; la garalde a rationalisé le contraste et n'a gardé de la plume que l'axe des
rondes et l'attaque en biais. Ce qui a été appris en route :
- une largeur réglée selon la direction du trait, décalée du bord, gondole au plus gras (le bord intérieur se replie
  là où la largeur change vite) ; deux ovales, l'un penché, ne gondolent jamais ;
- une contre-forme penchée de 11° dans une ronde étroite (le 0) ou plate (la boucle du g) n'a pas de solution : la
  pente se réduit avec le rapport des rayons ;
- une ronde qui part d'un fût s'y APPUIE : son dedans touche le bord du fût 5 u en deçà ; sinon ses bouts cachés
  sortent du fût (BOUT CACHÉ) ou la panse a un « talon » dans la contre-forme ;
- une police de texte se compare à des références sur le même paragraphe et au même corps (`blancs.py`, et un
  paragraphe à 13, 16, 20 px) : la première version composait 13 % plus large que Caladea ;
- le bas des chiffres elzéviriens descendants n'est sur aucun repère : les recettes le déclarent (`C.reperes`), et
  REPÈRE le lit.
La hauteur des signes a été choisie sans personne pour répondre (skill font-forge-signs : axe des signes à 0,44 de la
capitale, tirets à 0,53 x) ; elle se repose pour chaque police tirée de la base.

### La lettre brisée : une base retirée du moteur

Un des neuf chantiers avait fait de la lettre brisée une base, `gothique` : une textura modernisée, au bec du calame
aux coins vifs, avec sa police de démonstration. Elle est retirée pour l'instant (1er décembre 2026, à la demande de
l'auteur : trop spécifique, trop compliquée à répliquer) : son code reste dans l'historique Git (commit `31e01d5`), son
journal (les essais écartés, les preuves) dans `polices/alpha-test/chantiers/gothique.md`. `check.py` garde la mesure
d'un anneau fait de côtés droits, au milieu de ses côtés (`points_de_mesure`) ; une lettre brisée se dessine dans les
recettes.

### Le pochoir : une option retirée du moteur

Un des neuf chantiers avait fait du pochoir une option du moteur, qui coupait des ponts dans les traits de n'importe
quelle base à traits. Elle est retirée pour l'instant (1er décembre 2026, à la demande de l'auteur) : son code reste
dans l'historique Git (commit `1a3a39d`), son journal dans `polices/alpha-test/chantiers/pochoir.md`. Les retours de
la personne sur ce chantier restent des règles de dessin (règle 46 : une règle unique place les ponts ; règle 35 : le
pochoir minimal) ; un pochoir, minimal ou classique, se dessine dans les recettes.

### L'écriture attachée : la base `attachee` (`attachee.py`, Liseron)

Une écriture dont les minuscules se lient dans le mot. Une première version (Sarment, commit `6a907f7`) partait de la
liaison : une écriture scolaire où chaque minuscule entrait et sortait sur une droite commune. La personne a demandé
l'inverse : « le truc de la police liée utilise une font courbé normale et après trouve des racordement avec toutes les
possibiilitées avec des petites adaptation de lettre si nécessaire mais valide avant déjà les lettre détachées ». D'où
deux temps.
- **D'abord l'italique aux lettres détachées, validée** (« go pour l'écriture attachée »). Une italique monoligne à la
  plume ronde : trait constant, bouts en demi-disque — le seul outil où deux traits qui se recouvrent ne laissent
  aucune couture, une liaison se pose n'importe où. Penchée de 12° par dessin (`inclinaison`, appliquée au squelette ;
  l'espacement et les ouvertures se mesurent le long de la pente) ; a et g à un étage, f à jambage, arches nées haut
  dans le fût, u et y en arche retournée ; une seule sortie, un crochet court, la même partout.
- **Ensuite les liaisons, sans redessiner la lettre.** Chaque minuscule (accents, œ, æ, ı compris) a quatorze formes :
  seule, début, fin et milieu de mot, selon la famille de la sortie d'avant. calt les pose selon les DEUX voisines, par
  une nouvelle déclaration des recettes, `LIAISONS` (« classe derrière, glyphe, classe devant → forme », en tête de
  calt) : 657 règles, 809 glyphes. Seule, ou dans un logiciel sans calt, la lettre est l'italique validée.
- **Une jonction invisible** : six familles de sortie, chacune à sa hauteur — le crochet d'un fût et le bas d'une
  ronde (en bas), l'épaule d'une ronde (o b p : le fond de l'arrondi, `creux_rond`), le bout d'un bras (r v w : le
  creux, `creux`), la barre du f (à sa hauteur) ; chacune finit sur une jonction posée sur la frontière, où les deux
  traits sont droits et se recouvrent. D'une ronde à l'autre, la liaison quitte la panse à son épaule (`epaule`, 45°),
  descend en arrondi et entre dans la suivante à son épaule : elle reste dehors, et les rondes se rapprochent.
- **Rester hors des formes, ne rien rogner** (règles 48 et 49) : jamais un raccord droit dans le flanc d'une ronde ;
  après un fût, une petite boucle OUVERTE entre par son extrême gauche (fermée, son œil se boucherait en gras) ; d'une
  ronde à l'autre, de l'épaule à l'épaule. Le r garde tout son bras : c'est l'entrée de la suivante qui s'adapte (après
  le r, le i remonte en pointe). La barre du f file droit sur le haut d'un fût (« fi », « fu »)
  ou dans une barre (« ft »). Le e est une boucle d'écriture : sa languette part d'un croisement bas, presque à plat ; d'en bas, la liaison arrive au croisement dans sa direction et la prolonge, une seule ligne ; la sortie d'une ronde par
  le bas (c e œ æ s) prolonge son arrondi, large et bas (`sortie_ronde`, 30°), et un fût se rejoint de côté, en bas
  (« er », « en ») : rien ne monte près de la languette.
- **Un seul s, le s cursif ouvert des écritures scolaires**, seul ou lié (« J'ai pas envie d'avoir deux styles de S
  dans la même police ») : la liaison monte en courbe jusqu'à une pointe, le ventre descend à droite, tourne sous la
  pointe et remonte à gauche en crochet court. D'en haut, la liaison va droit à sa pointe, et le s redescend. Étudié sur Belle Allure (Jean Boyault) — rendue et observée, aucun contour repris : sa
  licence permet l'usage, pas la modification.
- **Des liaisons longues et douces** : les sorties basses finissent à 35° (`sortie`), l'air entre deux lettres liées
  est plus large (`blanc_lie` 1,0) ; la boucle de g j y remonte en une diagonale droite, tangente à son demi-tour ;
  dans « ie », la liaison file droit dans la languette du e, qui la prolonge. `FORME_ATTENDUE` (une déclaration des recettes, lue par
  `check.py`) permet à une base d'attendre une autre forme d'une lettre.
- **Une ligne continue, sans vaguelette** (règle 51) : « il faudrait que ce soit vraiment lissé, arrondi […]
  l'appliquer partout ». Une courbe tourne d'un seul sens : les poignées d'une courbe vont vers le sommet où se croisent
  ses deux tangentes (`Chemin.vers` ; pour un arc symétrique, c'est la courbe d'avant) — des poignées égales sur une
  courbe dissymétrique la faisaient d'abord tourner à l'envers (142 glyphes touchés, 0 après). Où la courbe devait
  onduler, le point ou la direction visés ont changé : la languette du e prend la direction de la liaison, le bras du
  r descend une seule fois (sa propre jonction : son bras continue tout droit ; la liaison arrive presque à plat
  dans le flanc de la lettre suivante, sous son sommet — au sommet, « rn » se lisait « m » ; devant un s, des formes à part le font
  sortir à plat et filer à la pointe du s), l'entrée d'après c e s dans une ronde vise le point le plus haut qu'un
  seul arc atteint, celle du v et du w vise leur bras sur sa ligne de pente. Le x devient deux arrondis dos à dos (« ɔc ») ; le
  z garde ses angles mais son attaque devient un crochet qui file dans une barre du haut plus longue ; le q se lie par
  le haut (famille du r). `vagues.py` le contrôle, et un test. Passé sur les dix-huit polices de démonstration :
  seize sans vaguelette ; le 2 d'Encre (sa diagonale, d'une seule courbe) et le lien du g de Lutrin (son départ
  d'après sa corde) corrigés. Un trait fait seulement de droites n'est pas lu (une ligne brisée voulue, le
  squelette de construction de la plume biaise).
- **Toutes les paires, une à une** : `liaisons.rythme` sur les 676 paires de minuscules, à 400. Ce qui s'écartait de
  « nn » avait une cause par lettre : avant le z, une attaque haute et loin à gauche (plus basse, presque droite ;
  le coin du bas reculé pour que la liaison passe) ; avant le x, une entrée haute (au plus à gauche du premier
  arrondi) ; après le c, une sortie trop longue (plus courte, le bas gardé sur son repère) ; après le r, une
  jonction trop basse dans le fût suivant. Une précaution d'après c e s (ne pas barrer l'œil du e) ne vaut plus pour
  le z et le x : le e sort par le bas.
- **L'espacement de l'écriture liée** (règle 47) : « le E et le R, ils sont collés presque. Et le I et le E, ils sont
  trop espacés. » La longueur de chaque liaison fixe l'espacement : le même blanc de flanc à flanc entre deux lettres
  (`blanc_lie`, 0,85 fois le blanc intérieur du n), tenu par la place de chaque jonction ; l'approche optique des
  lettres détachées ne sert plus entre deux lettres liées. `liaisons.py --rythme` le mesure : à 400, « nn » 164 u,
  « minimum » 160 à 164, er · ie · ri 183 · 163 · 204 (le bras du r, voulu).
- **Un max adouci.** La place d'une lettre liée est le plus grand de deux termes qui dépendent de la graisse : le blanc
  voulu (il baisse) et la place qu'il faut à l'entrée pour monter (elle monte). Un `max` franc faisait un coude entre
  deux masters, que l'interpolation ne suit pas (« e.eb » à 450 : 3,2 u, FIDÉLITÉ) ; `max_doux` l'arrondit.
- **Vérifier sur la police construite** : `liaisons.py` (appelé par `joints.py`) met chaque paire en forme avec
  HarfBuzz, calt compris, et lit l'encre à la jonction : ni trou ni marche, 2500 paires sur 2500 à 300, 400 et 700. Il
  essaie tous les points de jonction de la police où les deux lettres ont de l'encre (un bras gardé entier peut passer
  au-dessus de la lettre suivante à l'un d'eux) et retient le premier où la paire se lie. `check.py` : CONTACT et SERRÉ
  ne comptent pas deux minuscules liées (`LIEES`) ; tout le reste mesure la lettre seule.
Aucune autre base ne bouge : `empreinte.py --comparer`, code d'avant la fusion contre code d'après, dit IDENTIQUE sur les
dix-huit autres styles de la forge (les sept d'origine, les bases et les options). Reste ouvert : le « ss » cursif, la paire la plus serrée ; des
capitales cursives (les capitales sont des romaines à la même plume, elles ne se lient pas). Un interlettrage coupe les
liaisons. Une base de titrage, 300 à 700.

### En fusionnant

- **« cellule » avait deux sens** (le pas de la grille de la base modulaire, la largeur d'un caractère en chasse
  fixe) : la validation de faire.py refusait Trame. Elle ne le refuse plus dans la base modulaire (test).
- **La clé `stress` de la base serif n'est pas un angle** : c'est l'exposant de la loi de largeur des épines
  (`pen.width_law`). `aide.py` la décrivait comme l'inclinaison de l'axe des rondes, et `nuancier.py` la réglait à 12
  pour des directions « axe incliné » (garalde, géorgien), à 6 pour le sérif d'édition, à 0 pour la didone. Ces trois
  directions partent maintenant de la base serif-texte, qui a un vrai axe oblique (`biais`) ; la didone garde la base
  serif avec un passage abrupt (`stress` 3). Test.
- **Deux styles d'essai de Faste levaient RÉFÉRENCE sur « = »** : faste.json déclare cet écart depuis que les signes
  sont centrés sur l'axe des chiffres (règle 27), ses copies plus anciennes ne l'avaient pas. L'écart est ajouté, le
  contrôle n'a pas bougé (test : sans l'écart, il voit encore le =).
- **faire.py annonçait `out_lisière/`** au lieu de `out_lisiere/` : la variable du dossier était réutilisée pour le nom
  de famille. Le dossier se calcule une fois, depuis le nom du fichier de style (test).

## Retours du 1er décembre 2026 : coins, alignements, signes, accents, rythme

Relus sur toutes les polices de démonstration ; ce qui valait pour toutes est passé dans le moteur.

- **Un coin, pas un débord** (règle 53). `Glyph.coin(diagonale, coin)` rend la coupe d'une barre le long du bord de la
  diagonale ; pour un trait creusé (profil.py), il suit son vrai bord (les rails du tracé). Z, z, 7 des bases sans,
  grotesque, humaniste et incise ; le calame (Roseau) part du bout des barres. Encre et Madrier gardent leur débord.
- **Les plats s'alignent** (règle 54). Base course : `topb/botb` et `toq/boq`, sans dépassement, pour les lettres à
  bras plats ; la taille du 3 et la barre du G sur la barre du E ailleurs.
- **Les accents ne débordent pas** (règle 55). `build.assemble` élargit une lettre accentuée dont l'accent sort de la
  chasse (pas en chasse fixe, ni en écriture attachée, ni sur la grille) ; `build.degager_accents` ouvre toute paire où
  un accent s'approche à moins de `"accent_blanc"` (0,5) fût de la voisine. Les lettres finies portent `n_base` : leurs
  premiers contours sont ceux de la lettre, les suivants ceux de l'accent.
- **Le trait des signes** (règle 52). SIGNES mesure les tirets, + = − /, guillemets, degré et accents (plein ≥
  `"signes_trait"` × fût, 0,6 par défaut ; Encre 0,55 et Roseau 0,45 : leur plume fait ces traits plus
  légers ; Faste et Lutrin 0,5 : un accent en coin mesure moins que son plein). La mesure est celle des signes & @ % # : le plein, 85e centile des cordes d'encre.
- **Le rythme des côtés** (règle 58). `build.rythme_des_cotes` : après l'approche optique, chaque côté est mesuré face
  au fût de référence comme le fait `rythme.py` (blanc moyen dans la bande, plafonné à 1,5 fois n n) et ramené de 70 %
  de son écart quand il sort de [0,86 ; 1,12] (`"sb_rythme"`). Le reste (T, L, 1) est l'affaire du crénage.

## Glycine : une écriture semi-liée, d'après les tendances de quatre scripts (1er décembre 2026)

À la place de la gothique, l'auteur a demandé une écriture **semi-liée**, en analysant « vraiment » les courbes de Telma,
Pencerio, Rosaline et Dancing Script pour en reprendre les tendances, pas les contours.

- **`courbes.py`** lit un script par son tracé : la forme réelle (pathops), l'axe du trait (amincissement de Zhang-Suen),
  l'épaisseur en chaque point de l'axe (distance au bord), la direction locale. Il en tire la pente, la plume (largeur
  par direction), le contraste, la panse du o, l'arche du n, les boucles, et, avec HarfBuzz, quelles paires se touchent.
  Le relevé et ce qu'on en a gardé : `polices/alpha-test/chantiers/semi-liee.md`.
- **`"liaison": "semi"`** (base attachée) : `attachee.LIAISONS(P)` ne donne plus de forme qui sort aux lettres libres
  (`"libres"`, par défaut g j p q y k x z r s) ; elles reçoivent la précédente, la suivante recommence à neuf. Les classes
  de calt vides (la famille du r) sont retirées (fontmake les refuse).
- **`"pression"`** (base attachée) : `largeur_plume` donne la largeur d'un trait selon sa direction, délié + (plein −
  délié) × cos(écart à la pente)^p ; `Plume.trait` coupe chaque courbe en trois puis pose une largeur par nœud
  (`Sk.ws`) ; l'anneau du o suit la même loi (`Sk.arc(wf=…)`). Le haut et le bas des rondes posent le bord de leur délié
  sur les repères (`C.hw`), les bouts des traits droits et les pointes du v et du w celui de leur propre largeur. Les
  signes et les accents gardent le plein trait. Le contrôle d'anneau a sa branche (CONTRASTE : plein à 10 % du fût,
  délié au plus fin).
- **`"pression_sens"`** : la plume POINTUE n'appuie qu'en descendant — `largeur_plume(…, sens=True)` compare la direction
  au sens « descendre la pente » ; le trait qui remonte reste en délié (le o a son plein à gauche, son délié à droite).
  Les traits droits (`ligne`) en sont exemptés (`sans_sens`) : une diagonale se trace dans les deux sens.
- **`"boucles"`** : `hampe()` monte en délié à droite du fût, tourne en haut, redescend en plein (b h k l ; hauteur
  `"boucle"`, 0,34 x). `check.formes_du_style(P)` ajoute la contre-forme de la boucle à ce que FORME attend.
- **Glycine** (`glycine.json`) : pente 17°, `pression` 0,75, plume pointue, hampes bouclées, `ronde` 0,68, `branche` 0,25,
  `sortie` 45°, traits de 66 à 120 sur neuf masters (d'abord 44 à 100 : voir la section suivante)
  (la largeur dépend de la direction, qui bouge un peu avec la graisse : plus de masters, une interpolation fidèle).
  Remesurée par `courbes.py` : 62 % de paires liées (Telma : 60 %), pente et contraste dans ceux des scripts relevés.

## Glycine : les épaisseurs et les transitions (2 décembre 2026)

Deux retours de l'auteur : « les jointures sont bonnes mais les largeurs de traits pas du tout », puis « à la place
d'avoir un trait gras, puis à un moment ça s'adoucit un peu, on a un saut […] beaucoup d'arrondis qui on aurait dit
essayer de faire des imperfections un peu humaines » (règles 65 et 66).

- **Mesurer d'abord** : Glycine et les scripts relevés à même hauteur d'x (`courbes.py`). Le plein de Glycine 400 était
  celui d'un Light (0,14 x contre 0,20–0,22), et sa loi en cos⁴ laissait les rondes presque monolignes.
- **`"pression_seuil"`** : la loi devient un cosinus écrêté et adouci (smoothstep) : un délié plat autour de
  l'horizontale (les rondes restent sur leurs repères), le plein dans la pente, pas de coude entre les deux.
- **`"pression_douceur"`** : la largeur se lisse LE LONG DU TRAIT (moyenne gaussienne sur la longueur d'arc, σ = 0,07 x, puis 0,11 x : voir plus bas ;
  un anneau se lisse en boucle). Aux extrêmes qui posent la lettre sur un repère, elle garde sa valeur brute (des
  ancres) et le lissage s'efface autour d'eux sur une longueur de trait, pas sur un angle (sinon, une marche dans un
  virage serré). Une courbe serrée ne prend pas plus de 1,6 fois son rayon : au-delà, son bord se replie (une dent).
- **`"pression_noeuds"`** : six nœuds par courbe au milieu d'un trait, trois à ses bouts, quatre sur une droite ;
  toujours le même nombre, quelle que soit la graisse : les masters restent compatibles.
- **L'encre posée** (`attachee.poser`, `_encre_haut`) : là où le trait pose la lettre sur un repère (haut des boucles,
  bas des jambages, sommet du s, haut du e et du f, anneaux, €), on mesure l'encre du trait entier, lissé, et on
  corrige, deux fois.
- **Le bruit retiré** : la boule au départ du s, l'effilage des bouts (une bouteille), la bosse ronde de la sortie
  d'épaule (o b p liés : la sortie naît en délié et s'épaissit, `depart_delie`).
- **Graisses** 66 à 120 (le 400 à 88 ; à 122, l'œil du e se fermait), signes et accents à 0,7 plein (`"signes_plein"`).
- **check.py** : SAUT (la largeur gagne au plus 2 u par unité de longueur de trait, `"saut_max"`), CONTRASTE a sa
  branche plume pointue, ÉQUILIBRE mesure au milieu du trait (le plein d'une plume pointue n'est pas aux bords).

### Deuxième retour : des bords lisses, des jonctions en délié

« Le 9 passe d'un très fin vers un gros sans transition », « les courbes ne sont pas toutes lisses ».

- **`pen._stroke_lisse`** (squelette marqué `sk.lisse`, posé par la plume lissée) : la largeur devient une fonction
  continue le long du trait (Hermite, pentes monotones de Fritsch-Carlson : jamais de bosse au-dessus de ses nœuds) ;
  chaque bord est calculé point par point (le squelette décalé de la demi-largeur), puis ajusté par UNE cubique par
  segment (moindres carrés, tangentes prises sur le bord de part et d'autre du nœud, poignées bornées par leur corde).
  Avant, un segment droit avait un bord droit — une facette à chaque nœud où la largeur change — et une pente de
  largeur mise à zéro au moindre plat faisait des paliers. Même nombre de segments à toutes les graisses.
- **La pression lissée sur le trait entier** : la largeur de la direction est prise tous les 4 u, lissée, puis relevée
  aux nœuds (sur des nœuds espacés de 80 u, un lissage de 30 u ne lissait rien) ; nœuds à longueurs égales
  (`"pression_noeuds_bouts"` aux bouts d'un trait) ; `"pression_douceur"` 0,11 x.
- **Les bords suivent le trait** (`attachee._bords_sans_contre_virage`) : là où un bord tournerait à l'envers de son
  trait, la largeur s'y adoucit ; un virage serré borne le trait à 1,2 fois son rayon ; aucun nœud ne dépasse l'encre
  de l'extrême qui pose le trait sur son repère (`_sous_les_ancres`, haut ou bas lu sur le trait).
- **Panses fermées à deux ovales** (`Plume.rond`, plume lissée) : la contre-forme est un ovale plus étroit du côté du
  plein ; les largeurs, prises à l'horizontale, sont divisées par le cosinus de la pente.
- **Jonctions en délié** : `droit(g, p0, p1, sens, depart, fin)` (un trait droit qui naît ou finit en délié, rampe
  « de coin » : rapide puis posée), `depart_delie` / `fin_delie` / `rampe` / `coin` sur un Chemin. La queue du 9 sort
  du délié de sa panse, le 6 s'écrit en descendant, les fûts du 1 4 7 et des capitales B D E F L P R T Œ partent fins
  de leur barre, le milieu du 3 et le coin du 5 se rejoignent en délié, la pointe du s et les diagonales du z et du Z
  naissent fines. Les polices sans plume lissée (Liseron) ne changent pas.
- `tests.py` : `test_plume_bords_lisses_et_jonctions_en_delie`.

### Troisième retour : pleins fluides, liaisons courbes, pieds allégés

« Au max, la transition entre une ligne grosse et fine n'est pas fluide […] ça bave », « plus on grossit, plus les
courbes sont droites, surtout sur les liaisons », et un dessin de l'auteur sur le i.

- **Liaisons courbes** (`C.dlz`, plume lissée) : de part et d'autre de la jonction basse, la sortie et l'entrée sont des
  arcs qui tournent de 10° (elles étaient droites sur 16 + 0,5 trait chacune) ; même point et même direction au
  raccord ; le bout du crochet est posé où son dernier arc tourne régulièrement (`C.yE`). L'entrée dans un fût (`cote`)
  arrive parallèle au fût, contre son bord gauche, bout coupé : elle s'y fond.
- **Pente bornée** (`"pression_pente"`, 0,9 u par unité de longueur) : l'enveloppe par-dessous, lissée ; le lissage de
  la pression compte une droite triple et regarde moins loin devant (la largeur change en tournant) ; la borne de
  virage est prise au nœud ; `_bords_sans_contre_virage` n'est plus appelé avec la pente bornée.
- **Pied d'un fût** (`crochet` → `ch.pied`, `attachee._pied_interieur`) : le bord intérieur suit une rampe douce du
  plein (0,42 x) au délié (bas du crochet), le bord extérieur reste plein jusqu'au virage. `pen._stroke_lisse` prend
  des largeurs par côté (`sk.ws_g`, `sk.ws_d`).
- **Capitales** (plume lissée) : `L_` trace un trait droit avec son sens ; A V W M N naissent ou finissent en délié aux
  pointes ; les panses du B ne se superposent plus exactement (une fente).

### Quatrième retour : capitales droites, crochets progressifs, bords ajustés par kurbo

« Si c'est pas nécessaire, pourquoi le faire ? […] on fait ça progressif vers la fin […] c'est pas binaire, une
écriture liée », et : « cherche des outils pour gérer une courbe large puis fine ».

- **Capitales en barres droites** (`capitales`, plume lissée) : une capitale qui ne se lie à rien est faite de barres
  coupées à plat (`P_` : I H K R F P T A M N X Z… ; `L_` pour un délié qui monte) ; la jambe du K et du R est une
  droite (0,9 plein), la barre du T un demi-plein ; le bras plein et le fût du Y sont UN polygone joint en onglet (deux
  coupes l'une le long de l'autre laissaient un cran). Les formes liées (A.s H.s K.s R.s…) gardent leur crochet
  (`fut_(…, pied=True)`, `pied_libre`).
- **Crochet progressif** (`attachee._pied_interieur`) : le bord intérieur rentre du plein (0,42 x) à une largeur TENUE
  au bas du crochet (jusqu'à 0,4 du plein au-dessus du délié), puis s'affine sur la remontée jusqu'au délié, au bout
  du crochet (deux rampes en S, tangentes à leurs bouts ; bornées par 1,6 rayon de courbure). Sur la remontée, la
  largeur baisse au rythme où le trait monte, et la largeur tenue est bornée par la hauteur de la remontée (1,2 fois) :
  le bord intérieur ne redescend jamais (plus large, il faisait une vague avant la pointe). Comme Telma et Dancing
  Script : plein jusque dans le bas du virage. Le bord extérieur, sur la ligne, ne change pas.
- **Bords ajustés par kurbo** (`pen._cubique_kurbo`, dépendance `kurbopy`) : chaque bord d'un trait à pression lissée
  est ajusté par la cubique de Raph Levien (`kurbo.fit_to_bezpath` : elle garde l'aire et le moment du bord vrai),
  avec le point et la tangente du nœud communs aux deux segments voisins. Mesuré sur Glycine 120 (10 000 bords, le
  bord vrai pris en 33 points) : au pire 0,39 u du bord vrai (1,84 u aux moindres carrés sur 9 points), 0,02 u pour
  99 % des bords (0,84 u). Toujours UNE cubique par segment (masters compatibles) : si kurbo en veut deux (un bord en
  boucle, un virage plus serré que la demi-largeur), ou sans kurbopy, les moindres carrés reprennent. Outils évalués
  et non retenus : ufostroker (MFEKstroke : largeur constante seulement), beziers.py, svgpathtools (pas de trait à
  largeur variable) ; la fonction de distance de kurbopy (`nearest`) se trompe sur une cubique droite.
- `tests.py` : `test_plume_bord_ajuste_par_kurbo`.

### Cinquième retour : le polish

« Il y a toujours des soucis, il manque un polish. » Revue à l'œil de tout le jeu, en 300 et en 700, à grand corps.

- **Le sens partout** (`ligne_sens`, `_wds`) : `ligne()` trace sans sens — un trait qui monte y est un plein. Le v, le
  w et le bras du k étaient donc deux pleins à bouts ronds, des lettres grasses au plus maigre. Le plein descend et
  s'allège jusqu'à la pointe (`droit(…, fin=True)`, pointe posée à un demi-délié), le délié remonte, posé sous x.
- **2** : la base, un demi-plein comme la barre du T (elle était tracée sans pression : un plein entier en 300).
- **& @ % # ( )** (`_esperluette`, `_signes_plume`) : à la plume lissée, ils reprennent la plume des lettres ; leurs
  extrêmes horizontaux, des déliés, sont posés à un demi-délié des repères. Tirets, guillemets, accents : trait constant.
- **J** coupé à plat en haut (`P_`, puis le crochet caché dessous) ; **Q** : la queue, un délié courbe parti du bas de la
  panse ; **W** : deux V, le délié du milieu monte jusqu'au haut du second plein.
- **Alertes de check.py** (8, sur 4 glyphes) : la jambe du K et du R liés (`jambe_sortie(…, naissance=True)`) naît en
  délié du bras ou de la panse (un plein coupé à plat y sortait du délié et laissait un trou en gras : CONTRE-FORME,
  MORCEAUX, SOUDURE) ; le premier délié du M est contre le bord gauche du plein (son inclinaison changeait avec la
  graisse : BLANCS) et sa pointe du bas recule d'autant (sinon ses deux contre-formes devenaient inégales, 176 contre
  138 u) ; après un r, l'entrée du x remonte à 44° dans le haut du c retourné (`phi_r` 134°, au lieu de 165° : un
  demi-tour en V au fond du creux, un trou de 0 u² en 450), avec un creux d'au moins 1,2 trait (à 0,9, son bord
  intérieur se repliait en gras). Deuxième passe de check.py : le bas de la queue du Q, horizontal, est un délié posé
  sur la mi-descendante (REPÈRE) ; le w lié garde le haut de son dernier bras sur tc, où sa sortie tourne à plat
  (posé pour le délié, il dépassait le virage, qui redescendait : DENT). Essai écarté : une jambe PLEINE imposée sur les
  droites du trait (une bosse à l'entrée du crochet).

### Sixième retour : la passe au propre (règle 67)

« Les courbes sont très bizarres, elles ne sont pas lisses […] c'est comme un croquis, il faut repasser par-dessus au
propre. » Mesuré d'abord (outils de la session, sur les masters crus) : à 700, sur 38 600 nœuds lisses, la courbure
sautait d'un morceau à l'autre (médian 0,03, 90e centile 3,0, en |Δκ|·100 u) ; 607 petites VAGUES visibles sur
l'encre (le bord qui tourne à l'envers de 0,3 à 15°) et 596 inflexions parasites. Les vagues venaient de la largeur :
là où elle change plus vite que le tracé ne tourne, le bord ondule (le crochet qui s'allège en remontant, le 3, le s).

- **`"au_propre"`** (en unités : l'écart permis au bord ; 1.0 dans Glycine), deux étapes dans `pen._stroke_lisse`, sur
  chaque bord de chaque trait, à toutes les graisses :
  1. `_bord_sans_vagues` : sur les points du bord, là où il tourne à l'envers entre deux virages de l'autre sens, le
     virage de la zone (la vague et un segment de part et d'autre) est réparti régulièrement, en fondu aux bords de la
     zone ; même total, mêmes bouts (une similitude recale la fin). Ne bougent pas : les bouts, les ancres (nœuds posés
     sur un repère, `sk.ancres_idx`), et toute zone à moins d'un segment d'un extrême en y (sinon le bas d'un 3 glissait
     de 1 u hors de son repère). Les segments refaits sont ajustés aux moindres carrés, les autres par kurbo.
  2. `_lisser_rail` : les poignées seules (points et tangentes fixes) sont ajustées pour que la courbure se raccorde
     aux nœuds lisses (Gauss-Newton ; chaque poignée bougée d'au plus au_propre/0,44, jamais au-delà du croisement des
     tangentes ni sous 0,12 corde ; un morceau qui y gagnerait une inflexion reste tel quel).
- Résultat à 700 : vagues visibles 607 → 368, inflexions 596 → 287, sauts de courbure 90e centile 3,0 → 2,2, 99e 13,8 →
  10,2 ; repères, formes et compatibilité inchangés ; 20 % de temps de calcul en plus par master.
- Essai écarté : adoucir les LARGEURS des nœuds qui portent une vague — la vague partait, mais un genou apparaissait
  plus haut sur le fût (la rampe dessinée était déformée).
- Reste : les virages plus serrés que la demi-largeur (la boucle du e dans œ æ, le bas des crochets du g et du j —
  la forme est à reprendre) et les jonctions entre deux traits (sur l'encre, pas sur un bord).
- `tests.py` : `test_glycine_passe_au_propre`.

### Septième retour : la plume au beau lissage (règle 67, deuxième passe)

« Il reste peu […] ça se joue sur les détails, sur les petites courbes […] vraiment comme si c'était une plume avec un
beau lissage qui écrivait » ; puis : « la jointure de A et b fait un entonnoir », « la barre horizontale du t, pourquoi
elle est arrondie ? », et l'idée de l'auteur : « faire un tracé externe, un tracé interne ».

- **L'escalier de la police construite** : le dessin brut n'avait aucun angle, la police TrueType en avait 40 à 70 par
  lettre à pression (`b` à 700 : 68 angles de 0,5 à 20°). La cause : TrueType arrondit ses points à l'unité, et nos
  bords avaient beaucoup de petits morceaux (des poignées de 1,4 à 4 u : un demi-point d'arrondi les tourne de 7 à
  20°). Garder des coordonnées précises dans les UFO (`build.write_ufo`, au centième) n'y change presque rien ;
  **`simplifier.py`** fusionne les morceaux consécutifs quand une seule cubique les remplace à 0,5 u près (moindres
  carrés, puis l'écart vérifié dans les deux sens sur une ligne brisée fine), dans tous les masters à la fois (même
  décision partout), jamais à travers un coin ou un extrême (là où la courbe change de sens en hauteur ou en largeur),
  au plus six morceaux et 100° de virage. Glycine : 67 756 → 37 358 morceaux ; angles de plus de 5° dans la police
  construite (a b e g o s u y, 300 et 700) : 271 → 66. Activé par `"au_propre"`.
- **La largeur selon la longueur** (`pen._stroke_lisse`, avec `"au_propre"`) : les largeurs des nœuds sont réparties
  selon la longueur parcourue (`_table_longueur`), comme PowerStroke d'Inkscape ; à 700, vagues visibles 368 → 338,
  inflexions 287 → 198. Essai écarté, d'après la proposition W3C des traits à largeur variable : une quintique de
  dérivée seconde continue — la largeur ondulait entre les nœuds (596 vagues).
- **Le pied tracé** (`"pied_trace"`, `Plume._trait_pied`, idée de l'auteur) : `crochet` note où commence le pied ;
  au tracé, le fût s'arrête net au-dessus (coupé, caché), le pied est un contour à deux bords — dehors une droite et
  un grand quart de cercle (rayon du crochet + demi-fût) posé sur la ligne, puis une courbe d'arc jusqu'au bout ;
  dedans une droite plus longue, un petit quart de cercle (0,35 du rayon), l'épaisseur tenue au bas sous le bout du
  crochet, puis une courbe jusqu'au même bout ; le bout est décalé perpendiculairement DANS LA PENTE (comme les bords
  de la liaison) ; sans liaison, un demi-disque tangent aux deux bords le ferme ; avec, la liaison repart coupée au
  délié, dans la même direction (deux essais écartés : un disque posé à part au bout — une boule et un cran ; une
  liaison qui repartait en bout rond — un angle).
- **Coupés à plat** : la barre du t et du f (`barre_t`), la barre du T (un demi-plein) et du A, les déliés de capitale
  dont les deux bouts sont sur une ligne (`L_` : A V X M N…) ; un délié dont un bout entre dans un autre trait (le bras
  du K) reste tracé (sa soudure changeait d'un master à l'autre).
- **L'entonnoir du A lié** : sa jambe s'allégeait des deux côtés dès la mi-hauteur ; elle garde son bord extérieur
  plein jusqu'au virage (`ch.pied`), et dans un virage serré ce bord ne passe jamais sous la ligne.
- `tests.py` : `test_simplifier_compatible_et_fidele`.

### Le croquis d'écriture de l'auteur (2 décembre 2026)

Idée de l'auteur : plutôt que d'inventer les mouvements de la liée, les relever sur SON écriture — « juste pour les
mouvements, les courbes » — puis les mettre au propre.

- **`gabarit_ecriture.py [style.json] -o dossier`** écrit les planches à remplir : `gabarit-ecriture.pdf` (A4, un mode
  d'emploi et 8 planches : minuscules seules, chaque lettre entre deux n puis entre deux o — les liaisons basses et
  hautes —, mots, capitales, chiffres-signes-accents, grandes lettres à dessiner, texte libre), aux proportions du
  style (hauteur d'x 6,5 mm dans les cases), lignes bleu clair sans oblique (la pente de l'auteur se mesure) ; son
  plan `gabarit-ecriture.json` (en mm : repères, code de page, chaque case et ses lignes) ; et `capture-ecriture.html`,
  les mêmes cases pour écrire AU STYLET (à publier en Artifact avec `db`) : chaque trait y est gardé dans son sens,
  avec son temps et la pression, en unités de la police, un document `croquis/<case>` par case. Sans dépendance :
  le PDF est écrit à la main (Helvetica).
- **`lire_ecriture.py scans… -p gabarit-ecriture.json`** relit les planches scannées ou photographiées : quatre carrés
  noirs aux coins (l'évidé dit où est le haut ; on les cherche comme un carré sombre dans une couronne claire — une
  table sombre ne passe pas), une homographie vers le plan, le code de page lu sur cinq cases, puis chaque case
  découpée sans son étiquette, l'encre seule (les lignes bleues et leur gris s'effacent, la luminosité ramenée à celle
  du papier autour). Mesuré : moins de 0,1 mm d'écart sur un scan, moins de 0,2 mm sur une photo en perspective.
- `tests.py` : `test_gabarit_ecriture_se_relit`.

### Les minuscules de l'auteur, retouchées à l'outil plume (5 décembre 2026)

L'auteur a écrit les minuscules dans la page de capture (à la souris, deux ou trois versions par lettre), puis :
« enlève les trucs des polices liées et juste quand tu me présentes la police je dois pouvoir modifier le tracé avec
l'outil plume ». Donc : des lettres détachées, et une présentation où chaque tracé se retouche.

- **`croquis.py export.json -o squelettes.json [--png planche.png]`** lit les croquis (l'export de la page de
  capture, ou un dossier de documents `croquis/<case>`) : les essais d'une case séparés par leur étendue en largeur,
  le tremblé effacé (rééchantillonné, coupé aux coins — plus de 70° en 18 u —, sans accroc, lissé), la pente de
  l'écriture mesurée sur les fûts (0° ici : une écriture droite) puis les niveaux ramenés sur ceux de la police (0,
  450, 760, −250), et chaque trait refait au propre selon la règle 67 (nœuds aux bouts, aux coins et aux extrêmes,
  tangentes horizontales ou verticales, une cubique par intervalle, coupée seulement au-delà de 6 u d'écart).
- **`mk_plume.py squelettes.json -o page.html`** fait la page de présentation (gabarit `plume_tpl.html`, à publier
  en Artifact avec `db`) : un texte d'essai écrit avec les lettres, habillées d'une plume pointue (plein en
  descendant, délié en montant, largeur lissée le long du trait ; graisse, contraste, pente, approche, taille), la
  bande des 26 lettres, les versions de chaque lettre, et l'**éditeur** : outil Sélection (points, poignées, cadre,
  Maj pour l'horizontale ou la verticale, Alt pour casser une poignée, double-clic lisse ↔ anguleux, flèches) et
  outil Plume (clic sur le trait : un point de plus, sans changer la courbe ; clic sur un point : retiré, les deux
  segments refaits en un par moindres carrés ; clic dans le vide : un trait commencé ou prolongé, glisser tire les
  poignées), sens du trait, annuler, revenir au croquis ; le croquis en gris dessous. Chaque retouche va dans la base
  de la page, collection `lettres`, un document par lettre `{"choix", "variantes": {"<k>": traits}, "maj"}` ; un
  trait y est une liste de nœuds `[x, y, ex, ey, sx, sy, lisse]` (poignées relatives au nœud ; un seul nœud = un
  point). `mk_plume.lire_retouches(lettres, documents)` rend, pour chaque lettre, le tracé de la version choisie,
  retouches comprises : c'est de là que repart la police.
- Sans les liaisons : `SANS_LIAISON` (dans `mk_plume.py`) retire des croquis ce qui ne servait qu'à lier — les traits
  de liaison tirés à part (o, p, q, s, y), les sorties vers la lettre suivante (b, o, v, w) — et le mot « nan » est
  laissé de côté ; la version montrée d'abord est la plus simple (`DEFAUT`). La page de capture
  (`gabarit_ecriture.py`, `SECTIONS_CAPTURE`) ne demande plus que des lettres détachées : minuscules, capitales seules,
  signes, grandes lettres, texte libre ; les planches PDF gardent les liaisons pour une écriture liée.
- Les données : `polices/alpha-test/chantiers/croquis/croquis-minuscules.json` (les traits de l'auteur : x, y, temps)
  et `squelettes-minuscules.json` (leur relevé au propre, que `croquis.py` refait à l'identique).
- `tests.py` : `test_croquis_au_propre`, `test_plume_page_et_retouches`.

## Signes absents, chiffres crénés, joints en contexte (1er décembre 2026)

- **`signes_plus.py`** : | [ ] { } < > ^ ~ * _ \\ $ § ¶ £ … ¡ ¿, ajoutés par `build.raw_master` (et par l'option chasse
  fixe, qui avait déjà ceux du code) à toute police dont la base ne les dessine pas. Composés de la police quand le
  signe l'est (… ¡ ¿ \\ $), tracés sinon avec les outils communs (`glyphs.Glyph` : seg, zig, stroke, poly). `Outil`
  lit le trait sur la police : fût et délié du o pour § ¶ £, parenthèse et trait d'union pour les signes de code ; une
  base à plume plate trace à sa plume ; une courbe reçoit toujours sa loi de largeur (`wf`), même constante, pour que
  les masters gardent les mêmes nœuds. `signes_plus.FORMES` complète la table FORME de check.py.
- **Crénage des chiffres proportionnels** (`build.FIG_L`, `build.FIG_R`) : un chiffre ouvert se crène contre un autre ;
  `"tabular_figures"` l'interdit. Mesuré par `rythme.py` (Sans 400) : « 74 » −35, « 24 » −35, « 17 » −25, « 11 » −20.
- **joints.py** : `Police.substitutions()` rend aussi le contexte arrière de chaque variante ; dans une écriture
  attachée, les entrées de liaison sont vérifiées par LIAISONS (en contexte), plus testées seules ; deux lettres liées
  ne sont plus attendues crénées. Liseron : de 308 écarts à 0 (à confirmer sur la police reconstruite).

## Sources lues

- Glyphs, *Creating a variable font* — https://glyphsapp.com/learn/creating-a-variable-font
- Glyphs, *Easy oblique* — https://glyphsapp.com/learn/easy-oblique
- Glyphs, *Drawing good paths* — https://glyphsapp.com/learn/drawing-good-paths/
- Microsoft, *OpenType : axe « slnt »* — https://learn.microsoft.com/de-de/typography/opentype/spec/dvaraxistag_slnt
- Google Fonts, *Slant axis* — https://fonts.google.com/knowledge/glossary/slant_axis
- Liste MPEG-OTSPEC, *glyf overlap flags* — https://lists.aau.at/pipermail/mpeg-otspec/2018-April/000019.html
- Google Fonts Discuss, *Are overlaps ok in VF fonts ?* — https://groups.google.com/g/googlefonts-discuss/c/GFeqmTWKez8
