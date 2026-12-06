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
| `lisse.py` | lissage, rejeu à chaque graisse, contrôle des graisses intermédiaires |
| `construire.py` | les 9 graisses statiques en `.ttf`, `.otf`, `.woff2` (dans `out_gabarit/`) |
| `variable.py` | choix des masters (écart ≤ 2 u) et police variable `Gabarit[wght]` |
| `epreuve.py` | l'épreuve en couches (HTML, tout en SVG) |

```bash
cd forge/gabarit
python3 lisse.py               # contrôle : chaque lettre rejouée de 25 en 25, « ok » ou « casse à … »
python3 variable.py            # police variable (masters choisis automatiquement)
python3 construire.py          # 9 graisses statiques, Thin 100 → Black 900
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

## Lissage et police variable (v0.2)
Retour de Tymon sur la v0.1 : jonctions entre formes pas lissées, encoches qui cassent les courbes, pas de police
variable. Ce qui a changé :
- Les encoches découpées par booléen sont supprimées. `lisse.py` traite chaque nœud du contour fusionné selon une
  règle explicite : **coin** (angle saillant, ou angle rentrant entre deux droites : voulu, gardé net),
  **raccord** (angle rentrant où une courbe touche un autre bord : courbe tangente aux deux bords),
  **piège** (creux très fermé entre deux obliques, v A W M k : encoche arrondie, tangente aux deux bords),
  **coude** (petit angle < 35° : adouci). Dans l'épreuve : ■ coin voulu, ● point lisse, vert = raccord/piège.
- **Soudure rejouée** (reprise de l'ancien moteur) : à 400, on reconnaît sur quel bord de quelle primitive passe
  chaque morceau du contour ; à chaque autre graisse, on recalcule les croisements de ces mêmes bords et on retrace
  les arcs avec le même nombre de courbes. Toutes les graisses ont les mêmes points : la police est variable.
- **Contrôle des graisses intermédiaires** : de 25 en 25, on compare le contour rejoué à la vraie fusion des formes ;
  un écart, ou un côté qui change de sens, = la lettre casse à cette graisse. Les 16 lettres qui cassaient ont été
  réparées dans leur recette (le coin d'une coupe doit rester dans la contre-forme à toute graisse, le pied d'un
  trait doit rester caché dans l'anneau, etc.).
- **Masters** : on part de 100 et 900 et on ajoute un master là où la police interpolée s'écarte de plus de 2 unités
  du dessin exact (16 masters).

## Limites
Q : écart minime (sous 0,6 % de surface) à 100, sans effet visible. Pas de crénage. Jeu de caractères :
a–z, A–Z, 0–9, ponctuation de base, tirets, guillemets, accents français courants (pas œ, æ, ÿ, & @ % #).
