---
name: font-forge
description: Créer ou retoucher une police d'écriture (font, typeface, police de caractères, police variable) par le code, comme un dessinateur de caractères, avec la boîte à outils « forge ». Utilise ce skill dès qu'on demande de créer, dessiner, décliner ou corriger une police ou un alphabet pour un projet, une marque, une app ou un titre, même si la demande dit seulement « fais-moi une typo », « il me faut des lettres pour mon logo », « une police dans l'esprit de X » ou « rends cette police plus grasse ». C'est le point d'entrée : il récupère la forge, donne la démarche en 7 étapes et aiguille vers les guides et vers font-forge-drawing-rules et font-forge-qa. Ne sert pas à choisir une police existante pour une interface, ni à générer une image de lettrage.
---

# Font Forge — créer une police d'écriture par le code

La forge est une boîte à outils Python qui dessine une police variable comme le ferait un dessinateur de caractères :
une lettre est une liste de **traits**, un trait est un **squelette** épaissi par un **outil** (plume ronde, plume à
contraste, pinceau, calame), et la graisse de la famille n'est que la largeur de cet outil. Aucun générateur d'images.
Elle sort une police variable (`.ttf`, `.woff2`), une épreuve et une page d'essai.

Ce skill marche avec n'importe quel modèle parce que le travail est découpé en étapes vérifiables : on ne part jamais
d'une page blanche (six bases complètes qui passent tous les contrôles), une seule commande dit si la police est
livrable, et chaque alerte nomme la lettre, la graisse et le défaut.

## 0. Récupérer la forge (une fois par session)

Cherche-la d'abord, ne la télécharge que si elle manque :

```bash
ls forge/faire.py font-forge-skill/forge/faire.py 2>/dev/null          # déjà là ?
git clone --depth 1 https://github.com/jasiukiewicztymon/font-forge-skill   # sinon
cd font-forge-skill/forge
pip install -r requirements.txt        # ajoute --break-system-packages si pip le réclame
python3 check.py sans.json | tail -1   # doit afficher : OK — aucune alerte.
python3 aide.py                        # les guides et les commandes
```

- Clone refusé (dépôt privé) : si la session a un outil pour attacher un dépôt GitHub, attache
  `jasiukiewicztymon/font-forge-skill` puis clone. Sinon demande à la personne de joindre `forge.zip`, et décompresse-le.
- Travaille toujours DANS le dossier `forge/` : ses modules s'importent entre eux.
- Pour une nouvelle police, tu ne modifies que deux fichiers : `<nom>.json` et `<nom>_recettes.py`. Les autres fichiers
  sont le moteur et les bases ; les modifier pour faire passer ta police casserait les six polices existantes.

## 1. La démarche

| # | Étape | Ce que tu fais | Sortie |
|---|---|---|---|
| 1 | Lire le brief | usage (texte, titres, les deux), ton, contraintes | 5 lignes |
| 2 | Choisir l'outil | `python3 nouveau.py` puis `python3 nouveau.py <base> "Nom"` | `<nom>.json` + `<nom>_recettes.py` |
| 3 | Décider les signatures | 3 à 5 règles de dessin qui font que la police n'est PAS la base ; les écrire dans `"brief"` | le brief rempli |
| 4 | Régler le style | `python3 aide.py reglages <nom>.json` puis modifier le `.json` | proportions, graisses, caractère |
| 5 | Dessiner les signatures | `python3 aide.py recette <nom>.json <glyphe>` puis modifier `<nom>_recettes.py` | les lettres changées |
| 6 | Contrôler et regarder | `python3 faire.py <nom>.json` jusqu'à LIVRABLE, puis ouvrir `out_<nom>/epreuve.png` | police + épreuve + page |
| 7 | Livrer | fichiers + compte rendu honnête | voir § 5 |

Les bases (étape 2) se choisissent par l'OUTIL que le brief appelle :

| Brief | Base |
|---|---|
| neutre, géométrique, interface, texte court | `sans` |
| élégance, luxe, édition, fort contraste, empattements | `serif` |
| technique, sport, industrie ; texte lisible | `course` |
| titrage large, dynamique, penché | `course-titre` |
| chaleur, geste, artisanat, culture | `pinceau` |
| calligraphie, plume plate, identité forte | `calame` |

La boucle des étapes 5 et 6 : **une modification, un regard.**

```bash
python3 aide.py recette <nom>.json a            # lire la recette avant d'y toucher
python3 peek.py <nom>.json /tmp/a.png "a n o"   # 2 secondes : la lettre aux cinq graisses, sans construire
python3 faire.py <nom>.json                     # contrôle + identité + construction + épreuve + page d'essai
```

`faire.py` finit par LIVRABLE ou PAS ENCORE LIVRABLE avec les raisons. Le contrôle IDENTITÉ refuse une police qui
serait la base renommée : ce sont les signatures, dessinées dans les recettes, qui font la police.

## 2. Où trouver quoi

| Besoin | Lire |
|---|---|
| la démarche en détail, travailler sans personne pour répondre | `guides/01-demarche.md` |
| brief, nom, police de référence (« comme X, mais… »), écriture ou culture citée | `guides/02-brief-et-reference.md` |
| choisir la base, décider les signatures, régler le `.json` | `guides/03-reglages-et-signatures.md` |
| lire et modifier une recette (vocabulaire, règles, exemples) | `guides/04-modifier-une-recette.md` |
| ce qui est bien ou mal dessiné, cohérence, goût | skill **font-forge-drawing-rules** (ou `guides/05-regles-de-dessin.md`) |
| une alerte, un défaut signalé, la revue avant livraison | skill **font-forge-qa** (ou `guides/06-controles.md`) |
| graisses, graisse maximale, pente, approche, crénage | `guides/07-graisses-et-approche.md` |
| quoi livrer, le compte rendu | `guides/08-livrer.md` |
| transformer un retour en règle et en contrôle | `guides/09-retour-regle-controle.md` |
| l'histoire de chaque décision du moteur | `README.md` de la forge |

Lis le guide de l'étape où tu es, pas tous les guides d'avance.

## 3. Garde-fous

- **Propriété intellectuelle.** Aucun contour copié d'une police existante. Une police de référence prête sa charpente
  (comment ses lettres sont bâties), jamais ses contours, et son fichier doit être libre (OFL). Un logo n'est pas un
  alphabet : on n'en reprend ni les lettres ni le nom. Le nom de la police est un mot à toi.
- **Pas de cliché.** Pour une écriture ou une culture citée, on reprend l'outil et la logique du trait, jamais la
  silhouette des lettres d'origine.
- **Choix ouverts.** Si plusieurs directions sont défendables et que la personne est là, montre 2 à 4 pistes sur
  quelques lettres avant de dessiner l'alphabet, et attends son choix (skill `design-options-first` s'il existe).
- **Les six polices de la forge sont aussi les bases** (Arpent, Faste, Sillage, Encre, Roseau). Les retoucher change la
  base : seulement sur demande explicite de leur auteur, et en relançant `check.py` sur tous les styles.

## 4. Sans personne pour répondre, ou avec un petit modèle

- Prends la lecture la plus raisonnable du brief, écris-la en tête du compte rendu, et avance. Choisis toi-même la
  piste que tu aurais recommandée.
- Suis les étapes dans l'ordre. Ne saute jamais `faire.py`. Une modification à la fois.
- Commence par les signatures les plus simples à réaliser (réglages, point et ponctuation, terminaisons) ; garde les
  changements de structure d'une lettre pour la fin.
- Trois essais sans progrès sur la même alerte : reviens à la recette de la base pour cette lettre et applique la
  signature autrement. Une alerte qui reste se déclare, elle ne se cache pas.

## 5. Livrer

Après LIVRABLE et l'épreuve regardée en entier : `out_<nom>/<Famille>[wght].ttf`, `.woff2`, `epreuve.png`, `page.html`
(une page autonome, à publier si l'environnement le permet), plus `<nom>.json` et `<nom>_recettes.py`.

```
Police : <Famille> — base <base> — graisses <min>-<max>
Lecture du brief : ce que j'ai compris, les choix faits sans demander
Signatures : une ligne par signature, avec les lettres concernées
Contrôles : LIVRABLE, ou les alertes qui restent et pourquoi
Regardé à l'œil : ce qui a été vérifié sur l'épreuve ; ce qui me paraît encore faible
Limites : ce que la police n'a pas
```

Ne dis « terminé » que si `faire.py` a dit LIVRABLE et que l'épreuve a été regardée. Sinon, dis ce qui reste.
