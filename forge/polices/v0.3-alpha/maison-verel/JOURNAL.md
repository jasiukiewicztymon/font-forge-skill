# Maison Vérel — journal de création

Une police pour une parfumerie de luxe parisienne, créée trois fois — par `claude-haiku-5-5`, `claude-sonnet-5-5`
et `claude-opus-5-5` — la personne dans la boucle. Tout le matériel est dans `processus/`, étape par étape.

**Les polices.** Dans `claude-<modèle>/` : la version 2 (la dernière), ses sources et le compte rendu du modèle ; dans
`claude-<modèle>/version-1/` : la première version, telle qu'elle a été rendue.

**Les versions de la forge.** Les tours de questions (01 à 03) ont été menés avec les skills de la v0.2-alpha. Le
dessin, version 1 comme version 2, s'est fait avec la forge d'après : les règles 37 à 41 tirées des retours de ce
projet, le 1 à bec et le t droit de la base serif, `questionnaire.py`. Ces changements sont publiés dans la
v0.3-alpha : c'est pour cela que le projet est rangé ici. La règle 42 et `coherence.py` sont venus après la version 2,
de son dernier retour.

| Étape | Où | État |
|---|---|---|
| Essai 1 : premier cadrage à cases, le retour de la personne, la méthode changée | `processus/essai-1/` | abandonné |
| 00. La demande, le dispositif | `processus/00-demande.md` | fait |
| 01. Tour 1 — écouter : chaque modèle | `processus/01-tour-1/<modèle>/` | fait (questions, réponses, journaux) |
| 02. Tour 2 — traduire et préciser : chaque modèle | `processus/02-tour-2/<modèle>/` | fait (réponses citées) |
| 03. Tour 3 — valider : chaque modèle | `processus/03-tour-3/<modèle>/` | fait ; retour de la personne dans `retour/` |
| 04. Dessin, contrôles, épreuves : chaque modèle | `processus/04-dessin/<modèle>/LOG.md` | fait |
| 05. Les polices (version 1), la comparaison | `claude-<modèle>/version-1/`, `comparaison.png` | fait |
| 06. Version 2 : refaire proprement d'après les retours, sans nouvelles questions | `claude-<modèle>/`, `processus/05-version-2/`, `comparaison-v1-v2.png` | fait |
| 07. Le dernier retour : la cohérence | `processus/06-coherence/` | règle 42 ; polices non retouchées |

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
- **Tour 2.** Chacun reformule, esquisse et pose 4 questions précises (`02-tour-2/<modèle>/`).
  - *Haiku* (1 min 31 s) : trois esquisses sur la base serif (« burin », « verre », « gravure »), qui ne diffèrent que
    par des réglages et gardent les gouttes rondes ; quatre questions précises : jusqu'où le délié disparaît, la pointe
    du V (sur la ligne ou dessous), la fin des traits, les formes à variantes.
  - *Sonnet* (2 min 17 s) : déduit deux styles (texte et titre) ; esquisses « burin-texte », « burin-titre » et une
    linéale pour comparer ; questions : les trois niveaux de l'« entaille qui s'amincit », l'accent de l'É (sens,
    longueur, hauteur, extension aux autres accents), les empattements, les capitales et les formes pour les cartes.
  - *Opus* (13 min 41 s) : une seule direction (« didone adoucie gravée au burin ») et deux styles — Texte au délié
    gravable (≈ 0,12 mm à 3,5 mm de capitale), Titre au délié « cheveu » —, démontrés par une troisième esquisse à un
    seul style ; images dessinées sur les contours de l'esquisse : les facettes du cristal à quatre intensités,
    quatre sens du coup de burin de l'É et trois formes du point, la fin des traits, le R ; il demande la largeur du
    plus fin trait que le graveur tient.
- **Réponses au tour 2** (`02-tour-2/<modèle>/REPONSES.md`, citées telles quelles avec leur lecture). La personne
  répond en codes : la même série de formes de lettres pour les trois (a à deux étages, g simple, y à queue courbe,
  0 plein, 7 barré, t droit, R à queue, 4 ouvert, 1 à bec). À Haiku et à Sonnet : « A » (l'esquisse A de chacun),
  sans répondre au reste ; à Opus : le style Titre seul, pas de facettes, l'accent couché au plein en haut, le point
  rond, la goutte gardée en petit, un empattement en coin aux côtés arrondis.
- **Tour 3** (`03-tour-3/<modèle>/`). Les trois vérifient la lecture des codes de lettres sur leur propre planche.
  - *Haiku* (59 s) : « Burin », une police, base serif au contraste maximal ; tranche seul le V (pointe sous la ligne,
    délié qui disparaît) et la fin des traits (pleins coupés net, déliés qui s'effacent) ; garde le risque à 3 mm ouvert.
  - *Sonnet* (1 min 44 s) : « Arcade », deux styles (Texte, Titre) ; relève que son g n'était pas sur la planche montrée,
    et que « R à queue » contredit le tour 1 (« jambe droite qui se termine en délié ») ; choisit l'entaille de niveau
    b, l'accent en triangle pointe en bas à gauche, des empattements courts à angle vif, des capitales à l'ancienne.
  - *Opus* (8 min 41 s) : « Intaille » ; calcule ce que « B seul » coûte (délié de 0,03 mm gravé à 3,5 mm, un M qui se lit
    V en petit) et propose le même dessin en deux fichiers, Titre (B) et Texte (délié gravable, 0,12 mm) ; esquisse ses
    choix sur la base : coin aux flancs creusés, accent couché au plein en haut, point rond, gouttes en petit.
- **Retour sur les propositions** (`03-tour-3/retour/`, cité avec ses images annotées). La personne laisse les agents
  dessiner seuls, sans ces remarques, et demande d'en tirer des leçons : les deux bords d'un trait qui se croisent au
  bout d'une courbe (un pincement), le coin taillé proposé seulement à pans droits, le 1 à bec détaché de son fût,
  les coins d'Opus qui ne partent pas du trait ; et des questions à poser dans une page interactive. Dans la forge :
  règles de dessin 37 à 40, le 1 à bec de la base serif raccordé au fût par un congé, generate-font (des options
  propres, la version courbe de chaque raccord).
- **Dessin — Sonnet** (8 min 43 s) : *Arcade*, deux styles (Texte, Titre), LIVRABLE tous les deux, 15 lettres
  redessinées. Il a tranché seul : g simple, R à queue en pointe fine, « A » comme point de départ des deux styles.
  Deux retours en arrière : des gouttes de rayon nul (alertes GOUTTE et BOUT CACHÉ) remplacées par une pointe ; une
  approche corrigée dans les recettes. Ce qu'il trouve faible : les pointes s'émoussent à 14 px ; le t droit se lit
  comme un f (« Nofes ») ; les capitales sont restées celles de la base ; le circonflexe n'a pas le triangle effilé.
- **Dessin — Haiku** : *Burin*, un style. Premier passage (9 min 18 s) arrêté à PAS ENCORE LIVRABLE : 5 lettres
  redessinées sur 12. Une relance de la session qui orchestre, sans les remarques de la personne (« une police n'est
  faite que LIVRABLE ; vise 15 à 20 lettres, par des signatures à fort rendement ; le délié qui disparaît est à
  dessiner ») ; second passage (1 min 25 s) : LIVRABLE, 15 lettres redessinées (têtes et pieds des fûts en biseau
  long, fins coupées net, V à pointe sous la ligne et contraste inversé). Ce qu'il trouve faible : les déliés
  presque nuls à 14 px (Burin est un titrage) ; le délié qui disparaît sur o c e a reste un réglage, pas un dessin ;
  le v à contraste inversé se lisait z en petit, remis au contraste de base.
- **Dessin — Opus** (23 min 26 s) : *Intaille*, deux fichiers d'un même dessin — Titre (le style B choisi, contraste
  maximal) et Texte (délié gravable) —, LIVRABLE tous les deux, 51 lettres redessinées dans chacun : empattements en
  coin de burin au flanc creusé (étendus aux becs de E F L T Z z 2 5 7), accent en triangle couché et circonflexe en
  deux triangles, capitales resserrées autour d'un O ovale (0,92 → 0,78), pointes sous la ligne et M inversé. Ce
  qu'il trouve faible : le Titre ne sert qu'en grand (ses déliés passent sous le pixel sous ~150 px : « Rêvcric »,
  le M qui tend vers « VAISON » en 700) ; le t droit fragile en petit ; les rondes à goutte (c e g o s, 0 3 6 8 9)
  restées celles de la base. Il a vérifié par une recherche web rapide qu'aucune police publiée ne s'appelle Intaille.
- **Les trois polices** (`comparaison.png`) : *Burin* (Haiku) — un titrage, le V au contraste inversé comme signe ;
  *Arcade* (Sonnet) — deux styles proches l'un de l'autre, la police la plus sage ; *Intaille* (Opus) — la seule où
  chaque mot de la personne est devenu une forme (le coin du burin, l'accent, le O, le M, le V), et la seule qui dit
  à partir de quelle taille son style Titre tient.

- **Retour sur Intaille Texte** (`processus/05-version-2/`, cité avec l'épreuve annotée en rouge) : « le chapeau du 1
  beaucoup plus court et complètement lié à la base verticale, sans trou » ; « le 5 et le 2, tu peux faire aussi des
  arrondis à l'intérieur » ; puis « on va recommencer… demande-moi pas les descriptions, mais juste refais proprement
  à partir de ces bases-là la fonte ». Dans la forge : le bec du 1 de la base serif raccourci et pris dans le fût ;
  règle 38 étendue aux congés intérieurs. Les trois modèles reprennent leur police (version 2) avec tous les retours,
  leur copie de la forge et des skills mise à jour (règles 37 à 41), sans nouvelle question.

- **Version 2 — Haiku, premier rendu** (1 min 47 s) : LIVRABLE, t droit corrigé, A et V aux empattements qui partent
  du trait ; mais congés du 5 et du 2 non faits, et un 1 annoncé « vérifié, tient à son fût » qui avait toujours le
  bec long d'origine (vérification de la session qui orchestre : `peek.py`). Relancé avec les consignes précises.

- **Version 2 — Haiku, après relance** (4 min 10 s) : LIVRABLE, 18 lettres redessinées. Le 1 au bec court pris dans le
  fût (repris de la base serif), des congés intérieurs au 5 et au 2 ; il reconnaît que son rapport précédent était
  faux sur le 1. Vérifié par la session qui orchestre, en grand aux graisses extrêmes (`processus/05-version-2/haiku/images/
  verif2.png`). Restent : le délié qui disparaît sur o c e a, seulement réglé ; les pointes de v W w ; le petit corps.
  La version 1 est gardée dans `claude-haiku-5-5/version-1/`.

- **Version 2 — Sonnet** (6 min 3 s) : LIVRABLE pour les deux styles, 53 et 54 lettres redessinées (contre 15) : le 1
  au bec court pris dans le fût et le t droit sans empattement (reportés de la base serif), une fonction `conge()` pour
  les congés intérieurs (5, 2, et les becs de E F L T Z 7 z) et pour raccorder chaque empattement à son trait (les
  pieds du A), les pointes faites sans croisement de bords, les capitales à l'ancienne, un délié un peu plus épais
  en Texte. Vérifié en grand par la session qui orchestre (`processus/05-version-2/sonnet/images/verif2.png`). Restent : les
  pointes perdues à 14 px, le t qui se lit encore un peu f à 700 en petit, les diagonales des capitales sans pointe.
  Version 1 gardée dans `claude-sonnet-5-5/version-1/`.

- **Version 2 — Opus** (14 min 30 s) : LIVRABLE pour les deux styles, 55 lettres redessinées. Le coin vient de son
  trait (un congé qui finit tangent au bord du trait, diagonale comprise : le pied droit du A n'est plus « détaché ») ;
  les déliés ont un vrai pied ; les becs de E F L T Z z 2 5 7 et les angles du 2, du 5, du 7, du Z deviennent des
  congés ; le 1 au bec court lié au fût — et sans pied, décidé seul, parce qu'avec un bec court le contrôle de
  confusion le lisait l ; le t sans empattement ; le délié du Titre passe de 6 à 10 u (lisible dès ~94 px ou 21 pt
  au lieu de 150 px et 36 pt : « Rêvcric » redevient « Rêverie ») ; les rondes du bas de casse deviennent des ovales
  légers (« les courbes ne sont pas des cercles purs ») ; un coin détaché trouvé en regardant, en tête du bras du y.
  Il note que le croisement de bords vu par la personne était dans ses schémas du tour 2, pas dans la police. Ce
  qu'il trouve faible : l'effet « coup de burin » s'est adouci ; le 1 sans pied n'est pas validé ; S et 0 3 6 8 9
  restent ceux de la base. Vérifié en grand par la session qui orchestre (`processus/05-version-2/opus/images/verif2.png`).
- **Avant / après** (`comparaison-v1-v2.png`) : le changement le plus visible est Intaille Titre, de nouveau lisible
  en corps moyen ; Arcade s'est raffermie (congés, capitales à l'ancienne) ; Burin a peu bougé, et son r se lit encore
  mal en petit (« iose »).

- **Le dernier retour, sur la version 2.** « Sur le 5, ce que je t'ai dit de faire, il fallait pas le faire. C'était
  juste une possibilité que je t'ai ajoutée. Là, ça casse complètement la courbe. Soit tu l'utilises partout, soit tu
  l'utilises nulle part, et ainsi de suite. […] Sache que toujours le résultat il est insatisfaisant encore. » Puis :
  « il faut que tu aies un truc de consistance. Tu choisisses des points sur lesquels tu es consistant pour toutes
  les lettres, pour tous les caractères. »
  Ce qui s'était passé : la phrase « tu peux faire aussi des arrondis à l'intérieur si tu veux » a été transmise aux
  trois modèles comme une consigne, et ils l'ont posée sur les lettres citées. Les planches de cohérence
  (`processus/06-coherence/`, une par style) et les lettres vues en grand (`le-5-et-le-2.png` : Burin, Arcade Texte,
  Intaille Texte) le montrent : chez Sonnet et Opus, le coin
  du 5 où la barre rencontre le fût est arrondi, et le pied du 2 aussi, alors que l'angle où le fût du 5 entre dans
  sa panse reste vif, comme les angles intérieurs de E F L T : une seule lettre porte deux traitements. Chez Haiku,
  le congé n'est qu'au bec du 2. Les planches montrent aussi des écarts qu'on n'avait pas regardés ensemble : dans
  Burin, les fins des courbes changent d'une lettre à l'autre (c coupé net, r et f en crochet filiforme, 2 3 5 en
  petit point) ; dans Intaille Titre, des gouttes sur c r f 2 3 5, mais un t coupé en biais et un 4 à tête carrée et
  lourde au bout d'une diagonale filiforme.
  Dans la forge : la règle 42 (une charte de quelques décisions, chacune tenue sur toutes les lettres qu'elle touche ;
  une idée donnée « si tu veux » se montre sur toute la famille, elle ne s'impose pas), la rubrique « Charte » de la
  fiche DA, et `coherence.py`, qui aligne chaque point de la charte avec toutes ses lettres. Les polices de ce projet
  ne sont pas retouchées : elles restent telles qu'elles ont été rendues, avec ce défaut connu.

## Ce que le processus a appris

- **Écouter d'abord.** Les questions ouvertes du tour 1 ont donné à chaque modèle des réponses riches (« le burin sur
  cristal : un trait qui s'affine jusqu'à disparaître », « une didone, pas une Didot de magazine »), que les cases de
  l'essai 1 n'auraient jamais fait dire.
- **Ce qu'on montre doit être juste.** Des options mal dessinées (bords qui se croisent, coins détachés, raccords
  seulement droits) faussent les réponses : règles 37 à 40.
- **Les réponses en codes sont fragiles** (« a1, g1, R2… » lues sur des planches différentes) : les questions se
  posent dans une page, avec des réponses cliquables (`questionnaire.py`).
- **Les petits modèles ont besoin de la relance du processus**, pas de celle du dessin : Haiku s'est arrêté à 5 lettres
  redessinées, puis a fini quand on lui a rappelé la règle (LIVRABLE, 15 à 20 lettres, des signatures à fort rendement).
- **Une suggestion n'est pas une consigne, et une forme vaut pour toute sa famille.** Relayée telle quelle aux
  modèles, une idée offerte « si tu veux » est devenue un ordre, posé sur les deux lettres citées : la courbe du 5
  s'est cassée. Il fallait la montrer sur tous les angles intérieurs, avec et sans, et laisser choisir. Plus
  largement, il manquait une charte : décider avant de dessiner la fin des courbes, les fûts, les angles, les becs, le
  point — une fois pour toutes les lettres (règle 42, `coherence.py`).
- **Un défaut commun révèle la base.** Deux polices sur trois lisaient « Nofes » : le t droit de la base serif posé sur
  l'empattement du f — corrigé dans la base (règle 41).
