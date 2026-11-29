# font-forge-skill

Dessiner une police d'écriture variable **par le code, comme un dessinateur de caractères** : une lettre est une liste
de traits, un trait est un squelette épaissi par un outil (plume ronde, plume à contraste, pinceau, calame), et la
graisse de la famille n'est que la largeur de cet outil. Aucun générateur d'images.

Ce dépôt contient deux choses :

| Dossier | Contenu |
|---|---|
| `forge/` | la boîte à outils Python : le moteur, six bases complètes qui passent tous les contrôles, les contrôles automatiques, les guides (`forge/guides/`), les six polices déjà faites (`forge/polices/`) |
| `skills/` | trois skills pour Claude : `font-forge` (point d'entrée et démarche), `font-forge-drawing-rules` (règles de dessin), `font-forge-qa` (contrôle et corrections) |

## Démarrer

```bash
git clone --depth 1 https://github.com/jasiukiewicztymon/font-forge-skill
cd font-forge-skill/forge
pip install -r requirements.txt
python3 aide.py                          # les guides et les commandes
python3 nouveau.py                       # les bases
python3 nouveau.py pinceau "Ma Police"   # démarrer une police
python3 faire.py ma-police.json          # contrôle + identité + construction + épreuve + page d'essai
```

Avec Claude : enregistre les trois skills (dans l'app, ou en copiant `skills/*` dans `.claude/skills/` pour Claude
Code), puis demande simplement « crée une police pour… ». Le skill `font-forge` clone ce dépôt et suit la démarche.
Les skills sont écrits pour marcher avec n'importe quel modèle : étapes vérifiables, une commande qui dit si la police
est livrable, des alertes qui nomment la lettre, la graisse et le défaut.

## Les polices

`forge/polices/` : Arpent, Faste, Sillage Texte, Sillage Titre, Encre, Roseau (polices variables, `.ttf` et `.woff2`).
`python3 forge/mk_atelier.py` fabrique une page pour les essayer toutes.

## Fichiers tiers

`forge/ref/` contient deux polices de référence sous licence SIL Open Font License 1.1, avec leur licence :
Titillium Web (`ref/titillium/`) et Liberation Sans (`ref/liberation/`). Elles servent de repère de structure ;
aucun de leurs contours n'est repris dans les polices de ce dépôt.
