# Le site du projet

`docs/` est le site de font-forge-skill : une page statique (`index.html`, `site.css`, `site.js`, `lettre.js`),
composée en Calque, la police du projet. La section « Une lettre » dessine le mot « trait » dans la page, à partir des
squelettes de Calque (`lettre.js`). Aucune construction : GitHub Pages la sert telle quelle.

## Le publier sur GitHub Pages (gratuit)

1. Sur GitHub, ouvre le dépôt, puis **Settings → Pages**.
2. Sous **Build and deployment**, choisis **Source : Deploy from a branch**.
3. Choisis la branche (`main`) et le dossier **`/docs`**, puis **Save**.
4. Après une minute, le site est en ligne à l'adresse `https://<compte>.github.io/font-forge-skill/`, ici
   https://jasiukiewicztymon.github.io/font-forge-skill/.

Le fichier `.nojekyll` dit à GitHub Pages de servir les fichiers tels quels, sans les passer par Jekyll.

Les liens de la page vers les fichiers du dépôt (journaux, skills) pointent vers la branche `main` : ils marchent une
fois le travail fusionné dans `main`.

## Le mettre à jour

Quand une police change dans `forge/polices/` :

```bash
python3 docs/mettre_a_jour.py
```

Le script recopie les polices woff2 (`docs/polices/`), écrit leurs `@font-face` (`docs/polices/polices.css`),
convertit les images listées en WebP (`docs/images/`, aucune pour l'instant) et écrit `docs/lettre.js` : les traits du
mot de la section « Une lettre » (`MOT`), tirés des recettes de Calque à chacune de ses graisses et placés comme dans
la police (il lui faut les dépendances de la forge, `forge/requirements.txt`). Pour ajouter une police ou une image au
site, ajoute-la aux listes `POLICES` ou `IMAGES` du script, puis à `index.html`.

## Le regarder en local

```bash
cd docs && python3 -m http.server 8000
```

Puis ouvre http://localhost:8000. Ouvert directement comme fichier, le navigateur peut refuser de charger les polices.
