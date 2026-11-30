# Calque — la police de font-forge-skill

**Police** : Calque — base `sans` (plume ronde), redessinée — police variable `wght` 300–700 et `slnt` −10–0 —
188 glyphes, 174 caractères — `Calque[slnt,wght].ttf` (258 ko) et `.woff2` (95 ko), construits à 18:34 après la
relecture et les hauteurs des signes (§ 0).
**État** : `faire.py` → **LIVRABLE**, aucun contrôle en alerte. Épreuves, planche de cohérence et cinq critères
regardés en grand (images dans `../processus/02-dessin/images/`). Modèle : claude-opus-5-5. Journal complet : `../processus/02-dessin/LOG.md` ; fiche DA et
charte : `../processus/01-fiche/FICHE.md`.

## 0. Relecture (après la première livraison)

La session qui orchestre a relu Calque en grand et l'a reconstruite depuis `sources/` (LIVRABLE). Trois corrections
de sa relecture, puis des retouches demandées par la personne. Ses mots, tels quels :
« le + dans le symbol plus ou moins devrait rester carré, retravaille la virgule pour une courbe plus arrondu et enlève
le point du zéro » ; « et le point du ; devrait être centré avec le - » ; « et la meme chose pour le : comme pour le ;
convernant le point du haut » ; « le - devrait être aligné sur le répère du milieu selon v-pv-crop.png et les point du
haut de ; et : devrait être placé juste au dessus de ce repère ».

| # | Point | Avant | Après |
|---|---|---|---|
| 1 | æ | le pied rond du fût du a dépasse entre les deux panses (téton, deux encoches) | le fût part de la jonction basse de la panse du a ; plus de pied ; le haut, revu, gardé |
| 2 | a gras | contre-forme 214 / 169 / 99 u (300 / 400 / 700) : 58 % du Regular en gras | 202 / 170 / 119 u : 70 % ; jonction haute qui monte avec la graisse, panse plus large, épaule plus haute ; gorge 110 / 94 / 50 u |
| 3 | critère 5 | « nulle part ».La règle » | espace rétabli dans `planches.py`, image refaite |
| 4 | ± | barre 434 u, branche 312 u (Regular), centré à 310 u | + carré 373 × 373 u (404 × 404 en gras), − de même largeur, centré sur l'axe des chiffres (40–660 u en gras) ; ≤ ≥ : chevron de < réduit à 0,86 sans changer ses proportions ; ÷ inchangé. Ensuite, avec les hauteurs des signes : ± et ≤ ≥ réduits en entier à 0,70 et centrés sur 292 u (ci-dessous) |
| 5 | virgule | quart d'ovale : droit sous l'empreinte, tour ramassé en bas | un arc de cercle régulier (de 12° à −62°) ; même forme pour , ; ’ ‘ “ ” ; la cédille, qui n'en dérive pas, inchangée |
| 6 | zéro | empreinte au centre | sans point, 0 et 0.pnum ; 444 u contre 672 pour O |
| 7 | trait d'union | 350 u par défaut, 265 u après une minuscule (calt) | 265 u partout ; hyphen.bdc et sa règle retirés (hyphen.case, ajouté un temps à la demande, a été retiré avec les hauteurs des signes) |
| 8 | : et ; | point haut 450–530 u (Regular), 406–530 (gras) | bas du point à 277 u à toutes les graisses : 277–357 (Regular), 277–401 (gras) |

Images : `../processus/03-relecture/images/relecture-avant-apres-reperes.png` (les deux polices construites, 400 et 700, repères hauteur d'x /
milieu / base), `../processus/03-relecture/images/relecture-glyphes-avant-apres.png`, `../processus/03-relecture/images/relecture-a-ae.png`.

### Les hauteurs des signes (réponses de la personne, skill font-forge-signs)

Six questions lui ont été posées avec des images faites sur Calque. Ses réponses, telles quelles :
« Q1 — L'axe de + − = < > × ÷ ± : c (près des minuscules)
Q2 — Les tirets – et — : a (les trois au milieu des minuscules)
Q3 — Le point médian · : a (au milieu des minuscules (aujourd'hui))
Q4 — Les flèches ← → ↑ ↓ : a (au centre des capitales, avec + et − (aujourd'hui))
Q5 — Les parenthèses et les crochets : a (comme aujourd'hui)
Q6 — Les guillemets anglais et l'astérisque : guillemets-H (“ ” en haut de la capitale (aujourd'hui)), etoile-haut (* en haut, appel de note (aujourd'hui)) »

Mesures de `hauteurs.py` sur les polices construites (centre de chaque signe, en unités ; 400 et 700 identiques) :

| Signes | Avant | Après |
|---|---|---|
| – — | 350 (axe des chiffres) | **265** (x/2, comme -) |
| + − = × ÷ ± < > ≈ ≠ ~ | 350 | **292** (0,55 x) |
| ≤ ≥ | 350 | **291** |
| - | 265 | 265 |
| · | 265 | 265 |
| ← → ↑ ↓ | 350 | 350 (cap/2) |
| bas du ± en 700 | 40 | **19** |
| bas de ≤ ≥ en 700 | 35 | **3** |

- Centrés sur 292 à leur taille d'avant, ± et ≤ ≥ passaient sous la ligne de base en gras (≈ −18 et −24 u). Ils sont
  réduits **en entier** à 0,70 (le + du ± reste carré, son − de même largeur ; le chevron de ≤ ≥ garde les proportions
  du <) ; aucune branche n'est raccourcie seule. En gras, ≤ ≥ touchent presque la ligne (3 u).
- Les trois tirets ont une seule hauteur ; la forme relevée à la demande (`hyphen.case`, fonction `case`) est retirée —
  c'était l'option écartée par la personne. `pnum` reste.
- **Les flèches restent au centre des capitales (350 u)** : la réponse dit « avec + et − », mais l'image et la mesure de
  l'option a les montraient à 350 et elle dit « aujourd'hui ». Elles **ne partagent plus l'axe de + et −**, descendu à
  292.
- Inchangés : point médian, parenthèses et crochets, guillemets anglais, astérisque, point haut de : et ; (bas à 277).
- Images : `../processus/04-hauteurs/hauteurs-avant-apres.png` (avant / après, 400 et 700, repères base, x/2, 0,55 x, cap/2, x, cap, sur
  « 2+2=4 x+y=z A+B a<b 1≤2 ±5 2×3 a≈b » et « a-b a–b a—b 300–700 A-B »), `../processus/04-hauteurs/hauteurs-planche-avant.png` et
  `../processus/04-hauteurs/hauteurs-planche-apres.png` (les planches de contextes de `hauteurs.py`).

## 1. La fiche, résumée

```
Calque — pour font-forge-skill (logo « forge », site, documentation, planches), en texte.
DA : normographe humaniste — la pointe ronde du stylo technique sur des squelettes de linéale humaniste
     (plutôt que le normographe strict ISO, trop froid et voisin de la police de code, ou une arrondie géométrique).
Outil : pointe ronde, trait constant ; le squelette est le chemin du CENTRE de la pointe. Base sans.
Signatures : bout en demi-cercle tangent au repère ; coin du stylo (dehors rond, dedans vif) ; second passage
     (arches et panses partent du fût en biais) ; le point est l'empreinte ; l à queue, I à barres, 1 à drapeau, 0 étroit.
Charte : fins = demi-cercle ; fûts = demi-cercle tangent ; angles intérieurs vifs, extérieurs ronds ; point = empreinte,
     virgule = un arc court de la pointe — partout, signes, flèches et coches compris. Seul écart : le ° (forme fermée).
Proportions : hauteur d'x 530, ovales 0,57, même trait pour capitales et minuscules ; graisses 300–700 (le dessin
     tient jusqu'à 128 u de fût, le 700 est à 124) ; oblique 0 à −10°.
Mots de test : ceux du cahier des charges (../processus/02-dessin/images/mots-tests.png).
À éviter : l'arrondie enfantine, la police de code, les cercles parfaits, le faux fait-main.
```

**Lecture du brief, choix faits sans demander** (raisons et options écartées dans la fiche) : une seule police
(usage « texte », le 13–18 px est la contrainte dure ; Light pour les titres, Bold pour le logo) ; pente de 10° (ISO
penche à 15° : trop « dessin technique ») ; trait des capitales = trait des minuscules (une seule pointe) ; espace
fine insécable U+202F ajoutée pour le français ; chiffres proportionnels ajoutés à la demande (`pnum`), les tabulaires
restant ceux par défaut comme le demande le brief. Interprétation du « f du logo : le crochet et la barre en un seul
geste lisible à 24 px » : le crochet naît du fût d'un seul trait, et crochet et barre se lisent séparés à 24 px — une
pointe ronde ne peut pas tracer barre, fût et crochet sans lever, ou il manquerait le bas du fût.

**Nom** : Calque — le papier où la pointe suit le gabarit posé dessous. Ni « forge », ni une police de la forge (liste
de `forge/polices/README.md` vérifiée), ni une police connue : deux recherches web (« "Calque" typeface font »,
« Calque font foundry… ») ne trouvent que Calce, Calvique, Calvus. Vérification non exhaustive.

**Esquisses** (`../processus/01-fiche/images/esquisses-A-B.png`, `../processus/01-fiche/images/esquisse-B-grand.png`) : A « normographe strict » (arches nées
tangentes, anneaux collés aux fûts, ovales 0,64, lettres étroites et égales) contre B « normographe humaniste ». A lit
« dessin technique », presque police de code, et rapproche « rn » de « m » ; B est plus ouverte et calme, et sa fourche
vive montre le second passage. **B retenue.** Une troisième voie (angles extérieurs vifs, bouts ronds) a été écartée
sans dessin : une pointe ronde ne sait pas faire un coin vif.

## 2. L'outil, et comment il est écrit

La base `sans` coupe tous ses bouts à plat ; le moteur de la forge ne connaît pas le bout rond. Plutôt que de toucher
au moteur (interdit : il sert aux autres polices), la pointe ronde est écrite dans **ma copie des recettes**
(`sources/calque_recettes.py`, classe `Glyph`, fonctions `_cap`, `_capsule`, `Glyph._centre`) :

- un trait droit ou courbe ferme chaque bout libre par un demi-cercle (deux quarts de cercle) **dans son propre
  contour** — pas de disque séparé, sinon le contrôle FAUX POINT verrait un point au pied de chaque fût ;
- un bout posé sur un repère (`'h'`, `'v'`, une ligne) : le centre de la pointe recule sur l'axe de w/2 / |sin θ|, et le
  demi-cercle **touche** le repère (contrôle REPÈRE : tenu partout, au droit et en pente) ;
- un bout caché reste coupé (il est dans l'encre d'un autre trait, contrôle BOUT CACHÉ) ;
- les recettes sont redessinées autour des centres : deux traits qui finissent au même centre font l'angle du stylo.

## 3. Les signatures, et leurs lettres

1. **Le bout de la pointe** — tout bout libre est un demi-cercle de rayon w/2 ; sur un repère, il le touche :
   n h m u r i j l k b d p q t f a c e s g y v w x z, toutes les capitales, tous les chiffres, tous les signes.
2. **Le coin du stylo** — deux traits qui finissent au même centre : angle extérieur arrondi du rayon de la pointe,
   angle intérieur vif : E F L T Z z 1 2 4 5 7 A V W M N v w x y k K X Y Æ, [ ], { }, < > ≤ ≥, flèches, ✓, « ».
3. **Le second passage** — une arche ou une panse part de l'AXE du fût en biais (142°), fourche vive, sans tangence ni
   congé : n h m r u b d p q a g æ ; la seconde arche du m part de l'axe de la première ; les panses de B D P R partent
   de l'axe du fût à plat.
4. **L'empreinte** — le point est le disque de la pointe (diamètre w, ni plus ni moins) ; virgule, apostrophe et
   guillemets anglais sont un seul arc de cercle qui part de l'empreinte et tourne d'un bout à l'autre :
   i j ! ? . , ; : · … ’ ‘ “ ” ¨ ÷. (Le centre du 0 n'en est plus : la personne a demandé un zéro sans point.)
5. **Les lettres du brief, sans confusion** — l à queue (un crochet court qui remonte), I à barres, 1 à drapeau droit,
   0 étroit, sans point (444 u de large contre 672 pour O au Regular : les deux tiers), a à deux étages, g à un étage
   ouvert, `_` sous la ligne et deux fois plus long que `-`, `-` sur le repère du milieu des minuscules.

Identité (`faire.py`) : 99 % des lettres diffèrent de la base, **59 lettres et chiffres redessinés** (tout le bas de
casse sauf o, toutes les capitales, huit chiffres). Restés ceux de la base : o, 0 et 8 (des anneaux : la pointe ronde
ne les change pas ; le 0, depuis qu'il n'a plus de point, n'est que l'anneau étroit de la base). Ajoutés au jeu des bases : $ * < > [ \ ] ^ _ { | } ~ æ Æ … ÷ ± ≈ ≠ ≤ ≥ ← → ↑ ↓ ✓ ✗, U+202F, et
les dix chiffres `.pnum`.

## 4. La charte, point par point (planche : `../processus/02-dessin/images/coherence.png`, 400 et 700)

| Point | Décision | Tenue |
|---|---|---|
| fins des courbes ouvertes | le demi-cercle de la pointe, dans le prolongement de la courbe, arrêtée là où l'ouverture reste large (c à 50°, e 44°, C G 46°) | a c e f g j r s y C G J S 2 3 5 6 9 ? ( ) & @ $ : même fin |
| têtes et pieds des fûts | demi-cercle tangent au repère | tous les fûts, barres et diagonales |
| angles intérieurs | vifs, tous ; angles extérieurs ronds du rayon de la pointe, tous | E F L T Z z 2 4 5 7 et pointes |
| diagonales et pointes | droites ; la pointe est la pointe qui tourne, dépasse comme une ronde (ov) | A K M N V W X Y k v w x y z |
| rondes | ovales 0,57, axe vertical, trait constant ; jamais un cercle sauf l'empreinte | o b d p q O Q D C G 0 6 8 9 ° |
| becs et crochets | quart d'ovale fini par le demi-cercle ; drapeau du 1 droit, coin rond au sommet | 1 f j r t y J l g |
| point et accents | empreinte de diamètre w ; virgule, ; ’ ‘ “ ” = un arc de cercle régulier ; point haut de : et ; posé juste au-dessus du repère du milieu ; accents = traits courts de la pleine pointe ; tréma = deux empreintes ; cédille = un trait | i j ! ? . , ; : · ’ « » é è ê ë à ç ô |
| signes | bouts ronds, trait des lettres, largeur qui grandit avec le trait (on élargit, on n'allège pas) ; un signe composé garde les proportions du signe qu'il contient (± ≤ ≥) | + − × ÷ = ± < > – — - _ / \ \| & @ % # * ( ) [ ] { } ← → ↑ ↓ ✓ ✗ ~ ≈ ^ $ |
| hauteurs des signes | réponses de la personne (§ 0) : + − = × ÷ ± < > ≤ ≥ ≈ ≠ ~ sur un seul axe à 0,55 x (292 u) ; - – — et · sur x/2 (265 u) ; flèches sur cap/2 (350 u) ; “ ” et * en haut ; point haut de : ; posé sur 277 u | mesuré par `hauteurs.py`, 400 et 700 |

**Écarts** : un seul, prévu par la règle 42 bis — le ° est un anneau fermé, sans bout (dessiné en ovale 0,57 et au trait
des lettres, son œil grandit avec la graisse). Écart assumé à une règle par défaut de la forge (règle 12, « aigu 0,78
fût ») : les accents ont la pleine pointe, parce que le brief veut « la même épaisseur partout ».

## 5. Contrôles

- `python3 faire.py calque.json` → **LIVRABLE**, aucun contrôle en alerte (style, contrôles, identité, construction,
  mots du projet tous écrivables).
- `python3 check.py calque.json` → « OK — aucune alerte » ; fidélité police / dessin direct ≤ 2,1 u (a, æ ; seuil 2,5) ; blanc entre
  deux fûts de n qui décroît avec la graisse : 158, 138, 128, 117, 107 u.
- `python3 check.py calque.json --limite` → graisse maximale du dessin : **fût de 128 u** (à 130 u la bouche du e
  devient une fente). Le 700 est à 124 u : **300–700 tient**, avec 4 u de marge. Le premier dessin cédait à 126 (Æ) :
  élargi.
- `python3 coherence.py calque.json out_calque/coherence.png` → la même fin de trait sur les huit lignes.
- `blancs.py` à 400, comparé à Titillium et Liberation Sans (`forge/ref/`) : blanc n-n 142 u (1,87 fût ; Titillium 1,85),
  médiane des paires 108 u (113 ; 107), espace 235 u.
- Jeu vérifié dans la table cmap : aucun caractère du cahier des charges ne manque.

## 6. Les cinq critères, un par un (sur la police construite)

1. **« forge » en Bold fonctionne sans retouche de 24 à 400 px** — `../processus/02-dessin/images/critere-1-logo.png` (400, 96, 48, 32, 24 px,
   et les 24 px agrandis ×8). **Tenu.** À 24 px le crochet du f et sa barre restent deux formes, le bras du r ne touche
   pas le g, l'œil du e reste ouvert. Regard honnête : en Bold, le mot a l'air d'une linéale arrondie (le prix des bouts
   ronds) ; c'est un logo calme et lisible, pas un logo singulier par sa silhouette — sa singularité est dans le dessin
   du f et de la fourche du r, visibles surtout à partir de 48 px.
2. **La phrase des noms de fichiers à 16 px** — `../processus/02-dessin/images/critere-2-16px.png` (taille réelle et ×3). **Tenu.** l I 1 | se
   séparent par la queue, les barres, le drapeau, la descente ; rn et m par le blanc et la fourche ; `_` et `-` par la
   hauteur et la longueur ; « ; : » et « , . » par le nombre de signes. Retour en arrière : à 16 px « Lance » se lisait
   « lance » (L court contre l à queue) → bras du L allongé. **0 et O, depuis que le zéro n'a plus de point** : c'est sa
   largeur seule qui le sépare du O — 7 px contre 11 à 16 px. Ils restent distincts côte à côte (« 0O ») et sans doute
   possible en contexte (« v0.3 », « 0,234 em ») ; isolé, un 0 se reconnaît moins vite qu'avec le point.
3. **Un paragraphe en 18 px se lit comme une bonne linéale humaniste, et la planche montre la même fin partout** —
   `../processus/02-dessin/images/critere-3-paragraphe.png` (18, 16, 13 px, Bold), `../processus/02-dessin/images/epreuve-petit.png`, `../processus/02-dessin/images/coherence.png`.
   **Tenu**, après deux reprises : approche trop serrée (le texte paraissait condensé) et Regular trop clair. Le gris est
   égal, aucune lettre ne fait tache. Nuance : la texture est plus douce qu'une humaniste à bouts coupés (Frutiger,
   Source Sans) ; c'est voulu par l'outil.
4. **`wght 300–700 · 7/7 tests · 0 alerte` compose proprement, chiffres en colonne** — `../processus/02-dessin/images/critere-4-chiffres.png`.
   **Tenu** : colonnes alignées à droite au même pas, trois rangées de dix chiffres de même longueur. Depuis les réponses
   de la personne, le tiret de « 300–700 » est au milieu des minuscules (265 u), plus bas que le milieu des chiffres :
   c'est son choix (une seule hauteur pour les trois tirets) ; la ligne compose toujours proprement. Dans le texte courant, les chiffres tabulaires laissent du blanc autour du 1 ; `pnum`
   existe pour ça.
5. **L'oblique distingue une citation sans paraître une autre police** — `../processus/02-dessin/images/critere-5-oblique.png`. **Tenu** : la
   pente de 10° s'applique au squelette, la pointe reste ronde (les bouts ne deviennent pas des ellipses), les formes
   sont exactement celles du droit. Ce n'est pas une italique (pas de a à un étage ni de formes cursives) : c'est ce que
   le brief demande.

Aussi : `../processus/02-dessin/images/mots-tests.png` et `mots-tests-petit.png` (les quatorze mots-tests, trois graisses et l'oblique, puis à
13, 16, 18 px), `../processus/02-dessin/images/signes.png`, `../processus/02-dessin/images/epreuve.png`.

## 7. Usage

```css
@font-face {
  font-family: "Calque";
  src: url("Calque[slnt,wght].woff2") format("woff2");
  font-weight: 300 700;
  font-style: oblique 0deg 10deg;
}
body       { font-family: "Calque"; font-weight: 400; }
h1, h2     { font-weight: 300; }                       /* grands titres */
.etiquette { font-weight: 500; text-transform: uppercase; letter-spacing: 0.08em; }
.logo      { font-weight: 700; }
q, .citation { font-style: oblique 10deg; }           /* ou font-variation-settings: "slnt" -10 */
p          { font-variant-numeric: proportional-nums; } /* chiffres proportionnels dans le texte courant (pnum) */
```

Les chiffres sont tabulaires par défaut (tableaux, versions, colonnes de tests). Les trois tirets sont au milieu des
minuscules, sans forme relevée ; les signes mathématiques sur un axe bas (0,55 x). Il n'y a pas de fonction `case`.

## 8. Ce qui reste faible

- **L'air « arrondi » du gras.** Bouts ronds + trait constant tirent vers la famille des arrondies (VAG, Nunito). Ce qui
  l'en sépare — squelettes humanistes, fourches vives, ovales tendus — se voit en grand et au Regular ; en Bold à petite
  taille, beaucoup moins.
- **Le a en gras** : trois horizontales dans 541 u. Après la relecture, la panse garde 119 u de contre-forme (70 % du
  Regular, contre 99 u et 58 % avant) ; la gorge, elle, descend à 50 u en gras : la lettre reste la plus serrée en
  hauteur de l'alphabet.
- **Le 0 sans point** se sépare du O par sa largeur seule ; à 13–16 px, isolé, c'est moins immédiat qu'avec le point.
- **Les tirets et les signes entre chiffres et capitales.** Les trois tirets au milieu des minuscules et l'axe bas des
  signes (0,55 x) vont bien avec le texte en minuscules ; entre chiffres et capitales (« 300–700 », « A-B », « 2+2=4 »)
  ils paraissent bas. C'est le choix de la personne (Q1 c, Q2 a), sans forme relevée à la demande.
- **± et ≤ ≥ plus petits que + et <** (0,70) : sur l'axe bas, à leur taille d'avant ils passaient sous la ligne de base
  en gras ; en 700, ≤ ≥ touchent presque la ligne (3 u).
- **Les flèches ne partagent plus l'axe de + et −** : elles sont restées au centre des capitales (350 u) quand l'axe des
  signes est descendu à 292 u.
- **Le point haut de : et ;** est plus bas que dans la plupart des polices (son bas à 277 u, juste au-dessus du milieu) :
  demandé par la personne ; à vérifier dans de longs textes.
- **Les pointes en gras** (v w V W M) : pas de piège à encre, refusé par le brief (« sans congé ajouté ») ; les fourches
  sont denses mais ouvertes.
- **La marge de graisse** : 4 u au-dessus du 700. Aller plus gras demanderait de redessiner le e (et le a).
- **Contours superposés** : chaque trait est un contour ; ils se chevauchent (drapeau OVERLAP_SIMPLE posé par la forge,
  comme pour les autres polices). Les navigateurs et logiciels actuels les rendent bien ; un export vectoriel du logo
  (SVG, découpe, gravure) devra **unir les contours** avant usage.
- **Rendu vérifié en PIL + raqm seulement** : pas d'essai dans plusieurs navigateurs ni sous Windows (pas de hinting) ;
  `page.html` produite par la forge n'a pas été ouverte dans un navigateur.
- **Crénage automatique** (6 577 paires) : contrôlé (CONTACT, SERRÉ, ESPACE), pas revu paire par paire ; les capitales
  interlettrées des étiquettes n'ont pas été essayées avec un `letter-spacing` réel.
- **Le ✗** (un trait droit, un arc tendu) est un choix pour qu'il ne se lise ni × ni X ; il se discute.
- **Vérification du nom** limitée à deux recherches web.

## 9. Limites

Latin de base et français seulement (pas d'Europe centrale, pas de ß, pas de chiffres elzéviriens, pas de ligatures) ;
pas d'italique cursive (une oblique, comme demandé) ; graisses 300–700 seulement.

## 10. Fichiers

- `Calque[slnt,wght].ttf`, `Calque[slnt,wght].woff2`
- `sources/calque.json` (le style), `sources/calque_recettes.py` (les recettes : la pointe ronde et tous les dessins) —
  à copier dans `forge/` puis `python3 faire.py calque.json` ; `sources/planches.py` : le script qui a fait les images
  des critères (`python3 planches.py <police.ttf> <dossier>`).
- `sources/relecture.py` (avant / après sur les polices construites, repères tracés ; un 4e argument « ligne|ligne »
  trace aussi 0,55 x et cap/2) et `sources/mesure.py` (les mesures de la relecture, à lancer depuis `forge/`).
- `../processus/02-dessin/images/` : épreuve, épreuve en petit, cohérence, critères 1 à 5, mots-tests, signes, esquisses A/B, et les avant /
  après de la relecture : `relecture-avant-apres-reperes.png`, `relecture-glyphes-avant-apres.png`, `relecture-a-ae.png`,
  et des hauteurs des signes : `hauteurs-avant-apres.png`, `hauteurs-planche-avant.png`, `hauteurs-planche-apres.png`.
