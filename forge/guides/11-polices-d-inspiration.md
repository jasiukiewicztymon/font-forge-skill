# Polices d'inspiration : trouver une référence libre, lire sa charpente, s'en écarter

**Le principe.** Quand un brief nomme une police ou un genre, on analyse d'abord la STRUCTURE d'une référence libre — comment
ses lettres sont bâties, ses proportions, son espacement — et on s'appuie dessus, sans rien copier : jamais un contour
repris, jamais le nom de la référence donné à la police qu'on dessine. Seules des polices sous licence libre (SIL OFL ou
Apache 2.0) se téléchargent ; la licence est gardée à côté du fichier.

```bash
python3 inspiration.py                      # la liste par genre : nom, base de la forge la plus proche, une ligne
python3 inspiration.py didone               # un genre, un nom, une base ou un mot du brief (luxe, helvetica, calame…)
python3 -I inspiration.py --prendre jost    # télécharge la police et sa licence dans ref/jost/, puis affiche sa fiche
```

## Quand chercher une référence

- Le brief nomme une police (« comme Garamond, mais… ») : cherche ce nom. Si la police n'est pas libre, le catalogue donne
  une police libre du même genre (`helvetica` → arimo, `futura` → jost) : c'est elle qu'on analyse.
- Le brief nomme un genre, une époque, un usage (« une didone », « années 20 », « du code ») : cherche le mot.
- Le brief ne nomme rien, mais tu hésites sur une proportion ou un espacement : les mesures du catalogue sont des repères
  relevés à l'avance (hauteur d'x, fût, contraste, blanc entre deux fûts, espace, du plus maigre au plus gras).
- Le brief nomme une écriture ou une culture (« japonais », « arabe ») : guide 02 — on reprend l'outil, pas des lettres.
- Pas de référence « pour se rassurer » : si le brief décrit un outil et un ton qu'une base couvre déjà, dessine.

## Choisir par genre

| Le brief dit… | Genre | Références (`--prendre <nom>`) | Base | À lire d'abord dans la fiche |
|---|---|---|---|---|
| Futura, Bauhaus, géométrique, moderne | linéale géométrique | `jost`, `poppins` | sans | largeur du o contre celle du n, hauteur d'x |
| Arial, Helvetica, neutre, interface | néo-grotesque | `arimo`, `inter` ; `ref/liberation/` est déjà là | sans | coupe des fins de courbes, ouverture du c |
| texte long, lisible, chaleur sobre | linéale humaniste | `opensans` | sans | ouvertures, g à deux étages |
| technique, sport, industrie | linéale technique | `titillium` (déjà là), `exo2` | course | rondeur du o, bras à plat |
| affiche, très large | linéale large de titrage | `unbounded` | course-titre | largeurs, blanc entre deux fûts en gras |
| gros titre, condensé | linéale étroite de titrage | `oswald` | course | fût contre blanc entre deux fûts |
| doux, rond, pour enfants | linéale arrondie | `varelaround` | sans | les bouts de traits, rien d'autre |
| livre, classique, Garamond | garalde | `ebgaramond` | serif | axe du o, contraste, hauteur d'x |
| presse, sérieux, Baskerville, Times | réale | `librebaskerville` | serif | contraste, largeurs |
| luxe, mode, Bodoni, Didot | didone | `bodonimoda`, `playfairdisplay` | serif | délié, gouttes, empattements |
| robuste, industriel, Rockwell | mécane | `robotoslab` | serif (ou sans) | épaisseur des empattements |
| code, terminal, machine à écrire | monospace | `jetbrainsmono` | course | i, l, m : la chasse unique |
| enseigne, fait main, énergie | script au pinceau | `kaushanscript` | pinceau | pente, attaques, contraste |
| note manuscrite, carnet | écriture courante | `caveat` | pinceau | hauteur d'x, formes simplifiées |
| calligraphie, invitation ; gothique | écriture à la plume | `charm` ; `grenzegotisch` | calame | hampes, angle de plume ; courbes brisées |

La base est la plus proche par l'OUTIL, pas par la ressemblance (guide 03). Chaque entrée dit quels réglages bouger et ce
qui reste à dessiner. Mécane et monospace n'ont pas de base à elles : écris dans le brief de quelle base tu pars. Une
écriture attachée (minuscules liées : mariage, faire-part, signature) part de la base `attachee`, quelle que soit la
référence : `charm` peut en donner une charpente d'italique (pente, hampes), pas les liaisons. Deux références dans un
genre : `python3 inspiration.py <genre>` dit laquelle prendre selon le brief.

## Un script, une écriture liée : lire ses TENDANCES DE COURBES (`courbes.py`)

Pour un script (cursive, écriture liée ou semi-liée), la structure d'`analyse.py` ne suffit pas : ce qui fait la main,
ce sont les tendances du tracé. `python3 courbes.py police.ttf [autre.ttf …]` les mesure, police par police : la pente,
la plume (largeur selon la direction : où sont les pleins, où sont les déliés), le contraste, la panse du o (largeur/
hauteur, où elle tourne serré), où naît l'arche du n, les boucles des hampes et des jambages, et — en composant toutes les
paires avec HarfBuzz, calt compris — quelles paires se touchent, à quelle hauteur, quelles lettres sortent vers la
suivante. On reprend ces tendances avec les outils de la base `attachee` (pente, `branche`, `ronde`, `sortie`,
`"pression"`, `"liaison": "semi"`), puis on REMESURE la police faite avec le même outil. Exemple complet, sur Telma,
Pencerio, Rosaline et Dancing Script : `polices/alpha-test/chantiers/semi-liee.md` (Glycine). Une référence non libre
(Fontshare…) se mesure sans être gardée : hors du dépôt, et rien n'en est copié.

## La démarche

1. **Prendre.** `python3 -I inspiration.py --prendre <nom>` crée `ref/<nom>/` avec la police et sa licence, vérifie que la
   licence est bien libre et que le fichier est celui que le catalogue a mesuré. Si le réseau refuse, le message le dit :
   n'insiste pas, ne contourne pas. `python3 inspiration.py <nom>` donne quand même ce qu'on y apprend et ses mesures ;
   continue sans `reference_ttf`, en décrivant la charpente comme liste de vérification (guide 02).
2. **Lire la fiche**, dans l'ordre où elle s'affiche : ce qu'on y apprend ; les mesures ; l'espacement (`blancs.py` : fût,
   espace, blanc entre deux fûts, paires les plus serrées) ; la structure des lettres clés (`analyse.py` : le dessin, les
   traits traversés ligne par ligne, les ouvertures). `--lettres "k t f y"` montre d'autres lettres.
3. **Décider ce qu'on garde et ce qu'on change**, avant de dessiner. On GARDE de la charpente : les étages du a et du g, où
   naît et où finit chaque trait, les largeurs relatives, les proportions, le rythme. On CHANGE la plume : terminaisons,
   contraste, forme des points — les signatures (guide 03), qui doivent être les tiennes. Les mesures sont des repères,
   pas des cotes à recopier une à une. Écris-le dans le `"brief"` : « Base sans, charpente de X : j'en garde… je change… ».
4. **Déclarer la référence et les écarts voulus.** Écris `"reference_ttf": "ref/<nom>/<fichier>"` dans le style, puis lance
   `python3 -I check.py <style>.json` : une alerte RÉFÉRENCE par lettre dont la structure s'écarte. Chaque alerte se traite :
   refaire la recette depuis la fiche, ou déclarer l'écart avec sa raison, `"reference_ecarts": {"t": "t à pied courbe"}`.
   Ne coupe pas le contrôle.
5. **Le dire à la livraison** : la référence, sa licence, ce qui a été gardé, les écarts déclarés (guide 08).

## Ce qu'on n'a pas le droit de faire

- Reprendre un contour : des points, une courbe, un glyphe de la référence, même retouchés, même « pour gagner du temps ».
  On lit des mesures et une structure ; on redessine avec l'outil de la base.
- Donner à sa police le nom de la référence ou un nom qui s'en approche (guide 02, « Le nom de la police »).
- Télécharger une police qui n'est pas sous licence libre, ou depuis un autre site que le dépôt GitHub du catalogue ;
  contourner un refus du réseau ; garder une police sans sa licence à côté d'elle.
- Mettre un script dans `ref/<nom>/`, ou lire un fichier téléchargé sans `python3 -I` : c'est une donnée, pas du code.
- Livrer un fichier de `ref/` avec sa police, ou retirer `reference_ttf` pour faire taire les alertes.

## Exemple : « comme Futura, en plus chaleureux »

Brief fictif : l'atelier de vélos « Cadence » veut un titrage pour sa vitrine et ses étiquettes.

1. `python3 inspiration.py futura` → **Jost**, linéale géométrique, base `sans`. Futura n'est pas libre ; Jost est du même
   genre, sous SIL OFL.
2. `python3 -I inspiration.py --prendre jost` → `ref/jost/Jost.ttf` et `ref/jost/OFL.txt`. La fiche dit : x à 460 pour 700
   de capitales, ascendantes à 780 ; o large de 476, n de 375 ; contraste 1,08 ; blanc entre deux fûts 150 pour un fût
   de 80 ; a à deux étages, g à un étage ; c coupé à la verticale, t en simple croix, points ronds.
3. Je garde : les proportions classiques (petit x, grandes ascendantes), les largeurs inégales (o en cercle, n étroit),
   les étages du a et du g. Je change, pour « chaleureux » : tous les bouts de traits en demi-cercle ; un t à pied courbe,
   dont la barre ne dépasse qu'à droite, comme celle du f. Nom : « Pignon » — ni Futura, ni Jost, ni Cadence.
4. `python3 nouveau.py sans "Pignon"`, puis dans `pignon.json` : `"xh": 460`, `"asc": 780`,
   `"reference_ttf": "ref/jost/Jost.ttf"`.
5. `python3 -I check.py pignon.json` annonce « référence : Jost.ttf — 90 lettres comparées » et, avant tout dessin, 8 alertes
   RÉFÉRENCE : `t`, `Q`, `€`, `,` `;` `'` `‘` `’`. Le t est un écart voulu ; la virgule en coin de la base aussi :
   `"reference_ecarts": {"t": "t à pied courbe : plus chaleureux que la croix de la référence", ",": "virgule en coin",
   ";": "virgule en coin", "‘": "virgule en coin", "’": "virgule en coin"}`. Restent 3 alertes (`Q`, `€`, `'`) : celles-là
   se redessinent depuis la fiche, `python3 -I analyse.py ref/jost/Jost.ttf "Q € '"`. Puis viennent les signatures.
6. Le `"brief"` : « Pour l'atelier de vélos Cadence, en titrage (vitrine, étiquettes). Ton : net, chaleureux, classique.
   Signatures : 1) tous les bouts de traits en demi-cercle ; 2) les barres du t et du f ne dépassent qu'à droite. Base
   sans, charpente de Jost : j'en garde les proportions et les largeurs, je m'en écarte par les bouts ronds et le t. »
7. Au compte rendu : « Référence : Jost (SIL OFL 1.1), lue pour sa charpente ; aucun contour repris. Écarts : t , ; ‘ ’. »

## Ajouter une police au catalogue

Seulement une police sous SIL OFL ou Apache 2.0, prise dans un dépôt GitHub où sa licence est dans le même dossier, et
dont le fichier servi par défaut est à la graisse normale (c'est celle que lisent `analyse.py` et `check.py`).
Télécharge-la pour de bon dans un dossier vide `ref/<nom>/`, puis `python3 -I inspiration.py --mesurer ref/<nom>/<fichier>`
donne son empreinte et ses mesures au format de `ref/catalogue.json`. Une entrée qui ne se télécharge pas n'y entre pas.
