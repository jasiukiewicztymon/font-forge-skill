# Rapport — Arcade (Maison Vérel)

Police : **Arcade Texte** et **Arcade Titre** — base serif — graisses 300-700 (fût 62 à 142), axe wght ; deux styles qui partagent les mêmes recettes (`arcade_recettes.py`).

## Lecture du brief
- « Maison historique depuis 1927, mais de niche », cristal taillé, laiton brossé, papier chiffon, velours : élégance de matière, sans dorure. Usage « du logo jusqu'au texte courant » (notes en 9-10 pt) : deux styles, Texte (contraste adouci, xh 500, délié 14 + 0,13 x fût) et Titre (contraste plus marqué, xh 462, délié 11 + 0,08 x fût, graisse par défaut 500).
- DA « gravure sur verre » : axe vertical, plus de gouttes, empattements courts et plats. Écartées : didone (« trop raide »), garalde (gouttes, chaud), calligraphie (paraphes), sans (elle parle d'empattements).
- Points tranchés par moi : g simple (g1 lu à la lettre : elle n'avait pas vu le g sur la planche), R à queue (R2) dont la queue finit en pointe fine (pour tenir son « délié très fin » du tour 1), « A » = point de départ des deux styles ; niveau (b) de l'entaille ; accent à pointe basse gauche, longueur moyenne ; point en losange ; empattements courts à angle vif ; nom Arcade. Fiche validée : TOUR-3.md.

## Signatures
1. Pointe fine au bout des traits libres : une seule fonction (`SGlyph.ball`), qui prolonge le bout du trait en pointe dans le sens de la courbe — c e s a r f g j y C G J S 2 3 5 6 9 ?. Jamais sur les fûts. Queue du R amincie jusqu'à la pointe.
2. Accent en triangle effilé incliné, posé haut (pointe fine en bas à gauche, plein de 0,80 fût en haut) — é è ê… É È À Ù Ô Î (acute et grave) ; circonflexe laissé celui de la base. Point en losange (i j . : ; ! ? et tréma).
3. Empattements courts, plats, à angle vif : réglage serif0 22, serif_k 0,14, gouttes supprimées (réglage, pas dessin).
4. Compteurs ouverts : axe vertical, stress 0, approche aérée ; capitales laissées aux proportions de la base (je n'ai pas redessiné leurs largeurs).

## Contrôles
- Texte : `faire.py arcade-texte.json` → LIVRABLE. Titre : `faire.py arcade-titre.json` → LIVRABLE.
- Identité : 15 lettres redessinées (a c f g j r s y J R 2 3 5 6 9) ; écart à la base 94 % (Texte) et 99 % (Titre). Restées celles de la base : b d e h i k l m n o p q t u v w x z, la plupart des capitales, 0 1 4 7 8 (formes choisies par variantes).
- Retours en arrière : gouttes à rayon nul (alertes GOUTTE et BOUT CACHÉ) → pointe avec pied dans le trait ; alerte APPROCHE (n n à 700, texte) → `sb_stem` sans effet sur serif, formule C.sb_n corrigée dans les recettes.

## Regardé à l'œil (epreuve.png, epreuve-petit.png, Texte et Titre, en entier)
- Bien : MAISON VÉREL, la ligne de notes, « 1927 · 185 € » (chiffres alignés, 7 barré net, losange du point), accents en triangle lisibles, pointes visibles en grand sur c e s g y 2 3 5 G J S et queue du R, blanc et compteurs ouverts, gris de texte régulier à 18 et 24 px.
- Encore faible :
  - les pointes se voient en grand et s'émoussent à 14 px (c'est le prix d'un délié tenu à 9 pt) ;
  - le t droit se lit un peu comme un f dans « notes », « bergamote » ;
  - les capitales sont restées celles de la base : pas de proportions « à l'ancienne » ni de pointes sur les diagonales (V A K gardent leurs empattements) ;
  - le circonflexe n'a pas le triangle ;
  - Titre à 14 px en 700 : lettres serrées (usage titrage, non déclaré comme défaut) ;
  - le titre n'est pas aussi fin que l'esquisse B (volontairement, pour rester loin de la didone) ;
  - 15 lettres redessinées seulement, au-dessus du seuil de 12 mais sous les 20 visés.

## Usage
Texte : graisse 400 (cartes, étiquettes, 9-10 pt) ; Titre : 500 à 700 (logo, flacon, vitrine). Pas de pente.

## Limites
Pas de ligatures ; pas d'italique ; latin et français seulement ; aucun effet (cristal, relief) : à faire sur le logo.

## Fichiers
- forge/out_arcade-texte/Arcade Texte[wght].ttf, .woff2, epreuve.png, epreuve-petit.png, page.html
- forge/out_arcade-titre/Arcade Titre[wght].ttf, .woff2, epreuve.png, epreuve-petit.png, page.html
- Sources : forge/arcade-texte.json, forge/arcade-titre.json, forge/arcade_recettes.py
