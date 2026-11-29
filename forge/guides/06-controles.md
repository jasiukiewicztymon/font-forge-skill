# Les contrôles : lire une alerte, trouver la cause, corriger

`python3 check.py <nom>.json` (ou `faire.py`). Une alerte se lit ainsi :

```
⚠ BOUT CACHÉ   k   3×  ex. [700] le bout d'un trait n'est pas dans l'encre ...
  ^test        ^glyphe ^nombre de cas ^graisse où ça arrive
```

Corrige dans cet ordre : d'abord ce qui plante, puis STRUCTURE / FIDÉLITÉ (la police ne s'interpole pas), puis le
dessin (BOUT CACHÉ, POINTE, MORCEAUX, CONTRE-FORME, REPÈRE…), enfin l'espacement (CONTACT, APPROCHE).
Regarde la lettre à la graisse nommée : `python3 peek.py <nom>.json /tmp/k.png "k" 122 0.8 --raw`.

| Alerte | Ce qu'elle dit | Causes habituelles | Remède |
|---|---|---|---|
| STRUCTURE | les masters n'ont pas les mêmes points | un trait ou un point qui n'existe qu'à certaines graisses (`if`, seuil) | même recette à toutes les graisses ; aucune condition sur `w` |
| FIDÉLITÉ | une graisse intermédiaire n'est pas le dessin direct (> 2,5 u) | `min`, `max`, `abs`, `round` ou une cassure dans une formule ; un point lu par échantillons ; trop peu de masters | formule linéaire ; lecture exacte (dichotomie) ; ajouter un master dans `weights` |
| BOUT CACHÉ | un bout déclaré caché sort de l'encre | le trait part du bord de l'autre au lieu de son axe ; coupe mal orientée ; l'autre trait a rétréci en maigre | faire partir le trait de l'axe ; couper le long du bord de l'autre trait |
| POINTE | le bord d'une courbe se replie (boucle) | virage plus serré que la plume en gras | agrandir le rayon avec la graisse, ou laisser le moteur poser un coin (ne pas forcer une poignée) |
| MORCEAUX | un morceau se décolle ou un trou apparaît/disparaît selon la graisse | deux traits qui ne se recouvrent plus en maigre ; contre-forme qui se bouche en gras | allonger le recouvrement ; faire bouger la géométrie avec la graisse |
| CONTRE-FORME | un trou ou une ouverture trop petits | gras trop gras pour ce dessin ; lettre trop étroite | baisser la graisse maximale (`--limite` la mesure) ; élargir la lettre avec la graisse ; ouvrir la bouche |
| REPÈRE | le haut ou le bas d'une lettre n'est pas sur son repère | un bout coupé en biais ou un ventre de courbe calculé « de tête » | `g.cale(...)` ; donner les cotes par les bords visibles |
| ÉPAISSEUR / PLUME / CONTRASTE | l'anneau du o n'a pas l'épaisseur attendue | panse faite d'un squelette décalé au lieu de deux ovales | `arc(..., wq={0:…, 90:…, 180:…, 270:…})` : la largeur aux 4 points cardinaux |
| ÉQUILIBRE | une ronde (0 6 8 9 O o) penche | sommet et point bas pas sur le même axe | recentrer le nœud du haut ou du bas |
| BLANCS | M, W, m, w : deux blancs jumeaux inégaux, jambes du M qui rentrent | pointe du milieu au centre de la lettre au lieu du centre des bords intérieurs | décaler la pointe ; poser les jambes explicitement |
| GOUTTE | une goutte n'est pas tangente à sa courbe | centre posé sur la coupe du bout au lieu de la perpendiculaire au bord | centre sur la perpendiculaire au BORD |
| TRAIT | trait droit de graisse inégale, pointe ou cheveu, ondulation, fin de courbe hors de son arc | largeurs écrites à la main ; direction de fin « à l'œil » | largeur constante ; `sur_arc` / `ouvert` ; déclarer un S voulu (`ondule=True`) ou une jonction (`lie='0'`) |
| PINCEAU | un trait plus large que l'outil | pied ou point gonflé | plafonner à la largeur du fût |
| FÛT | le fût de p ou q s'effile sous la ligne | fût en aiguille | même fût que b et d |
| CONTACT | deux lettres se touchent, crénage compris | accent large, crochet, bras du f ; `kern_floor` trop bas | `"kern_open": true`, monter `kern_floor` ; réduire l'accent ou le crochet |
| APPROCHE | le blanc entre deux fûts grandit avec la graisse | approche qui suit l'épaisseur du trait | `"sb_stem": [maigre, gras]` avec gras < maigre |
| RÉFÉRENCE | une lettre n'a pas la structure de la police de référence | recette reprise d'un autre style | refaire la recette depuis la fiche (`analyse.py`) ; ou déclarer l'écart voulu dans `reference_ecarts` |

## Ce que les contrôles ne voient pas : regarder l'épreuve

Ouvre `out_<nom>/epreuve.png` et passe-la en revue, ligne par ligne :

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
