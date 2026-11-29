# Livrer

## Ce qu'on livre

Après `python3 faire.py <nom>.json` terminé par LIVRABLE, et les épreuves regardées en entier :

| Fichier | Où |
|---|---|
| la police variable | `out_<nom>/<Famille>[wght].ttf` et `.woff2` |
| les épreuves | `out_<nom>/epreuve.png` (grand corps) et `out_<nom>/epreuve-petit.png` (texte en petit corps) |
| la page d'essai | `out_<nom>/page.html` : la police seule, autonome (à publier comme page si l'environnement le permet et si on te le demande). `faire.py <nom>.json --comparer` y ajoute les polices de la forge |
| le style et ses recettes | `<nom>.json`, `<nom>_recettes.py` (pour pouvoir la reprendre) |

## Le compte rendu (court, honnête)

```
Police : <Famille> — <base> — graisses <min>-<max>
Lecture du brief : <2 lignes : ce que j'ai compris, les choix faits sans demander>
Signatures : <3 à 5 lignes, une par signature, avec les lettres concernées>
Contrôles : <LIVRABLE, ou la liste des alertes qui restent et pourquoi> ; identité : <N lettres redessinées ; ce qui est resté celui de la base>
Usage : <comment l'employer : graisses utiles ; s'il y a une pente, la ligne CSS qui l'active>
Regardé à l'œil : <ce qui a été vérifié sur l'épreuve ; ce qui me paraît encore faible>
Limites : <ce que la police n'a pas : signes manquants, pas d'italique, etc.>
```

Règles du compte rendu :
- Ne dis « terminé » que si `faire.py` a dit LIVRABLE **et** que tu as regardé l'épreuve. Sinon dis ce qui reste.
- Nomme tes doutes : la personne qui reçoit la police regardera d'abord là.
- Pas de nom de marque, pas de « inspiré du logo de… » dans le nom ni dans la description de la police.
- Ne modifie jamais les polices ni les bases de la forge pour faire passer la tienne.
