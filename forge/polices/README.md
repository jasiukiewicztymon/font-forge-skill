# Les polices de la forge

```
polices/
├── alpha-test/                    les essais faits pendant le développement (plusieurs modèles)
│   ├── Arpent[slnt,wght].ttf
│   ├── Arpent[slnt,wght].woff2
│   └── …
└── <version>/                     à partir de la prochaine version publiée (le tag Git, ex. v0.2-alpha)
    └── <modèle>/                  l'identifiant du modèle qui a construit ces polices
        └── <Famille>[axes].ttf / .woff2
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

## Les versions suivantes

- **Par version, puis par modèle** : `polices/<version>/<modèle>/`. La version est celle du tag Git de la publication ;
  le dossier du modèle porte l'identifiant du modèle qui a lancé la construction, en minuscules et avec des tirets.
  Une police dessinée sans modèle prend le nom de son auteur.
- **Une version publiée ne se réécrit pas** : une police reconstruite après une publication va dans le dossier de la
  version en préparation. `alpha-test/` ne reçoit plus rien.
- **Les fichiers gardent leur nom** : `<Famille>[axes].ttf` et `.woff2`, tels que `build.py` les produit.
- `mk_atelier.py` montre les polices du dossier écrit dans sa constante `DOSSIER` : change-la quand une version
  devient la référence. Le workflow de release joint l'archive de `polices/<version>/` quand ce dossier existe.
