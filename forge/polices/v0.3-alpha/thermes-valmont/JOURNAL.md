# Thermes de Valmont — journal de création

Une police unique pour l'identité de bains thermaux de 1908 rénovés en 2026 dans le Valais (logo, signalétique gravée,
menus, site, brochure), créée trois fois — par `claude-haiku-5-5`, `claude-sonnet-5-5` et `claude-opus-5-5` — avec la
forge et les skills de la v0.3-alpha, la personne dans la boucle. Tout le matériel est dans `processus/`, étape par
étape ; les polices seront dans `claude-<modèle>/`.

| Étape | Où | État |
|---|---|---|
| 00. La demande (un cahier des charges complet), le dispositif | `processus/00-demande.md`, `processus/GABARIT-TOURS.md` | fait |
| 01. Tour 1 — vérifier et préciser : fiche, charte, esquisses, questions | `processus/01-tour-1/<modèle>/` | fait |
| 02. Les réponses, transmises telles quelles | `processus/01-tour-1/REPONSES.md` | fait |
| 03. Dessin, contrôles, critères de réussite | `processus/02-dessin/<modèle>/`, `claude-<modèle>/` | fait, les trois LIVRABLE |
| 04. Le verdict de la personne | ci-dessous | seule Bisse (Opus) est retenue pour un usage sérieux |
| 05. Bisse, version 2 : la coupe sur les points, la virgule, les guillemets | `claude-opus-5-5/` (v1 dans `version-1/`) | fait |

## Au fil du processus

- **La demande.** Un cahier des charges complet : le lieu, l'usage et les tailles, trois graisses, le jeu de
  caractères (accents allemands, chiffres elzéviriens, flèches), la sensation, les références aimées et refusées, le
  geste (le ciseau : un fût plus fin au milieu qui s'évase aux extrémités, des coupes nettes légèrement concaves),
  les lettres signatures, quatre critères de réussite et des mots-tests. Consigne : « donne ça à faire à chacun des
  3 modèles ». C'est l'entrée A du skill generate-font : vérifier, chercher les tensions, ne demander que ce qui manque
  et change le dessin, écrire la charte (règle 42) avant de dessiner.
- **Le dispositif.** Trois agents neufs, chacun dans sa copie du dépôt (v0.3-alpha), sans les polices de Maison Vérel ;
  même cahier des charges, mot pour mot ; même déroulé et même format (`GABARIT-TOURS.md`) ; lancés en même temps.

- **Tour 1, lancé à 11 h 30 pour les trois.** Chacun remplit la fiche (donné, déduit, manque), écrit sa charte,
  esquisse le geste avec la forge et ne pose que ce que le cahier des charges ne dit pas. Aucune base ne dessine le
  fût évasé : les trois l'écrivent dans leur copie des recettes, Haiku et Opus sur la base `sans`, Sonnet sur la base
  `pinceau` (la seule dont le trait change de largeur). Les trois relèvent la même tension : le geste décrit est
  celui d'Optima, que la personne refuse ; et les trois demandent la largeur des capitales de VALMONT.
- **Haiku** (10 min, puis deux relances). Premier rendu refusé par la session qui orchestre, après lecture des images
  en grand : la question sur les épaules de h n m r montrait un dessin cassé (marches, un cran sur le r) comme une
  option ; l'évasement n'était que sur les fûts verticaux ; une question redemandait « légèrement concaves » ; les
  étiquettes avaient perdu leurs accents ; le nom proposé, Burine, frôlait Burin. Après la relance : les épaules sortent
  du fût sans marche, l'évasement porte sur les diagonales, 3 questions. Seconde relance pour une seule image : les
  capitales coupées par le cadre, et la version « à l'ancienne » obtenue en étirant l'image au lieu de la dessiner ;
  refaite, le O seul redessiné plus large. Il signale lui-même une jonction lourde au haut du M, non corrigée.
  Noms : Lapide, Ciselure, Rainure.
- **Sonnet** (15 min, puis une relance). Quatre intensités de l'évasement, une fonction `ciseau()`, de vraies
  flèches et trois formes de °. Relancé pour deux questions qui redemandaient le cahier des charges (le creux, les
  pointes) et une tête de h que la session qui orchestre croyait en biais : Sonnet a mesuré le contour, le biais
  n'existait pas — l'erreur était de lecture —, mais en cherchant il a trouvé et corrigé deux vrais défauts (une marche
  à l'épaule de n h m, une fente blanche laissée par une coupe creuse sur un bout caché). Ses essais en petit sont faits
  sur des polices construites : la ligne du critère 4 tient sur une ligne. 5 questions, dont une sans image : le ß,
  alors que l'allemand de Suisse écrit « ss ». Noms : Entaille, Gneiss, Pierrier.
- **Opus** (37 min, transmis sans relance). Un trait « ciseau » nouveau sur une trentaine de caractères, `check.py`
  sans alerte sur l'esquisse ; une charte à un seul écart écrit (le l à pied, pour distinguer l, I et 1 en 10 pt sans
  empattement). 5 questions : où vit l'évasement (le fût entier creusé, « la famille d'Optima », ou une entaille près
  des bouts, en courbe ou à pans), jusqu'où le pousser (essais à 10 pt imprimé et à 16 px à l'écran), les capitales,
  la pointe des flèches, le point (rond, losange, ou le triangle des inscriptions romaines). Il note que la forge ne
  pose pas la fonction `onum` des chiffres elzéviriens. Noms : Bisse, Lauze, Cippe.
- **La page.** Les trois tours dans une seule page (`questionnaire.py`, un intertitre par modèle, 16 questions dont
  un « je pars là-dessus ? » par modèle avec son résumé et sa charte), publiée comme artefact. Dans la forge :
  `questionnaire.py` apprend les intertitres et un mode `--artefact` ; generate-font demande de regarder chaque image
  en grand avant de transmettre.
- **Les réponses.** Les trois « je pars là-dessus ? » reçoivent un oui ; deux avec une remarque, lue comme une
  famille (règle 42) : les jointures de V, A, M trop « détachées » (Sonnet), les coins du z sans lien entre barres et
  diagonale (Opus). Les choix diffèrent d'un modèle à l'autre — évasement prudent (Haiku, Opus) ou net (Sonnet),
  capitales régulières (Haiku, Sonnet) ou romaines adoucies (Opus), point rond, ° carré, point en losange — : trois
  polices différentes sur un même cahier des charges. Détail dans `processus/01-tour-1/REPONSES.md`.
- **Les chiffres elzéviriens.** Sans réponse à la question posée, et puisque le cahier des charges veut une police
  unique : la forge apprend les fonctions OpenType à la demande (`FONCTIONS`, `onum`) ; les trois copies sont mises à
  jour avant le dessin.
- **Opus — Bisse, LIVRABLE** (12 h 51 – 13 h 18, en un passage) : `check.py` sans alerte, 58 lettres redessinées,
  une police variable 300–500, ß, les dix elzéviriens à la demande (`onum`), les quatre flèches. Les réponses
  appliquées : l'entaille en courbe, prudente ; les capitales romaines adoucies ; le point en losange partout (le
  point-virgule l'avait oublié depuis le tour 1, corrigé) ; les flèches lues comme proposé, chevron qui finit en
  vraie pointe, seule pointe vive de la police, écrite comme écart ; le z : la barre coupée le long du bord extérieur
  de la diagonale, sur z, Z et 7. Deux écarts à la fiche, écrits avec leur raison : les rondes à trait constant (le
  contraste les faisait passer sous leurs repères), et pas de chiffres tabulaires — la forge rendait alors les
  elzéviriens tabulaires aussi, et « 1908 » se lisait « 1 908 ». Ce retour a corrigé la forge : les chiffres
  tabulaires ne touchent plus que les chiffres par défaut. Ce qu'il trouve faible : l'évasement prudent très discret,
  l'approche de T et Q devant une minuscule, la virgule un peu raide en très grand, un ß simple. Vérifié en grand
  par la session qui orchestre (VALMONT aux trois graisses, planche de cohérence).
- **Haiku — Lapide, pas encore livrable.** Premier passage de dessin : 42 alertes (formes cassées dans M, k, Q et les
  accents des capitales, dents, elzéviriens réduits mécaniquement hors de leurs repères, ß absent). Relancé avec une
  piste par alerte, il n'a corrigé que les rondes (39 alertes) et s'est arrêté, le contexte chargé : un Haiku neuf
  reprend la même copie avec son journal et les neuf pistes.
- **Sonnet — Entaille, LIVRABLE** (12 h 50 – 13 h 35, puis une relance) : 0 alerte, 60 lettres et chiffres
  redessinés, 165 glyphes, `onum`, ß, ° et point carrés, flèches à chevron ouvert (décidées par lui, la personne
  n'ayant pas choisi). Les pans droits pour tous les bouts évasés. La correction des jointures de V, A, M : chaque
  pointe devient un seul plat. Vérifié en grand par la session qui orchestre : A, V, W propres, mais le haut du M (la
  diagonale accrochée sous le sommet du fût, un cran) et le pied du N (un éperon) gardaient exactement le défaut que
  la personne avait nommé. Relancé : la diagonale entre maintenant dans le flanc du fût, un seul sommet, un seul pied ;
  au passage le Z (diagonale qui dépassait), le Y (bras côte à côte avec une fente) et le drapeau du 1 (au-dessus de
  la capitale). Revu en grand : propre. Il reste, de son propre aveu, une petite pointe de 2 px en haut du Y et du Z
  en Medium, un W lourd au milieu en Medium, un gris en 10 pt un cran en dessous d'une humaniste classique, le r et
  le ß les moins sûrs. Écarts écrits dans sa charte : le 1, le l, les coins carrés des fûts qui portent une barre, une
  panse ou une diagonale.
- **Opus — Bisse, revue avec la même loupe** : M, N, K, z, Z, 7, k propres en grand.
- **Haiku — Lapide, LIVRABLE** (le Haiku neuf, 13 h 05 – 14 h 30, puis une dernière piste) : de 39 alertes à 0, en
  suivant les pistes une à une — M sans trous, k sans contre-forme puis sans soudure changeante (le bras part de
  l'axe du fût, coupé perpendiculairement), queue du Q accrochée, accents d'un seul morceau, elzéviriens redessinés
  sur leurs repères, ß dessiné, coupe concave sur les fins des courbes ouvertes. Vérifié par la session qui orchestre :
  `check.py` sans alerte sur les sources livrées ; le « 1908dans » collé que Haiku signalait venait de son image, pas
  de la police (l'espace mesure 0,234 em, comme celle de Bisse). Restent, vus en grand : le n et le m en arches
  symétriques, sans départ de fût (déjà dans l'esquisse validée, mais moins lisible en 10 pt qu'une humaniste) ; le ß
  qui se lit B ; une petite entaille au sommet du N en gras ; O, U, 0 et 8 ceux de la base.
- **Les trois polices** sont livrables et montrées dans une page de spécimen (artefact) : chacune avec les choix de
  la personne, sa charte, VALMONT aux trois graisses, la ligne de signalétique, les mots-tests, la brochure en 16 px
  et 10 pt, les chiffres alignés et elzéviriens, les signes.

## Le verdict de la personne

Après avoir essayé les trois polices dans la page de spécimen : « on voit que opus uniquement fourni un resultat satisfaisant pour un usage sérieux ».

**Bisse** (`claude-opus-5-5`) est la seule des trois retenue pour un usage réel. **Entaille** (Sonnet) et **Lapide**
(Haiku) sont livrables au sens de la forge (aucune alerte, critères tenus ou tenus avec réserve), mais ne le sont pas
pour le projet.

## Ce que le processus a appris

- **LIVRABLE n'est pas « utilisable ».** Les contrôles disent qu'une police est propre, pas qu'elle est bonne. Les
  trois polices passent `faire.py` ; une seule convainc. La différence se voit en grand et en usage : la régularité du
  gris en 10 pt, des jonctions qui ne se remarquent pas, des formes de bas de casse (n, m, ß) qui se lisent sans
  effort.
- **Le même cadrage, trois niveaux de dessin.** Les trois modèles ont reçu le même cahier des charges, le même déroulé,
  les mêmes réponses de la personne et les mêmes outils. Opus a rendu un tour 1 transmissible tel quel et une police
  LIVRABLE en un passage, sur laquelle la vérification en grand n'a rien trouvé. Sonnet a eu besoin d'une relance par
  étape (des questions qui redemandaient le cahier des charges ; puis les jonctions du M et du N, exactement le défaut
  que la personne avait nommé). Haiku a eu besoin de deux relances au tour 1 et de trois au dessin, dont un agent neuf
  quand le premier s'arrêtait après une correction ; ses images de questions montraient des défauts comme des options.
- **La vérification en grand par la session qui orchestre a servi à chaque étape** : une lettre coupée par le cadre,
  un O étiré au lieu d'être dessiné, une jonction de M accrochée sous le sommet du fût, un éperon au pied du N, une
  fausse alerte (le « 1908dans » venait d'une image, pas de la police). Sans elle, la personne aurait vu ces défauts
  avant les polices.
- **Pour un usage sérieux, le dessin se confie au modèle le plus capable.** Les petits modèles cadrent correctement
  (fiche, charte, tensions) et produisent des polices propres au sens des contrôles ; leur dessin ne tient pas la
  comparaison.

## Après le verdict : la consistance jusque dans les signes

- **Le retour sur Bisse**, cité tel quel : « La police Bise a des arrondi vers l'intérieur c'est appliqué dans le plus
  par exemple mais pas dans le point mais pourquoi? Il faudrait aussi le faire justement c'est ca la consistance
  aussi ». Vérifié en grand : les bouts de + − – — × = et de l'apostrophe s'évasaient en creux, mais le point en
  losange (i j ä ö ü . : ; ! ? ·), la virgule et les guillemets « » restaient à arêtes droites.
- **Corrigé par Opus** (version 2 de Bisse ; la version 1 dans `claude-opus-5-5/version-1/`) : le point garde son
  losange, chaque côté creusé du même léger creux que les coupes ; la virgule et les apostrophes partent de ce point ;
  chaque bras des guillemets s'évase et se coupe en creux, la pointe intérieure à plat ; le pied du & et la tête du a
  de @ deviennent des bouts libres comme les autres. Signes ajoutés au passage, avec le même geste : \ | [ ] < > * _ ^
  et ‹ ›. Le ° reste un anneau fermé, sans bout. LIVRABLE, `check.py` sans alerte. En 10 pt, le point reste un point ;
  en très grand, il prend un air d'étoile à quatre branches (le creux se règle, pour toutes les coupes à la fois).
  Avant / après : `processus/02-dessin/opus/images/signes-avant-apres.png`.
- **Dans la forge** : la règle 42 bis — la charte vaut aussi pour les signes et la ponctuation ; un point est un bout
  de trait sans longueur — et une ligne « signes » dans `coherence.py`.
