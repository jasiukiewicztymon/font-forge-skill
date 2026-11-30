# Journal des versions

## v0.3-alpha — 2026-11-30

Deux projets menés de bout en bout avec la personne et trois modèles (Maison Vérel, puis les Thermes de Valmont), et
ce qu'ils ont appris : des questions posées dans une page, des règles de dessin tirées des retours, une charte de
cohérence, des fonctions OpenType à la demande (chiffres elzéviriens).

### Depuis Maison Vérel

- **`build.py` : des fonctions OpenType à la demande** — `FONCTIONS` dans les recettes (`onum` pour les chiffres
  elzéviriens, `ss01`… pour un jeu de formes) ; les chiffres tabulaires ne touchent que les chiffres par défaut (des
  elzéviriens gardent leur chasse : « 1908 » ne se lit pas « 1 908 »). Guide 10, test.
- **`questionnaire.py`** : des intertitres (`{"section": …}`) pour réunir plusieurs modèles dans une page, et un mode
  `--artefact` (sans squelette ni bouton de téléchargement, marges de sécurité du téléphone, thème sombre complet).
- **generate-font** : regarder chaque image en grand avant de transmettre un tour ; une image fausse (lettre coupée
  par le cadre, forme étirée au lieu d'être dessinée, défaut montré comme une option) se corrige d'abord.
- **Polices** : `forge/polices/v0.3-alpha/thermes-valmont/` — un cahier des charges complet confié à trois modèles :
  un tour de questions (fiche, charte, esquisses), puis Lapide (Haiku), Entaille (Sonnet) et Bisse (Opus), LIVRABLE,
  avec ß et chiffres elzéviriens à la demande ; tout est journalisé.
- **Règle 42 bis** : la charte vaut aussi pour les signes et la ponctuation — le retour sur Bisse (« appliqué dans le
  plus mais pas dans le point, mais pourquoi ? c'est ça la consistance aussi ») ; `coherence.py` a une ligne « signes ».
- **`cahiers-des-charges/la-forge.md`** : le cahier des charges de la police du projet lui-même. Amendé après la
  première livraison (« enlève le point du zéro »).
- **Calque, la police du projet** : `forge/polices/v0.3-alpha/la-forge/` — dessinée par Opus seul, la pointe ronde
  d'un stylo technique écrite dans les recettes (bouts en demi-cercle, angle du stylo, second passage), `wght` 300–700
  et `slnt`, LIVRABLE ; relue en grand, puis retouchée à la demande de la personne (±, virgule, zéro, trait d'union et
  points hauts de « : ; » sur le repère du milieu). Puis la hauteur des signes, choisie par la personne sur six
  questions : signes mathématiques près des minuscules, les trois tirets au milieu des minuscules.
- **Règle 9 bis** (la virgule tourne d'une seule courbe régulière) et **règle 42 ter** (un signe composé reprend ses
  signes tels quels : « le + dans le symbol plus ou moins devrait rester carré »).
- **Un cinquième skill, font-forge-signs : la hauteur des signes et de la ponctuation.** Né de la demande de la
  personne après les retouches de Calque (« faudrait faire de recherche, créer un skill sur les différentes
  possibilitées […] et si plusieur possibilitées existent demander à l'utilisateur ses préférences à chaque fois »).
  Une recherche sourcée (32 sources, mesures sur une quarantaine de polices, `sources.md`) : les repères, ce qui n'a
  qu'une pratique admise, et pour chaque famille à plusieurs pratiques (axe de + − = < >, tirets, deux-points des
  heures, point médian, parenthèses, guillemets anglais, astérisque, flèches, ~ ^) les options, ce qui fait choisir et
  la question à poser. generate-font la pose à chaque police (tour de questions, ligne « hauteurs des signes » de la
  charte) ; règle 42 quater.
- **Le site du projet** (`docs/`, GitHub Pages) : une page qui présente et documente font-forge-skill, composée en
  Calque : le mot « forge » dont chaque lettre change seule de graisse et de pente (et grossit sous la souris), le mot
  « trait » dessiné dans la page à partir des squelettes de Calque (la pointe trace chaque trait ; l'encre, les traits
  en transparence ou le squelette ; la largeur de l'outil ; le trait survolé montre le bout qu'il cache), la démarche
  dont les étapes arrivent au fil du défilement, les skills, les outils, des règles avec les mots qui les ont fait
  naître. Pas encore de polices d'exemple : elles viendront quand une police sera assez aboutie pour être montrée.
  `docs/mettre_a_jour.py` recopie les polices et écrit les squelettes (`docs/lettre.js`) ; `docs/README.md` dit comment
  le publier.
- **`hauteurs.py`** : où sont les signes par rapport aux repères (base, x/2, x, axe des chiffres, capitale), les
  formes `case` et `calt`, la planche des contextes qui décident ; `--viser` montre une option sur une copie de la
  police, avant de toucher la recette. Marche aussi sur les polices de référence (Inter, DejaVu…). Test (8/8).
- **Le verdict sur Valmont** : « on voit que opus uniquement fourni un resultat satisfaisant pour un usage sérieux ».
  La leçon est dans font-forge § 4 : LIVRABLE dit qu'une police est propre, pas qu'elle est bonne ; pour un usage
  réel, le dessin se confie au modèle le plus capable.

### Les skills (`skills/`)

- **generate-font** : chaque tour de questions se pose dans une page (`questionnaire.py`), publiée comme artefact quand
  l'environnement le permet. Les options montrées sont propres et complètes (règles 37, 39, 40), chaque raccord est
  montré aussi en courbe (règle 38). Une idée donnée « si tu veux » se montre sur toute sa famille, avec et sans :
  elle ne s'impose pas sur la lettre citée. La fiche DA a une rubrique « Charte » (8 bis), validée au tour 3.
- **font-forge-drawing-rules** : règles 37 à 42, tirées des retours sur Maison Vérel — les deux bords d'un trait ne se
  croisent pas (37) ; un raccord se propose aussi en courbe (38) ; un empattement part du trait qu'il termine (39) ;
  un bec tient à son fût (40) ; deux lettres qui partagent un trait se distinguent ailleurs (41, « Nofes ») ; **une
  charte, tenue partout** : quelques décisions (fins des courbes, fûts, angles intérieurs, diagonales, rondes, becs,
  point et accents), chacune sur toutes les lettres qu'elle touche, ou sur aucune (42).
- **font-forge**, **font-forge-qa** : la charte dans la démarche (étape 3) et la planche de cohérence dans la revue
  (étape 6) ; les retours reçus et leur règle.

### La forge (`forge/`)

- **`coherence.py`** (nouveau) : la planche de cohérence — chaque point de la charte sur une ligne, avec toutes les
  lettres qu'il touche, aux graisses extrêmes. Une lettre traitée autrement que sa ligne saute aux yeux.
- **`questionnaire.py`** (nouveau) : un tour de questions dans une page autonome — chaque question avec son image, des
  réponses cliquables, un champ « dis-le avec tes mots », un bouton qui copie les réponses
  (exemple : `questionnaire-exemple.json`).
- **Base serif** : la variante « bec » du 1 est courte et tient au fût par un congé ; la variante « droit » du t n'a
  plus d'empattement au pied (elle se lisait f). Formes par défaut inchangées.

### Les polices (`forge/polices/`)

- `v0.3-alpha/maison-verel/` : Maison Vérel, parfumerie de luxe parisienne, avec `claude-haiku-5-5` (Burin),
  `claude-sonnet-5-5` (Arcade Texte et Titre) et `claude-opus-5-5` (Intaille Texte et Titre). Tout est journalisé
  (`JOURNAL.md`, `processus/`) : le premier cadrage à cases refusé, les trois tours (questions, réponses citées,
  esquisses), le dessin, les retours annotés, la version 2 refaite sans nouvelles questions (au premier niveau de
  chaque dossier ; la version 1 dans `version-1/`), les planches avant / après et de cohérence. Les tours ont été
  menés avec les skills de la v0.2-alpha, le dessin avec la forge de cette version. Défaut connu, laissé tel quel :
  les congés intérieurs posés sur le 5 et le 2 seulement (règle 42).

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
