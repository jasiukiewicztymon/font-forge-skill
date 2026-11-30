# Thermes de Valmont — Tour 1 : vérifier et préciser (Sonnet 5.5)

Entrée A du skill generate-font : le cahier des charges donne plus de cinq rubriques de la fiche. Je le vérifie, je cherche
les tensions, je ne redemande rien de ce qu'il dit, je pose cinq questions.

## 1. La fiche DA

```
FICHE DA — Thermes de Valmont — (nom de travail : Entaille)

0. Ses mots      : « taillée dans la pierre, sans faire monument historique » ; « minéral, apaisé, lisible » ; à éviter
                   « froid, ancien, spa générique (polices fines arrondies) » ; « le ciseau de tailleur de pierre. Le trait est
                   plus fin au milieu du fût et s'évase légèrement aux extrémités, comme une entaille. Les terminaisons sont
                   coupées net, légèrement concaves. Pas d'empattements ajoutés : c'est le trait lui-même qui s'ouvre. » (donné)
1. Projet        : bains thermaux de 1908 en Valais, rénovés en 2026 (granit, voûtes, béton lisse, mélèze, laiton). (donné)
2. Usage         : UNE police pour logo, signalétique gravée (capitales, 4 à 30 cm, de loin, dans la vapeur), menus et
                   brochure (10-11 pt, minuscules), site (14-18 px), numéros et températures. → les deux : texte ET titrage
                   dans une seule famille variable ; le gros de la police se juge donc à 10 pt, le geste à 30 cm. (donné)
3. Mots          : VALMONT, Thermes, Bassin extérieur, Hammam, Rückzugsraum, Mélèze, minimum, 34 °C, Cabine 12 ;
                   ligne type « 34 °C · Bassin extérieur → 07:00–22:00 ». (donné)
4. Personnalité  : minéral, apaisé, lisible. Curseurs (déduits) : sobre, plutôt technique que chaleureux (mais pas froid :
                   le laiton et le mélèze), classique-contemporain, entre géométrique et fait main (gravé), calme, léger-moyen
                   (Light en titre), plutôt large en capitales. (déduit de « minéral, apaisé » et de l'architecture de Zumthor)
5. Références    : aimé : inscriptions romaines taillées, capitales gravées des fontaines de village, Zumthor ;
                   détesté : « Optima de pharmacie », capitales romaines trop solennelles, sans-serif géométriques. (donné)
6. DA retenue    : « sans-empattement gravé » : une linéale ciselée, où le trait s'ouvre aux bouts. (déduit)
                   Écartées : la romaine à empattements (le cahier : pas d'empattements ajoutés) ; la linéale géométrique
                   (refusée) ; la linéale à plume plate type calame (le contraste qu'elle donne est celui de l'écriture,
                   pas de la pierre) ; l'humaniste « pharmacie » (arrondis, fûts évasés doux).
                   Idée forte : le fût plus fin au milieu, évasé aux deux bouts, bout coupé net légèrement concave — sur
                   TOUS les fûts, barres et jambes libres, et leurs échos (pointes de V A M plates, flèches, accents).
7. Outil / base  : un ciseau → trait de largeur variable le long de l'axe. La forge n'a pas de base qui le dessine (voir
                   directions.png : sans = fût constant, calame = biseaux d'écriture, course = ronds carrés). Base prise :
                   pinceau (seule base à largeur variable : g.forme, flow), dont je retire la tête en biais, les barres qui
                   montent et les fûts pleins : j'y dessine le ciseau (fonction `ciseau`, une forme fermée par fût).
8. Signatures    : 1) le fût ciselé : plus fin au milieu, évasé aux deux bouts, bout coupé net concave, sans empattement
                      — i l h b d p q n m r u k, H I N M, E F L T (barres), V A W (bras libres), 1 4 7
                   2) pointes coupées à plat, jamais aiguës (plat moyen, un demi-fût, décidé), M aux jambages écartés d'environ 3° (décidé) — V A M N W v w y, flèches
                   3) fin des courbes ouvertes coupée net et évasée comme un fût — c e s r a f g j t y, C G S J, 2 3 5 6 9
                   4) a et e ouverts, généreux ; g à un étage, simple — a e g (et c s)
                   5) le ° et les flèches dessinés pour l'enseigne — ° ← → ↑ ↓ et leurs voisins (€ % chiffres)
8 bis. Charte    : (voir § 2)
9. Réglages     : largeur : capitales entre régulières et romaines (Q4), minuscules larges ; hauteur d'x haute (520-530 :
                   10 pt à égalité avec une humaniste) ; contraste faible (haut et bas des rondes à 0,78 du plein) ;
                   graisses : 5 masters, Light ≈ 300, Regular 400, Medium ≈ 550 (la signalétique), max à mesurer
                   (`check.py --limite`) pour que les contre-formes tiennent dans la vapeur ; pente : non.
10. Formes       : a deux étages (déduit : « ouvert et généreux » ; un étage donnerait le géométrique refusé) ; g simple
                   (donné) ; y queue droite ; l à pied court (pas d'empattement) ; I bâton ; 1 à drapeau droit coupé net ;
                   0 ovale étroit sans barre ; points carrés (ciselés), droits ; hors planche : fût ciselé, V/A plats, °, flèches.
11. Contraintes  : donné : é è ê à ç ä ö ü ß, chiffres alignés ET elzéviriens, ° % & € CHF – — « » ' : ← → ↑ ↓.
                   La forge a déjà : ä ö ü é è ê à ç (assemblés), ° % & € « » ' : – —, chiffres alignés (option
                   `tabular_figures`), CHF (3 lettres).
                   MANQUE, à dessiner : ß (et pas de ẞ : la signalétique écrit SS) ; ← → ↑ ↓ (esquissés ici, à finir) ;
                   chiffres elzéviriens : 10 glyphes à dessiner ET une substitution `onum` que build.py ne pose pas
                   (il ne sait écrire que `liga`, `calt`, le crénage) → deux options, à trancher à la fin : livrer deux fichiers
                   (chiffres alignés par défaut / chiffres elzéviriens par défaut) tirés des mêmes sources ; pas de
                   modification du moteur. Pas d'espace fine insécable (U+202F) : 34 °C se compose avec l'espace insécable
                   U+00A0, qui existe. Pictogrammes : hors de la forge (elle dessine des lettres) ; la police donne les
                   numéros, le ° et les flèches.
                   Pas d'italique (donné : aucun).
12. À éviter     : le « Optima de pharmacie » (fût évasé arrondi, bouts en pointe douce), les capitales romaines solennelles,
                   les arrondis « bien-être », les pointes en flèche sur V et A, le gothique (coupes en cornes), le faux
                   « pierre » (bords rongés, texture : la forge ne fait pas d'effets).
13. Nom          : Entaille / Gneiss / Pierrier (au choix, voir § 6).
```

## 2. La charte (rubrique 8 bis, règle 42) — proposée, à tenir sur TOUS les caractères

| Point | Décision | Lettres qu'elle touche |
|---|---|---|
| fins des courbes ouvertes | coupées net, perpendiculaires à la courbe, évasées comme les bouts de fûts, même creux léger de coupe (≈ 0,07 fût) ; jamais en goutte, jamais en biais de pinceau | a c e f g j r s t y C G J S 2 3 5 6 9 |
| têtes et pieds des fûts | évasés, coupe horizontale, creux léger (≈ 0,07 fût : « légèrement concaves », décidé) ; ni empattement ni tête en biais ; les ascendantes (b d h k l) ont la même coupe symétrique (vérifié sur h : les deux coins du haut sont à 740,0) | b d h i k l m n p q r u, B D E F H I K L P R T U, 1 4 7 |
| barres | le bord extérieur reste droit (sur la ligne, sous la tête) et l'évasement ne se fait que vers l'intérieur ; une barre prise dans un fût n'évase pas son bout caché | E F L T H A e t f z Z 4 7 |
| angles intérieurs | vifs, tous (aucun congé) | E F L T Z z 2 4 5 7 |
| diagonales et pointes | pointes coupées à plat (plat moyen ≈ un demi-fût, décidé), jamais aiguës ; le bout libre d'une diagonale évasé et coupé à l'horizontale comme un fût ; M à jambages écartés d'environ 3° (décidé) | V A W M N v w y x k K X Y R 7 |
| rondes | cercle presque plein en capitales, ovale un peu carré en minuscules ; axe vertical ; contraste faible ; une ronde fermée n'évase pas (son flanc est plein) | o O Q C G D a b d e g p q s 0 6 8 9 |
| becs et crochets | un crochet (f g j t J) tourne puis file à plat et finit coupé net, comme les autres fins ; le 1 a un drapeau droit coupé net (écart : il faut l ≠ I ≠ 1) | f g j t J 1 |
| point et accents | point carré, droit, de la largeur du fût (rien de rond) ; accent aigu / grave = un trait ciselé évasé en haut, 0,78 fût ; circonflexe = chevron à pointe plate ; tréma = deux carrés | i j . : ; ! ? é è ê à ç ä ö ü |
| ° et flèches | l'anneau du ° et la tête des flèches suivent la même coupe plate : Q3 | ° ← → ↑ ↓ |
| chiffres | alignés (tabulaires) par défaut, elzéviriens en variante ; mêmes têtes et pieds de fûts que les lettres ; 0 ovale, sans barre | 0-9 |
| écarts | aucun, sauf le 1, le l et la barre du A | — |

Tu n'as offert aucune idée « si tu veux » : rien n'est posé sans être montré.

## 3. Tensions et ambiguïtés

1. **Le geste demandé est la formule d'Optima** (fût évasé) alors que « Optima de pharmacie » est exclu. Ce qui nous sépare : une
   coupe de bout plate et concave (Optima finit en pointe douce), des pointes plates, un contraste faible, des capitales
   moins arrondies. Le risque reste réel quand on pousse l'évasement : Q1, Q2.
2. **« On doit voir l'évasement en grand, il doit disparaître en petit »** et trois graisses : si l'évasement est une part du trait,
   il disparaît aussi en Light (les titres en grand) : je le fais donc en partie absolu (60 %), plus fort en proportion en
   Light, nul à 10 pt. Q1.
3. **Inscriptions romaines aimées / capitales romaines trop solennelles** : la solennité vient des proportions (O cercle,
   M large) autant que des empattements. Q4 (les largeurs) ; les pointes plates et le M écarté de 3° sont décidés (le cahier les dit).
4. **V et A « jamais aiguës pour éviter l'effet flèche » / quatre flèches demandées** : la tête de flèche doit être une famille
   cohérente avec V et A (pointe plate). Q3.
5. **Light en titres, Medium en signalétique** : la signalétique est en Medium (la gravure, la vapeur), où les contre-formes cèdent
   d'abord ; la graisse maximale se mesure, et le Medium n'est pas forcément le plus gras que le dessin supporte.
6. **« Chiffres alignés et elzéviriens »** : deux jeux, un seul par défaut. Je déduis alignés par défaut (horaires, tarifs,
   numéros de cabine) et elzéviriens en variante pour la brochure et les menus ; la forge ne pose pas la substitution :
   deux fichiers (voir Contraintes). Dis-le si tu veux l'inverse.
7. **ß demandé en Valais** (l'orthographe suisse l'écrit « ss ») : je ne le décide pas à ta place : c'est la question Q5 (sans image) ; pas de ẞ capital dans tous les cas.
8. **« a et e ouverts et généreux » + « g à un étage »** : a à deux étages déduit (un étage = le géométrique refusé), g simple.
9. **Pictogrammes** cités dans l'usage mais absents des caractères : je comprends numéros, ° et flèches seulement ; dessiner des
   pictogrammes n'est pas le métier de la forge.

## 4. Les esquisses (vraies images de la forge, dans `images/`)

| Image | Ce qu'elle montre |
|---|---|
| `images/directions.png` | trois bases de la forge (granit = sans, ciseau = calame, dalle = course) sur « VALMONT Thermes 34 °C » : aucune ne dessine le geste (fût constant, biseaux d'écriture, ronds carrés) ; elle justifie la base prise (contexte, pas une question) |
| `images/q1-evasement.png` | le geste en quatre intensités (aucun / discret 0,15 / net 0,30 / poussé 0,45), dans des polices CONSTRUITES (build.py) : VALMONT en Light et Thermes · Mélèze en Regular en grand ; à taille réelle, Hammam · Rückzugsraum · Mélèze · minimum, Bassin extérieur · Cabine 12, et la ligne du critère 4 `34 °C · Bassin extérieur → 07:00–22:00` (Regular et Medium) |
| `images/q2-coupe.png` | le pied du H et du n en gros plan, Medium : flancs raccordés en courbe À CÔTÉ des flancs à pans droits (règle 38), creux léger dans les deux |
| `images/q3-signes.png` | ° rond / carré / octogone ; flèches à chevron ouvert / à tête pleine tronquée, en grand et en petit |
| `images/q4-capitales.png` | VALMONT en capitales régulières / intermédiaires / romaines, en grand et en petit |
| `images/ecarte-pointes.png` | (écartée, pas dans la page) trois plats de pointe et trois écarts du M : les trois lignes se distinguaient à peine ; décidé : plat moyen, M à 3° |

Ce qu'elles ne montrent pas encore (dit dans la page) : les fins de courbes (c e s r g) sont celles de la base pinceau, pas
encore évasées ni concaves ; le a est à un étage dans l'esquisse ; les accents, le · et les chiffres (dont ceux de la ligne du
critère 4) sont ceux de la base, pas encore ciselés. La ligne du critère 4 compose bien sur une ligne : aucun signe ne manque
(· existe, → est esquissé, – existe, l'espace insécable aussi).
Rien de ce qui est montré n'est mal dessiné : j'ai écarté une coupe concave à 0,22 (cornes gothiques), une pointe de V à plat
large (deux bras qui ne se rejoignaient plus), un pied de L qui faisait une encoche, et une fente blanche à l'épaule du n et
du h (le creux de coupe d'un bout caché), vue sur les polices construites et corrigée.

## 5. Les cinq questions (page : `questions.html`, texte : `questions.json`)

Ce que le cahier dit est décidé, pas redemandé : creux léger au bout (« légèrement concaves »), pointes de V, A, M à plat de
largeur moyenne, M écarté d'environ 3°.

1. **Jusqu'où le trait s'évase-t-il ?** (A aucun, B discret, C net, D poussé) — `q1-evasement.png`.
2. **Le flanc du fût : une entaille douce, ou des plans taillés ?** (courbe ou pans droits) — `q2-coupe.png`.
3. **Le ° et les flèches ← → ↑ ↓** — `q3-signes.png`.
4. **VALMONT : capitales régulières ou romaines ?** — `q4-capitales.png`.
5. **Le ß, alors que l'allemand de Suisse écrit « ss »** : le dessiner pour la brochure, ou non (sans image).

Chaque question a ses réponses d'exemple et « ou dis-le avec tes mots ». Le test avant de poser : Q1 « C » donne des titres
ciselés, « A » une linéale sage ; Q2 change la silhouette de toutes les extrémités ; Q3 l'enseigne (° et quatre flèches) ;
Q4 la largeur de toutes les capitales ; Q5 un glyphe de plus ou de moins.

## 6. Résumé en 9 lignes

```
Entaille — pour les Thermes de Valmont, en texte ET titrage (une famille variable Light-Regular-Medium, sans italique).
DA : une linéale gravée, trait de ciseau (plus fin au milieu, évasé aux bouts) — plutôt que la romaine à empattements ou l'humaniste.
Outil : ciseau (largeur variable), base pinceau dont on retire le geste de pinceau.
Signatures : fût ciselé, bout coupé net à creux léger ; pointes plates moyennes (V A M W), M écarté de 3° ; fins de courbes coupées net ; a, e ouverts, g simple.
Charte : fins coupées net ; fûts évasés, sans empattement ; angles intérieurs vifs ; pointes plates — partout, sans exception (sauf 1, l, barre du A).
Proportions : hauteur d'x haute (≈ 520), contraste faible, capitales entre régulières et romaines (Q4) ; graisses 300-550 (max à mesurer).
Mots de test : VALMONT, Thermes, Bassin extérieur, Hammam, Rückzugsraum, Mélèze, minimum, 34 °C, Cabine 12.
À éviter : Optima de pharmacie, capitales solennelles, arrondis bien-être, pointes en flèche, gothique.
Je pars là-dessus ?
```

**Trois noms** (aucun n'est « Valmont », une marque ou une police de `forge/polices/`) : **Entaille** (la marque du ciseau),
**Gneiss** (la roche gris-granit du lieu), **Pierrier** (l'éboulis de pierres de la montagne). Je recommande Entaille.

**Je pars là-dessus ?** Réponds aux cinq questions (la page `questions.html`, ou en texte) ; si les réponses changent la fiche,
je la remets à jour au tour 2 ; sinon je dessine.

## 7. Relance — corrections après retour de l'orchestrateur

- Q2 réduite à la seule vraie question (le flanc) : le creux léger est décidé et dit ; montré en gros plan (pied du H et du n).
- Q3 (pointes) supprimée : plat moyen et M à environ 3° décidés, écrits dans la fiche et la charte ; l'image est gardée sous le nom `ecarte-pointes.png`.
- Le h de l'ancienne q2-coupe.png : ses deux coins du haut sont à la même hauteur (740,0 relevé sur le contour), la coupe est symétrique ; la charte écrit que les ascendantes ont la même coupe que les autres fûts. Le nouveau gros plan montre le pied, symétrique aussi.
- Essai en petit refait dans des polices construites, avec les vrais mots-tests accentués et la ligne du critère 4.
- Nouvelle Q5 sans image : le ß. Les questions sont renumérotées Q1 à Q5.
