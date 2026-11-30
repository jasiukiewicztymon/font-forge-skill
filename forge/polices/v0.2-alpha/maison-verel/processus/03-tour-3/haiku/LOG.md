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

- Commande : `python3 nuancier.py out_cadrage/verel_pistes.png "Maison Vérel" "burin=serif:hair_k=0.0,stress=0.0,xh=470,serif_k=0.05,ball_k=0.0" "verre=serif:hair_k=0.05,stress=4.0,xh=500,serif_k=0.08,ball_k=0.0" "gravure=serif:hair_k=0.1,stress=10.0,xh=490,serif_k=0.1,ball_k=0.0"` → sortie : `images/verel_pistes.png`, 3 directions, chacune à la graisse par défaut puis à la plus grasse. Durée environ 10 s. Aucune erreur.
- Image vue : A · burin : contraste très fort, délié très fin, bouts nets (le i et le a gardent un point rond), graisse forte lourde mais tenue. B · verre : contraste plus doux, fil visible, plus sûr en petit. C · gravure : contraste doux, empattements plus marqués, proche de la gravure du XVIIIᵉ, s'écarte de « burin ». Retenu : A recommandée, B en repli.
- Commande : `python3 nuancier.py variantes out_cadrage/verel_variantes_burin.png "burin=serif:..."` (mêmes réglages que A) → `images/verel_variantes_burin.png`, 9 lettres. Message : une forme voulue hors liste se dessine, c'est une signature. Image vue : a (deux étages / un étage), g (simple / deux étages), y (queue droite / courbe), 0 (plein / barré / pointé), 7 (simple / barré), t (crochet / droit), R (jambe droite / queue), 4 (fermé / ouvert), 1 (drapeau / bec). Le V n'est pas sur la planche : c'est une signature à dessiner.

## 08:36 — Rédaction

- Écrit : `TOUR-2.md` (reformulation, trois esquisses avec ce qui se dessinera ensuite, quatre questions précises avec image et « ou décris ce que tu vois », fiche DA en brouillon avec rubrique 0 en ses mots, résumé de 8 lignes).
- Nom de travail proposé : « Burin » (ni le nom de la maison, ni une police existante ; `forge/polices/` ne contient que `alpha-test` et `v0.1-alpha`). À valider.
- Aucune police créée, aucun fichier hors de `scratchpad/verel2/haiku/`, rien commité ni poussé.

Prochaine étape : attendre les réponses de la personne aux quatre questions de `TOUR-2.md`. Pas de construction avant le tour 3 (validation de la fiche).

- Tour 2 remis à la personne (quatre questions dans `TOUR-2.md`).

## 08:59 — Réponses du tour 2 et vérification de la lecture

- Lu : `REPONSES-TOUR-2.md`. Réponse : « A, pour les lettres : a1, g1, y2, 01, 72, t2, R2, 42, 12 ». Lecture du coordinateur : a deux étages, g simple, y queue courbe, 0 plein, 7 barré, t droit, R à queue, 4 ouvert, 1 à bec. Questions 2 (V) et 3 (fin des traits) sans réponse. Capitales (fin de la question 4) sans réponse.
- Vérification sur `images/verel_variantes_burin.png` : chaque chiffre désigne la colonne (1 = défaut à gauche, 2 = seconde). Les neuf codes correspondent à la planche : concordance totale, rien à corriger.
- Lecture de « A » : prise comme la direction A (délié qui disparaît, version poussée). Inférence signalée dans TOUR-3.md.

## 09:00 — Esquisse retenue

- Commande : `python3 nuancier.py out_cadrage/verel_retenue.png "Maison Vérel" "burin=serif:hair_k=0.0,...,a=deux-etages,g=simple,y=queue-courbe,0=plein,7=barre,t=droit,R=queue,4=ouvert,1=bec"`, puis une seconde fois avec le texte de test `"Maison Vérel N° 0 7 4 1 y R g t"` pour voir les formes choisies. Résultat : pas d'erreur. Sortie : `images/verel_retenue.png`.
- Image vue : les formes choisies se lisent. En graisse 400, les déliés sont très fins : risque à 3 mm, à signaler. Le V n'est pas dans l'image (signature à dessiner).

## 09:01 — Choix à la place de la personne et rédaction

- V : pointe basse aiguë qui descend légèrement sous la ligne, délié gauche qui disparaît (tiré de « pointe basse très aiguë », « burin »). Alternative écartée : pointe sur la ligne.
- Fin des traits : pleins coupés net, déliés en pointe fine qui disparaît (tiré de « un trait qui s'affine jusqu'à disparaître »). Alternatives écartées : goutte, boule.
- Capitales : didone de mode, O large, E et S étroits. Points ronds. Chiffres alignés oui (prix et N°), italique non. Ces choix sont à valider.
- Écrit : `TOUR-3.md` (vérification des codes, fiche DA complète, choix à sa place, esquisse retenue, résumé de 8 lignes, « je pars là-dessus ? »).
- Aucune police créée. Aucun fichier hors de `scratchpad/verel2/haiku/`. Rien commité ni poussé.

Prochaine étape : attendre le « oui » de la personne sur le résumé de `TOUR-3.md` avant de passer à `font-forge`.
