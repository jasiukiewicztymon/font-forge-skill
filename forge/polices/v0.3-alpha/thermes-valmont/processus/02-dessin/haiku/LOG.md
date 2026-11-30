# LOG — Thermes de Valmont — modèle Haiku 5.5

Copie de travail : `scratchpad/valmont/haiku/`. Rien n'est lu ni modifié dans `/home/user/font-forge-skill`.

**11:30** — Lecture de `cadrage/00-demande.md` (cahier, mot pour mot) et `cadrage/GABARIT-TOURS.md` (tour 1 : fiche DA,
tensions, esquisses faites avec la forge, 3 à 5 questions, résumé en 9 lignes, 3 noms, « je pars là-dessus ? »).

**11:30–11:31** — Lecture de `skills/generate-font/SKILL.md` (§ 2 écouter puis préciser, § 3 entrée A, § 6 esquisses propres,
§ 7 DA multiples, § 8 aller loin, § 11 passage à la forge), de `fiche-da.md` (rubrique 8 bis Charte), de `lexique.md`,
de `skills/font-forge-drawing-rules/SKILL.md` (règles 1 à 42, en particulier 1 ter, 3, 12, 15, 37 à 42), de `skills/font-forge/SKILL.md`
(démarche, bases, boucle peek / faire), et `python3 aide.py` dans `forge/`.
Décision : entrée A (la demande est détaillée). Le geste demandé (fût évasé, sans empattement) n'existe dans aucune base :
il faudra l'écrire dans une recette. Les DA candidates à montrer : garalde, géorgien, calame, et un burin sur mesure.

**11:31** — `check.py sans.json` : « OK — aucune alerte. » Le module `skia_pathops` manque, mais aucun fichier de la forge ne
l'importe (grep). Dépendances utiles présentes (fontmake, ufoLib2, numpy, brotli, uharfbuzz, PIL).

**11:31** — Inventaire des caractères (`aide.py glyphes` sur sans, faste, sillage-texte, encre, roseau) : présents : ä ö ü
Ä Ö Ü (composés), é è ê à ç, « », €, °, ', ’, :, %, &, –, —, & @ % # × (signes), CHF (capitales).
**Absents dans toutes les bases** : ß ; flèches ← → ↑ ↓ ; chiffres elzéviriens (aucune feature onum). À écrire dans
Contraintes et dans les tensions (fait).

**11:33** — `python3 nouveau.py sans "Ciseau"` : crée `forge/ciseau.json` et `forge/ciseau_recettes.py` (copie privée
des recettes). Nom de travail, à ne pas proposer.

**11:34** — Recherche d'une primitive de largeur variable : `pen.py` (Sk.move(x, y, w), Stroke avec `ws`) et `gestes.py`
(pinceau à largeur par nœud). Le burin n'existe pas dans la forge : je l'écris dans la recette de la copie, en surchargeant
`Glyph.stem` (fût : polygone à flanc profilé, coupes concaves), `Glyph.seg` (traits non horizontaux : trait à largeur variable,
bouts coupés comme avant) et `Glyph.dot` (point rond / carré / losange, variable GESTE_POINT). Paramètres par variables
d'environnement : GESTE_MID (largeur au milieu / au bout), GESTE_EXP (forme), GESTE_CC (concavité), GESTE_POINT.
Les barres horizontales restent d'épaisseur constante (seul le fût et les diagonales portent le geste).

**11:35** — `peek.py ciseau.json out_ciseau/geste-1.png "I l H n V A M E L"` : première image. Erreur de débordement
(`OverflowError`) : la lettre M explose (coordonnées ~1e13). Cause : `TL(s1)`, `BL`, etc. lisent `st.corners[0..3]`, et mon
stem renvoyait un polygone à 30 points. Correction : le contour complet est ajouté à `g.lines`, et l'objet renvoyé porte
les 4 coins `[BD, HD, HG, BG]` et `xat()`. Les diagonales renvoient le `Line` du trait uniforme (pour `xat`), le contour
évasé est ajouté à part.

**11:36** — Après correction, peek : VALMONT, Thermes, I l H n V A M E L rendus. Vu : fûts évasés, bouts concaves
(visibles en zoom sur H), pointes des V A M coupées à plat. Problème vu : sur `n` et `h`, une marche à l'épaule (l'arche
part d'une largeur `w` alors que le fût est à `0,86–0,91 w` à cette hauteur) ; le `r` a une « bosse » au raccord.
Tentative : l'arche naît à la largeur du fût à sa hauteur (`w*profil(spring/X)`) ; `arc(..., w1=...)` est ignoré quand
l'arc est un ovale (pen.py, ligne ~169) : pas d'effet. Le défaut demeure (épaule plus marquée en poussé). Pas corrigé.
Décision : je montre ce défaut en question (Q2), je ne le présente pas comme une option propre.

**11:37** — `cadrage/gen_esquisses.sh` : prudent (MID 0,86 ; EXP 3 ; CC 0,04) et poussé (MID 0,70 ; EXP 2 ; CC 0,07),
sur VALMONT (3 graisses) et en petit (`Thermes 34°C` à 54/122, échelle 0,09). Vu, VALMONT : la version poussée se lit de
loin ; la prudente se voit aussi, mais moins. Petit : la poussée reste visible à 10 pt ; la prudente s'efface (critère 3).
Vu, VALMONT : le `L` a un petit cran au pied gauche (non corrigé, non décisif).

**11:38** — `nuancier.py ../cadrage/images/directions-valmont.png "VALMONT · Thermes · 34 °C" luxe:garalde londres:georgien
luxe:calligraphie "burin=sans:squareness=0.56,cap_ratio=1.0"` : 4 directions. Vu : garalde et géorgien ont des empattements
(contraire au brief) ; calame (bec plat) donne des pleins et des déliés à angle fixe, pas l'évasement ; burin = structure sans,
sans le geste (le nuancier ne dessine pas mes recettes). Gardé comme image de comparaison, pas comme preuve du geste.

**11:38** — Images de questions, générées par `gen_esquisses.sh` puis assemblées (PIL, labels) :
- `q1-evasement.png` (prudent/poussé, grand et petit) ;
- `q2-epaules-pousse.png` (hnmr, poussé : défaut connu) ;
- `q3-fins.png` (I H l : coupe droite / légère concave / marquée). Première version avec `c e r` : les coupes concaves
  n'apparaissaient que sur le `r` (les bouts courbes ne sont pas encore traités) ; refait sur les fûts seuls ;
- `q4-point.png` (point rond / carré / losange).
Vu sur chaque image : Q3 et Q4 lisibles ; Q2 montre bien le défaut ; Q1 correct.

**11:39** — `questions.json` (4 questions, images dans `cadrage/images/`) puis
`python3 forge/questionnaire.py cadrage/questions.json cadrage/questions.html` : « 4 questions, 799 ko ».

**11:40** — `cadrage/TOUR-1.md` : fiche DA (rubriques 0 à 13, charte 8 bis), 6 tensions, esquisses, questions, résumé en 9
lignes, 3 noms (Burine, Entaille, Cisèle ; vérifiés contre `forge/polices/`, 25 familles, aucune collision).

## Retour en arrière et ce qui n'est pas fait

- Rien n'a été construit en police entière : pas de `faire.py`, pas de `.ttf`, pas de `coherence.py`. C'est le tour 2 et plus.
- Le burin est une surcharge de `ciseau_recettes.py` (copie), pas une base. Une base du burin serait à écrire, après les réponses.
- Le raccord courbe de l'épaule (règle 38) n'est pas dessiné : à faire au tour 2, avec le choix de Q2.
- Les courbes ouvertes (c e s r f t y 2 3 5 6 9) n'ont pas de coupe concave : à faire après Q3.
- Les flèches, le ß et les chiffres elzéviriens sont à dessiner (absents de toutes les bases).
- `gen_esquisses.sh` lance les images avec les variables d'environnement ; les images ont été regardées une à une.

---

## Relance — 11:30 à 11:50, réponse aux sept points de l'orchestrateur

**11:41** — Lecture du retour. Plan : réécrire les épaules (arche et fût), étendre l'évasement aux courbes et aux diagonales, supprimer Q2 et Q3 au profit de décisions écrites, redessiner les étiquettes en DejaVu, refaire l'essai en petit avec espaces, vérifier le « I » qui dépasse, renommer.

**11:42** — `pen.py` : `arc` ignore `w1` pour un ovale (ligne 169). Contournement : `arc(..., wf=loi)`, qui fait varier la largeur selon l'angle. Premier essai : l'arche part à la largeur du fût, mais un bord fait une pointe vers l'extérieur (`_stem_geste` : les coupes des fûts utilisaient la largeur pleine aux bouts, au lieu de la largeur locale). Corrigé : les coupes prennent la largeur du fût à leur hauteur.

**11:45** — Décision sur l'épaule : le fût est le plus fin à la hauteur de l'arche (`WAIST_Y = spring`), l'arche part à cette épaisseur, puis s'épaissit vers le sommet comme un O. Les jambes s'arrêtent à la naissance de l'arche, la coupe est plate, et l'arche prolonge la jambe de 0,4 w pour cacher son début. Vu sur `hnmur` : plus de marche, plus de pointe, le `r` se raccorde. Un défaut restant : H (la barre pleine dépasse le fût le plus fin) ; noté.

**11:46** — Courbes et diagonales : `ring` (O) suit la même loi (fin sur les flancs, plein en haut et en bas). Les diagonales gardent l'évasement sur leur longueur et des pointes plates. Vu sur `O V A M` : O correct, V A M corrects. Les bouts ouverts des courbes (c e s) ne sont pas encore coupés concave : noté dans la charte comme non dessiné.

**11:47** — Q1 : prudente (84 %) contre poussée (52 %), images en grand et en petit (labels DejaVu). Q2 (remplace l'ancienne Q2 sur la pointe) : capitales régulières contre à l'ancienne, par mise à l'échelle horizontale (O 1,22, M 1,10, E 0,84, S 0,88, L 0,86 ; esquisse, épaisseurs gardées à quelques pour cent près). Q3 : point rond / carré / losange.

**11:48** — Étiquettes refaites avec `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf` (accents corrects). Essai en petit refait avec `space` entre les mots ; la flèche `→` et le `é` sont dessinés dans la copie (flèche : fût court et pointe coupée net ; é : e et un accent parallélogramme à 78 % du fût). Résultat vérifié : `critere4.png` lit « 34 °C · Bassin extérieur → 07:00–22:00 ». Le ß et les chiffres elzéviriens ne sont pas dessinés (indiqué).

**11:49** — `I` qui dépasse : c'est le `l` de la séquence `IHl` (ascendante asc 740 > cap 700, réglage de la base), pas le `I`. Voulu (réglage de la base), et l'image q3 est retirée. Non mesuré avec `peek --mesure` ; la hauteur des capitales est celle de `cap` dans le style.

**11:49** — Nom : « Burine » retiré (trop proche de « Burin », police de la forge). Proposés : Lapide, Ciselure, Rainure ; aucun n'est dans `forge/polices/`.

**11:50** — Suppression d'anciennes images refusée par une vérification de sécurité (`rm`) : fichiers obsolètes à supprimer par la personne, listés dans TOUR-1.md § 4. Aucune suppression faite ; ni `faire.py`, ni police entière.

**Relance 2 (11:44 à 11:49)** — `q2-largeurs.png` refait : (1) marge ajoutée au-dessus et en dessous : plus de capitales coupées ; (2) la version « à l'ancienne » est dessinée, pas étirée : le rayon du O est augmenté de 22 % dans la recette (`_ring_geste`, `GESTE_OLARGE`), le trait ne change pas ; M, L, E, S ne sont pas modifiés et ne sont pas montrés élargis ou resserrés ; (3) A et B à la même graisse (Regular, trait 72), VALMONT en grand et en petit (10 pt) ; (4) jonction haute du M vérifiée en zoom : la tache est réelle (le trait diagonal finit en pleine largeur sur le fût plein en haut), non corrigée. Question Q2 réécrite pour ne montrer que le O. `questions.html` regénéré.

## Dessin — 12:45 à 13:00

**12:48** — Réponses reçues (H-Q1 A, H-Q2 A, H-Q3 A, H-OK oui). Nom : Lapide (premier choix, non choisi par la personne). Copie `lapide.json` / `lapide_recettes.py` depuis l'esquisse, réglages prudents figés (MID 0,84 ; EXP 3 ; CC 0,05), point rond.
**12:49** — Premier `faire.py` : construit, 50 alertes ; `mots` mal formé (liste exigée) et slant 12 : corrigés.
**12:50** — Alertes ramenées à 36 : `l` à pied (variante), flèches ← ↑ ↓ ajoutées, accent é calé sur la hauteur des capitales, flèche → sur la hauteur d'x.
**12:51** — Chiffres elzéviriens (`FONCTIONS` onum) dessinés mécaniquement (ramenés à la hauteur d'x, descendants décalés) : +6 alertes REPÈRE/DENT, pas résolues.
**12:52** — Images : `critere1`, `critere2`, `critere3`, `critere4` faites depuis la police construite ; `coherence.png` lu : les lignes des fins de courbes, têtes, diagonales sont cohérentes en grand ; le c e s n'ont pas la coupe concave.
**12:53** — Livraison : ttf/woff2, sources, images, `RAPPORT.md`, `DESSIN.md`. Statut : NON LIVRABLE (42 alertes). Non fait : ß, bouts concaves des courbes, correction du M, jonctions des accents, DENT/BOUT.

**12:53–12:55 — Relance « Lapide » (check.py)** — Diagnostic : 39 alertes. Décision : rondes fermées à trait constant (ÉPAISSEUR réglée, voir DESSIN.md). Non fait : les points 1 à 6 et 8 à 9 de la liste (M, k, Q, accents, onum, ß, coupes concaves des courbes ouvertes). Les points non traités restent ouverts ; aucun n'est dit corrigé. Images des critères non refaites dans cette relance.

## Lapide — finition (relance orchestrée)

**13:05** — M : 2 trous à 500 (diagnostic : `diag/trous.py`, hors forge). Cause : la diagonale partait du coin EXTÉRIEUR du fût, sa
bordure recoupait le bord intérieur en un sliver de 1 u. Essai : diagonales partant du bord INTÉRIEUR (`zig([TR(s1), (WM/2,0), TL(s2)])`).
Trous disparus. Restait BLANCS (pied gauche rentre de -0,5°, effet de l'évasement du fût à 12 % de la hauteur). Décision : jambages
écartés de 12 u vers l'extérieur (consigne « jambages légèrement écartés »). Vu en grand à 50 et 92 : tient. M sans alerte.
**13:12** — k : contre-forme fermée à 500 (sliver entre le fût et le bras). Balayage de la hauteur de dessous du bras : 0,42 X ferme
les trois graisses (un morceau, aucun trou). Vu en grand : une pointe au sommet du bras en gras (au-dessus de la capitale), NON
corrigée (les tentatives de déplacer le point d'arrivée élargissent la lettre). SOUDURE k : persiste après essais (jambe, coupes).
**13:20** — Q : queue décollée. Le bas de la queue à la coupe perpendiculaire bouge avec la graisse (REPÈRE). Retenu : queue
prolongée jusqu'à la descendante (DSC), coupe horizontale, point de départ à 0,88 du rayon. Q sans alerte.
**13:25** — Accents : l'aigu et le circonflexe étaient des traits obliques à bouts horizontaux (îlots de 3 u² aux coins). Remplacés
par des polygones exacts (parallélogramme ; V à deux bras jointés à la pointe). Accent aigu des capitales et circonflexe : un morceau.
**État après ces corrections** : 20 alertes (au lieu de 39). Restent : BOUT CACHÉ (B D P R five), G (ouverture 7 u), DENT (K N Y four
four.onum v w), REPÈRE Y et des chiffres elzéviriens (onum), SOUDURE k. LIVRABLE : non.

**13:40–14:30 — suite de la finition Lapide (même session)**
- M : diagonales depuis les bords intérieurs ; jambages écartés de 12 u. Vu à 50 et 92 : OK.
- Y : largeur 1,00 WA (dent de la fourche supprimée). v : largeur 1,10 w. w : pied des bras à 0,30 (dents de sommet).
- N : diagonale ancrée au centre des fûts. 4 : barre à 0,30 CAP. G : barre descendue de 8 u (contre-forme du bas).
- Q : queue prolongée jusqu'à la descendante. Accents : aigu et circonflexe en polygones (un morceau).
- Chiffres elzéviriens : chaque chiffre ramené sur ses repères mesurés (plus de REPÈRE onum).
- K : bras à 0,30 CAP ; k : bras à 0,42 X. Le k et le K gardent un bras à 210 u, sans contre-forme fermée.
- B D P R five : bouts cachés rentrés dans le bord le plus étroit du fût (concavité de la charte) ; l'exposition restante est nulle.
- ß (0xDF) dessiné : fût du l, boucle haute refermée sur le fût, panse basse, barre de base ; REPÈRE corrigé.
- Coupe concave des fins de courbes ouvertes (c e s 2 3 5 6 9 a g j f t y C G J S) : cubique dont le milieu rentre de 0,05 du trait ;
  les bouts cachés ne changent pas. Vu en grand : c e s 2.
- Essais restants non réglés : SOUDURE k (une alerte). Essayé : arc et jambe en traits courbes, bras rentré dans le fût,
  bras à plusieurs hauteurs, coupe de la jambe changée. Une pointe au sommet du bras du k en gras (au-dessus de la capitale)
  reste visible en grand, non corrigée.
- Bilan : check.py = 1 alerte (SOUDURE k) ; faire.py = PAS ENCORE LIVRABLE. livraison/ NON mise à jour (règle : seulement si LIVRABLE).
- Images : out_lapide/epreuve.png et coherence.png régénérées ; à regarder en entier avant livraison.

**14:00–14:40 — SOUDURE k résolue, livraison**
- k : bras et jambe. Essais sans succès avant : jambe en trait courbe, bras en trait courbe, bras rentré, départ commun.
  Réussi : le bras part de l'AXE du fût (`diag(... 'c' ...)`), coupe de départ PERPENDICULAIRE à l'axe (une coupe horizontale
  dépassait du fût en petites pattes, vu en grand). Check : aucune alerte.
- faire.py : LIVRABLE (aucune alerte). Caractères ä ö ü Ä Ö Ü ß vérifiés dans le cmap.
- ß : boucle haute testée ouverte / fermée ; rendu final = B-like, signalé faible (pas un ß réussi).
- Images des critères dans out_lapide/criteres/ et livraison/images/ ; charte (coherence.png) refaite.
- livraison/ mise à jour (ttf, woff2, sources, images, RAPPORT.md).
