# Lexique — des mots du brief aux décisions de dessin

À lire quand un mot du brief doit devenir une DA, un outil ou une forme. Chaque univers admet plusieurs DA : la
première colonne est la question à poser (skill generate-font, § 7). La direction entre crochets s'esquisse avec
`python3 nuancier.py out.png "mots du projet" <univers:direction>` (dossier `forge/`) ; sans crochets, compose-la sur
mesure (`nom=base:clé=valeur,…`).

## Univers fréquents

| Univers | DA possibles (à proposer) | Base | Signatures typiques | À éviter |
|---|---|---|---|---|
| **Rock, metal** | hard rock / metal : anguleux, pointes [rock:metal] · new wave : géométrique, large, net [rock:new-wave] · punk : découpé, pochoir [moto:pochoir] · glam : contraste fort, capitales hautes [rock:glam] · affiche de tournée, large et penchée [rock:affiche] | calame, sans, course-titre, serif | rondes brisées en ogive ; fins taillées en biseau ; capitales étroites ; points en losange | les lettres « gothiques » de pacotille ; les éclairs sur une lettre isolée |
| **Sport mécanique, moto, course** | plaque de course : large, gras, penché [moto:plaque] · pochoir de paddock, pont désaxé [moto:pochoir] · carrée et lourde [moto:carree] · pinceau rapide, terre [moto:terre] | course-titre, course | coupes obliques ; chiffres larges ; ponts de pochoir (un par contre-forme, larges) ; pente | une police « vitesse » qui ressemble à la base sans signature |
| **Tech, web, numérique** | géométrique sobre [tech:geometrique] · pans coupés, circuit [tech:circuit] · dynamique, coupes en biais [tech:dynamique] · humaniste contemporaine [tech:humaniste] | sans, course | pans à 45° ; ronds carrés ; terminaisons horizontales ; un détail-signature sur t, f, a, g | le faux « code » (chasse fixe imitée) ; les pixels |
| **Bio, épicerie, alimentaire, marché** | ronde douce, très lisible [bio:ronde-douce] · écriture de marché, ardoise [bio:marche] · épicerie à l'ancienne, sérif douce [bio:epicerie] · plume [bio:plume] | sans, pinceau | bouts arrondis ; hauteur d'x haute ; a et g à deux étages ; chiffres alignés pour les prix | un dessin technique ou sportif ; une feuille posée sur une lettre |
| **Luxe, hôtellerie, mode** | didone : contraste fort, empattements filiformes [luxe:didone] · garalde gravée : contraste doux, empattements raccordés [luxe:garalde] · linéale fine, capitales larges [luxe:lineale-fine] · calligraphie [luxe:calligraphie] | serif | contraste ; gouttes ; capitales amples ; ascendantes hautes ; hauteur d'x basse en titrage | un contraste qui casse à l'écran en petit (texte → contraste plus doux) |
| **Londres, Angleterre ancienne** | XVIIIᵉ, gravure (Caslon) [londres:georgien] · affiches victoriennes : didones grasses, égyptiennes [londres:victorien] · métro 1916 : linéale humaniste aux proportions romaines [londres:metro-1916] | serif, sans | selon l'époque : empattements raccordés ; contraste massif ; ou linéale aux capitales romaines | mélanger les trois époques dans une police |
| **Japon, sushi, culture japonaise** | pinceau de l'écriture régulière [japon:pinceau] · imprimerie (Mincho) : horizontales fines, verticales pleines [japon:imprimerie] · enseigne, bec plat [japon:bec] · géométrie des katakana [japon:trait-sobre] | pinceau, calame, sans | attaque appuyée ; pied des fûts en biais ; crochet qui se relève ; geste de sortie DOSÉ (jamais sur toutes les diagonales par défaut) | les lettres latines déguisées en idéogrammes ; une vaguelette en bout de chaque jambe |
| **Arabe, calligraphie, Orient** | calame (naskh) [calame] · koufique géométrique (sur mesure : base course, ronds très carrés) | calame, course | angle de bec fixe ; liaisons sur la ligne ; points en losange | des lettres latines habillées en arabe |
| **Années 70** | rondes, grasses, serrées · terminaisons en boule | sans, pinceau | rondes larges ; bouts en boule ; approche serrée | — |
| **Art déco, années 20-30** | géométrique contrastée · capitales hautes et étroites | sans, serif | contraste vertical ; barres hautes ou basses ; hauteur d'x basse | — |
| **Western, vintage, cirque** | égyptienne (à dessiner : empattements plats et épais) · didone grasse [londres:victorien] | sans, serif | empattements plats et épais ; contraste massif | les ornements de foire sur une police de texte |
| **Enfance, ludique** | ronde, large [enfance:ronde] · pinceau gai [enfance:pinceau-gai] · carrée solide [enfance:carree] | sans, pinceau | bouts ronds ; contre-formes ouvertes ; a et g à un étage | une police illisible pour des lecteurs débutants |
| **Institution, juridique, finance** | linéale sobre [institution:lineale] · technique [institution:technique] · sérif d'édition [institution:serif-edition] | sans, serif | calme, régularité, chiffres alignés | un détail décoratif qui fait gadget |

## Adjectifs → décisions

| Adjectif | Décisions de dessin |
|---|---|
| chaleureux, accueillant | bouts arrondis ; contraste doux ; ouvertures larges ; un outil visible (pinceau) |
| technique, précis | ronds carrés ; coupes nettes ; bras à plat ; pans coupés |
| élégant, luxe | fort contraste ; empattements fins ; capitales amples ; hauteur d'x basse |
| artisanal, fait main | un outil visible (pinceau, bec plat) ; attaques et sorties ; légère irrégularité de largeur |
| moderne | trait constant ou contraste maîtrisé ; formes réduites ; un détail-signature clair (sinon : générique) |
| original, identitaire, remarquable | UNE idée forte qui touche toute la famille (pochoir, ogives, chanfreins) plutôt que plusieurs détails |
| énergique, rapide | pente ; coupes obliques ; lettres larges ; graisse forte |
| calme, sérieux | pas de pente ; proportions régulières ; détails discrets |
| robuste, solide | empattements plats ; graisse forte ; peu de contraste |
| lisible (en petit) | hauteur d'x haute ; ouvertures larges ; l, I, 1 et 0, O distincts ; approche généreuse ; pas de détail sous 20 px |
| rétro | l'époque d'abord (laquelle ?), puis ses formes : le mot seul ne décide rien |

## Formes — les mots pour poser les questions

| Ce qu'on demande | Réponses à proposer (ce qu'on verra) |
|---|---|
| les bouts des traits | coupés droit (net, technique) · en biais (dynamique) · arrondis (doux) · en pointe (agressif) · en boule (rétro, enfantin) |
| les rondes (o, c, e) | rondes (géométrique) · carrées (technique) · brisées en pointe (rock, gothique adouci) · ovales penchées (calligraphique) |
| le contraste | aucun (trait constant) · doux (pinceau, garalde) · fort (didone, luxe) |
| la largeur | étroite (affiche, beaucoup de mots) · normale · large (logo, poster, sport) |
| la hauteur d'x | haute (lisible en petit) · basse (élégant, titrage) |
| les points | ronds · carrés · losanges |
| a et g | à deux étages (classique, lisible) · à un étage (géométrique, enfantin) |
| les empattements | aucun · plats et épais (égyptienne) · fins (didone) · raccordés par une courbe (garalde) |
| le pochoir | pas de pochoir · un pont par contre-forme, large, à la même place partout (centré, ou désaxé : plus de caractère) · ponts partout (illisible : à éviter) |
| l'outil, l'effet | géométrique (règle et compas) · plume ronde, trait constant · plume à contraste · pinceau · plume plate (calligraphie) · pochoir, marquage · gravure, néon, tampon, découpe (la base la plus proche + des signatures) |

## Les lettres-clés — les formes à proposer

`python3 nuancier.py variantes out.png <direction>` les dessine dans la direction choisie. Les formes existent selon
la base ; une forme absente se dessine (c'est alors une signature de la fiche).

| Lettre | Formes de la forge | Formes à dessiner si on les veut |
|---|---|---|
| 1 | drapeau (un trait en pente) · à pied · bec courbe (base serif) · attaque du pinceau (base pinceau) | sans drapeau (un fût seul : à éviter en texte, il se confond avec l et I) · drapeau courbe dans une linéale · drapeau horizontal |
| a | deux étages (classique, lisible) · un étage (géométrique, enfantin) | queue au pied, fût coupé en biais |
| g | simple (le q prolongé) · deux étages (œil et boucle, classique) | queue ouverte, boucle anguleuse |
| y | queue droite · queue courbe | queue en crochet relevé, queue coupée en biais |
| l | droit · à pied (ne se confond plus avec I) | pied courbe plus long, tête en biais |
| I | bâton · à empattements (ne se confond plus avec l ni 1) | — |
| 0 | plein · barré · pointé | barre verticale, losange au centre |
| 7 | simple · barré | diagonale courbe |
| t | crochet · droit (une croix) | crochet anguleux, barre qui ne dépasse qu'à droite |
| R | jambe droite · jambe courbe (linéales) · queue (base serif) | jambe détachée de la panse |
| 4 | fermé · ouvert | fermé à pointe ronde |
