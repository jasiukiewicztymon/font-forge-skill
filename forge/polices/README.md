# Les polices de la forge

```
polices/
├── alpha-test/                    les essais faits pendant le développement (plusieurs modèles)
│   ├── Arpent[slnt,wght].ttf
│   ├── Arpent[slnt,wght].woff2
│   └── …
└── <version>/                     la version de la forge qui les a construites (le tag Git, ex. v0.1-alpha)
    ├── comparaison.png            (si un même brief a été confié à plusieurs modèles)
    └── <modèle>/                  l'identifiant du modèle qui a construit ces polices
        ├── <Famille>[axes].ttf / .woff2
        ├── RAPPORT.md             le compte rendu du modèle, police par police
        └── sources/               <nom>.json et <nom>_recettes.py, pour les reconstruire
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

## Les versions suivantes

- **Par version, puis par modèle** : `polices/<version>/<modèle>/`. La version est celle de la forge qui a construit
  les polices (le tag Git) ; le dossier du modèle porte l'identifiant du modèle qui a lancé la construction, en minuscules et avec des tirets.
  Une police dessinée sans modèle prend le nom de son auteur.
- **Un projet confié à plusieurs modèles** se range par version, puis par projet, puis par modèle :
  `polices/<version>/<projet>/<modèle>/`, avec au niveau du projet un `JOURNAL.md` et un dossier `processus/` qui
  garde tout (questions, réponses, esquisses, journaux de dessin), pour pouvoir raconter le processus.
- **Une police rangée ne se réécrit pas** : reconstruite avec une forge plus récente, elle va dans le dossier de cette
  version-là. `alpha-test/` ne reçoit plus rien.
- **Les fichiers gardent leur nom** : `<Famille>[axes].ttf` et `.woff2`, tels que `build.py` les produit.
- `mk_atelier.py` montre les polices du dossier écrit dans sa constante `DOSSIER` : change-la quand une version
  devient la référence. Le workflow de release joint l'archive de tout ce dossier (`polices/`) à chaque version publiée.
