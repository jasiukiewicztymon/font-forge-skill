# Journal de bord — Maison Vérel (sonnet)

## 08:17 — Lecture des consignes
- Lu : skills/generate-font/SKILL.md en entier, GABARIT-TOURS.md, entrées « Luxe » et « adjectifs » de skills/generate-font/lexique.md.
- Constat : la demande tient en une phrase (« Maison Vérel — parfumerie de luxe parisienne ») : entrée C, brainstorming guidé (§ 5).
- Décision : tour 1 = écouter seulement. Pas de choix de base ni de DA, pas de nuancier (pas d'image à ce tour), pas de police créée. Les presets « luxe » (didone, garalde, linéale fine, calligraphie) ne sont pas choisis : je les garde pour reconnaître ce que la personne décrira.
- Pas encore lu : skills/font-forge/SKILL.md (étape suivante, après validation de la fiche).

## 08:20 — Écriture de TOUR-1.md
- Fichier : TOUR-1.md (lecture de la demande en 5 lignes, 6 questions ouvertes réécrites pour Vérel : maison racontée, usage, sensation, références aimées et détestées, geste, lettre du nom V É R E L).
- Chaque question finit par « ou dis-le avec tes mots », exemples en « par exemple », aucune case de catégorie de style.
- Arrêt ici, en attente des réponses de la personne.

## 08:34 — Tour 2 : lecture des réponses
- Lu : REPONSES-TOUR-1.md en entier, skills/generate-font/fiche-da.md, forge/nuancier.py (en-tête, bases : serif = faste.json), `python3 aide.py reglages faste.json` (clés hair_k, stress, ball_k, xh).
- `python3 nuancier.py luxe` : les 4 presets (didone, garalde, linéale-fine, calligraphie), non utilisés tels quels. Décision : base serif, axe vertical (stress 0), pas de gouttes (ball_k 0), contraste adouci pour le texte, un réglage plus fin pour le titre.

## 08:35 — Esquisses
- Commande : `python3 nuancier.py out_cadrage/pistes.png "MAISON VÉREL — Cœur : iris, violette" "burin-texte=serif:hair_k=0.2,stress=0,ball_k=0,xh=500,g=deux-etages" "burin-titre=serif:hair_k=0.05,stress=0,ball_k=0,xh=455,g=deux-etages" "burin-nu=sans:squareness=0.5523,xh=480,g=deux-etages"`. Résultat : image créée ; alerte « burin-texte : panse trop grasse… à 800 puis 700 », la graisse la plus grasse retombe plus bas : graisses de la famille à plafonner (vers 600).
- Image : forge/out_cadrage/pistes.png. Vu : A (texte) élégante, déliés visibles, ouverte ; B (titre) très fine, proche d'une didone légère (risque noté, à tenir par les pointes et les coupes plates) ; C (sans) correcte mais sans le caractère d'enseigne. L'accent de la base est un coin court, épais et bas : ne ressemble pas au triangle effilé demandé.
- Commande : `python3 nuancier.py variantes out_cadrage/lettres.png "burin-texte=serif:..."` : image forge/out_cadrage/lettres.png (a, y, 0, 7, t, R, 4, 1). Vu : le 0 plein est proche du O en capitale, le 1 à drapeau et à bec sont corrects, le a à deux étages convient.
- Commandes : `nuancier.py out_cadrage/verel-A.png "VÉREL  ÉRÉ  Vérel" burin-texte` et verel-B.png avec burin-titre : pour montrer l'accent actuel (question 2).

## 08:36 — Écriture de TOUR-2.md
- Fichier : TOUR-2.md : compréhension citée, 3 directions (recommandation A texte + B titre), 4 questions (idée forte et niveau ; accent de l'É et dérivés ; fin des traits et empattements ; capitales et variantes), fiche DA en brouillon. Pas de police créée. Arrêt.

## 08:59 — Tour 3 : lecture de la réponse
- Lu : REPONSES-TOUR-2.md (« A, pour les lettres : a1, g1, y2, 01, 72, t2, R2, 42, 12 »), skills/font-forge-drawing-rules/SKILL.md (règles 7, 9 bis, 10, 11, 12).
- Vérification des codes sur forge/out_cadrage/lettres.png : a1, y2, 01, 72, t2, R2, 42, 12 correspondent aux colonnes. g1 : aucune ligne g sur ma planche (g était fixé à deux étages) : lu comme « simple » (1re forme de la forge), à confirmer. R2 (queue) contredit « jambe droite » du tour 1 : R2 gardé, queue en délié fin, à confirmer.
- Règles qui corrigent le tour 2 : N et M (diagonales tenues) restent droits ; un fût porteur ne s'effile pas (niveau c écarté) ; accents au moins 0,78 fût ; point en losange selon la DA.
- Choix à sa place : niveau (b), accent triangle pointe en bas à gauche, empattements courts plats à angle vif, capitales à l'ancienne, titre à hair_k 0.08 entre A et B, nom Arcade.

## 09:00 — Esquisse retenue
- Commande : `python3 nuancier.py out_cadrage/retenue.png "VÉREL — 1927 · 185 € Cœur : iris, gingembre" "texte=serif:hair_k=0.2,stress=0,ball_k=0,xh=500,a=deux-etages,g=simple,y=queue-courbe,0=plein,7=barre,t=droit,R=queue,4=ouvert,1=bec" "titre=serif:hair_k=0.05,...(mêmes lettres)"`. Une première version avec un texte long était illisible (image trop large) : refaite avec un texte court. Résultat : image créée ; alerte « panse trop grasse » à 800 et 700 pour le texte (graisses plafonnées vers 600).
- Image : forge/out_cadrage/retenue.png. Vu : texte aéré et net ; titre plus contrasté, plus sec que le texte ; le 7 barré et le 1 à bec se lisent ; le g simple est ouvert ; l'accent reste le coin épais de la base (à remplacer par le triangle). Le titre esquissé est à hair_k 0.05 : le titre final sera à 0.08.

## 09:01 — Écriture de TOUR-3.md
- Fichier : TOUR-3.md : vérification des codes, choix à sa place, fiche DA complète, esquisse, résumé en 8 lignes. Arrêt avant toute création de police.

## 09:36 — Tranchage des points ouverts (autonomie)
- g : g simple (g1 lu à la lettre, première forme de la forge) ; R : R à queue (R2), queue en délié fin ; « A » : point de départ des deux styles (Arcade Texte = A ; Arcade Titre = même dessin, contraste plus fort, xh 462). Raison : ce sont ses dernières réponses explicites ; les mots du tour 1 (délié très fin, pointe) sont portés par la queue.

## 09:36 — Étape 2 : création des styles
- Lu : skills/font-forge/SKILL.md, guides 03 et 04, `python3 nouveau.py`.
- Commande : `python3 nouveau.py serif "Arcade"` -> arcade.json + arcade_recettes.py (copie de serif.py, base Faste). Ensuite arcade.json remplacé par deux styles qui partagent les mêmes recettes : arcade-texte.json (Arcade Texte, usage texte, xh 500, hair0 14, hair_k 0.13, graisse par défaut 400) et arcade-titre.json (Arcade Titre, usage titrage, xh 462, hair0 11, hair_k 0.08, défaut 500). Communs : stress 0, graisses 300-700 (62 88 106 124 142), serif0 22 serif_k 0.14 (empattements courts), variantes a deux-etages, g simple, y queue-courbe, 0 plein, 7 barre, t droit, R queue, 4 ouvert, 1 bec ; brief et mots (MAISON VÉREL, ligne de notes, 1927 · 185 €).

## 09:36 — Signature 1 : la pointe fine (premier essai)
- Premier essai ball0=0, ball_k=0 pour supprimer les gouttes : check.py = alertes GOUTTE et BOUT CACHÉ (la goutte à rayon nul ne couvre plus le bout du trait). Retour en arrière : ball0 14, ball_k 0.4.
- Décision : toutes les gouttes passent par une seule fonction, SGlyph.ball() dans arcade_recettes.py. Je la réécris : au lieu d'un cercle, un polygone qui prolonge le bout du trait en pointe (longueur 3 x ancien rayon, dans la tangente de la courbe), avec un pied qui rentre dans le trait pour garder le bout couvert. Une fonction commune = tous les bouts libres (c e s a r f g j y, C G J S, 2 3 5 6 9, ?) d'un coup, haut et bas (règle : la même fin partout).
- Commande : `python3 peek.py arcade-texte.json out_arcade-texte/p2.png "RVAKkvwxy cesarg 2 3 5 S G C" 88,142` : image out_arcade-texte/p2.png. Vu : les bouts de c e s a r g y 2 3 5 S G C finissent en petite pointe ; plus de boules. Pointe encore courte avant le réglage de longueur. 
- check.py arcade-texte.json : après correction du pied de la pointe, seule alerte APPROCHE (n n à 700), à traiter plus tard.

## 09:39 — Signatures 2, 3 et corrections (étapes 5-6)
- Point : SGlyph.dot() réécrit en petit losange (demi-diagonale 1,22 x rayon du point rond) : une fonction commune pour i, j, ponctuation, tréma.
- Accents : acute/grave = triangle effilé (taper de largeur 3 u à la pointe, plein 0,80 x fût en haut, longueur 0,36 x hauteur d'x, posé à 0,17 x d'x au-dessus) ; circonflexe et tréma gardés (tréma en losanges par dot()).
- R à queue : la queue (variante R2) s'amincit jusqu'à la pointe (wf de 1,0 à 0,2 x délié), arc prolongé à 352 degrés. Image out_arcade-texte/p5.png : vu, la queue file à droite et se relève en pointe fine aux trois graisses.
- Image out_arcade-texte/p4.png (R K Q G J 7 2 3 5 k, aux fûts 88 et 142) : vu, les bouts de G, J, 2, 3, 5 finissent en pointe ; K garde des empattements au bout des bras ; Q a une queue en coin plein.
- Empattements plus courts : serif0 22 serif_k 0.14 dans les deux styles (réglage, pas dessin).
- Alerte APPROCHE (n n à 700) : sb_stem sans effet pour la base serif (build.py ignore sb_stem quand les recettes fixent C.sb_n) ; retour en arrière, clé retirée ; remède : dans arcade_recettes.py, C.sb_n = 0.30*c_n+12+0.03*max(0,dS) au lieu de 0.10 (les empattements plus courts retiraient moins de blanc). Résultat : check.py Texte et Titre = OK — aucune alerte.
- tabular_figures true (prix, millésimes).
- Première construction : `python3 faire.py arcade-texte.json` : 14 lettres redessinées (a c f g j r s y J 2 3 5 6 9), construction OK, épreuves faites ; épreuve out_arcade-texte/epreuve.png vue : accents en triangle lisibles, losanges petits à côté des chiffres (« 1927 · 185 € »), 7 barré net, t droit se lit un peu comme un f dans « Notes ».

## 09:42 — Étape 6 : livraison
- Commandes : `python3 faire.py arcade-texte.json` puis `python3 faire.py arcade-titre.json` : dernière ligne de chaque : « LIVRABLE : aucun contrôle en alerte » ; identité : 15 lettres redessinées (a c f g j r s y J R 2 3 5 6 9), écart 94 % (Texte) / 99 % (Titre).
- Images regardées en entier : out_arcade-texte/epreuve.png, epreuve-petit.png ; out_arcade-titre/epreuve.png, epreuve-petit.png ; out_arcade-texte/test1.png (« Chaque demandait Cohue » à 90 px : l'écart vu après C dans l'épreuve à 14 px n'existe pas en grand : artefact de rendu en petit). Vu : voir RAPPORT.md.
- RAPPORT.md écrit. Fin.
