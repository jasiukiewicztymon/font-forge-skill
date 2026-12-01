# Les polices de la forge

```
polices/
├── alpha-test/                    les essais du développement, et les démonstrations des bases et des options
│   ├── Arpent[slnt,wght].ttf
│   ├── Arpent[slnt,wght].woff2
│   ├── …
│   └── chantiers/                 le journal de fabrication de chaque nouvelle base ou option
├── <version>/                     la version de la forge qui les a construites (le tag Git, ex. v0.1-alpha)
│   ├── comparaison.png            (si un même brief a été confié à plusieurs modèles)
│   └── <modèle>/                  l'identifiant du modèle qui a construit ces polices
│       ├── <Famille>[axes].ttf / .woff2
│       ├── RAPPORT.md             le compte rendu du modèle, police par police
│       └── sources/               <nom>.json et <nom>_recettes.py, pour les reconstruire
└── <version>/<projet>/            un projet mené avec la personne et confié à plusieurs modèles
    ├── JOURNAL.md, processus/     tout le déroulé : questions, réponses, esquisses, retours, journaux de dessin
    └── <modèle>/                  la dernière version des polices, ses sources, son rapport
        └── version-1/             les versions précédentes, telles qu'elles ont été rendues
```

## alpha-test

Les six polices faites pendant le développement de la forge, avec plusieurs modèles, pour éprouver le moteur et les
bases. Ce sont des essais, pas des polices finies. Leurs styles (`arpent.json`…) sont aussi ceux des bases de
`nouveau.py`, et les fichiers servent de repères (`mk_atelier.py`, guide 10).

| Police | Style | Base | Axes | Glyphes |
|---|---|---|---|---|
| Arpent | `arpent.json` | sans (plume ronde, trait constant) | wght 100–700, slnt −12–0 | 150 |
| Faste | `faste.json` | serif (plume à contraste) | wght 300–800 | 150 |
| Sillage Texte | `sillage-texte.json` | course (ronds carrés) | wght 300–700 | 150 |
| Sillage Titre | `sillage-titre.json` | course-titre (ronds carrés, pente) | wght 400–800, slnt −12–0 | 150 |
| Encre | `encre.json` | pinceau | wght 300–700 | 157 (ligatures et variante contextuelle) |
| Roseau | `roseau.json` | calame (bec plat) | wght 300–700 | 150 |

Les six ont le même jeu de 145 caractères (latin de base et français, signes & @ % # ×).

### Les polices de démonstration des bases et des options

Sept chantiers ont ajouté des bases et des options à la forge. Chacun a mis ici la police qui le montre — une base
telle qu'elle est livrée, ou une base avec une option, sans signature à elle : ce ne sont pas des polices à livrer — et
son journal de fabrication, dans `chantiers/` : ce qui a été ajouté, les essais écartés, les preuves, les limites, les
retours de la personne. Deux autres, l'option pochoir et la base `gothique` (la lettre brisée), sont retirés du moteur
pour l'instant : seul leur journal reste (`chantiers/pochoir.md`, `chantiers/gothique.md`). Leurs styles (`trame.json`…)
sont dans `forge/` ; ceux des bases sont ceux de `nouveau.py`. Axes et nombre de glyphes lus dans les fichiers avec
fontTools.

| Police | Style | Base ou option | Axes | Glyphes | Journal du chantier |
|---|---|---|---|---|---|
| Trame | `trame.json` | base `modulaire` (un module par case d'une grille) | wght 300–700, défaut 700 | 150 | [`chantiers/modulaire.md`](alpha-test/chantiers/modulaire.md) |
| Réglette | `reglette.json` | option chasse fixe, sur `course` (une police de code) | wght 300–700 | 163 (158 caractères : les signes du code en plus) | [`chantiers/chasse-fixe.md`](alpha-test/chantiers/chasse-fixe.md) |
| Lisière | `lisiere.json` | base `sans-humaniste` (squelette humaniste, `sans_humaniste.py`) | wght 100–700, slnt −12–0 | 150 | [`chantiers/squelettes.md`](alpha-test/chantiers/squelettes.md) |
| Socle | `socle.json` | base `sans-grotesque` (squelette grotesque, `sans_grotesque.py`) | wght 100–700, slnt −12–0 | 150 | [`chantiers/squelettes.md`](alpha-test/chantiers/squelettes.md) |
| Linteau | `linteau.json` | base `incise` (trait incisé, `profil.py`) | wght 300–700 | 150 | [`chantiers/incise.md`](alpha-test/chantiers/incise.md) |
| Galet | `galet.json` | option bouts ronds, sur `sans` (la base `sans-ronde`) | wght 100–700, slnt −12–0 | 150 | [`chantiers/terminaisons.md`](alpha-test/chantiers/terminaisons.md) |
| Madrier | `madrier.json` | option empattements égyptiens, sur `sans` (la base `mecane`) | wght 100–700, slnt −12–0 | 150 | [`chantiers/terminaisons.md`](alpha-test/chantiers/terminaisons.md) |
| Lutrin | `lutrin.json` | base `serif-texte` (plume biaise, une garalde) | wght 300–700 ; `onum` | 159 (145 caractères + 10 elzéviriens à la demande) | [`chantiers/serif-texte.md`](alpha-test/chantiers/serif-texte.md) |
| Glycine | `glycine.json` | base `attachee` + options `"liaison": "semi"`, `"pression"`, `"pression_sens"` et `"boucles"` (écriture semi-liée à la plume pointue, hampes bouclées, d'après les tendances de quatre scripts) | wght 300–700 (9 masters) | les formes de Liseron, liées seulement là où le geste va vers la suivante | [`chantiers/semi-liee.md`](alpha-test/chantiers/semi-liee.md) |
| Liseron | `liseron.json` | base `attachee` (écriture attachée : italique monoligne à la plume ronde, minuscules liées par calt) | wght 300–700 | 809 (147 caractères, æ Æ en plus ; 657 formes liées, posées par calt) | [`chantiers/attachee.md`](alpha-test/chantiers/attachee.md) |

Chacune a fini LIVRABLE (`python3 faire.py <style>.json`) dans son chantier ; `python3 tests.py` garde ce que chaque
base et chaque option promettent. Les principales images de preuve de chaque journal sont
gardées à côté de lui, dans `alpha-test/chantiers/images/<chantier>/`.

## v0.1-alpha

Un même prompt, sept briefs de police, confié tel quel à trois modèles avec les trois skills et la forge v0.1-alpha
(chacun dans sa propre copie du dépôt). `JOURNAL.md` raconte comment elles ont été faites, les relances, les
retouches et ce que cela a changé ; `comparaison.png` les montre brief par brief ; chaque `RAPPORT.md` donne les
signatures, les contrôles et les limites de chaque police.

| Brief | `claude-haiku-5-5` | `claude-sonnet-5-5` | `claude-opus-5-5` |
|---|---|---|---|
| 1. Festival rock années 80 | Criniere (course-titre) | Larsen (course-titre) | Fulgure (calame) |
| 2. Motocross et quad | Ornière (course) | Crampon (course-titre) | Crampon (course-titre, pochoir) |
| 3. Entreprise web | Cadrant (course) | Routage (course) | Cuivre (course) |
| 4. Magasin bio, texte et titres | Terreau (course) | Graine (sans) | Semence (sans) |
| 5. Hôtel de luxe à Londres | Brumell (serif) | Sceptre (serif) | Hanovre (serif) |
| 6. Restaurant de sushi | Kaiten (calame) | Sumi (pinceau) | Estampe (pinceau) |
| 7. La police du projet | Fondation (sans) | Lueur (calame) | Enclume (sans, égyptienne) |

Les 21 polices sont LIVRABLE (`faire.py`). Sonnet et Opus y sont arrivés d'un seul passage. Haiku a rendu 2 polices
livrables sur 7 au premier passage, 4 après une relance (« termine les autres »), 7 après une seconde relance qui
donnait une piste par police tirée de ses propres diagnostics.

Retouches après le retour de l'auteur (détail dans `claude-opus-5-5/RAPPORT.md`, version d'origine dans l'historique
Git) : Crampon (pochoir : une ouverture par contre-forme, plus large, désaxée vers 1 h, un pont au plus par lettre) et Estampe
(jambes posées à plat, la vague en variante).

Ce que les contrôles ne voient pas : une police LIVRABLE peut rester très proche de sa base, ou répondre mal au brief.
Haiku a refait trois polices sur la base `course` (Ornière, Cadrant, Terreau), qui se ressemblent ; Terreau, pour un
magasin bio, en a gardé le dessin technique. Les signatures de Sonnet passent par des fonctions communes plutôt que
par un dessin lettre à lettre ; Larsen et Crampon (Sonnet) sont proches l'une de l'autre, et Sumi proche d'Encre.

## v0.3-alpha

`maison-verel/` : une parfumerie de luxe parisienne, le processus complet mené avec la personne et confié à trois
modèles. `JOURNAL.md` raconte tout, étape par étape, et renvoie au matériel de `processus/` (le premier cadrage à
cases refusé, les trois tours de questions et les réponses citées, les esquisses, les retours annotés, les journaux
de dessin, les planches avant / après et de cohérence).

| Modèle | Police | Base | Version 2 (premier niveau) | Version 1 (`version-1/`) |
|---|---|---|---|---|
| `claude-haiku-5-5` | Burin | serif | 18 lettres redessinées, après une relance | 15 lettres |
| `claude-sonnet-5-5` | Arcade Texte, Arcade Titre | serif | 53 et 54 lettres redessinées | 15 lettres |
| `claude-opus-5-5` | Intaille Texte, Intaille Titre | serif | 55 lettres redessinées | 51 lettres |

Toutes LIVRABLE. Les tours de questions ont été menés avec les skills de la v0.2-alpha ; le dessin, des deux versions,
avec la forge de la v0.3-alpha (règles 37 à 41, le 1 à bec et le t droit de la base serif). Défaut connu, laissé tel
quel : les congés intérieurs posés sur le 5 et le 2 seulement, qui cassent leur courbe (règle 42, née de ce retour).

`thermes-valmont/` : des bains thermaux du Valais, un cahier des charges complet confié aux trois mêmes modèles —
un tour de questions, puis le dessin. Trois polices variables 300–500, LIVRABLE, avec ß et chiffres elzéviriens à la
demande (`onum`) : *Lapide* (Haiku), *Entaille* (Sonnet), *Bisse* (Opus). Le verdict de la personne : seule Bisse
(Opus) donne un résultat satisfaisant pour un usage sérieux ; les deux autres sont propres au sens des contrôles, pas
au sens du projet. `JOURNAL.md` raconte tout.

`la-forge/` : la police du projet lui-même (logo, site, documentation, planches), d'après
`cahiers-des-charges/la-forge.md`, confiée à Opus seul après le verdict sur Valmont. *Calque* : la pointe ronde d'un
stylo technique sur des squelettes de linéale humaniste, police variable `wght` 300–700 et `slnt` 0 à −10°, 174
caractères, LIVRABLE. Relue en grand et retouchée une fois (huit points, dont cinq demandés par la personne) ; la
hauteur des signes reste à choisir avec la personne. `JOURNAL.md` raconte tout.

## Les versions suivantes

- **Par version, puis par modèle** : `polices/<version>/<modèle>/`. La version est celle de la forge qui a construit
  les polices (le tag Git) ; le dossier du modèle porte l'identifiant du modèle qui a lancé la construction, en minuscules et avec des tirets.
  Une police dessinée sans modèle prend le nom de son auteur.
- **Un projet confié à plusieurs modèles** se range par version, puis par projet, puis par modèle :
  `polices/<version>/<projet>/<modèle>/`, avec au niveau du projet un `JOURNAL.md` et un dossier `processus/` qui
  garde tout (questions, réponses, esquisses, journaux de dessin), pour pouvoir raconter le processus.
- **Une police refaite dans un même projet** (après un retour) : la dernière version au premier niveau du dossier du
  modèle, les précédentes dans `version-1/`, `version-2/`…, telles qu'elles ont été rendues.
- **Une police rangée ne se réécrit pas** : reconstruite avec une forge plus récente, elle va dans le dossier de cette
  version-là. `alpha-test/` ne reçoit plus de police de projet : il reçoit les polices de démonstration des bases et
  des options de la forge (une par nouvelle base ou option, la base telle qu'elle est livrée), avec le journal de leur
  chantier dans `alpha-test/chantiers/<sujet>.md`.
- **Les fichiers gardent leur nom** : `<Famille>[axes].ttf` et `.woff2`, tels que `build.py` les produit.
- `mk_atelier.py` montre les polices du dossier écrit dans sa constante `DOSSIER` : change-la quand une version
  devient la référence. Le workflow de release joint l'archive de tout ce dossier (`polices/`) à chaque version publiée.
