# Journal des versions

## Non publié

- **Skill generate-font** : cadrer la direction artistique avant de dessiner (description détaillée vérifiée, fiche à
  compléter ou brainstorming guidé ; une question par ambiguïté ; l'outil, l'effet et les lettres-clés montrés ;
  « aller loin » ; une fiche DA par police, aussi sans personne pour répondre), avec trois cas d'essai.
- **`forge/nuancier.py`** : esquisses de directions pour un projet, avec ses mots (neuf univers, directions sur
  mesure) ; `nuancier.py variantes` : les formes au choix de chaque lettre.
- **Règles de dessin 35 et 36** : un pochoir a un pont par contre-forme, large ; un geste appuyé n'est pas une forme
  par défaut.
- **Polices** : `forge/polices/v0.1-alpha/` — le prompt de sept briefs confié à trois modèles (21 polices, sources,
  comptes rendus, `JOURNAL.md`) ; Crampon et Estampe (Opus) retouchées après retour.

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

- `alpha-test/` : Arpent, Faste, Sillage Texte, Sillage Titre, Encre, Roseau, des essais faits pendant le
  développement, par plusieurs modèles.
- `v0.1-alpha/<modèle>/` : un même prompt de sept briefs (festival rock, motocross, studio web, magasin bio, hôtel
  londonien, restaurant de sushi, la police du projet) confié à trois modèles avec les skills de cette version :
  21 polices livrables, leurs sources et un compte rendu par modèle (`forge/polices/README.md`).
