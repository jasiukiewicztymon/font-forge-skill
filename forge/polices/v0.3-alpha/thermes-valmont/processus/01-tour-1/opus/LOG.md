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
