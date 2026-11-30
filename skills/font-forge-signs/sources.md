# La hauteur des signes : sources et mesures

Recherche faite le 30 novembre 2026 pour le skill font-forge-signs.

## Comment

- **Sources web** : elles sont citées par [n]. Le réseau de la session bloquait learn.microsoft.com et glyphsapp.com :
  ces sources sont citées d'après les extraits du moteur de recherche, sans lecture directe des pages.
- **Mesures** : boîtes englobantes des glyphes, avec fontTools, en graisse Regular. Les formes `case` et `calt` ont
  été essayées avec HarfBuzz.
  - Une première série de 30 polices a été mesurée par un agent de recherche.
  - Une seconde série de 9 polices installées a été mesurée par `forge/hauteurs.py`.
- **Notations** : H = capitale, x = hauteur d'x, F = chiffres alignés, A = ascendante, D = descendante, c = centre de
  la boîte.
- **Ce que valent les chiffres** : ce sont des observations, pas des normes. Nimbus Sans, Nimbus Roman, P052 et C059
  sont des clones URW de Helvetica, Times, Palatino et Century Schoolbook, pas les originaux.

## Les mesures principales (Regular)

| Police | c(+) % H | c(+) % x | c(-) % x | haut du point de « : » % x | c(«) % x | haut de “ | case / calt |
|---|---|---|---|---|---|---|---|
| Inter 4.0 | 39 (case 49) | 52 | 57 | 95 | 55 | H (= A) | calt automatique et case, y compris + − = × : |
| Source Sans 3 | 50 | 68 | 52 | 98 | 52 | A | case : ¡ ¿ @ |
| Source Serif 4 | 49 | 69 | 52 | 98 | 53 | A | case : - – — ( [ { « ‹ ¡ ¿ @ |
| IBM Plex Sans | 44 | 59 | 59 | 102 | 55 | A | aucun |
| Noto Sans | 49 | 66 | 50 | 103 | 49 | H | presque rien |
| Open Sans | 49 | 66 | 50 | 103 | 49 | H | aucun |
| Roboto 2017 | 46 | 62 | 57 | 101 | 51 | A | aucun |
| Montserrat | 50 | 67 | 52 | 101 | 50 | A | case, y compris → · • |
| Lato | 47 | 66 | 59 | 97 | 52 | au-dessus de A | case |
| DejaVu Sans | 43 (= AxisHeight) | 57 | 50 | 95 | 54 | H | MATH ; case ¡ ¿ |
| Nimbus Sans | 32 | 44 | 53 | 100 | 52 | 97 % H | aucun |
| Nimbus Roman | 38 | 56 | 50 | 102 | 50 | H ≈ A | aucun |
| JetBrains Mono | 45 | 60 | 60 | 102 | 51 | H (= A) | calt « : » entre chiffres |
| Latin Modern Math | 37 (= axe 250) | 58 | 50 | – | – | – | MATH |

Seconde série (`hauteurs.py`, centres en part de x) :

| Police | - | – | + | = | < | ( | « | · | point haut de : |
|---|---|---|---|---|---|---|---|---|---|
| Inter | 0,57 | 0,57 | 0,52 | 0,52 | 0,52 | 0,58 | 0,55 | 0,63 | 0,71–0,95 |
| DejaVu Sans | 0,50 | 0,50 | 0,57 | 0,57 | 0,57 | 0,57 | 0,54 | 0,63 | 0,72–0,95 |
| Liberation Sans | 0,50 | 0,48 | 0,63 | 0,62 | 0,62 | 0,49 | 0,50 | 0,51 | 0,81–1,00 |
| Liberation Serif | 0,51 | 0,51 | 0,72 | 0,72 | 0,72 | 0,52 | 0,49 | 0,72 | 0,76–1,02 |
| Carlito | 0,59 | 0,58 | 0,66 | 0,67 | 0,66 | 0,62 | 0,52 | 0,59 | 0,68–0,93 |
| Caladea | 0,55 | 0,55 | 0,61 | 0,61 | 0,61 | 0,60 | 0,52 | 0,63 | 0,70–0,95 |
| FreeSans | 0,53 | 0,53 | 0,44 | 0,44 | 0,44 | 0,49 | 0,52 | 0,77 | 0,80–1,00 |
| FreeSerif | 0,50 | 0,50 | 0,56 | 0,56 | 0,56 | 0,55 | 0,50 | 0,73 | 0,77–1,02 |
| Titillium Web | 0,55 | 0,54 | 0,50 | 0,50 | 0,50 | 0,62 | 0,49 | 0,57 | 0,64–0,87 |
| Calque (après les choix de la personne) | 0,50 | 0,50 | 0,55 | 0,55 | 0,55 | 0,60 | 0,50 | 0,50 | 0,52–0,67 |

## Ce que disent les sources, en bref

- **Signes mathématiques** :
  - le + est « traditionnellement placé un peu plus bas que le centre de la hauteur des chiffres » ; les signes
    restent droits en italique [1] ;
  - ils étaient « autrefois centrés sur la hauteur d'x » et sont aujourd'hui « un peu remontés » [10] ;
  - = et ≠ se centrent sur le − ; < et > ont la taille du + [13] ;
  - le − a la largeur du + et s'aligne sur le centre des chiffres [14] ;
  - sur TypeDrawers, on les aligne sur les minuscules [9] ; un studio est revenu de H vers x [11] ;
  - table MATH : AxisHeight est le centre du + et du − [5][6] ; sans table MATH, WebKit prenait x/2 [7].
- **Tirets** :
  - le trait d'union se place « un peu au-dessus du centre de la hauteur d'x » [15] ;
  - les formes sensibles à la casse sont « légèrement relevées » [16] ;
  - la feature `case` est décrite dans la spécification OpenType [4] ;
  - `case` ou `calt` : le débat est sur TypeDrawers [12].
- **Deux-points relevé** :
  - Apple le fait entre deux chiffres, par les variantes contextuelles [19] ;
  - le débat (dont l'opposition de John Hudson) est sur TypeDrawers [18] ;
  - Glyphs montre comment l'automatiser [20] ;
  - Inter explique ce que fait sa `calt` [21].
- **Point médian** : à la hauteur du trait d'union dans les polices de texte de John Hudson [17].
- **Parenthèses** :
  - le haut se rapporte à la capitale, le bas va à la moitié ou aux trois quarts de la descendante [2] ;
  - parenthèses, crochets et accolades ont la même hauteur [10] ;
  - Karen Cheng prévoit une version « capitale » [30], d'après un extrait non vérifié sur l'ouvrage.
- **Guillemets** :
  - centrés sur les bas de casse [24] ;
  - l'espacement français est une autre question [25] ;
  - guillemets droits et courbes, et le prime [22].
- **Astérisque, degré, monnaies** :
  - le degré est au haut des chiffres [1] ;
  - $ et € sont sur la hauteur des chiffres et prennent leur chasse [3] ;
  - dans une police de code, l'astérisque se centre sur les opérateurs [29].
- **Tilde et circonflexe ASCII** :
  - plus grands et plus bas que les accents [26] ;
  - placement variable selon les polices [27][32].

**Non trouvé.** Le *Lexique* de l'Imprimerie nationale et l'*Orthotypographie* de Lacroux traitent de l'espacement des
guillemets et du deux-points, pas de leur hauteur. Bringhurst n'est cité en ligne sur aucun de ces points.

## Sources

1. Microsoft, Character design standards – Math : https://learn.microsoft.com/en-us/typography/develop/character-design-standards/math
2. Microsoft, Character design standards – Punctuation : https://learn.microsoft.com/en-us/typography/develop/character-design-standards/punctuation
3. Microsoft, Character design standards – Monetary : https://learn.microsoft.com/en-us/typography/develop/character-design-standards/monetary ; Figures : https://learn.microsoft.com/en-us/typography/develop/character-design-standards/figures
4. OpenType, feature `case` : https://learn.microsoft.com/en-us/typography/opentype/spec/features_ae#tag-case ; voir aussi https://preusstype.com/techdata/otf_case.php
5. OpenType, table MATH : https://learn.microsoft.com/en-us/typography/opentype/spec/math
6. Noto Math, Building math fonts : https://github.com/notofonts/math/blob/main/documentation/building-math-fonts/index.md
7. WebKit, bug 133567 : https://bugs.webkit.org/show_bug.cgi?id=133567
8. TypeDrawers, Design differences between text font and math font : https://typedrawers.com/discussion/4767/design-differences-between-text-font-and-math-font
9. TypeDrawers, Math symbols placement : https://typedrawers.com/discussion/3595/math-symbols-placement
10. FontLab 8, Setting Your Letter Heights : https://help.fontlab.com/fontlab/8/tutorials/calfonts/3.%20Fitting%20and%20Spacing/03a%20Setting%20Your%20Letter%20Heights/
11. TypeDrawers, Case sensitive forms : https://typedrawers.com/discussion/808/case-sensitive-forms
12. TypeDrawers, Case sensitive forms in calt or case? : https://typedrawers.com/discussion/comment/13474
13. Society of Fonts, Mathematic Symbols, partie 1 : https://www.societyoffonts.com/2018/01/25/mathematic-symbolspart-1-basic-math/ ; partie 2 : https://www.societyoffonts.com/2018/02/02/mathematic-symbols-part-2comparison-and-fraction/
14. Ole Begemann, The Minus Sign : https://oleb.net/blog/2015/02/minus-sign/
15. CreativePro, Position Hyphens… : https://creativepro.com/typetalk-position-hyphens-and-other-glyphs-properly/
16. Monotype, Typography terms : https://www.monotype.com/resources/expertise/typography-terms-and-definitions
17. TypeDrawers, Periodcentered : https://typedrawers.com/discussion/407/periodcentered
18. TypeDrawers, Figure colon : https://typedrawers.com/discussion/5650/figure-colon-stylistic-set-or-contextual-alternate
19. Apple cocoa-dev, Vertically Centered Colon : https://lists.apple.com/archives/cocoa-dev/2016/Dec/msg00008.html
20. Glyphs Forum, Automate .case between numbers : https://forum.glyphsapp.com/t/automate-case-between-numbers/17422
21. Inter : https://rsms.me/inter/
22. TypeDrawers, Height of straight and curly quotes : https://typedrawers.com/discussion/1397/height-of-straight-and-curly-quotes-marks
23. TypeDrawers, Strategies for inverted exclamation and question marks : https://typedrawers.com/discussion/3550/strategies-for-inverted-exclamation-and-question-marks ; Glyphs : https://glyphsapp.com/learn/localize-your-font-spanish-inverted-question-and-exclamation-marks
24. CUY, Orthotypographie – guillemets : https://www.cuy.be/orthotypo/orthotypo_guilles.htm
25. Google Fonts Knowledge, Exploring punctuation : https://fonts.google.com/knowledge/introducing_type/exploring_punctuation
26. Glyphs, Diacritics : https://glyphsapp.com/learn/diacritics
27. Wikipedia, Tilde : https://en.wikipedia.org/wiki/Tilde
28. Glyphs, Positioning with number values : https://glyphsapp.com/learn/positioning-with-number-values ; Glyphs Forum : https://forum.glyphsapp.com/t/why-isnt-case-case-sensitive-forms-an-autogenerated-feature/35914
29. Evil Martians, Beyond monospace : https://evilmartians.com/chronicles/beyond-monospace-the-search-for-the-perfect-coding-font
30. Karen Cheng, *Designing Type*, 2ᵉ éd., chap. 7 : https://www.degruyterbrill.com/document/doi/10.12987/9780300259537-008/html
31. J. Küster, Designing Math Fonts (2004) : https://tug.org/twg/mfg/papers/jkuester/20040430-bachotex.pdf
32. Liste fontinst, Tilde/asciitilde : https://tug.org/pipermail/fontinst/2000/000675.html
