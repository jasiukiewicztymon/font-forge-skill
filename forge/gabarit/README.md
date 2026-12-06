# Gabarit — une police construite par primitives géométriques

Démarche (demande de Tymon) : 1) poser chaque lettre **uniquement avec des primitives** — rectangles, carrés,
triangles, cercles et ellipses, barres (rectangles tournés) ; 2) **retracer par-dessus** ses propres contours en
s'appuyant sur les traits de construction de ces formes ; 3) **jouer sur l'épaisseur**. Tout est vectoriel.

Ce moteur est indépendant de la forge à squelettes (il ne touche à aucune base).

| Fichier | Rôle |
|---|---|
| `geo.py` | primitives (rect, ellipse, polygone, barre) et opérations booléennes (Skia pathops) |
| `recettes.py` | l'alphabet : une recette par glyphe, appelée deux fois (passe 1 formes, passe 2 tracés) |
| `dessin.py` | graisse → épaisseur T, approche, contours normalisés |
| `construire.py` | les 9 graisses en `.ttf`, `.otf`, `.woff2` (dans `out_gabarit/`) |
| `epreuve.py` | l'épreuve en couches (HTML, tout en SVG) |

```bash
cd forge/gabarit
python3 construire.py          # 9 graisses, Thin 100 → Black 900
python3 epreuve.py             # out_gabarit/epreuve-couches.html
```

## Les trois couches
- **Formes (passe 1)** : primitives pures, épaisseur unique T partout, cercles exacts (κ = 0,5523), aucun
  dépassement. Chaque primitive est enregistrée comme trait de construction.
- **Tracés (passe 2)**, sur ces traits : dépassement des rondes (≈ 6 + 0,07·T) et des pointes (8 + 0,22·T),
  horizontales plus fines que les verticales (H = 0,93 → 0,83·T), diagonales à 0,96·T, courbes plus tendues
  (κ = 0,578), barres médianes remontées (E, H, e), barres basses allongées (E, Z, z, 2), points carrés plus gros
  que le fût, et **coins triangulaires** (pièges à encre) dans les angles rentrants fût/courbe et au creux des V.
- **Graisse** : la seule variable est T (20 → 166 sur 1000). Les largeurs s'élargissent avec T, les coins
  triangulaires grandissent avec T (invisibles en Thin, nets en Black).

## Limites (v0.1)
Pas de police variable : entre Thin et Black la topologie de certains contours change (coins triangulaires qui
mangent un segment, formes qui se soudent), les masters ne sont pas compatibles. Pas de crénage. Jeu de caractères :
a–z, A–Z, 0–9, ponctuation de base, tirets, guillemets, accents français courants (pas œ, æ, ÿ, & @ % #).
