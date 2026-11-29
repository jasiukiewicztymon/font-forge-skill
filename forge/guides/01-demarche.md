# La démarche : d'un brief à une police livrable

Une police se fait dans cet ordre. Chaque étape a une sortie ; on ne passe à la suivante que quand elle existe.

| # | Étape | Sortie | Guide |
|---|---|---|---|
| 1 | Lire le brief | 5 lignes : projet, public, usage (`"usage"` : texte ou titrage), ton, contraintes | 02 |
| 2 | Choisir l'OUTIL, donc la base | `python3 nouveau.py <base> "Nom"` | 03 |
| 3 | Décider les signatures | 3 à 5 phrases dans `"brief"` : ce qui fait que ce n'est PAS la base (au moins 12 lettres redessinées) | 03 |
| 4 | Régler le style | le `.json` : proportions, graisses, rondeur, approche | 03, 07 |
| 5 | Dessiner les signatures | la copie des recettes (`<nom>_recettes.py`) | 04, 05 |
| 6 | Contrôler, regarder, corriger | `python3 faire.py <nom>.json` jusqu'à LIVRABLE, puis les deux épreuves regardées en entier | 06 |
| 7 | Livrer | les fichiers + un compte rendu honnête | 08 |

## Les trois principes qui tiennent tout le reste

1. **On dessine avec un outil, pas avec des contours.** Une lettre est une liste de traits ; un trait est un squelette
   épaissi par une plume. Changer de style, c'est changer d'outil ou la façon de le tenir — jamais retoucher des points.
2. **Le code est la source de vérité.** Toute cote est une fonction linéaire de l'épaisseur du trait : c'est ce qui rend
   chaque graisse intermédiaire exacte. Une police variable sort de la même recette évaluée à plusieurs épaisseurs.
3. **Rien n'est fini tant que ce n'est pas contrôlé ET regardé.** Les contrôles attrapent ce qui se mesure (un bout qui
   dépasse, un trou qui se bouche, deux lettres qui se touchent). L'épreuve montre le reste (une lettre qui cloche, un
   rythme inégal). Les deux sont obligatoires.

## La boucle de travail (étapes 5 et 6)

```
python3 aide.py recette <nom>.json a          # lire avant de modifier
... modifier <nom>_recettes.py ...
python3 peek.py <nom>.json out_<nom>/a.png "a n o"   # voir tout de suite (aux 5 graisses), sans construire
python3 faire.py <nom>.json                   # style + contrôles + identité + construction + épreuves + page
```

Modifie UNE chose à la fois, puis regarde. Dix changements d'un coup suivis de vingt alertes ne se débrouillent pas.
`peek.py` prend 2 secondes : sers-t'en après chaque retouche, aux graisses extrêmes surtout (c'est là que ça casse).

## Si tu travailles sans personne pour répondre

Prends la lecture la plus raisonnable du brief, écris-la en tête du compte rendu (« j'ai compris que… »), choisis toi-même
la piste que tu aurais recommandée, et continue. Ne t'arrête que devant une décision qui ne se rattrape pas.
