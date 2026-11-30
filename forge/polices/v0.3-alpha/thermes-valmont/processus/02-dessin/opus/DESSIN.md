# Dessin — Bisse, pour les Thermes de Valmont (Opus, claude-opus-5-5)

Le oui est donné (« oui, pars là-dessus ») : pas de tour 2. Voici la fiche et la charte mises à jour avec les réponses,
puis la police dessinée jusqu'à LIVRABLE. Le détail des contrôles et des critères est dans `livraison/RAPPORT.md`, le
déroulé dans `cadrage/LOG.md`.

## 1. Les réponses, citées, et ce qu'elles changent

| Réponse (telle quelle) | Ce qu'elle change dans le dessin |
|---|---|
| « O-Q1 … : B (entaille en courbe) » | Le fût reste droit et ne s'ouvre qu'à l'approche de ses bouts libres, par une courbe tangente (un congé), sur 1,5 trait. Réglages `evase_forme` courbe, `evase_long` 1,5. |
| « O-Q2 … : A (prudent) » | Chaque bord s'ouvre d'environ 1/7 du demi-trait (+ 1,5 u fixes pour le Light), coupe à peine creusée (5 % de la largeur du bout). `evase` 0,14, `evase0` 1,5, `creux` 0,05. Sur une courbe, 0,7 de cette ouverture (elle entre dans la contre-forme). |
| « O-Q3 … : B (romaines adoucies) » | Les largeurs des capitales à mi-chemin entre le rythme romain et des largeurs régulières : O, A, V, M, N un peu moins larges, L, E, F, T, S, B, P, R un peu plus. `capitales` adoucies. |
| « O-Q4 … : A (chevron, pointe à plat) — mais avec une pointe au bout » | Lu ainsi : la tête en chevron de A (deux traits du ciseau, leurs bouts libres évasés), mais les deux bras se rejoignent en VRAIE pointe au lieu d'un plat. Chaque bras est coupé le long de l'axe de la flèche : leurs bords extérieurs se rencontrent sur l'axe, en un angle droit. Seule pointe vive de la police (écart écrit dans la charte). J'ai envisagé une autre lecture — le chevron garde son plat et le fût le traverse en pointe — mais une pointe qui sort d'un plat fait deux têtes : je ne l'ai pas dessinée. `fleche` chevron-pointe ; image `livraison/images/fleches.png`. |
| « O-Q5 … : B (losange) » | Un losange de 1,48 × 1,16 fois le point rond (largeur × hauteur : la proportion montrée au tour 1), aligné par le haut sur le point du i et du j, par le bas sur la ligne pour . : ; ! ?, centré pour le ·. Partout : i j ä ö ü Ä Ö Ü ë ï ÿ . : ; ! ? ·, et la virgule et les apostrophes ’ ‘ “ ” en partent (le losange qui file en coin, pointe coupée à plat). |
| « O-OK … : oui (oui, pars là-dessus) — juste le z attention il y pas de lien entre les barres horizontales et la diagonale dans les coins » | Vu en grand (`livraison/images/z-avant.png`) : au coin, la barre finissait par une coupe verticale et la diagonale par une coupe horizontale — un petit bloc, un décrochement dans l'angle. Corrigé par une **jonction en onglet** : le bout de la barre est coupé le long du bord extérieur de la diagonale, une seule arête dans le coin. Sur z, Z et 7 ; le 2 et le 4 l'avaient déjà ; la même règle entre dans la charte pour toute barre qui rencontre une diagonale (`livraison/images/z-apres.png`). |
| (pas de nom choisi) | Bisse, le premier des trois noms. |

## 2. La fiche DA mise à jour

```
FICHE DA — Thermes de Valmont — Bisse

1. Projet          les Thermes de Valmont (1908 / 2026, Valais) : une police pour toute l'identité.
2. Usage           signalétique gravée (Medium), logo VALMONT espacé, brochure et menus 10-11 pt, site 14-18 px
                   → une police variable « texte » ; le titrage par le Light et l'interlettrage.
3. Mots            VALMONT, Thermes, Bassin extérieur, Hammam, Rückzugsraum, Mélèze, minimum, 34 °C, Cabine 12 ;
                   « 34 °C · Bassin extérieur → 07:00–22:00 ».
4. Personnalité    minéral, apaisé, lisible ; sobre, contemporain, la main du ciseau sans irrégularité.
6. DA              « L'entaille » : une linéale humaniste incise ; idée forte : chaque bout LIBRE de trait s'ouvre
                   et se coupe en creux, jamais une jonction ; intensité prudente (Q1 B, Q2 A).
7. Outil / base    le ciseau, dessiné comme un trait nouveau (`_trait_c`, `arc_c`, `courbe_c`) sur la base `sans`.
8. Signatures      1) bouts libres évasés et coupés en creux — fûts, bras, diagonales, courbes, chiffres, signes
                   2) pointes coupées à plat — A V W M N v w (et les pointes partagées des « »)
                   3) M aux jambages écartés, pointe du milieu sur la ligne
                   4) point en losange, virgule qui en part (Q5 B)
                   5) Q à longue queue couchée, l à pied (le crochet du t)
9. Réglages        hauteur d'x 520, capitales 700, ascendantes 750 ; trait constant ; graisses Light 300 (fût 55 u),
                   Regular 400 (70 u), Medium 500 (85 u), axe 300-500 ; capitales adoucies (Q3 B).
10. Formes         a deux étages, g simple, y queue droite, l à pied, I bâton, 1 à drapeau, R jambe droite, 4 fermé.
11. Contraintes    tout le jeu demandé est dessiné : é è ê à ç ä ö ü Ä Ö Ü ß, ° % & € CHF – — « » ' ’ :, flèches,
                   chiffres alignés (par défaut) et elzéviriens (fonction onum). Chiffres proportionnels (voir 3).
12. À éviter       Optima de pharmacie, capitale solennelle, géométrique, rondeurs « bien-être », évasement qui
                   devient empattement, accents et points qui disparaissent dans la vapeur.
13. Nom            Bisse.
```

## 3. Deux écarts à la fiche validée, et pourquoi

- **Rondes à trait constant** (la fiche disait « contraste faible, ≈ 0,9 en haut et en bas »). Dessiné et regardé
  (`forge/out_valmont/d1-contraste.png`) : il se voyait, mais il abaissait le haut de chaque ronde sous son repère
  (41 alertes REPÈRE et 3 ÉPAISSEUR à `check.py`). Le compenser demandait de déplacer le squelette de chaque courbe,
  et cassait la tangence calculée du s, du 2 et du 3. Il ne pouvait pas tenir sur toutes les rondes ; posé sur
  quelques-unes, il cassait la famille (règle 42). Je l'ai retiré : les rondes ont le trait des fûts, et la main du
  ciseau tient dans l'évasement et les coupes. Le code reste dans les recettes, inactif (`contraste_rondes` 1,0).
- **Chiffres proportionnels** (la fiche proposait « tabulaires par défaut »). La forge donne aux elzéviriens la chasse
  des chiffres alignés quand ceux-ci sont tabulaires : dans le texte de la brochure, « 1908 » et « 10:00 » se lisaient
  « 1 908 », « 1 0:0 0 » (vu sur l'image du critère 2, première version). Les deux usages demandés des chiffres — les
  lignes de signalétique, composées une fois, et le texte courant en elzéviriens — veulent des chiffres
  proportionnels. Les chiffres tabulaires ne serviraient qu'à des colonnes d'horaires sur le site ; s'il en faut, une
  fonction `tnum` s'ajoute comme `onum` (à faire sur la forge).

## 4. La charte, tenue partout (règle 42)

Planche : `livraison/images/coherence.png` (`python3 coherence.py bisse.json …`, Light 300 et Medium 500).

| Point | Décision | Lettres |
|---|---|---|
| fins des courbes ouvertes | évasées sur un angle fixe (28°), coupées en travers du trait, en léger creux, en haut comme en bas | a c e f g j r s t l C G J S 2 3 5 6 9 € ( ) ? @ & ß |
| têtes et pieds des fûts | bout LIBRE : évasé, coupe horizontale en creux ; bout JOINT : droit ; bout qui touche une panse : évasé vers l'extérieur seulement (pied du a, du b, du d ; tête du g, du p, du q) | b d h i k l m n p q u, B D E F H I K L N P R T U, 1 4, ! ' " |
| bras et barres | un bras posé sur une ligne garde ce bord droit et s'évase vers l'intérieur (haut du E F T Z 7, pied du L Z z 2, barres du t et du f sous la hauteur d'x) ; barres du milieu évasées des deux côtés | E F L T Z z t f G 2 4 5 7 – — - + = # € |
| angles intérieurs | vifs, tous, aucun congé | E F L T Z z 2 4 5 7 |
| jonction barre / diagonale | **en onglet** : la barre est coupée le long du bord extérieur de la diagonale, une seule arête (réponse sur le z) | z Z 7 2 4 |
| diagonales et pointes | droites ; bouts libres évasés comme les fûts ; pointes partagées coupées à plat (un plat d'environ un trait) | A V W M N X Y K k v w x y z / × # % |
| rondes | ovales droits, trait constant (écart au § 3) | o b d p q O Q D C G 0 6 8 9 |
| becs et crochets | un seul crochet, celui du t (l, j, f, J) ; le drapeau du 1 : une diagonale du ciseau coupée en travers | 1 f j t l J g |
| point et accents | losange (Q5 B) **aux quatre côtés creusés du creux des coupes** (creux × largeur d'un bout évasé, ≈ 4 u en Regular : un losange aux côtés légèrement concaves, pas une étoile ; à 10 pt il reste un point), aligné par le haut (i j), par le bas (. : ; ! ?), au centre (·) ; virgule et apostrophes : la même tête, une queue aux flancs creusés et à la coupe du ciseau ; aigu, grave, circonflexe, cédille : traits du ciseau | i j ä ö ü . , ; : ! ? · ’ ‘ “ ” ´ ` ^ ¸ |
| signes et ponctuation | **même question pour chaque signe : un bout libre prend la coupe** (évasé, creusé) ; une pointe partagée reste à plat ; un bout joint reste droit ; un anneau fermé n'a pas de bout. Guillemets « » ‹ › et < > : chaque bras s'évase et se coupe en creux, en travers, la pointe intérieure à plat comme celle du A. & : le pied et le bras. @ : la tête du fût du a et la fin du tour. ( ) / \ \| [ ] * _ ^ # % + − = × - – — ' " ! ? € : tous leurs bouts libres. | « » ‹ › < > & @ ( ) [ ] / \ \| * _ ^ # % + − = × - – — ' " € |
| flèches | fût du ciseau (queue évasée), centrées sur l'axe des chiffres, larges comme un M ; tête en chevron du ciseau à **pointe vive** | ← → ↑ ↓ |
| ° | un anneau rond, sans bout libre donc sans évasement, à 0,8 trait, plus grand qu'à l'ordinaire (œil ouvert de loin) | ° |
| chiffres elzéviriens | la même main ; 0 1 2 de la ligne à la hauteur d'x, 6 8 jusqu'à la capitale, 3 4 5 7 9 de la hauteur d'x aux descendantes ; trait du bas de casse | 0-9 .onum |

**Écarts, chacun avec sa raison :**
- le **l à pied** : en 10 pt, l, I et 1 doivent se distinguer, et l'empattement ajouté au I est refusé ;
- la **pointe vive des flèches** : la réponse à Q4 (une flèche doit pointer) ;
- la **longue queue du Q**, couchée : celle des inscriptions ; plus courte et plus raide, son bout évasé faisait une
  « forme de point » au pied droit (contrôle FAUX POINT) ;
- le **° et les anneaux du %** : un anneau fermé n'a pas de bout, il n'a donc pas de coupe ;
- les **guillemets et les chevrons < >** restent plus légers que les lettres (0,5 trait + 12 u pour « » ‹ ›) : deux
  pleins collés feraient un pavé (règle 1 ter) — mais ils portent le geste à leurs bouts ;
- **{ } et ~** ne sont pas dessinés : ils ne sont pas dans le jeu demandé, et leur double courbe est un dessin à part.
  (Les écarts du premier dessin — « » sans évasement, pied du & coupé droit — sont levés : voir le § 6.)

## 5. Ce qui a été dessiné

- **58 lettres et chiffres** dont la recette est redessinée (compte de `faire.py`) : toutes les minuscules sauf o, toutes les capitales
  sauf D, les chiffres 1 à 7 et 9. Restent celles de la base o, D, 0, 8 : ils n'ont aucun bout libre, et la charte
  n'y touche pas.
- En plus : ß, les dix elzéviriens, les quatre flèches, la ponctuation et les signes (! ? . , ; : · ’ ‘ “ ” ' " ( ) /
  + − = × # % @ & € ° – — - « » ‹ › \ | [ ] < > * _ ^) et les accents.
- Contrôles : `check.py` → « OK — aucune alerte » ; `faire.py bisse.json` → **LIVRABLE**.

## 6. Retour : « le point aussi » (13:54)

Cité tel quel : « La police Bise a des arrondi vers l'intérieur c'est appliqué dans le plus par exemple mais pas dans le
point mais pourquoi? Il faudrait aussi le faire justement c'est ca la consistance aussi ».

Elle a raison : les bouts de + − – — × = ' portaient la coupe creusée, le point, la virgule et les guillemets non. Ce
sont des bouts de trait comme les autres (règle 42). Corrigé sur toute la famille, dans `bisse_recettes.py` :
- **le point** (i j ä ö ü Ä Ö Ü . : ; ! ? ·) : le losange de Q5, chaque côté creusé du creux des coupes (`prof_point` :
  creux × largeur d'un bout évasé — le même calcul que la coupe d'un fût, donc proportionné au trait) ;
- **la virgule, le point-virgule, les apostrophes et guillemets anglais** ’ ‘ “ ” : la même tête, une queue aux flancs
  creusés, coupée en creux ;
- **les guillemets « »**, et **‹ ›** ajoutés : chaque bras évasé et coupé en creux, en travers (coupé parallèle à la
  pointe, il ferait un coin aigu), la pointe intérieure à plat ;
- **& et @** : le pied du & et la tête du fût du a de @ deviennent des bouts du ciseau (départ droit évasé, pour garder
  la coupe sur la ligne) ;
- **les signes passés en revue** : + − = × # % / ( ) - – — ' " ! ? € et les flèches avaient déjà la coupe ; ajoutés,
  du même geste : \ | [ ] < > * _ ^ ; le ° reste un anneau fermé.

Vu en grand, aux graisses 300 et 500 (`forge/out_valmont/s1-signes.png`, `s3-ascii.png`, `s2-point.png`), puis à 10 pt :
`livraison/images/signes-avant-apres.png`. En très grand, le point est un losange aux côtés légèrement concaves ; à
10 pt, il reste un point, identique à l'œil à celui d'avant. `check.py` : aucune alerte ; `faire.py` : LIVRABLE ;
`coherence.py` refait.
