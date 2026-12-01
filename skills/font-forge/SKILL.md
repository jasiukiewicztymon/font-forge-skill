---
name: font-forge
description: Créer ou retoucher une police d'écriture (font, typeface, police de caractères, police variable) par le code, comme un dessinateur de caractères, avec la boîte à outils « forge ». Utilise ce skill dès qu'on demande de créer, dessiner, décliner ou corriger une police ou un alphabet pour un projet, une marque, une app ou un titre, même si la demande dit seulement « fais-moi une typo », « il me faut des lettres pour mon logo », « une police dans l'esprit de X » ou « rends cette police plus grasse ». Il récupère la forge, donne la démarche en 7 étapes et aiguille vers les guides et vers font-forge-drawing-rules, font-forge-signs et font-forge-qa. Pour une police nouvelle dont la direction artistique n'est pas encore précise (brief en une phrase, plusieurs DA possibles, personne qui hésite), commence par le skill generate-font, qui pose les questions et écrit la fiche DA. Ne sert pas à choisir une police existante pour une interface, ni à générer une image de lettrage.
---

# Font Forge — créer une police d'écriture par le code

La forge est une boîte à outils Python qui dessine une police variable comme le ferait un dessinateur de caractères :
une lettre est une liste de **traits**, un trait est un **squelette** épaissi par un **outil** (plume ronde, plume à
contraste, plume biaise, pinceau, calame, bec plat aux coins vifs, trait incisé — ou un module posé sur une grille), et
la graisse de la famille n'est que la largeur de cet outil. Aucun générateur d'images. Elle sort une police variable
(`.ttf`, `.woff2`), une épreuve et une page d'essai.

Ce skill marche avec n'importe quel modèle parce que le travail est découpé en étapes vérifiables : on ne part jamais
d'une page blanche (quinze bases complètes qui passent tous les contrôles, et trois options du moteur), une seule
commande dit si la police est livrable, et chaque alerte nomme la lettre, la graisse et le défaut. Il a été essayé sur
cinq briefs fictifs avec trois tailles de modèle ; ce qui a gêné dans ces essais est corrigé dans les guides.

## 0. Récupérer la forge (une fois par session)

Cherche-la d'abord, ne la télécharge que si elle manque :

```bash
ls forge/faire.py font-forge-skill/forge/faire.py 2>/dev/null          # déjà là ?
git clone --depth 1 https://github.com/jasiukiewicztymon/font-forge-skill   # sinon
cd font-forge-skill/forge
pip install -r requirements.txt        # ajoute --break-system-packages si pip le réclame
python3 check.py sans.json | tail -1   # doit afficher : OK — aucune alerte.
python3 aide.py                        # les guides et les commandes
```

- Clone refusé (dépôt privé) : si la session a un outil pour attacher un dépôt GitHub, attache
  `jasiukiewicztymon/font-forge-skill` puis clone. Sinon demande à la personne de joindre `forge.zip`, et décompresse-le.
- Travaille toujours DANS le dossier `forge/` : ses modules s'importent entre eux. Tout ce que tu produis (aperçus,
  épreuves, police) va dans `out_<nom>/`, à l'intérieur de la forge : pas de fichiers ailleurs.
- Pour une nouvelle police, tu ne modifies que deux fichiers : `<nom>.json` et `<nom>_recettes.py`. Les autres fichiers
  sont le moteur et les bases ; les modifier pour faire passer ta police casserait les bases et les polices existantes.

## 1. La démarche

| # | Étape | Ce que tu fais | Sortie |
|---|---|---|---|
| 1 | Lire le brief | usage (texte ou titrage), ton, contraintes ; brief vague ou plusieurs DA possibles : skill **generate-font** (questions, directions montrées) | la fiche DA |
| 2 | Choisir l'outil | `python3 nouveau.py` puis `python3 nouveau.py <base> "Nom"` ; lire ce que la commande dit de la base | `<nom>.json` + `<nom>_recettes.py` |
| 3 | Décider les signatures | 3 à 5 règles de dessin qui font que la police n'est PAS la base, et la CHARTE (une décision par point — fins des courbes, fûts, angles intérieurs, diagonales, rondes, becs, point et accents — tenue sur toutes les lettres : règle 42) ; les écrire dans `"brief"`, choisir `"usage"` (`"texte"` ou `"titrage"`) et remplir `"mots"` (le nom du projet tel qu'il s'écrira, un titre type) | le style rempli |
| 4 | Régler le style | `python3 aide.py reglages <nom>.json` puis modifier le `.json` | proportions, graisses, caractère |
| 5 | Dessiner les signatures | `python3 aide.py recette <nom>.json <glyphe>` puis modifier `<nom>_recettes.py` | au moins 12 lettres ou chiffres redessinés |
| 6 | Contrôler et regarder | `python3 faire.py <nom>.json` jusqu'à LIVRABLE, puis ouvrir `out_<nom>/epreuve.png` et `epreuve-petit.png`, et `python3 coherence.py <nom>.json out_<nom>/coherence.png` (la charte tenue sur toutes les lettres, règle 42), et `python3 hauteurs.py out_<nom>/<Police>.ttf --png=out_<nom>/hauteurs.png` (la hauteur des signes, skill font-forge-signs) | police + épreuves + page |
| 7 | Livrer | fichiers + compte rendu honnête | voir § 5 |

Les bases (étape 2) se choisissent par l'OUTIL que le brief appelle, et, pour la plume ronde de `sans`, par la
CHARPENTE : géométrique (`sans`), humaniste (`sans-humaniste`) ou néo-grotesque (`sans-grotesque`). `python3
nouveau.py` en liste quinze :

| Brief | Base |
|---|---|
| neutre, géométrique, interface, texte court | `sans` |
| humaniste, chaleureux, lisible ; édition, texte courant | `sans-humaniste` |
| neutre, institutionnel, interface, « à la Helvetica » | `sans-grotesque` |
| linéale arrondie, douce, signalétique | `sans-ronde` (la base `sans` avec `"bouts": "ronds"`) |
| égyptienne, mécane, presse, western | `mecane` (la base `sans` avec `"empattements": "egyptiens"`) |
| élégance, luxe, édition, fort contraste, empattements | `serif` |
| livre, site, texte long, édition sobre ; sérif lisible de 9 à 14 pt | `serif-texte` |
| technique, sport, industrie ; texte lisible | `course` |
| titrage large, dynamique, penché | `course-titre` |
| chaleur, geste, artisanat, culture | `pinceau` |
| calligraphie, plume plate, identité forte | `calame` |
| lettre brisée, gothique : bière, métal, tatouage, menus, affiches | `gothique` |
| gravé, lapidaire, glyphique, signalétique, inscription, « taillé dans la pierre » | `incise` |
| signalétique, écran, jeu, tech, affiche en cases ; lettres sur une grille | `modulaire` |
| écriture attachée (cursive) : mariage, pâtisserie, cosmétique, enseigne, signature | `attachee` |

Trois OPTIONS du moteur se posent sur une base, sans réécrire ses recettes (guide 03, § 3) :

| Brief | Option |
|---|---|
| police de code, terminal, tableaux de chiffres | `"chasse_fixe": true` sur `sans`, `course` ou `course-titre` (guide 07) |
| bouts ronds, pointe de stylo technique | `"bouts": "ronds"` sur `sans`, `course`, `course-titre` (c'est la base `sans-ronde`) |
| empattements plats et épais (égyptienne) | `"empattements": "egyptiens"` sur `sans`, `course`, `course-titre` (c'est la base `mecane`) |

La boucle des étapes 5 et 6 : **une modification, un regard.**

```bash
python3 aide.py recette <nom>.json a                 # lire la recette avant d'y toucher
python3 peek.py <nom>.json out_<nom>/a.png "a n o"   # 2 secondes : les lettres aux cinq graisses, sans construire
python3 peek.py <nom>.json out_<nom>/b.png "Il1 0O"  # des noms de glyphes (n, two, period) ou des caractères
python3 check.py <nom>.json --limite                 # quelques secondes : la graisse maximale que le dessin supporte
python3 faire.py <nom>.json                          # style + contrôles + identité + construction + épreuves + page
```

`faire.py` finit par LIVRABLE ou PAS ENCORE LIVRABLE avec les raisons. Il vérifie cinq choses : le STYLE (usage
décidé, mots du projet donnés, graisse par défaut parmi les graisses), les CONTRÔLES de dessin et d'espacement,
l'IDENTITÉ, la construction, et que la police sait ÉCRIRE les mots du projet (un caractère absent, un « & » par
exemple, s'afficherait comme un pavé noir : voir guide 04, « Ajouter un signe » ; les bases ont déjà `& @ % # ×`).
L'identité a deux mesures : l'écart à la base (40 % des lettres), que de simples réglages atteignent, et le DESSIN —
au moins 12 lettres ou chiffres dont la recette est redessinée. Changer une largeur, une hauteur d'x ou une rondeur
déplace la base sans la redessiner : cela ne fait pas une police. Ce sont les signatures, dessinées dans les recettes,
qui la font. Une signature sur les fins de courbes ou sur les têtes de fûts touche dix lettres d'un coup.

## 2. Où trouver quoi

| Besoin | Lire |
|---|---|
| cadrer la direction artistique : questions à poser, fiche DA, plusieurs DA possibles, plusieurs polices d'un coup | skill **generate-font** ; `python3 nuancier.py` esquisse des directions pour le projet, avec ses mots, et `nuancier.py variantes` les formes au choix de chaque lettre ; `questionnaire.py` pose un tour de questions dans une page |
| la démarche en détail, travailler sans personne pour répondre | `guides/01-demarche.md` |
| brief, nom, police de référence (« comme X, mais… »), écriture ou culture citée | `guides/02-brief-et-reference.md` |
| une police libre du même genre à étudier (structure, proportions, espacement) | `python3 inspiration.py`, `guides/11-polices-d-inspiration.md` |
| choisir la base, décider les signatures, régler le `.json` | `guides/03-reglages-et-signatures.md` |
| changer la CHARPENTE de la base sans sur le même outil : géométrique, humaniste, grotesque | clé `"squelette"` ; `python3 nouveau.py sans-humaniste "Nom"` / `sans-grotesque` ; guide 03 § 1 |
| une police de code ou de terminal (chasse fixe, `"chasse_fixe": true`, `"cellule"`) | `guides/07-graisses-et-approche.md`, « La chasse fixe » ; `opt_chasse_fixe.py` |
| des bouts ronds (pointe ronde de stylo technique) ou des empattements égyptiens sur toute la famille | clés `"bouts": "ronds"`, `"empattements": "egyptiens"` du style (bases sans, course, course-titre) ; `guides/04-modifier-une-recette.md`, « Les options de terminaison » |
| un pochoir (des ponts dans les traits), sur une base à traits | il se dessine dans les recettes (l'option du moteur est retirée pour l'instant) ; règles 35 et 46 (les deux pochoirs, et lequel choisir) |
| lire ou modifier une recette en cases (modulaire), un trait incisé (incise), un geste brisé (gothique), une écriture liée (attachee) | `guides/04-modifier-une-recette.md`, « Une recette en cases », « Le trait incisé », « Bec carré », « Une écriture liée » |
| une écriture attachée : d'abord l'italique aux lettres détachées, validée ; puis les liaisons, paire par paire | base `attachee` ; `guides/10-joints-et-variantes-contextuelles.md`, « Une écriture attachée » ; `python3 joints.py police.ttf` ; `python3 liaisons.py police.ttf --rythme "mots"` ; `python3 vagues.py <nom>.json` ; règles 47 à 51 |
| comment une base ou une option a été faite (essais écartés, preuves, limites) | les journaux des chantiers : `polices/alpha-test/chantiers/` |
| lire et modifier une recette (vocabulaire, règles, exemples) | `guides/04-modifier-une-recette.md` |
| ce qui est bien ou mal dessiné, cohérence, goût | skill **font-forge-drawing-rules** (ou `guides/05-regles-de-dessin.md`) |
| une alerte, un défaut signalé, la revue avant livraison | skill **font-forge-qa** (ou `guides/06-controles.md`) |
| graisses, graisse maximale, pente, approche, crénage | `guides/07-graisses-et-approche.md` |
| lettres qui bavent, mots qui se collent : les boîtes de contact | `guides/07-graisses-et-approche.md`, `python3 blancs.py police.ttf` |
| choisir une autre forme d'une lettre (a et g à un ou deux étages, y à queue droite ou courbe, l à pied, I à empattements, 0 barré ou pointé, 7 barré, t droit, R à jambe courbe ou à queue, 4 ouvert ou fermé, 1 à pied ou à bec) | `python3 aide.py variantes <nom>.json`, clé `"variantes"` du style (guide 04) |
| chiffres elzéviriens (`onum`), jeux de formes (`ss01`) : des formes que le logiciel active à la demande | `FONCTIONS` dans les recettes : `guides/10-joints-et-variantes-contextuelles.md`, « Une forme à la demande » |
| les signes `& @ % # ×` (ils sont dans toutes les bases), ajouter un autre signe | `guides/04-modifier-une-recette.md`, « Ajouter un signe » ; `signes.py` |
| joints entre lettres (barres de t communes), bouts qui changent selon la voisine, signe qui se règle sur la lettre d'avant (trait d'union : `APRES`) | `guides/10-joints-et-variantes-contextuelles.md` |
| comparer des signes, des chiffres ou des variantes entre styles, sans construire | `python3 planche_texte.py out.png "texte" <styles…>` |
| vérifier que les proportions tiennent du plus maigre au plus gras | `python3 proportions.py <nom>.json` (guide 05, règle 19 bis) |
| une petite dent au bout d'un trait, en gras (alerte DENT) | `python3 dents.py <nom>.json` : où elle est, et quels angles de fin sont propres |
| une courbe qui ondule, « bossue », « des vaguelettes » | `python3 vagues.py <nom>.json --tout` (règle 51) : la courbe dont le tour s'inverse, et où |
| après avoir modifié la forge elle-même (moteur, contrôles, recettes de base) | `python3 tests.py` : les tests automatisés des règles |
| montrer une même ligne dans plusieurs polices CONSTRUITES (ligatures et substitutions appliquées) | `python3 planche_construites.py out.png "texte" polices/alpha-test/*.ttf` |
| vérifier que la charte tient : chaque décision (fins, fûts, angles intérieurs, point…) sur toutes ses lettres | `python3 coherence.py <nom>.json out_<nom>/coherence.png` |
| placer les signes sur l'axe vertical (+ − = < > : ; - – — « » ( ) → …), montrer les options et demander | skill **font-forge-signs** ; `python3 hauteurs.py out_<nom>/<Police>.ttf --png=… [--viser=…]` |
| prouver qu'un changement n'a déplacé aucun point des autres lettres | `python3 empreinte.py --ecrire avant.json <styles…>` avant, `--comparer avant.json <styles…>` après |
| quoi livrer, le compte rendu | `guides/08-livrer.md` |
| transformer un retour en règle et en contrôle | `guides/09-retour-regle-controle.md` |
| l'histoire de chaque décision du moteur | `README.md` de la forge |

Lis le guide de l'étape où tu es, pas tous les guides d'avance.

## 3. Garde-fous

- **Propriété intellectuelle.** Aucun contour copié d'une police existante. Une police de référence prête sa charpente
  (comment ses lettres sont bâties), jamais ses contours, et son fichier doit être libre (OFL). Un logo n'est pas un
  alphabet : on n'en reprend ni les lettres ni le nom.
- **Le nom de la police est un mot à toi.** Pas celui d'une marque ni d'une police existante, et pas celui du client ou
  du projet (la police de l'app « Cairn » ne s'appelle pas « Cairn ») : son nom est sa marque, c'est à lui de décider
  de le donner à une police. S'il le demande, écris `"nom_demande": true` dans le style.
- **Pas de cliché.** Pour une écriture ou une culture citée, on reprend l'outil et la logique du trait, jamais la
  silhouette des lettres d'origine.
- **Choix ouverts.** Si plusieurs directions sont défendables et que la personne est là, pose la question et montre
  les directions (skill generate-font, `nuancier.py`), puis 2 à 4 pistes sur quelques lettres avant de dessiner
  l'alphabet, et attends son choix.
- **Les polices de la forge sont aussi les bases** : Arpent, Faste, Sillage Texte, Sillage Titre, Encre, Roseau, et
  les polices de démonstration des nouvelles bases et des options (Trame, Lisière, Socle, Linteau, Galet, Madrier,
  Lutrin, Psautier, Liseron, Réglette). Les retoucher change la base : seulement sur demande
  explicite de leur auteur, et en suivant le § 6.
- **Une base trop proche du brief.** Si le brief recoupe la raison d'être d'une base (« calligraphie arabe » sur
  `calame`, « course automobile » sur `course`, « gothique » sur `gothique`, « écriture attachée » sur `attachee`), ses
  signatures évidentes existent déjà : la police doit s'en distinguer par autre chose (pour la gothique : les
  capitales, l'angle du bec, des ogives arrondies de rotunda, une fraktur… ; pour l'écriture attachée : des capitales
  cursives, une autre pente, une autre sortie — retouchées dans la lettre seule, avant les liaisons). `nouveau.py`
  liste, pour chaque base, où une police peut s'écarter. Une option (bouts ronds, empattements, chasse fixe)
  ou une charpente est un réglage : elle ne compte pas parmi les lettres redessinées, il faut toujours des signatures.

## 4. Sans personne pour répondre, ou avec un petit modèle

**Dessine toi-même, avec le modèle de la session : Opus suffit, sans recours à un modèle plus grand.** Sur un même
cahier des charges (Thermes de Valmont, `forge/polices/v0.3-alpha/thermes-valmont/`), trois modèles ont rendu trois
polices LIVRABLE ; la personne n'en a retenu qu'une pour un usage sérieux. Ce qui les séparait n'était pas les
contrôles (tous passés) mais le regard : une police regardée en grand, lettre par lettre et en mots, contre les
règles. Ce regard est écrit : la revue express du skill font-forge-qa (§ « Revue express ») et l'index des règles de
font-forge-drawing-rules, à passer AVANT de dire qu'une police est prête. Un petit modèle cadre bien (fiche, charte,
tensions) et passe les contrôles ; il doit suivre cette revue point par point. LIVRABLE dit qu'une police est propre,
pas qu'elle est bonne : regarde-la en grand et en usage avant de la proposer.

- Écris d'abord la fiche DA de chaque police (skill generate-font, § 10) : la DA choisie et celles écartées, la base,
  3 à 5 signatures AVEC les lettres qu'elles touchent. Une signature sans liste de lettres n'est pas décidée. Mets les
  fiches en tête du compte rendu, et avance.
- Plusieurs polices d'un coup : deux polices diffèrent par la base OU par deux signatures fortes. Ne reprends pas une
  base pour un brief qui ne l'appelle pas parce que tu sais déjà la modifier.
- Suis les étapes dans l'ordre. Ne saute jamais `faire.py`. Une modification à la fois. Quand tu lances `check.py`
  seul, lis sa DERNIÈRE ligne (« OK — aucune alerte. ») : une sortie sans « ⚠ » peut aussi être une erreur Python.
- Les réglages d'abord (proportions, graisses, rondeur), mais ils ne comptent pas comme signatures. Dessine ensuite les
  signatures les plus simples : le point et la ponctuation (une fonction, toute la famille), puis une signature à fort
  rendement — la fin des courbes ouvertes ou la tête des fûts, une dizaine de lettres d'un coup (tableau du guide 03) —,
  puis les lettres repensées. Vise 15 à 20 lettres redessinées, capitales et chiffres compris, pas 12 tout juste.
- Le guide 04 contient des exemples écrits et vérifiés (point en losange, l à pied, zéro barré, ajouter un signe) :
  pars d'eux. Garde les changements de structure d'une lettre pour la fin.
- Police de texte : l, I, 1 et 0, O ne doivent pas se confondre. Le plus court est un réglage — `"variantes": {"l":
  "pied", "0": "barre"}` — mais une variante ne compte pas parmi les lettres redessinées.
- Calcule chaque cote depuis la géométrie voisine (l'axe d'un fût, le rayon d'une panse), jamais « à l'œil » : une cote
  à l'œil marche à une graisse et casse aux autres.
- Trois essais sans progrès sur la même alerte : reviens à la recette de la base pour cette lettre et applique la
  signature autrement. Une alerte qui reste se déclare, elle ne se cache pas.

## 5. Livrer

Après LIVRABLE et les deux épreuves regardées en entier : `out_<nom>/<Famille>[wght].ttf`, `.woff2`, `epreuve.png`,
`epreuve-petit.png`, `page.html` (une page autonome avec la police seule ; à publier si on te le demande et si
l'environnement le permet), plus `<nom>.json` et `<nom>_recettes.py`. Pour montrer le nom ou un titre du projet en
grand : `python3 epreuve.py "out_<nom>/<Famille>[wght].ttf" out_<nom>/titre.png 160 "700|Le titre"`.

```
Police : <Famille> — base <base> — graisses <min>-<max>
Lecture du brief : ce que j'ai compris, les choix faits sans demander
Signatures : une ligne par signature, avec les lettres concernées
Contrôles : LIVRABLE, ou les alertes qui restent et pourquoi ; identité : N lettres redessinées, ce qui est resté celui de la base
Regardé à l'œil : ce qui a été vérifié sur les épreuves ; ce qui me paraît encore faible
Usage : graisses utiles ; s'il y a une pente, la ligne CSS qui l'active (l'axe est droit par défaut)
Limites : ce que la police n'a pas
```

Ne dis « terminé » que si `faire.py` a dit LIVRABLE et que les épreuves ont été regardées. Sinon, dis ce qui reste.

## 6. Retoucher la forge elle-même (bases, moteur, contrôles)

Quand l'auteur de la forge demande de corriger une base, d'ajouter un signe ou une variante à toutes les bases, ou de
changer un contrôle, le travail n'est plus « une police » mais « l'outil de toutes les polices ». La marche qui a tenu :

1. **Empreinte avant.** `python3 empreinte.py --ecrire /tmp/avant.json sans.json arpent.json faste.json
   sillage-texte.json sillage-titre.json roseau.json encre.json`, plus les styles des bases que ton changement peut
   toucher (`lutrin.json`, `trame.json`, `linteau.json`, `psautier.json`, `liseron.json`, `lisiere.json`, `socle.json`,
   `galet.json`, `madrier.json`, `reglette.json`). À la fin, `--comparer` doit ne
   citer que les glyphes que tu voulais changer. Changer l'ORDRE des traits d'une lettre change aussi l'empreinte :
   garde l'ordre.
2. **Lis la recette de chaque base avant d'écrire** (`grep -n "G('R'" serif.py`, puis les lignes autour) : les cinq
   modules n'ont ni les mêmes gestes ni les mêmes noms, et le paramètre d'un geste peut être un bord visible, pas un axe.
3. **Une modification, un regard** : `peek.py` de la lettre SEULE, en grand, aux deux graisses extrêmes du style (pas
   au-delà : hors de ses graisses, une recette peut ne plus se tracer). Puis `check.py` du style — lis sa dernière ligne.
4. **Tous les styles** : `check.py` sur les sept styles et sur les styles d'essai, `python3 tests.py`.
5. **Règle, contrôle, test** pour chaque retour (guide 09), dans les guides ET dans les skills (font-forge,
   font-forge-drawing-rules, font-forge-qa ; font-forge-signs si le retour porte sur la hauteur d'un signe ;
   generate-font si le retour porte sur la direction artistique).
6. **Reconstruire et montrer** : les polices dans `polices/<version>/<modèle>/` — la version en cours (jamais un
   dossier de version déjà publiée ; `alpha-test/` ne reçoit que la police de démonstration d'une nouvelle base ou
   d'une option) et le nom du modèle qui les construit (`polices/README.md`) —,
   une planche avant / après (`planche_texte.py` sans construire ; `planche_construites.py` dès qu'une substitution
   est en jeu), et la liste de ce qui n'est PAS fait.

**Ajouter une variante de lettre** (clé `"variantes"`, guide 04) : la forme par défaut est déclarée en premier et ne
bouge pas d'un point (empreinte). Une variante redessine quelque chose — elle n'enlève pas un morceau (règle 33) — et
n'a pas à être la même dans toutes les bases : chaque outil a la sienne (R à queue dans la base à empattements, à jambe
courbe ailleurs ; 4 fermé là où le 4 par défaut est ouvert). Elle se montre dans un style d'essai
(`essai-<police>-<lettres>.json`), forme par défaut et variante côte à côte, au plus maigre et au plus gras. Une
variante refusée se retire du code, des styles d'essai et des guides.

**Un squelette de la base sans** (`squelettes.py`, `sans_humaniste.py`, `sans_grotesque.py`) : il garde l'outil de
glyphs.py (il l'importe) et les mêmes lettres et noms de variantes ; sans la clé, glyphs.py ne bouge pas d'un point
(empreinte). Il se montre sur `sans.json` + la seule clé (`essai-sans-<squelette>.json`) et dans sa police de
démonstration (Lisière, Socle), et `tests.py squelette` garde ce que chaque charpente promet.

**Ajouter une option du moteur** (un traitement qui touche toute la famille : bouts, empattements, chasse fixe) : un
module à part (`opt_<nom>.py`), un crochet dans `build.raw_master`, aucune recette réécrite ; sans la clé,
l'empreinte des styles est IDENTIQUE ; les décisions (quel bout, quel côté) se prennent une fois par style,
sur un master de référence, et valent pour tous (même structure partout) ; un test qui fabrique l'option et un qui
vérifie que rien ne bouge sans elle. Une NOUVELLE BASE (un autre outil) : ses recettes, son style, sa police de
démonstration dans `polices/alpha-test/`, une entrée dans `nouveau.py`, et le journal du chantier dans
`polices/alpha-test/chantiers/`.

**Un signe qui dépend de ses voisines** (trait d'union centré sur les chiffres, bas de casse après une minuscule) se
déclare dans `APRES` ou `CONTEXTUELLES` (guide 10) et ne se vérifie que sur une police CONSTRUITE.

