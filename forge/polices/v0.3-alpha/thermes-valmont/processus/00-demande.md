# 00 — La demande

30 novembre 2026. La personne donne un cahier des charges complet, cité ici mot pour mot.

---

**Cahier des charges — Thermes de Valmont**

**Le lieu**
Les Thermes de Valmont sont des bains thermaux construits en 1908 dans un village de montagne du Valais, puis rénovés
en 2026 par un architecte contemporain. Le lieu mêle la pierre d'origine (granit gris, voûtes) et des ajouts en béton
lisse, en bois de mélèze et en laiton. L'eau sort de la roche à 34 °C. Le lieu est calme, minéral et sans luxe
tape-à-l'œil.

**Ce que je veux**
Une police unique pour toute l'identité : logo, signalétique, menus du restaurant, site web et brochure. Elle doit
avoir l'air d'avoir été taillée dans la pierre, sans faire « monument historique ».

**L'usage**
- Signalétique gravée dans la pierre et le laiton : capitales, 4 à 30 cm, lue de loin et parfois dans la vapeur.
- Logo : VALMONT en capitales espacées.
- Brochure et menus : texte courant en 10–11 pt, minuscules.
- Site web et réservation : 14–18 px, à l'écran.
- Pictogrammes et numéros : numéros de cabines, températures (`34 °C`), horaires (`07:00–22:00`).

**Graisses**
Trois graisses : Light (titres en grand), Regular (texte) et Medium (signalétique). Une police variable serait idéale.

**Jeu de caractères**
Capitales et minuscules, accents français et allemands (`é è ê à ç ä ö ü ß`), chiffres alignés et elzéviriens,
`° % & € CHF – — « » ' :` et les flèches `← → ↑ ↓` pour la signalétique.

**La sensation**
À faire sentir : minéral, apaisé, lisible.
À éviter : froid, ancien, spa générique (les polices fines arrondies « bien-être »).

**Les références**
Ce que j'aime : les inscriptions romaines taillées, les capitales gravées des fontaines de village et l'architecture
de Peter Zumthor.
Ce que je ne veux pas : la police trop « Optima de pharmacie », les capitales romaines trop solennelles, les
sans-serif géométriques.

**Le geste**
Le ciseau de tailleur de pierre. Le trait est plus fin au milieu du fût et s'évase légèrement aux extrémités, comme une
entaille. Les terminaisons sont coupées net, légèrement concaves. Pas d'empattements ajoutés : c'est le trait lui-même
qui s'ouvre.

**Les lettres signatures**
- Le `V` et le `A` : des pointes coupées à plat, jamais aiguës, pour éviter l'effet « flèche ».
- Le `M` : des jambages légèrement écartés, comme sur les inscriptions romaines.
- Le `a` et le `e` : ouverts et généreux, pour la lisibilité en petit.
- Le `g` : à un étage, simple.
- Le `°` : bien dessiné, parce que la température est partout dans la signalétique.

**Critères de réussite**
1. VALMONT gravé en capitales doit fonctionner sans retouche.
2. Le texte courant en 10 pt doit se lire aussi bien qu'une sans-serif humaniste classique.
3. On doit voir l'évasement des fûts en grand, mais il doit disparaître visuellement en petit.
4. `34 °C · Bassin extérieur → 07:00–22:00` doit composer proprement sur une ligne.

**Mots-tests**
`VALMONT`, `Thermes`, `Bassin extérieur`, `Hammam`, `Rückzugsraum`, `Mélèze`, `minimum`, `34 °C`, `Cabine 12`

---

**Le dispositif.** « Donne ça à faire à chacun des 3 modèles. » Trois agents neufs (`claude-haiku-5-5`,
`claude-sonnet-5-5`, `claude-opus-5-5`), chacun dans sa propre copie du dépôt à jour (v0.3-alpha : skills
generate-font, font-forge, font-forge-drawing-rules avec la règle 42, font-forge-qa ; forge avec `nuancier.py`,
`questionnaire.py`, `coherence.py`), sans les polices de Maison Vérel. Même cahier des charges, mot pour mot ; même
déroulé et même format pour les trois (`GABARIT-TOURS.md`) ; chaque tour relayé à la personne par la session qui
orchestre ; un journal de bord par modèle (`LOG.md`).

La demande est détaillée : c'est l'entrée A du skill generate-font (§ 3) — vérifier, chercher les tensions, poser
seulement les questions qui manquent et changent le dessin, écrire la charte, puis « je pars là-dessus ? ».
