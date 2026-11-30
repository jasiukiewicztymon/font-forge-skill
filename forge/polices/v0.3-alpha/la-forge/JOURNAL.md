# La forge — journal de création de la police du projet

La police de `font-forge-skill` lui-même : son logo, son site, sa documentation, ses planches. Le cahier des charges
(`processus/00-demande.md`, copie de `cahiers-des-charges/la-forge.md`) a été écrit par la session qui orchestre, à la
demande de la personne, sans partir des polices déjà faites ; la personne l'a accepté (« okay »).

**Le dispositif.** Après le verdict sur les Thermes de Valmont (« on voit que opus uniquement fourni un resultat
satisfaisant pour un usage sérieux »), le dessin est confié à un seul modèle, `claude-opus-5-5`, neuf, dans sa propre
copie du dépôt à jour (règles jusqu'à 42 bis, `coherence.py` avec la ligne des signes, `FONCTIONS`), sans les polices
des versions précédentes. Pas de tour de questions : le cahier des charges est accepté ; le modèle écrit d'abord sa
fiche et sa charte, puis dessine.

| Étape | Où | État |
|---|---|---|
| 00. Le cahier des charges | `processus/00-demande.md` | fait |
| 01. Fiche DA, charte, deux esquisses | `processus/01-fiche/` (`FICHE.md`, images) | fait |
| 02. Dessin, contrôles, cinq critères | `processus/02-dessin/` (`LOG.md`, images), `claude-opus-5-5/` | fait : LIVRABLE |
| 03. Relecture en grand et retouches de la personne | `processus/03-relecture/`, ci-dessous | fait : LIVRABLE |
| 04. Hauteur des signes : les choix de la personne | `processus/04-hauteurs/` (`questions.json`, `REPONSES.md`, images) | fait : LIVRABLE |

## La police : Calque

`claude-opus-5-5/Calque[slnt,wght].ttf` et `.woff2` : police variable `wght` 300–700 et `slnt` 0 à −10°, 174
caractères, chiffres tabulaires par défaut (`pnum` à la demande, `case` pour un trait d'union relevé). Le nom vient du
papier calque des plans, où la pointe suit le gabarit posé dessous. Rapport : `claude-opus-5-5/RAPPORT.md` ; sources
pour la reconstruire : `claude-opus-5-5/sources/` (copier `calque.json` et `calque_recettes.py` dans `forge/`, puis
`python3 faire.py calque.json`). Les chemins `out_calque/…` cités dans `LOG.md` sont ceux de la copie de travail du
modèle, pas du dépôt.

**La direction.** Un « normographe humaniste » : la pointe ronde d'un stylo technique posée sur des squelettes de
linéale humaniste. Deux esquisses (`processus/01-fiche/images/esquisses-A-B.png`) : A, le normographe strict, faisait
dessin technique, presque police de code, et rapprochait « rn » de « m » ; B a été retenue.

**L'outil, écrit dans les recettes.** La base `sans` coupe ses bouts à plat ; le moteur n'a pas été touché. La pointe
ronde vit dans `calque_recettes.py` : le squelette est le chemin du centre de la pointe, tout bout libre finit en
demi-cercle, un bout posé sur un repère le touche, deux traits qui finissent au même centre font l'angle du stylo
(rond dehors, vif dedans), et une arche part de l'axe du fût en biais comme un second passage de stylo.

**La charte** (rubrique 8 bis de la fiche) tient sur la planche de cohérence, signes compris : la même fin de trait
partout, le point est l'empreinte de la pointe (un disque de diamètre w), la virgule part de l'empreinte. Un seul écart,
prévu par la règle 42 bis : le °, un anneau sans bout.

## Vérifiée par la session

Reconstruite deux fois depuis les sources, dans une forge propre tirée du dépôt : LIVRABLE, le même fichier. Jeu de
caractères contrôlé dans la table cmap : rien ne manque. Regardée en grand (logo à 400 px, jonctions de n m h r u b d
p q a g k en 300 et 700, signes, ponctuation, a c æ à 520 px). Les cinq critères tiennent, chacun avec son image dans
`processus/02-dessin/images/`.

## La relecture et les retouches

Trois défauts vus par la session en grand, et cinq retouches demandées par la personne en regardant la première
livraison, faits dans une seule passe. Avant et après, avec les repères : `processus/03-relecture/images/`.

| # | De qui | Ce qui a été dit | Ce qui a changé |
|---|---|---|---|
| 1 | session | le pied rond du fût du a dépasse entre les deux panses de æ | le fût part de la panse du a : plus de téton |
| 2 | session | en gras, la contre-forme du a devient une fente (99 u, 58 % du Regular) | la jonction haute monte avec la graisse : 119 u, 70 % |
| 3 | session | il manque une espace après » dans l'image du critère 5 | corrigé dans `planches.py` |
| 4 | personne | « le + dans le symbol plus ou moins devrait rester carré » | le + de ± est carré (373 × 373 u au Regular), le − de la même largeur ; ≤ ≥ reprennent le chevron de < |
| 5 | personne | « retravaille la virgule pour une courbe plus arrondu » | un seul arc régulier, repris par ; ’ ‘ “ ” |
| 6 | personne | « enlève le point du zéro » | le zéro reste étroit (444 u contre 672 pour O), sans point ; le cahier des charges note l'amendement |
| 7 | personne | « le - devrait être aligné sur le répère du milieu » | le trait d'union est centré à 265 u (la moitié de la hauteur d'x) partout ; un trait d'union relevé existe à la demande (`case`) |
| 8 | personne | « et le point du ; devrait être centré avec le - », « et la meme chose pour le : comme pour le ; convernant le point du haut », « les point du haut de ; et : devrait être placé juste au dessus de ce repère » | le bas du point haut est à 277 u à toutes les graisses |

Le message sur le point-virgule (8) se lisait de deux façons : la session a posé la question ; la personne a répondu
par la précision sur le repère du milieu. Les mots exacts sont aussi cités dans `processus/02-dessin/LOG.md` et dans le
rapport.

## Ce que le processus a appris

- **La virgule est une seule courbe** (ajout à la règle 9 bis) : un trait droit qui ne tourne qu'au bout se lit comme un
  petit j.
- **Un signe composé reprend ses signes tels quels** (règle 42 ter) : on réduit l'ensemble, jamais une branche seule.
- **La hauteur des signes est un choix, pas un détail.** Après les retouches 7 et 8, la personne a demandé : « le + - < :
  ; etc devrait être placé comment sur l'axe y? faudrait faire de recherche, créer un skill sur les différentes
  possibilitées et les places selons les règles existant, et si plusieur possibilitées existent demander à l'utilisateur
  ses préférences à chaque fois ». C'est l'étape 04.

## 04. La hauteur des signes

La demande a fait naître le skill `font-forge-signs` (recherche sourcée, mesures sur une quarantaine de polices) et
l'outil `forge/hauteurs.py`. Appliqué à Calque :

- **Ce qui n'a qu'une pratique, et que Calque ne tenait pas.** Les tirets – — étaient sur l'axe des chiffres, au-dessus
  du trait d'union, alors que les trois tirets partagent une hauteur dans 19 polices mesurées sur 20. Ce point est
  devenu une question (le trait d'union, lui, avait été placé par la personne).
- **Ce qui a plusieurs pratiques** : six questions, une image par option faite dans Calque elle-même
  (`hauteurs.py --viser`, script `processus/04-hauteurs/faire_options.py`). Les familles sont l'axe de + − = < >, les
  tirets, le point médian, les flèches, les parenthèses, les guillemets anglais et l'astérisque ; une septième
  question est libre.
- **Une information, donnée une seule fois** : toutes les polices mesurées posent le haut du point supérieur de « : »
  à la hauteur d'x. Le choix de la personne (juste au-dessus du milieu) est inhabituel : il est gardé tant qu'elle ne
  dit rien d'autre.
- **Comparaison** : `processus/04-hauteurs/planche-calque-et-inter.png` montre la même planche des contextes pour
  Calque et pour Inter, qui relève tout seul ses signes entre capitales et chiffres.

**Les réponses** (citées dans `processus/04-hauteurs/REPONSES.md`) : l'axe des signes mathématiques près des
minuscules (Q1 c), les trois tirets au milieu des minuscules (Q2 a), le reste comme avant. Appliquées par Opus dans
les recettes ; reconstruite depuis les sources du dépôt : LIVRABLE, le même fichier.

| Signes | Avant | Après |
|---|---|---|
| + − = × ÷ ± < > ≈ ≠ ~ | 350 | 292 (0,55 x) |
| ≤ ≥ | 350 | 291 |
| – — | 350 | 265 |
| - · | 265 | 265 |
| ← → ↑ ↓ | 350 | 350 |

- `hyphen.case` et la fonction `case` sont retirées (option « relevés seulement à la demande » non prise).
- Les flèches restent à 350 et ne partagent plus l'axe de + et − (lecture de Q4 signalée dans `REPONSES.md`).
- **Une conséquence à dire** : centrés plus bas, ± et ≤ ≥ passaient sous la ligne de base en gras. Opus les a réduits
  en entier (à 0,70 ; le + du ± reste carré), et ils paraissent nettement plus petits que + et <. L'autre solution
  admise (règle 42 ter) : les garder à leur taille, posés sur la ligne de base, un peu au-dessus de l'axe. La question
  est posée à la personne.
- Images : `processus/04-hauteurs/hauteurs-avant-apres.png` (avec les repères), planches avant et après.
