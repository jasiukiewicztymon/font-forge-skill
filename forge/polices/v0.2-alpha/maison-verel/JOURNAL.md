# Maison Vérel — journal de création

Une police pour une parfumerie de luxe parisienne, créée trois fois — par `claude-haiku-5-5`, `claude-sonnet-5-5`
et `claude-opus-5-5` — avec la forge et les skills de la v0.2-alpha, la personne dans la boucle. Tout le matériel est
dans `processus/`, étape par étape ; les polices seront dans `<modèle>/`.

| Étape | Où | État |
|---|---|---|
| Essai 1 : premier cadrage à cases, le retour de la personne, la méthode changée | `processus/essai-1/` | abandonné |
| 00. La demande, le dispositif | `processus/00-demande.md` | fait |
| 01. Tour 1 — écouter : chaque modèle | `processus/01-tour-1/<modèle>/` | fait (questions, réponses, journaux) |
| 02. Tour 2 — traduire et préciser : chaque modèle | `processus/02-tour-2/<modèle>/` | en cours |
| 03. Tour 3 — valider : chaque modèle | `processus/03-tour-3/<modèle>/` | à venir |
| 04. Dessin, contrôles, épreuves : chaque modèle | `processus/04-dessin/<modèle>/LOG.md` | à venir |
| 05. Les polices, la comparaison | `<modèle>/`, `comparaison.png` | à venir |

Les trois modèles suivent le même déroulé et rendent leurs tours dans la même forme (`processus/GABARIT-TOURS.md`).

## Au fil du processus

- **Essai 1.** Demande : « Maison Vérel — parfumerie de luxe parisienne, logo, packaging, titres de campagne en très
  grand », questions relayées. Les trois modèles proposent un tour de 4 questions à 2–4 réponses et des esquisses ;
  Haiku et Sonnet reprennent l'univers « luxe » du nuancier tel quel, Opus compose trois directions sur mesure. La
  personne refuse la méthode : des cases la brident, et les réponses ne changeraient que des détails. Le skill
  generate-font change (v0.2-alpha) : écouter d'abord, puis des questions précises sur ce qui différencie la police.
- **On recommence**, avec la seule phrase « Maison Vérel — parfumerie de luxe parisienne », trois agents neufs, le
  même déroulé pour les trois.
- **Tour 1.** Les trois modèles choisissent l'entrée C (brainstorming guidé : la demande tient en une phrase) et
  posent six questions ouvertes sur les mêmes thèmes — la maison racontée, l'usage et la taille, la sensation, les
  références aimées et détestées, le geste, la lettre qui compte — sans case à cocher. Durées : Haiku 30 s, Sonnet
  33 s, Opus 2 min 29 s. Opus est le seul à nommer l'ambiguïté qui décide de la base (« quel luxe ? » : contraste de
  mode, gravure, linéale fine, plume, Art déco) et à prévenir que la dorure ou le relief viendront après la forme ;
  son journal note, pour chaque question, deux réponses probables et ce que chacune changerait au dessin.
- **Réponses au tour 1.** La personne répond à chaque modèle séparément (`01-tour-1/<modèle>/REPONSES.md`, cité tel
  quel), avec la même maison mais un niveau de détail croissant : à Haiku l'essentiel (1927, flacon de cristal taillé,
  burin, le V à pointe aiguë) ; à Sonnet les matières, le texte courant en 9–10 pt et le Palais-Royal ; à Opus
  l'histoire (Hélène Vérel, Grasse, petites séries), la gravure à 3–4 mm, ce qu'elle garde et refuse de chaque
  référence, et une lettre décrite pour chacune de MAISON VÉREL. Constantes : précis, lumineux, retenu ; jamais
  clinquant, froid ni rétro ; le burin sur cristal comme geste.
