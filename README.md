# font-forge-skill

Dessiner une police d'écriture variable **par le code, comme un dessinateur de caractères** : une lettre est une liste
de traits, un trait est un squelette épaissi par un outil (plume ronde, plume à contraste, pinceau, calame), et la
graisse de la famille n'est que la largeur de cet outil. Aucun générateur d'images.

Le site du projet, qui le présente et le documente : https://jasiukiewicztymon.github.io/font-forge-skill/ (dossier
`docs/`, servi par GitHub Pages ; voir `docs/README.md`).

Ce dépôt contient deux choses :

| Dossier | Contenu |
|---|---|
| `forge/` | la boîte à outils Python : le moteur, quinze bases complètes qui passent tous les contrôles et quatre options du moteur, les contrôles automatiques, les guides (`forge/guides/`), les polices d'essai et de démonstration des bases (`forge/polices/alpha-test/`) |
| `skills/` | cinq skills pour Claude : `generate-font` (cadrer la direction artistique avec la personne : questions, fiche DA, directions montrées), `font-forge` (la démarche de construction), `font-forge-drawing-rules` (règles de dessin), `font-forge-signs` (la hauteur des signes et de la ponctuation : les pratiques admises, et la question à poser quand il y en a plusieurs), `font-forge-qa` (contrôle et corrections) |

## Démarrer

```bash
git clone --depth 1 https://github.com/jasiukiewicztymon/font-forge-skill
cd font-forge-skill/forge
pip install -r requirements.txt
python3 aide.py                          # les guides et les commandes
python3 nouveau.py                       # les bases
python3 nouveau.py pinceau "Ma Police"   # démarrer une police
python3 faire.py ma-police.json          # style + contrôles + identité + construction + épreuves + page d'essai
```

Avec Claude : enregistre les cinq skills (dans l'app, ou en copiant `skills/*` dans `.claude/skills/` pour Claude
Code), puis demande simplement « crée une police pour… ». Le skill `generate-font` trouve d'abord avec toi la
direction artistique : à partir d'une description détaillée, d'une fiche à compléter, ou d'un brainstorming guidé
quand tu ne sais pas encore ce que tu veux ; il pose des questions quand le projet admet plusieurs DA et montre les
directions possibles. Le skill `font-forge` clone ensuite ce dépôt et suit la démarche.
Les skills sont écrits pour marcher avec n'importe quel modèle : étapes vérifiables, une commande qui dit si la police
est livrable, des alertes qui nomment la lettre, la graisse et le défaut.

## Les bases et les options

Une police part toujours d'une base : un outil d'écriture et un alphabet complet qui passe tous les contrôles.
`python3 nouveau.py` en propose **quinze** :

- la plume ronde à trait constant, sur trois charpentes : `sans` (géométrique), `sans-humaniste`, `sans-grotesque` ;
  et deux bases qui sont `sans` avec une option déjà posée : `sans-ronde` (bouts ronds), `mecane` (empattements
  égyptiens) ;
- la plume à contraste, `serif` (une didone de titrage), et la plume biaise, `serif-texte` (une garalde de texte) ;
- les ronds carrés, `course` (texte) et `course-titre` (titrage penché) ;
- le pinceau, `pinceau` ; le bec plat, `calame` ; le bec plat aux coins vifs de la lettre brisée, `gothique` ;
- le trait incisé, plus fin au milieu et évasé vers ses bouts, `incise` ;
- le module posé sur une grille, `modulaire` ;
- l'écriture attachée, une italique monoligne à la plume ronde dont les minuscules se lient, `attachee`.

Et **quatre options du moteur**, qui se posent sur une base sans réécrire ses recettes : la chasse fixe (une police de
code), les bouts ronds, les empattements égyptiens, le pochoir. Chacune a sa police de démonstration dans
`forge/polices/alpha-test/`, et chaque chantier son journal de fabrication dans `forge/polices/alpha-test/chantiers/`.

## Essais

`skills/font-forge/evals/` contient cinq briefs fictifs (interface, sérif d'édition, titrage au pinceau, titrage penché,
calligraphie) avec ce qu'un bon résultat doit montrer. Ils ont été confiés à des agents de trois tailles de modèle ;
ce qui les a gênés a été corrigé dans la forge et dans les guides (voir « Essais par d'autres modèles » dans
`forge/README.md`).

## Les cahiers des charges

`cahiers-des-charges/` : des demandes complètes, prêtes à confier à un ou plusieurs modèles (skill generate-font,
entrée A). `la-forge.md` : la police du projet lui-même.

## Les polices

Les polices construites sont rangées par version de la forge, puis par modèle qui les a construites :
`forge/polices/<version>/<modèle>/`, ou `forge/polices/<version>/<projet>/<modèle>/` pour un projet confié à
plusieurs modèles (règles dans `forge/polices/README.md`).

| Dossier | Polices |
|---|---|
| `alpha-test/` | Arpent, Faste, Sillage Texte, Sillage Titre, Encre, Roseau : les essais faits pendant le développement, par plusieurs modèles ; puis les polices de démonstration des nouvelles bases et des options — Trame, Lisière, Socle, Linteau, Galet, Madrier, Lutrin, Psautier, Liseron, Réglette, Ajour, Persienne —, avec le journal de chaque chantier (`chantiers/`). Elles servent de bases et de repères, pas de polices finies |
| `v0.1-alpha/claude-haiku-5-5/`, `claude-sonnet-5-5/`, `claude-opus-5-5/` | un même prompt de sept briefs confié aux trois modèles : 21 polices, leurs sources et le compte rendu de chaque modèle ; `v0.1-alpha/JOURNAL.md` raconte comment elles ont été faites, `v0.1-alpha/comparaison.png` les montre brief par brief |
| `v0.3-alpha/maison-verel/claude-haiku-5-5/`, `claude-sonnet-5-5/`, `claude-opus-5-5/` | Maison Vérel, parfumerie de luxe parisienne : le processus complet (trois tours de questions, dessin, retours) mené avec les trois modèles — Burin, Arcade Texte et Titre, Intaille Texte et Titre ; la version 2 au premier niveau, la version 1 dans `version-1/` ; `JOURNAL.md` et `processus/` racontent tout, questions et réponses comprises |
| `v0.3-alpha/thermes-valmont/` | Thermes de Valmont : un cahier des charges complet confié aux trois modèles — Lapide, Entaille, Bisse ; le verdict de la personne : seule Bisse (Opus) convient à un usage sérieux |
| `v0.3-alpha/la-forge/claude-opus-5-5/` | Calque, la police du projet et de son site : dessinée par Opus d'après `cahiers-des-charges/la-forge.md`, retouchée deux fois avec la personne, hauteur des signes comprise |

`python3 forge/mk_atelier.py` fabrique une page pour les essayer toutes.

## Versions

La version courante est **v0.3 alpha** (`VERSION`, `CHANGELOG.md`). Chaque version publiée est un tag Git `v…` ;
pousser le tag (ou publier la release depuis l'interface GitHub) déclenche `.github/workflows/release.yml`, qui
remplit les notes depuis `CHANGELOG.md` et joint l'archive des skills et celle de toutes les polices (`forge/polices/`,
avec leurs journaux et leurs sources).

## Fichiers tiers

`forge/ref/` contient deux polices de référence sous licence SIL Open Font License 1.1, avec leur licence :
Titillium Web (`ref/titillium/`) et Liberation Sans (`ref/liberation/`). Elles servent de repère de structure ;
aucun de leurs contours n'est repris dans les polices de ce dépôt.
