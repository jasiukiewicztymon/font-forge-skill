# Cahier des charges — la police de la forge

Écrit le 30 novembre 2026 pour le projet lui-même (`font-forge-skill`), sans partir des polices déjà faites dans les
versions précédentes. À confier tel quel à un ou plusieurs modèles (skill generate-font, entrée A).

## Le projet

font-forge-skill est un atelier où des modèles d'IA dessinent des polices variables par le code. Une lettre y est une
liste de traits, un trait est un squelette épaissi par un outil, la graisse est la largeur de l'outil. Le projet publie
ses outils, ses règles de dessin (une quarantaine, chacune née d'un retour), et le journal complet de chaque police :
les questions posées, les réponses citées, les esquisses, les erreurs et leurs corrections. Un site raconte ce
processus. Le ton du projet est celui d'un atelier : on montre comment c'est fait, y compris ce qui a raté.

## Ce que je veux

Une police unique pour l'identité du projet : le logo, le site, la documentation, les spécimens et les planches. Elle
doit laisser voir comment elle est faite (un squelette et un outil) sans avoir l'air d'une démonstration technique ni
d'une police de code.

## L'usage

- Site : titres de 32 à 96 px, texte courant de 16 à 18 px, légendes d'images de 13 à 14 px.
- Noms de fichiers et commandes cités dans les phrases (`faire.py`, `check.py --limite`, `forge/polices/v0.3-alpha/`),
  dans la même police que le texte, sans chasse fixe : ils doivent se lire sans ambiguïté au milieu d'une phrase.
- Logo : le mot `forge`, en minuscules.
- Planches et spécimens : étiquettes en capitales espacées de 11 à 12 px, valeurs chiffrées (`wght 300–700`,
  `0,234 em`, `7/7 tests`, `0 alerte`).
- Citations des personnes dans les journaux (« je pars là-dessus ? ») : elles doivent se distinguer du texte sans
  changer de police.

## Graisses

Light 300 (grands titres), Regular 400 (texte), Medium 500 (étiquettes), Bold 700 (logo, mises en valeur), en une
police variable. Une pente (oblique) pour les citations, sur le même dessin.

## Jeu de caractères

Latin de base et français complet (`é è ê ë à â ç î ï ô û ù ü ÿ œ æ`, `« » ’ …`), tout l'ASCII imprimable
(`_ / \ | ( ) [ ] { } < > = + * # @ % & $ ~ ^ ` " '`), `− × ÷ ± ≈ ≠ ≤ ≥ ° · – —`, les flèches `← → ↑ ↓`, les coches
`✓ ✗`. Chiffres alignés et tabulaires par défaut (versions, mesures, colonnes de tests).

## La sensation

À faire sentir : précis, ouvert, artisanal, calme.
À éviter : la froideur d'une police technique, la « police de code », les clichés de l'IA (circuits, néon, pixels,
glitch), le faux fait-main (une irrégularité ajoutée pour faire humain).

## Les références

Ce que j'aime : l'écriture technique normalisée des plans d'architecte (lettres tracées au normographe, avec un stylo à
pointe ronde le long d'un gabarit), les carnets d'atelier annotés, les spécimens de fonderie qui montrent les étapes de
fabrication, les épures où les traits de construction restent visibles.
Ce que je ne veux pas : une police à chasse fixe, une géométrique à cercles parfaits, la linéale neutre de start-up,
une police qui « fait IA ».

## Le geste

La pointe ronde d'un stylo technique qui suit un squelette. Le trait a la même épaisseur partout ; ses bouts gardent la
forme de l'outil (un demi-cercle, parce que la pointe est ronde). Là où un trait en rejoint un autre, il s'y pose comme
un second passage de stylo, sans congé ajouté. Les ouvertures sont larges, la hauteur d'x généreuse.

## Les lettres signatures

- `l`, `I` et `1` ne se confondent jamais : un `l` à queue, un `I` à barres, un `1` à drapeau.
- `0` et `O` se distinguent : le zéro plus étroit, avec un point en son centre. *Amendé le 30 novembre, après la
  première livraison de Calque : « enlève le point du zéro ». Le zéro reste plus étroit que le `O`, sans point.*
- `rn` ne se lit jamais `m` ; `_` et `-` ne se confondent pas.
- Le `a` à deux étages et le `g` à un étage, ouverts.
- Les coches `✓ ✗` et les flèches, tracées avec le même outil que les lettres.
- Le `f` du logo : le crochet et la barre en un seul geste lisible à 24 px.

## La charte

Avant de dessiner, la police écrit sa charte : quelques décisions (la fin des traits, les jonctions, les angles
intérieurs, les rondes, le point, les signes), chacune appliquée à tous les caractères, lettres, chiffres,
ponctuation, signes mathématiques et flèches compris. Une forme qu'on voit sur le `+` se voit sur le point et sur la
virgule, ou nulle part. Ici, le bout rond de l'outil est aussi le point : un point est l'empreinte de la pointe.

## Critères de réussite

1. `forge` en logo, en Bold, fonctionne sans retouche à 24 px comme à 400 px.
2. La phrase « Lance `python3 faire.py ville1.json` dans `forge/polices/v0.3-alpha/` » se lit sans ambiguïté à 16 px :
   `l I 1`, `0 O`, `rn m`, `_ -` distincts.
3. Un paragraphe en 18 px se lit comme une bonne linéale humaniste, et la planche de cohérence montre la même fin de
   trait sur tous les caractères, signes compris.
4. `wght 300–700 · 7/7 tests · 0 alerte` compose proprement, avec des chiffres qui s'alignent en colonne.
5. L'oblique distingue une citation dans un paragraphe sans paraître une autre police.

## Mots-tests

`forge`, `font-forge-skill`, `Ce que le processus a appris`, `faire.py`, `coherence.py`, `v0.3-alpha`,
`wght 300–700`, `42 règles`, `Il1 0O rn m`, `LIVRABLE`, `✓ 7/7`, `« je pars là-dessus ? »`, `0,234 em`, `Œuvre · Île`
