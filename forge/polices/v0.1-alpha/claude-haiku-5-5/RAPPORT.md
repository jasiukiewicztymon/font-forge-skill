# Rapport : sept polices (forge font-forge)

Dossier de travail : forge
Sorties dans out_<nom>/ à l'intérieur de la forge. Aucun commit, aucun push. Moteur et bases non modifiés : seuls <nom>.json et <nom>_recettes.py ont été édités.

## Bilan : 7 polices LIVRABLE

| # | Police | Base | Brief | LIVRABLE | Lettres/chiffres redessinés | Fichier .ttf |
|---|---|---|---|---|---|---|
| 1 | Criniere (festival rock 80s) | course-titre | affiches, logo, titres de site, lisible en petit | oui | 12 | forge/out_criniere/Criniere[slnt,wght].ttf |
| 2 | Ornière (motocross, quad) | course | titrage, posters, identitaire | oui | 26 | forge/out_orniere/Ornière[wght].ttf |
| 3 | Cadrant (entreprise web) | course | logo et display, moderne | oui | 18 | forge/out_cadrant/Cadrant[wght].ttf |
| 4 | Terreau (magasin bio) | course | prix, titres, catalogues, texte | oui | 25 | forge/out_terreau/Terreau[wght].ttf |
| 5 | Brumell (hôtel de luxe, Londres) | serif | empattements royaux pour le web | oui | 41 | forge/out_brumell/Brumell[wght].ttf |
| 6 | Kaiten (restaurant de sushi) | calame | écriture au bec plat, sobre | oui | 14 | forge/out_kaiten/Kaiten[wght].ttf |
| 7 | Fondation (site du studio web) | sans | identité du site, display et texte | oui | 12 | forge/out_fondation/Fondation[slnt,wght].ttf |

Choix faits sans personne pour répondre :
- Les noms de projets dans "mots" sont fictifs.
- La 7e police lit « ce projet » comme le site du studio qui réalise les sites.
- Bases : Cadrant et Terreau sont sur course (et non sans/pinceau) parce que course a des coupes de vitesse qu'on peut régler par recette. Ce n'est pas un repli : leurs coupes sont différentes (+20° pour Cadrant, +30° pour Terreau), et leurs formes diffèrent (a à un étage et chiffres tabulaires pour Cadrant ; a et g à deux étages et fins en coup de pinceau pour Terreau). Kaiten reste sur calame : le bec plat est l'outil le plus proche de l'écriture au pinceau japonais sans en copier les caractères.

## Détail par police

### 1. Criniere : LIVRABLE
Signatures : points en losange ; fins de courbes très obliques (tangente +20° sur la base) : c e i j s S C G 3 5 6 9 ; l à pied, I à empattements (variantes).
Graisses : 400-800 (défaut 700 ; 800 ramené à 126 : fidélité du 8). Contrôles : aucune alerte. Épreuves regardées en entier.

### 2. Ornière : LIVRABLE
Signatures : coupes de vitesse très obliques (+40°) sur barres et fins de courbes ; points carrés.
Graisses : 400-700 (défaut 700 ; maximum baissé à 108, sinon le e et l'œ se bouchent). Contrôles : aucune alerte. Épreuves regardées (grand et petit corps).

### 3. Cadrant : LIVRABLE
Signatures : coupes de vitesse plus franches (+20°) ; a à un étage ; chiffres tabulaires.
Graisses : 400-700 (défaut 400 ; le master 300 est retiré : le G fermait à 3 u). xh 520, rondeur 0,80. Contrôles : aucune alerte. Épreuves regardées en entier.

### 4. Terreau : LIVRABLE
Signatures : fins de traits en coup de pinceau oblique (+30°) ; a et g à deux étages ; l à pied, I à empattements ; chiffres tabulaires.
Graisses : 300-700 (défaut 400). Contrôles : aucune alerte. Épreuves regardées en entier, lisibles en petit.

### 5. Brumell : LIVRABLE
Signatures : empattements à bracket triangulaire à chaque jonction empattement/fût (1,6 épaisseur de haut) ; panses resserrées (exposant de l'ovale × 0,9, largeur × 0,94) pour les rondes o O Q C G c e zéro 8 ; empattements plus fins (62 %) ; a à deux étages.
Résultat : 41 lettres redessinées, écart à la base 41 %, aucune alerte. Épreuves regardées en entier, bonne lecture en petit.
Note : les réglages xh, rondeur et largeur ne changeaient pas l'écart pour cette base ; les rondes ont été redessinées une à une.

### 6. Kaiten : LIVRABLE
Signatures : angle du bec à 56° (contre 58° pour la base, pour éviter les dents) ; panses plus carrées (exposant × 0,75) sur o b d p q g h m n a (bowl et arche partagées) ; w et W à zigzag d'origine.
Résultat : 14 lettres redessinées, écart 65 %, aucune alerte. Épreuves regardées en entier.
Corrections faites en cours : boule au pied droit du N supprimée ; w et W retournés (first_up) : ils se lisaient comme des m, annulé. Master 300 retiré (CONTRE-FORME du e).

### 7. Fondation : LIVRABLE
Signatures : rondes plus carrées (squareness 0,68 / 0,66 au lieu de 0,58 / 0,555) ; épaulement des arches plus haut (0,6 × rayon au lieu de 1,15) ; panses resserrées (o O Q zéro c e s C S) ; l à pied et I à empattements (variantes) pour lever la confusion l/I ; xh 530 ; chiffres tabulaires.
Résultat : 12 lettres redessinées, écart 45 %, aucune alerte. Épreuves regardées en entier.
Note : le Q est resserré en exposant seulement (largeur × 0,97) : à 0,94, la queue sortait de l'encre (BOUT CACHÉ).
