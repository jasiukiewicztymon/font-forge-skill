# Fiche DA — gabarit

Une fiche par police. Chaque rubrique est **donnée** (dite par la personne), **déduite** (dis de quoi) ou **choisie**
(par toi, sans personne pour répondre : avec la raison et l'option écartée). Une rubrique vide se voit : on ne la
remplit pas avec une généralité.

```
FICHE DA — <projet> — <nom de la police>

0. Ses mots        : <ce que la personne a dit, cité tel quel : sa sensation, ses références, le geste, la lettre>
1. Projet          : <qui, quoi, en une phrase>
2. Usage           : <où on la lira, à quelle taille> → texte | titrage | les deux (= deux styles ?)
3. Mots            : <le nom tel qu'il s'écrit> ; <un titre type> ; <une ligne de prix, de date, d'horaire>
4. Personnalité    : <3 adjectifs> ; curseurs : sobre↔expressif, chaleureux↔technique, classique↔contemporain,
                     géométrique↔fait main, calme↔énergique, léger↔massif, étroit↔large
5. Références      : <époque, lieu, culture, univers> ; aimé : <…> ; détesté : <…>
6. DA retenue      : <le nom de la direction, une phrase> ; écartées : <les autres DA possibles et pourquoi>
                     idée forte : <l'idée qui touche toute la famille, et jusqu'où on la pousse>
7. Outil / base    : <géométrique, plume ronde, pointe ronde, plume à contraste, plume biaise, pinceau, bec plat, bec aux
                     coins vifs, trait incisé, module sur une grille, plume ronde penchée aux lettres liées…> → base
                     <sans | sans-humaniste | sans-grotesque | sans-ronde | mecane | serif | serif-texte | course |
                     course-titre | pinceau | calame | gothique | incise | modulaire | attachee> ; charpente (base
                     sans) <géométrique | humaniste | grotesque> : un choix de DA, montré sur les mots du projet ;
                     options <aucune | bouts ronds | empattements égyptiens | pochoir (minimal, à dessiner, ou
                     classique, l'option) | chasse fixe> ; je m'en écarte par <…>
8. Signatures      : 1) <règle de dessin> — <lettres touchées>
                     2) <…> — <…>
                     3) <…> — <…>   (3 à 5 ; une signature sans liste de lettres n'est pas décidée)
8 bis. Charte       : une décision par point, tenue sur TOUS les caractères qu'il touche (règle 42) :
                     fins des courbes ouvertes <…> ; têtes et pieds des fûts <…> ; angles intérieurs <vifs | adoucis> ;
                     diagonales et pointes <…> ; rondes <axe, ovale> ; becs et crochets <…> ; point et accents <…> ;
                     signes et ponctuation <la même coupe : + − = « » , ’ et le point (règle 42 bis)> ;
                     hauteurs des signes <pour chaque famille à plusieurs pratiques : l'option, et qui l'a choisie
                     (skill font-forge-signs) : axe de + − = < > ; tirets ; deux-points des heures ; point médian ;
                     parenthèses ; flèches>
                     écarts : <la lettre, et pourquoi> (aucun par défaut ; une idée « si tu veux » se montre, ne s'impose pas)
9. Réglages        : largeur <…> ; hauteur d'x <…> ; contraste <…> ; graisses <…> ; pente <oui / non>
10. Formes choisies : sur la planche des variantes : a <…> ; g <…> ; y <…> ; l, I, 1, 0 <…> ; t, R, 4, 7 <…> ;
                     points <ronds / carrés / losanges> ; hors planche, à dessiner : <ex. 1 sans drapeau>
11. Contraintes    : caractères <€ & @ …> ; chiffres alignés <oui / non> ; langues ; italique
12. À éviter       : <le cliché du genre, la confusion de lettres, ce que la personne déteste>
13. Nom            : <un mot à toi ; ni le client, ni une marque, ni une police existante>
```

## Exemple rempli (sans personne pour répondre)

```
FICHE DA — festival de rock années 80 — Fulgure

1. Projet          : un festival de rock qui fait revivre les années 80. (donné)
2. Usage           : affiches, logo textuel à côté d'un pictogramme, titres du site → titrage ; lisible en petit
                     sur le site, donc ouvertures franches et pas de détail qui se bouche sous 20 px. (donné, déduit)
3. Mots            : « ROCK 80 — FESTIVAL » ; « Scène B · 22 h 30 · Larsen & guitares saturées ». (choisi : nom inventé)
4. Personnalité    : électrique, brut, festif ; expressif, énergique, massif, plutôt étroit. (déduit de « rock 80 »)
5. Références      : pochettes et logos hard rock / metal des années 80. (choisi)
6. DA retenue      : hard rock / metal — lettres anguleuses, courbes brisées en pointe.
                     Écartées : new wave (trop sage pour un festival rock), punk (pochoir, plus 77 que 80).
                     Idée forte : l'ogive, jusque dans les capitales, les chiffres et le point.
7. Outil / base    : bec plat qui taille les angles → base calame ; je m'en écarte par des courbes brisées en ogive
                     là où Roseau garde des courbes de calligraphie.
8. Signatures      : 1) toute courbe fermée se brise en pointe (ogive) — o b d p q g O Q D 0 6 8 9
                     2) les bouts des rondes ouvertes sont des pans droits — c e r f g j y s C G S 2 3 5
                     3) points et ponctuation en losange — i j . : ; ! ? et le tréma
8 bis. Charte       : fins des courbes en pan droit ; têtes et pieds des fûts coupés à plat ; angles intérieurs vifs,
                     tous ; diagonales à pointe taillée, même angle ; rondes en ogive, axe droit ; crochets en pan
                     droit (f j t y J) ; points et accents en losange ; hauteurs des signes : + − = < > sur l'axe
                     des chiffres (prix et étiquettes) ; trait d'union, tirets et « » au milieu des minuscules ; pas de
                     deux-points relevé (aucune heure à afficher). Écart : aucun.
9. Réglages        : largeur un peu étroite ; hauteur d'x haute (lisibilité en petit) ; contraste du bec gardé ;
                     la plus grasse plafonnée à ce que le dessin supporte (`check.py --limite`) ; pas de pente.
10. Formes choisies : a deux étages ; g simple ; points en losange.
11. Contraintes    : & (« Larsen & guitares ») ; pas de chiffres alignés.
12. À éviter       : le gothique de pacotille (lettres « blackletter ») ; un e qui se bouche en gras.
13. Nom            : Fulgure (la foudre) — pas le nom du festival.
```

## Résumé à montrer avant de dessiner (9 lignes)

```
<Nom> — pour <projet>, en <texte | titrage>.
DA : <direction> (plutôt que <l'autre DA>).
Outil : <outil>, base <base> (charpente <…>, options <…>, s'il y en a).
Signatures : <1> ; <2> ; <3>.
Charte : <fins> ; <fûts> ; <angles intérieurs> ; <point> — partout, sans exception.
Proportions : <largeur, hauteur d'x, contraste> ; graisses <min>-<max>.
Mots de test : <…>.
À éviter : <…>.
Je pars là-dessus ?
```
