# 01 — Premier cadrage (méthode abandonnée)

Chaque modèle a suivi le skill generate-font tel qu'il était alors : un seul tour de 3 ou 4 questions, chacune avec
2 à 4 réponses proposées et une recommandation, des esquisses du nuancier, une fiche DA provisoire. Puis il s'est
arrêté avant de dessiner. Durées : Haiku 1 min 38 s, Sonnet 1 min 23 s, Opus 9 min 34 s.

| Modèle | Directions montrées | Questions |
|---|---|---|
| Haiku | l'univers « luxe » de la forge tel quel : didone, garalde, linéale fine, calligraphie | usage, direction, formes de a R 1, idée forte |
| Sonnet | le même univers tel quel | allure de luxe, idée forte, casse du logo, formes des lettres |
| Opus | trois directions composées sur mesure : didone parisienne, linéale couture, Art déco 1925 ; garalde écartée (la forge en a déjà trois) | direction, petites mentions du packaging, idée forte (la goutte / le cristal taillé), formes des lettres |

Chaque dossier contient le `CADRAGE.md` du modèle et ses images (`images/`).

## Le retour de la personne

> En fait, là, comment tu brises les questions, comment tu donnes les questions, tu brides l'utilisateur de 2-3
> variantes, et puis tu le demandes pas, il faut que tu lui laisses exprimer, l'utilisateur pour trouver tes trucs, il
> faut que tu sois plus précis dans tes questions. Là, c'est trop générique, là, ça va rien changer presque, les
> polices elles seront différentes, c'est juste sur quelques petits détails.

Ce qu'il dit, en termes de méthode : des cases à cocher (« didone, garalde ou linéale ? ») mènent à la même base avec
quelques réglages ; la personne ne peut pas dire ce qu'elle a en tête ; les questions ne portent pas sur ce qui fait
une police singulière.

## Ce qui a changé dans le skill

generate-font, § 2 et § 5 (commit `6394c21`, publié dans la v0.2-alpha) : trois tours.

1. **Écouter** : des questions ouvertes, ancrées dans le projet (l'objet, l'usage concret, la sensation, les
   références aimées et détestées, le geste, la lettre qui compte), sans cases.
2. **Traduire et préciser** : reformuler en dessin, esquisser des directions tirées des mots de la personne, puis
   3 à 5 questions précises sur ce qui différencie la police (l'idée forte, la lettre du nom, la fin des traits, les
   capitales), chacune avec une image et « ou décris ce que tu vois ».
3. **Valider**, puis dessiner.

Le test d'une question : deux réponses probables doivent donner deux polices différentes ; sinon on ne la pose pas.
