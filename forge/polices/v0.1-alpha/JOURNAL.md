# Journal — les 21 polices de v0.1-alpha

29 novembre 2026. Un même prompt de sept polices, confié tel quel à trois modèles avec la forge et les skills de la
version v0.1-alpha. Ce journal raconte comment elles ont été faites, ce qu'on y a vu, et ce que cela a changé.
Le détail police par police est dans le `RAPPORT.md` de chaque modèle.

## Le prompt

> Alors la première font est une font pour un festival de music rock années 80, inspirées des polices et des styles
> de ces années. Elle sera utilisé sur les affiches, dans le logo textuel en plus du pictogramme et pour les titre du
> site internet, donc doit être lisible en petit.
>
> La deuxième font est une font pour une course de Moto cross et Quad pour une font rémarquable à utiliser sur les
> posters. Trouve quelque chose de identitaire.
>
> La 3ème font est une font pour une entreprise informatique, qui fait du web. Je veux que ca soit une police moderne,
> mais pas trop simple et original trouve une source d'inspiration. Elle servira de logo textuel et sera utilisé comme
> police display sur le site pour les titres.
>
> La 4ème est une font pour un magasin qui vend de la nouriture bio, ca sera utilisé pour afficher les prix, les
> titres, les catalogues des produits sur le site, display (titre) et text dans les paragraphe donc ca doit rester
> très lisible.
>
> La 5ème est une font pour un hotel de luxe chic. Crée une fonte à empathement royal, mais adapté au web elle sera
> utilisé sur le site web. C'est un hotel à Londres donc inspire toi du style des polices londonnienne à l'époque.
>
> La 6 ème est pour un restaurant de sushi. Inspire toi de la culture Japonaise et de charactère japonais et du style
> d'écriture de la bas pour créer une police d'écriture.
>
> La 7 ème crée une police d'écriture qui te défini ce projet pour le site internet.

## Comment elles ont été faites

- **Trois agents, un par modèle** (`claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`), lancés en même temps,
  chacun dans sa propre copie du dépôt : deux modèles qui choisissent le même nom ne s'écrasent pas.
- **Le même prompt, mot pour mot.** S'y ajoutait seulement le cadre : lire `skills/font-forge/SKILL.md` de sa copie et
  le suivre (avec font-forge-drawing-rules et font-forge-qa), ne rien toucher hors de sa copie, aucun commit,
  personne pour répondre pendant le travail, un `RAPPORT.md` au format du skill à la fin. Le skill generate-font
  n'existait pas encore.
- **La démarche du skill font-forge, pour chaque police** : choisir une base par son outil (`nouveau.py`), décider
  3 à 5 signatures, régler le style, dessiner les signatures dans la copie des recettes, `faire.py` jusqu'à LIVRABLE
  (contrôles, identité : au moins 12 lettres redessinées et 40 % d'écart à la base), regarder les épreuves.
- **La vérification par la session qui orchestrait** : aucun fichier du moteur ni des bases modifié (comparaison
  fichier par fichier avec le dépôt) ; `check.py` relancé sur les 21 polices ; `faire.py` relancé là où l'agent
  n'avait pas fini sa propre vérification ; les épreuves regardées ; une planche commune, brief par brief
  (`comparaison.png`).

## Le déroulé

| Modèle | Passages | Durée | Polices LIVRABLE |
|---|---|---|---|
| `claude-haiku-5-5` | 3 | environ 25 + 15 + 28 min | 2/7, puis 4/7, puis 7/7 |
| `claude-sonnet-5-5` | 1 | environ 50 min | 7/7 |
| `claude-opus-5-5` | 1 | environ 85 min | 7/7 |

- **Haiku**, premier passage : Criniere et Ornière LIVRABLE ; pour les cinq autres, le style était réglé mais aucune
  lettre dessinée. Première relance (« termine les autres : une police n'est faite que si faire.py dit LIVRABLE ») :
  Cadrant et Terreau passent, toutes deux refaites sur la base `course`, celle qu'il savait déjà modifier. Seconde
  relance, avec une piste par police tirée de ses propres diagnostics et l'interdiction de se rabattre sur `course` :
  Brumell, Kaiten et Fondation passent.
- **Sonnet** : les sept d'un seul passage, une base adaptée à chaque brief, des signatures légères (chacune passe par
  une fonction commune). Sa relance finale de `faire.py` en lot a été coupée à 120 s : Larsen et Crampon revérifiés,
  les cinq autres sur leur dernière exécution complète.
- **Opus** : les sept d'un seul passage, chacune portée par une idée précise décidée avant de dessiner.

## Les polices

| Brief | Haiku | Sonnet | Opus |
|---|---|---|---|
| 1. Festival rock années 80 | Criniere · course-titre | Larsen · course-titre | Fulgure · calame — rondes brisées en ogive |
| 2. Motocross et quad | Ornière · course | Crampon · course-titre | Crampon · course-titre — pochoir des numéros de paddock |
| 3. Entreprise web | Cadrant · course | Routage · course — chanfreins à 45° | Cuivre · course — pistes d'un circuit imprimé |
| 4. Magasin bio | Terreau · course | Graine · sans | Semence · sans — bouts ronds, chiffres alignés |
| 5. Hôtel de luxe à Londres | Brumell · serif | Sceptre · serif | Hanovre · serif — la gravure londonienne du XVIIIᵉ |
| 6. Restaurant de sushi | Kaiten · calame | Sumi · pinceau | Estampe · pinceau — appuis et crochets du pinceau |
| 7. La police du projet | Fondation · sans | Lueur · calame | Enclume · sans — égyptienne, empattements en enclume |

## Ce qu'on y a vu

- **LIVRABLE ne dit pas si la police répond au brief.** Ornière, Cadrant et Terreau (Haiku) sont trois linéales
  cousines ; Terreau garde un dessin technique pour un magasin bio. Larsen et Crampon (Sonnet) se ressemblent, Sumi
  est presque Encre. Les polices qui marquent partent d'UNE idée forte, décidée avant de dessiner.
- **Un mot cache plusieurs directions.** « Londres, à l'époque » : la gravure du XVIIIᵉ, les affiches victoriennes ou
  le métro de 1916 ; « rock années 80 » : metal, new wave ou punk ; « japonais » : le pinceau, l'imprimerie, l'enseigne.
  Sans personne pour trancher, chaque modèle a choisi seul, souvent sans le dire.
- **Un petit modèle avance mieux avec une décision précise qu'avec un adjectif.** Haiku a fini quand on lui a donné
  une piste par police ; sans elle, il revenait à ce qu'il savait faire.

## Les retouches après le retour de l'auteur

Faites par des agents qui avaient tout le contexte, regardées en grand puis vérifiées par `faire.py`. Les versions
d'origine sont dans l'historique Git (commit `479e2ac`).

- **Crampon (Opus)**, « les trous doivent être plus larges et il doit y en avoir moins par lettre » : une seule
  ouverture par contre-forme (o O Q 0 6 9 : 2 ponts → 1 ; 8 : 4 → 1), un pont au plus par lettre (H A E F), L, u et %
  redeviennent pleins, ponts environ deux fois plus larges. Puis, « désaxer la coupure du centre » : l'ouverture
  passe en haut à droite, vers 1 h, à la même place pour toutes les rondes ; avec la pente, elle file dans le sens du
  mouvement.
- **Estampe (Opus)**, « une vaguelette moche en bas à droite qui ne devrait pas être un default » : la sortie balayée
  (harai) des jambes de A K k R X x devient une variante ; par défaut, ces jambes se posent à plat sur la ligne.

## Ce que cela a changé

- **Le skill generate-font** : cadrer la direction artistique avant de dessiner. Trois entrées (une description
  détaillée vérifiée, une fiche à compléter, un brainstorming guidé), une question par ambiguïté quand un projet admet
  plusieurs DA, l'outil et l'effet, les lettres-clés montrées, « aller loin » pour que les polices se ressemblent le
  moins possible, une fiche DA par police, et le même travail fait par écrit quand personne ne répond.
- **`nuancier.py`** : des esquisses de directions pour le projet, avec ses mots, et la planche des formes de chaque
  lettre (`nuancier.py variantes`).
- **Les règles de dessin 35** (un pochoir : un pont par contre-forme, large) **et 36** (un geste appuyé se dose : ce
  n'est pas une forme par défaut), dans le skill des règles, le guide 05 et le skill de contrôle.
- **Le skill font-forge** renvoie vers generate-font, et demande, sans personne pour répondre, une fiche DA par police
  et des polices qui diffèrent par la base ou par deux signatures.

## Reconstruire une police

Les sources de chaque police sont dans `<modèle>/sources/`. Depuis le dossier `forge/` :

```bash
cp polices/v0.1-alpha/claude-opus-5-5/sources/crampon.json polices/v0.1-alpha/claude-opus-5-5/sources/crampon_recettes.py .
python3 faire.py crampon.json
```

Deux polices s'appellent Crampon (Sonnet et Opus) : n'en copie qu'une à la fois. Vérifié le 29 novembre 2026 : copiées
dans une forge propre, les 21 sources passent `check.py` sans alerte, et `faire.py` les reconstruit toutes jusqu'à
LIVRABLE (contrôles, identité, construction, épreuves).
