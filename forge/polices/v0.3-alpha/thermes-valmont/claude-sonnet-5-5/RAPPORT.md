# Entaille — rapport (Thermes de Valmont)

Police : **Entaille** — base pinceau (dont j'ai retiré le geste de pinceau) — une police variable, axe wght 300 (Light) – 400 (Regular, défaut) – 500 (Medium), 5 masters (fûts 58 / 68 / 78 / 88 / 98 u), 165 glyphes.
Fichiers : `Entaille[wght].ttf`, `Entaille[wght].woff2`, `sources/entaille.json` + `sources/entaille_recettes.py`.
**`python3 faire.py entaille.json` : LIVRABLE, 0 alerte de contrôle.** Identité : 60 lettres et chiffres redessinés (il en faut 12), écart à la base 98 %.
Graisse maximale que le dessin supporte : fût de 142 u ; le Medium est à 98 u (marge de 44 u).

## Lecture du brief et réponses de la personne

Cahier des charges lu comme une entrée A (rien redemandé de ce qu'il dit). Ses réponses, citées : S-Q1 **C (net)** ; S-Q2 **B (flancs à pans droits)** ;
S-Q3 **B (° carré)** ; S-Q4 **A (régulières)** ; S-Q5 **oui (dessine le ß)** ; S-OK « *juste fait des jointure car les lettres V, A, M sont trop comme
détachées* ». Flèches : pas de choix -> chevron ouvert à pointe plate (décidé, dit). Nom : Entaille. La fiche et la charte mises à jour avec ces réponses
sont dans `cadrage/DESSIN.md`.

## Signatures (avec les lettres qu'elles touchent)

1. **Le fût ciselé** : plus fin au milieu, évasé de 0,30 aux deux bouts (60 % en valeur absolue : relativement plus fort en Light), bout coupé net à pans
   droits et à creux léger (0,07 du fût), sans empattement — b d h i k l m n p q r u, B D E F H I K L P R T U, 1 4 7, barres de A E F H T Z z 4 5 7.
2. **Pointes jointes** (S-OK) : V A W M v w et le milieu de M finissent sur UN plat moyen (un demi-fût) ; chaque pointe est faite de deux bras à bouts coupés à
   l'horizontale et d'une pièce de jonction qui recouvre la couture (sans fente ni décrochement) ; N X x Y y K k Z z 7 4 : bras tenus aux deux bouts ou joints
   sur l'axe du trait rencontré ; M aux jambages écartés de 3°.
3. **Fins de courbes ouvertes** : une queue droite évasée à pans droits, coupée net — a c e f g j r s t y C G J S 2 3 5 6 9 ß, parenthèses.
4. a (deux étages) et e ouverts, g simple, ß (oui), l à pied court.
5. ° carré, point carré (i j . : ; ! ?), virgule = carré + queue à pans droits, flèches ← → ↑ ↓ à chevron plat, accents ciselés (aigu et grave = petit fût à pans droits ; circonflexe = chevron à pointe plate).
Chiffres : alignés (tabulaires) par défaut ; elzéviriens à la demande (`onum`, dix glyphes `*.onum` : 0 1 2 à la hauteur d'x, 6 8 qui montent, 3 4 5 7 9 qui descendent jusqu'à dsc/2).

## Charte (règle 42) et sa vérification

`python3 coherence.py entaille.json out_entaille/coherence.png` -> `../processus/02-dessin/sonnet/images/coherence.png` : 7 lignes, chacune tenue sur toutes ses lettres.
Écarts écrits : (a) le 1 (drapeau droit : l ≠ I ≠ 1), le l (pied court) ; (b) E F B D M N : la tête (et, pour E B D, le pied) du fût qui porte une barre, une panse ou une diagonale reste
carrée (M : les deux têtes ; N : tête gauche, pied droit) : la barre et le fût font un seul angle, un fût évasé y laissait une encoche (vue au gros plan) ; (c) un bout caché (dans un autre trait) ne s'évase pas ; (d) les rondes
fermées (o O 0…) n'ont pas d'évasement : leur flanc est plein.

## Les quatre critères de réussite, un par un (une image chacun, dans `../processus/02-dessin/sonnet/images/`)

1. **VALMONT gravé en capitales espacées, sans retouche** — `critere-1-valmont.png` (Light, Regular, Medium, espacement 0,20 em) : **tenu**. V A M à pointes jointes, L T N à pieds ciselés, O
   rond ; aucune lettre à retoucher à la main. (Réserve : les capitales sont dessinées avec les approches de la police ; l'espacement du logo se règle à la composition, comme annoncé.)
2. **Texte courant à 10 pt aussi lisible qu'une sans humaniste classique** — `critere-2-texte.png`, `critere-2-texte-agrandi.png` (Entaille Regular face à DejaVu Sans, 10 pt et 16 px, taille réelle) : **tenu avec réserve**.
   Le texte se lit sans effort, les a e ouverts et le g simple tiennent en petit ; mais le gris est un peu moins régulier que celui de la référence (le pied du l et du t, des approches de lettres rondes
   encore un peu lâches) et l'x de 520 est plus petit que celui de DejaVu. Je ne dis pas « aussi bien » : « proche, un cran en dessous ».
3. **L'évasement se voit en grand et disparaît en petit** — `critere-3-evasement.png` : **tenu**. À 330 px (Light et Medium) les pieds évasés et les coupes concaves se lisent ; à 10 pt, 16 px et 24 px
   (ligne du haut : Entaille, ligne du bas : sans de référence) on ne le distingue plus.
4. **`34 °C · Bassin extérieur → 07:00–22:00` sur une ligne** — `critere-4-ligne.png` : **tenu**. Une seule ligne de 16 à 90 px, chiffres alignés (tabulaires), ° carré, flèche à chevron plat, tiret demi-cadratin au milieu des chiffres ; la même ligne en chiffres elzéviriens (onum) en dessous. Le · est
   un carré droit plus petit que le point.
Les mots-tests sont composés dans `../processus/02-dessin/sonnet/images/mots-tests.png` (Light, Regular, Medium) : VALMONT, Thermes, Bassin extérieur, Hammam, Rückzugsraum, Mélèze, minimum, 34 °C, Cabine 12. Le jeu de caractères entier
est dans `../processus/02-dessin/sonnet/images/jeu-de-caracteres.png` (ä ö ü ß, chiffres alignés et elzéviriens, ° % & € CHF – — « » ' :, ← → ↑ ↓).

## Contrôles

`faire.py` : style, contrôles, identité, construction, épreuves, page d'essai : LIVRABLE. Alertes rencontrées en route et corrigées : CONFUSION l/I (-> l à pied), CONTRASTE (le contrôle attendait le délié de la base : réglé sur `thin_k`), PINCEAU
(`brush_max` 1,45 : l'évasement dépasse le pinceau), TRAIT (départs jointes déclarés), REPÈRE (sommets de a et s, chiffres elzéviriens posés sur dsc/2), POINTE et ÉQUILIBRE (hauteur des fins de courbes de 6, 9, 2 onum, S, c).
Ligatures et bout taillé de la base : retirés. Pas d'italique (le cahier n'en demande pas).

## Ce qui reste faible (dit honnêtement)

- Le gris du texte à 10 pt n'est pas encore celui d'une humaniste (critère 2) : approches, pied du l et du t, hauteur d'x à 520.
- Les fins de courbes (c e s r g) finissent par une queue droite à pans droits : au gros plan elles font un peu « bec » ; une coupe plus longue et plus plate serait plus calme. Le r a le bras le moins sûr.
- Le ß est lisible mais son esquisse (panse haute, panse basse ouverte) est la moins travaillée des lettres ; le Medium de M, W et A est lourd à l'intérieur (contre-formes étroites).
- Les accents sont de petits fûts évasés : justes mais sans finesse ; le ° (carré) est petit à 10 pt.
- Les flèches ont le même trait que les lettres mais leur tête est une petite pointe plate : en tout petit elles se lisent comme des flèches fines.
- Pas de crénage dessiné à la main : celui de la forge (optique) ; aucun test dans un logiciel de mise en page (seulement PIL/raqm : la fonction onum se vérifie, mais pas dans Word).

## Usage

Variable : `font-variation-settings: "wght" 300|400|500` ; chiffres elzéviriens : `font-variant-numeric: oldstyle-nums` (feature `onum`), alignés par défaut. Espace insécable U+00A0 pour « 34 °C » ; pas d'espace fine insécable (U+202F). Pas de ẞ capital, pas de pictogrammes.

## Relance : jonctions diagonale / fût

M (têtes) et N (pied droit, tête gauche) avaient un cran et un éperon : le fût qui porte la diagonale a maintenant un coin carré et la diagonale y entre par une coupe verticale (ou le long du flanc incliné pour le M). Règle 42 : tout bout joint de diagonale (K k y Y 4 Z z 7) est coupé sur l'axe du fût ou de la barre rejoints, rien ne dépasse ; les pointes V A W v w M sont des triangles de jonction. Vérifié en grand à 300 et 500.
