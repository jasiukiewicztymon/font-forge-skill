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
- Image : images/pistes.png. Vu : A (texte) élégante, déliés visibles, ouverte ; B (titre) très fine, proche d'une didone légère (risque noté, à tenir par les pointes et les coupes plates) ; C (sans) correcte mais sans le caractère d'enseigne. L'accent de la base est un coin court, épais et bas : ne ressemble pas au triangle effilé demandé.
- Commande : `python3 nuancier.py variantes out_cadrage/lettres.png "burin-texte=serif:..."` : image images/lettres.png (a, y, 0, 7, t, R, 4, 1). Vu : le 0 plein est proche du O en capitale, le 1 à drapeau et à bec sont corrects, le a à deux étages convient.
- Commandes : `nuancier.py out_cadrage/verel-A.png "VÉREL  ÉRÉ  Vérel" burin-texte` et verel-B.png avec burin-titre : pour montrer l'accent actuel (question 2).

## 08:36 — Écriture de TOUR-2.md
- Fichier : TOUR-2.md : compréhension citée, 3 directions (recommandation A texte + B titre), 4 questions (idée forte et niveau ; accent de l'É et dérivés ; fin des traits et empattements ; capitales et variantes), fiche DA en brouillon. Pas de police créée. Arrêt.

## 08:59 — Tour 3 : lecture de la réponse
- Lu : REPONSES-TOUR-2.md (« A, pour les lettres : a1, g1, y2, 01, 72, t2, R2, 42, 12 »), skills/font-forge-drawing-rules/SKILL.md (règles 7, 9 bis, 10, 11, 12).
- Vérification des codes sur images/lettres.png : a1, y2, 01, 72, t2, R2, 42, 12 correspondent aux colonnes. g1 : aucune ligne g sur ma planche (g était fixé à deux étages) : lu comme « simple » (1re forme de la forge), à confirmer. R2 (queue) contredit « jambe droite » du tour 1 : R2 gardé, queue en délié fin, à confirmer.
- Règles qui corrigent le tour 2 : N et M (diagonales tenues) restent droits ; un fût porteur ne s'effile pas (niveau c écarté) ; accents au moins 0,78 fût ; point en losange selon la DA.
- Choix à sa place : niveau (b), accent triangle pointe en bas à gauche, empattements courts plats à angle vif, capitales à l'ancienne, titre à hair_k 0.08 entre A et B, nom Arcade.

## 09:00 — Esquisse retenue
- Commande : `python3 nuancier.py out_cadrage/retenue.png "VÉREL — 1927 · 185 € Cœur : iris, gingembre" "texte=serif:hair_k=0.2,stress=0,ball_k=0,xh=500,a=deux-etages,g=simple,y=queue-courbe,0=plein,7=barre,t=droit,R=queue,4=ouvert,1=bec" "titre=serif:hair_k=0.05,...(mêmes lettres)"`. Une première version avec un texte long était illisible (image trop large) : refaite avec un texte court. Résultat : image créée ; alerte « panse trop grasse » à 800 et 700 pour le texte (graisses plafonnées vers 600).
- Image : images/retenue.png. Vu : texte aéré et net ; titre plus contrasté, plus sec que le texte ; le 7 barré et le 1 à bec se lisent ; le g simple est ouvert ; l'accent reste le coin épais de la base (à remplacer par le triangle). Le titre esquissé est à hair_k 0.05 : le titre final sera à 0.08.

## 09:01 — Écriture de TOUR-3.md
- Fichier : TOUR-3.md : vérification des codes, choix à sa place, fiche DA complète, esquisse, résumé en 8 lignes. Arrêt avant toute création de police.
