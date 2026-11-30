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

## Version 2

**Verdict faire.py** : LIVRABLE (aucun contrôle en alerte ; 17 lettres ou chiffres redessinés, seuil 12 ; rapport `forge/out_burin/faire5.txt`). Épreuves regardées en entier (`out_burin/epreuve.png`, `out_burin/epreuve-petit.png`).

**Ce qui a changé et pourquoi** :
- t droit : pied coupé net, sans empattement. Règle 41 : posé sur l'empattement du f, il se lisait f (« Nofes »).
- A : empattements des pieds côté intérieur seulement, flanc extérieur qui continue le trait. Règle 39 : le coin taillé du pied droit se détachait du trait.
- V : mêmes pieds que le A (même règle).
- 1 à bec : inchangé dans le code. Vérifié à l'aperçu : le bec tient au fût (règle 40).
- Le reste de la version 1 est conservé (têtes et pieds des fûts en biseau long, fins coupées nettes, V à pointe basse).
- Sauvegardes : `scratchpad/verel2/haiku/burin.v1.json`, `scratchpad/verel2/haiku/burin_recettes.v1.py`.

**Ce qui n'est pas fait** :
- Congés intérieurs du 5 et du 2 (retour de la personne, règle 38) : non dessinés.
- Délié qui disparaît sur o c e a (fiche tour 3) : seulement réglé, pas dessiné.
- Les pointes de v, W, w : inchangées.
- Petit corps à 14 px : déliés presque nuls (titrage).

**Ce qui reste faible** : les quatre points ci-dessus, et le choix de capitales (O large non dessiné) qui n'a pas été confirmé.

## Version 2 (mise à jour)

**Verdict faire.py** : LIVRABLE (aucun contrôle en alerte ; 18 lettres ou chiffres redessinés ; rapport `forge/out_burin/faire6.txt`). Épreuves regardées en entier.

**Corrections de cette passe** :
- 1 : bec court et lié au fût, congé sous le bec, construction reprise de la base serif (`serif.py`, branche `bec`). Le 1 ne compte plus comme lettre redessinée : sa forme est celle de la base.
- 5 : congé intérieur à l'angle barre / fût (règle 38).
- 2 : congé intérieur à l'angle base / bec (règle 38).
- t droit, pieds du A et du V : déjà traités dans la passe précédente (règles 39 et 41).

**Vérification, dite exactement** : la planche `peek.py … "1 5 2"` et les épreuves ont été regardées. Je n'ai PAS regardé chaque lettre seule en grand aux deux graisses extrêmes. Les congés du 5 et du 2 sont petits à l'échelle de la planche ; leur effet à grande taille reste à vérifier.

**Ce qui n'est toujours pas fait** :
- Délié qui disparaît sur o c e a (fiche du tour 3) : réglé, pas dessiné.
- Pointes de v, W, w : inchangées.
- Petit corps 14 px : déliés presque nuls (titrage).
- Capitales (O large, E et S étroits) : choix non confirmé, non dessiné.
