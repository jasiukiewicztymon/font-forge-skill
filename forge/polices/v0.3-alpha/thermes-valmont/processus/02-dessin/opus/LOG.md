# Journal de bord — Thermes de Valmont — Opus (claude-opus-5-5)

Une entrée par étape, dans l'ordre. Chemins relatifs à ma copie
(`/tmp/claude-0/-home-user-font-forge-skill/59eb9dfa-46fe-57b9-95a5-d7e77e6614f7/scratchpad/valmont/opus/`).

## 11:30 — Lecture de la demande et du gabarit

- Lu `cadrage/00-demande.md` (le cahier des charges mot pour mot) et `cadrage/GABARIT-TOURS.md`.
- Entrée A du skill generate-font : la demande couvre usage, ton, références, geste, lettres signatures, critères,
  mots-tests (bien plus de 5 rubriques de la fiche). Je vérifie, je cherche les tensions, je ne repose pas ce qui est dit.
- Ce tour : tour 1 seulement (TOUR-1.md, questions.json/html, LOG.md). Pas de police entière, pas de `faire.py` au bout.

## 11:30 — Lecture des skills

- `skills/generate-font/SKILL.md` en entier (§ 2 écouter/préciser, § 3 entrée A, § 6 esquisses propres et complètes,
  « une idée donnée si tu veux se montre », § 7 plusieurs DA, § 8 aller loin).
- `skills/generate-font/fiche-da.md` (rubriques 0 à 13, dont 8 bis Charte) et `lexique.md`.
- `skills/font-forge-drawing-rules/SKILL.md` en entier ; retenu pour ce projet : 4 (ni pointe ni cheveu), 5 (fin de
  courbe sur son arc), 7-8 (même fin partout), 9 bis (le point suit la DA), 10 (diagonales tenues aux deux bouts restent
  droites : N M Z), 12 (accents à la graisse du texte), 14 (M : jambes presque droites, jamais rentrantes — à confronter
  au « M aux jambages écartés » demandé), 17 (texte : l ≠ I ≠ 1, 0 ≠ O, chiffres tabulaires pour les horaires),
  1 ter (° plus léger exprès), 27 (tirets et signes centrés sur la hauteur des chiffres), 37 à 42.
- `skills/font-forge/SKILL.md` : la boucle recette → peek.py ; on ne modifie que `<nom>.json` et `<nom>_recettes.py`.
- `python3 aide.py` dans `forge/` : liste des guides et commandes.

## 11:31 — Ce que la forge a, et ce qu'elle n'a pas

- `python3 nouveau.py` (les 6 bases), `python3 nuancier.py` (univers), `nuancier.py institution|luxe|tech|londres`
  (aucun univers « pierre gravée » : la direction sera sur mesure), `aide.py reglages sans.json` et `faste.json`.
- `python3 aide.py glyphes sans.json` : 143 caractères. Présents : é è ê à ç ä ö ü (composés), ° · % & € – — « » ' ’ :.
  ABSENTS : ß (et ẞ), les chiffres elzéviriens, les flèches ← → ↑ ↓. `grep features_fea build.py` : la construction
  n'écrit que `liga` et `calt` — pas de `onum` (elzéviriens) ni de `tnum`/`pnum` au choix ; `tabular_figures` est un
  réglage global (tous les chiffres tabulaires ou aucun). → rubrique 11 « Contraintes ».
- Noms à éviter : les 6 bases + `ls polices/v0.1-alpha/*` (Brumell, Cadrant, Crinière, Fondation, Kaiten, Ornière,
  Terreau, Crampon, Cuivre, Enclume, Estampe, Fulgure, Hanovre, Semence, Graine, Larsen, Lueur, Routage, Sceptre, Sumi).

## 11:33 — Première planche : les bases avec les mots du projet

- Commande : `python3 nuancier.py out_valmont/n0-bases.png "VALMONT Thermes minimum 34 °C" "lineale=sans:squareness=0.6,xh=520" "humaniste=sans:squareness=0.62,xh=520,g=simple" "serif-doux=serif:hair_k=0.3,serif_k=0.12,xh=520" "pinceau=pinceau:xh=520"` (22 s).
  Résultat : `forge/out_valmont/n0-bases.png`. La sérif douce ne tient pas au-delà de 400 (« panse trop grasse »).
- Vu : aucune base ne dessine le geste (fût évasé, coupe concave). La sérif a des empattements (refusés : « pas
  d'empattements ajoutés ») et la charpente d'Arial (a, e fermés) ; le pinceau fait « écrit », pas « taillé ». La base
  `sans` : trait constant, A et V déjà coupés à plat (un plat d'environ un trait), M à jambes droites, bouts des
  courbes coupés en travers. C'est la plus proche par l'outil (un trait sans contraste marqué, sans empattement) ; le
  ciseau sera la signature dessinée dans les recettes. Écartées : `serif` (empattements, Arial), `pinceau` (écriture),
  `calame` (calligraphie : « ancien »), `course` (ronds carrés : technique).

## 11:35 — Création de la police de travail

- `python3 nouveau.py sans "Bisse"` → `forge/bisse.json` + `forge/bisse_recettes.py` (nom de travail, un des trois noms
  proposés ; se renomme si la personne en choisit un autre).
- `python3 peek.py bisse.json out_valmont/p0-base.png "V A M N n e r s" 72 0.5` : la base en grand. Vu : A et V ont
  déjà un plat à la pointe (≈ 1 trait) ; M à fûts verticaux, pointe du milieu sur la ligne ; e r s coupés en travers.
- Lu les recettes (`glyphs.py` copié) : `stem`/`bar`/`seg` font des quadrilatères, `zig` partage les pointes, `Sk` sait
  porter une largeur par nœud (`move(x, y, w)`, `arc(..., wf=)`), un contour libre s'ajoute comme le point
  (`g.curves`, `g.parts`). Décision : écrire dans `bisse_recettes.py` un trait « du ciseau » (contour à bords
  courbes, coupe en creux aux bouts LIBRES seulement — un bout caché dans un autre trait reste droit), réglé par le
  style (`evase`, `evase0`, `evase_long`, `evase_forme`, `creux`), pour montrer plusieurs intensités avec les mêmes
  recettes.

## 11:40 — Le trait du ciseau, dans la copie des recettes

- Sauvegarde : `forge/out_valmont/bisse_recettes.avant-geste.py`.
- Inséré dans `forge/bisse_recettes.py`, avant `build_glyphs` (bloc gardé aussi dans `forge/out_valmont/ciseau_bloc.py`) :
  `_trait_c` (trait droit du ciseau : chaque bord rejoint la coupe à l'endroit exact où il la touche, s'évase vers un
  bout LIBRE sur une longueur `evase_long` × trait, en courbe tangente ou en pan droit ; bout libre coupé en creux par
  une cubique ; bout joint droit), `fut`, `bras`, `diag_c`, `zig_c` (pointes partagées à plat, comme `zig`), `arc_c`
  et `courbe_c` (le même geste au bout d'une courbe, largeur portée par le squelette). Réglages lus dans le style :
  `evase`, `evase0`, `evase_long`, `evase_forme`, `creux`. Tout est linéaire en trait (règle 24).
- Recettes réécrites avec ces traits (30 remplacements, chacun vérifié unique) : n h m u r c e b d p q a s S t i
  dotlessi l v w x z H I E F L T C A V W N X Z U ; M réécrit à jambages écartés (pointes du haut partagées, à plat).
  Puis (12 remplacements) : un `point()` à trois formes (`"point"` : rond, losange, triangle) pour i j . : · tréma ;
  les tirets en `bras` libres aux deux bouts ; les flèches ← → ↑ ↓ (nouveaux glyphes, `"fleche"` : chevron, pleine,
  vive) ; 1 2 3 4 7.
- `bisse.json` rempli : brief, usage texte, mots-tests, xh 520, asc 750, graisses {200: 40, 300: 55, 400: 70,
  500: 85, 600: 100}, pas de pente, réglages du geste.

## ~11:44 — Premiers regards (peek)

- `peek.py bisse.json out_valmont/p1-geste.png "H I n l V A M N" 70 0.5` : les fûts s'évasent aux deux bouts, coupe en
  creux visible ; A et V évasés aux bouts libres, pointes à plat intactes ; M aux jambages écartés propre ; N : le fût
  gauche s'évase en bas seulement, le droit en haut seulement. Bon.
- `p2-courbes.png "e r s c a t S C U"` : les bouts des courbes s'évasent trop (ils font griffe, le c surtout : l'évasement
  entre aussi dans la contre-forme). `p3-chiffres.png "1 2 3 4 7 → ↑ –"` : chiffres bien ; mais les bras du chevron
  des flèches, coupés parallèlement à la pointe, finissent en coins aigus (des barbelures — contraire à « jamais aigu »).
- Retour en arrière : sur une courbe, évasement × 0,7 et plus long ; bras des flèches coupés en travers.
  `p4-retouche.png` : les courbes se calment ; flèches sans barbelure.
- `p5-adbq.png "a d b q"` au trait 100 : DÉFAUT — le pied du d (et du a, la tête du q) s'évase aussi du côté de la
  panse : un éperon et une encoche sous la courbe (règle 15). Correction : paramètre `ext` — un bout qui touche une
  panse ne s'évase que vers l'extérieur. Appliqué à b d p q a, puis g. `p6-suite.png "a d b q g k y R K P"` : propre ;
  k (bras défini par son bord, recalculé), y (queue droite évasée en bas), R P K redessinés aussi.

## 11:49 — La planche des esquisses

- Écrit `forge/out_valmont/planche_valmont.py` (outil d'esquisse, pas un fichier de la police) : il dessine depuis les
  recettes avec `planche_variantes.Fonte` (comme `nuancier.py`), avec interlettrage pour le logo, un rendu au vrai
  corps d'écran (16 px, lissé) agrandi ×4, et une image par option (découpe entre deux filets) pour la page.
- `planche_valmont.py forme out_valmont/q1-forme.png` (19 s) : les trois formes d'évasement se ressemblent trop à
  cette taille. Retour en arrière : ajout d'un « In » en très grand à gauche de chaque bloc ; là, A (creusé), B (courbe)
  et C (pans, arête visible) se distinguent nettement.
- `intensite` → `q2-intensite.png` : repère / prudent / poussé. À 16 px et en 10 pt les trois se confondent (le
  critère 3 tient) ; en grand le poussé se voit, le prudent se sent. L'agrandi ×4 débordait sur le bloc suivant :
  hauteur corrigée. Ajout du « In » en très grand.
- `capitales` (réglage `"capitales"` : romaines / adoucies / regulieres, ajouté aux recettes : largeurs de O A V M N L
  E F T S B P R interpolées) → `q3-capitales.png` : les trois rythmes se lisent sur VALMONT.
- `fleches` → `q4-fleches.png` : dans la ligne du critère 4 la flèche était petite → agrandie (large comme un M, tête des
  2/3 de la capitale) ; la tête « pleine coupée » ne se distinguait pas de la « vive » (plat de 0,55 trait) → plat
  porté à 0,95 trait. La ligne « 34 °C · Bassin extérieur → 07:00–22:00 » tient sur une ligne.
- `point` → `q5-point.png` : losange et triangle paraissaient plus petits que le rond → élargis (même encre à l'œil) ;
  ! et ? prennent le point du style, le ! un fût du ciseau.

## 11:55 — La planche de cohérence

- `python3 coherence.py bisse.json out_valmont/coherence.png 300,500` (5 s). Vu : la charte tient sur les lettres
  redessinées ; restent celles de la base f j J G Y 5 6 8 9 0, les barres du t et du f, les accents, et les rondes à
  trait constant. Gardée comme document de travail (`images/t1-coherence-esquisse.png`), pas montrée comme proposition.
- `peek.py out_valmont/esq-pousse.json out_valmont/p7-pousse-gras.png "A k r x e s 7 1 y" 40,100 0.35` : le poussé en
  maigre fait de petits empattements aux pieds (A k x) — argument pour Q2 ; en gras aucun bord ne se croise (règle 37).

## 11:58 — Contrôles (check.py), trois retours en arrière

- `python3 check.py bisse.json` → plantage (IndexError dans la comparaison de fidélité). Cherché : un script compare la
  structure des contours de chaque glyphe à plusieurs graisses → a s S g 2 3 changent de nombre de points avec la
  graisse : l'évasement des courbes couvrait un angle qui dépendait du trait, et l'arc se coupait en plus ou moins de
  morceaux. Correction : l'évasement d'une courbe couvre un angle FIXE (`evase_angle`, 28°) et se trace en UNE cubique
  (`_une_cubique`). Re-vérifié sur 7 graisses : 0 glyphe à structure variable.
- `check.py` (24 s) : fidélité ≤ 2,4 u (sous le seuil de 2,5) ; alertes REPÈRE sur E F L T Z z 2 7 (le bout évasé
  d'un bras posé sur la capitale dépassait la ligne de 6 u) et CONFUSION l / I. Corrections : un bras posé sur une
  ligne ne s'évase que vers l'intérieur (`ext` pour les barres) — c'est aussi ce qui se fait en gravure ; le l prend le
  pied du t, dessiné au ciseau (variante `l: pied`, redessinée). `p8-bras.png`, `p9-l.png` regardés : propres.
- `check.py bisse.json` → « OK — aucune alerte. »

## 12:01 — Les images finales

- Les cinq planches refaites avec l'état final (`t1-forme`, `t1-intensite`, `t1-capitales`, `t1-fleches`, `t1-point`,
  chacune avec ses découpes `-0 -1 -2`), copiées dans `cadrage/images/`, avec `t1-bases.png` (n0-bases),
  `t1-coherence-esquisse.png`, `t1-pousse-maigre-gras.png`. Chaque image regardée avant d'être montrée.

## 12:05 — Questions et page

- Décidé : 5 questions, chacune sur un manque ou une tension et qui change le dessin — Q1 où vit l'évasement (le geste
  décrit est celui d'Optima, refusé), Q2 jusqu'où (critère 3, Light), Q3 rythme des capitales (romain aimé / solennel
  refusé), Q4 tête des flèches (« jamais aigu » / flèches), Q5 forme du point (rien n'est dit ; partout dans les
  mots-tests). Non demandé car donné ou déductible : graisses, jeu de caractères, g simple, a/e ouverts, M écarté,
  pointes à plat, pas d'empattement, l à pied (règle 17), contraste faible (vapeur), chiffres tabulaires.
- `cadrage/questions.json` écrit ; `python3 forge/questionnaire.py cadrage/questions.json cadrage/questions.html` →
  5 questions, 3,6 Mo. L'option « entre les deux » de Q2 reçoit l'image de l'entaille de Q1 (même réglage) : chaque
  réponse proposée a son image.

## 12:07 — TOUR-1.md

- Fiche DA (rubriques donné / déduit / manque), charte en 8 bis (avec flèches, °, elzéviriens, un écart : le l),
  tensions (8), esquisses, questions en texte, résumé en 9 lignes, trois noms (Bisse, Lauze, Cippe), « je pars
  là-dessus ? ». Arrêt après le tour 1 : `faire.py` non lancé, police non construite ; tout reste dans `forge/`
  (bisse.json, bisse_recettes.py, out_valmont/).

---

# Dessin (après le tour 1)

## 12:51 — Les réponses de la personne (relayées, citées telles quelles)

- « O-Q1 … : B (entaille en courbe) » ; « O-Q2 … : A (prudent) » ; « O-Q3 … : B (romaines adoucies) » ;
  « O-Q4 … : A (chevron, pointe à plat) — mais avec une pointe au bout » ; « O-Q5 … : B (losange) » ;
  « O-OK … : oui (oui, pars là-dessus) — juste le z attention il y pas de lien entre les barres horizontales et la
  diagonale dans les coins ». Pas de nom choisi : Bisse (mon premier choix).
- Consignes de la session : flèches = chevron qui finit en vraie pointe (seule pointe vive, écart de charte) — montrer
  une autre lecture si le dessin en suggère une ; z = vraie jonction dans les coins, vérifiée aussi sur Z 7 2 4 et
  partout où une diagonale rencontre une barre ; `build.py` sait maintenant écrire des fonctions à la demande
  (`FONCTIONS`, guide 10 « Une forme à la demande ») → elzéviriens `*.onum` ; pas de tour 2 : DESSIN.md puis la police
  jusqu'à LIVRABLE, graisses 300-400-500, jeu complet, livraison dans `livraison/`.

## 12:53 — Les réglages des réponses, et le contraste des rondes (essayé, retiré)

- Sauvegarde de l'état du tour 1 : `forge/out_valmont/bisse_recettes.tour1.py`, `bisse.tour1.json`.
- `bisse.json` : `evase` 0,14 / `evase0` 1,5 / `evase_long` 1,5 / `evase_forme` courbe / `creux` 0,05 (Q1 B + Q2 A,
  « prudent ») ; `capitales` adoucies (Q3 B) ; `point` losange (Q5 B) ; `fleche` chevron-pointe (Q4) ; graisses
  {300: 55, 350: 62,5, 400: 70, 450: 77,5, 500: 85} (Light, Regular, Medium sur un axe 300-500) ; `tabular_figures`.
- Contraste des rondes : écrit une classe `SkC` (un arc sans largeur s'amincit en haut et en bas, 0,9).
  `peek … d1-contraste.png "o n e c s O D 9 a" 55,85` : il se voit (o, arche du n, panse du D). MAIS `check.py` :
  41 alertes REPÈRE (le haut des rondes descend de (1-0,9)×trait/2 sous son repère) + ÉPAISSEUR o O 0. Le compenser
  demande de déplacer le squelette de chaque courbe (et casse la tangence calculée du s, du 2, du 3). Décision :
  RETIRÉ (`contraste_rondes` 1,0 ; le code reste, inactif). Rondes à trait constant, comme les fûts : écart à la
  fiche validée, dit dans DESSIN.md et RAPPORT.md.

## 12:56 — Ce que l'esquisse n'avait pas (f j J G Y Q Œ, barres de t et f, jonctions du z)

- f j J : fût du ciseau + crochet évasé ; barres du f et du t : bras libres aux deux bouts, évasés vers le bas (posées
  sous la hauteur d'x) ; G : départ évasé, barre au bout gauche libre ; Y : fût évasé en bas, bras évasés en haut
  (`band_c`) ; Q : queue au bout libre ; Œ : bras.
- `peek … d2-z-avant.png "z Z 7 2 4" 85` : le DÉFAUT signalé se voit — au coin, la barre finit par une coupe
  verticale et la diagonale par une coupe horizontale : un décrochement (un petit bloc) dans l'angle. Corrigé par une
  jonction EN ONGLET (`onglet()`) : le bout de la barre est coupé le long du bord extérieur de la diagonale — une
  seule arête, sans fente. z, Z, 7 (le 2 et le 4 l'avaient déjà). `d3-suite.png` : propre.

## 12:58 — Chiffres elzéviriens, signes, accents, ß

- Lu `guides/10…`, « Une forme à la demande » : `FONCTIONS = {"onum": …}` + glyphes `*.onum` sans code.
- Les chiffres deviennent une fonction de leur hauteur (`chiffres(CAP, W, sfx, decale, ovf)`) : alignés (capitale,
  trait des capitales) et elzéviriens (trait du bas de casse) ; 5 et 9/6 redessinés au ciseau (bouts évasés), €.
  `d4-chiffres.png` : les deux jeux, propres.
- Signes : ? (deux bouts évasés, `ligne_c`), ! ' " (fûts du ciseau), ( ) / + − = × # % @ & (bouts libres évasés ; le
  pied du & reste droit), ° agrandi (œil ouvert), virgule et guillemets ’ ‘ “ ” = le losange qui file en coin, flèches
  à pointe vive (`chevron-pointe`) ; accents aigu, grave, circonflexe, cédille : traits du ciseau. ß dessiné.
  `d5-signes.png` regardé.

## 13:00 — Contrôles et retours en arrière

- `out_valmont/structure.py` (mon script : nombre de points de chaque glyphe sur 13 graisses) : 0 glyphe instable.
- `check.py` : BOUT CACHÉ et MORCEAUX sur ß (le départ de la grande panse sortait de l'encre ; à partir de 70 u le bout
  de la grande panse touchait le pied évasé du fût : la contre-forme se fermait), FAUX POINT sur Q à 500 (la queue,
  avec le point en losange, ressemblait à un point au pied droit), FORME sur “ ” (les deux virgules-losanges se
  touchaient), REPÈRE i j (le losange dépassait le haut du point rond) et REPÈRE sur les elzéviriens.
  Corrections : ß — même axe pour les deux panses (comme le 3), une taille à bout libre évasé (`depart_c`, aussi pour le
  3), panse du haut plus large, bout de la grande panse à −108° ; la grande panse remonte de 1,6 à 2,5 u pour que son
  bout évasé ne passe pas sous le dépassement (mesuré). Q — queue plus couchée, qui file à droite (celle des
  inscriptions). Losange : même haut et même bas que le rond, plus large (même encre). “ ” : pas élargi. Elzéviriens
  posés sur les repères du bas de casse (0 1 2 : ligne – hauteur d'x ; 6 8 : jusqu'à la capitale ; 3 4 5 7 9 : de la
  hauteur d'x aux descendantes), dépassement des minuscules.
- `check.py bisse.json` → « OK — aucune alerte. » (13:07)

## 13:09 — Première construction : LIVRABLE

- `python3 faire.py bisse.json` (39 s) → LIVRABLE ; 58 lettres et chiffres redessinés (restent ceux de la base : o D 0 8,
  sans bout libre) ; `onum` (10) écrit par la construction.
- Regardé `out_bisse/epreuve.png` (en entier) : cohérent ; capitales de l'alphabet un peu serrées en ligne (normal pour
  un réglage texte, `rythme.py bisse.json 500` ne relève aucun côté de capitale hors plage sauf L F T Z J, ouverts).
  `epreuve-petit.png` : lisible à 14, 18, 24 px.
- `peek … grand-bdc.png` et `grand-cap.png` (toutes les lettres, fûts de 55 et 85 u) : rien qui se croise ni se décolle.
- `coherence.py bisse.json out_bisse/coherence.png 300,500` : chaque ligne de la charte tient.

## 13:11 — Les critères, sur la police construite

- Écrit `forge/out_valmont/criteres.py` (PIL + raqm : crénage et `onum` appliqués) → `out_bisse/criteres/c1…c4`,
  `mots-tests.png`.
- Vu sur c2 : RETOUR EN ARRIÈRE — en elzéviriens tabulaires, « 1908 » et « 10:00 » se lisaient « 1 908 », « 1 0:0 0 »
  (la forge donne aux variantes de chiffres la chasse tabulaire). Décision : `tabular_figures` false (chiffres
  proportionnels ; écart à la fiche, dit dans DESSIN et RAPPORT).
- Vu sur c4 et mots-tests : le · et les « : » paraissaient petits — le losange aplati (0,78 × 0,5) que j'avais pris pour
  régler l'alerte REPÈRE du i ne ressemblait plus à celui choisi au tour 1. Retour au losange montré (0,74 × 0,58), avec
  un alignement par le haut (i j), par le bas (. : ; ! ? tréma), au centre (·) ; virgule et apostrophes recalées.
  Trouvé au passage : le point-virgule avait gardé un point rond en haut (oubli du tour 1) → losange.
- `faire.py` de nouveau (13:13) → LIVRABLE ; critères et cohérence refaits et regardés : c1 VALMONT espacé propre aux
  trois graisses et en petit ; c2 texte lisible à côté de DejaVu Sans (plus étroit) ; c3 évasement visible à 520 et
  120 px, absent à 42 et 16 px ; c4 la ligne tient (15,6 corps en Medium).
- `epreuve.py … ponctuation.png` : points, virgules, apostrophes, ß, &, €, CHF en grand ; `peek … fleches.png` (pointe
  vive, 55 et 85 u) ; `peek … z-apres.png`.
- Vérifié dans le .ttf (fontTools) : aucun caractère demandé ne manque ; axe wght 300-500 ; instances Light, Regular,
  Medium ; fonctions calt et onum.

## 13:15 — Livraison

- `livraison/` : Bisse[wght].ttf et .woff2, page.html, `sources/` (bisse.json, bisse_recettes.py), `images/` (épreuve,
  épreuve en petit, cohérence, c1-c4, mots-tests, ponctuation, flèches, grand-bdc, grand-cap, z avant / après).
- `cadrage/DESSIN.md` (réponses citées et ce qu'elles changent, fiche et charte mises à jour, deux écarts à la fiche
  avec leur raison) ; `livraison/RAPPORT.md` (signatures, charte, contrôles, critères un par un, faiblesses, usage).
- 13:18 — brief final écrit dans bisse.json, `faire.py` relancé : LIVRABLE, épreuve identique au pixel ; police et sources recopiées dans `livraison/`. Fin du dessin (11:30-12:07 tour 1, 12:51-13:18 dessin).

## 13:54 — Retour de la personne : « le point aussi »

- Cité tel quel : « La police Bise a des arrondi vers l'intérieur c'est appliqué dans le plus par exemple mais pas dans
  le point mais pourquoi? Il faudrait aussi le faire justement c'est ca la consistance aussi ». La session a vérifié :
  point, virgule, point-virgule à arêtes droites ; « » sans évasement ni creux.
- Sauvegardes : `forge/out_valmont/Bisse-avant-signes.ttf`, `bisse_recettes.avant-signes.py`.
- Recettes : `_poly_creux` (polygone dont chaque côté est creusé) et `prof_point` (creux × largeur d'un bout évasé, la
  règle des coupes) → point losange creusé partout (i j tréma . : ; ! ? ·) ; virgule et apostrophes : même tête, queue
  aux flancs creusés, coupe en creux ; guillemets « » + ‹ › (ajoutés) et < > : `zig_c(…, perp=True)`, bras évasés et
  coupés en travers, pointe à plat ; & : pied du ciseau (`depart_c(…, pans=True)`, coupe gardée sur la ligne) ; @ : tête
  du fût du a ; ajoutés du même geste : \ | [ ] < > * _ ^. Revue des autres signes : + − = × # % / ( ) tirets ' " ! ?
  € flèches avaient déjà la coupe ; ° anneau fermé, sans bout. { } ~ non dessinés (hors du jeu demandé).
- Regardé en grand, fûts 55 et 85 (`out_valmont/s1-signes.png`, `s3-ascii.png`) et le point seul très grand
  (`s2-point.png`) : un losange aux côtés légèrement concaves (≈ 4 u sur un côté de 76 en Regular), pointes plus vives
  qu'avant mais pas une étoile ; propre aux deux graisses. `structure.py` : 0 glyphe instable ; `check.py` : aucune
  alerte.
- `faire.py bisse.json` (13:58) → LIVRABLE ; `coherence.py` refait ; critères et ponctuation refaits.
- `out_valmont/avant_apres.py` → `out_bisse/signes-avant-apres.png` (les deux .ttf, en grand Light et Medium, à 10 pt, et
  le point à 300 px) : à 10 pt le point reste un point, identique à l'œil ; en grand, le creux se voit.
- `livraison/` mise à jour (ttf, woff2, page, sources, images dont signes-avant-apres.png) ; DESSIN.md : ligne « signes
  et ponctuation » de la charte, écarts mis à jour, § 6 ; RAPPORT.md mis à jour.
