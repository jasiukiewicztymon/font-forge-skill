# Journal des versions

## En cours — 2026-12-01 : coins, alignements, signes, accents, rythme

Retours de l'auteur sur toutes les polices de démonstration, corrigés dans le moteur quand ils valaient pour toutes,
dans les recettes sinon, puis écrits en règles (52 à 58) et en contrôles.

- **Les minuscules de l'auteur, à l'outil plume** (5 décembre) : `croquis.py` relève les croquis écrits dans la page
  de capture (essais, tremblé effacé, échelle de la police, tracés au propre selon la règle 67) ; `mk_plume.py` en
  fait une page de présentation en lettres détachées à la plume pointue, où chaque lettre se choisit parmi ses
  versions et se retouche à l'outil plume (points, poignées, ajout, retrait, nouveaux traits, sens, annuler) ; les
  retouches sont gardées dans la base de la page et relues par `lire_retouches`. Retour de l'auteur : « enlève les
  trucs des polices liées » — les traits de liaison sont retirés des croquis, la page de capture ne demande plus de
  liaisons ni de mots.
- **Glycine, une écriture semi-liée** (règles 60 à 62), à la place de la gothique : deux options de la base attachée,
  `"liaison": "semi"` (seules se lient les lettres dont le geste va vers la suivante ; g j p q y k x z r s restent
  libres, comme dans Telma) et `"pression"` (plume pointue : la largeur suit la direction, plein dans la pente, délié
  dans les montées et les horizontales ; le bord des déliés se pose sur les repères), `"pression_sens"` (seul le trait
  qui descend appuie, comme une plume pointue), `"boucles"` (hampes b h k l bouclées ; FORME les attend) et la panse
  réglable (`"ronde"`). Graisses de 44 à 100 (un gras plus plein).
  Les tendances viennent de `courbes.py`, un nouvel outil qui lit un script par son tracé (axe, épaisseur, direction) :
  relevé de Telma, Pencerio, Rosaline et Dancing Script (`chantiers/semi-liee.md`), puis remesure de Glycine.
- **Glycine, les épaisseurs** (retour : « les jointures sont bonnes mais les largeurs de traits pas du tout ») : mesurée
  contre Telma, Rosaline et Dancing à même hauteur d'x, Glycine 400 avait le plein d'un Light (0,14 x contre 0,20–0,22)
  et sa loi en cos⁴ laissait les rondes presque monolignes. Loi en cosinus écrêté (`"pression_seuil"` 62°, nouvelle
  clé : le délié plat autour de l'horizontale garde les rondes sur leurs repères), graisses 66 à 120 (le 400 à 88 ; à 122, l'œil du e se fermait),
  signes et accents à 0,7 plein (`"signes_plein"`, nouvelle clé), le bas du ! et du ? au-dessus d'un point plus gros.
- **Glycine, transitions sans saut, sans imperfection simulée** (règles 65 et 66 ; retour : « on a un saut […] la
  transition du large au fin doit être plus fluide », « des imperfections un peu humaines […] du bruit ») : la pression
  se lisse le long du trait (`"pression_douceur"`, nouvelle clé), la loi n'a plus de coude au seuil, les nœuds sont
  serrés (et en nombre fixe : masters compatibles) ; là où le trait pose la lettre sur un repère, l'encre est posée
  sur le trait entier (`attachee.poser`) ; la boule au sommet du s, l'effilage des bouts et la bosse ronde de la
  sortie d'épaule (o b p liés : elle naît en délié) sont retirés. Nœuds par courbe : `"pression_noeuds"` (6 au milieu
  d'un trait, 3 aux bouts). Nouveau contrôle SAUT (`"saut_max"`).
- **Glycine, bords lisses et jonctions en délié** (règles 65 et 66, deuxième retour : « le 9 passe d'un très fin vers un
  gros sans transition », « les courbes ne sont pas toutes lisses ») : les bords d'un trait à largeur variable sont
  calculés point par point puis ajustés (`pen._stroke_lisse` : plus de facettes sur les droites, plus de paliers) ; la
  pression se lisse sur le trait entier (pas sur ses seuls nœuds), sur 0,11 x, avec des nœuds à longueurs égales
  (`"pression_noeuds_bouts"`, nouvelle clé) ; les bords suivent leur trait (aucun contre-virage) ; les panses fermées
  (0 o O 6 8 9 Œ) sont dessinées par deux ovales ; un trait qui part d'un coin ou d'un autre trait y naît en délié
  (queue du 9, tige du 6 écrite en descendant, fûts du 1 4 7, milieu du 3, pointe du s, diagonales du z et du Z, fûts
  des capitales à leurs barres) ; aucun nœud ne dépasse l'encre de l'extrême posé sur son repère.
- **Glycine, troisième passe : pleins fluides, liaisons courbes, pieds allégés** (règles 65 et 66, retour : « au max,
  la transition entre une ligne grosse et fine n'est pas fluide […] ça bave », « plus on grossit, plus les courbes
  sont droites, surtout sur les liaisons », et un dessin de l'auteur sur le i) : la liaison basse est un arc de chaque
  côté de la jonction (elle ne se raidit plus en gras), l'entrée arrive parallèle au fût contre son bord (elle s'y
  fond) ; la largeur a une pente bornée (`"pression_pente"`, nouvelle clé, 0,9) et change là où le trait tourne (une
  droite résiste au lissage) ; au pied d'un fût, le bord intérieur rentre dès 0,42 x en une courbe, le bord extérieur
  reste plein jusqu'au virage (`pen` : demi-largeurs gauche/droite) ; les capitales tracent leurs traits avec leur
  sens, leurs pleins naissent et finissent en délié aux pointes (A V W M N).
- **Glycine, quatrième passe : capitales droites, crochets progressifs, bords ajustés par kurbo** (règle 65, retour :
  « si c'est pas nécessaire, pourquoi le faire ? […] c'est pas binaire, une écriture liée ») : une capitale qui ne se
  lie à rien est faite de barres droites coupées à plat (I H K R T…), la jambe du R est une droite, la barre du T un
  demi-plein, le Y joint son bras et son fût en onglet ; le crochet d'un fût garde une part du plein au bas de sa courbe
  et s'affine en remontant jusqu'au délié (comme Telma et Dancing Script). Les bords des traits lisses sont ajustés par
  kurbo (`kurbopy`, nouvelle dépendance : la cubique de Raph Levien, qui garde l'aire et le moment du bord) : au pire
  0,4 u du bord vrai au lieu de 1,8 u, toujours une cubique par segment ; sans kurbopy, l'ajustement d'avant.
- **Glycine, polish** (retour : « il y a toujours des soucis, il manque un polish » ; revue à l'œil de tout le jeu en
  300 et 700) : le v, le w et le bras du k gardent le sens de la plume (tracés sans sens, deux pleins à bouts ronds :
  des lettres grasses même au plus maigre) — le plein descend et s'allège jusqu'à la pointe, le délié remonte ; la base
  du 2 est un demi-plein comme la barre du T (elle était tracée sans pression : grasse en maigre) ; & @ % # ( ) sont
  écrits à la plume, pleins et déliés, comme dans Telma, Rosaline, Dancing Script et Pencerio (règle 52) ; le J est
  coupé à plat comme le I ; la queue du Q est un délié courbe qui part du bas de la panse ; le W est fait de deux V
  (le plein du milieu s'arrêtait à 0,78 H : un moignon). Les 8 alertes de check.py : la jambe du K et du R liés naît
  en délié (un bout plat sortait du bras, un trou en gras), le premier délié du M est aligné sur son plein, l'entrée du
  x après un r remonte dans le haut de la lettre (une pointe en V au fond du creux).
- **Glycine, la passe au propre** (règle 67, retour : « c'est comme un croquis, il faut repasser par-dessus au
  propre ») : nouveau réglage `"au_propre"` — chaque bord de chaque trait est repris, à toutes les graisses : là où il
  faisait une vague (il tournait un peu à l'envers), son virage est réparti régulièrement ; puis ses courbures sont
  raccordées d'un morceau à l'autre. Points posés sur les repères fixes, masters compatibles. À 700 : vagues visibles
  607 → 368, inflexions 596 → 287.
- **Glycine, la plume au beau lissage** (règle 67, deuxième passe) : `simplifier.py` met les points au propre (moins
  de morceaux, longues poignées, extrêmes gardés : la police TrueType arrondie à l'unité n'a plus d'escalier — angles
  de plus de 5° : 271 → 66) ; la largeur suit la longueur du trait ; le pied en crochet est tracé par ses deux bords,
  grand arrondi dehors, petit dedans (`"pied_trace"`, idée de l'auteur) ; barres du t, du f, du T et du A, déliés de
  capitale coupés à plat ; plus d'entonnoir dans la jambe du A lié.
- **Le croquis d'écriture** (idée de l'auteur : relever les mouvements de la liée sur son écriture) :
  `gabarit_ecriture.py` écrit les planches à remplir (PDF A4 aux proportions du style, et une page de capture au
  stylet qui garde le sens, le temps et la pression de chaque trait) ; `lire_ecriture.py` relit les planches
  scannées ou photographiées (repères aux coins, homographie, code de page, encre seule par case).
- **Les signes absents, dans toutes les polices** (règle 63) : | [ ] { } < > ^ ~ * _ \\ $ § ¶ £ … ¡ ¿ manquaient partout
  sauf dans la police de code. `signes_plus.py` les compose de la police (… ¡ ¿ \\ $) ou les trace avec les outils
  communs des bases, au trait des signes (parenthèse, trait d'union) ou des lettres (fût, délié du o, ou celui de la
  base à empattements) ; contraste, plume plate et pente suivent la base. Toutes leurs cotes sont linéaires en graisse
  et centrées dans l'espace droit (FIDÉLITÉ : un max ou une boîte penchée cassait l'interpolation) ; un bout qui tombe
  dans un autre trait est caché (pas d'évasement ni de bout rond) ; le ~ se raccorde en biais (en gras, à la verticale,
  son bord se repliait). Une recette qui dessine un signe l'emporte ; la grille (Trame) attend ses outils.
  check.py connaît leur forme (FORME), tests.py vérifie forme, miroir et compatibilité des masters.
- **Chiffres proportionnels crénés entre eux** (règle 64) : « 74 », « 24 », « 17 » étaient à 1,5 fois le blanc de n n ;
  un chiffre ouvert (7 4 2 devant ; 1 2 3 4 7 derrière) se crène contre un autre chiffre, jamais en tabulaires.
- **joints.py lit le contexte arrière** d'une variante : l'entrée d'une liaison (a.ebs) ne se pose qu'après une forme
  qui sort ; testée seule, elle donnait 308 faux écarts sur Liseron. LIAISONS la vérifie en contexte (2500 paires) ;
  deux lettres liées ne se crènent pas (la liaison fixe leur distance).
- **Glycine, dernières alertes** : le haut des boucles et le bas des jambages posés sur l'ENCRE (le délié s'épaissit
  juste après l'extrême), le h bouclé part de l'arche (un petit trou en gras), le e s'étroitise en gras sous une panse
  large (sa boucle passait au-dessus de x), v.s et w.s posent leur pointe sur le seul bras qui descend ; le x lié après
  un r entre plus bas (une dent) ; après h f k, l'entrée du t rejoint sa barre à la hauteur du délié (décollée, puis
  soudée en gras).
- **Liseron : les capitales se lient** (règle 59) : A H K M N R ont une forme liée (`.s`) qui sort du crochet des
  minuscules ; calt la pose devant une minuscule (« Anne », « Henri », « Marie »). `attachee.CAP_LIEES`.
- **Base gothique retirée du moteur**, pour l'instant (à la demande de l'auteur : trop spécifique, trop compliquée à
  répliquer, peu utilisée) : `gothique.py`, sa police Psautier, ses tests et ses réglages sont supprimés ; la forge a
  quatorze bases. Le code reste dans l'historique (commit `31e01d5`). L'effort va à l'écriture attachée.
- **Option pochoir retirée du moteur**, pour l'instant (à la demande de l'auteur) : `opt_pochoir.py`, ses polices
  Ajour et Persienne, ses tests et ses entrées d'aide sont supprimés ; le code reste dans l'historique (commit
  `1a3a39d`). Un pochoir se dessine dans les recettes (règles 35 et 46).
- **Coins Z z 7** (règle 53) : la barre finit sur le bord de la diagonale (`Glyph.coin`, qui suit le vrai bord d'un
  trait creusé) dans les bases sans, grotesque, humaniste, incise et calame. Encre (l'élan du pinceau) et Madrier (le
  débord y fait l'empattement) gardent le leur : exceptions voulues par leur DA. Le haut du fût du 5 est caché sous sa
  barre (Madrier recevait là l'empattement d'un fût de E).
- **Plats alignés** (règle 54) : dans la base course, les lettres à bras plats (C G S 2 3 5 6 9, c e s a) ne
  dépassent plus — « ST » s'aligne sur la barre du T ; la taille du 3 et la barre du G sont posées sur la barre du E
  (bases sans, course, garalde, gothique).
- **Accents** (règle 55) : une lettre accentuée s'élargit quand son accent déborde de sa chasse, et un accent garde au
  moins un demi-fût de blanc devant toute voisine, crénage compris (`build.degager_accents`, clé `"accent_blanc"`).
- **Signes et accents au trait des lettres** (règle 52) : accents 0,8 fût en gras (0,6 avant) dans les bases sans,
  sans réduire leur trait sur les capitales ; guillemets plus pleins et plus ouverts partout ; dans Lutrin et Faste,
  chevrons et circonflexe écrits en plein et délié, tirets, + = −, barre oblique et degré près du plein. Le contrôle
  SIGNES mesure désormais aussi tirets, opérateurs, guillemets, degré et accents (`"signes_trait"`, 0,6 par défaut).
- **Rythme des côtés** (règle 58) : `build.rythme_des_cotes` ramène les côtés trop lâches (z, chiffres) ou trop serrés
  (rondes de Roseau) vers le blanc n n, mesurés comme `rythme.py` (clé `"sb_rythme"`, désactivée pour Liseron).
- **Lutrin** : une seule taille de goutte (règle 56) ; le lien du g refait à la manière des garaldes, le fût du G né du
  bout de sa panse (règle 57).
- **Skills** : un index d'une ligne par règle en tête de font-forge-drawing-rules, une « revue express » en huit
  points dans font-forge-qa ; font-forge dit de dessiner avec le modèle de la session (Opus suffit), la revue écrite
  remplaçant le regard d'un modèle plus grand.

## v0.3-alpha — 2026-11-30

Deux projets menés de bout en bout avec la personne et trois modèles (Maison Vérel, puis les Thermes de Valmont), et
ce qu'ils ont appris : des questions posées dans une page, des règles de dessin tirées des retours, une charte de
cohérence, des fonctions OpenType à la demande (chiffres elzéviriens). Puis neuf chantiers qui ont porté la forge de
six à quinze bases, avec quatre options du moteur.

### Nouvelles bases et options

Chaque chantier a sa police de démonstration dans `forge/polices/alpha-test/` et son journal de fabrication dans
`forge/polices/alpha-test/chantiers/`. Sans les nouvelles clés, aucune base existante ne bouge : `empreinte.py
--comparer` sur les sept styles d'origine dit IDENTIQUE après chaque chantier, et des polices construites avant et
après ont été comparées glyphe par glyphe avec fontTools. `nouveau.py` propose maintenant quinze bases.

- **La base `modulaire`** : des lettres dessinées en cases sur une grille (5 rangs de hauteur d'x, 7 de capitales,
  8 d'ascendantes, 2 de descendantes), un module par case pleine — carré, rond ou carré aux coins arrondis
  (`"module"`). La graisse est la taille du module dans sa cellule : des modules séparés en 300, des traits pleins en
  700. `modulaire.py` : la grille, le module (coins libres et coins de jonction), l'approche et le crénage en cases
  entières, et les contrôles qui supposent un trait refaits sur la grille (FORME, MORCEAUX, CONTRE-FORME, REPÈRE ;
  GRILLE remplace ÉPAISSEUR, FÛT et FAUX POINT). Police de démonstration : Trame (`trame.json`, `trame.py`), LIVRABLE.
- **La base `serif-texte` : un sérif de texte, une garalde** (`garalde.py`, Lutrin, `wght` 300–700). Un outil : la
  plume biaise — le dehors des rondes est un ovale droit, la contre-forme un ovale penché de l'angle de la plume,
  cherché pour que le trait vaille exactement le plein et le délié ; les traits droits ont la graisse de leur rôle.
  Empattements raccordés par un congé creux qui suit le bord du trait (règle 39), têtes du bas de casse en biais,
  gouttes, a et g à deux étages, proportions anciennes, chiffres alignés et elzéviriens à la demande (`onum`),
  variantes a g y 0 7. LIVRABLE ; comparée sur un paragraphe à Liberation Serif, Caladea et EB Garamond (`blancs.py`).
- **La base `gothique`** : la lettre brisée — une textura modernisée et lisible, au bec plat tenu à 40° —, et sa police
  *Psautier* (`wght` 300–700, LIVRABLE). L'outil est le bec du calame aux coins vifs (un super-ovale, `BecCarre` ;
  p = 2 redonne l'ellipse) ; un geste est une ligne brisée tracée en UN polygone, le bec posé à chaque coin (un angle
  net entre ses pointes, un pan coupé le long d'un côté). Fûts à losanges, courbes brisées en ogive, point = le carré
  du bec, capitales sobres à épine. Lisibilité : le n à tête de losange était le u retourné (15 % d'écart d'encre à
  24 px) ; le fût qui porte une épaule n'a plus de tête (37 %) ; test des confusions n-u, m-w, c-e, f-s, i-l, r-t.
- **La base `attachee` : l'écriture attachée** (police *Liseron*, `wght` 300–700, LIVRABLE), construite en deux temps.
  D'abord une italique monoligne à la plume ronde, penchée de 12° par dessin, aux lettres détachées — a et g à un
  étage, f à jambage, arches nées haut dans le fût, une seule sortie (un crochet court) —, validée seule par la
  personne. Puis les liaisons : chaque minuscule (accents, œ, æ compris) a douze formes, posées par calt selon ses
  deux voisines ; cinq familles de sortie, chacune à sa hauteur, une jonction invisible sur la frontière. Une liaison
  reste hors des formes qu'elle joint : une petite boucle ouverte après un fût ; d'une ronde à l'autre, elle quitte la
  panse à son épaule et entre dans la suivante à son épaule, et les rondes se rapprochent. On ne rogne pas une lettre,
  c'est l'entrée de la suivante qui s'adapte : la barre du f file droit sur le haut d'un fût (« fi ») ; le e garde sa
  languette (la sortie d'une ronde par le bas prolonge son arrondi, large et bas, et un fût se rejoint en bas, « er » ;
  d'en bas, la liaison file dans la languette, qui la prolonge, « ie »). Une ligne continue, sans vaguelette (règle
  51) : les poignées d'une courbe vont vers le sommet de ses tangentes ; le x en deux arrondis (« ɔc »), le z à
  attaque arrondie et barre du haut allongée, le e en boucle d'écriture, le q lié par le haut ; `vagues.py` contrôle
  les traits sur le squelette. Un seul s, le s cursif OUVERT des écritures scolaires, seul ou
  lié (étudié sur Belle Allure : principes et proportions, aucun contour) ; d'en haut, la liaison va droit à sa
  pointe. Le r descend une seule fois (sa propre jonction ; devant un s, une sortie à plat vers la pointe).
  L'espacement réglé sur les 676 paires (le z, le x, le c, le r rapprochés). `vagues.py` passé sur toutes les polices
  de démonstration : le 2 d'Encre et le g de Lutrin corrigés. Des liaisons longues et douces : sorties basses à 35° (`sortie`), plus d'air
  (`blanc_lie` 1,0), boucle de g j y en diagonale droite. Une base peut déclarer la forme qu'elle attend d'une lettre
  (`FORME_ATTENDUE`, lu par `check.py`). Les capitales ne se
  lient pas. Seule ou sans calt, la lettre
  est l'italique validée. 809 glyphes, 657 règles de liaison.
- **L'espacement d'une écriture liée** : le même blanc de flanc à flanc entre deux lettres (`blanc_lie`), tenu par la
  place de chaque jonction ; mesuré par `liaisons.py --rythme`. La place d'une lettre liée, le plus grand de deux termes
  qui dépendent de la graisse, est un max adouci (`max_doux`) : un `max` franc faisait un coude entre deux masters,
  que l'interpolation ne suivait pas (FIDÉLITÉ, « e.eb » à 450).
- **`LIAISONS`** (déclaration de recettes, `build.py`) : des formes posées selon les deux voisines, en tête de calt ;
  `bord_gauche` / `bord_droit` : une forme liée commence et finit sur ses jonctions. `check.py` : CONTACT et SERRÉ ne
  comptent pas deux minuscules liées (`LIEES`).
- **Pente de dessin mesurée le long de la pente** : un style à `inclinaison` est espacé (`build.spacing`) et ses
  ouvertures sont mesurées (`check.py`) dans l'espace droit du dessin. Sans effet sur les autres bases.
- **`liaisons.py`** (appelé par `joints.py`) : sur la police construite, chaque paire de minuscules se lie-t-elle sans
  trou ni marche — la mesure essaie tous les points de jonction de la police où les deux lettres ont de l'encre, et
  retient le premier où la paire se lie ; et le rythme (`--rythme`).
- **Un outil à largeur variable le long du trait, `profil.py`, et la base `incise`** (Linteau, `wght` 300–700,
  LIVRABLE) : la loi w(t) du trait incisé — un trait droit plus fin au milieu, évasé vers ses bouts libres, coupés net
  en léger creux ; un bout tenu garde la taille ; une clé, `evase` (0 = trait constant, 1 = fort). L'outil est séparé
  des recettes (`outiller(glyphs.Glyph)`) et vérifie la règle 37 (`bords_croises`). Des lettres gravées, glyphiques,
  sur la charpente de la base sans ; le point est un bout de trait sans longueur, la virgule en part (règle 42 bis).
- **Trois squelettes pour la base `sans`** : la clé `"squelette"` choisit la charpente des lettres sur le même outil —
  `"geometrique"` (défaut, rien ne bouge sans la clé), `"humaniste"` (ovales tendus, ouvertures larges, coupes qui
  suivent le geste, arches en biais, a à deux étages, g à un étage ouvert, largeurs variées ; la charpente de Calque
  sans ses bouts ronds) et `"grotesque"` (ouvertures fermées, courbes coupées à l'horizontale, largeurs régulières,
  R à jambe droite, G à éperon, a à deux étages à queue). `squelettes.py`, `sans_humaniste.py`, `sans_grotesque.py` ;
  deux bases de `nouveau.py`, `sans-humaniste` et `sans-grotesque` ; mêmes variantes de lettres sur les trois.
  Polices de démonstration : Lisière (humaniste) et Socle (grotesque), `wght` 100–700 et `slnt`, LIVRABLE ; et
  `essai-sans-humaniste.json`, `essai-sans-grotesque.json` (sans.json + la seule clé). Le squelette devient une
  question de direction artistique (skill generate-font).
- **La chasse fixe, une option du moteur** (`"chasse_fixe": true`, `"cellule": 600`) : une police de code et de
  terminal à partir des bases `sans`, `course` et `course-titre`. Les lettres larges se resserrent sur leur
  squelette (les traits gardent leur épaisseur), m w M W @ œ Œ s'allègent comme dans les polices de code de
  référence, i j l f r t I J 1 prennent les formes du code, A % # sont redessinés pour la cellule, le zéro est pointé ;
  les signes du code `| [ ] { } < > \ _ ~ ^ * $` s'ajoutent ; aucun crénage ; la police se déclare à chasse fixe
  (post.isFixedPitch). Tout le code est dans `opt_chasse_fixe.py`. Contrôle CHASSE (même chasse partout, aucun
  crénage, l'encre dans sa cellule) ; en chasse fixe, le seuil de SIGNES passe à 0,70 du fût de H. Réglette (tirée de
  `course`, `wght` 300–700), LIVRABLE ; styles d'essai `essai-sans-chasse-fixe.json`, `essai-sillage-texte-chasse-fixe.json`.
- **Deux options du moteur : les bouts ronds et les empattements égyptiens** (`opt_terminaisons.py`), sur les bases
  `sans`, `course` et `course-titre` : `"bouts": "ronds"` (la pointe ronde d'un stylo technique : demi-cercle qui
  touche son repère, coin du stylo, pointes qui tournent, point = empreinte, virgule = un arc) et `"empattements":
  "egyptiens"` (une mécane : un empattement rectangulaire de 0,85 fût sur chaque fût et diagonale libre posé sur un
  repère ; attaque à gauche en tête du bas de casse ; ni sur une pointe, ni sur les signes ; débord, épaisseur et
  congé léger réglables). Aucune recette réécrite. Deux bases de plus dans `nouveau.py`, `sans-ronde` (Galet) et
  `mecane` (Madrier), LIVRABLE.
- **Le pochoir devient une option du moteur** (`opt_pochoir.py`) : `"pochoir": true` coupe des ponts dans les traits,
  sur les bases sans, course, course-titre et serif, sans toucher aux recettes. Une règle unique, celle de la photo de
  référence : un pont AVANT CHAQUE INTERSECTION DROITE — le trait continu (plein, fût) reste entier, l'autre s'arrête à
  un jour de lui, coupé parallèlement à son bord. Par-dessus, les règles de la personne, dans cet ordre : la structure
  d'abord (pointes et croisements entiers, lecture vérifiée à 24 px), des coupes verticales ou horizontales, une courbe
  coupée seulement à un méplat, deux ponts jamais trop proches, aucun morceau plus petit qu'un point et demi, un signe
  garde sa forme. Largeur `"constante"` (géométrique) ou `"variable"` (pleins et déliés).
  `python3 opt_pochoir.py <style>.json` liste les ponts, `--planche` montre la famille. Ajour (base sans, 100–700 et
  pente) et Persienne (base serif, 300–800), LIVRABLE.
- **`check.py`** apprend ce que ces bases et ces options ajoutent, sans rien changer pour les autres : les contrôles
  refaits sur la grille (crochet `controles`), CHASSE, REPÈRE qui lit les repères que les recettes déclarent
  (`C.reperes` : le bas des elzéviriens), un anneau fait de côtés droits mesuré au milieu de ses côtés
  (`points_de_mesure`), la jambe du M mesurée au-dessus des empattements, les ouvertures mesurées sur la lettre sans
  ses empattements ni ses coins arrondis, l'équilibre d'une ronde sans le bout rond de son bras ; avec le pochoir,
  FORME attend les morceaux que donnent les ponts, et REPÈRE, BLANCS, ÉQUILIBRE et RÉFÉRENCE mesurent la lettre sans
  eux.
- **Règles de dessin 43 à 46** : un trait incisé ne s'évase que vers un bout libre (43) ; un outil change les bouts,
  pas l'étendue (44) ; un empattement se pose sur un bout libre, sur un repère (45) ; dans un pochoir, une règle unique
  place les ponts — avant chaque intersection, jamais dans une courbe, un signe garde sa forme — avec les mots de la
  personne, et les deux pochoirs, minimal (règle 35, Crampon) ou classique, et quand prendre l'un ou l'autre (46). Le
  tableau « Ce que chaque outil impose » reçoit chaque nouvel outil et chaque option ; le guide 05 l'a maintenant aussi.
- **Règles de dessin 47 à 50**, nées de l'écriture attachée, avec les mots de la personne : dans une écriture liée,
  c'est la longueur de chaque liaison qui fixe l'espacement, le même blanc de flanc à flanc (47) ; on n'entre jamais
  dans une ronde par un raccord droit dans son flanc — après un fût, une petite boucle ouverte par son extrême gauche ;
  d'en haut, la liaison descend un peu puis remonte épouser son haut (48) ; on ne rogne pas une lettre pour la lier,
  c'est l'entrée de la suivante qui s'adapte (49) ; d'abord les lettres détachées, validées, ensuite les liaisons (50).
  Le tableau « Ce que chaque outil impose » reçoit la plume ronde penchée de l'écriture attachée.
- **Les tests** : 38 de plus (`python3 tests.py modulaire squelette profil incise terminaisons bouts empattements
  serif_texte gothique plume pochoir chasse_fixe`), dont les tests communs des bases rejoués sur chaque nouvelle base ;
  puis 10 pour l'écriture attachée (`python3 tests.py attachee` : formes et règles, jonctions sur la frontière, la
  lettre seule inchangée, liaisons et rythme sur la police construite).
- **La documentation** : le texte de chaque chantier est intégré aux guides (03, 04, 05, 06, 07, 10), aux skills
  (quand proposer chaque base, chaque charpente et chaque option : generate-font, son lexique et sa fiche DA), à
  `aide.py reglages` (toutes les nouvelles clés) et au site ; les neuf journaux sont rangés dans `alpha-test/chantiers/`.

### Depuis Maison Vérel

- **`build.py` : des fonctions OpenType à la demande** — `FONCTIONS` dans les recettes (`onum` pour les chiffres
  elzéviriens, `ss01`… pour un jeu de formes) ; les chiffres tabulaires ne touchent que les chiffres par défaut (des
  elzéviriens gardent leur chasse : « 1908 » ne se lit pas « 1 908 »). Guide 10, test.
- **`questionnaire.py`** : des intertitres (`{"section": …}`) pour réunir plusieurs modèles dans une page, et un mode
  `--artefact` (sans squelette ni bouton de téléchargement, marges de sécurité du téléphone, thème sombre complet).
- **generate-font** : regarder chaque image en grand avant de transmettre un tour ; une image fausse (lettre coupée
  par le cadre, forme étirée au lieu d'être dessinée, défaut montré comme une option) se corrige d'abord.
- **Polices** : `forge/polices/v0.3-alpha/thermes-valmont/` — un cahier des charges complet confié à trois modèles :
  un tour de questions (fiche, charte, esquisses), puis Lapide (Haiku), Entaille (Sonnet) et Bisse (Opus), LIVRABLE,
  avec ß et chiffres elzéviriens à la demande ; tout est journalisé.
- **Règle 42 bis** : la charte vaut aussi pour les signes et la ponctuation — le retour sur Bisse (« appliqué dans le
  plus mais pas dans le point, mais pourquoi ? c'est ça la consistance aussi ») ; `coherence.py` a une ligne « signes ».
- **`cahiers-des-charges/la-forge.md`** : le cahier des charges de la police du projet lui-même. Amendé après la
  première livraison (« enlève le point du zéro »).
- **Calque, la police du projet** : `forge/polices/v0.3-alpha/la-forge/` — dessinée par Opus seul, la pointe ronde
  d'un stylo technique écrite dans les recettes (bouts en demi-cercle, angle du stylo, second passage), `wght` 300–700
  et `slnt`, LIVRABLE ; relue en grand, puis retouchée à la demande de la personne (±, virgule, zéro, trait d'union et
  points hauts de « : ; » sur le repère du milieu). Puis la hauteur des signes, choisie par la personne sur six
  questions : signes mathématiques près des minuscules, les trois tirets au milieu des minuscules.
- **Règle 9 bis** (la virgule tourne d'une seule courbe régulière) et **règle 42 ter** (un signe composé reprend ses
  signes tels quels : « le + dans le symbol plus ou moins devrait rester carré »).
- **Un cinquième skill, font-forge-signs : la hauteur des signes et de la ponctuation.** Né de la demande de la
  personne après les retouches de Calque (« faudrait faire de recherche, créer un skill sur les différentes
  possibilitées […] et si plusieur possibilitées existent demander à l'utilisateur ses préférences à chaque fois »).
  Une recherche sourcée (32 sources, mesures sur une quarantaine de polices, `sources.md`) : les repères, ce qui n'a
  qu'une pratique admise, et pour chaque famille à plusieurs pratiques (axe de + − = < >, tirets, deux-points des
  heures, point médian, parenthèses, guillemets anglais, astérisque, flèches, ~ ^) les options, ce qui fait choisir et
  la question à poser. generate-font la pose à chaque police (tour de questions, ligne « hauteurs des signes » de la
  charte) ; règle 42 quater.
- **Le site du projet** (`docs/`, GitHub Pages) : une page qui présente et documente font-forge-skill, composée en
  Calque : le mot « forge » dont la lettre sous le curseur (ou sous le doigt) prend de la graisse et penche, le mot
  « trait » dessiné dans la page à partir des squelettes de Calque (la pointe trace chaque trait ; l'encre, les traits
  en transparence ou le squelette ; la largeur de l'outil ; le trait survolé montre le bout qu'il cache), la démarche
  dont les étapes arrivent au fil du défilement, les skills, les outils, des règles avec les mots qui les ont fait
  naître, et la grille des quinze bases et des quatre options, chacune avec sa police de démonstration. Pas encore de
  polices d'exemple : elles viendront quand une police sera assez aboutie pour être montrée.
  `docs/mettre_a_jour.py` recopie les polices et écrit les squelettes (`docs/lettre.js`) ; `docs/README.md` dit comment
  le publier.
- **`hauteurs.py`** : où sont les signes par rapport aux repères (base, x/2, x, axe des chiffres, capitale), les
  formes `case` et `calt`, la planche des contextes qui décident ; `--viser` montre une option sur une copie de la
  police, avant de toucher la recette. Marche aussi sur les polices de référence (Inter, DejaVu…). Test (8/8).
- **Le verdict sur Valmont** : « on voit que opus uniquement fourni un resultat satisfaisant pour un usage sérieux ».
  La leçon est dans font-forge § 4 : LIVRABLE dit qu'une police est propre, pas qu'elle est bonne ; pour un usage
  réel, le dessin se confie au modèle le plus capable.

### Les skills (`skills/`)

- **generate-font** : chaque tour de questions se pose dans une page (`questionnaire.py`), publiée comme artefact quand
  l'environnement le permet. Les options montrées sont propres et complètes (règles 37, 39, 40), chaque raccord est
  montré aussi en courbe (règle 38). Une idée donnée « si tu veux » se montre sur toute sa famille, avec et sans :
  elle ne s'impose pas sur la lettre citée. La fiche DA a une rubrique « Charte » (8 bis), validée au tour 3.
- **font-forge-drawing-rules** : règles 37 à 42, tirées des retours sur Maison Vérel — les deux bords d'un trait ne se
  croisent pas (37) ; un raccord se propose aussi en courbe (38) ; un empattement part du trait qu'il termine (39) ;
  un bec tient à son fût (40) ; deux lettres qui partagent un trait se distinguent ailleurs (41, « Nofes ») ; **une
  charte, tenue partout** : quelques décisions (fins des courbes, fûts, angles intérieurs, diagonales, rondes, becs,
  point et accents), chacune sur toutes les lettres qu'elle touche, ou sur aucune (42).
- **font-forge**, **font-forge-qa** : la charte dans la démarche (étape 3) et la planche de cohérence dans la revue
  (étape 6) ; les retours reçus et leur règle.

### La forge (`forge/`)

- **`coherence.py`** (nouveau) : la planche de cohérence — chaque point de la charte sur une ligne, avec toutes les
  lettres qu'il touche, aux graisses extrêmes. Une lettre traitée autrement que sa ligne saute aux yeux.
- **`questionnaire.py`** (nouveau) : un tour de questions dans une page autonome — chaque question avec son image, des
  réponses cliquables, un champ « dis-le avec tes mots », un bouton qui copie les réponses
  (exemple : `questionnaire-exemple.json`).
- **Base serif** : la variante « bec » du 1 est courte et tient au fût par un congé ; la variante « droit » du t n'a
  plus d'empattement au pied (elle se lisait f). Formes par défaut inchangées.
- **`stress` n'est pas un angle** : c'est l'exposant de la loi de largeur des épines de la base serif ; `aide.py` le
  décrivait comme l'inclinaison de l'axe des rondes, et `nuancier.py` le réglait pour des directions « axe incliné ».
  Les directions garalde, géorgien et sérif d'édition partent maintenant de la base serif-texte (clé `biais`, un vrai
  axe oblique) ; la didone garde un axe droit et un passage abrupt (`stress` 3). `nuancier.py` connaît les quinze
  bases, les charpentes et les options (`"huma=sans:squelette=humaniste"`), et quatre directions de plus
  (`rock:gothique`, `tech:modulaire`, `luxe:attachee`, le pochoir de `moto:pochoir` par l'option). Test.
- **Deux styles d'essai de Faste** (`essai-faste-gy.json`, `essai-faste-texte.json`) levaient RÉFÉRENCE sur « = » : il
  leur manquait l'écart voulu que `faste.json` déclare depuis que les signes sont centrés sur l'axe des chiffres. Le
  contrôle RÉFÉRENCE devient une fonction de `check.py` (même sortie) ; un test vérifie qu'il voit encore le = sans
  l'écart, et que tout style d'essai déclare les écarts de sa police.
- **`faire.py`** annonçait `out_<famille>/` (« out_lisière ») au lieu du vrai dossier quand le style a des « mots » :
  la variable du dossier était réutilisée. Le dossier se calcule une fois (`dossier_de_sortie`). Test.
- **« cellule »** a deux sens, le pas de la grille de la base modulaire et la largeur d'un caractère en chasse fixe :
  après la fusion, `faire.py` refusait Trame. Corrigé, avec un test.

### Les polices (`forge/polices/`)

- `v0.3-alpha/maison-verel/` : Maison Vérel, parfumerie de luxe parisienne, avec `claude-haiku-5-5` (Burin),
  `claude-sonnet-5-5` (Arcade Texte et Titre) et `claude-opus-5-5` (Intaille Texte et Titre). Tout est journalisé
  (`JOURNAL.md`, `processus/`) : le premier cadrage à cases refusé, les trois tours (questions, réponses citées,
  esquisses), le dessin, les retours annotés, la version 2 refaite sans nouvelles questions (au premier niveau de
  chaque dossier ; la version 1 dans `version-1/`), les planches avant / après et de cohérence. Les tours ont été
  menés avec les skills de la v0.2-alpha, le dessin avec la forge de cette version. Défaut connu, laissé tel quel :
  les congés intérieurs posés sur le 5 et le 2 seulement (règle 42).

## v0.2-alpha — 2026-11-29

Le cadrage de la direction artistique avant de dessiner, et les premières polices faites par trois modèles sur un même
prompt. Le moteur et les bases n'ont pas changé depuis la v0.1-alpha.

### Les skills (`skills/`)

- **generate-font** (nouveau) : trouver avec la personne la direction artistique précise avant de dessiner. Trois
  entrées : une description détaillée qu'on vérifie, une fiche à compléter, ou un brainstorming guidé quand on ne
  sait pas encore ce qu'on veut. Une question par ambiguïté quand un projet admet plusieurs DA (« Londres, à
  l'époque », « rock années 80 », « japonais »), l'outil et l'effet, les lettres-clés montrées (le 1, a, g, 0, R…),
  « aller loin » pour que les polices se ressemblent le moins possible, une fiche DA par police — écrite par le
  modèle lui-même quand personne ne répond. Gabarit de fiche, lexique des univers et des formes, trois cas d'essai.
- **generate-font, les questions** : d'abord écouter (questions ouvertes, ancrées dans le projet : l'objet, la
  sensation, les références aimées et détestées, le geste, la lettre qui compte), puis préciser ce qui change
  vraiment le dessin (l'idée forte, la lettre du nom, la fin des traits, les capitales), chaque fois avec une image et
  « ou dis-le avec tes mots ». La catégorie de style ne se coche plus dans une liste : elle se déduit et se montre.
  Une banque de questions précises dans le lexique.
- **font-forge** renvoie vers generate-font ; sans personne pour répondre, une fiche DA par police, et des polices
  d'une même demande qui diffèrent par la base ou par deux signatures.
- **font-forge-drawing-rules**, **font-forge-qa** : règles 35 (un pochoir : un pont par contre-forme, large) et 36
  (un geste appuyé se dose : ce n'est pas une forme par défaut), et les retours qui les ont fait naître.

### La forge (`forge/`)

- **`nuancier.py`** (nouveau) : esquisses de directions pour un projet, avec ses mots — une base, des réglages et des
  formes de lettres, dessinés depuis les recettes en quelques secondes, et ce qui se dessinera ensuite. Neuf univers
  (rock, moto, tech, bio, luxe, londres, japon, enfance, institution) et des directions sur mesure.
  `nuancier.py variantes` : les formes au choix de chaque lettre, dans la direction retenue.
- Guide 10 : la planche avant / après passe par `planche_construites.py` (le guide citait un script qui n'existait pas).

### Les polices (`forge/polices/`)

- `alpha-test/` : les six polices d'essai du développement (Arpent, Faste, Sillage Texte, Sillage Titre, Encre,
  Roseau), faites avec plusieurs modèles, quittent `v0.1-alpha/<modèle>/`.
- `v0.1-alpha/<modèle>/` : le prompt de sept briefs confié tel quel à trois modèles avec les skills de la v0.1-alpha —
  21 polices LIVRABLE, leurs sources, un compte rendu par modèle, `JOURNAL.md` (comment elles ont été faites) et
  `comparaison.png`. Crampon et Estampe (Opus) retouchées après le retour de l'auteur : pochoir à une ouverture par
  contre-forme, large et désaxée ; jambes posées à plat, la vague en variante.
- La release joint désormais l'archive de toutes les polices (`forge/polices/`) et celle des skills ; le tag peut
  s'écrire avec ou sans « v » (`v0.2-alpha` ou `0.2-alpha`).

## v0.1-alpha — 2026-11-29

Première version publiée. Alpha : la démarche et les contrôles tiennent, les bases et les polices bougeront encore.

### La forge (`forge/`)

- Moteur : une lettre est une liste de traits, un trait est un squelette épaissi par un outil ; la graisse est la
  largeur de l'outil. Polices variables (`wght`, et `slnt` pour Arpent et Sillage Titre), `.ttf` et `.woff2`.
- Six bases par outil d'écriture : `sans` (plume ronde), `serif` (plume à contraste), `course` et `course-titre`
  (ronds carrés), `pinceau`, `calame`. Même jeu de 145 caractères (latin de base, français, & @ % # ×).
- `nouveau.py` pour démarrer une police, `faire.py` pour tout enchaîner jusqu'à LIVRABLE (style, contrôles,
  identité, construction, épreuves, page d'essai).
- Contrôles automatiques (`check.py`) : JEU, FORME, POINT, CONFUSION, CHIFFRES, SIGNES, OUVERTURES, SERRÉ, ESPACE,
  FAUX POINT, DENT… ; tests de la forge (`tests.py`).
- Variantes de lettres (a, g, y, l, I, 0, 7, t, R, 4, 1), ligatures et variantes contextuelles (`liga`, `calt`),
  signes posés après une lettre (`APRES`), chiffres tabulaires.
- Espacement par boîtes de contact ; catalogue de polices libres d'inspiration (`inspiration.py`).
- Onze guides (`forge/guides/`).

### Les skills (`skills/`)

- `font-forge` (point d'entrée et démarche), `font-forge-drawing-rules` (règles de dessin), `font-forge-qa`
  (contrôle et corrections), avec cinq cas d'essai (`skills/font-forge/evals/`).

### Les polices (`forge/polices/`)

- Arpent, Faste, Sillage Texte, Sillage Titre, Encre, Roseau : les essais faits pendant le développement. Dans cette
  version, elles sont rangées sous `v0.1-alpha/claude-fable-5-2/` ; la v0.2-alpha les déplace dans `alpha-test/`
  (elles ont été faites avec plusieurs modèles).
