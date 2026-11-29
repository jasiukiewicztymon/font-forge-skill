# Compte rendu — sept polices faites avec la forge

Dossier de travail : `forge`
(noté `forge/` ci-dessous). Chaque police a ses deux fichiers sources (`forge/<nom>.json`, `forge/<nom>_recettes.py`) et
son dossier de sortie `forge/out_<nom>/` : police variable `.ttf` et `.woff2`, `epreuve.png`, `epreuve-petit.png`,
`page.html` (page d'essai autonome, non publiée). Aucun fichier du moteur ni des bases n'a été modifié.

Les sept polices ont fini par **LIVRABLE** dans `faire.py` (dernière passe faite sur l'état final des fichiers, les sept
d'affilée), et pour chacune j'ai regardé en entier `epreuve.png` et `epreuve-petit.png`, et les lettres retouchées en
grand aux deux graisses extrêmes.

Choix faits sans pouvoir demander, valables pour toutes :
- **Les noms** sont des mots à moi, sans lien avec une marque ni avec le nom des clients, qui ne sont pas donnés :
  Fulgure, Crampon, Cuivre, Semence, Hanovre, Estampe, Enclume.
- **Les « mots » du projet** (textes mis en tête d'épreuve, et dont `faire.py` vérifie qu'ils s'écrivent) sont des lignes
  types que j'ai inventées (« ROCK 80 — FESTIVAL », « Pommes Golden 3,20 € le kg »…), puisque les noms réels manquent.
- **Une piste par police.** Personne ne pouvait choisir entre plusieurs directions : j'ai pris chaque fois celle que
  j'aurais recommandée ; elle est décrite dans « Lecture du brief ».

---

## 1. Festival de rock des années 80 — Fulgure

```
Police : Fulgure — base calame — graisses 300-700 (fût 44 à 90 u), défaut 600
Lecture du brief : une police d'affiche, de logo textuel et de titres web pour un festival rock années 80, qui doit rester
  lisible en petit. J'ai pris comme référence le lettrage anguleux du hard rock et du heavy metal des années 80 (lettres
  taillées, brisées en pointes), posé sur une charpente latine simple pour la lisibilité, plutôt que la gothique ou le
  chrome. Usage « titrage ». J'ai essayé un bec plus bas (35°, puis 45°), plus « gothique », mais toutes les lettres de
  la base sont réglées pour un bec à 58° et une dizaine d'alertes en découlaient (3, 5, ?, €, M, N, W) : je suis revenu
  au bec de la base, dont les pointes sont d'ailleurs plus mordantes.
Signatures :
  1) OGIVE — toute courbe qui se ferme en haut et en bas se brise en pointe, et l'empreinte du bec fait la jonction :
     o a b d p q g c e, arches de n h m r, crochet du f, cuves de u y, cuvettes de g j y J, O Q C G U, 0 6 8 9.
  2) PANS DROITS — les bouts libres qui partent d'une pointe (c, C, bras du r, crochets de f g j y J, bas du e) sont des
     traits droits qui continuent la pente de l'ogive, au lieu de remonter en rond.
  3) Une graisse d'affiche : le gras va jusqu'à 90 u de fût (la base s'arrête à 86), sous la limite mesurée (92 u).
Contrôles : LIVRABLE. Identité : 27 lettres et chiffres redessinés (a b c d e f g h j m n o p q r u y C G J O Q U 0 6 8 9),
  99 % d'écart à la base. Restés ceux de la base : i k l s t v w x z, A B D E F H I K L M N P R S T V W X Y Z,
  1 2 3 4 5 7 et les signes.
  Corrigé en cours de route : une dent au bout bas de c, C, e (trait arrêté dans le repli de son délié, règle 34) → bouts
  droits ; le U cassé à sa jonction → remontée d'un seul geste ; un trou minuscule dans le Q en 450 → queue partie plus
  haut ; l'ouverture du s se fermait (5 u) avec un maigre à 46 u → maigre ramené à 44 u, celui de la base.
Regardé à l'œil : épreuves complètes ; titre en capitales (« ROCK 80 — FESTIVAL ») et paragraphe en 14-24 px : lisible
  en petit, comme demandé. Encore faible : en corps de texte, l'ogive se voit surtout sur o c e g ; certaines panses
  gardent un léger pli sur leur bord intérieur près de la pointe (visible seulement très grand) ; s et S restent ronds.
Usage : 600-700 pour les affiches et le logo textuel, 400-500 pour les titres du site. Pas de pente.
Limites : B D P R S s gardent leurs panses rondes de la base (la règle ne touche que les courbes fermées en haut ET en
  bas) ; pas d'italique ; latin de base et français, & @ % # × €.
```
Fichier : `forge/out_fulgure/Fulgure[wght].ttf`

## 2. Motocross et quad — Crampon

```
Police : Crampon — base course-titre — graisses 400-800, pente 0 à 12°, défaut 800
Lecture du brief : une police d'affiche « remarquable » et identitaire pour une course de motocross et de quad. L'idée
  retenue : le POCHOIR — les numéros peints au pochoir sur les plaques, les caisses et le matériel du paddock ; les ponts
  du pochoir rappellent aussi les rainures entre les crampons d'un pneu. La base « course-titre » a déjà les formes larges
  et rapides du sport mécanique : la police s'en distingue par le pochoir et par ses chiffres de plaque. Usage « titrage ».
Signatures :
  1) POCHOIR — chaque contre-forme fermée est coupée par deux ponts, en haut et en bas (o O Q 0 8 6 9 % @ œ Œ).
  2) UN PONT entre le fût et ce qui en part : là où le fût continue, la panse ou l'arche s'en détache par un toit droit
     coupé parallèlement au fût (b d p q g a, n h m u, r, B D P R) ; bras et barres aussi (e E F H K L T A k).
  3) CHIFFRES DE PLAQUE — les contre-formes des chiffres sont 15 % plus larges que celles de la base.
Contrôles : LIVRABLE. Identité : `faire.py` compte 32 lettres et chiffres redessinés (a b d e g k o p q r A B D E F H K L P
  Q R T et les dix chiffres) ; n h m u portent aussi le pont mais la mesure ne les liste pas. Restés ceux de la base :
  c f i j l s t v w x y z, C G I J M N S U V W X Y Z.
  Les ponts changent le nombre de morceaux des lettres : je les ai déclarés « formes voulues » (`formes_voulues`, avec leur
  raison), sans couper aucun autre contrôle ; le contrôle MORCEAUX vérifie toujours que les ponts restent ouverts à toutes
  les graisses et toutes les pentes.
  Corrigé en cours de route : avec deux ponts par panse, « Paddock » se lisait « Paclclock » et B se lisait « I3 » → un seul
  pont par panse ; des coupes posées sur la courbe se refermaient avec la pente → toits droits coupés parallèlement au
  fût ; le m à deux ponts se lisait presque « ırn » → sa seconde arche reste soudée (elle naît d'une arche, pas d'un fût).
Regardé à l'œil : épreuves droites et penchées, 400 et 800, paragraphe en 800 à 14-24 px : lisible.
  Encore faible : en très petit corps et en 800, les ponts deviennent presque invisibles (c'est une police d'affiche).
Usage : 700-800 pour les affiches et les numéros ; pente pour l'effet vitesse :
  `font-variation-settings: "slnt" -12;` (l'axe est droit par défaut).
Limites : c s C G S J U ne portent pas de pont (pas de contre-forme fermée) ; pas de texte courant ; latin de base et
  français, & @ % # × €.
```
Fichier : `forge/out_crampon/Crampon[slnt,wght].ttf`

## 3. Entreprise informatique (web) — Cuivre

```
Police : Cuivre — base course — graisses 300-700, défaut 600
Lecture du brief : logo textuel et titres d'un site pour une entreprise qui fait du web ; moderne, pas trop simple,
  original, avec une source d'inspiration. Inspiration choisie : les PISTES DE CUIVRE d'un circuit imprimé — des traits
  de largeur constante qui ne tournent qu'à 45°, et des pastilles rondes (les vias). Usage « titrage ».
Signatures :
  1) PISTE — aucune courbe : tout virage est un pan coupé à 45°, les segments se rejoignent par un joint biseauté comme une
     trace de circuit (o c e a b d p q g s, arches de n h m u r, crochets de f j l t, capitales rondes, chiffres, signes,
     parenthèses).
  2) DÉPART DE PISTE — une panse ou une arche quitte le fût par un pan à 45° là où le fût continue, et y entre d'équerre là
     où il s'arrête (b d p q g a n h m u) : une petite encoche, comme une piste qui quitte une broche.
  3) VIA — le point est une pastille ronde (i j . : ; ! ? tréma), seule forme ronde de la police.
Contrôles : LIVRABLE. Identité : 31 lettres et chiffres comptés (a b c d e g h i j m n o p q s u B C D G O P Q R S U 0 2 6
  8 9) ; f l r t J 3 5 ont aussi des pans coupés, mais la mesure ne les compte pas (petits virages). Restés ceux de la base : les lettres
  droites et diagonales (k v w x y z, A E F H I K L M N T V W X Y Z), 1 4 7.
  Corrigé en cours de route : sommets de l'octogone repérés par secteurs fixes (sinon le nombre de segments changeait avec
  la graisse) ; joints biseautés plutôt qu'en onglet (l'onglet donnait 8 % de trait en plus dans les coins, alerte
  ÉPAISSEUR) ; 6 et 9 « tombaient » (32 u entre axe du haut et axe du bas) → leur crochet finit sur son pan du bas, sans bras.
  Choix honnête à signaler : la descente du 9 (et du 6) est décalée d'1 unité de l'anneau, pour que deux bords ne se
  superposent pas exactement (sinon la soudure des contours changeait selon la graisse) ; invisible à l'œil.
Regardé à l'œil : épreuves complètes, paragraphe 600/700 à 14-24 px : lisible. Parenthèses redessinées après coup (presque
  droites, elles se lisaient « | »). Encore faible : en petit corps le 8 se rapproche du B.
Usage : 600-700 pour le logo, 500-600 pour les titres du site. Pas de pente.
Limites : pas de texte courant long (police de titrage) ; latin de base et français, & @ % # × €.
```
Fichier : `forge/out_cuivre/Cuivre[wght].ttf`

## 4. Magasin d'alimentation bio — Semence

```
Police : Semence — base sans — graisses 300-700, défaut 400, chiffres tabulaires
Lecture du brief : prix, titres, catalogues de produits et paragraphes d'un site : une police de TEXTE très lisible, qui
  doit aussi tenir en titre ; ton naturel et chaleureux. Usage « texte » (le contrôle CONFUSION l / I / 1, 0 / O est
  actif) ; chiffres tabulaires pour que les prix s'alignent ; hauteur d'x montée à 520 ; panses un peu plus rondes.
Signatures :
  1) BOUT ROND — la plume ronde se montre : tout bout libre de trait est un demi-cercle du diamètre du trait (fûts, barres,
     diagonales, fins de courbes), en bas de casse, en capitales et dans les chiffres. Le bout rond fait partie du contour
     du trait (pas un disque posé à côté).
  2) COIN ROND — là où deux traits se rejoignent en coin (E F L B D P R, 2 4 5 7, Z z, N M, sommets de v w A V W), les deux
     finissent par le même demi-cercle, centré au croisement de leurs axes : un seul arrondi, sans bosse.
  3) CROCHET — les fûts de droite qui finissent sur la ligne (a d u) et le l tournent en crochet souple, le pied du t :
     l ne se confond plus avec I ni 1, et la ligne prend une allure manuscrite.
Contrôles : LIVRABLE. Identité : 58 lettres et chiffres redessinés ; restés ceux de la base : o O 0 8 (anneaux fermés,
  sans bout).
  Corrigé en cours de route : les disques des bouts ronds étaient vus comme des « faux points » → intégrés au contour du
  trait ; coins à deux bosses → demi-cercle commun ; trop de blanc après les crochets (« a u-dessus », « fau te ») →
  a d l u ajoutés aux lettres que le crénage peut resserrer à droite (`kern_ouvert_droit`).
  Adaptation à signaler : la colonne « milieu » du contrôle d'ouverture du a tombait, à cause de son crochet, sur le bord de
  sa panse et non dans sa gorge ; j'ai déclaré dans les recettes que le a ne se mesure qu'à gauche (`OUVERTURES`), sa gorge
  restant contrôlée par sa cote écrite (`gorge du a`) ; mesurée à la main en 550 : 76 u de blanc.
Regardé à l'œil : épreuves complètes ; paragraphe à 14, 18 et 24 px en 400 et 700 : lisible, gris régulier ; prix
  « 3,20 € » et « -10 % » corrects.
Usage : 400 pour les paragraphes et catalogues, 300 pour les petites mentions, 600-700 pour les titres et les prix mis en
  avant. Chiffres tabulaires d'office. Pas de pente.
Limites : pas d'italique ; latin de base et français, & @ % # × € −.
```
Fichier : `forge/out_semence/Semence[wght].ttf`

## 5. Hôtel de luxe à Londres — Hanovre

```
Police : Hanovre — base serif — graisses 300-700, défaut 400
Lecture du brief : une police à empattements, « royale » mais adaptée au web (titres et texte du site), inspirée des
  caractères londoniens d'époque. J'ai pris les caractères gravés à Londres au XVIIIᵉ siècle par William Caslon (charpente
  décrite de mémoire : empattements raccordés au fût par un congé, têtes du bas de casse en coin oblique, contraste
  modéré) ; aucun fichier de police n'a été téléchargé ni aucun contour repris. Usage « texte » pour le web.
Signatures :
  1) CONGÉ — chaque empattement de fût rejoint le fût par un raccord creux (quart d'ellipse), au lieu des barres sèches de
     la base : pieds du bas de casse, capitales, 1 et 4.
  2) COIN — la tête des fûts du bas de casse est un coin oblique, l'attaque d'une plume taillée (b d h i j k l m n p r u).
  3) Contraste adouci pour l'écran (délié plus épais que celui de la base) et gras plus serré que le maigre.
Contrôles : LIVRABLE. Identité : 32 lettres et chiffres redessinés (a b d f h i j k l m n p q r u B D E F H I J K L N P R T
  U Y 1 4). Restés ceux de la base : les rondes sans empattement (c e o s g t v w x y z, C G O Q S, chiffres sauf 1 et 4).
  Corrigé en cours de route : le coin descendait jusqu'au milieu de l'ascendante (le fût de b d paraissait plus épais que
  celui de p q) → coin raccourci ; la formule d'approche de la base élargissait le gras → droite qui le serre.
Regardé à l'œil : épreuves complètes, paragraphe 400/700 à 14-24 px : lisible, gris égal.
  Encore faible : les capitales gardent la charpente grotesque de la base (C G larges), moins « gravées » que le bas de
  casse ; le coin est droit dessous, là où une tête gravée serait creusée.
Usage : 400 pour le texte, 300 en grand corps (titres élégants), 600-700 pour des titres courts. Pas de pente.
Limites : pas d'italique (une police d'hôtel en aura besoin pour les citations), pas de chiffres elzéviriens, pas de
  ligatures ; latin de base et français, & @ % # × €.
```
Fichier : `forge/out_hanovre/Hanovre[wght].ttf`

## 6. Restaurant de sushi — Estampe

```
Police : Estampe — base pinceau — graisses 300-700, défaut 550
Lecture du brief : une police pour un restaurant de sushi, inspirée de l'écriture japonaise. La règle suivie : reprendre
  l'outil et les gestes du pinceau, jamais la silhouette des kanji. La base « pinceau » (Encre) a DÉJÀ la logique de
  l'écriture régulière au pinceau (tête en biais, barres qui montent, diagonales cambrées) : pour ne pas livrer Encre sous
  un autre nom, Estampe se distingue par trois gestes de FIN de trait de la calligraphie japonaise qu'Encre n'a pas.
  Usage « titrage » (enseigne, carte, site).
Signatures :
  1) TOME (止め, l'arrêt) — le pied des fûts est un arrêt appuyé, coupé en biais à 22°, parallèle à la tête : chaque fût
     devient un geste de pinceau (b h i k l m n p q r u, capitales à fût, 1 4).
  2) HARAI (払い, le balayage) — la descente « \ » libre ne se pose pas à plat : près de la ligne elle tourne et file vers
     la droite en s'allégeant, comme le trait droit de 人 (A K R X k x).
  3) HANE (撥ね, le relevé) — les crochets du bas finissent par un relevé à 48° (g j t J, et les ligatures en t).
Contrôles : LIVRABLE. Identité : 36 lettres et chiffres redessinés (b f g h i j k l m n p q r t u x A B D E F H I J K L M N
  P R T X Y 1 4 5). Restés ceux de la base : a c d e o s v w y z (a et d ont bien le pied en tome, mais il est caché par
  la panse), C G O Q S U V W Z, chiffres sauf 1 4 5.
  Corrigé en cours de route : le premier balayage tournait trop court (une « botte » au pied) → virage commencé à mi-hauteur.
Regardé à l'œil : épreuves complètes, titre en grand (`forge/out_estampe/titre.png`) et paragraphe en 14-24 px : lisible.
  Encore faible : en petit corps, tome et hane se voient peu ; la police reste proche d'Encre dans les rondes (c e o s).
Usage : 550-700 pour l'enseigne et les titres, 400 pour la carte. Les ligatures à barre commune (ff, ft, tt…) et le r
  devant une ronde, hérités d'Encre, sont actifs par défaut dans les navigateurs. Pas de pente.
Limites : pas de kana ni de kanji ; latin de base et français, & @ % # × €.
```
Fichier : `forge/out_estampe/Estampe[wght].ttf`

## 7. La police du projet (le site de la forge) — Enclume

```
Police : Enclume — base sans — graisses 300-700, défaut 400
Lecture du brief : « une police qui définit ce projet », pour son site : le projet est la forge elle-même, des polices
  dessinées par le code, un squelette épaissi par un outil. J'en ai fait une égyptienne à plume ronde : la plume ronde
  est l'outil le plus simple de la forge, et les empattements plats sont des enclumes. Elle sert au texte (documentation)
  comme aux titres : usage « texte ».
Signatures :
  1) ENCLUME — chaque fût et chaque diagonale qui finit librement sur un repère pose une dalle plate : pieds des deux côtés,
     attaque à gauche en bas de casse, des deux côtés en capitales (b d h i j k l m n p q r u v w x y, A B D E F H I J K L
     M N P R T U V W X Y, 1 4). Les débords ne grandissent pas avec la graisse : sinon deux dalles voisines écartaient les
     lettres en gras.
  2) RIVET — le point est un carré posé à plat (i j . : ; ! ? tréma).
  3) Les fûts de droite qui portent la lettre (a d u) finissent par un pied qui part vers la droite.
Contrôles : LIVRABLE. Identité : 42 lettres et chiffres redessinés ; restés ceux de la base : c e o s t z, C O Q S Z et les
  chiffres sauf 1 4.
  Corrigé en cours de route : v w x y étouffés en gras → diagonales rendues à leur largeur, dalles raccourcies ; trou au
  pied du k en gras → débords courts côté jambe ; coin de blanc en biseau sous la barre du G → barre posée juste au-dessus
  de l'endroit où la courbe devient verticale.
  À signaler : le blanc entre deux fûts est stable entre 600 et 700 (121 → 122 u), sous le seuil du contrôle, sans
  diminuer davantage ; il est tenu par la distance minimale entre deux dalles.
Regardé à l'œil : épreuves complètes, paragraphe 400/700 à 14-24 px : très lisible ; l, I et 1 bien distincts.
  Encore faible : les suites de capitales à dalles (« IJKLM ») sont serrées.
Usage : 400 pour le texte, 600-700 pour les titres. Pas de pente.
Limites : pas d'italique, pas de chiffres à chasse fixe (le code des exemples demandera une police à chasse fixe à côté) ;
  latin de base et français, & @ % # × €.
```
Fichier : `forge/out_enclume/Enclume[wght].ttf`

## Retouches après le retour de l'auteur

- **Estampe** — « le A, k, R etc. ont la terminaison en bas à droite très bizarre avec une vaguelette moche qui ne
  devrait pas être un default ». La sortie balayée (harai) finissait toutes les jambes qui descendent vers la droite
  (A K k R X x) : ces jambes se posent maintenant à plat sur la ligne, comme les pieds du v et du w. La vague reste
  une variante non par défaut (`"variantes": {"k": "harai"}`, de même pour A, K, X, x, R), montrée par
  `sources/essai-estampe-harai.json`. Seuls A (et ses accents), K, R, X, k, x ont changé (empreinte). LIVRABLE,
  33 lettres redessinées. Règle 36 des règles de dessin.
- **Crampon** — « les trous doivent être plus larges et il doit y en avoir moins par lettre, par exemple le o avec
  qu'une ouverture en haut, le Q la même chose ». Une seule ouverture par contre-forme, en haut : o O Q 0 6 9 œ Œ @
  (2 ponts → 1), 8 (4 → 1). Un pont au plus par lettre : H, A (2 → 1), E (3 → 1), F (2 → 1) ; L, u et % redeviennent
  pleins (« I_ », « ıı », petits zéros vidés). Ponts plus larges : 0,45 × fût + 22 au lieu de 0,22 × fût + 10
  (environ 60 u au lieu de 28 à 400, 82 au lieu de 39 à 800) ; arches de n h m r : 0,30 × fût + 14. LIVRABLE,
  33 lettres redessinées. Reste faible : le r se lit encore un peu « ı' » à 400 ; la contre-forme du bas du 8 et du
  B reste fermée. Règle 35 des règles de dessin.
- **Crampon, second retour** — « désaxer la coupure du centre dans le o, O, Q, 8 ». Le pont quitte l'axe : en haut à
  droite, vers 1 h, à la même place pour minuscules, capitales et chiffres (o O Q 0 9, 6 retourné, l'œil du haut du 8),
  bords parallèles le long de la normale à la courbe : avec la pente de 12°, il file dans le sens du mouvement. Pas
  dans le coin à 45° : au plus gras, la coupe y laissait une écharde. Exceptions : œ et @, soudés à droite, ont leur
  pont en miroir vers 11 h ; Œ le rapproche de l'axe. LIVRABLE, aucune dent.
