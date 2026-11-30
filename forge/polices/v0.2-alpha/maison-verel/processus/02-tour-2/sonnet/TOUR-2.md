# Tour 2 — Traduire et préciser : Maison Vérel

## 1. Ce que j'ai compris

- « **maison historique depuis 1927, mais de niche** », « **cristal épais taillé**, **laiton brossé**, **papier chiffon crème**, **velours noir** », « pas de marbre, pas de dorure à la feuille » : une élégance de matière, pas d'or ni de clinquant. Les lettres ressemblent au cristal et au papier : nettes, claires, sans effet.
- « **du logo jusqu'au texte courant** », « 9-10 pt sur papier chiffon », « déliés fins mais pas filiformes », « une version texte un peu moins contrastée que la version titre » : **deux styles** de la même famille, titre (contraste marqué) et texte (contraste adouci, déliés qui tiennent à 9 pt). Pas de contraste de type didone.
- « **précis, comme une gravure nette sur verre, sans bavure ni arrondi mou** » : coupes nettes, pas de gouttes, pas de boules.
- « **lumineux**… beaucoup de blanc dans les lettres et des compteurs ouverts » : hauteur d'x moyenne, ouvertures franches, capitales amples, approche aérée.
- « **retenu**… pas d'ornement gratuit, pas de paraphe » ; à éviter : « le clinquant, le froid (une didone trop raide et mécanique), le rétro (l'effet affiche 1925) » : pas de didone, pas de ligatures décoratives, pas de capitales ornées. Le dessin tient dans un détail ou deux, pas dans un style d'époque.
- « **Le Palais-Royal plutôt que la rue de la Paix** : les arcades, les enseignes gravées » : des capitales de proportions romaines, posées, des empattements d'enseigne.
- « **Le burin sur verre. Chaque trait part plein et finit en pointe fine, comme une entaille qui s'amincit.** Les empattements sont des coupes nettes et plates » : c'est l'idée forte. Traduction : axe vertical, trait qui s'amincit jusqu'à une pointe, empattements à coupe plate sans raccord arrondi.
- « **l'accent de l'É** : un triangle effilé et incliné, comme un coup de burin, posé assez haut » et « le R a une jambe droite qui se termine en délié très fin » : deux signatures nommées.

## 2. Les directions (esquisses composées sur mesure)

Image : `images/pistes.png` (chaque ligne : graisse par défaut, puis la plus grasse). Écriture de test : « MAISON VÉREL — Cœur : iris, violette ».

- **A · burin-texte** (`burin-texte=serif:hair_k=0.2,stress=0,ball_k=0,xh=500,g=deux-etages`) : axe vertical (la lame du burin est droite), pas de gouttes, déliés encore présents à 9 pt, grande ouverture. À dessiner ensuite : déliés qui finissent en entaille effilée, empattements plats à coupe nette, accent en triangle effilé, jambe du R en délié.
- **B · burin-titre** (`burin-titre=serif:hair_k=0.05,stress=0,ball_k=0,xh=455,g=deux-etages`) : la version « logo, flacon, vitrine » : déliés très fins, hauteur d'x basse, capitales plus aériennes. À dessiner ensuite : mêmes signatures, poussées : la pointe commence plus tôt sur le trait. À surveiller : c'est la direction la plus proche de la didone que tu refuses (« trop raide, mécanique ») ; la pointe fine et les coupes plates sont ce qui la tient à distance.
- **C · burin-nu** (`burin-nu=sans:squareness=0.5523,xh=480,g=deux-etages`) : la même retenue sans empattements, pour voir ce que le sans-empattement donnerait. À dessiner ensuite : fins de traits en entaille et accent en triangle, mais sans empattements à couper. Je ne la recommande pas : tu as parlé d'empattements en coupes nettes, et le sans ressemble plus à un flacon de grande surface qu'à une enseigne du Palais-Royal.

Je recommande A pour le texte et B pour le titre : une famille, deux réglages de contraste. À l'image, A et B se distinguent surtout par la finesse des déliés ; les graisses les plus grasses sont limitées par la forge (« panse trop grasse »), la famille s'arrêtera avant (autour de 600).

## 3. Les quatre questions précises

**1. L'entaille qui s'amincit : jusqu'où ?** Image : `images/pistes.png` (A, plus prudent, et B, plus poussé). Tu as dit « chaque trait part plein et finit en pointe fine ». Sur les lettres, je vois trois niveaux : (a) seulement là où le trait est déjà fin : jambe du R, diagonales de V, A, M, N, K, X, queue du Q ; (b) aussi les bouts des lettres rondes ouvertes (c, e, s, a, r, g, C, G, S, 2, 3, 5) qui finissent en pointe plutôt qu'en coupe nette ; (c) partout, y compris les fûts verticaux qui s'effilent légèrement en bas. Plus on pousse, plus la police se reconnaît de loin ; plus on pousse aussi, plus la pointe risque de s'émousser à 9 pt. Plutôt (a), (b) ou (c), A ou B comme point de départ ? Ou décris ce que tu vois.

**2. L'accent de l'É, et ses voisins.** Image : `images/verel-A.png` (l'accent de la base : un coin court, épais et bas ; B est dans `images/verel-B.png`). Ton triangle effilé et incliné se dessinera à la place. Pour le régler : la pointe fine est en bas à gauche, comme un accent aigu classique, ou en haut à droite, comme une entaille qui part du bas ? Il est court (à peine plus large que l'épaisseur d'un fût) ou long (presque la largeur d'une barre de E) ? Posé juste au-dessus de la capitale, ou nettement détaché, quitte à dépasser la hauteur de ligne en capitales (à 9 pt, des lignes serrées pourraient se toucher) ? Et le même triangle pour les accents du è, ê, ë, et pour le point du i, ou seulement pour l'É ? Ou décris ce que tu vois.

**3. La fin des traits et les empattements.** Image : `images/pistes.png` (regarde le bout du r, du e, du c et les pieds de MAISON). Tu veux des « coupes nettes et plates ». Pour les empattements : courts comme des traits fins posés sur la ligne, ou longs comme ceux d'une enseigne ? Raccordés au fût par un congé (une petite courbe) ou à angle vif, comme taillés à la lame ? Pour le bout du r, du c et du e : une pointe effilée comme l'entaille, une coupe nette inclinée, ou un bec plat ? Ou décris ce que tu vois.

**4. Les capitales et les formes des lettres.** Images : `images/lettres.png` (a, y, 0, 7, t, R, 4, 1) et `images/pistes.png` (les capitales de MAISON VÉREL). Dans VÉREL, les capitales sont-elles toutes de largeur proche, ou « à l'ancienne » (E et L étroits, O large) ? Approche serrée comme une enseigne, ou aérée comme des lettres posées dans le vide ? Pour les cartes de parfum : le 1 avec un drapeau ou avec un bec, le 0 plein ou barré (les prix et millésimes comme 1927 se lisent mieux avec un 0 distinct du O), le y à queue droite ou à queue courbe, le a à deux étages (comme dans l'image) ? Ou décris ce que tu vois.

## 4. La fiche DA, en brouillon

```
FICHE DA — Maison Vérel — Arcade (nom proposé, voir 13)

0. Ses mots        : « Maison historique depuis 1927, mais de niche » ; « cristal épais taillé, laiton brossé, papier chiffon
                     crème, velours noir » ; « pas de marbre, pas de dorure à la feuille » ; « précis, comme une gravure
                     nette sur verre, sans bavure ni arrondi mou » ; « lumineux… beaucoup de blanc dans les lettres et des
                     compteurs ouverts » ; « retenu… pas d'ornement gratuit, pas de paraphe » ; à éviter : « le clinquant,
                     le froid (une didone trop raide et mécanique), le rétro (l'effet affiche 1925) » ; « Le Palais-Royal
                     plutôt que la rue de la Paix : les arcades, la discrétion, les boutiques anciennes aux enseignes
                     gravées » ; « Le burin sur verre. Chaque trait part plein et finit en pointe fine, comme une entaille
                     qui s'amincit. Les empattements sont des coupes nettes et plates » ; « l'accent de l'É porte la
                     signature : un triangle effilé et incliné, comme un coup de burin, posé assez haut au-dessus de la
                     capitale. Le R a une jambe droite qui se termine en délié très fin. »
1. Projet          : parfumerie de niche parisienne fondée en 1927, une boutique, peu de parfums. (donné)
2. Usage           : logo, étiquettes, cartes de parfum (notes de tête, de cœur, de fond en 9-10 pt sur papier chiffon) →
                     les deux : deux styles, titre (contraste marqué) et texte (contraste adouci). (donné)
3. Mots            : « MAISON VÉREL » ; « Notes de tête : bergamote, poivre rose — Cœur : iris, violette — Fond : ambre
                     gris, santal » ; une date comme « 1927 » ou un prix comme « 185 € ». (donné, sauf la ligne de prix : choisie)
4. Personnalité    : précis, lumineux, retenu ; sobre, plutôt technique que chaleureux, classique, plutôt fait main que
                     géométrique (le burin), calme, léger. (donné + déduit)
5. Références      : le Palais-Royal : arcades, enseignes gravées ; aimé : la gravure sur verre, le cristal taillé ;
                     détesté : le clinquant, la didone raide, l'affiche 1925, les ornements. (donné)
6. DA retenue      : « Gravure sur verre » : serif à axe vertical, pointes fines, empattements à coupe plate.
                     Écartées : didone (trop raide, dite à éviter), garalde (axe incliné et gouttes : chaud et rétro),
                     calligraphie (paraphes : exclus), sans (empattements demandés).
                     Idée forte : l'entaille qui s'amincit, au bout des déliés ; niveau à fixer (question 1).
7. Outil / base    : burin → base serif (faste.json) ; je m'en écarte par : axe vertical, gouttes à 0, empattements à coupe
                     plate, déliés finissant en pointe.
8. Signatures      : 1) trait qui s'amincit jusqu'à une pointe fine — R (jambe), V A M N K X Q y k (niveau : question 1)
                     2) accent en triangle effilé incliné, posé haut — É È Ê Ë À Â Ô Î Ï et peut-être le point du i (question 2)
                     3) empattements à coupe plate, sans goutte ni boule — toutes les capitales et minuscules à empattements
                     4) compteurs ouverts et lumineux — a e c s g o, C G S, 2 3 5 6 8 9
9. Réglages        : largeur normale à ample en capitales ; hauteur d'x 500 (texte) / 455 (titre) ; contraste hair_k 0.2 (texte) /
                     0.05 (titre) ; graisses 300-600 (au-delà : « panse trop grasse » à l'esquisse) ; pente non.
10. Formes choisies : a deux étages ; g deux étages ; y, l, I, 0, 1 : à fixer (question 4) ; points : à fixer (question 2).
11. Contraintes    : caractères : œ € é è ê ë à â ô î ï ç « » — · , : ; chiffres alignés oui pour les prix et millésimes ; français ;
                     italique non.
12. À éviter       : la didone raide ; l'effet 1925 ; boules et gouttes ; paraphes ; déliés qui disparaissent à 9 pt.
13. Nom            : proposé : Arcade (les arcades du Palais-Royal), Entaille (le trait du burin), Facette (le cristal taillé).
```
