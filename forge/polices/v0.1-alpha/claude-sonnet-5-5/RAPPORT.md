# Rapport : 7 polices avec la forge

Choix faits sans personne pour répondre. Chaque police est dans `forge/out_<nom>/` (`.ttf` variable, `.woff2`, `epreuve.png`, `epreuve-petit.png`, `page.html`), avec `forge/<nom>.json` et `forge/<nom>_recettes.py`. Aucun nom de police n'est celui d'un client ou d'une marque (les clients ne sont pas nommés dans la demande ; les `mots` de chaque style sont des textes types inventés).

Bilan honnête : les 7 polices ont fini sur LIVRABLE (dernier `faire.py` de chacune). Les épreuves grand corps ont été regardées pour les 7 ; l'épreuve petit corps n'a été regardée en entier que pour Larsen (première version) et Lueur. Les signatures sont plutôt légères : elles passent par UNE fonction commune (coupe des bouts, point, tête des fûts, empattement), pas par un redessin lettre à lettre. Je juge Crampon, Routage et Sumi encore proches de leur base.

---

## 1. Larsen (festival rock années 80)

Police : Larsen, base course-titre, graisses 400-800 (+ pente 0-12°), défaut 700
Lecture du brief : titrage pour affiches, logo textuel et titres du site, mais lisible en petit. Années 80 lues comme « néon, anguleux, électrique » (la base course-titre a déjà un air d'Eurostile). `l` à pied et 0 barré pour la lisibilité.
Signatures :
1. Les bouts libres à droite sont coupés en flèche (`\` au lieu de `/` de la base) : barres E F L T Z, bras de c e s a r f t j g 2 3 5 6 9.
2. Points, ponctuation et tréma en losanges pointus.
3. Tête libre des fûts du bas de casse et du t en biseau (coin gauche le plus haut), pied à plat ; pas sur les capitales à bras (B D E F L P R), où le bras se décollait (BOUT CACHÉ).
Contrôles : LIVRABLE. Identité : 34 lettres redessinées (b c d e f g h i j k l m n p q r s t C E F H I J K L S T Y 3 4 5 6 9) ; restées celles de la base : a o u v w x y z, A G M N O Q U V W X Z, 0 1 2 7 8.
Regardé à l'œil : épreuve grand corps (première version avec les points losanges un peu petits, agrandis ensuite en largeur). Faible : ponctuation fine en petit corps, et « Larsen » ne se distingue de la base que par les coupes et les points.
Usage : 700 par défaut ; pente `font-variation-settings: 'slnt' -12`.
Limites : pas de ligatures, pas de capitales propres à l'époque (pas de bords chromés, de lignes de fuite).
Chemin : `forge/out_larsen/Larsen[slnt,wght].ttf`

## 2. Crampon (moto-cross et quad)

Police : Crampon, base course-titre, graisses 400-800 (graisses 100 à 140 u), défaut 700
Lecture du brief : affiche, titrage lourd, large, brutal, « identitaire ». Image retenue : le crampon de pneu (blocs d'équerre), le dossard.
Signatures :
1. Tout bout libre coupé d'équerre, en bloc (code : la coupe de vitesse en biais de la base disparaît).
2. Points, ponctuation, tréma en blocs carrés de la largeur du fût.
3. Jonctions courbe/fût plus pincées (`joint` 0,42) : la gorge entre deux crampons.
4. Chiffres de dossard : 0 barré, 4 fermé (variantes).
5. Plus grasse (fût jusqu'à 140 u), x et largeur augmentés.
Contrôles : LIVRABLE. Identité : 14 lettres redessinées (c f i j r s t J L S T 3 5 7) ; écart à la base 99 % (surtout des réglages).
Regardé à l'œil : l'épreuve grand corps. Faible : c'est la police la moins « identitaire » du lot : on lit une course-titre grasse à bouts droits, pas encore un lettrage propre au moto-cross (pas de pochoir, pas de crans). Une piste à dessiner : un pochoir (jonctions ouvertes, déclarées dans `formes_voulues`).
Usage : 700-800 pour les posters ; pente `'slnt' -12` pour le mouvement.
Limites : pas de pochoir, pas de ligatures.
Chemin : `forge/out_crampon/Crampon[slnt,wght].ttf`

## 3. Routage (entreprise informatique du web)

Police : Routage, base course, graisses 300-700, défaut 400
Lecture du brief : logo textuel et titres display. Source d'inspiration choisie : le tracé d'un circuit imprimé (pistes coudées à 45°, plots ronds).
Signatures :
1. Bouts libres coupés en chanfrein à 45° (coupe de la base remplacée) ; E F L T Z, bras c e s a r f t j g 2 3 5 6 9.
2. Points et ponctuation en plots ronds.
3. a à un étage, y à queue courbe (variantes).
Contrôles : LIVRABLE. Identité : 28 lettres redessinées (a c e f g i j l r s t z C E F G J L S T Z 2 3 4 5 6 7 9) ; écart à la base 45 %.
Regardé à l'œil : épreuve grand corps ; propre, moderne, mais sobre, voire générique. Le chanfrein (pente 0,70 au lieu de 1,0 pour garder l'équilibre du 6 et du 9) se voit peu en petit.
Usage : 600-700 pour le logo, 400 pour les titres.
Limites : pas de pente, pas de ligatures de code (`->`, `=>`).
Chemin : `forge/out_routage/Routage[wght].ttf`

## 4. Graine (magasin bio, prix, titres et texte)

Police : Graine, base sans, graisses 100-700, défaut 400
Lecture du brief : titres ET paragraphes, prix : donc usage « texte », chiffres tabulaires, l à pied, I à empattements, 0 barré. La graisse 100 est un cheveu, pas pour du texte.
Signatures :
1. Tête des fûts en coin de plume (biseau de 32°) : b d h i k m q u, plus n r l partiellement.
2. Points, virgule, tréma en graines (ellipses penchées de 35°).
3. Fin des courbes ouvertes en haut (r, f) et crochet sous la ligne (j, g) terminés par une graine ; jamais en bas à droite.
4. Barre du f et du t coupée en biais à droite.
Contrôles : LIVRABLE. Identité : 13 lettres redessinées (b d f g h i j k m q r u 5) : juste au-dessus du seuil ; écart à la base 47 % (xh 520, rondeur 0,63, approche 1,04).
Regardé à l'œil : épreuve grand corps ; lecture agréable. Faible : le coin de plume est discret sur n m r (le contrôle ne les compte pas) ; les graines des f/r/j sont à regarder en petit.
Usage : 400 pour le texte, 600-700 pour les titres et prix.
Limites : pas de signe de poids ou d'unités (`kg`, `€/kg` s'écrivent avec les lettres normales).
Chemin : `forge/out_graine/Graine[slnt,wght].ttf`

## 5. Sceptre (hôtel de luxe, Londres)

Police : Sceptre, base serif, graisses 300-800, défaut 400
Lecture du brief : « empattement royal » adapté au web, Londres de l'époque : charpente des fontes de Caslon (empattements à congé), aucun contour copié.
Signatures :
1. Tous les empattements des fûts naissent par un congé triangulaire (code de `serif()`) : a b d h i k l m n p r u, H I M N U T E F L, 1 4.
2. Gouttes plus grosses (ball0 18), déliés plus francs (hair0 14), empattements plus longs (serif0 34).
3. Loi d'approche rendue linéaire (retrait d'un `max` qui faisait grandir le blanc avec la graisse).
Contrôles : LIVRABLE. Identité : 32 lettres redessinées ; écart à la base 65 %.
Regardé à l'œil : épreuve grand corps ; élégante, nette en 400, tient en 800. Faible : le congé est triangulaire (droit), pas courbe comme chez Caslon ; la lecture en petit corps de la graisse 300 n'a pas été jugée.
Usage : 300-400 en titres fins, 600-800 pour les titres forts ; texte courant possible en 400.
Limites : pas de ligatures, pas d'italique, pas de petites capitales.
Chemin : `forge/out_sceptre/Sceptre[wght].ttf`

## 6. Sumi (restaurant de sushi)

Police : Sumi, base pinceau, graisses 300-700, défaut 400
Lecture du brief : on reprend l'OUTIL (pinceau de l'écriture régulière) et la logique du trait, jamais la silhouette des kanji ou des kana.
Signatures :
1. Attaque d'équerre (tome) et sortie en biais long (harai) sur les barres : e f t z E F L T Z 2 5 7 (sauf les barres de ligature).
2. Point penché vers l'avant, comme le « ten » japonais : i j . : ; ! ? tréma.
3. Fin des courbes ouvertes allégée à 58 % du pinceau (c s e a r f t j g 2 3 5 6 9) : le pinceau se relève.
4. Horizontales qui montent de 8°.
Contrôles : LIVRABLE. Identité : 12 lettres redessinées (c f i j t z C T Z 2 4 7), au seuil ; écart à la base 40 %, au seuil.
Regardé à l'œil : épreuve grand corps. Faible : c'est une linéale humaniste agréable, à peine japonaise : la culture ne se lit que dans les fins de barres. Essayé et écarté : fûts qui s'amincissent au pied (harai du fût), ils faisaient une taille irrégulière.
Usage : 400 pour la carte, 600-700 pour l'enseigne.
Limites : aucun caractère japonais, pas de ligatures nouvelles.
Chemin : `forge/out_sumi/Sumi[wght].ttf`

## 7. Lueur (la police qui me définit, pour le site du projet)

Police : Lueur, base calame, graisses 300-700, défaut 400
Lecture du brief : une police pour le site du projet (titres et texte) qui me ressemble : un outil simple et exact (le bec plat qui ne tourne jamais), chaleureux et curieux, avec une étincelle. Usage « texte ».
Signatures :
1. Le point est une étincelle à quatre branches (i j . : ; ! ? tréma, ° compris selon `nuqta`). Exception : la tête des virgules, guillemets et cédille reste le losange de la base (leur queue en naît ; avec l'étoile, les deux guillemets fusionnaient en maigre).
2. Le pied des fûts se couche en liaison courte (moitié de la base) : a d h i j l m n t u.
3. Lettres plus larges (o, a, n, c, e, s, v, w, x, z, k), crochet de g j plus ouvert, r et f plus larges ; a à deux étages, g à deux étages, y à queue droite (variantes).
4. Bec tenu à 58° comme la base : 50° donnait des dents (alerte DENT) ; contraste plus doux (nib_flat 0,36).
Contrôles : LIVRABLE. Identité : 34 lettres et chiffres redessinés ; écart à la base 48 %.
Regardé à l'œil : épreuve grand corps et petit corps. Faible : en petit corps (14 px) les virgules et points sont fins ; le calame reste calligraphique (a b d g en particulier) pour un texte courant.
Usage : 400 texte, 600-700 titres.
Limites : pas de pente ; pas de chasse tabulaire.
Chemin : `forge/out_lueur/Lueur[wght].ttf`

---

Remarque : le dernier `faire.py` relancé en lot pour vérification (Routage, Graine, Sceptre, Sumi, Lueur) a dépassé 120 s et n'a pas été attendu ; leur LIVRABLE vient de leur dernière exécution complète, faite juste après la dernière modification de chaque police.
