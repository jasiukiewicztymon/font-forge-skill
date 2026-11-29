---
name: generate-font
description: Point de départ pour créer une police d'écriture (font, typo, typeface, alphabet) - trouver avec la personne la direction artistique (DA) précise qu'elle veut AVANT de dessiner, puis lancer la forge (skill font-forge). Trois entrées - la personne donne une description détaillée (on la vérifie et on lève les ambiguïtés), elle remplit une fiche à trous, ou elle se laisse guider pas à pas dans un brainstorming parce qu'elle ne sait pas encore ce qu'elle veut. Quand un projet admet plusieurs DA, pose des questions précises et montre les directions possibles avant de dessiner. Utilise ce skill dès qu'on demande une police pour un projet, une marque, un logo, un site ou une affiche, même en une phrase vague (« une police pour mon resto », « une font années 80 »), et pour plusieurs polices dans une même demande. Sans personne pour répondre, il sert à écrire soi-même une fiche DA précise avant de dessiner.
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

## 2. Comment poser les questions

- **L'outil de questions** de l'environnement s'il existe (choix cliquables), sinon une liste numérotée en texte.
- **3 ou 4 questions par tour**, pas plus, et deux ou trois tours en tout. On ne fait pas remplir un formulaire.
- **Chaque question propose 2 à 4 réponses concrètes**, décrites par ce qu'on VERRA (« des bouts arrondis, doux »),
  pas par du jargon seul ; ta recommandation en premier, avec sa raison en quelques mots. « Autre » reste toujours
  possible, et « je ne sais pas » aussi : alors tu proposes, et tu montres (§ 6).
- **Ne demande jamais ce qui est déjà dit**, ni ce qui ne changera pas le dessin (la couleur du logo, le prix).
- **Une question qui change la DA passe avant une question de détail.** L'ordre : usage → personnalité → références
  et ambiguïtés → formes → contraintes → nom.
- Après chaque tour, **redis en deux lignes** ce que tu as compris : la personne corrige plus vite qu'elle ne décrit.

## 3. Entrée A — une description détaillée

1. Remplis la fiche avec ce qui est dit. Marque chaque rubrique : **donné**, **déduit** (dis de quoi), **manque**.
2. Cherche les **ambiguïtés** (§ 7) et les **tensions** : deux exigences qui tirent en sens contraire (« lisible en
   petit » et « remarquable sur l'affiche » ; « moderne mais pas trop simple » ; logo ET texte courant).
3. Pose un tour de questions sur les ambiguïtés et sur ce qui manque ET change le dessin. Le reste, tu le déduis et
   tu le dis.
4. Montre la fiche résumée (8 lignes) et demande : « je pars là-dessus ? ». Ne dessine qu'après le oui.

## 4. Entrée B — la fiche à compléter

Donne la fiche courte ci-dessous, à recopier et compléter ; un « ? » veut dire « aide-moi ».

```
1. Le projet, en une phrase :
2. Où on lira la police (affiche, logo, titres du site, texte courant, prix, menu…) et à quelle taille :
3. Les mots à écrire (le nom tel qu'il s'écrit, un titre, une ligne de prix ou de date) :
4. Trois adjectifs pour la personnalité :
5. Époque, lieu, culture ou univers à évoquer :
6. Des polices, logos ou lettrages que tu aimes — et un que tu n'aimes pas :
7. L'outil ou l'effet : géométrique (règle et compas) / technique / à empattements / pinceau / plume / pochoir / autre :
8. Des formes qui te tiennent à cœur (bouts ronds ou coupés, lettres larges ou étroites, contraste…) :
   et des lettres : un 1 avec drapeau courbe, en pente, droit ou sans drapeau ; a et g à un ou deux étages ; 0 barré… :
9. Contraintes : caractères (€ & @ …), chiffres alignés, graisses, italique, langues :
10. Un nom pour la police (ou « propose ») :
```

Au retour : traite-la comme l'entrée A. Chaque « ? » devient un mini-brainstorming sur cette rubrique seulement
(§ 5, l'étape correspondante).

## 5. Entrée C — le brainstorming guidé

Un tour par étape ; saute une étape dont la réponse est déjà là.

1. **L'usage.** Où et à quelle taille ? Réponses types : « logo et grands titres » (→ titrage), « titres et texte du
   site » (→ texte, ou deux styles), « prix et étiquettes » (→ texte, chiffres alignés), « affiche seulement ».
2. **La personnalité**, par curseurs : pour chacun, un côté ou le milieu.
   sobre ↔ expressif · chaleureux ↔ technique · classique ↔ contemporain · géométrique ↔ fait à la main ·
   calme ↔ énergique · léger ↔ massif · étroit ↔ large.
3. **Les références.** Une époque, un lieu, un univers ? Une police ou un lettrage aimé ? Un qu'on déteste (souvent la
   réponse la plus utile) ? Si l'univers admet plusieurs DA, c'est le moment du § 7.
4. **L'outil, l'effet** : avec quoi ces lettres auraient-elles été tracées ? Géométrique, à la règle et au compas
   (→ base sans) · plume ronde, trait constant, technique (→ sans, course) · plume à contraste, pleins et déliés
   (→ serif) · pinceau (→ pinceau) · plume plate, calligraphie (→ calame) · marquage, pochoir, plaque (→ course,
   course-titre) · autre (gravure, néon, tampon, découpe) : la base la plus proche, et ce qui se dessinera en plus.
5. **Les directions, esquissées** (§ 6) : 3 ou 4 directions qui répondent toutes au projet, par des chemins
   différents, avec ses mots. « Laquelle est la plus proche ? Qu'est-ce qu'il faudrait de plus, de moins ? »
6. **Les formes**, 2 ou 3 questions sur ce qui distinguera la police, avec des réponses à voir :
   bouts (coupés droit · en biais · arrondis · en pointe · en boule), rondes (rondes · carrées · brisées en pointe),
   contraste (aucun · doux · fort), largeur, points (ronds · carrés · losanges).
7. **Les lettres-clés**, montrées dans la direction choisie : `python3 nuancier.py variantes out.png <direction>`
   dessine chaque lettre qui a plusieurs formes (a, g, y, l, I, 0, 7, t, R, 4, 1), ses formes côte à côte. Pose-les
   en trois questions au plus : le caractère (a, g, y) ; la lisibilité (l, I, 1, 0 — obligatoire pour du texte) ;
   les détails (t, R, 4, 7). Une forme voulue qui n'est pas sur la planche (un 1 sans drapeau, un drapeau courbe
   dans une linéale, un Q à queue détachée) n'est pas refusée : elle devient une SIGNATURE à dessiner, notée dans la
   fiche avec les lettres qu'elle touche.
8. **Les contraintes** : caractères, chiffres alignés, graisses, pente, langues, et les mots exacts du projet.
9. **Le nom** : propose 3 noms à toi (jamais celui du client, d'une marque ou d'une police existante).

Puis la fiche complète (`fiche-da.md`), résumée en 8 lignes, et « je pars là-dessus ? ».

Quand la personne ne sait pas : ne la laisse jamais devant une question vide. Recommande, montre, et fais réagir.
« Je ne sais pas » à deux questions de suite : propose une DA complète, montre-la, et demande ce qui ne va pas.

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
- **Chaque esquisse dit ce qui se dessinera ensuite** (« à dessiner ensuite : pochoir à pont désaxé… ») : l'esquisse
  montre la texture et l'allure, les signatures feront la police. Dis-le à la personne.
- Montre l'image, nomme chaque piste par sa lettre et une phrase, recommande-en une. Demande ce qu'il faudrait de
  plus, de moins, et refais une planche avec ses mots à elle si besoin.

Quand la DA est choisie et la base créée, on peut aller plus loin : 2 à 4 esquisses de la police elle-même sur
quelques lettres (`n a e g R k` et un mot, skill font-forge, guide 03 § 2), et le choix de la personne.

## 7. Plusieurs DA possibles : demander

Un projet admet plusieurs DA quand :

- **une époque ou un lieu** couvre plusieurs styles. « Londres, à l'époque » : la gravure du XVIIIᵉ (empattements
  raccordés, contraste doux), les affiches victoriennes (didones grasses, égyptiennes), ou la linéale du métro de 1916.
- **un genre** en couvre plusieurs. « Rock années 80 » : hard rock et metal (anguleux, pointes), new wave (géométrique,
  large, net), punk (découpé, pochoir).
- **une culture** est citée. « Japonais » : le pinceau de l'écriture régulière, la gravure des caractères d'imprimerie,
  les enseignes, la géométrie des katakana. Dans tous les cas on reprend l'outil et le geste, jamais des lettres
  latines déguisées en idéogrammes.
- **un mot large** porte la demande : « moderne », « original », « identitaire », « élégant ».
- **deux usages** se cachent dans une seule police : logo + texte courant, affiche + petit corps.

Alors pose **une question par ambiguïté**, avec les 2 à 4 DA possibles, chacune décrite par ce qu'on verra et une base,
ta recommandation en premier. Exemple :

> **Rock années 80 : quelle scène ?**
> 1. *Hard rock / metal* (recommandé pour une affiche de festival) : lettres anguleuses, courbes brisées en pointe,
>    fins taillées. Base calame ou course-titre.
> 2. *New wave* : géométrique, large, net, ronds parfaits. Base sans.
> 3. *Punk* : découpé, pochoir, brut. Base course-titre, pochoir.

Le `lexique.md` donne ces choix pour les univers fréquents.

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
  jamais par « je sais la modifier ».
- Après la construction, une planche commune (`planche_construites.py` avec la même ligne) montre si elles se
  ressemblent trop.

## 10. Sans personne pour répondre (agent, essai, petit modèle)

Ne saute pas ce skill : réponds toi-même aux questions, par écrit, avant de dessiner.

- Pour chaque rubrique de la fiche : le choix, sa raison tirée du brief, et l'autre option écartée.
- Pour chaque ambiguïté (§ 7) : les DA possibles, celle que tu prends, et pourquoi.
- La fiche n'est **précise** que si elle nomme : la base, 3 à 5 signatures avec les lettres qu'elles touchent, deux ou
  trois réglages chiffrés (largeur, hauteur d'x, contraste, graisses), une chose à éviter. Une signature sans liste de
  lettres n'est pas encore une décision.
- Aller loin (§ 8) et plusieurs polices (§ 9) s'appliquent : la comparaison des fiches est écrite.
- Les fiches vont en tête du compte rendu (« Lecture du brief »).

## 11. Passer à la forge

Fiche validée : suis le skill **font-forge** (ou `skills/font-forge/SKILL.md`), étape 2. La fiche remplit le style :

| Fiche | Style (`<nom>.json`) |
|---|---|
| outil, base | `python3 nouveau.py <base> "<Nom>"` |
| usage | `"usage": "texte"` ou `"titrage"` |
| mots | `"mots"` |
| personnalité, signatures, base et écart | `"brief"` (gabarit du guide 02) |
| formes de lettres choisies sur la planche des variantes (a, g, y, l, I, 0, 7, t, R, 4, 1) | `"variantes"` ; une forme hors planche est une signature à dessiner |
| réglages de l'esquisse retenue (contraste, largeur, hauteur d'x…) | les mêmes clés dans le style : c'est le point de départ |
| chiffres alignés (prix, horaires, tableaux) | `"tabular_figures": true` |
| graisses, pente | `"weights"`, `"default_wght"` ; la pente existe sur les bases sans et course-titre |

À la première épreuve, montre-la et reviens à la fiche si la personne réagit : « trop sage » → quelle signature
pousser ; « pas assez lisible » → usage, hauteur d'x, ouvertures ; « ce n'est pas l'époque » → § 7.

**Ce que la forge ne fait pas**, à dire tôt : des effets (chrome, relief, usure, dégradé, texture), la couleur, des
écritures autres que le latin (avec le français). Ces effets se font ensuite sur le logo ; la police porte les FORMES.
