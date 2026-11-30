# Cadrage — police de Maison Vérel

Skill generate-font, **entrée C (brainstorming guidé)**. La demande tient en une phrase : elle donne le projet, l'usage et
l'univers, mais ni la personnalité, ni les références, ni les formes (3 rubriques de la fiche sur 13, donc pas l'entrée A).
Comme il n'y a qu'**un seul tour** de questions, les étapes 2 à 7 du brainstorming tiennent en 4 questions. Je déduis
le reste et je le dis plus bas, pour que la personne puisse le corriger.

## Ce que j'ai compris

- Une police de marque pour Maison Vérel, une parfumerie de luxe parisienne.
- Elle sert au logo, au packaging et aux titres de campagne en très grand : c'est une police de **titrage**, pas de texte courant.
- « Luxe parisien » ouvre plusieurs directions (didone, linéale couture, Art déco, garalde, calligraphie), qu'il faut trancher.
- Il y a une tension à lever : le packaging peut demander des petites mentions, et un contraste extrême y casse.
- Le nom du logo s'écrit avec un **É** : son accent fait partie du logo et doit porter la signature de la police.

## Les questions (un seul tour, ma recommandation en premier)

**Q1. Quelle direction est la plus proche de Maison Vérel ?** (image `directions.png`)
1. **A — Didone parisienne** *(recommandée : en très grand, c'est la plus spectaculaire, et c'est elle qui dit « Paris » le plus vite)*.
   Très fort contraste, déliés fins comme des cheveux, axe vertical, petite hauteur d'x : la lettre des imprimeurs
   parisiens Didot.
2. **B — Linéale couture.** Sans empattements, légère, ronds parfaits, capitales espacées. Contemporaine et sobre,
   dans l'esprit de la parfumerie de niche.
3. **C — Art déco 1925.** Pleins verticaux, déliés horizontaux, très petite hauteur d'x : l'âge d'or des flacons de
   parfum. La plus singulière des trois, mais très marquée par son époque.
4. **Autre, ou un mélange** (par ex. « A, mais moins contrastée »). Une police ou un logo que vous aimez, ou que vous
   détestez, m'aide aussi beaucoup.

**Q2. Sur le packaging, la police écrit-elle aussi les petites mentions (contenance, ingrédients) ?**
1. **Non, seulement le nom et les titres** *(recommandé : on garde un contraste extrême)*. Elle s'emploie à partir
   d'environ 24 px à l'écran ou 4 mm de haut imprimé. Les petites mentions vont dans une police de texte d'accompagnement.
2. **Oui : deux styles du même dessin.** Un « Titre » au contraste extrême, et un « Petit » aux déliés plus épais et aux
   lettres plus ouvertes, pour 7 à 9 pt. C'est plus de travail, et cela fait deux fichiers.
3. **Une seule police, de 8 pt à l'affiche.** Le contraste reste modéré : les déliés ne disparaissent plus en petit,
   mais l'effet en très grand est moins saisissant.

**Q3. Quelle idée doit signer toutes les lettres, pour que la police n'appartienne qu'à Vérel ?** (elle se dessine
ensuite : les esquisses ne la montrent pas encore)
1. **La goutte** *(recommandée)*. Chaque fin de courbe, chaque point (i, j, ponctuation) et chaque accent prend la
   forme d'une même larme de parfum. Elle se verra dans le logo (l'accent de l'É, le S), et de loin sur une affiche.
   Lettres touchées : a c f g j r s y, C G J S, 2 3 5 6 9, les points et les accents.
2. **Le cristal taillé** *(l'option audacieuse)*. Les courbes deviennent des pans coupés, comme le bouchon taillé
   d'un flacon (o c e b d p q, O C G Q D S, 0 6 8 9). Très reconnaissable, mais plus graphique, plus froid, et plus
   fragile en petit.
3. **Sobre.** Aucune idée imposée : l'élégance tient au contraste et aux proportions. Le risque est de ressembler à
   toutes les didones des magazines de mode.

**Q4. Les lettres qui ont plusieurs formes** (image `lettres.png`, dessinée dans la direction A ; les mêmes choix
valent en B et en C)
1. **« Couture »** *(recommandé : ce sont les formes les plus écrites et les plus élégantes en grand)*. a et g à
   deux étages, y à queue courbe, R à queue qui file (celui de VÉREL), 1 à bec.
2. **« Classique net ».** a à deux étages, g simple, y à queue droite, R à jambe droite, 1 à drapeau : plus droit et
   plus sévère.
3. **« Géométrique ».** a à un étage, g simple, R à jambe droite : plus moderne, et mieux accordé à B ou à C.
4. **Lettre par lettre** sur la planche, par ex. « a à deux étages, g simple, R à queue ».

**Ce que je suppose sans le demander (à corriger d'un mot si c'est faux) :** le logo s'écrit en capitales,
MAISON VÉREL, mais les titres de campagne mélangent capitales et minuscules, donc les deux casses sont dessinées avec
le même soin. La famille va du fin au gras, sans italique pour cette première version. Le jeu de caractères couvre le
français complet, avec · ’ « » – N° &. Les chiffres sont proportionnels, puisqu'il n'y a ni tableau ni prix.
Le nom de la police sera **Larmier**, ou Ambrette, ou Alambic, mais jamais « Vérel ».
**La forge dessine les formes, pas les effets** : la dorure à chaud, le gaufrage ou la couleur s'appliquent ensuite,
sur le logo et le packaging.

## Images à montrer

- `images/directions.png` : les directions A, B et C, avec les mots du projet, chacune à sa graisse par défaut puis à sa plus grasse. Pour chacune, une ligne orange dit ce qui se dessinera ensuite (pour Q1).
- `images/lettres.png` : les formes au choix de a g y 0 7 t R 4 1, dans la direction A (pour Q4).

Les essais de travail, à ne pas montrer, sont dans `images/essais/` : l'univers luxe tel quel, cinq
directions candidates, et le script de la planche. La même planche s'obtient sans la ligne orange par
`python3 nuancier.py out_cadrage/directions.png "MAISON VÉREL  Maison Vérel · Eau de Parfum"
"didone-parisienne=serif:hair0=8,hair_k=0.0,stress=0.0,xh=440,ball0=16,ball_k=0.55"
"lineale-couture=sans:squareness=0.5523,xh=440,default_wght=250,spacing=1.12"
"art-deco-1925=calame:nib_angle=10,nib_flat=0.15,xh=420"`.

## Fiche DA provisoire (si la personne répond par mes recommandations)

```
FICHE DA — Maison Vérel — Larmier (provisoire)

1. Projet          : la police de marque de Maison Vérel, parfumerie de luxe parisienne. (donné)
2. Usage           : logo ; packaging (nom de la maison, noms des parfums, titres de coffret) ; titres de campagne
                     en très grand (affiches, vitrines, écrans) → titrage. Plus petit emploi : ~24 px à l'écran,
                     ~4 mm de capitale imprimée ; en dessous, une police de texte d'accompagnement. (donné ; seuil : Q2)
3. Mots            : « MAISON VÉREL » ; « Maison Vérel » ; « Eau de Parfum · 50 ml » ; « Le jasmin, à la nuit
                     tombée » ; « N° 7 ». (nom donné ; le reste choisi)
4. Personnalité    : précieuse, sensuelle, nette ; expressive par le contraste, pas par l'ornement ; classique
                     revisitée ; calme ; légère au défaut, massive possible au plus gras ; capitales amples.
                     (déduit de « luxe parisien » et « très grand »)
5. Références      : Paris ; les didones des Didot (imprimeurs parisiens, fin XVIIIᵉ – début XIXᵉ) ; le flacon et la
                     goutte de parfum. Aimé / détesté : manque (Q1, réponse 4).
6. DA retenue      : A — didone parisienne, « la goutte ».
                     Écartées : B linéale couture (contemporaine, mais générique sans signature forte, et elle perd
                     la référence parisienne) ; C Art déco 1925 (la plus singulière, mais elle date la marque) ;
                     garalde gravée (Garamont est parisien, mais la forge a déjà trois garaldes à congé : Hanovre,
                     Sceptre, Brumell, et on les confondrait ; moins spectaculaire en très grand) ; calligraphie à
                     la plume plate (plus artisanale que « maison de luxe », et son esquisse se confond avec C).
                     Idée forte : la goutte de parfum. Chaque fin de courbe, chaque point et chaque accent est la
                     même larme, jusque dans les capitales (C G J S), les chiffres (2 3 5 6 9) et l'É du logo.
7. Outil / base    : plume à contraste, axe vertical → base serif. Je m'en écarte par le contraste extrême (délié
                     constant et minimal), des larmes au lieu des boules rondes, des points et des accents en
                     larme, des capitales élargies et une hauteur d'x basse.
8. Signatures      : 1) fin de courbe en larme : la goutte s'allonge dans le sens où elle tombe et rejoint le délié
                        sans pointe (≥ 30 % du fût) ; jamais au pied droit d'une lettre (règle 9 : le bas de c e t
                        reste un délié coupé) — a c f g j r s y ; C G J S ; 2 3 5 6 9
                     2) points en larme debout, larges comme le fût ; la virgule part de la larme ; points du
                        tréma un peu plus petits — i j . , : ; ! ? ¨
                     3) accents en goutte : aigu et grave en larme inclinée, circonflexe en deux larmes jointes,
                        cédille en larme — É é È è À à Ù ù Ê ê Â â Î î Ô ô Û û Ç ç (l'É du logo d'abord)
                     4) capitales amples aux proportions classiques, redessinées dans les recettes : O Q C G D
                        presque ronds ; M N H U A V larges ; E F L S P B étroits (une moitié de carré) — portées
                        par MAISON VÉREL
9. Réglages        : départ = l'esquisse A : xh 440 ; asc ~760 (au-dessus des capitales) ; hair0 8, hair_k 0
                     (délié constant) ; stress 0 (axe vertical) ; ball0 16, ball_k 0.55 ; graisses 300-800 et
                     défaut 400, le plus gras plafonné par `check.py --limite` ; pas de pente ; approche de titrage
                     un peu serrée et crénage soigné sur les paires du logo (MA AI SO ON VÉ ÉR RE EL).
10. Formes choisies : a deux étages ; g deux étages ; y queue courbe ; R à queue ; 1 à bec ; 0 plein ; 7 simple ;
                     t crochet ; 4 fermé ; points en larme. Hors planche, à dessiner : la larme (signatures 1 à 3).
11. Contraintes    : français complet ; · ’ « » – N° & ; chiffres proportionnels ; pas d'italique dans cette
                     version ; latin et français seulement.
12. À éviter       : la didone de magazine de mode sans signature ; ressembler à Faste (la base) ou aux garaldes
                     de la forge ; une boule au pied droit d'une lettre (« c. ») ; des déliés employés sous ~24 px ;
                     des objets dessinés dans les lettres (flacon, fleur) ; des effets (dorure, relief) dans la police.
13. Nom            : Larmier (la larme, et la moulure des corniches parisiennes qui fait goutter l'eau) ;
                     autres : Ambrette, Alambic. Jamais « Vérel ».
```

**Résumé (à montrer avant de dessiner)**

```
Larmier — pour Maison Vérel (parfumerie de luxe parisienne), en titrage.
DA : didone parisienne « la goutte » (plutôt que linéale couture ou Art déco 1925).
Outil : plume à contraste, axe vertical, base serif.
Signatures : fins de courbes en larme ; points en larme ; accents en goutte (l'É du logo) ; capitales amples.
Proportions : contraste extrême, hauteur d'x basse (440), capitales larges ; graisses 300-800, défaut 400.
Mots de test : MAISON VÉREL · Maison Vérel · Eau de Parfum · 50 ml · Le jasmin, à la nuit tombée · N° 7.
À éviter : la didone de magazine sans signature ; les déliés sous 24 px ; les boules au pied droit.
Je pars là-dessus ?
```

## Si la personne répond autrement

| Réponse | Ce qui change dans la fiche |
|---|---|
| Q1 = B | base sans (squareness 0.5523, xh 440, défaut 250, approche 1.12) ; signatures : capitales romaines, pointes aiguës A M N V W, contraste léger dessiné (horizontales amincies) ; la goutte ou le cristal se reporte sur les points, les accents et les fins de c, e, s, a |
| Q1 = C | base calame (nib_angle 10, nib_flat 0.15, xh 420) ; signatures : barres hautes A E F H B P R, O parfaits, fins coupées à l'horizontale, capitales étroites contre rondes pleines ; Q3 « cristal taillé » s'y accorde le mieux |
| Q2 = 2 | deux styles du même dessin : « Larmier Titre » (fiche ci-dessus) et « Larmier Petit » (délié plus épais, hair_k ≈ 0.12, xh ≈ 480, approche plus large, gouttes plus courtes) |
| Q2 = 3 | un seul style au contraste modéré (hair_k ≈ 0.08, xh ≈ 470) |
| Q3 = 2 | la signature 1 devient « rondes à pans coupés » (o c e b d p q g, O C G Q D S, 0 6 8 9) ; points et accents en losange taillé |
| Q3 = 3 | les signatures 2 à 4 restent (une au moins doit se voir, § 8 du skill) ; pas d'idée forte imposée |
| Q4 ≠ 1 | la clé `"variantes"` du style suit la réponse ; une forme absente de la planche devient une signature à dessiner |
