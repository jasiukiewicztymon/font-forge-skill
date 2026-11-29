# Les contrôles : lire une alerte, trouver la cause, corriger

`python3 check.py <nom>.json` (ou `faire.py`). Une alerte se lit ainsi :

```
⚠ BOUT CACHÉ   k   3×  ex. [700] le bout d'un trait n'est pas dans l'encre ...
  ^test        ^glyphe ^nombre de cas ^graisse où ça arrive
```

Corrige dans cet ordre : d'abord ce qui plante, puis STRUCTURE / FIDÉLITÉ (la police ne s'interpole pas), puis le
dessin (BOUT CACHÉ, POINTE, MORCEAUX, CONTRE-FORME, REPÈRE…), enfin l'espacement (CONTACT, APPROCHE).
Regarde la lettre à la graisse nommée : `python3 peek.py <nom>.json out_<nom>/k.png "k" 122 0.8 --raw`
(122 = l'épaisseur du fût à cette graisse, lue dans `"weights"`). `--mesure` écrit ses bords en chiffres.

| Alerte | Ce qu'elle dit | Causes habituelles | Remède |
|---|---|---|---|
| STRUCTURE | les masters n'ont pas les mêmes points | un trait ou un point qui n'existe qu'à certaines graisses (`if`, seuil) | même recette à toutes les graisses ; aucune condition sur `w` |
| FIDÉLITÉ | une graisse intermédiaire n'est pas le dessin direct (seuil : 2,5 u) | `min`, `max`, `abs`, `round` ou une cassure dans une formule ; un point lu par échantillons ; `g.cale` sur une forme qui bouge beaucoup (un calage n'est pas linéaire) ; une pente forte sur un trait épais | formule linéaire ; lecture exacte (dichotomie) ; réduire ce que `cale` doit rattraper (une forme qui s'élargit moins vite) ; en penché : `"slant_mid": true`. Cinq masters est la règle ; n'en ajoute un sixième que si tout le reste est linéaire et que l'écart demeure |
| BOUT CACHÉ | un bout déclaré caché sort de l'encre | le trait part du bord de l'autre au lieu de son axe ; coupe mal orientée ; l'autre trait a rétréci en maigre | faire partir le trait de l'axe ; couper le long du bord de l'autre trait |
| POINTE | le bord d'une courbe se replie (boucle) | virage plus serré que la plume en gras | agrandir le rayon avec la graisse, ou laisser le moteur poser un coin (ne pas forcer une poignée) |
| MORCEAUX | un morceau se décolle ou un trou apparaît/disparaît selon la graisse | deux traits qui ne se recouvrent plus en maigre ; contre-forme qui se bouche en gras | allonger le recouvrement ; faire bouger la géométrie avec la graisse |
| JEU | un caractère du jeu commun manque (il s'affichera comme un pavé noir) | glyphe supprimé ou renommé dans les recettes | le redessiner ; la recette d'une base sert de modèle (`aide.py recette <base>.json degree`) |
| FORME | une lettre n'a pas le nombre de morceaux ou de contre-formes fermées que sa forme exige (un o : 1 morceau, 1 trou ; un i : 2 morceaux) | un trait qui déborde et bouche tout (signe devenu un pavé noir) ; une ouverture refermée ; un point soudé à son fût | regarder la lettre (`peek.py`) ; rouvrir, raccourcir ou décoller le trait fautif. Forme voulue (pochoir, barre interrompue) : la déclarer, `"formes_voulues": {"A": "barre interrompue"}` |
| POINT | le point final est plus fin que le fût | point réduit avec les accents | le point a au moins 0,9 × l'épaisseur du fût |
| CONFUSION | (usage « texte ») l et I, ou 1 et l / I, ont la même silhouette ; 0 et O aussi | fûts nus, zéro de la largeur du O | le plus simple : `"variantes": {"l": "pied"}` ou `{"I": "empattements"}`, `{"0": "barre"}` ou `"pointe"` (`aide.py variantes`) ; ou les dessiner : un pied ou une tête au l, des empattements au I, un drapeau net au 1, zéro plus étroit, barré ou pointé (exemples : guide 04) |
| SIGNES | `&`, `@`, `%` ou `#` a un plein plus fin que 0,8 fût de capitale | signe allégé « pour tenir en gras » (un facteur 0,7 ou 0,8 sur le trait) | le trait des lettres ; élargir le signe et écrire ses blancs un par un (guide 04, « Ajouter un signe ») |
| CHIFFRES | (`"tabular_figures": true`) les chiffres n'ont pas la même chasse, ou sont crénés | une retouche d'approche sur un chiffre | retirer la retouche (`sb_adj`) |
| CONTRE-FORME | un trou ou une ouverture trop petits (le cou du 5, la gorge du a, la bouche du e sont mesurés dans toutes les bases) | gras trop gras pour ce dessin ; lettre trop étroite ; un blanc qui n'est que le reste d'une soustraction (hauteur − panse − deux traits) | écrire ce blanc comme une cote, fonction du trait : c'est la panse voisine qui cède ; baisser la graisse maximale (`--limite` la mesure) ; élargir la lettre avec la graisse ; ouvrir la bouche |
| REPÈRE | le haut ou le bas d'une lettre n'est pas sur son repère | un bout coupé en biais ou un ventre de courbe calculé « de tête » | `g.cale(...)` ; donner les cotes par les bords visibles |
| ÉPAISSEUR / PLUME / CONTRASTE | l'anneau du o n'a pas l'épaisseur attendue | panse faite d'un squelette décalé au lieu de deux ovales | `arc(..., wq={0:…, 90:…, 180:…, 270:…})` : la largeur aux 4 points cardinaux |
| ÉQUILIBRE | une ronde (0 6 8 9 O o) penche | sommet et point bas pas sur le même axe | recentrer le nœud du haut ou du bas |
| BLANCS | M, W, m, w : deux blancs jumeaux inégaux, jambes du M qui rentrent | pointe du milieu au centre de la lettre au lieu du centre des bords intérieurs | décaler la pointe ; poser les jambes explicitement |
| GOUTTE | une goutte n'est pas tangente à sa courbe | centre posé sur la coupe du bout au lieu de la perpendiculaire au bord | centre sur la perpendiculaire au BORD |
| TRAIT | trait droit de graisse inégale, pointe ou cheveu, ondulation, fin de courbe hors de son arc | largeurs écrites à la main ; direction de fin « à l'œil » | largeur constante ; `sur_arc` / `ouvert` ; déclarer un S voulu (`ondule=True`) ou une jonction (`lie='0'`) |
| PINCEAU | un trait plus large que l'outil | pied ou point gonflé | plafonner à la largeur du fût |
| FÛT | le fût de p ou q s'effile sous la ligne | fût en aiguille | même fût que b et d |
| SERRÉ | plus de 5 % des paires de minuscules ont moins d'un tiers de fût de blanc entre deux flancs | en gras, l'approche rétrécit plus vite que le blanc porté par les rondes | `"kern_floor": 0.5`, `"kern_tip": 0.5`, `"sb_flanc": 0.25` (guide 07, « boîtes de contact ») |
| ESPACE | le blanc visible entre deux mots est sous 2,1 fois le blanc entre deux fûts | lettres à sortie ou à bras qui entrent dans l'espace | élargir l'espace (la ligne `G('space', …` des recettes) du nombre d'unités indiqué |
| FAUX POINT | une lettre porte, au pied droit, une forme de point (boule, losange) | boule de fin de courbe posée sur la ligne de base | en bas à droite, finir par une sortie ou une coupe ; garder les boules pour le haut des lettres |
| CONTACT | deux lettres se touchent, crénage compris | accent large, crochet, bras du f ; `kern_floor` trop bas | `"kern_open": true`, monter `kern_floor` ; réduire l'accent ou le crochet |
| APPROCHE | le blanc entre deux fûts grandit avec la graisse | approche qui suit l'épaisseur du trait | `"sb_stem": [maigre, gras]` avec gras < maigre |
| RÉFÉRENCE | une lettre n'a pas la structure de la police de référence | recette reprise d'un autre style | refaire la recette depuis la fiche (`analyse.py`) ; ou déclarer l'écart voulu dans `reference_ecarts` |

`faire.py` ajoute deux vérifications qui ne sont pas des alertes de dessin. **STYLE** : le fichier de style est-il
cohérent (usage décidé, `default_wght` parmi les graisses, repères dans l'ordre) ? **IDENTITÉ** : la police est-elle
autre chose que sa base — 40 % de lettres différentes de la base livrée, ET au moins 12 lettres ou chiffres dont la
recette est redessinée (guide 03) ? La seconde mesure ne se contourne pas par un réglage : il faut dessiner.

**DENT** : une petite dent au bout d'un trait — son bord s'est replié et le trait a été coupé dans le repli (un trait de
bec fini juste après son délié, ou parti juste avant). `python3 dents.py <nom>.json` dit où, et quels angles de fin
sont propres à toutes les graisses ; remède : finir au délié ou franchement après (guide 05, règle 34).

Deux erreurs du moteur reviennent quand on retouche une recette. « squelette anguleux » : un trait courbe change de
direction d'un coup — une droite repart en arrière après un arc (une cote passée de l'autre côté d'un repère), ou un
arc est raccordé hors de ses points cardinaux ; raccorde à 0, 90, 180 ou 270°, ou fais deux traits. « coupe sur
repère » : une coupe `'h'` ou `'v'` demandée au bout d'une courbe ; laisse la coupe perpendiculaire.

Les contrôles eux-mêmes sont gardés par `python3 tests.py` (guide 09) : à relancer quand on touche au moteur, à
`check.py` ou à une recette de base.

## Ce que les contrôles ne voient pas : regarder les épreuves

Ouvre `out_<nom>/epreuve.png` (grand corps ; si la police a une pente, les lignes penchées sont là, l'axe étant droit
par défaut) et `out_<nom>/epreuve-petit.png` (un paragraphe à 14, 18, 24 px : indispensable pour un usage « texte »).
Pour voir le nom ou un titre du projet en grand : `python3 epreuve.py "out_<nom>/<Famille>[wght].ttf"
out_<nom>/titre.png 160 "700|Le titre"`. Passe-les en revue, ligne par ligne :

- **Rien de cassé** : aucun signe n'est un pavé noir, un trou bouché, un morceau qui flotte. Regarde aussi ° € « » ? et
  les chiffres : c'est là qu'on ne regarde jamais.
- **Le gris** : à distance, une ligne de texte est-elle d'un gris égal, ou une lettre fait-elle tache (trop noire, trop large) ?
- **Le rythme** : les blancs entre les lettres sont-ils réguliers ? Un mot se lit-il d'un bloc ?
- **Les familles** : n h m u ; o c e ; b d p q ; v w y ; les chiffres. Chaque famille a-t-elle l'air d'une famille ?
- **Les signatures** : sont-elles visibles ? appliquées partout où elles devraient ?
- **Les extrêmes** : le maigre tient-il ? le gras se bouche-t-il (a, e, s, 8, B, g) ?
- **Les accents et la ponctuation** : à la graisse du texte ? à bonne distance des lettres ?

Un défaut vu à l'œil et qu'aucun contrôle n'a levé : corrige-le, puis vois le guide 09 (en faire un contrôle).

## Arrêter de tourner en rond

Trois essais sur la même alerte sans progrès : reviens à la recette de la BASE pour cette lettre (`aide.py recette
<base>.json <glyphe>` sur `sans.json`, `faste.json`…), repars d'elle, et applique ta signature autrement. Une alerte
qui reste se déclare dans le compte rendu ; elle ne se cache pas.
