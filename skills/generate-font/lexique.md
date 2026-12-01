# Lexique — des mots du brief aux décisions de dessin

À lire quand un mot du brief doit devenir une DA, un outil ou une forme. Chaque univers admet plusieurs DA : la
première colonne est la question à poser (skill generate-font, § 7). La direction entre crochets s'esquisse avec
`python3 nuancier.py out.png "mots du projet" <univers:direction>` (dossier `forge/`) ; sans crochets, compose-la sur
mesure (`nom=base:clé=valeur,…`).

## Univers fréquents

| Univers | DA possibles (à proposer) | Base | Signatures typiques | À éviter |
|---|---|---|---|---|
| **Rock, metal** | hard rock / metal : anguleux, pointes [rock:metal] · lettre brisée des pochettes de metal [rock:gothique] · new wave : géométrique, large, net [rock:new-wave] · punk : découpé, pochoir [moto:pochoir] · glam : contraste fort, capitales hautes [rock:glam] · affiche de tournée, large et penchée [rock:affiche] | calame, gothique, sans, course-titre, serif ; option pochoir | rondes brisées en ogive ; fins taillées en biseau ; capitales étroites ; points en losange | les lettres « gothiques » de pacotille ; les éclairs sur une lettre isolée |
| **Sport mécanique, moto, course** | plaque de course : large, gras, penché [moto:plaque] · pochoir de paddock : classique, avant chaque intersection [moto:pochoir], ou minimal, un pont désaxé par contre-forme · carrée et lourde [moto:carree] · pinceau rapide, terre [moto:terre] | course-titre, course ; option pochoir | coupes obliques ; chiffres larges ; ponts de pochoir (une règle, la même partout) ; pente | une police « vitesse » qui ressemble à la base sans signature ; des ponts posés au hasard |
| **Tech, web, numérique** | géométrique sobre [tech:geometrique] · pans coupés, circuit [tech:circuit] · dynamique, coupes en biais [tech:dynamique] · humaniste contemporaine [tech:humaniste] · des cases sur une grille [tech:modulaire] · une vraie police de code (option chasse fixe) | sans, sans-humaniste, sans-grotesque, course, modulaire ; option chasse fixe | pans à 45° ; ronds carrés ; terminaisons horizontales ; un détail-signature sur t, f, a, g | le faux « code » (une chasse fixe imitée : la vraie est l'option `"chasse_fixe"`) ; le « pixel » de pacotille (glitch, néon, écran) |
| **Bio, épicerie, alimentaire, marché** | ronde douce, très lisible [bio:ronde-douce] · écriture de marché, ardoise [bio:marche] · épicerie à l'ancienne, sérif douce [bio:epicerie] · plume [bio:plume] | sans, sans-ronde, sans-humaniste, pinceau | bouts arrondis ; hauteur d'x haute ; a et g à deux étages ; chiffres alignés pour les prix | un dessin technique ou sportif ; une feuille posée sur une lettre |
| **Luxe, hôtellerie, mode** | didone : contraste fort, empattements filiformes [luxe:didone] · garalde gravée : contraste doux, axe oblique, empattements raccordés [luxe:garalde] · linéale fine, capitales larges [luxe:lineale-fine] · calligraphie [luxe:calligraphie] · écriture attachée, lettres liées [luxe:attachee] · gravure lapidaire (base incise) | serif, serif-texte, incise, attachee | contraste ; gouttes ; capitales amples ; ascendantes hautes ; hauteur d'x basse en titrage | un contraste qui casse à l'écran en petit (texte → contraste plus doux) |
| **Londres, Angleterre ancienne** | XVIIIᵉ, gravure (Caslon) [londres:georgien] · affiches victoriennes : didones grasses [londres:victorien], égyptiennes (base mecane) · métro 1916 : linéale humaniste aux proportions romaines [londres:metro-1916] | serif, serif-texte, mecane, sans-humaniste | selon l'époque : empattements raccordés ; contraste massif ; ou linéale aux capitales romaines | mélanger les trois époques dans une police |
| **Japon, sushi, culture japonaise** | pinceau de l'écriture régulière [japon:pinceau] · imprimerie (Mincho) : horizontales fines, verticales pleines [japon:imprimerie] · enseigne, bec plat [japon:bec] · géométrie des katakana [japon:trait-sobre] | pinceau, calame, sans | attaque appuyée ; pied des fûts en biais ; crochet qui se relève ; geste de sortie DOSÉ (jamais sur toutes les diagonales par défaut) | les lettres latines déguisées en idéogrammes ; une vaguelette en bout de chaque jambe |
| **Arabe, calligraphie, Orient** | calame (naskh) [calame] · koufique géométrique (sur mesure : base course, ronds très carrés) | calame, course | angle de bec fixe ; liaisons sur la ligne ; points en losange | des lettres latines habillées en arabe |
| **Années 70** | rondes, grasses, serrées · terminaisons en boule | sans-ronde, sans, pinceau | rondes larges ; bouts en boule ; approche serrée | — |
| **Art déco, années 20-30** | géométrique contrastée · capitales hautes et étroites | sans, serif | contraste vertical ; barres hautes ou basses ; hauteur d'x basse | — |
| **Western, vintage, cirque** | égyptienne : empattements plats et épais (base mecane, ou l'option `"empattements"`) · didone grasse [londres:victorien] | mecane, serif | empattements plats et épais ; becs aux bras de E F L T (à dessiner) ; contraste massif | les ornements de foire sur une police de texte |
| **Enfance, ludique** | ronde, large [enfance:ronde] · pinceau gai [enfance:pinceau-gai] · carrée solide [enfance:carree] | sans, sans-ronde, pinceau | bouts ronds ; contre-formes ouvertes ; a et g à un étage | une police illisible pour des lecteurs débutants |
| **Institution, juridique, finance** | linéale sobre [institution:lineale] · technique [institution:technique] · sérif d'édition [institution:serif-edition] · néo-grotesque « à la Helvetica » | sans, sans-grotesque, serif-texte | calme, régularité, chiffres alignés | un détail décoratif qui fait gadget |
| **Mariage, faire-part, pâtisserie, cosmétique, signature** | écriture attachée : les minuscules se tiennent, italique monoligne [luxe:attachee] · plume plate élégante, lettres détachées [luxe:calligraphie] · didone, contraste fort, capitales amples [luxe:didone] | attachee, calame, serif | liaisons régulières, le même blanc de flanc à flanc ; une seule sortie ; a et g à un étage ; capitales cursives (à dessiner) ou romaines à la même plume | un script en paragraphe ou interlettré (les liaisons se coupent) ; des boucles partout ; des liaisons posées sur des lettres qui ne tiennent pas seules |
| **Médiéval, bière, tatouage, diplôme** | textura : droite, dense, solennelle (la base gothique telle quelle) · rotunda ou fraktur : plus ronde, plus « allemande » · manuscrite (bec visible) ou gravée (coins durs) | gothique, calame | fûts à losanges ; courbes brisées en ogive ; capitales à épine ; point carré sur la pointe | une gothique illisible en paragraphe (c'est une police de titrage) ; des lettres latines « déguisées » sans l'outil |

## Les bases, les charpentes et les options : quand les proposer

Une base est un OUTIL et un alphabet complet (`python3 nouveau.py` les liste). Une charpente (`"squelette"`) change le
squelette des lettres de la plume ronde. Une option se pose sur une base sans réécrire ses recettes. Charpentes et
options sont des réglages : la police a toujours besoin de ses signatures.

| Base, charpente ou option | À proposer quand le brief dit… | Ce qu'elle n'est pas |
|---|---|---|
| `sans` (charpente géométrique) | neutre, géométrique, construit, interface, titres sobres | une police « neutre » par défaut : la charpente se choisit |
| `sans-humaniste` (`"squelette": "humaniste"`) | chaleureux, lisible, humain ; texte courant, édition, signalétique | une linéale « douce » : ses bouts restent coupés (la douceur des bouts, c'est l'option bouts ronds) |
| `sans-grotesque` (`"squelette": "grotesque"`) | neutre, institutionnel, sérieux, « à la Helvetica » ; interface | une copie d'Helvetica : ce sont la charpente et les coupes, pas les chasses |
| `sans-ronde` (option `"bouts": "ronds"`) | doux, amical, rond ; enfance, signalétique, interface douce | une police enfantine par nature : la charpente reste celle de la base |
| `mecane` (option `"empattements": "egyptiens"`) | solide, robuste, presse, affiche, western, édition technique | une sérif à contraste : le trait reste constant |
| `serif` | luxe, mode, couverture, fort contraste, didone ; titres | une police de texte long en petit corps |
| `serif-texte` | livre, revue, site, rapport ; classique, littéraire, cultivé, institutionnel ; lire longtemps de 9 à 14 pt | une didone : contraste modéré, axe oblique |
| `course`, `course-titre` | technique, sport, industrie ; titrage large et penché | une police « vitesse » toute faite |
| `pinceau` | geste, chaleur, artisanat, restauration, culture | une écriture d'une autre culture déguisée |
| `calame` | calligraphie, plume plate, identité forte | une gothique : ses courbes restent des courbes |
| `gothique` | gothique, blackletter, médiéval, « old english », bière, brasserie, métal, tatouage, diplôme, en-tête de journal | une police de paragraphe (titrage : 18 px et plus) |
| `incise` | gravé, lapidaire, glyphique, inscription, « taillé dans la pierre » ; enseigne, signalétique | un effet de relief : c'est un trait évasé, qui disparaît en petit |
| `modulaire` | des cases, une grille visible ; signalétique, écrans, jeux, tech, affiches | un effet « pixel » (glitch, néon) : une grille dessinée comme une police |
| `attachee` | écriture attachée, cursive, lettres liées, script ; faire-part, mariage, pâtisserie, enseigne peinte, signature, cosmétique | une plume plate (`calame`) ni un pinceau : une italique monoligne ; une police de paragraphe ou à interlettrer (les liaisons se coupent) |
| option `"chasse_fixe"` (sur sans, course, course-titre) | code, terminal, tableaux de chiffres, machine à écrire | une police de texte : les lettres larges s'y serrent, les étroites s'y remplissent |
| option `"pochoir"` (sur sans, course, course-titre, serif) | pochoir, marquage, caisse, affiche, armée, chantier | le pochoir minimal (un pont par contre-forme) : celui-là se dessine (règle 35) |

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

## Questions précises — une par décision de dessin

Au tour 2 (skill generate-font, § 5), après avoir écouté. Réécris-les avec les lettres et les mots du projet ; montre
chaque fois une image ; termine par « ou décris ce que tu vois ». Les réponses entre parenthèses sont des exemples.

| Décision | Question précise | Ce qui change |
|---|---|---|
| l'idée forte | « Si on ne gardait qu'un détail visible à trois mètres, ce serait où : la fin des courbes, les accents et les points, la pointe des A, V, M, l'intérieur des O, les empattements ? » | les signatures et les lettres qu'elles touchent |
| jusqu'où pousser | « Sur cette planche, la version prudente et la version poussée de l'idée : laquelle, ou entre les deux ? » | l'intensité de chaque signature |
| la lettre du nom | « Le V d'AVELINE : pointe aiguë comme une plume, coupée à plat comme gravée, arrondie, ou qui descend sous la ligne ? » | une lettre redessinée, souvent une signature |
| l'accent, le point | « L'accent de l'É : un trait fin, une goutte, un losange, une virgule couchée ? Et le point du i pareil ? » | accents, points, ponctuation |
| la fin des traits | « Le bout du c, du e, du r : il finit en goutte, coupé net, en pointe, en virgule, en boule ? » | a c e f g j r s t y, C G J S, 2 3 5 6 9 |
| les traits fins | « Les traits fins : à peine visibles comme un fil, ou présents comme un trait de plume ? Et en très grand ? » | le contraste, l'axe, les graisses |
| la matière | « Ces lettres, on les voit gravées, imprimées, dorées à chaud, découpées, peintes ? » | les coupes, les gouttes, les angles |
| les capitales | « Dans le logo, les capitales sont-elles toutes de la même largeur, ou à l'ancienne (O large et rond, E et S étroits) ? Serrées ou très espacées ? » | largeurs, espacement, rythme |
| le bas de casse | « Les minuscules : petites et élégantes sous de grandes capitales, ou grandes et lisibles ? » | hauteur d'x, ascendantes |
| les formes à variantes | sur la planche `nuancier.py variantes` : « a, g, y : lesquelles ? Une forme qui n'y est pas ? » | variantes, ou une signature à dessiner |

## Formes — des mots pour aider à répondre (des exemples, pas des cases)

| Ce qu'on demande | Réponses à proposer (ce qu'on verra) |
|---|---|
| les bouts des traits | coupés droit (net, technique) · en biais (dynamique) · arrondis (doux) · en pointe (agressif) · en boule (rétro, enfantin) |
| les rondes (o, c, e) | rondes (géométrique) · ovales tendues (humaniste) · ovales régulières, fermées (grotesque) · carrées (technique) · brisées en pointe (rock, gothique) · à contre-forme penchée (garalde) · ovales penchées (calligraphique) |
| le contraste | aucun (trait constant) · doux (pinceau, garalde) · fort (didone, luxe) |
| la largeur | étroite (affiche, beaucoup de mots) · normale · large (logo, poster, sport) |
| la hauteur d'x | haute (lisible en petit) · basse (élégant, titrage) |
| les points | ronds · carrés · losanges |
| a et g | à deux étages (classique, lisible) · à un étage (géométrique, enfantin) |
| les empattements | aucun · plats et épais (égyptienne : base mecane ou option `"empattements"`) · fins (didone : base serif) · raccordés par une courbe (garalde : base serif-texte) · en coin, à pans droits ou aux flancs courbes (gravure) |
| le pochoir | pas de pochoir · minimal : une ouverture par contre-forme, le reste entier (texte court, clin d'œil ; à dessiner, règle 35) · classique : coupes droites avant chaque intersection droite et aux méplats des courbes, la structure entière, largeur constante (géométrique) ou variable (pleins et déliés) (titrage, marquage, affiche ; l'option `"pochoir"`, règle 46) · ponts partout, ou posés au hasard (à éviter) |
| l'outil, l'effet | géométrique (règle et compas) · plume ronde, trait constant · pointe ronde de stylo (bouts ronds) · plume à contraste · plume biaise (garalde) · pinceau · plume plate (calligraphie) · bec plat aux coins vifs (lettre brisée) · trait incisé (gravure) · module sur une grille (cases) · écriture attachée (plume ronde penchée, lettres liées) · pochoir, marquage · code (chasse fixe) · néon, tampon, découpe (la base la plus proche + des signatures) |

## Les lettres-clés — les formes à proposer

`python3 nuancier.py variantes out.png <direction>` les dessine dans la direction choisie. Les formes existent selon
la base ; une forme absente se dessine (c'est alors une signature de la fiche).

| Lettre | Formes de la forge | Formes à dessiner si on les veut |
|---|---|---|
| 1 | drapeau (un trait en pente) · à pied · bec courbe tenu au fût par un congé (base serif) · attaque du pinceau (base pinceau) | sans drapeau (un fût seul : à éviter en texte, il se confond avec l et I) · drapeau courbe dans une linéale · un simple élargissement du haut du fût · drapeau horizontal |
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
