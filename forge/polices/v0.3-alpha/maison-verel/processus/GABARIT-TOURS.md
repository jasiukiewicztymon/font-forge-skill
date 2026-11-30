# Le même déroulé pour les trois modèles

Chaque modèle mène ses trois tours (skill generate-font, § 2 et § 5) et les rend dans la même forme, pour que les
trois cadrages se comparent. La personne ne parle aux modèles que par la session qui orchestre : un tour à la fois,
ses réponses citées telles quelles.

## Tour 1 — Écouter : `TOUR-1.md`

1. **Ce que la demande dit, et ce qu'elle ne dit pas** (5 lignes au plus).
2. **5 ou 6 questions ouvertes**, réécrites pour le projet, qui couvrent : le projet raconté (histoire, objet,
   matière, ce qui le distingue) ; l'usage concret (où, à quelle taille, à côté de quoi) ; la sensation (trois mots
   à faire sentir, trois à éviter) ; les références même hors typographie, aimées et détestées ; le geste (avec quoi
   ces lettres auraient été faites) ; la lettre qui compte. Des exemples peuvent aider à répondre ; chaque question
   finit par « ou dis-le avec tes mots ». Aucune case à cocher pour une catégorie de style.
3. Pas d'image à ce tour, sauf si une question en a vraiment besoin.

## Tour 2 — Traduire et préciser : `TOUR-2.md`

1. **Ce que j'ai compris** : les mots de la personne, cités, et leur traduction en dessin (5 à 8 lignes).
2. **Les directions** : 2 ou 3 esquisses du nuancier composées sur mesure à partir de ses mots (pas les presets d'un
   univers), avec pour chacune ce qui se dessinera ensuite ; si une seule direction s'impose : la version prudente
   et la version poussée de l'idée forte.
3. **4 questions précises**, une par décision qui différencie la police (l'idée forte et jusqu'où la pousser ; la
   lettre du nom ; la fin des traits ; les capitales ou les formes à variantes), chacune avec une image, des
   exemples de réponses et « ou décris ce que tu vois ».
4. **La fiche DA en brouillon** (gabarit `skills/generate-font/fiche-da.md`).

## Tour 3 — Valider : `TOUR-3.md`

La fiche DA complète, son résumé en 8 lignes, l'esquisse retenue, et « je pars là-dessus ? ».

Chaque tour se pose aussi dans une page (`forge/questionnaire.py`, une image par question ou par réponse), pour que
la personne réponde en cliquant et avec ses mots plutôt qu'en recopiant des codes.

## Le journal de bord : `LOG.md`, du premier fichier lu à la police livrée

Une entrée par étape, dans l'ordre, avec l'heure (`date +%H:%M`) : ce qui a été lu, décidé et pourquoi ; la commande
lancée et son résultat (la dernière ligne de check.py ou faire.py) ; l'image produite (chemin) ; ce qui a été regardé
et ce qu'on y a vu ; chaque retour en arrière. Les images utiles restent dans `forge/out_<nom>/` ou `forge/out_cadrage/`.
