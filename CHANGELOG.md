# Journal des versions

## Non publié

- **`forge/questionnaire.py`** : un tour de questions dans une page autonome — chaque question avec son image, des
  réponses cliquables, un champ « dis-le avec tes mots », un bouton qui copie les réponses. generate-font pose
  désormais chaque tour dans cette page (publiée comme artefact quand l'environnement le permet).
- **Règles de dessin 37 à 40**, tirées des retours sur les propositions pour Maison Vérel : les deux bords d'un trait
  ne se croisent pas ; un raccord se propose aussi en courbe ; un empattement part du trait qu'il termine ; un bec
  tient à son fût. generate-font : des options propres, et la version courbe de chaque raccord.
- **Base serif** : la variante « bec » du 1 est plus courte et tient au fût par un congé ; la variante « droit » du
  t n'a plus d'empattement au pied (elle se lisait f : règle 41). Formes par défaut inchangées.
- **Polices** : `forge/polices/v0.2-alpha/maison-verel/` — le processus complet avec trois modèles, journalisé
  (questions, réponses, esquisses, journaux de bord, polices).

## v0.2-alpha — 2026-11-29

Le cadrage de la direction artistique avant de dessiner, et les premières polices faites par trois modèles sur un même
prompt. Le moteur et les bases n'ont pas changé depuis la v0.1-alpha.

### Les skills (`skills/`)

- **generate-font** (nouveau) : trouver avec la personne la direction artistique précise avant de dessiner. Trois
  entrées : une description détaillée qu'on vérifie, une fiche à compléter, ou un brainstorming guidé quand on ne
  sait pas encore ce qu'on veut. Une question par ambiguïté quand un projet admet plusieurs DA (« Londres, à
  l'époque », « rock années 80 », « japonais »), l'outil et l'effet, les lettres-clés montrées (le 1, a, g, 0, R…),
  « aller loin » pour que les polices se ressemblent le moins possible, une fiche DA par police — écrite par le
  modèle lui-même quand personne ne répond. Gabarit de fiche, lexique des univers et des formes, trois cas d'essai.
- **generate-font, les questions** : d'abord écouter (questions ouvertes, ancrées dans le projet : l'objet, la
  sensation, les références aimées et détestées, le geste, la lettre qui compte), puis préciser ce qui change
  vraiment le dessin (l'idée forte, la lettre du nom, la fin des traits, les capitales), chaque fois avec une image et
  « ou dis-le avec tes mots ». La catégorie de style ne se coche plus dans une liste : elle se déduit et se montre.
  Une banque de questions précises dans le lexique.
- **font-forge** renvoie vers generate-font ; sans personne pour répondre, une fiche DA par police, et des polices
  d'une même demande qui diffèrent par la base ou par deux signatures.
- **font-forge-drawing-rules**, **font-forge-qa** : règles 35 (un pochoir : un pont par contre-forme, large) et 36
  (un geste appuyé se dose : ce n'est pas une forme par défaut), et les retours qui les ont fait naître.

### La forge (`forge/`)

- **`nuancier.py`** (nouveau) : esquisses de directions pour un projet, avec ses mots — une base, des réglages et des
  formes de lettres, dessinés depuis les recettes en quelques secondes, et ce qui se dessinera ensuite. Neuf univers
  (rock, moto, tech, bio, luxe, londres, japon, enfance, institution) et des directions sur mesure.
  `nuancier.py variantes` : les formes au choix de chaque lettre, dans la direction retenue.
- Guide 10 : la planche avant / après passe par `planche_construites.py` (le guide citait un script qui n'existait pas).

### Les polices (`forge/polices/`)

- `alpha-test/` : les six polices d'essai du développement (Arpent, Faste, Sillage Texte, Sillage Titre, Encre,
  Roseau), faites avec plusieurs modèles, quittent `v0.1-alpha/<modèle>/`.
- `v0.1-alpha/<modèle>/` : le prompt de sept briefs confié tel quel à trois modèles avec les skills de la v0.1-alpha —
  21 polices LIVRABLE, leurs sources, un compte rendu par modèle, `JOURNAL.md` (comment elles ont été faites) et
  `comparaison.png`. Crampon et Estampe (Opus) retouchées après le retour de l'auteur : pochoir à une ouverture par
  contre-forme, large et désaxée ; jambes posées à plat, la vague en variante.
- La release joint désormais l'archive de toutes les polices (`forge/polices/`) et celle des skills ; le tag peut
  s'écrire avec ou sans « v » (`v0.2-alpha` ou `0.2-alpha`).

## v0.1-alpha — 2026-11-29

Première version publiée. Alpha : la démarche et les contrôles tiennent, les bases et les polices bougeront encore.

### La forge (`forge/`)

- Moteur : une lettre est une liste de traits, un trait est un squelette épaissi par un outil ; la graisse est la
  largeur de l'outil. Polices variables (`wght`, et `slnt` pour Arpent et Sillage Titre), `.ttf` et `.woff2`.
- Six bases par outil d'écriture : `sans` (plume ronde), `serif` (plume à contraste), `course` et `course-titre`
  (ronds carrés), `pinceau`, `calame`. Même jeu de 145 caractères (latin de base, français, & @ % # ×).
- `nouveau.py` pour démarrer une police, `faire.py` pour tout enchaîner jusqu'à LIVRABLE (style, contrôles,
  identité, construction, épreuves, page d'essai).
- Contrôles automatiques (`check.py`) : JEU, FORME, POINT, CONFUSION, CHIFFRES, SIGNES, OUVERTURES, SERRÉ, ESPACE,
  FAUX POINT, DENT… ; tests de la forge (`tests.py`).
- Variantes de lettres (a, g, y, l, I, 0, 7, t, R, 4, 1), ligatures et variantes contextuelles (`liga`, `calt`),
  signes posés après une lettre (`APRES`), chiffres tabulaires.
- Espacement par boîtes de contact ; catalogue de polices libres d'inspiration (`inspiration.py`).
- Onze guides (`forge/guides/`).

### Les skills (`skills/`)

- `font-forge` (point d'entrée et démarche), `font-forge-drawing-rules` (règles de dessin), `font-forge-qa`
  (contrôle et corrections), avec cinq cas d'essai (`skills/font-forge/evals/`).

### Les polices (`forge/polices/`)

- Arpent, Faste, Sillage Texte, Sillage Titre, Encre, Roseau : les essais faits pendant le développement. Dans cette
  version, elles sont rangées sous `v0.1-alpha/claude-fable-5-2/` ; la v0.2-alpha les déplace dans `alpha-test/`
  (elles ont été faites avec plusieurs modèles).
