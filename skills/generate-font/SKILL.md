---
name: generate-font
description: Point de départ pour créer une police d'écriture (font, typo, typeface, alphabet) - trouver avec la personne la direction artistique (DA) précise qu'elle veut AVANT de dessiner, puis lancer la forge (skill font-forge). D'abord écouter (questions ouvertes, ancrées dans le projet), puis préciser ce qui change vraiment le dessin (l'idée forte, la lettre du nom, la fin des traits), en montrant des esquisses ; à partir d'une description détaillée, d'une fiche à compléter ou d'un brainstorming guidé quand la personne ne sait pas encore. Utilise ce skill dès qu'on demande une police pour un projet, une marque, un logo, un site ou une affiche, même en une phrase vague (« une police pour mon resto »), et pour plusieurs polices d'un coup. Sans personne pour répondre, il sert à écrire soi-même une fiche DA précise avant de dessiner.
---

# Generate font — de l'idée à une direction artistique précise, puis à la police

Une demande vague donne une police générique. Le même prompt de sept briefs, confié à trois modèles, l'a montré : avec
« une font pour un magasin bio », le plus petit modèle a repris la base technique qu'il savait modifier, et trois de ses
polices se ressemblaient ; les polices réussies étaient celles dont l'auteur avait d'abord décidé une idée précise
(« le pochoir des numéros de paddock », « les pistes d'un circuit imprimé »). La forge dessine bien ce qu'on lui dit
précisément. Ce skill trouve quoi lui dire.

Il produit une **fiche DA par police** (gabarit : `fiche-da.md`, à côté de ce fichier), validée par la personne, puis
passe la main au skill **font-forge**. Le lexique des univers et des mots (`lexique.md`) traduit « rock années 80 »,
« luxe », « bio » ou « japonais » en DA possibles, en outils et en formes : lis-le quand un mot du brief doit devenir
une décision de dessin.

## 1. Choisir l'entrée

| La demande | Entrée |
|---|---|
| détaillée : usage, ton, références et quelques formes sont déjà dits (5 rubriques de la fiche ou plus) | **A. Vérifier** (§ 3) |
| la personne sait ce qu'elle veut mais préfère écrire, ou demande « un modèle », « une liste à remplir » | **B. Fiche à compléter** (§ 4) |
| une phrase, un nom de projet, ou « je ne sais pas trop » | **C. Brainstorming guidé** (§ 5) |

Si tu hésites, demande-le en une question, avec ces trois réponses, et recommande celle qui colle à la demande.
Personne pour répondre (agent, essai, tâche de fond) : § 10.

## 2. Comment poser les questions : écouter, puis préciser

Un questionnaire à cases bride la personne et ne change presque rien : « didone, garalde ou linéale ? » mène à la
même base avec trois réglages, et les polices ne diffèrent que par des détails. Ce qui fait une police singulière
(l'idée qui touche toutes les lettres, la forme de LA lettre du nom, la façon dont les traits finissent) est dans la
tête de la personne : il faut la laisser le dire, puis le préciser avec elle.

- **Deux temps.** D'abord ÉCOUTER : des questions ouvertes, où la personne répond avec ses mots (§ 5, tour 1). Puis
  PRÉCISER : des questions sur des décisions de dessin, nées de ce qu'elle a dit, chacune avec une image (§ 5, tour 2).
- **Une question précise nomme une chose qu'on verra** : une lettre, un trait, un endroit de la lettre, une matière,
  un moment d'usage. « Quelle allure de luxe ? » est générique. « Le V au centre d'AVELINE : sa pointe est-elle aiguë
  comme une plume, coupée à plat comme une lettre gravée, ou descend-elle sous la ligne ? » est précise.
- **Le test, avant de poser une question** : écris pour toi deux réponses probables et ce que chacune change dans le
  dessin (la base, une signature, des lettres). Si les deux donnent presque la même police, ne la pose pas, ou rends-la
  plus précise.
- **Des exemples, pas des cases.** Une question ouverte peut proposer des pistes (« par exemple : gravé, imprimé,
  peint, découpé… ») pour aider à répondre ; elle se termine toujours par « ou dis-le avec tes mots ». Les choix
  fermés sont réservés aux FAITS (usage, caractères, casse du logo, graisses) ; la catégorie de style ne se choisit
  pas dans une liste : elle se DÉDUIT de ce que la personne a exprimé, et elle se montre (§ 6) pour qu'elle valide.
- **Reformule en dessin** après chaque tour, en deux ou trois lignes : « tu as dit "bouchon de cristal taillé" → je
  comprends : des rondes à facettes, des pans coupés sur o c e s, un point en losange ». La personne corrige plus vite
  qu'elle ne décrit. Garde ses mots exacts : ils vont dans la fiche.
- **Peu de questions, mais les bonnes** : 4 à 6 questions ouvertes courtes au premier tour, 3 à 5 précises au second,
  un tour de validation. Ne demande jamais ce qui est déjà dit, ni ce qui ne change pas le dessin (couleur, prix).
- **Pose chaque tour dans une page**, pas en texte à recopier : répondre « Q3 : b, f, mais arrondi » en lisant trois
  images est pénible. `python3 forge/questionnaire.py questions.json out_<projet>/tour-2.html` fabrique une page
  autonome : chaque question avec son image, des réponses cliquables (avec leur propre image quand c'est possible :
  découpe la planche, une image par option), un champ « dis-le avec tes mots », et un bouton qui copie toutes les
  réponses en un texte à renvoyer. Une question sans choix est ouverte (le tour 1). Publie la page si l'environnement
  sait publier une page (un artefact : `--artefact` l'écrit sans squelette ni bouton de téléchargement), sinon envoie
  le fichier HTML ; donne toujours aussi les questions en texte, pour qui préfère répondre dans la conversation.
  Plusieurs modèles sur un même projet : une seule page, un intertitre par modèle (`{"section": …}`). Avant de
  transmettre, regarde chaque image en grand : une image fausse (lettre coupée par le cadre, forme étirée au lieu
  d'être dessinée, défaut montré comme une option) se corrige avant d'être montrée. Exemple :
  `forge/questionnaire-exemple.json`.

## 3. Entrée A — une description détaillée

1. Remplis la fiche avec ce qui est dit. Marque chaque rubrique : **donné**, **déduit** (dis de quoi), **manque**.
2. Cherche les **ambiguïtés** (§ 7) et les **tensions** : deux exigences qui tirent en sens contraire (« lisible en
   petit » et « remarquable sur l'affiche » ; « moderne mais pas trop simple » ; logo ET texte courant).
3. Pose un tour de questions sur les ambiguïtés et sur ce qui manque ET change le dessin : ouvertes pour ce que la
   personne n'a pas encore dit (sa sensation, ses références, le geste), précises pour le reste (§ 2, § 5 tour 2).
   Le reste, tu le déduis et tu le dis. La **hauteur des signes** fait partie de ce qui manque presque toujours :
   pose sa question (skill font-forge-signs), sauf si le cahier des charges tranche.
4. Montre la fiche résumée (9 lignes) et demande : « je pars là-dessus ? ». Ne dessine qu'après le oui.

## 4. Entrée B — la fiche à compléter

Donne la fiche courte ci-dessous, à recopier et compléter ; un « ? » veut dire « aide-moi ».

```
1. Le projet, en une phrase :
2. Où on lira la police (affiche, logo, titres du site, texte courant, prix, menu…) et à quelle taille :
3. Les mots à écrire (le nom tel qu'il s'écrit, un titre, une ligne de prix ou de date) :
4. Trois adjectifs pour la personnalité :
5. Époque, lieu, culture ou univers à évoquer :
6. Des polices, logos ou lettrages que tu aimes — et un que tu n'aimes pas :
7. L'outil ou l'effet : géométrique (règle et compas) / technique / à empattements / pinceau / plume / pochoir /
   gravé / lettre brisée (gothique) / écriture attachée (lettres liées) / modulaire (des cases, une grille visible) /
   code (chasse fixe) / autre :
8. Des formes qui te tiennent à cœur (bouts ronds ou coupés, lettres larges ou étroites, contraste…) :
   et des lettres : un 1 avec drapeau courbe, en pente, droit ou sans drapeau ; a et g à un ou deux étages ; 0 barré… :
9. Contraintes : caractères (€ & @ …), chiffres alignés, graisses, italique, langues :
10. Un nom pour la police (ou « propose ») :
```

Au retour : traite-la comme l'entrée A. Chaque « ? » devient un mini-brainstorming sur cette rubrique seulement
(§ 5, l'étape correspondante).

## 5. Entrée C — le brainstorming guidé, en trois tours

**Tour 1 — Écouter.** Des questions ouvertes, courtes, réécrites pour CE projet (avec son nom, son objet, ses mots).
Saute celles dont la réponse est déjà là.

1. **Le projet raconté** : qui, quelle histoire, quel objet (le produit, le lieu, le flacon, la vitrine, la matière),
   et ce qui le distingue de ses voisins.
2. **L'usage concret** : où on verra la police, à quelle taille, à côté de quoi (une photo, un pictogramme, une
   dorure, un écran), en capitales ou non.
3. **La sensation** : trois mots que la police doit faire sentir — et trois qu'elle ne doit surtout pas évoquer.
4. **Les références, même hors typographie** : une marque, une affiche, une enseigne, un objet, une architecture,
   un bijou, une époque ; et une chose détestée, avec pourquoi (souvent la réponse la plus utile).
5. **Le geste** : si ces lettres avaient été faites à la main, avec quoi et comment — plume, burin, pinceau, compas,
   ciseaux, néon, tampon… ? Il n'y a pas de bonne réponse : décris.
6. **La lettre qui compte** : dans le nom, quelle lettre porterait l'identité, et comment tu la vois ?

Si la personne ne sait pas répondre à une question, propose deux ou trois images de réponses (§ 6) et fais réagir :
« plutôt ça, ou rien à voir ? ». « Je ne sais pas » deux fois de suite : propose une DA complète tirée de ce qui a
été dit, montre-la, et demande ce qui ne va pas.

**Tour 2 — Traduire et préciser.**

1. **Reformule en dessin** ce qui a été dit (§ 2), et écris la fiche en brouillon : DA, outil, idée forte.
2. **Esquisse 2 à 4 directions qui viennent de SES mots** (§ 6, directions sur mesure), pas les presets d'un univers.
   Si sa réponse n'admet qu'une direction, montre-la avec deux intensités de l'idée forte (prudente, poussée).
3. **Pose 3 à 5 questions précises**, chacune sur une décision qui différencie la police, avec une image et
   « ou décris ce que tu vois » :
   - l'idée forte : où elle touche les lettres et jusqu'où on la pousse ;
   - la lettre du nom (la pointe du V, l'accent de l'É, la jambe du R…), dessinée de deux ou trois façons ;
   - la fin des traits (goutte, coupe nette, pointe, virgule, boule) et la façon dont les traits fins sont faits ;
   - la **charpente**, dès que la base est `sans` : géométrique (rondes au compas, O rond, E étroit), humaniste
     (ovales tendus, ouvertures larges, coupes qui suivent le geste, a à deux étages et g ouvert, largeurs variées) ou
     grotesque (ouvertures fermées, bouts coupés à l'horizontale, largeurs régulières, G à éperon, a à queue). Montre
     les trois sur SES mots, côte à côte (`nuancier.py … "geo=sans" "huma=sans:squelette=humaniste"
     "grot=sans:squelette=grotesque"`) : c'est la question qui sépare « une linéale » en trois directions ;
   - une **option du moteur**, quand le brief l'appelle : bouts ronds ou coupés (`"rond=sans:bouts=ronds"`),
     empattements égyptiens ou aucun, police de code ; un pochoir, minimal ou classique, n'en est pas une : il se
     dessine (lexique, « le pochoir ») ;
   - la largeur et le rythme des capitales (toutes égales, ou à l'ancienne : O large, E étroit), l'espacement ;
   - les formes à variantes, sur la planche des lettres (`nuancier.py variantes`) : a, g, y ; l, I, 1, 0 (obligatoire
     pour du texte) ; t, R, 4, 7. Une forme voulue hors planche (un 1 sans drapeau, un V qui descend sous la ligne)
     devient une SIGNATURE à dessiner.
   - la **hauteur des signes**, dès que la police a de la ponctuation, des signes mathématiques ou des flèches :
     pour chaque famille où plusieurs pratiques sont admises (l'axe de + − = < >, les tirets, le deux-points des
     heures, le point médian, les parenthèses, les flèches…), les options dans leurs contextes, une image par option
     (`hauteurs.py --viser`), et ta recommandation tirée de l'usage. À chaque police, même si une police précédente
     a déjà eu sa réponse : c'est la demande de la personne. Le skill **font-forge-signs** donne les familles, les
     options et les questions.
   Le `lexique.md` donne des questions précises pour chaque décision.
4. **Les faits**, en choix fermés : caractères, chiffres alignés, graisses, pente, langues, mots exacts du projet.
5. **Le nom** : propose 3 noms à toi (jamais celui du client, d'une marque, d'une police existante ni d'une police
   déjà faite par la forge, dossier `forge/polices/`).

**Tour 3 — Valider.** La fiche complète (`fiche-da.md`) résumée en 9 lignes, avec l'esquisse retenue et sa CHARTE
(rubrique 8 bis : la fin des courbes, les fûts, les angles intérieurs, le point… une décision chacun, tenue sur toutes
les lettres) : « je pars là-dessus ? ».

## 6. Montrer des directions : des esquisses pour CE projet

Le nuancier ne montre pas des polices finies d'autres projets : il ESQUISSE des directions pour celui-ci, avec ses
mots. Une esquisse est une base de la forge, des réglages (contraste, largeur, hauteur d'x, rondeur, angle du bec,
coupes, pente) et des formes de lettres, dessinée depuis les recettes en quelques secondes. Depuis le dossier `forge/` :

```bash
python3 nuancier.py                                       # les univers (rock, moto, tech, bio, luxe, londres, japon…)
python3 nuancier.py bio                                   # les directions d'un univers : réglages, et ce qui se dessinera
python3 nuancier.py out_<projet>/pistes.png "Pommes bio 3,90 €" bio                     # tout l'univers
python3 nuancier.py out_<projet>/pistes.png "Pommes bio 3,90 €" bio:marche bio:epicerie \
        "verger=sans:squareness=0.6,xh=540,a=deux-etages,g=deux-etages"                 # + une direction sur mesure
python3 nuancier.py variantes out_<projet>/lettres.png bio:marche                        # les formes de chaque lettre
```

- **Compose les directions pour la DA**, ne te contente pas de l'univers le plus proche : pars des presets, change un
  réglage, ajoute une direction sur mesure (`nom=base:clé=valeur,…` ; les clés : `python3 aide.py reglages
  <style de la base>.json`, les lettres à variantes, `pente`). Les 3 ou 4 directions répondent TOUTES au brief, par
  des chemins différents : pas trois variantes d'une même idée, et pas une direction hors sujet pour faire nombre.
- **Des options propres et complètes.** Ce qu'on montre, la personne le prend pour une proposition : une option mal
  dessinée fausse sa réponse. Chaque image d'option respecte les règles de dessin (les deux bords d'un trait ne se
  croisent pas, un empattement part du trait qu'il termine, un bec tient à son fût : règles 37, 39, 40 du skill
  font-forge-drawing-rules), et chaque raccord se montre AUSSI en courbe, à côté de la version à pans droits (règle 38).
- **Une idée donnée « si tu veux » se montre, elle ne s'impose pas.** Quand la personne ajoute une possibilité (« le 5
  et le 2, tu peux les arrondir à l'intérieur si tu veux »), dessine-la sur TOUTE sa famille (tous les angles
  intérieurs, pas les deux lettres citées) et montre la planche de cohérence avec et sans : elle choisit. Posée sur la
  seule lettre citée, elle casse la famille (règle 42).
- **Chaque esquisse dit ce qui se dessinera ensuite** (« à dessiner ensuite : pochoir à pont désaxé… ») : l'esquisse
  montre la texture et l'allure, les signatures feront la police. Dis-le à la personne.
- Montre l'image, nomme chaque piste par sa lettre et une phrase, recommande-en une. Demande ce qu'il faudrait de
  plus, de moins, et refais une planche avec ses mots à elle si besoin.

Quand la DA est choisie et la base créée, on peut aller plus loin : 2 à 4 esquisses de la police elle-même sur
quelques lettres (`n a e g R k` et un mot, skill font-forge, guide 03 § 2), et le choix de la personne.

**Quelle base, quelle charpente, quelle option proposer.** La forge a quatorze bases, trois charpentes pour la plume
ronde et trois options du moteur ; le tableau « Les bases, les charpentes et les options » du `lexique.md` dit quand
proposer chacune. Les cas qui reviennent :

- **`serif-texte`** dès que la police doit se LIRE longtemps avec des empattements : un livre, un journal, le texte
  d'un site, une revue, un rapport ; ou un ton « classique, littéraire, cultivé, institutionnel ». Le contraste modéré
  et l'axe oblique tiennent à 9–14 pt. Pour des titres de luxe à fort contraste, `serif` (didone) ; pour une écriture
  visible, `calame` ; pour du texte sans empattement, `course` ou `sans`. Si la personne hésite entre une garalde et
  une didone, montre les deux (`nuancier.py`, `luxe:garalde` et `luxe:didone`).
- **La lettre brisée** quand le brief dit gothique, blackletter, médiéval, « old english », bière artisanale,
  brasserie, métal, tatouage, enseigne de taverne, diplôme, faire-part ancien, en-tête de journal. Elle reste une
  direction, mais plus une base toute faite : elle se dessine dans les recettes, au bec plat de `calame` (la base
  `gothique` est retirée pour l'instant). C'est une police de TITRAGE : elle tient en mots et en lignes courtes, pas
  en paragraphe. Deux DA au moins s'y cachent (§ 7).
- **`incise`** pour des lettres gravées, glyphiques, lapidaires : une inscription, une enseigne, une signalétique, une
  identité « taillée dans la pierre ». L'évasement se voit en grand et disparaît en petit : un titrage, ou un texte
  court en grand corps.
- **`attachee`** quand le brief dit écriture attachée, cursive, lettres liées, « script » : faire-part et mariage,
  pâtisserie, enseigne peinte, signature, cosmétique. Une italique monoligne à la plume ronde dont les minuscules se
  lient par calt (police Liseron). À ne pas confondre avec `calame` (plume plate, lettres détachées) ni `pinceau`.
  C'est une base de TITRAGE, à composer sans interlettrage (il coupe les liaisons). Signatures qui l'éloignent de
  Liseron : des capitales cursives (Liseron les garde romaines), la pente, la sortie, les proportions — décidées et
  validées sur les lettres détachées, avant les liaisons. Pour la montrer : `nuancier.py` (`luxe:attachee`) esquisse
  les lettres détachées ; les liaisons se montrent sur une police construite (`epreuve.py` sur
  `polices/alpha-test/Liseron[wght].ttf`, avec les mots du projet).
- **`modulaire`** pour des lettres en cases, sobres : signalétique, écrans, jeux, tech, affiches. Une grille de modules
  n'est pas un effet « pixel » : sans demande, pas de glitch, de néon ni d'écran ; elle se dessine comme une police
  (escaliers réguliers, ronds lisibles, une charte). La forme du module (carré, rond, arrondi) est une question à poser.
- **La charpente de `sans`** est un choix de DA, pas un réglage de fin : humaniste (chaleureux, lisible, texte
  courant), grotesque (neutre, institutionnel, interface), géométrique (net, construit). Elle se montre (§ 5, tour 2).
- **Les options** : la pointe ronde (`sans-ronde` : doux, enfance, signalétique amicale), les empattements égyptiens
  (`mecane` : presse, affiche, western, solide), la chasse fixe (code, terminal, tableaux). Une option est un réglage :
  la police a toujours besoin de ses signatures. Le pochoir reste une direction (minimal pour un clin d'œil en texte
  court, classique quand le pochoir est le sujet), mais pas une option du moteur : ses ponts se dessinent dans les
  recettes (l'option est retirée pour l'instant).

## 7. Plusieurs DA possibles : demander

Un projet admet plusieurs DA quand :

- **une époque ou un lieu** couvre plusieurs styles. « Londres, à l'époque » : la gravure du XVIIIᵉ (empattements
  raccordés, contraste doux), les affiches victoriennes (didones grasses, égyptiennes), ou la linéale du métro de 1916.
- **un genre** en couvre plusieurs. « Rock années 80 » : hard rock et metal (anguleux, pointes), new wave (géométrique,
  large, net), punk (découpé, pochoir).
- **une culture** est citée. « Japonais » : le pinceau de l'écriture régulière, la gravure des caractères d'imprimerie,
  les enseignes, la géométrie des katakana. Dans tous les cas on reprend l'outil et le geste, jamais des lettres
  latines déguisées en idéogrammes.
- **un mot large** porte la demande : « moderne », « original », « identitaire », « élégant ». « Une linéale » aussi :
  géométrique, humaniste ou grotesque (la charpente, § 5 tour 2).
- **« écriture attachée », « script », « manuscrite »** : liée (les minuscules se tiennent : faire-part, signature —
  la base `attachee`) ou détachée (une italique, un pinceau, une plume plate) ; monoligne (la plume ronde de Liseron)
  ou à pleins et déliés (plume, pinceau) ; et les capitales : romaines, ou cursives à dessiner.
- **« gothique »** : la textura (droite, dense, solennelle) ou la rotunda / fraktur (plus ronde, plus « allemande »),
  toutes à dessiner (la base est retirée pour l'instant) ; et l'époque : manuscrite (bec visible) ou gravée, imprimée
  (coins plus durs).
- **deux usages** se cachent dans une seule police : logo + texte courant, affiche + petit corps.

Alors **demande d'abord ce que la personne y met**, en question ouverte, avec les directions possibles comme
exemples pour l'aider à répondre ; puis montre celle(s) qui sortent de sa réponse. Exemple :

> **« Rock années 80 » : quand tu dis ça, tu penses à quels groupes, quelles pochettes, quelles affiches ?** Par
> exemple les logos anguleux du hard rock et du metal, le net géométrique de la new wave, le découpé du punk… ou
> autre chose : dis-le avec tes mots.

Le `lexique.md` donne les directions possibles pour les univers fréquents : elles servent à reconnaître ce que la
personne décrit, et d'exemples, pas de cases à cocher.

## 8. Aller loin : une police qui ne ressemble à aucune autre

LIVRABLE ne veut pas dire singulière. Une police prudente ressemble à sa base, et à la police voisine si plusieurs
sont faites d'un coup. Le cadrage pousse dans l'autre sens :

- **Une idée forte par police**, qui touche toute la famille et se voit à trois mètres : un pochoir, des rondes
  brisées en ogive, des pans coupés partout, des empattements en enclume, un contraste extrême. Puis on la pousse
  jusqu'au bout de ce qui reste lisible pour l'usage : le pochoir aux ponts désaxés plutôt que centrés, l'ogive aussi
  dans les capitales et les chiffres, les pans coupés jusque dans le point.
- **Dans chaque question de formes, une réponse audacieuse** à côté des réponses sages, décrite honnêtement (ce
  qu'elle apporte, ce qu'elle coûte en lisibilité). Si la personne hésite, montre les deux.
- **Contre les polices existantes** : compare la direction retenue aux polices déjà faites par la forge (dossier
  `forge/polices/`) et à la base. Si on pourrait les confondre, il manque une signature.
- **Sans personne pour répondre**, prends la version poussée de l'idée, sauf si le brief demande de la sobriété
  (texte long, institution) ; même alors, une signature au moins se voit.

## 9. Plusieurs polices dans une même demande

- **Une fiche par police.** Regroupe les questions : un tour peut couvrir toutes les polices (une question par police
  au plus par tour), en commençant par celles dont la DA est la plus ouverte.
- **Des polices différentes.** Avant de dessiner, compare les fiches : deux polices d'une même demande diffèrent par
  l'outil (la base) OU par au moins deux signatures fortes. Une base employée deux fois se justifie par les deux briefs,
  jamais par « je sais la modifier ». Deux polices sur la base `sans` qui n'ont pas le même squelette diffèrent déjà
  par la charpente de toutes leurs lettres ; il leur faut quand même chacune ses signatures.
- Après la construction, une planche commune (`planche_construites.py` avec la même ligne) montre si elles se
  ressemblent trop.

## 10. Sans personne pour répondre (agent, essai, petit modèle)

Ne saute pas ce skill : réponds toi-même aux questions, par écrit, avant de dessiner — au tour 1 avec ce que le
brief dit et ce que tu en déduis (cite ses mots), puis aux questions précises du tour 2.

- Pour chaque rubrique de la fiche : le choix, sa raison tirée du brief, et l'autre option écartée.
- Pour chaque ambiguïté (§ 7) : les DA possibles, celle que tu prends, et pourquoi.
- La fiche n'est **précise** que si elle nomme : la base, 3 à 5 signatures avec les lettres qu'elles touchent, deux ou
  trois réglages chiffrés (largeur, hauteur d'x, contraste, graisses), une chose à éviter. Une signature sans liste de
  lettres n'est pas encore une décision.
- La charte (rubrique 8 bis) est écrite : une décision par point, sans exception non justifiée, avec la ligne
  « hauteurs des signes » : pour chaque famille à plusieurs pratiques (skill font-forge-signs), l'option prise et sa
  raison tirée de l'usage.
- Aller loin (§ 8) et plusieurs polices (§ 9) s'appliquent : la comparaison des fiches est écrite.
- Les fiches vont en tête du compte rendu (« Lecture du brief »).

## 11. Passer à la forge

Fiche validée : suis le skill **font-forge** (ou `skills/font-forge/SKILL.md`), étape 2. La fiche remplit le style :

| Fiche | Style (`<nom>.json`) |
|---|---|
| outil, base, charpente | `python3 nouveau.py <base> "<Nom>"` — base `sans`, `sans-humaniste` ou `sans-grotesque` pour la plume ronde |
| options du moteur (bouts ronds, empattements égyptiens, chasse fixe) | `"bouts": "ronds"`, `"empattements": "egyptiens"`, `"chasse_fixe": true` (guide 03 § 3) ; ou les bases `sans-ronde`, `mecane` |
| module carré, rond ou arrondi ; grille | `"module"`, `"cellule"` (base modulaire) |
| usage | `"usage": "texte"` ou `"titrage"` |
| mots | `"mots"` |
| personnalité, signatures, base et écart | `"brief"` (gabarit du guide 02) |
| formes de lettres choisies sur la planche des variantes (a, g, y, l, I, 0, 7, t, R, 4, 1) | `"variantes"` ; une forme hors planche est une signature à dessiner |
| réglages de l'esquisse retenue (contraste, largeur, hauteur d'x…) | les mêmes clés dans le style : c'est le point de départ |
| chiffres alignés (prix, horaires, tableaux) | `"tabular_figures": true` |
| graisses, pente | `"weights"`, `"default_wght"` ; la pente existe sur la base sans (et celles qui en sont tirées) et sur course-titre |
| charte (8 bis) | se vérifie sur `python3 coherence.py <nom>.json out_<nom>/coherence.png` à chaque épreuve |
| hauteurs des signes (8 bis) | se règlent dans les recettes (l'axe des signes) ; se vérifient sur `python3 hauteurs.py out_<nom>/<Police>.ttf --png=out_<nom>/hauteurs.png` |

À la première épreuve, montre-la et reviens à la fiche si la personne réagit : « trop sage » → quelle signature
pousser ; « pas assez lisible » → usage, hauteur d'x, ouvertures ; « ce n'est pas l'époque » → § 7.

**Ce que la forge ne fait pas**, à dire tôt : des effets (chrome, relief, usure, dégradé, texture), la couleur, des
écritures autres que le latin (avec le français). Ces effets se font ensuite sur le logo ; la police porte les FORMES.
