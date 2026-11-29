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
Personne pour répondre (agent, essai, tâche de fond) : § 9.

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
7. Plutôt : géométrique / technique / à empattements / au pinceau / à la plume / pochoir / autre :
8. Des formes qui te tiennent à cœur (bouts ronds ou coupés, lettres larges ou étroites, contraste…) :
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
4. **Les directions, montrées** (§ 6) : 3 ou 4 directions DIFFÉRENTES avec les mots du projet. « Laquelle est la plus
   proche ? Qu'est-ce qu'il faudrait de plus, de moins ? »
5. **Les formes**, 2 ou 3 questions sur ce qui distinguera la police, avec des réponses à voir :
   bouts (coupés droit · en biais · arrondis · en pointe · en boule), rondes (rondes · carrées · brisées en pointe),
   contraste (aucun · doux · fort), largeur, points (ronds · carrés · losanges), a et g (un ou deux étages).
6. **Les contraintes** : caractères, chiffres alignés, graisses, pente, langues, et les mots exacts du projet.
7. **Le nom** : propose 3 noms à toi (jamais celui du client, d'une marque ou d'une police existante).

Puis la fiche complète (`fiche-da.md`), résumée en 8 lignes, et « je pars là-dessus ? ».

Quand la personne ne sait pas : ne la laisse jamais devant une question vide. Recommande, montre, et fais réagir.
« Je ne sais pas » à deux questions de suite : propose une DA complète, montre-la, et demande ce qui ne va pas.

## 6. Montrer des directions

Depuis le dossier `forge/` :

```bash
python3 nuancier.py                                                  # les directions disponibles
python3 nuancier.py out_<projet>/pistes.png "Les mots du projet" pochoir didone pinceau-japonais
```

Chaque direction (géométrique, ronde, égyptienne, technique, chanfrein, titrage penché, pochoir, didone, garalde,
pinceau, pinceau japonais, calame, anguleux) est montrée par une police déjà construite, avec les mots du projet.
Choisis 3 ou 4 directions **différentes**, pas trois variantes de la même. Montre l'image, nomme chaque piste par sa
lettre et une phrase, recommande-en une. Ce sont des repères : la police qu'on dessinera s'en écartera.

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

## 8. Plusieurs polices dans une même demande

- **Une fiche par police.** Regroupe les questions : un tour peut couvrir toutes les polices (une question par police
  au plus par tour), en commençant par celles dont la DA est la plus ouverte.
- **Des polices différentes.** Avant de dessiner, compare les fiches : deux polices d'une même demande diffèrent par
  l'outil (la base) OU par au moins deux signatures fortes. Une base employée deux fois se justifie par les deux briefs,
  jamais par « je sais la modifier ».
- Après la construction, une planche commune (`planche_construites.py` avec la même ligne) montre si elles se
  ressemblent trop.

## 9. Sans personne pour répondre (agent, essai, petit modèle)

Ne saute pas ce skill : réponds toi-même aux questions, par écrit, avant de dessiner.

- Pour chaque rubrique de la fiche : le choix, sa raison tirée du brief, et l'autre option écartée.
- Pour chaque ambiguïté (§ 7) : les DA possibles, celle que tu prends, et pourquoi.
- La fiche n'est **précise** que si elle nomme : la base, 3 à 5 signatures avec les lettres qu'elles touchent, deux ou
  trois réglages chiffrés (largeur, hauteur d'x, contraste, graisses), une chose à éviter. Une signature sans liste de
  lettres n'est pas encore une décision.
- Plusieurs polices : le § 8 s'applique, la comparaison des fiches est écrite.
- Les fiches vont en tête du compte rendu (« Lecture du brief »).

## 10. Passer à la forge

Fiche validée : suis le skill **font-forge** (ou `skills/font-forge/SKILL.md`), étape 2. La fiche remplit le style :

| Fiche | Style (`<nom>.json`) |
|---|---|
| outil, base | `python3 nouveau.py <base> "<Nom>"` |
| usage | `"usage": "texte"` ou `"titrage"` |
| mots | `"mots"` |
| personnalité, signatures, base et écart | `"brief"` (gabarit du guide 02) |
| formes à variantes (a, g, y, l, I, 0, 7, t, R, 4, 1) | `"variantes"` |
| chiffres alignés (prix, horaires, tableaux) | `"tabular_figures": true` |
| graisses, pente | `"weights"`, `"default_wght"` ; la pente existe sur les bases sans et course-titre |

À la première épreuve, montre-la et reviens à la fiche si la personne réagit : « trop sage » → quelle signature
pousser ; « pas assez lisible » → usage, hauteur d'x, ouvertures ; « ce n'est pas l'époque » → § 7.

**Ce que la forge ne fait pas**, à dire tôt : des effets (chrome, relief, usure, dégradé, texture), la couleur, des
écritures autres que le latin (avec le français). Ces effets se font ensuite sur le logo ; la police porte les FORMES.
