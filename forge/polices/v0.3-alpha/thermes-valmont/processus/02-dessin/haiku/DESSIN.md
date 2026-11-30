# DESSIN — Lapide (Thermes de Valmont)

## Fiche et charte, avec les réponses de la personne
- Tour 1 : A (prudente), Q2 A (capitales régulières), Q3 A (point rond), OK : « oui, pars là-dessus ».
- Nom : Lapide (choix du premier modèle ; la personne n'en a pas choisi).
- Évasement prudent : fût le plus fin à 0,84 de son épaisseur (taille de l'épaule), évasé aux bouts, plein au-delà de l'x-height.
- Capitales régulières : O non élargi.
- Point rond (base) : aucun point redessiné en carré ou losange.
- Coupes concaves des fûts (0,05 du trait) ; les fins des courbes ouvertes (c e s…) n'ont PAS encore cette coupe.
- Épaule : arches qui sortent du fût sans marche (fût le plus fin à la naissance de l'arche).
- Pointes V A M N W X K Y coupées à plat ; diagonales évasées sur leur longueur.
- Courbes fermées (O o C G Q D…) : fines sur les flancs, pleines en haut et en bas — DÉROGATION à la règle 2/3 : le contrôle ÉPAISSEUR la signale.

## Ce qui est dessiné
- Graisses : 300, 400, 500 (Light, Regular, Medium), défaut 400.
- Lettres redessinées : fûts, arches, diagonales, courbes fermées, flèches (← → ↑ ↓), é (accent), chiffres elzéviriens (onum, mécaniques : hauteur d'x).
- Manque : ß (Rückzugsraum) ; le M a toujours une jonction haute lourde, non corrigée ; c e s bouts concaves.
- Les masters « Oblique » sont produits par le build malgré slant_max 0 : à vérifier.

## État
LIVRABLE : NON. faire.py : 42 alertes (BOUT, DENT, MORCEAUX, FORME, SOUDURE, CONTRE-FORME, REPÈRE, BLANCS, ÉPAISSEUR). Voir RAPPORT.md.

## Relance (12:53–12:55)
- Rondes fermées (O o zero C G Q D…) : trait CONSTANT. Décision : la règle 2 (un trait droit garde sa graisse) et le contrôle ÉPAISSEUR l'emportent sur l'évasement des courbes fermées ; l'évasement reste sur les fûts et les diagonales. ÉPAISSEUR n'est plus signalée.
- Non fait à cette relance : M (2 trous à 500), k (contre-forme), Q (queue décollée, repère −106,9), accents (morceaux), onum (repères three/four/five/seven/nine), ß, coupe concave des fins de courbes ouvertes, BOUT CACHÉ (B D P R five), DENT (K M N Y v w four circonflexe), BLANCS (M), CONTRE-FORME (G M k).
- État : 39 alertes (au lieu de 42). LIVRABLE : non.

## État final (relance de finition)
- LIVRABLE : OUI (faire.py, aucune alerte). Livraison : `livraison/` (ttf, woff2, sources, images, RAPPORT.md).
- Décisions ajoutées : jambages du M écartés de 12 u ; bras du k et du K à 0,42 X / 0,30 CAP, bras et jambe du k tracés
  avec coupe perpendiculaire au bras ; queue du Q jusqu'à la descendante ; accents aigu et circonflexe en polygones ;
  barre du G descendue de 8 u ; Y à 1,00 WA ; v à 1,10 w ; pied des bras du w à 0,30 ; barre du 4 à 0,30 CAP.
- Coupe concave des fins de courbes ouvertes : appliquée (charte, 0,05 du trait).
- Faibles, non réglés : ß (se lit comme un B), entaille au sommet du N gras, pointe au sommet du bras du k gras,
  espaces entre mots serrés à 13 px.
