# Fiche DA — font-forge-skill — Calque

Entrée A du skill generate-font (cahier des charges détaillé, accepté par la personne : pas de tour de questions).
Chaque rubrique est marquée **donnée** (citée du cahier des charges, `cadrage/00-demande.md`), **déduite** (et de
quoi) ou **décidée** (par moi, sans personne pour répondre : avec la raison et l'option écartée).

```
FICHE DA — font-forge-skill — Calque

0. Ses mots        : (donnée) « laisser voir comment elle est faite (un squelette et un outil) sans avoir l'air d'une
                     démonstration technique ni d'une police de code » ; « précis, ouvert, artisanal, calme » ;
                     à éviter « la froideur d'une police technique, la "police de code", les clichés de l'IA (circuits,
                     néon, pixels, glitch), le faux fait-main » ; « La pointe ronde d'un stylo technique qui suit un
                     squelette. Le trait a la même épaisseur partout ; ses bouts gardent la forme de l'outil (un
                     demi-cercle, parce que la pointe est ronde). Là où un trait en rejoint un autre, il s'y pose comme
                     un second passage de stylo, sans congé ajouté. Les ouvertures sont larges, la hauteur d'x
                     généreuse. » ; « un point est l'empreinte de la pointe ».
1. Projet          : (donnée) l'identité de font-forge-skill, un atelier où des modèles dessinent des polices variables
                     par le code et publient tout, y compris ce qui a raté. Ton d'atelier.
2. Usage           : (donnée) titres 32–96 px, texte 16–18 px, légendes 13–14 px, noms de fichiers et commandes dans
                     les phrases (sans chasse fixe), logo « forge », étiquettes en capitales espacées 11–12 px, valeurs
                     chiffrées, citations en oblique.
                     → "usage": "texte" (décidée : la contrainte la plus dure est le 13–18 px et la lecture sans
                     ambiguïté des noms de fichiers ; les titres viennent du même dessin en Light 300, le logo en Bold
                     700). UNE police, pas deux styles (le brief dit « une police unique »). Écarté : un style titrage
                     à part, qui doublerait le travail et casserait l'unité demandée.
3. Mots            : (donnée) forge ; font-forge-skill ; Ce que le processus a appris ; faire.py ; coherence.py ;
                     v0.3-alpha ; wght 300–700 ; 42 règles ; Il1 0O rn m ; LIVRABLE ; ✓ 7/7 ; « je pars là-dessus ? » ;
                     0,234 em ; Œuvre · Île ; Lance python3 faire.py ville1.json dans forge/polices/v0.3-alpha/
4. Personnalité    : (donnée) précis, ouvert, artisanal, calme.
                     Curseurs (déduits des mots et des refus) : sobre ●●○○○ expressif (texte long : sobriété, une
                     signature forte quand même) ; chaleureux ●●○○○ technique (l'outil est technique, le dessin ne doit
                     pas l'être) ; classique ○●●○○ contemporain ; géométrique ○○●○○ fait main (fait À LA MAIN avec un
                     instrument : aucune irrégularité ajoutée) ; calme ●○○○○ énergique ; léger ○●●●● massif (300 à 700) ;
                     étroit ○○●○○ large (ouvert sans s'étaler : les noms de fichiers sont longs).
5. Références      : (donnée) aimé : l'écriture normalisée des plans d'architecte (normographe, pointe ronde le long d'un
                     gabarit), les carnets d'atelier annotés, les spécimens de fonderie qui montrent la fabrication,
                     les épures. Détesté : chasse fixe, géométrique à cercles parfaits, linéale neutre de start-up,
                     police qui « fait IA ».
6. DA retenue      : (décidée) « Normographe humaniste » : la pointe ronde du stylo technique, posée sur des squelettes
                     de linéale humaniste (ovales, arches qui partent du fût en biais, ouvertures larges).
                     Écartées : (a) le normographe strict (ISO 3098 : largeurs égales, ovales carrés, bouts à
                     l'horizontale) — c'est la « froideur d'une police technique » et le voisin de la police de code ;
                     montré en esquisse A pour le dire en image ; (b) la linéale arrondie géométrique (cercles + bouts
                     ronds) — « géométrique à cercles parfaits », et l'air enfantin des arrondies ; (c) l'épure poussée
                     (traits qui dépassent aux angles, squelette visible dans la lettre) — démonstration technique et
                     faux fait-main, illisible à 13 px ; la construction se montrera sur les PLANCHES (la forge sait
                     dessiner le squelette), pas dans la police.
                     Idée forte : UNE pointe ronde trace tout, et le squelette est le chemin de son CENTRE. Ce qui en
                     découle partout : bouts en demi-cercle tangents aux repères, angles extérieurs arrondis du rayon de
                     la pointe, angles intérieurs vifs, point = empreinte. Poussée jusqu'aux signes, flèches, coches,
                     accents, guillemets, virgule et au point du zéro ; jamais jusqu'au congé ou au piège à encre (refusés
                     par le brief : « sans congé ajouté »).
7. Outil / base    : (déduite du geste) plume ronde à trait constant → base `sans` (seule base ronde avec un axe de
                     pente et 700). Je m'en écarte par : la pointe ronde (la base coupe tous ses bouts à plat : il a
                     fallu l'écrire dans mes recettes, classe Glyph) ; des squelettes humanistes à la place des
                     géométriques (o ovale, O qui n'est plus un cercle, arches et panses en biais, a et e ouverts) ;
                     les lettres du brief (l, I, 1, 0, f) dessinées à la main de la police.
8. Signatures      : 1) Le bout de la pointe : tout bout libre est un demi-cercle de rayon w/2 ; sur un repère, il le
                        TOUCHE (le centre recule sur l'axe). — n h m u r i j l k b d p q t f a c e s g y v w x z,
                        toutes les capitales, tous les chiffres, tous les signes.
                     2) Le coin du stylo : deux traits qui finissent au même centre font un angle extérieur arrondi du
                        rayon de la pointe ; dedans, l'angle reste vif. — E F L T Z z 1 2 4 5 7 A V W M N v w x y k K X Y,
                        les flèches, ✓ ✗, < > et les chevrons.
                     3) Le second passage : une arche ou une panse part du fût EN BIAIS, son bout posé sur l'axe du fût,
                        et laisse dans la fourche un angle vif (ni tangence ni congé). — n h m r u b d p q a g, et les
                        panses des capitales B D P R qui viennent s'y poser à plat.
                     4) L'empreinte : le point est le disque de la pointe (diamètre w), et la virgule, l'apostrophe, les
                        guillemets anglais sont des traits courts de la même pointe. — i j ! ? . , ; : · … ’ ‘ “ ” ¨ ç
                        (le centre du 0 n'y est plus depuis la relecture : le zéro n'a plus de point).
                     5) Les lettres du brief, sans confusion : l à queue (le crochet du t), I à barres, 1 à drapeau,
                        0 plus étroit que O (sans point depuis la relecture), a à deux étages, g à un étage ouvert, _ bas et
                        long, - court (sur le repère du milieu des minuscules depuis la relecture).
8 bis. Charte       : (décidée, une décision par point, tenue sur TOUS les caractères qu'il touche — règles 42, 42 bis)
                     - fins des courbes ouvertes : le demi-cercle de la pointe, dans le prolongement de la courbe (jamais
                       une coupe), arrêtée là où l'ouverture reste large — c e s a f j r t y g J C G S 2 3 5 6 9 ? ( ) & @ $ ;
                     - têtes et pieds des fûts : le demi-cercle tangent au repère (le bout de la pointe touche la ligne) ;
                       idem pour les bouts des barres et des diagonales (E F T Z H A V…) ;
                     - angles intérieurs : vifs, tous (aucun congé, aucun piège à encre) ; angles extérieurs : arrondis
                       du rayon de la pointe, tous (E F L T Z z 2 4 5 7, pointes de v w A V W M N) ;
                     - diagonales et pointes : diagonales droites ; une pointe est la pointe qui tourne (dehors un
                       demi-cercle, dedans un angle vif), au même rayon partout ;
                     - rondes : ovales, axe vertical, trait constant ; jamais un cercle, sauf l'empreinte ;
                     - jonctions : le second passage (signature 3), partout où un trait en rejoint un autre ;
                     - becs, drapeaux, crochets : un crochet est un quart d'ovale fini par le demi-cercle (f j t l g J) ;
                       le drapeau du 1 est un trait droit posé au sommet du fût (coin rond) ;
                     - point et accents : le point = l'empreinte (disque de diamètre w, ni plus ni moins) ; accents =
                       traits courts de la même pointe, bouts ronds ; tréma = deux empreintes ; cédille = un trait de
                       la pointe ;
                     - ponctuation et signes : virgule, apostrophe, guillemets anglais = un trait court qui part de
                       l'empreinte ; « » = deux chevrons à pointe ronde ; + − × ÷ = ± ≈ ≠ ≤ ≥ < > – — - _ / \ | # * ~ ^
                       ← → ↑ ↓ ✓ ✗ : bouts ronds, trait des lettres ; ÷ porte deux empreintes.
                     - hauteurs des signes (réponses de la personne, skill font-forge-signs) : « Q1 — L'axe de
                       + − = < > × ÷ ± : c (près des minuscules) » → un seul axe à 0,55 x (292 u) pour + − = × ÷ ± < >
                       ≤ ≥ ≈ ≠ ~ ; « Q2 — Les tirets – et — : a (les trois au milieu des minuscules) » → - – — sur x/2
                       (265 u), une seule hauteur, sans forme relevée ; « Q3 — Le point médian · : a (au milieu des
                       minuscules (aujourd'hui)) » → · sur x/2 ; « Q4 — Les flèches ← → ↑ ↓ : a (au centre des
                       capitales, avec + et − (aujourd'hui)) » → flèches sur cap/2 (350 u) : elles ne partagent plus
                       l'axe de + et − ; « Q5 — Les parenthèses et les crochets : a (comme aujourd'hui) » ; « Q6 — Les
                       guillemets anglais et l'astérisque : guillemets-H (“ ” en haut de la capitale (aujourd'hui)),
                       etoile-haut (* en haut, appel de note (aujourd'hui)) ». Le point haut de : ; garde son bas à
                       277 u (demande antérieure). Un signe composé garde les proportions du signe qu'il contient :
                       ± et ≤ ≥ réduits en entier à 0,70 pour ne pas passer sous la ligne de base en gras.
                     Écarts : aucun prévu. Seule exception admise par la règle 42 bis : le ° (forme fermée, sans bout).
                     Tout autre écart trouvé en dessinant sera écrit ici avec sa raison.
9. Réglages        : (décidée) hauteur d'x 530 (« hauteur d'x généreuse » : la base est à 500) ; capitales 700 ;
                     ascendantes 750 (au-dessus des capitales : texte humaniste) ; descendantes −220 ; rondeur 0,57
                     (ovale à peine tendu ; 0,5523 = cercle, écarté) ; trait des capitales = trait des minuscules
                     (cap_ratio 1,0 : une seule pointe ; écarté 1,08 de la base) ; contraste nul (trait constant) ;
                     graisses 300–700 en 5 masters, la plus grasse à mesurer (`check.py --limite`) ; pente 0 à 10°
                     (axe slnt) — 10° distingue une citation sans crier (ISO 3098 penche à 15° : trop « dessin
                     technique », écarté).
10. Formes choisies : a deux étages ; g un étage, ouvert ; y queue droite (le crochet reste à j f t l g ; écarté :
                     la queue courbe, qui ajoute un crochet de plus dans les descendantes) ; l à queue (dessiné) ;
                     I à barres (dessiné) ; 1 à drapeau, sans pied ; 0 étroit (dessiné ; pointé jusqu'à la relecture, sans point ensuite) ; t à crochet ;
                     R à jambe droite ; 4 et 7 : à choisir sur esquisse ; points ronds (l'empreinte).
11. Contraintes    : (donnée) latin de base et français complet (é è ê ë à â ç î ï ô û ù ü ÿ œ æ et capitales,
                     « » ’ …), tout l'ASCII imprimable, − × ÷ ± ≈ ≠ ≤ ≥ ° · – —, ← → ↑ ↓, ✓ ✗ ; chiffres alignés et
                     tabulaires par défaut ; oblique sur le même dessin ; 300 à 700 en variable.
                     (décidée) l'espace fine insécable U+202F, pour la typographie française (« je pars là-dessus ? »).
12. À éviter       : l'air de police « arrondie » enfantine (le risque des bouts ronds) → squelettes humanistes,
                     angles intérieurs vifs, ovales tendus ; la police de code (chasse fixe, zéro barré, m étroit, i à
                     empattements) ; la géométrique à cercles ; le faux fait-main ; les confusions l I 1, 0 O, rn m, _ - ;
                     les pointes qui se bouchent en gras (v w M W).
13. Nom            : (décidée) Calque — le papier où la pointe suit le gabarit posé dessous. Ni « forge », ni une
                     police connue (vérifié par deux recherches web, non exhaustives), ni une police de la forge.
```

## Tensions du brief, et ce que je fais

- **Bouts ronds partout ↔ « précis »**. Les arrondies (bouts ronds + cercles) ont l'air mou ou enfantin. Ce qui garde la
  précision : la géométrie exacte (le demi-cercle touche le repère au lieu de le dépasser), les angles intérieurs
  vifs, les ovales tendus et non des cercles, des arches qui partent en biais.
- **Titres en Light à 96 px ↔ texte à 13 px**. Un seul dessin : ouvertures larges et hauteur d'x 530 pour le petit
  corps ; le Light garde des proportions de texte (pas d'étroitesse de titrage).
- **Noms de fichiers dans une police proportionnelle**. Ce qui sépare les caractères doit se lire à 16 px : queue du
  l, barres du I, drapeau du 1, zéro étroit à empreinte, `_` sous la ligne et plus long que `-`, `.` et `,` de formes
  différentes, `/` `\` `|` de longueurs et de pentes nettes, et un `r` dont le bras ne touche pas la lettre suivante.
- **Capitales espacées à 11–12 px**. Contre-formes de capitales ouvertes (E F à bras longs, C G ouverts), pas de
  détail qui se bouche.
- **Bold 700 au trait constant et à pointe ronde**. Les pointes (v w V W M) accumulent l'encre : la fourche intérieure
  monte de w/2 / sin(demi-angle). À surveiller en gras ; mesurer avant de promettre 700.

## Résumé (9 lignes)

```
Calque — pour font-forge-skill (logo, site, documentation, planches), en texte.
DA : normographe humaniste (plutôt que le normographe strict ISO, trop froid, ou une arrondie géométrique).
Outil : pointe ronde d'un stylo technique, base sans ; la pointe ronde écrite dans les recettes.
Signatures : bout en demi-cercle tangent au repère ; coin du stylo (dehors rond, dedans vif) ; second passage (arches en biais) ; point = empreinte ; l I 1 0 du brief.
Charte : fins = demi-cercle ; fûts = demi-cercle tangent ; angles intérieurs vifs, extérieurs ronds ; point = empreinte, virgule = trait court — partout, signes compris.
Proportions : hauteur d'x 530, ovales 0,57, trait constant (capitales comprises) ; graisses 300–700 (700 à mesurer) ; pente 0–10°.
Mots de test : forge, faire.py, v0.3-alpha, Il1 0O rn m, wght 300–700, ✓ 7/7, « je pars là-dessus ? ».
À éviter : l'arrondie enfantine, la police de code, les cercles parfaits, le faux fait-main.
Je pars là-dessus ? (accepté par avance : cahier des charges accepté, pas de tour de questions)
```

## Esquisses (étape 2)

Deux directions sur `n a e g R k`, « forge », `Il1 0O rn m`, au plus maigre et au plus gras
(`forge/out_calque/esquisses.png`, `eskB-gros.png`) :

- **A — normographe strict** : arches nées tangentes dans le fût, panses en anneau collé au fût, ovales tendus (0,64),
  lettres étroites et égales, fins de courbes refermées. Lisible, mais c'est le dessin technique : la froideur que le
  brief refuse, et le voisinage de la police de code ; « rn » et « m » se rapprochent.
- **B — normographe humaniste** (retenue) : arches et panses qui partent du fût en biais (fourche vive : le second
  passage), ovales 0,57, o plus large que n, ouvertures à 50°. Plus calme, plus ouverte, l'outil se voit sans que la
  lettre ait l'air d'un gabarit.
- Une troisième direction a été pesée et écartée sans être dessinée : des angles extérieurs vifs avec des bouts ronds.
  Une pointe ronde ne sait pas faire un coin vif ; ce serait une correction typographique contre l'outil, et le brief
  demande que les bouts « gardent la forme de l'outil ».

Ce qui reste à surveiller sur B : le pied du a (deux bosses sur la ligne de base dans l'esquisse), l'air « arrondi »
du gras.

## Ce que le dessin a fixé (après construction)

- **Réglages finaux** : hauteur d'x 530, capitales 700, ascendantes 750, descendantes −220 ; rondeur 0,57 (bas de
  casse), 0,56 (capitales) ; cap_ratio 1,0 ; graisses 300 = 52 u, 400 = 80, 500 = 95, 600 = 110, 700 = 124 (le dessin
  tient jusqu'à 128 u : la bouche du e cède à 130) ; pente 0 à −10° ; approche d'un fût 86 → 64 u ; chiffres
  tabulaires par défaut, proportionnels à la demande (`pnum`).
- **Formes tranchées sur l'esquisse et en dessinant** : 4 fermé (un 4 ouvert a été écrit puis retiré sans être regardé : le fermé tenait en gras et c'est celui du normographe) ; 7 simple ; y à
  queue droite ; ✗ = un trait droit et un arc tendu (deux droites se lisaient × ou X) ; virgule en quart d'ovale (droite,
  elle se lisait « / »).
- **Écarts à la charte** : un seul, prévu par la règle 42 bis — le ° est un anneau fermé, sans bout. Tout le reste,
  accents et signes compris, a la pointe ronde au trait des lettres. Écart assumé à la règle 12 de la forge (aigu 0,78
  fût) : les accents ont la pleine pointe (w), parce que le brief veut « la même épaisseur partout » ; leur LONGUEUR est
  fixée de centre à centre pour qu'ils restent des traits en gras.

## Relecture de la session (après livraison)

Huit retouches, dont six demandées par la personne. Ses mots, tels quels :
« le + dans le symbol plus ou moins devrait rester carré, retravaille la virgule pour une courbe plus arrondu et enlève
le point du zéro » ; « et le point du ; devrait être centré avec le - » ; « et la meme chose pour le : comme pour le ;
convernant le point du haut » ; « le - devrait être aligné sur le répère du milieu selon v-pv-crop.png et les point du
haut de ; et : devrait être placé juste au dessus de ce repère ».

Ce qui change dans la charte :
- **point** : le zéro n'a plus d'empreinte au centre ; il se distingue du O par sa seule largeur (444 u contre 672 au
  Regular). Le point reste l'empreinte de la pointe partout ailleurs.
- **virgule** (et ; ’ ‘ “ ”) : un seul arc de cercle régulier (74° de tour), qui part de l'empreinte et tourne d'un bout
  à l'autre, au lieu d'un quart d'ovale droit en haut et ramassé en bas.
- **signes composés** : un signe composé garde les proportions du signe qu'il contient — le + de ± est carré (celui du
  signe plus, réduit à 0,86), le chevron de ≤ ≥ est celui de < réduit à 0,86 ; l'ensemble est centré sur l'axe des
  chiffres. ÷ garde le − entier.
- **trait d'union** : sur le repère du milieu (X/2 = 265 u), partout et par défaut ; plus de trait d'union contextuel.
  (Le trait d'union relevé à la demande, `case`, et les tirets sur l'axe des chiffres ont été retirés ensuite : voir la
  ligne « hauteurs des signes » de la charte.)
- **: et ;** : le point du haut pose son bas juste au-dessus du repère du milieu (265 + 12 u), à toutes les graisses ;
  le point bas du : et la virgule du ; restent sur la ligne de base.
- Hors demande de la personne, signalés par la relecture : le a gras (sa jonction haute monte avec la graisse, la
  contre-forme garde 70 % de sa hauteur du Regular) et le æ (plus de pied rond entre les deux panses).
