# Rapport — Burin (Maison Vérel), modèle Haiku 5.5

## État : LIVRABLE

`python3 faire.py burin.json` dit : **LIVRABLE : aucun contrôle en alerte** (rapport : `forge/out_burin/faire4.txt`). Les épreuves ont été regardées en entier (`epreuve.png`, `epreuve-petit.png`).

Nom de travail : **Burin**, à valider avec la personne (non déposé, aucune police existante de ce nom).

## Fichiers (dans `forge/out_burin/`)

- police : `Burin[wght].ttf`, `Burin[wght].woff2`
- épreuves : `epreuve.png`, `epreuve-petit.png`
- page d'essai : `page.html`
- rapport de faire.py : `faire4.txt`
- style et recettes : `forge/burin.json`, `forge/burin_recettes.py`
- copie d'origine (avant toute modification) : `scratchpad/verel2/haiku/burin_recettes.orig.py`
- journal : `scratchpad/verel2/haiku/LOG.md`

## Lettres redessinées : 15

a b c d f h i l m n p r s u V. Les recettes ont changé et l'écart au contour de la base dépasse le seuil.

## Signatures dessinées

1. **Têtes et pieds des fûts en biseau long** (`HT = 1.6*sl`) : n, h, m, i, l, b, p, d, q, u, k. Fonction commune, une dizaine de lettres touchées d'un coup.
2. **Fins coupées nettes, sans goutte** : c, r, a, f, j, g, s, J, y (queue courbe). Les bouts ne sont plus cachés sous la goutte.
3. **V : pointe basse sous la ligne (dépassement) et contraste inversé** (délié à gauche, plein à droite).

Pointe basse (dépassement, sans contraste inversé) : v, W, w.

## Réglages

xh 470, cap 716, hair0 8, hair_k 0.02, serif_k 0.05, ball0 10, ball_k 0, stress 0, roundness 0.64. Graisses : 300, 400, 500, 600, 700 (800 retiré : la contre-forme du 3 ouvrait à 800). Graisse par défaut : 600 (titrage).

## Regardé à l'œil

- Titrage (600-700) : MAISON VÉREL, Ambre Gravé · N° 5 · 120 € · Parfum & cristal, Hamburgefonstiv, pangrammes : lisibles, contraste net, V à pointe basse distincte.
- Petit corps 18-24 px : texte correct.
- Le v à contraste inversé se lisait comme un z à 14-24 px : remis au contraste de base.

## Ce qui reste faible

1. **Petit corps 14 px** : les déliés presque nuls, texte qui se fatigue. Burin est fait pour le titrage. Pour des étiquettes, prendre le repli B (verre, hair_k 0.05, xh 500) ou garder Burin au titrage.
2. **Délié qui disparaît** : réglé (hair0 8, hair_k 0.02) mais pas dessiné sur o c e a comme l'annonce la fiche. C'est la signature la plus importante qui manque encore : elle reste à dessiner.
3. **Têtes de fût** : le biseau long rend i, l et n un peu épaissis en haut. À revoir si la personne veut une finesse plus proche du burin.
4. **Pointes basses** de v, W, w : dépassement léger, pas aussi aiguës que le V.
5. **Graisse maximale 700** : limitée par la contre-forme du 3.
6. **Points non confirmés** par la personne (choix de Haiku) : capitales (O large, E et S étroits : non dessiné), chiffres alignés oui, points ronds, graisse par défaut 600, usage titrage.
