# Tour 1 — Vérifier et préciser (Opus, claude-opus-5-5)

Thermes de Valmont. Entrée A du skill generate-font : le cahier des charges est détaillé (usage, sensation, références,
geste, lettres signatures, critères, mots-tests). Je l'ai lu en dessin, j'ai cherché ce qui manque et ce qui se
contredit, et j'ai esquissé le geste avec la forge avant de poser les questions.

La page à remplir : `cadrage/questions.html` (images, réponses cliquables, champ libre, bouton qui copie les réponses).
Les mêmes questions sont en texte au § 4, pour qui préfère répondre dans la conversation.

---

## 1. La fiche DA

Chaque rubrique est marquée **donné** (cité), **déduit** (de quoi) ou **manque** (et la question qui la remplit).

```
FICHE DA — Thermes de Valmont — nom à choisir (Bisse, Lauze ou Cippe ; nom de travail : Bisse)

0. Ses mots        [donné] « avoir l'air d'avoir été taillée dans la pierre, sans faire "monument historique" » ;
                   à faire sentir « minéral, apaisé, lisible » ; à éviter « froid, ancien, spa générique (les polices
                   fines arrondies "bien-être") » ; aimé « les inscriptions romaines taillées, les capitales gravées des
                   fontaines de village et l'architecture de Peter Zumthor » ; refusé « la police trop "Optima de
                   pharmacie", les capitales romaines trop solennelles, les sans-serif géométriques » ; le geste « le
                   ciseau de tailleur de pierre. Le trait est plus fin au milieu du fût et s'évase légèrement aux
                   extrémités, comme une entaille. Les terminaisons sont coupées net, légèrement concaves. Pas
                   d'empattements ajoutés : c'est le trait lui-même qui s'ouvre. »
1. Projet          [donné] les Thermes de Valmont : bains thermaux de 1908, village de montagne du Valais, rénovés en
                   2026 ; granit gris, voûtes, béton lisse, mélèze, laiton ; l'eau sort de la roche à 34 °C ; calme,
                   minéral, sans luxe tape-à-l'œil. Une police unique pour toute l'identité.
2. Usage           [donné] signalétique gravée (pierre, laiton), capitales, 4 à 30 cm, de loin, parfois dans la
                   vapeur ; logo VALMONT en capitales espacées ; brochure et menus en 10-11 pt ; site 14-18 px ;
                   numéros de cabines, températures, horaires.
                   [déduit] → texte ET titrage dans UNE police : le style se règle pour le texte (la contrainte la plus
                   dure : 10 pt « aussi lisible qu'une humaniste »), le titrage passe par le Light et l'interlettrage.
                   La forge ne fait pas d'axe de taille optique : un seul dessin, dont l'évasement doit disparaître
                   tout seul en petit (critère 3) — c'est l'intensité qui le règle (Q2).
3. Mots            [donné] VALMONT, Thermes, Bassin extérieur, Hammam, Rückzugsraum, Mélèze, minimum, 34 °C,
                   Cabine 12 ; la ligne « 34 °C · Bassin extérieur → 07:00–22:00 » (critère 4).
4. Personnalité    [donné] minéral, apaisé, lisible.
                   [déduit] sobre (pas expressif) ; ni froid ni « bien-être » : chaleur de la main (le ciseau), pas de
                   la rondeur ; contemporain (Zumthor : la matière nue, aucun ornement) avec une mémoire classique ;
                   fait main mais régulier ; calme ; léger à moyen ; largeur normale, capitales selon Q3.
5. Références      [donné] inscriptions romaines taillées, capitales gravées des fontaines de village, Zumthor ;
                   refusés : Optima « de pharmacie », capitales romaines solennelles, linéales géométriques.
                   [déduit] on prend aux inscriptions leur GESTE (l'incision, la coupe nette, la pointe à plat), pas
                   leur cérémonie (empattements, contraste fort, proportions canoniques) ; aux fontaines, la capitale
                   vernaculaire, plus simple ; à Zumthor, la précision et l'absence de détail décoratif.
6. DA retenue      [déduit] « L'entaille » : une linéale humaniste incise — le trait du ciseau, qui s'ouvre à ses bouts
                   libres et y est coupé en creux ; contraste faible ; capitales à la mémoire romaine, apaisées.
                   Écartées : la capitale romaine à empattements (solennelle, « monument ») ; la linéale géométrique
                   (refusée) ; l'Optima (fût creusé de bout en bout, contraste calligraphique, rondes souples :
                   « pharmacie ») ; les rondes « bien-être » (refusées).
                   Idée forte : l'évasement aux bouts libres, tenu PARTOUT (fûts, bras, diagonales, courbes, chiffres,
                   tirets, ! et flèches), jamais aux jonctions. Où il vit : Q1. Jusqu'où : Q2.
7. Outil / base    [déduit] le ciseau (incision). Aucune base de la forge ne le dessine : base `sans` (trait sans
                   contraste marqué, sans empattement, g simple par défaut) ; je m'en écarte par un TRAIT NOUVEAU écrit
                   dans les recettes (`_trait_c`, `arc_c`, `courbe_c` dans bisse_recettes.py) : contour à bords courbes,
                   coupe concave aux bouts libres, bout joint laissé droit. Écartées : serif (empattements, charpente
                   d'Arial), pinceau et calame (écriture, « ancien »), course (ronds carrés, technique).
8. Signatures      [donné + déduit, à valider]
                   1) les bouts libres s'évasent et sont coupés en creux — b d h i k l m n p q r u v w x y z,
                      H I K L N P R T U V W X Z, bras de E F, 1 2 3 4 7, - – —, !, flèches
                   2) les bouts des courbes ouvertes, même geste, plus doux (il entre dans la contre-forme), coupés en
                      travers du trait — a c e g r s t, l (pied), C S, 2 3 ; à dessiner : f j y J G 5 6 9
                   3) [donné] pointes coupées à plat, jamais aiguës — A V W M N v w, et la tête des flèches (Q4)
                   4) [donné] M aux jambages écartés, pointe du milieu sur la ligne, coupée à plat
                   5) le point, une forme pour tous (Q5) — i j ä ö ü Ä Ö Ü . : ; · ! ?
8 bis. Charte      [proposée] une décision par point, tenue sur tous les caractères qu'il touche (règle 42) :
                   - fins des courbes ouvertes : évasées sur le même angle (≈ 28°), coupées en travers du trait, en
                     creux léger ; en haut comme en bas (a c e g r s t l C S 2 3, puis f j y J G 5 6 9)
                   - têtes et pieds des fûts : un bout LIBRE s'évase et se coupe à l'horizontale, en creux ; un bout
                     qui entre dans un autre trait reste droit (pas de congé sous la barre du T, pas d'éperon) ; un
                     bout qui touche une panse ne s'évase que vers l'extérieur (pied du a et du d, tête du q et du g,
                     pied du b, tête du p) ; un bras posé sur une ligne garde ce bord droit et s'évase vers
                     l'intérieur (haut du E F T Z 7, pied du L Z z 2)
                   - angles intérieurs : vifs, tous (l'arête de la pierre) — E F L T Z z 2 4 5 7 ; aucun congé
                   - diagonales et pointes : diagonales droites (règle 10 : N M Z tenues aux deux bouts), bouts libres
                     évasés comme les fûts ; toutes les pointes coupées à plat, un plat d'environ un trait
                     (A V W M N v w, les flèches selon Q4)
                   - rondes : ovales droits (axe vertical), contraste faible (haut et bas des rondes ≈ 0,9 du trait :
                     à dessiner) ; l'O capital selon Q3 ; aucune forme géométrique (pas de cercle en bas de casse)
                   - becs et crochets : un seul crochet, celui du t, repris par l, j, f et la descendante du g (le y
                     garde sa queue droite, une diagonale du ciseau) ; le drapeau du 1 est une diagonale du ciseau
                     coupée en travers
                   - point et accents : la forme de Q5 partout ; aigu, grave, circonflexe et cédille sont des traits
                     du ciseau (bout libre évasé), à la graisse du texte (règle 12), hauteur réduite sur les capitales
                   - flèches : un fût du ciseau (sa queue s'évase), centrées sur l'axe des chiffres comme les tirets
                     (règle 27), larges comme un M, tête des deux tiers de la capitale ; la tête selon Q4
                   - ° : un anneau rond (pas l'ovale du o), sans bout libre donc sans évasement, un peu plus léger que
                     le trait (règle 1 ter) mais plus grand que d'ordinaire : son œil doit rester ouvert de loin et
                     dans la vapeur ; posé à la hauteur des capitales, crénage °C serré
                   - chiffres elzéviriens : la même main (bouts libres évasés, pointes à plat) ; 0 1 2 sur la hauteur
                     d'x, 3 4 5 7 9 descendants, 6 8 montants ; pour le texte courant (voir 11)
                   écarts : le l à pied (le crochet du t) — seule lettre qui sort du « fût droit » : en 10 pt, l, I
                   et 1 doivent se distinguer (règle 17) et le cahier des charges refuse l'empattement ajouté au I.
                   Une idée que tu proposerais « si tu veux » se montrera sur toute sa famille, avec et sans.
9. Réglages        [déduit] hauteur d'x 520 (texte en 10 pt) ; capitales 700, ascendantes 750, descendantes −210 ;
                   contraste faible ; graisses : Light 300 (fût 55 u), Regular 400 (70 u), Medium 500 (85 u), axe
                   200-600 pour garder de la marge ; pas de pente ; évasement esquissé de 14 % à 36 % du demi-trait,
                   plus une part fixe (il reste visible dans le Light des titres) : Q1, Q2.
                   [manque] la largeur des capitales : Q3.
10. Formes         [donné] g à un étage ; a et e ouverts et généreux.
                   [déduit] a à deux étages (un a à un étage fait « géométrique », refusé ; la bouche reste grande) ;
                   y à queue droite ; l à pied (écart de la charte) ; I bâton (pas d'empattement) ; 1 à drapeau ;
                   0 plein, plus étroit que le O ; 7 simple ; t à crochet ; R à jambe droite (l'inscription) ;
                   4 fermé. [manque] la forme du point : Q5 ; la tête des flèches : Q4.
11. Contraintes    [donné] capitales, minuscules, français et allemand (é è ê à ç ä ö ü ß), chiffres alignés et
                   elzéviriens, ° % & € CHF – — « » ' :, flèches ← → ↑ ↓ ; trois graisses, police variable.
                   [vérifié dans la forge] présents : é è ê à ç ä ö ü Ä Ö Ü (composés), ° % & € – — « » ' ’ : ·,
                   chiffres alignés (tabulaires au choix, pour toute la police). MANQUENT et sont à dessiner :
                   - ß (et je propose ẞ, la capitale, pour la signalétique en capitales) ;
                   - les flèches ← → ↑ ↓ (déjà dessinées pour l'esquisse, trois têtes possibles) ;
                   - les chiffres elzéviriens (10 glyphes) — ET la construction de la forge n'écrit que les
                     fonctions `liga` et `calt` : pas de `onum` pour les appeler, ni de `tnum`/`pnum` au choix.
                     Il faudra soit ajouter `onum` au moteur de la forge (un travail sur la forge elle-même, à faire
                     avec son accord, skill font-forge § 6), soit livrer les elzéviriens dans une seconde police
                     (« Texte »). À trancher au tour 2 ; je propose : alignés tabulaires par défaut (horaires,
                     cabines, températures), elzéviriens proportionnels pour la brochure.
                   - pas d'axe de taille optique (un seul dessin pour 30 cm et 10 pt) ; pas d'italique demandé.
                   La forge dessine les FORMES : la profondeur de gravure, le V de l'incision dans la pierre ou le
                   laiton se font à la gravure.
12. À éviter       [donné + déduit] l'Optima « de pharmacie » (fût creusé de bout en bout, contraste calligraphique,
                   rondes molles) ; la capitale solennelle (empattements, contraste fort, canon strict) ; le
                   géométrique (cercle, a à un étage) ; le « bien-être » (bouts arrondis, maigre, rond) ; un évasement
                   qui devient empattement (le poussé en Light) ; des points et accents qui disparaissent dans la
                   vapeur ; deux flancs qui se collent en Medium.
13. Nom            [à moi] Bisse, Lauze ou Cippe (§ 5).
```

## 2. Les tensions et les ambiguïtés

1. **Romain sans monument.** « Inscriptions romaines taillées » (aimé) contre « capitales romaines trop solennelles » et
   « sans faire monument historique » : je garde le geste romain (incision, coupe nette, pointe à plat), je laisse
   l'empattement (refusé de toute façon) ; reste le rythme des largeurs, qui fait la solennité → **Q3**.
2. **Le geste décrit EST la construction d'Optima** (fût aminci au milieu, évasé aux bouts, sans empattement), qui est
   refusée « de pharmacie ». Ce qui l'en sépare : où vit l'évasement (**Q1**), un contraste faible plutôt que
   calligraphique, des coupes nettes et creusées, des capitales moins canoniques.
3. **Critère 3 avec une seule police** : visible en grand, invisible en petit, sans axe de taille optique. Les
   esquisses montrent que les deux intensités disparaissent à 16 px et en 10 pt ; la différence est en grand → **Q2**.
4. **« Jamais aigu, pour éviter l'effet flèche »** pour V et A, mais des flèches ← → ↑ ↓ lues de loin → **Q4**.
5. **« Pas d'empattements ajoutés »** contre le 10 pt « aussi lisible qu'une humaniste » : sans empattement, l = I.
   Je tranche (déduit) : un l à pied, seul écart de la charte.
6. **Le Light pour les titres en grand** : l'évasement se voit surtout sur les traits épais ; proportionnel au trait,
   il serait minuscule en Light, et poussé il y devient un petit empattement → une part fixe de l'évasement + **Q2**.
7. **La vapeur et la gravure** : les déliés fins disparaissent dans la vapeur et se gravent mal → contraste faible,
   contre-formes ouvertes, point assez gros (déduit). Et un mot à plusieurs dessins : « coupées net, légèrement
   concaves » — je le lis : coupe en travers du trait, creux d'environ 5 à 12 % de la largeur du bout.
8. **« Chiffres alignés et elzéviriens »** : la forge n'a ni les elzéviriens ni la fonction qui les appelle (§ 1, 11).

## 3. Les esquisses

Toutes tracées par la forge, depuis la copie des recettes de la police de travail (`forge/bisse.json`,
`forge/bisse_recettes.py`), par `forge/out_valmont/planche_valmont.py` (qui dessine sans construire, comme
`nuancier.py`). Le geste est dessiné sur une trentaine de lettres ; ce qui n'est pas encore redessiné est dit plus bas.

| Image | Ce qu'elle montre |
|---|---|
| `cadrage/images/t1-forme.png` (+ `-0`, `-1`, `-2` par option) | **Q1.** Trois façons de faire vivre la même ouverture : A fût creusé (Optima), B entaille en courbe, C entaille à pans (l'arête du chanfrein se voit : c'est la version « pans droits » de la règle 38, à côté de la version en courbe). « In » en très grand (Medium), VALMONT (Regular), Thermes (Light), une ligne de mots-tests. |
| `cadrage/images/t1-intensite.png` (+ `-0` repère, `-1` prudent, `-2` poussé) | **Q2.** Sans geste (repère), prudent, poussé — sur VALMONT espacé (Medium), « In » en très grand, Thermes Hammam (Light), une ligne en 10 pt imprimé (300 dpi), puis à 16 px à l'écran et agrandie ×4. À 16 px les trois sont identiques : le critère 3 tient. |
| `cadrage/images/t1-pousse-maigre-gras.png` | Le poussé aux deux bouts de l'axe (fûts de 40 et 100 u) : en maigre, les pieds du A, du k, du x se lisent déjà comme de petits empattements ; en gras, aucun bord ne se croise (règle 37). |
| `cadrage/images/t1-capitales.png` (+ `-0`, `-1`, `-2`) | **Q3.** VALMONT espacé et « THERMES · HAMMAM · BASSIN EXTÉRIEUR » à la romaine, romaines adoucies, régulières. |
| `cadrage/images/t1-fleches.png` (+ `-0`, `-1`, `-2`) | **Q4.** ← ↑ → ↓ et la ligne du critère 4, « 34 °C · Bassin extérieur → 07:00–22:00 », avec trois têtes de flèche. Elle tient sur une ligne. |
| `cadrage/images/t1-point.png` (+ `-0`, `-1`, `-2`) | **Q5.** Rückzugsraum · Öl et une ligne d'horaires avec le point rond, en losange, en triangle d'inscription. |
| `cadrage/images/t1-bases.png` | Pourquoi la base `sans` : les bases de la forge avec les mots du projet (nuancier). Aucune ne fait le geste ; la sérif a des empattements, le pinceau écrit. |
| `cadrage/images/t1-coherence-esquisse.png` | La planche de cohérence (`coherence.py`) de l'esquisse, en Light et Medium : elle montre ce que la charte tient déjà et ce qui reste à dessiner. Document de travail, pas une proposition. |

**Déjà dessiné avec le geste** : n h m u r i l b d p q a c e s t g k v w x y z · H I L T E F N M A V W X Z P R K U C S ·
1 2 3 4 7 · - – — ! ? · ← → ↑ ↓ ; le point (trois formes). M à jambages écartés ; l à pied.
**Encore la base dans l'esquisse** : f j y(crochet) J G Y · 0 5 6 8 9 · les barres du t et du f · accents, virgule,
guillemets, ° & % € · le contraste des rondes (O o encore à trait constant).
**Contrôle** : `python3 check.py bisse.json` → « OK — aucune alerte » (après trois corrections, voir LOG) ; la
police n'est ni construite ni livrable (`faire.py` non lancé, comme demandé).

## 4. Les questions (aussi dans `cadrage/questions.html`)

**Q1 — L'évasement : le fût entier se creuse, ou il s'ouvre seulement aux bouts ?**
Tu as écrit « le trait est plus fin au milieu du fût et s'évase légèrement aux extrémités, comme une entaille ». Ça se
dessine de deux façons. A : le fût se creuse sur toute sa hauteur, c'est exactement la construction d'Optima. B et C :
le fût reste droit et ne s'ouvre qu'à l'approche du bout, comme le dernier coup de ciseau (B en courbe, C par un pan
droit). Je recommande B. *Image : `images/t1-forme.png`.* Par exemple : « B », « B, mais plus court », « C seulement
sur les capitales »… ou dis-le avec tes mots.

**Q2 — Jusqu'où pousser le geste ?**
Ton critère 3 est tenu par les deux intensités (rien ne se voit à 16 px ni en 10 pt). En grand, le prudent se sent sans
se voir ; le poussé se voit à trois mètres, mais en Light il commence à faire un petit empattement. *Image :
`images/t1-intensite.png`.* Par exemple : « prudent », « poussé », « entre les deux » (ma recommandation : c'est le
réglage de toutes les autres planches), « poussé mais moins creusé »… ou dis-le avec tes mots.

**Q3 — Les capitales de VALMONT : à la romaine, ou régulières ?**
Ce qui rend une capitale solennelle, sans empattement, c'est le rythme de ses largeurs (O rond et large, M N larges,
L E S étroits) ; ton logo est en plein dedans. A à la romaine, B romaines adoucies (ma recommandation), C régulières.
*Image : `images/t1-capitales.png`.* Par exemple : « B », « comme les fontaines de mon village, plus étroites »,
« B mais un O bien rond »… ou dis-le avec tes mots.

**Q4 — Les flèches de la signalétique : pointe coupée comme le A, ou pointe vive ?**
Le fût de la flèche est un trait du ciseau ; la tête : A chevron à pointe coupée (le V couché), B triangle plein à
pointe coupée (ma recommandation), C triangle plein à pointe vive, la seule pointe aiguë de la police. *Image :
`images/t1-fleches.png`.* Par exemple : « B », « B mais une tête plus petite », « comme les flèches de tel lieu »… ou
dis-le avec tes mots.

**Q5 — Le point : rond, losange, ou triangle d'inscription ?**
Une forme pour tous : i j ä ö ü . : ; · ! ?. A rond, le plus discret ; B losange, deux coups de ciseau (le choix sage) ;
C le triangle des inscriptions romaines, pointe en bas coupée à plat (le plus singulier, et il va bien avec ton « · »).
*Image : `images/t1-point.png`.* Par exemple : « C », « losange plus petit », « triangle pour le · seulement » (je te le
montrerai, mais je déconseille deux points différents)… ou dis-le avec tes mots.

## 5. Le résumé, les noms, et la question

```
<Nom> — pour les Thermes de Valmont, en texte et en titrage : une police variable, Light 300 – Regular 400 – Medium 500.
DA : l'entaille — une linéale humaniste taillée au ciseau (plutôt que l'Optima ou la capitale romaine à empattements).
Outil : le ciseau du tailleur de pierre, dessiné comme un trait nouveau sur la base sans de la forge.
Signatures : bouts libres évasés et coupés en creux ; pointes coupées à plat (A V W M N v w, flèches) ; M aux jambages écartés ; a, e ouverts et g simple ; le point de Q5.
Charte : bouts libres évasés et creusés, jonctions droites ; angles intérieurs vifs ; pointes à plat ; rondes ovales à contraste faible ; un seul point partout — un écart : le l à pied.
Proportions : hauteur d'x 520, capitales selon Q3, contraste faible ; axe 200-600 ; évasement selon Q1 et Q2 (recommandé : entaille en courbe, entre prudent et poussé).
Mots de test : VALMONT, Thermes, Bassin extérieur, Hammam, Rückzugsraum, Mélèze, minimum, 34 °C, Cabine 12 ; « 34 °C · Bassin extérieur → 07:00–22:00 ».
À éviter : l'Optima de pharmacie, la capitale solennelle, le géométrique, les rondeurs « bien-être », un évasement qui devient empattement.
Je pars là-dessus ?
```

Trois noms (à vérifier dans les catalogues avant de figer ; aucun n'est dans `forge/polices/`) :

- **Bisse** — les bisses du Valais : des canaux taillés à flanc de roche qui portent l'eau des glaciers aux villages.
  L'eau, la pierre taillée, le Valais, en un mot court.
- **Lauze** — la dalle de pierre des toits alpins, fendue et posée à plat : minéral, sans apprêt.
- **Cippe** — la petite borne de pierre gravée des Romains, qui marquait une limite ou indiquait le chemin : une
  inscription qui sert de signalétique.

**Je pars là-dessus ?** Réponds aux cinq questions (dans la page ou ici), corrige ce qui ne va pas dans la fiche, et
choisis un nom ; au tour 2 je montre la fiche et la charte mises à jour avec l'esquisse retenue, ß, les accents et les
rondes dessinés.
