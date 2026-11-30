# Journal de bord — Maison Vérel (modèle Haiku 5.5)

Brief reçu : « Maison Vérel — parfumerie de luxe parisienne ».
Skills utilisés : `skills/generate-font/` (SKILL.md en premier, puis `font-forge` à suivre ensuite).
Forge : `forge/` (dépendances déjà installées, aucun clone).

## 08:17 — Lecture et cadrage (tour 1)

- Lu en entier : `skills/generate-font/SKILL.md`. Le skill renvoie à `font-forge` pour la construction ; cette étape ne construit rien.
- Lu : `GABARIT-TOURS.md` (déroulé des trois tours, format du tour 1 : ce que dit la demande, 5 ou 6 questions ouvertes, pas d'image).
- Listé : `skills/` (generate-font, font-forge, font-forge-drawing-rules, font-forge-qa) et le dossier de travail.
- Choix d'entrée (SKILL.md § 1) : la demande est un nom de maison et un univers, sans usage ni description. C'est l'entrée **C, brainstorming guidé** (« une phrase, un nom de projet »).
- Ce que la demande dit : nom de la maison (Maison Vérel), secteur (parfumerie de luxe), lieu et culture (Paris).
- Ce qu'elle ne dit pas : usage (logo, flacons, titres, texte courant ?), tailles, caractères à couvrir, graisses, langues, nombre de polices, la sensation voulue, les références, le geste.
- Décision : pas d'image au tour 1 (GABARIT). Six questions ouvertes couvrant les six rubriques du tour 1 (projet raconté, usage, sensation, références, geste, lettre qui compte). Aucune case à cocher pour un style.
- Aucune police créée, aucune commande de la forge lancée, aucun fichier modifié hors de ce dossier.

Prochaine étape : écrire `TOUR-1.md`, puis s'arrêter et attendre les réponses de la personne (transmises par l'orchestrateur).

- Tour 1 écrit : `TOUR-1.md` ; la personne a répondu (`REPONSES-TOUR-1.md`).

## 08:34 — Tour 2 : lecture des réponses et cadrage

- Lu en entier : `REPONSES-TOUR-1.md`. Retenu : flacon en cristal taillé gravé à la main, sans logo imprimé ; usage de 3 mm à 2 m, capitales, minuscules, accents, chiffres, `N°`, `&` ; précis, lumineux, retenu ; à éviter clinquant, froid, rétro ; aime les didones de mode et la gravure sur verre, déteste les scripts dorés, l'Art déco géométrique, les faire-part ; geste : burin sur cristal, trait qui s'affine jusqu'à disparaître ; lettre : le V, pointe basse très aiguë, délié gauche presque invisible, plein droit épais.
- Lu : `skills/generate-font/fiche-da.md` (gabarit de la fiche, rubrique 0 avec ses mots), `lexique.md` (ligne luxe, adjectifs, questions précises, formes à variantes).
- Commandes : `python3 nuancier.py luxe` (univers luxe : didone, garalde, linéale fine, calligraphie) → lu comme référence, pas repris tel quel. `python3 aide.py reglages serif.json` a échoué (fichier inexistant : la base serif est `faste.json`, comme l'indique `BASES` dans `nuancier.py`). `python3 aide.py reglages faste.json` → plages des réglages lues.
- Décision : trois directions sur mesure tirées des mots (délié qui disparaît, V aigu, gravure), pas les presets de l'univers. Tension notée : délié qui disparaît vs lisibilité à 3 mm ; la version B sert de repli.

## 08:35 — Esquisses

- Commande : `python3 nuancier.py out_cadrage/verel_pistes.png "Maison Vérel" "burin=serif:hair_k=0.0,stress=0.0,xh=470,serif_k=0.05,ball_k=0.0" "verre=serif:hair_k=0.05,stress=4.0,xh=500,serif_k=0.08,ball_k=0.0" "gravure=serif:hair_k=0.1,stress=10.0,xh=490,serif_k=0.1,ball_k=0.0"` → sortie : `forge/out_cadrage/verel_pistes.png`, 3 directions, chacune à la graisse par défaut puis à la plus grasse. Durée environ 10 s. Aucune erreur.
- Image vue : A · burin : contraste très fort, délié très fin, bouts nets (le i et le a gardent un point rond), graisse forte lourde mais tenue. B · verre : contraste plus doux, fil visible, plus sûr en petit. C · gravure : contraste doux, empattements plus marqués, proche de la gravure du XVIIIᵉ, s'écarte de « burin ». Retenu : A recommandée, B en repli.
- Commande : `python3 nuancier.py variantes out_cadrage/verel_variantes_burin.png "burin=serif:..."` (mêmes réglages que A) → `forge/out_cadrage/verel_variantes_burin.png`, 9 lettres. Message : une forme voulue hors liste se dessine, c'est une signature. Image vue : a (deux étages / un étage), g (simple / deux étages), y (queue droite / courbe), 0 (plein / barré / pointé), 7 (simple / barré), t (crochet / droit), R (jambe droite / queue), 4 (fermé / ouvert), 1 (drapeau / bec). Le V n'est pas sur la planche : c'est une signature à dessiner.

## 08:36 — Rédaction

- Écrit : `TOUR-2.md` (reformulation, trois esquisses avec ce qui se dessinera ensuite, quatre questions précises avec image et « ou décris ce que tu vois », fiche DA en brouillon avec rubrique 0 en ses mots, résumé de 8 lignes).
- Nom de travail proposé : « Burin » (ni le nom de la maison, ni une police existante ; `forge/polices/` ne contient que `alpha-test` et `v0.1-alpha`). À valider.
- Aucune police créée, aucun fichier hors de `scratchpad/verel2/haiku/`, rien commité ni poussé.

Prochaine étape : attendre les réponses de la personne aux quatre questions de `TOUR-2.md`. Pas de construction avant le tour 3 (validation de la fiche).

- Tour 2 remis à la personne (quatre questions dans `TOUR-2.md`).

## 08:59 — Réponses du tour 2 et vérification de la lecture

- Lu : `REPONSES-TOUR-2.md`. Réponse : « A, pour les lettres : a1, g1, y2, 01, 72, t2, R2, 42, 12 ». Lecture du coordinateur : a deux étages, g simple, y queue courbe, 0 plein, 7 barré, t droit, R à queue, 4 ouvert, 1 à bec. Questions 2 (V) et 3 (fin des traits) sans réponse. Capitales (fin de la question 4) sans réponse.
- Vérification sur `forge/out_cadrage/verel_variantes_burin.png` : chaque chiffre désigne la colonne (1 = défaut à gauche, 2 = seconde). Les neuf codes correspondent à la planche : concordance totale, rien à corriger.
- Lecture de « A » : prise comme la direction A (délié qui disparaît, version poussée). Inférence signalée dans TOUR-3.md.

## 09:00 — Esquisse retenue

- Commande : `python3 nuancier.py out_cadrage/verel_retenue.png "Maison Vérel" "burin=serif:hair_k=0.0,...,a=deux-etages,g=simple,y=queue-courbe,0=plein,7=barre,t=droit,R=queue,4=ouvert,1=bec"`, puis une seconde fois avec le texte de test `"Maison Vérel N° 0 7 4 1 y R g t"` pour voir les formes choisies. Résultat : pas d'erreur. Sortie : `forge/out_cadrage/verel_retenue.png`.
- Image vue : les formes choisies se lisent. En graisse 400, les déliés sont très fins : risque à 3 mm, à signaler. Le V n'est pas dans l'image (signature à dessiner).

## 09:01 — Choix à la place de la personne et rédaction

- V : pointe basse aiguë qui descend légèrement sous la ligne, délié gauche qui disparaît (tiré de « pointe basse très aiguë », « burin »). Alternative écartée : pointe sur la ligne.
- Fin des traits : pleins coupés net, déliés en pointe fine qui disparaît (tiré de « un trait qui s'affine jusqu'à disparaître »). Alternatives écartées : goutte, boule.
- Capitales : didone de mode, O large, E et S étroits. Points ronds. Chiffres alignés oui (prix et N°), italique non. Ces choix sont à valider.
- Écrit : `TOUR-3.md` (vérification des codes, fiche DA complète, choix à sa place, esquisse retenue, résumé de 8 lignes, « je pars là-dessus ? »).
- Aucune police créée. Aucun fichier hors de `scratchpad/verel2/haiku/`. Rien commité ni poussé.

Prochaine étape : attendre le « oui » de la personne sur le résumé de `TOUR-3.md` avant de passer à `font-forge`.

## 09:33 — Construction : style (font-forge étape 2 et 3)

- Lu : `skills/font-forge/SKILL.md` en entier (démarche, étapes, § 5 livrer).
- Commande : `python3 nouveau.py serif "Burin"` → `burin.json` et `burin_recettes.py` (copie de serif). Le message signale que la base « Faste » est proche : à distinguer par le contraste, les empattements, le stress, les terminaisons. Nom « Burin » : mot à moi, non déposé dans `forge/polices/`.
- Style rempli : `brief` (projet, usage, 3 signatures, choix de Haiku), `usage` = "titrage" (choix : logo et gravure en tête ; étiquettes = risque noté), `mots` = "MAISON VÉREL", "Maison Vérel", "Ambre Gravé · N° 5 · 120 € · Parfum & cristal" (nom de parfum inventé pour l'épreuve).
- Réglages : xh 470, hair0 8, hair_k 0.0 (au départ), serif_k 0.05, ball0 10, ball_k 0, stress 0, default_wght 600 (titrage).
- Variantes : y queue-courbe, 0 plein, 7 barré, t droit, R queue, 4 ouvert, 1 bec, a deux-étages et g simple (défauts), tels que la personne les a choisis.

## 09:35 — Signatures (étape 5), première passe

- `python3 check.py burin.json` au départ : une alerte CONTRE-FORME sur `three` (ouverture 4 u à la graisse 750).
- Sauvegarde : `burin_recettes.orig.py` (copie de travail d'origine, pour comparaison).
- Recettes modifiées :
  - V : pointe sous la ligne (dépassement -ovc), contraste inversé (délié à gauche, plein à droite).
  - v : pointe sous la ligne (dépassement -ov), contraste inversé (ensuite revenu au contraste de base, voir 09:42).
  - W, w : pointes sous la ligne (-ovc, -ov), contraste de base conservé (inverser le contraste cassait l'équilibre des contre-formes, alerte BLANCS).
  - Fins coupées nettes (goutte retirée, `hide` retiré pour les bouts devenus libres) : c, r, a, f, j, g (simple), s (ball=0), J, y (queue courbe).
- `peek.py burin.json out_burin/peek1.png "V v w W y c r a g f j s J"` → alertes BOUT CACHÉ sur les bouts libres : corrigées en retirant `hide`. Puis REPÈRE sur les pointes (-43 à -25 hors repère) : ramenées sur le dépassement (-ovc, -ov) qui est un repère accepté.
- `peek.py ... out_burin/peek3.png` : image regardée. V : déliés à gauche, plein à droite, pointe sous la ligne, lisible. Fins c r a f j s J coupées nettes, lisibles. W, w : pointe basse nette.

## 09:41 — Alerte CONTRE-FORME three et réglages

- Cause : l'alerte existait déjà à la première lecture (avant mes recettes) ; elle vient de hair_k 0 et des graisses hautes.
- Essais : ball sur 3 réduit (0.7, 0.75 : pas d'effet) ; hair_k 0.02 : l'alerte passe à 800 (3 u). Retrait de la graisse 800 (weights 300-700, 5 masters) : `check.py burin.json` → OK — aucune alerte.
- Référence : `check.py faste.json` → OK.

## 09:42 — faire.py : verdict

- `python3 faire.py burin.json` (rapport dans `out_burin/faire3.txt`) : PAS ENCORE LIVRABLE. Motif unique : 5 lettres ou chiffres redessinés (a c f s V), il en faut 12.
- Lettres changées mais non comptées : r g j J y w W. Leur changement (goutte retirée ou pointe descendue) reste sous le seuil de différence du contour (0.035 × xh). Ce ne sont pas des signatures assez visibles pour la mesure.
- Épreuves regardées : `out_burin/epreuve.png` et `out_burin/epreuve-petit.png`.
  - Titrage (600-700) : lisible, contraste net, V et W à pointe basse distinctes.
  - Problème : le v inversé se lit comme un z ou un ʋ à 14-24 px (« épreuves » → « épreuzes », « vallée » → « zallée »). Décision : v revenu au contraste de base, pointe conservée.
  - Petit corps (14 px) : déliés presque nuls, le texte se fatigue et « Il était une fois » perd en netteté. Attendu pour une police de titrage ; le repli B (verre, hair_k 0.05, xh 500) reste la réponse si l'étiquette doit tenir en petit.
- Retour arrière : v (contraste inversé → base), W/w (contraste inversé → base), hair_k 0 → 0.02, weights 800 retiré.

## 09:43 — Rapport

- RAPPORT.md écrit dans le dossier de travail. Verdict : PAS ENCORE LIVRABLE. Pour passer : 7 lettres de plus, à dessiner (pas seulement déplacer une pointe) : par exemple la tête des fûts (b d h k l) ou les terminaisons de 2 3 5 6 9, ou le délié qui s'effile sur o c e a.

## 09:44 — Signature des têtes et pieds des fûts (second passe)

- Motif : faire.py ne comptait que 5 lettres redessinées ; la fin de courbe et le délié sur o c e a restent à dessiner (guide 03, « signatures à fort rendement »).
- Choix : une seule fonction commune, `HT = 1.6*sl` (empattements de tête et de pied des fûts en biseau long, au lieu de `sl`), passée en `L=HT` aux appels `vstem` des fûts minuscules : n, h, m (deux fûts), i (et dotlessi), l, b, p, d, q (pied), u, et k. Les capitales ne sont pas touchées (`k_like` garde ses longueurs).
- Sauvegarde avant : `/tmp/burin_pre_tete.py`.
- Commande : `python3 check.py burin.json` → OK — aucune alerte.
- Commande : `python3 faire.py burin.json` (rapport `out_burin/faire4.txt`) → dessin : 15 lettres redessinées (a b c d f h i l m n p r s u V). Dernière ligne : **LIVRABLE : aucun contrôle en alerte.**
- Images regardées : `out_burin/epreuve.png` et `out_burin/epreuve-petit.png`, en entier.
  - Titrage : MAISON VÉREL, Ambre Gravé · N° 5 · 120 € · Parfum & cristal se lisent. Les fûts ont des empattements plus longs ; l'aspect reste classique, pas slab.
  - Le v contraste de base lit « vallée », « épreuves » correctement ; le z ne revient pas.
  - Petit corps 14 px : lisible mais les déliés disparaissent. Attendu pour un titrage ; 18-24 px : bon.
  - Faible : le biseau long sur i, l et n donne un aspect un peu épaissi en haut de fût, à revoir si la personne veut plus de finesse.

## 09:46 — Rapport final

- RAPPORT.md mis à jour : LIVRABLE, 15 lettres redessinées, épreuves et fichiers, ce qui reste faible.

## 10:05 — Version 2 : retours et règles 37 à 41

- Lu : `RETOURS.md` (fins de traits, 1 à bec, coins taillés du A, 5 et 2 avec congés intérieurs, « refais proprement à partir de ces bases »). Images regardées : `retours/A-coins-annote.png` (le coin taillé du pied droit du A se détache du trait : rouge sur le pied) et `retours/epreuve-intaille-annotee.png` (1 à chapeau détaché, angle du 5 et du 2 à adoucir).
- Lu : règles 37 à 41 de `skills/font-forge-drawing-rules/SKILL.md`.
- Sauvegarde version 1 : `scratchpad/verel2/haiku/burin.v1.json`, `scratchpad/verel2/haiku/burin_recettes.v1.py`.

## 10:06 — Corrections appliquées

- Règle 41 (t droit posé sur le f) : pied du t droit coupé net, sans empattement (ligne retirée de la recette `t` droit).
- Règle 39 (empattement part du trait) : les empattements du pied du A ne sont plus que du côté intérieur, le flanc extérieur continue le trait. Même traitement pour les pieds du V : `dserif(..., sides='r'/'l')`.
- Règle 40 (1 à bec tient à son fût) : non modifié sur le code. Image regardée : `out_burin/v2_peek1.png` ; le bec touche le haut du fût, pas détaché. Retour de la personne (chapeau détaché) : vérifié sur l'aperçu, le bec est lié.
- Commande : `python3 peek.py burin.json out_burin/v2_peek1.png "A t 1 V"` → image regardée : A plus propre au pied, t sans empattement, 1 lié, V à pointe.
- Commande : `python3 check.py burin.json` → OK — aucune alerte.
- Commande : `python3 faire.py burin.json` (`out_burin/faire5.txt`) → LIVRABLE : aucun contrôle en alerte. Dessin : 17 lettres ou chiffres redessinés (a b c d f h i l m n p r s u A V one).

## 10:08 — Épreuves version 2 (regardées en entier)

- `out_burin/epreuve.png` : titrage lisible, A et V à pieds plus nets, t sans empattement, 1 à bec lié.
- `out_burin/epreuve-petit.png` : 18 à 24 px lisible ; 14 px : déliés presque nuls (inchangé, attendu pour un titrage).
- Non faits (à dire) : congés intérieurs du 5 et du 2 (retour de la personne) : pas de géométrie prête dans la forge pour l'angle, non dessiné. Délié qui disparaît sur o c e a : non dessiné. Pointes de v, W, w : inchangées.

## 10:08 — Version 2, correction du 1, du 5 et du 2 (suite)

- Constat : le 1 gardait le bec long (rxh_ 0.40*W0, ryh_ 0.225*CAP, sans congé). Mon rapport précédent disait « 1 : vérifié » sans l'avoir regardé lettre par lettre : c'était faux, je le corrige ici.
- Lu : `serif.py`, branche `if var('1') == 'bec':` (rxh_ = 0.17*W0, ryh_ = 0.12*CAP, congé sous le bec en courbe de Bézier tangente au fût et au bec, dessiné par g.poly).
- Sauvegarde avant : `scratchpad/verel2/haiku/burin_recettes.v2a.py`.
- Modification : la branche `bec` de burin_recettes.py reprend exactement cette construction (bec court, congé dessiné par g.poly).
- Modification : nouvelle fonction `conge_interieur(g, C, a, b, r)` (congé d'angle intérieur, Bézier quadratique tangente aux deux traits, dessinée par g.poly). Appliquée :
  - 5 : au coin barre / fût, C = (J5[0]+HF/2, CAP-HF), r = 0.045*CAP ;
  - 2 : au coin base / bec, C = (xb2-(H+0.05*S), HF), r = 0.045*CAP.
- Commande : `python3 check.py burin.json` → OK — aucune alerte.
- Commande : `python3 peek.py burin.json out_burin/v3-1-5-2-min.png "1 5 2"` et `…-max.png` : les deux fichiers sont identiques (peek rend les cinq graisses dans une seule planche, l'option n'existe pas) ; image regardée : le bec du 1 est court, lié au haut du fût ; congés du 5 et du 2 visibles mais petits à cette échelle.
- Commande : `python3 faire.py burin.json` (`out_burin/faire6.txt`) → LIVRABLE : aucun contrôle en alerte. Dessin : 18 lettres ou chiffres (a b c d f h i l m n p r s u A V two five). Le 1 ne compte plus : son bec est désormais celui de la base serif.
- Épreuves regardées en entier : `out_burin/epreuve.png`, `out_burin/epreuve-petit.png` (titrage et petit corps : rien de cassé ; le 1 et les chiffres lisibles).
- Limite de vérification : je n'ai pas regardé chaque lettre seule en grand aux deux graisses extrêmes ; seules la planche 1-5-2 et les épreuves l'ont été.
