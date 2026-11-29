# Les polices de la forge

Les polices construites par la forge sont rangées par **version publiée**, puis par **modèle** qui les a construites :

```
polices/
└── v0.1-alpha/                    la version (le tag Git de la publication)
    └── claude-fable-5-2/          le modèle qui a construit ces polices
        ├── Arpent[slnt,wght].ttf
        ├── Arpent[slnt,wght].woff2
        └── …
```

## Règles

- **Une version publiée ne se réécrit pas.** Une police reconstruite après une publication va dans le dossier de la
  version en préparation (par exemple `v0.2-alpha/`), jamais dans celui d'une version déjà taguée.
- **Le dossier du modèle porte l'identifiant du modèle** qui a lancé la construction, en minuscules et avec des tirets
  (`claude-fable-5-2`). Une police dessinée sans modèle prend le nom de son auteur.
- **Les fichiers gardent leur nom** : `<Famille>[axes].ttf` et `.woff2`, tels que `build.py` les produit.
- `mk_atelier.py` montre les polices du dossier écrit dans sa constante `DOSSIER` : change-la quand une nouvelle
  version devient la référence.

## v0.1-alpha

Toutes construites par `claude-fable-5-2` (les commits qui les ont produites portent tous cette co-signature).

| Police | Style | Base | Axes | Glyphes |
|---|---|---|---|---|
| Arpent | `arpent.json` | sans (plume ronde, trait constant) | wght 100–700, slnt −12–0 | 150 |
| Faste | `faste.json` | serif (plume à contraste) | wght 300–800 | 150 |
| Sillage Texte | `sillage-texte.json` | course (ronds carrés) | wght 300–700 | 150 |
| Sillage Titre | `sillage-titre.json` | course-titre (ronds carrés, pente) | wght 400–800, slnt −12–0 | 150 |
| Encre | `encre.json` | pinceau | wght 300–700 | 157 (ligatures et variante contextuelle) |
| Roseau | `roseau.json` | calame (bec plat) | wght 300–700 | 150 |

Les six ont le même jeu de 145 caractères (latin de base et français, signes & @ % # ×).
