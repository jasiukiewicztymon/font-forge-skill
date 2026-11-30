# Bisse — rapport de livraison (Thermes de Valmont)

```
Police : Bisse — base sans de la forge (trait du ciseau dessiné dans les recettes) — wght 300-500
         instances nommées : Light 300, Regular 400 (défaut), Medium 500 — 176 glyphes, UPM 1000
Fichiers : Bisse[wght].ttf (140 ko), Bisse[wght].woff2 (54 ko), page.html (page d'essai autonome)
Sources : sources/bisse.json (le style), sources/bisse_recettes.py (les recettes)
Contrôles : check.py « OK — aucune alerte » ; faire.py LIVRABLE ; 58 lettres et chiffres redessinés
```

## Lecture du brief

Une seule police pour l'identité des Thermes de Valmont : signalétique gravée (capitales, Medium), logo VALMONT espacé,
brochure et menus en 10-11 pt, site en 14-18 px, températures et horaires. « Taillée dans la pierre, sans faire
monument historique » ; « minéral, apaisé, lisible » ; le ciseau : « le trait est plus fin au milieu du fût et
s'évase légèrement aux extrémités, comme une entaille ; les terminaisons sont coupées net, légèrement concaves ; pas
d'empattements ajoutés ». La direction, « l'entaille », a été cadrée au tour 1 (`cadrage/TOUR-1.md`) ; les réponses
de la personne et ce qu'elles changent sont dans `cadrage/DESSIN.md`.

## Les signatures

1. **Le trait du ciseau** : chaque bout LIBRE d'un trait s'ouvre près de sa fin (courbe tangente, sur 1,5 trait,
   d'environ 1/7 du demi-trait — réponses Q1 B et Q2 A, « prudent ») et se coupe en léger creux ; un bout qui entre
   dans un autre trait reste droit. Fûts b d h i k l m n p q u, B E F H I K L N P R T U ; bras et barres ; diagonales
   A K V W X Y k v w x y z ; courbes a c e f g j r s t C G J S ; chiffres 1 2 3 4 5 6 7 9 ; signes - – — + = # / × % ( )
   ? ! € @ ; accents ; flèches.
2. **Les pointes coupées à plat** (donné) : A V W M N v w, un plat d'environ un trait.
3. **Le M aux jambages écartés** (donné), pointe du milieu sur la ligne.
4. **Le point en losange** (réponse Q5 B), ses quatre côtés creusés du creux des coupes (retour de la personne :
   « c'est ça la consistance aussi ») : i j ä ö ü . : ; ! ? ·, et la virgule et les apostrophes qui en partent.
5. **Le Q à longue queue couchée** et le **l à pied** (le crochet du t).

Capitales « romaines adoucies » (réponse Q3 B) ; a à deux étages et e grand ouvert ; g simple (donné).

## La charte

Tenue sur toutes les lettres : `../processus/02-dessin/opus/images/coherence.png` (Light 300 et Medium 500, une ligne par point). Le détail est
dans `cadrage/DESSIN.md` § 4. En bref :
- fins des courbes évasées et coupées en travers, en creux ;
- bout libre évasé, bout joint droit ; un bout contre une panse ne s'évase que vers l'extérieur ;
- un bras posé sur une ligne s'évase vers l'intérieur ;
- angles intérieurs vifs ;
- jonction barre / diagonale en onglet (z Z 7 2 4 : la réponse sur le z) ;
- pointes à plat ;
- rondes ovales à trait constant ;
- un seul crochet ;
- point en losange aux côtés creusés ;
- signes et ponctuation : tout bout libre prend la coupe (« » ‹ › < > & @ ( ) [ ] / \ | * _ ^ # % + − = × tirets ' " ! ? €) ;
- flèches à pointe vive (réponse Q4).

Écarts écrits, chacun avec sa raison :
- le l à pied (l ≠ I sans empattement) ;
- la pointe vive des flèches (Q4) ;
- la queue longue du Q ;
- le ° et les anneaux du % : fermés, sans bout, donc sans coupe ;
- { } et ~ ne sont pas dessinés : hors du jeu demandé.
Les écarts du premier dessin (« » sans évasement, pied du & droit) sont levés depuis le retour sur le point.

**Deux écarts à la fiche validée** (raisons dans DESSIN.md § 3) :
- les rondes restent à trait constant : le contraste prévu à 0,9 abaissait chaque ronde sous son repère, il ne pouvait
  pas tenir sur toute la famille ;
- les chiffres sont proportionnels, pas tabulaires : la forge rend les elzéviriens tabulaires quand les alignés le
  sont, et en texte cela donnait « 1 908 ».

## Contrôles

- `python3 check.py bisse.json` → « OK — aucune alerte » (fidélité de l'interpolation, repères, contre-formes,
  bouts cachés, contacts, faux points, confusion l / I / 1 et 0 / O…).
- `python3 faire.py bisse.json` → **LIVRABLE**. Écart à la base : 95 % des lettres. Dessin : 58 lettres et chiffres
  redessinés. Restés ceux de la base : o, D, 0, 8, qui n'ont aucun bout libre.
- Mon script `forge/out_valmont/structure.py` : aucun glyphe ne change de nombre de points sur 13 graisses.
- Corrigés en route (voir LOG) :
  - un plantage de la fidélité (l'évasement des courbes changeait le nombre de points) ;
  - les repères des bras ;
  - la confusion l / I ;
  - les jonctions du z ;
  - le ß (contre-forme qui se fermait en gras, bout sous le dépassement) ;
  - un faux point au pied du Q ;
  - les guillemets anglais collés ;
  - le point-virgule, resté rond.

## Les critères de réussite, un par un

| # | Critère | Image | Verdict |
|---|---|---|---|
| 1 | « VALMONT gravé en capitales doit fonctionner sans retouche » | `../processus/02-dessin/opus/images/c1-valmont.png` | **Tenu.** Espacé à 0,18 corps, en Light, Regular, Medium, puis à 60, 30 et 16 px : rythme régulier sans crénage manuel ; A et V à plat, M écarté, évasement visible en grand. |
| 2 | « Le texte courant en 10 pt doit se lire aussi bien qu'une sans-serif humaniste classique » | `../processus/02-dessin/opus/images/c2-texte.png`, `../processus/02-dessin/opus/images/epreuve-petit.png` | **Tenu, avec une réserve.** Le paragraphe (français, allemand, horaires en elzéviriens) se lit en 10 pt et à 16 px, à côté de DejaVu Sans à la même hauteur d'x : contre-formes ouvertes, l ≠ I ≠ 1, accents et trémas nets. Bisse est plus étroite et plus claire que la référence, donc plus de texte à la ligne. La comparaison est visuelle : ce n'est pas un test de lecture. |
| 3 | « On doit voir l'évasement en grand, mais il doit disparaître visuellement en petit » | `../processus/02-dessin/opus/images/c3-evasement.png` | **Tenu.** À 520 et 120 px, le fût s'ouvre et le bout se creuse (Light et Medium) ; en 10 pt et à 16 px (agrandi ×6), plus rien : une linéale propre. L'intensité « prudente » choisie en est la raison. |
| 4 | « `34 °C · Bassin extérieur → 07:00–22:00` doit composer proprement sur une ligne » | `../processus/02-dessin/opus/images/c4-ligne.png` | **Tenu.** Une ligne de 15,6 corps en Medium. Le ° est large et ouvert, le · en losange, la flèche est centrée sur l'axe des chiffres et l'en dash se pose entre les chiffres. |

Signes et ponctuation, avant / après le retour « le point aussi », en grand et à 10 pt : `../processus/02-dessin/opus/images/signes-avant-apres.png`.
Mots-tests composés en Light, Regular et Medium, avec la ligne des signes demandés et les chiffres alignés puis
elzéviriens : `../processus/02-dessin/opus/images/mots-tests.png`. Ponctuation et ß en grand : `../processus/02-dessin/opus/images/ponctuation.png`. Flèches aux deux
graisses extrêmes : `../processus/02-dessin/opus/images/fleches.png`. Le z avant et après la jonction en onglet : `../processus/02-dessin/opus/images/z-avant.png`,
`../processus/02-dessin/opus/images/z-apres.png`.

## Regardé à l'œil

- Épreuve standard (`../processus/02-dessin/opus/images/epreuve.png`) en entier, aux trois graisses.
- Épreuve en petit (`../processus/02-dessin/opus/images/epreuve-petit.png`, 14 / 18 / 24 px).
- Toutes les lettres en grand aux graisses extrêmes (`../processus/02-dessin/opus/images/grand-bdc.png`, `../processus/02-dessin/opus/images/grand-cap.png`).
- La planche de cohérence.
- Les quatre images des critères.

## Ce qui reste faible

- **L'évasement est discret** (prudent, choix de la personne). En Light, aux titres, il se voit en très grand mais pas
  à 60 px. Le pousser revient à monter `evase` dans le style, sans redessiner.
- **Pas de contraste dans les rondes** (écart au § Charte) : en grand, O et o font un peu « linéale ».
- **L'approche** : T devant une minuscule (« Th » de Thermes), Q devant une minuscule (sa queue) et le côté droit du l
  à pied sont lâches (rythme.py : 1,33 à 1,50 le blanc de n n). Pour la signalétique en capitales, je conseille un
  interlettrage de +5 à +8 % : la police est réglée pour le texte.
- **La virgule et les apostrophes** sont des coins taillés aux flancs creusés : justes en texte, un peu raides en très
  grand.
- **Le point creusé** : en très grand, le losange aux côtés concaves prend un air d'étoile à quatre branches ; à 10 pt
  et à l'écran, il reste un point (`../processus/02-dessin/opus/images/signes-avant-apres.png`). Si on le trouve trop vif en très grand, c'est
  `creux` dans le style, pour toutes les coupes à la fois.
- Le **ß** est simple (la panse du 3 sous une arche) ; en Medium, son bout bas reste proche du fût.

## Usage

```css
@font-face { font-family: "Bisse"; src: url("Bisse[wght].woff2") format("woff2"); font-weight: 300 500; }
body   { font-family: "Bisse"; font-weight: 400; }                          /* Regular : texte */
h1     { font-weight: 300; }                                                /* Light : titres en grand */
.signe { font-weight: 500; text-transform: uppercase; letter-spacing: .06em; } /* Medium : signalétique */
.logo  { font-weight: 500; letter-spacing: .18em; }                          /* VALMONT espacé */
.texte { font-variant-numeric: oldstyle-nums; }                              /* chiffres elzéviriens (onum) */
```

Les chiffres alignés sont ceux par défaut ; les elzéviriens viennent avec `onum`, dans les navigateurs et les logiciels
de mise en page. Il n'y a pas d'axe de pente.

## Limites

- Pas de chiffres tabulaires (pas de `tnum`) : à ajouter au moteur de la forge, comme `onum`, si le site affiche des
  colonnes d'horaires.
- Pas de ẞ capitale : en Suisse on écrit « SS », et la signalétique en capitales n'en a pas besoin. Le ß minuscule est
  dessiné, comme demandé.
- Pas d'italique, pas d'axe de taille optique (un seul dessin pour 30 cm et 10 pt).
- Le jeu couvre le français et l'allemand (latin de base). La police porte les FORMES : la profondeur et le V de la
  gravure dans la pierre ou le laiton se règlent à la gravure.
- Le nom « Bisse » est à vérifier dans les catalogues de polices avant d'être figé.
