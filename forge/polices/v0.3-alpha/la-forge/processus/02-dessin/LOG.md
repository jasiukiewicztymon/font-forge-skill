# Journal de bord — la police de la forge (modèle : claude-opus-5-5)

Une entrée par étape : l'heure, la commande et son résultat, ce que j'ai regardé et vu, les retours en arrière.

## 14:07 — Lecture
- Lu : `cadrage/00-demande.md` ; skills generate-font (§ 3, 6, 8, 10), fiche-da.md (rubrique 8 bis), font-forge
  (en entier), font-forge-drawing-rules (en entier, règles 37–42 bis), font-forge-qa ; guides 01, 03, 04, 07, 08, 10
  (« Une forme à la demande ») ; `python3 aide.py`.
- `python3 nouveau.py` : six bases. `forge/polices/` ne contient que `alpha-test/` (Arpent, Encre, Faste, Roseau,
  Sillage Texte, Sillage Titre). Je ne pars d'aucune d'elles comme police : je pars d'une BASE (un outil).
- Noms déjà pris par la forge (README de `polices/`) : Arpent, Faste, Sillage, Encre, Roseau, Criniere, Larsen,
  Fulgure, Ornière, Crampon, Cadrant, Routage, Cuivre, Terreau, Graine, Semence, Brumell, Sceptre, Hanovre, Kaiten,
  Sumi, Estampe, Fondation, Lueur, Enclume, Burin, Arcade, Intaille, Lapide, Entaille, Bisse.

## 14:18 — Nom, base, et l'outil qui manque
- Nom : **Calque** (le papier calque des plans, sur lequel la pointe suit un gabarit posé dessous). Vérifié : deux
  recherches web (« "Calque" typeface font », « Calque font foundry ») ne trouvent aucune police de ce nom (seulement
  Calce, Calvique, Calvus…) ; absent de la liste des polices de la forge. Recherche non exhaustive : dit dans le rapport.
- `python3 nouveau.py sans "Calque"` → `calque.json`, `calque_recettes.py`. Base `sans` : c'est la seule plume ronde à
  trait constant qui porte un axe de pente (0–12°) et des graisses jusqu'à 700. `course` (ronds carrés, coupes en biais)
  et les bases à contraste sont écartées par l'outil du brief.
- `peek.py` de la base (`out_calque/base-lettres.png`, `base-mot.png`) : linéale géométrique, O en cercle, bouts coupés
  à plat, panses tangentes aux fûts. Tout ce que le brief refuse (« géométrique à cercles parfaits ») ou ne demande pas.
- Constat : le moteur ne connaît que des bouts coupés (perp, h, v). Le brief veut des bouts en demi-cercle. Lu `pen.py`
  (Stroke, Line, _contour) et `check.py` (REPÈRE, FAUX POINT, BOUT CACHÉ). Décision : la pointe ronde s'écrit dans MA
  copie des recettes (classe Glyph), pas dans le moteur :
  - `seg` et `stroke` ferment chaque bout libre par un demi-cercle (deux quarts de cercle) DANS le contour du trait
    (une « capsule ») : pas de disque séparé, sinon FAUX POINT verrait un point au pied de chaque fût ;
  - un bout coupé sur un repère devient tangent : le centre de la pointe recule sur l'axe de w/2 / |sin| ;
  - un bout caché reste coupé (il est dans l'encre d'un autre trait).
- Premier état (`out_calque/etat0.png`, recettes de la base telles quelles, pointe ronde appliquée d'office) : les
  bouts ronds tiennent sur les repères. Défauts attendus : coins de E et L en deux bosses (deux centres différents),
  sommets de A et v à deux bosses (les « plats » de la base), barre du e qui sort à gauche, pieds du a. Il faut
  redessiner les recettes autour du CENTRE de la pointe, pas seulement changer les bouts.

## 14:21 — Fiche et charte
- Écrit `cadrage/FICHE.md` (gabarit fiche-da.md) : chaque rubrique donnée / déduite / décidée, la DA retenue et les
  trois écartées, cinq signatures avec leurs lettres, la charte point par point (signes, ponctuation et point compris :
  « le point est l'empreinte de la pointe », la virgule un trait court de la même pointe), les tensions du brief.

## 14:26 — Esquisses A et B
- Réécrit le bas de casse dans `calque_recettes.py` autour du centre de la pointe (o c e n h m u r b d p q g a s f t j
  i l k v w x y z), avec un aiguillage `"esquisse"` (A / B) le temps de choisir ; R I O 1 0 adaptés (panse partie de
  l'axe du fût, I à barres, 1 à drapeau droit, zéro pointé de l'empreinte).
- Styles d'esquisse : `out_calque/esquisse-A.json` (normographe strict : arches nées tangentes dans le fût, panses en
  anneau tangent, ovales tendus 0,64, lettres étroites et égales, fins des courbes à 36°) et `esquisse-B.json`
  (normographe humaniste : arches et panses qui partent du fût en biais à 142°, ovales 0,57, o plus large que n, fins
  à 50°).
- 1er essai B : arche trop haute (ry = 0,58 de la hauteur) → n en ogive ; o trop étroit (0,79 de sa hauteur) ; crochet
  du f fini à 50° → une goutte en gras. Corrigé : épaule ry = 0,98 rx, o +20 u, n +14 u, crochet du f à 66°, plus large.
- `python3 planche_texte.py out_calque/esquisses.png "n a e g R k  forge  Il1 0O rn m" esquisse-A esquisse-B` et
  `peek.py … eskB-gros.png "n a e g R k" 52,124 0.55`. Vu :
  - A : étroite, régulière, ovales carrés : ça lit « dessin technique », presque une police de code ; « rn » et « m »
    se rapprochent (arches nées dans le fût, même largeur partout) ;
  - B : plus ouverte et plus calme, la fourche vive des arches montre le second passage ; le f et le g se lisent.
  - Défaut vu sur B : le pied du a — la panse touche la ligne à côté du pied rond du fût, deux bosses sur la ligne de
    base (en gras surtout). À reprendre : la panse finira dans le pied du fût (coin du stylo).
- **Choix : B**, « normographe humaniste ». Écrit dans la fiche. Le code de A sort des recettes.

## 14:34 — Tout l'alphabet, puis la première construction
- Bas de casse sans le code de A (une seule direction dans les recettes). Le a refait deux fois : (1) panse finie à
  plat dans le pied du fût → une panse en goutte, contre-forme à angle droit, laid : abandonné ; (2) la panse du d en
  petit, en biais en haut et en bas (`out_calque/a.png`) : retenu.
- Capitales réécrites autour des centres de la pointe (`out_calque/caps.png`, `caps2.png`) : E F L à barres parties de
  l'axe du fût (le coin est le bout rond du fût), panses D P R B parties de l'axe, pointes A V W M au même centre avec
  le dépassement des rondes, Y en fourche à un centre, O ovale (540 de contre-forme au lieu de 640).
- Chiffres (`out_calque/figs.png`) : 0 étroit pointé, 1 à drapeau, 2 tangent jusqu'au centre du pied, 4 fermé, 5 et 7
  à coins du stylo. Défaut vu : le haut du 7 coupé carré (barre cachée à droite au lieu de finir au centre) → corrigé.
- Ponctuation, signes, accents, signes manquants (`out_calque/p1…p5.png`) : $ * < > [ \ ] ^ _ { | } ~ … ÷ ± ≈ ≠ ≤ ≥
  ← → ↑ ↓ ✓ ✗, espace fine U+202F. Retours en arrière :
  - virgule droite = une barre oblique, se lit « / » → trait court en quart d'ovale (part droit de l'empreinte, tourne) ;
  - ~ et ≈ en demi-ovales : tangentes verticales, bord replié en gras → onde raccordée à mi-pente (150°→30°, 210°→330°) ;
  - signes à largeur fixe (430) : × ^ bouchés en gras → largeur 370 + 0,8 w (règle 1 bis : on élargit, on n'allège pas) ;
  - accents donnés par leurs boîtes : en gras l'aigu redevenait un point → donnés par la longueur du trait (centre à
    centre), la boîte grandit avec la pointe ; cédille à rayons qui suivent le trait ;
  - guillemets à 30° : en gras les deux chevrons se soudent (FORME) → chevrons à 45°, pas = 2,19 w + 42.
- `python3 check.py calque.json` : 7 BOUT CACHÉ, CONTRE-FORME (G, gorge du a), FORME (guillemets) → corrigés un par un :
  fût du I et du T entre les axes des barres ; queue du Q partie DANS la contre-forme (bout rond, pas caché) ; début du
  9 non déclaré caché (il est dans son propre trait) ; seconde arche du m partie de l'axe de la PREMIÈRE arche (le fût
  du milieu n'est droit que sous l'épaule) ; gorge du a écrite comme une cote (puis angle de l'épaule linéaire en w :
  calculé par dichotomie, il levait FIDÉLITÉ 18,5 u) ; G : quart bas droit plus bas, la barre se pose sur un fût droit.
  → « OK — aucune alerte ».
- æ et Æ dessinés ; æ raté au premier essai (le haut du e parti de la mauvaise moitié de l'épaule) → corrigé.

## 14:43 — Première construction
- `python3 faire.py calque.json` (1 min 23) → 2 alertes (BOUT CACHÉ æ, CONTRE-FORME Æ), corrigées → **LIVRABLE**,
  60 lettres et chiffres redessinés (restés de la base : o, 8 — deux anneaux, inchangés par nature).
- Regardé `epreuve.png` et `epreuve-petit.png` : se lit comme une linéale humaniste arrondie. Défauts vus :
  - le l à queue se lisait comme une petite capitale (« le » → « Le », « lettres » → « Lettres ») : queue trop longue,
    trop plate → rayon 44 + 0,4 w au lieu du pied du t, arrêtée à 296° (un crochet qui remonte, pas une barre) ;
  - capitales trop serrées après E F L (« DEF », « KLM ») : approche droite +0,30 (E F Œ Æ), +0,25 (L) en `sb_adj`.

## 14:47 — Contrôles de lecture
- `python3 coherence.py calque.json out_calque/coherence.png` (400 et 700) : les huit lignes de la charte ont la même
  fin (demi-cercle) — courbes, fûts, coins, pointes, rondes, crochets, points et accents, signes. Aucune lettre ne diffère
  de sa ligne.
- `python3 check.py calque.json --limite` : 126 u (Æ cède : trou du A à 128 u) → Æ élargi (xJ 0,60 CAP + 0,7 W) →
  128 u (la bouche du e cède à 130). Le 700 (124 u) tient, avec 4 u de marge.
- Revue en grand (`rev-bdc1.png`, `rev-bdc2.png`, `rev-caps1/2.png`, `rev-obl.png`) aux deux graisses extrêmes et en
  pente 10° : crochet du f agrandi (pour le logo : 1,12 r, ovale 1,30 de large, fin à 60°, barre plus longue des deux
  côtés) ; jonction du K et du k remontée (0,34 CAP et 0,28 X, jambe à 30–36 % du bras) : le bras partait trop bas.
- Capitales trop serrées vues dans `caps-test.png` : cause trouvée en mesurant le GPOS, E→F créné de −65 u :
  `"kern_ouvert_droit"` contenait E (le crénage tirait la lettre suivante dans le bras). E retiré.
- ✗ ressemblait au X à 400 : réduit à 0,62 capitale, centré sur l'axe des chiffres.
- `blancs.py` comparé à Titillium Regular et Liberation Sans (`ref/`) : à 400, blanc n-n 124 u (1,63 fût) contre 139
  (1,85) chez Titillium, médiane 91 contre 113, 63 paires sous un tiers de fût contre 1 : trop serré (le paragraphe
  paraissait condensé). `"sb_stem": [86, 64]` → 142 u (1,87), médiane 108, 20 paires.
- Regular un peu clair au paragraphe 18 px (fût/hauteur d'x 0,143 ; Liberation 0,17, Titillium 0,15) → 400 = 80 u
  (0,151), 500 = 95, 600 = 110.
- Chiffres proportionnels à la demande : `FONCTIONS = {"pnum": …}` (les dix chiffres redessinés en .pnum). Vérifié
  dans la police construite : one 550 (tabulaire) / one.pnum 389.
- L : bras allongé à 0,53 capitale (« Lance » se lisait « lance » à 16 px). Trait d'union : approche 0,85 (r- à 6 u en gras).

## 14:58 — Les images des critères
- Écrit `scratchpad/work/planches.py` (hors du dépôt : un outil de regard, pas une recette) : rendu PIL + raqm de la
  police CONSTRUITE, axes wght et slnt posés, features (pnum) ; une ligne peut mêler droit et penché (citation).
- `python3 planches.py "out_calque/Calque[slnt,wght].ttf" out_calque/criteres` → critère 1 à 5, mots-tests, signes.
  Regardé chaque image en grand :
  - critère 1 : « forge » Bold à 400, 96, 48, 32, 24 px et les 24 px agrandis ×8 — le crochet du f et sa barre restent
    séparés, le bras du r ne touche pas le g ;
  - critère 2 : à 16 px, « Lance » se lisait « lance » (L court) → bras du L allongé, refait : bon ; l I 1 | 0 O rn m
    _ - distincts, le point central du zéro tient en un pixel gris ;
  - critère 3 : paragraphe d'abord trop serré, refait après `sb_stem` ; maintenant une linéale humaniste au gris égal ;
  - critère 4 : colonnes alignées, liseré à droite ; trois rangées de dix chiffres de même longueur ;
  - critère 5 : citations à −10° au milieu du texte droit ; un espace parasite avant la virgule venait du script, corrigé.
- Signes : ✗ se lisait × (et X) → une croix d'un trait droit et d'un arc tendu, de la taille de la coche. Premier essai
  de l'arc parti par le grand côté (un cercle entier !) → petit arc forcé. ° : anneau en ovale 0,57 (la charte : jamais
  un cercle) et plus grand (œil ouvert en gras) ; cédille : bout du haut rond aussi (le glyphe ¸ seul montrait une coupe).

## 15:02 — Construction finale
- `python3 faire.py calque.json` → **LIVRABLE**, aucun contrôle en alerte ; 60 lettres et chiffres redessinés.
- `python3 check.py calque.json --limite` → fût maxi 128 u (bouche du e à 130) ; 700 = 124 u : tient, 4 u de marge.
- `python3 coherence.py calque.json out_calque/coherence.png` → même fin de trait sur les huit lignes, signes compris.
- Police : 189 glyphes, 174 caractères ; aucun caractère du cahier des charges absent (vérifié dans la table cmap) ;
  instances Light → Bold et leurs obliques ; features calt (trait d'union bas de casse), pnum.

## 15:07 — Livraison
- `livraison/` : `Calque[slnt,wght].ttf` et `.woff2` (build de 15:02), `sources/` (calque.json, calque_recettes.py,
  planches.py), `images/` (épreuve, épreuve en petit, cohérence, critères 1–5, mots-tests, mots-tests en petit,
  signes, esquisses A/B), `RAPPORT.md`.
- Après le build : seul un commentaire de `calque_recettes.py` a changé (largeur du 0 en mots) ; aucune cote.
- Mesuré pour le rapport dans la police construite : O 672 u, 0 444 u au Regular ; _ 502 u sous la ligne, - 243 u sur
  l'axe des chiffres ; 6 577 paires de crénage.

## 15:14 — Relecture de la session : æ, a gras, espace du critère 5
Demandes de la session qui orchestre, après sa relecture en grand (rendus `verif/forge/out_calque/v-acae.png`,
`v-acae400.png`, `v-pm.png`, `v-pv-crop.png`), puis de la personne. Ses mots, tels quels :
« le + dans le symbol plus ou moins devrait rester carré, retravaille la virgule pour une courbe plus arrondu et enlève
le point du zéro » ; « et le point du ; devrait être centré avec le - » ; « et la meme chose pour le : comme pour le ;
convernant le point du haut » ; « le - devrait être aligné sur le répère du milieu selon v-pv-crop.png et les point du
haut de ; et : devrait être placé juste au dessus de ce repère ».

- Recettes d'avant sauvegardées : `out_calque/recettes-avant-relecture.py` (et `out_calque/avant/` pour les rendre).
  Mesures avant / après : `scratchpad/work/mesure.py` (copié dans `livraison/sources/`).
- 1. **æ** : le pied rond du fût du a dépassait entre les deux panses (téton et deux encoches, vus dès 48 px). Dans æ le
  fût part maintenant du point où la panse du a revient sur son axe (bout rond centré là, qui couvre le bout caché de la
  panse) : plus de pied sous la jonction. Haut de æ revu dans la même passe : le haut du e part de l'axe de l'épaule
  (fourche vive, comme la seconde arche du m) — gardé.
- 2. **a gras** : contre-forme de la panse, hauteur avant 214 / 169 / 99 u (300 / 400 / 700) : 58 % du Regular en
  gras. Après : l'axe du haut de la panse MONTE avec la graisse (0,512 X + 0,345 dw au lieu de 0,53 X − 0,10 dw), la
  panse se resserre moins (`C.cnt(232, 0.7)`), l'épaule finit plus haut en gras (146° − 0,5 (w − 52)) :
  202 / 170 / 119 u, soit 70 % du Regular. Gorge : 110 / 94 / 50 u (avant 86 / 83 / 62). Premier essai de la loi
  d'épaule (pente −0,65) : FIDÉLITÉ 2,9 u sur a et æ (l'angle tournait de 18° entre deux masters) → pente −0,5 :
  2,1 u. Le e n'a pas bougé.
- 3. **critère 5** : « nulle part ».La règle » — l'espace qui ouvre un morceau était perdu dans `planches.py`. Corrigé.
- 4. **±** : avant, barre 434 u et branche verticale 312 u (Regular), l'ensemble centré à 310 (sous l'axe). Après : le +
  du signe plus réduit à 0,86, carré (373 × 373 u au Regular, 404 × 404 en gras), le − de même largeur dessous,
  l'ensemble centré sur l'axe des chiffres (87–613 u au Regular, 40–660 u en gras : sous la capitale). Même logique pour
  ≤ ≥ : le chevron de < réduit à 0,86 sans changer ses proportions (avant : un chevron plus plat, 0,30 au lieu de 0,36),
  centré sur l'axe. ÷ garde le − entier : inchangé.
- 5. **virgule** : avant, un quart d'ovale (droit sous l'empreinte, tout le tour ramassé en bas : « un petit j »).
  Après : un seul arc de cercle (rayon 0,92 Lv), de 12° à −62° : il part de l'empreinte et tourne régulièrement d'un
  bout à l'autre. Même fonction pour , ; ’ ‘ “ ”. La cédille ne dérive pas de la virgule (un trait droit puis un
  crochet) : inchangée.
- 6. **zéro** : empreinte du centre retirée (0 et 0.pnum : la même fonction). Le 0 reste à 444 u contre 672 pour O
  (Regular). À 16 px (`critere-2-16px.png`, ligne « 0O v0.3 0,234 em ») : 7 px contre 11 px de large — distincts, mais
  moins vite qu'avec le point ; en contexte (v0.3, 0,234) aucun doute.
- 7. **trait d'union** : avant, centré à 350 (axe des chiffres) et hyphen.bdc à 265 après une minuscule (calt). Après :
  centré à 265 (X/2) partout ; hyphen.bdc et la règle APRES retirés (plus de calt). Ajouté À LA DEMANDE : hyphen.case à
  350, fonction `case` (`font-feature-settings: "case"`), pour les capitales et les chiffres. – — et − restent sur
  l'axe des chiffres : ils servent entre chiffres (« wght 300–700 »).
- 8. **: et ;** : avant, point du haut de 450 à 530 u (Regular), de 406 à 530 (gras). Après : son bas à 277 u (X/2 +
  12) à toutes les graisses, il grandit vers le haut : 277–357 (Regular), 277–401 (gras). Point bas du : et virgule du ;
  sur la ligne de base. À 16 px, « ; : » se lisent à côté de « , . » (deux signes contre un).
- `python3 faire.py calque.json` (15:22) → **LIVRABLE** ; fidélité maxi 2,1 u (a, æ) ; 59 lettres et chiffres
  redessinés (le 0 sans point est redevenu l'anneau de la base). `check.py --limite` : 128 u, inchangé.
  `coherence.py` : même fin partout ; le trait d'union est maintenant plus bas que le tiret dans la ligne « signes »
  (voulu). Images régénérées et regardées : épreuve, épreuve en petit, cohérence, critères 1 à 5, mots-tests, signes,
  et trois avant / après : `relecture-avant-apres-reperes.png` (polices construites, repères x / milieu / base),
  `relecture-glyphes-avant-apres.png`, `relecture-a-ae.png`. Police, sources et images recopiées dans `livraison/`.

## 18:32 — Hauteurs des signes : les réponses de la personne
Contexte : un nouveau skill, `skills/font-forge-signs/SKILL.md` (lu), et l'outil `forge/hauteurs.py`. Six questions
posées à la personne avec des images faites sur Calque. Ses réponses, telles quelles :
« Q1 — L'axe de + − = < > × ÷ ± : c (près des minuscules)
Q2 — Les tirets – et — : a (les trois au milieu des minuscules)
Q3 — Le point médian · : a (au milieu des minuscules (aujourd'hui))
Q4 — Les flèches ← → ↑ ↓ : a (au centre des capitales, avec + et − (aujourd'hui))
Q5 — Les parenthèses et les crochets : a (comme aujourd'hui)
Q6 — Les guillemets anglais et l'astérisque : guillemets-H (“ ” en haut de la capitale (aujourd'hui)), etoile-haut (* en haut, appel de note (aujourd'hui)) »

- Mesure avant : `python3 hauteurs.py out_calque/Calque-avant-hauteurs.ttf --wght=400|700` →
  `out_calque/hauteurs-avant-400.txt`, `-700.txt`, planche `out_calque/hauteurs-avant.png`. Recettes d'avant :
  `out_calque/recettes-avant-hauteurs.py`.
- Recettes : `pc = 0.55*X` (292 u) pour + − = × ÷ ± < > ≤ ≥ ≈ ≠ ~ ; – et — sur X/2 comme le trait d'union ;
  hyphen.case et la fonction `case` retirés (`pnum` gardé). Flèches gardées sur 0,5 CAP (350), point médian sur X/2,
  parenthèses, guillemets anglais, astérisque et point haut de : ; inchangés.
- Le ± et ≤ ≥, centrés sur 292 à leur taille d'avant (0,86), passaient sous la ligne de base en gras (≈ −18 et −24 u).
  Réduits ensemble, en entier, à 0,70 : le + du ± reste carré, son − de même largeur ; le chevron de ≤ ≥ garde les
  proportions du <. Bas en gras : ± 19 u, ≤ ≥ 3 u (sur la ligne, pas dessous). Aucune branche raccourcie seule.
- `python3 faire.py calque.json` (18:34) → **LIVRABLE** ; `check.py --limite` 128 u inchangé ; `coherence.py` refait.
- Mesure après (`hauteurs-apres-400.txt`, `-700.txt`, planche `hauteurs-apres.png`), centres en u, 400 / 700 :
  – — 350 → 265 ; + − = × ÷ ± < > ≤ ≈ ≠ ~ 350 → 292 (≤ ≥ 291) ; → 350 = 350 ; · 265 = 265 ; - 265 = 265.
  Bas en 700 : ± 40 → 19 ; ≤ ≥ 35 → 3.
- Image avant / après avec repères (base, x/2, 0,55 x, cap/2, x, cap) : `out_calque/hauteurs-avant-apres.png`, sur
  « 2+2=4 x+y=z A+B a<b 1≤2 ±5 2×3 a≈b » et « a-b a–b a—b 300–700 A-B ». Regardée en grand (moitié « après » recadrée :
  les signes mathématiques sur la ligne bleue, les trois tirets sur la rouge). Premier rendu coupé à droite et repères
  illisibles → image élargie, repères nommés.
- Images régénérées et regardées : coherence, epreuve (faire.py), critère 1 à 5 (critère 2 et 4 contiennent - – =),
  mots-tests, signes ; recopiées dans `livraison/images/` avec les deux planches de `hauteurs.py`.
