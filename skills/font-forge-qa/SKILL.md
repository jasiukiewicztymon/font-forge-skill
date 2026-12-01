---
name: font-forge-qa
description: Contrôler, relire et corriger une police d'écriture faite avec la forge (skill font-forge) – lire une alerte de check.py ou de faire.py, trouver sa cause et son remède, passer l'épreuve en revue à l'œil avant de livrer, et transformer un défaut signalé (« ce e est bizarre », « les accents sont trop fins », « ça se touche en gras ») en correction, puis en règle et en contrôle automatique. Utilise ce skill dès qu'une police affiche une alerte, qu'une construction échoue, qu'on te demande si une police est prête, ou que quelqu'un critique une lettre, un accent, un espacement ou une graisse.
---

# Contrôler et corriger une police de la forge

Une police n'est finie que quand elle est **contrôlée et regardée**. Les contrôles attrapent ce qui se mesure ;
l'épreuve montre le reste. Ce skill sert aux deux, et à ce qu'un défaut trouvé une fois ne revienne plus.

## 1. La commande

```bash
python3 faire.py <nom>.json            # style + contrôles + identité + construction + épreuves + page ; finit par LIVRABLE ou non
python3 check.py <nom>.json            # les contrôles seuls
python3 check.py <nom>.json --limite   # la graisse maximale du dessin, et la lettre qui cède (quelques secondes)
```

Lis toujours la DERNIÈRE ligne de `check.py` : « OK — aucune alerte. » ou le nombre d'alertes. Une sortie sans « ⚠ »
qui finit par une erreur Python n'est pas une police propre.

Une alerte nomme tout ce qu'il faut : `⚠ TEST  glyphe  n×  ex. [graisse] message`. Regarde la lettre à cette graisse
avant de toucher au code : `python3 peek.py <nom>.json out_<nom>/x.png "k" 122 0.8 --raw` (122 = l'épaisseur du fût à
cette graisse, lue dans `"weights"` ; `--mesure` écrit les bords de la lettre en chiffres).

Corrige dans cet ordre : ce qui plante → STRUCTURE et FIDÉLITÉ → le dessin → l'espacement.

## 2. Chaque alerte, sa cause, son remède

| Alerte | Ce qu'elle dit | Cause habituelle | Remède |
|---|---|---|---|
| erreur Python | la recette ne se trace pas | variable utilisée avant sa définition, mauvais nombre d'arguments | lire la dernière ligne de l'erreur ; comparer à la recette d'une lettre voisine |
| « squelette anguleux » (erreur) | un trait courbe change de direction d'un coup | une droite qui repart en arrière après un arc — souvent une cote passée de l'autre côté d'un repère (une barre de G descendue sous le milieu, là où finit sa courbe) ; un arc raccordé hors de ses points cardinaux | raccorder aux points cardinaux (0, 90, 180, 270°) ou faire deux traits ; si une cote a changé de côté, c'est la structure de la lettre qui l'interdit : renonce ou redessine |
| « coupe sur repère » (erreur) | une coupe `'h'` ou `'v'` est demandée au bout d'une courbe | le trait finit par un arc | laisser la coupe perpendiculaire (un arc qui finit à un point cardinal est déjà coupé droit), ou finir par un court segment droit |
| STRUCTURE | les masters n'ont pas les mêmes points | un trait ou un point qui n'existe qu'à certaines graisses | la même recette partout ; aucune condition sur l'épaisseur |
| STYLE (faire.py) | le fichier de style est incomplet ou incohérent | `"usage"` non décidé ; `"mots"` vide ; `default_wght` absent de `weights` ; repères dans le désordre | corriger le `.json` (`aide.py reglages`) |
| MOTS (faire.py) | la police ne sait pas écrire un mot du projet, ou elle porte le nom du projet | un caractère absent du jeu (souvent `&`) ; police baptisée du nom du client | dessiner le signe (guide 04, « Ajouter un signe ») ou dire clairement qu'il manque ; donner à la police un nom à elle |
| FIDÉLITÉ | une graisse intermédiaire n'est pas le dessin direct (seuil 2,5 u) | `min`, `max`, `abs`, `round`, un seuil ; un calage (`g.cale`) qui rattrape trop ; pente forte sur trait épais ; un `max` franc entre deux règles dont l'une baisse et l'autre monte avec la graisse : la valeur change de régime entre deux masters, et l'interpolation ne suit pas le coude (Liseron : « e.eb » à 450, 3,2 u) | formule linéaire ; forme qui bouge moins vite ; une valeur qui doit choisir entre deux règles le fait sans coude : un max adouci (`max_doux`, dans `attachee.py`) ; `"slant_mid": true` ; un master de plus seulement en dernier recours |
| BOUT CACHÉ | un bout déclaré caché sort de l'encre | le trait part du bord de l'autre au lieu de son axe ; avec `"bouts": "ronds"`, un petit coin qui dépasse d'un bout rond ; dans la base incise, un trait posé sur le bord nominal d'un fût creusé | partir de l'axe ; couper le long du bord de l'autre trait ; lis le geste de l'autre trait pour trouver son axe : son paramètre peut être le bord VISIBLE (le bas d'une panse de capitale), l'axe est alors un demi-trait plus haut ; bouts ronds : un trait qui part de l'axe d'un autre finit au centre de son bout rond (le moteur le fait quand l'axe y passe) ; incise : lire le vrai bord (`Ligne.xat`, `side`, les coins) |
| POINTE | le bord d'une courbe se replie | virage plus serré que la plume en gras | rayon qui grandit avec la graisse |
| MORCEAUX | un morceau se décolle, un trou apparaît ou se bouche selon la graisse | recouvrement trop court en maigre, contre-forme trop petite en gras | allonger le recouvrement ; faire bouger la géométrie avec la graisse |
| JEU | un caractère du jeu commun manque : il s'affichera comme un pavé noir | glyphe supprimé ou renommé | le redessiner (la recette d'une base sert de modèle) |
| FORME | une lettre n'a pas le nombre de morceaux ou de trous que sa forme exige (o : 1 et 1 ; i : 2 et 0) | un trait qui déborde et bouche tout, ouverture refermée, point soudé ; avec des empattements égyptiens, deux empattements qui se touchent | regarder la lettre ; rouvrir, raccourcir ou décoller le trait fautif ; forme voulue (pochoir dessiné à la main) : la déclarer dans `"formes_voulues"` ; avec des empattements, réduire `empattements_debord` |
| GRILLE | (base modulaire) un contour n'est pas un module de la graisse, n'est pas centré dans sa case, ou deux modules sont dans la même case | un module posé à la main dans une recette | ne poser des modules que par le dessin en cases ; FORME, MORCEAUX, CONTRE-FORME et REPÈRE s'y mesurent sur la grille (`modulaire.REMPLACES`) |
| CHASSE | (police à chasse fixe) une chasse n'est pas la cellule, une paire est crénée, une encre sort de sa cellule | un glyphe ajouté ou retouché sans passer par la cellule | le poser dans la cellule (`g.cf_cellule = True`) ; ne jamais créner une police à chasse fixe |
| erreur fontmake « differing number of points » | deux sommets d'un contour se confondent à l'arrondi dans un master (lettre faite de traits droits, base gothique) | une pente de trait qui suit la graisse, deux sommets presque confondus | des pentes fixes ; `python3 tests.py points_compatibles` nomme la lettre |
| CONTRE-FORME | trou ou ouverture trop petits (cou du 5, gorge du a, bouche du e compris) | gras trop gras pour ce dessin, lettre trop étroite, blanc qui n'est que le reste d'une soustraction | écrire ce blanc comme une cote, la panse voisine cède ; baisser le gras (`--limite`) ; élargir la lettre avec la graisse |
| REPÈRE | haut ou bas d'une lettre hors de son repère | bout coupé en biais ou ventre de courbe calculés de tête ; avec les bouts ronds, un fût coupé en biais dont le bout rond ne touche pas le repère du coin le plus haut | tracer, mesurer, retracer (`g.cale`) ; bouts ronds : le moteur le fait pour un fût presque vertical, sinon redresser la coupe |
| ÉPAISSEUR, PLUME, CONTRASTE | l'anneau du o n'a pas l'épaisseur attendue | panse faite d'un squelette décalé | donner la largeur aux quatre points cardinaux |
| ÉQUILIBRE | une ronde penche | sommet et point bas pas sur le même axe | recentrer le nœud du haut ou du bas |
| BLANCS | blancs jumeaux inégaux (M W m w), jambes du M rentrantes | pointe au centre de la lettre | pointe centrée entre les bords intérieurs |
| GOUTTE | goutte pas tangente à sa courbe | centre posé sur la coupe du bout | centre sur la perpendiculaire au bord |
| TRAIT | trait droit inégal, pointe, cheveu, ondulation, fin de courbe hors de son arc | largeur ou direction écrites à la main | largeur constante ; direction calculée (`sur_arc`, `ouvert`) |
| PINCEAU | un trait plus large que l'outil | pied ou point gonflé | plafonner à la largeur du fût |
| FÛT | le fût de p ou q s'effile | fût en aiguille | le même fût que b et d |
| POINT | le point final est plus fin que le fût | point réduit comme un accent | au moins 0,9 × le fût |
| DENT | une petite dent au bout d'un trait (trois coins serrés, dont un demi-tour), surtout en gras | trait coupé dans un repli de son bord : trait de bec fini juste après son délié, ou parti juste avant | finir AU délié ou franchement après, partir juste après ; `python3 dents.py <nom>.json "e"` dit quels angles sont propres à toutes les graisses |
| CONFUSION | (usage « texte ») l et I, ou 1 et l / I, même silhouette ; 0 et O aussi | fûts nus ; zéro large comme le O | réglage : `"variantes": {"l": "pied"}`, `{"I": "empattements"}`, `{"0": "barre"}` ; ou dessin : pied ou tête au l, empattements au I, drapeau net au 1, zéro étroit, barré ou pointé |
| SIGNES | `&`, `@`, `%` ou `#` a un plein plus fin que 0,8 fût de capitale (0,70 en chasse fixe, où un signe ne peut plus s'élargir) ; un tiret, `+ = − /`, un guillemet, le degré ou un accent sous `"signes_trait"` (0,6) fût | signe allégé pour tenir en gras (un facteur 0,7 ou 0,8 sur le trait) ; un trait de signe ou d'accent fixé au délié, ou réduit avec la taille de l'accent capitale | le trait des lettres, plein ou délié selon la plume (règle 52) ; élargir le signe, écrire ses blancs un par un ; ouvrir les chevrons plutôt que les alléger |
| CHIFFRES | (`"tabular_figures": true`) chasses inégales ou chiffres crénés | retouche d'approche sur un chiffre | retirer la retouche |
| SERRÉ | plus de 5 % des paires de minuscules ont moins d'un tiers de fût entre deux flancs : de loin, elles bavent | en gras, l'approche rétrécit plus vite que le blanc des rondes | boîtes de contact : `"kern_floor": 0.5`, `"kern_tip": 0.5`, `"sb_flanc": 0.25` (guide 07) |
| ESPACE | le blanc visible entre deux mots est sous 2,1 fois le blanc entre deux fûts | sorties ou bras qui entrent dans l'espace | élargir l'espace dans les recettes |
| FAUX POINT | une forme de point au pied droit d'une lettre se lit « t. » | boule de fin de courbe sur la ligne de base | sortie ou coupe en bas ; boules en haut seulement |
| CONTACT | deux lettres se touchent | accent large, crochet, bras du f | `"kern_open": true`, monter `kern_floor`, réduire l'accent. Écriture attachée (`LIEES`) : deux minuscules liées se touchent par construction, CONTACT et SERRÉ ne les comptent pas ; leurs défauts se lisent avec `joints.py` (trou, marche) et `liaisons.py --rythme` (un blanc qui s'écarte du rythme : la jonction de la famille est mal placée, ou l'entrée manque de place) |
| APPROCHE | le blanc entre deux fûts grandit avec la graisse | approche qui suit l'épaisseur | `"sb_stem": [maigre, gras]` avec gras plus petit (base `attachee` : `sb_stem` et `sb_stem_uc`, qui ne règlent que la lettre seule ; entre deux lettres liées, c'est `blanc_lie`) |
| LIAISONS (`joints.py`, écriture attachée) | une paire de minuscules liées a un trou (« les deux traits ne se recouvrent pas à la jonction ») ou une marche (« les bords des deux traits ne coïncident pas ») | la lettre suivante posée trop près, qui avale la partie droite de la liaison (le s validé après r f v) ; une entrée qui ne part pas tout droit de la jonction, dans la direction de la sortie d'en face | un plancher qui laisse libre la partie droite de la liaison ; partir de la jonction (`depart`), droit, recouvert ; `python3 liaisons.py police.ttf planche.png` montre les paires en défaut, en grand |
| VAGUE / COUDE (`vagues.py`, polices tracées par gestes) | un trait tourne un peu à l'envers avant de tourner franchement (« des petites vaguelettes », « toute bossue ») ; un saut de direction entre deux segments | une courbe dont les deux tangentes ne sont pas symétriques autour de sa corde, tracée avec des poignées égales ; une courbe dont la corde sort de l'angle de ses tangentes (elle DOIT onduler) | les poignées vers le sommet des tangentes (`Chemin.vers`) ; sinon changer le point ou la direction visés (règle 51). `python3 vagues.py style.json` : minuscules au plus maigre, par défaut, au plus gras ; `--tout` pour tous les glyphes (l'angle du Y capital est voulu) |
| RÉFÉRENCE | une lettre n'a pas la structure de la police de référence | recette reprise d'un autre style | refaire depuis la fiche (`analyse.py`), ou déclarer l'écart voulu dans `"reference_ecarts"`, par CARACTÈRE (`"="`, `"%"`), pas par nom de glyphe ; une variante choisie dans le style compte d'office |
| IDENTITÉ (faire.py) | la police est la base renommée, ou la base avec d'autres réglages | moins de 40 % de lettres différentes de la base, ou moins de 12 lettres et chiffres redessinés | dessiner les signatures dans `<nom>_recettes.py` : la mesure liste ce qui est resté celui de la base |

Le détail et les exemples sont dans `guides/06-controles.md` de la forge.

**Ne fais jamais taire un contrôle** (seuil relevé, test retiré, glyphe exclu) pour obtenir LIVRABLE : la personne
verra le défaut sur la police, et le contrôle ne protégera plus les polices suivantes. Trois essais sans progrès :
reviens à la recette de la base pour cette lettre, puis applique la signature autrement. Une alerte qui reste se
déclare dans le compte rendu.

## 3. La revue à l'œil (obligatoire avant de livrer)

### Revue express (dix minutes, dans cet ordre — ce que les contrôles ne voient pas et qu'on a dû signaler)

Compose ces lignes en grand (`epreuve.py police.ttf out.png 120 "400|…" "700|…"`) et regarde chaque point :

1. **Coins** — `Z z 7 ZAZ 1789` : la barre finit sur le bord de la diagonale, rien ne dépasse de la jonction (règle 53).
2. **Plats alignés** — `ST SE 3E GE st sz` : un bras ou un haut plat est sur la barre du T, la taille du 3 et la barre
   du G sur celle du E ; aucun écart de quelques unités (règle 54).
3. **Accents** — `Té Tê fî lîl ïl Wê rê Kê` : aucun accent ne touche ni ne surplombe une voisine (règle 55).
4. **Épaisseurs** — `H-n + = / « » ° ’ é è ê ë ç Ê` à côté de `Hn`, en maigre ET en gras : chaque signe et chaque
   accent a un trait de la police (plein ou délié), rien d'entre-deux ni de famélique (règle 52, contrôle SIGNES).
5. **Gouttes et fins** — `a c f r j y s 2 3 5 9 ?` : une seule taille de goutte, une seule fin (règle 56).
6. **Formes connues** — `g G k T Q R & 5` : aucune forme « vue nulle part ailleurs » (un lien de g en virgule, un fût de
   G qui flotte, un empattement de E sur un chiffre) ; en cas de doute, la forme des modèles du genre (règle 57).
7. **Rythme** — `minimum zazou kayak lyre 1789 2024 Tryptique` : aucune lettre plus loin que les autres (le z, le 1,
   le 7…) ; `rythme.py` chiffre les côtés (règle 58).
8. **Courbes** — `vagues.py --tout` : AUCUNE VAGUELETTE (règle 51).

Puis la revue complète :

Ouvre `out_<nom>/epreuve.png` (grand corps, et les lignes penchées si la police a une pente) et
`out_<nom>/epreuve-petit.png` (un paragraphe à 14, 18 et 24 px : indispensable pour un usage « texte »). Regarde-les en
entier, puis quelques lettres en grand aux graisses extrêmes :

- **Rien de cassé.** Aucun signe n'est un pavé noir, un trou bouché, un morceau qui flotte. Regarde aussi ° € « » ? et
  les chiffres : c'est là qu'on ne regarde jamais (un ° absent, affiché comme un carré noir, est passé inaperçu dans
  un essai).
- **Le gris.** À distance, la ligne est-elle d'un gris égal, ou une lettre fait-elle tache ?
- **Le rythme.** Les blancs entre lettres sont-ils réguliers ? Le gras est-il plus serré que le maigre ?
- **Les familles.** n h m u ; o c e ; b d p q ; v w y ; les chiffres. Ont-elles l'air de familles ?
- **La charte.** `python3 coherence.py <nom>.json out_<nom>/coherence.png` : chaque point de la charte (fins des
  courbes, têtes et pieds des fûts, angles intérieurs, diagonales, rondes, becs, point et accents) sur une ligne avec
  toutes ses lettres. Une lettre traitée autrement que sa ligne est un défaut, sauf écart écrit dans la fiche DA
  (règle 42).
- **La hauteur des signes.** `python3 hauteurs.py out_<nom>/<Police>.ttf --png=out_<nom>/hauteurs.png` : chaque signe
  par rapport aux repères, dans ses contextes (a-b A-B 1-2, 2+2=4, 10:30, (ABC), « mot »). Ce qui n'a qu'une pratique
  et n'est pas tenu est un défaut (skill font-forge-signs, § 3) ; ce qui en a plusieurs doit avoir été choisi avec
  la personne et écrit dans la charte (§ 4).
- **Les signatures.** Visibles ? Appliquées partout où elles devraient, en haut comme en bas ? Les capitales et les
  chiffres portent-ils aussi la main de la police, ou sont-ils restés ceux de la base ?
- **Les fins de traits.** Aucune pointe, aucun cheveu, aucune ondulation, la même fin partout.
- **Les courbes.** Chaque courbe tourne d'un seul sens entre deux droites : `python3 vagues.py <nom>.json --tout`
  doit dire AUCUNE VAGUELETTE (règle 51). Une vaguelette se voit en grand, à l'endroit qu'il indique ; elle vient
  presque toujours d'une courbe dont la corde sort de l'angle de ses deux tangentes — on change le point ou la
  direction visés, pas les poignées.
- **Le rythme d'une écriture liée.** `liaisons.py police.ttf --rythme "…"` sur des mots, et sur TOUTES les paires
  quand on règle l'espacement : une lettre dont la moyenne s'écarte de « nn » (le z, le x, le r…) a une cause
  commune à toutes ses paires (une attaque trop haute, une sortie trop longue), qu'on corrige une fois. Le blanc vu
  surestime une lettre au côté ouvert (z, x, c) : regarder la paire avant de la serrer.
- **Les substitutions.** Un trait d'union qui descend après une minuscule, une ligature, un bout qui change devant une
  ronde ne se voient que sur la police CONSTRUITE : `python3 epreuve.py police.ttf out.png 96 "400|peut-être 5-3 A-B"`
  ou `planche_construites.py` (`peek.py` et `planche_texte.py` dessinent les lettres une à une).
- **Les extrêmes.** Le maigre tient-il ? Le gras se bouche-t-il (a e s g 8 B) ?
- **Les proportions.** Chiffres et lettres à boucle (2 3 5 6 9 a e g) ont-ils la même allure au plus maigre et au plus
  gras ? `python3 proportions.py <nom>.json` liste ceux dont un trait intermédiaire se déplace.
- **Accents et ponctuation.** À la graisse du texte ? Le point aussi large que le fût ? Rien ne touche ?
- **Les signes.** `& @ % # × + =` à côté d'un H et d'un n : ont-ils le trait des lettres, et le même entre eux ?
- **Une police de code** (`"chasse_fixe": true`) : compose un vrai bout de code (`if (x != 0) { return l1 + I0; }  //
  rn m`) aux graisses extrêmes, la grille des cellules visible : 0 O, l I 1 |, rn m, ; : , . et l'accent grave,
  l'apostrophe, le guillemet droit (`` ` ' " ``) doivent rester distincts, et aucune lettre ne doit laisser un trou
  dans la ligne (j, J, r).
- **Un pochoir** (dessiné dans les recettes) : les ponts sont-ils tous au même endroit d'une lettre à l'autre (avant
  l'intersection, le long du trait continu) ? aucune courbe coupée, aucun point qui ne tient à rien, # + × encore
  lisibles ? Dis à la personne quelles contre-formes restent fermées.
- **Une lettre brisée** (base gothique) : n-u, m-w, i-l, c-e, r-t à 18 px et à 24 px ; sous 18 px, seuls les gras tiennent.
- **Une écriture attachée** (base attachee) : lis des mots liés sur la police CONSTRUITE, calt actif, en grand et en
  petit (`epreuve.py police.ttf out.png 160 "400|bonjour mariage pâtisserie" "700|nos vers assis"`, puis `--petit`) :
  aucune jonction visible, aucune entrée dans le flanc d'une ronde, le s lisible partout (« nos », « vers »), le même
  blanc d'une lettre à l'autre. Puis `python3 joints.py police.ttf` (toutes les paires, sans trou ni marche, à chaque
  graisse) et `python3 liaisons.py police.ttf --rythme "minimum mariage bonjour"` (le blanc entre les lettres : le
  même partout, plus lâche après r et f, voulu ; le « ss » cursif reste la paire la plus serrée). Et une ligne sans
  calt (`"400|bonjour|-calt"`) : chaque lettre seule doit rester l'italique validée.

Les règles qui servent de mesure sont dans le skill font-forge-drawing-rules.

## 4. Quand quelqu'un signale un défaut

1. **Nommer la cause en termes de dessin**, lettre en grand sous les yeux : « la fin du trait est écrite à 72° alors
   que la corde est à 27° », pas « la courbe est moche ». Si tu ne vois pas le défaut, demande où regarder.
2. **Corriger la cause pour toute la famille** : si le e l'a, c, s, r, 3, 5 l'ont sans doute. Corrige la fonction
   commune.
3. **En faire une règle et un contrôle** : une phrase avec son pourquoi dans le README de la forge et dans
   `guides/05-regles-de-dessin.md`, puis une mesure dans `check.py` (ou dans `gestes._regles_du_trait` pour la forme
   d'un trait) qui lèvera une alerte la prochaine fois. Vérifie qu'elle attrape l'ancien défaut et ne lève rien sur
   les autres styles de la forge. Voir `guides/09-retour-regle-controle.md`. Ajoute enfin un TEST dans `tests.py` :
   une fonction qui fabrique le défaut, vérifie que la mesure le voit et que les bases ne l'ont pas
   (`python3 tests.py` — à relancer après toute modification de la forge elle-même).
4. **Ne pas sur-corriger.** Si la correction rend la police plus fade, c'est un nouveau défaut : propose 2 à 4 pistes
   sur quelques lettres et laisse choisir.
5. **Montrer avant / après** sur les mêmes mots, aux mêmes graisses, et dire ce qui reste à juger.

Retours déjà reçus, et où était la cause (règles du skill font-forge-drawing-rules) :

- « le tiret n'est pas centré », « le = est plus bas que le + » → l'axe des signes (règle 27) ;
- « le bas du e s'arrête trop tôt en gras » → une ouverture réglée en raccourcissant la courbe (règle 29) ;
  `python3 proportions.py <nom>.json` montre les écarts d'amplitude et de proportions entre maigre et gras ;
- « c'est trop près » dans un signe enlacé (`@`) → mesurer le blanc au plus serré, pas au milieu (règle 30) ;
- « il y a un souci de jointure » sur une variante → elle a redessiné la naissance du trait au lieu de sa fin (règle 31) ;
- « l'arrondi est dans le mauvais sens », « pas assez rond » → redire le sens de la courbe en mots, puis montrer la
  lettre seule, en grand, aux deux graisses extrêmes (règle 32) ;
- « la base n'est pas sur la ligne » → une barre qui porte la lettre est à plat (règle 28) ;
- « une petite imperfection vers la fin, en gras » → un trait coupé dans son repli (règle 34, alerte DENT) ; cherche-la
  toi-même sur toute la police avec `python3 dents.py <nom>.json` : celle qu'on te montre en cache souvent d'autres ;
- « cette variante est un flop » → elle ne faisait qu'enlever un morceau (règle 33) ; retire-la partout ;
- « les trous doivent être plus larges, et moins nombreux » sur un pochoir → un pont par contre-forme fermée, large,
  aucun pont décoratif en plus (règle 35, le pochoir minimal) ; regarde u, d, a, e en petit : un pont mal placé y crée
  une confusion ;
- « les placement des ouverture dans pochoir ne sont pas réflechis ils sont trop aléatoire » → une ouverture posée « à
  l'horloge » dans chaque contre-forme ; les ponts suivent une règle unique, la même pour toutes les lettres :
  avant chaque intersection droite, le long du trait continu (règle 46) ;
- « regarde cette photo tu dois choisir une règle par exemple ici c'est avant toute intersections » → la règle du
  pochoir classique, prise sur la photo d'un pochoir du commerce (règle 46) ;
- « on ne met pas de trucs dans les courbes, du coup on ne coupe pas les courbes. Parfois, ça nous fait apparaître des
  points qui ne sont connectés à rien » et « un hashtag doit ressembler à un hashtag […] un plus, on ne le croit non
  plus » → pas de pont dans une courbe, aucun morceau plus petit qu'un point et demi, un signe : une coupure au
  plus, ou aucune (règle 46) ;
- « qu'elles peuvent pas être trop proches […] coupe plutôt soit en vertical, soit en horizontal […] à la jointure de
  des deux courbes où c'est un peu plat » → coupes droites seulement, deux ponts à 0,75 x au moins, une courbe coupée
  seulement à un méplat (le haut et le bas d'un O, d'un S, d'un 3), largeur constante ou variable (règle 46) ;
- « il faut qu'on garde quand même la structure des lettres » (un M coupé au milieu qui se lit 1) → jamais de pont
  entre deux traits en biais ; une coupe qui rapproche la lettre d'une autre à 24 px n'est pas faite (règle 46). À
  dire en livrant : quelques contre-formes restent fermées là où rien ne tient (e, a), la police ne se découpe pas
  toujours telle quelle ;
- « une vaguelette moche en bas à droite » (A k R) → un geste de sortie appuyé appliqué à toutes les jambes par défaut
  (règle 36) : finis ces jambes comme les autres traits, garde le geste pour une variante ;
- « ça se croise, c'est très très fin à un moment » au bout d'une courbe → les deux bords du trait se croisent (règle
  37) : rapproche-les chacun de son côté, la largeur décroît sans s'inverser ;
- « tu ne m'as proposé que des versions plates » → propose aussi le raccord courbe (règle 38) ;
- « le coin ne rejoint pas le trait », « ni gros ni fin » → l'empattement part du trait qu'il termine (règle 39) ;
- « le chapeau du 1 n'est pas obligatoirement détaché » → un bec tient à son fût, par un congé (règle 40 ; variante
  « bec » de la base serif) ;
- « notes » qui se lit « nofes » → un t droit posé sur l'empattement du f (règle 41 ; corrigé dans la base serif) ;
- « sur le 5, il ne fallait pas le faire, ça casse la courbe : soit tu l'utilises partout, soit nulle part » → une
  idée donnée « si tu veux » (un congé intérieur au 5 et au 2) posée sur les seules lettres citées (règle 42) :
  montre-la sur toute la famille (tous les angles intérieurs), avec et sans, sur `coherence.py`, et laisse choisir ;
- « des arrondis vers l'intérieur dans le plus, mais pas dans le point : pourquoi ? c'est ça la consistance aussi »
  (Bisse) → la coupe de la charte n'avait pas été portée sur les points, la virgule et les guillemets (règle 42 bis) :
  regarde la ligne « signes » de `coherence.py`, un bout de signe sans la coupe est un défaut ;
- « le + dans le symbol plus ou moins devrait rester carré » (Calque) → la branche verticale du + de ± avait été
  écrasée pour faire tenir le signe : un signe composé reprend ses signes tels quels (règle 42 ter), on réduit
  l'ensemble ; compare ± à + et ≤ ≥ à < > avec `peek.py … --mesure` ;
- « le - devrait être aligné sur le répère du milieu », « les point du haut de ; et : devrait être placé juste au
  dessus de ce repère » (Calque) → la hauteur des signes n'avait pas été demandée : elle a plusieurs pratiques
  admises (skill font-forge-signs). Montre les options dans leurs contextes (`hauteurs.py --viser`), demande, à
  chaque police ; une place hors des pratiques observées se dit une fois, puis se fait ;
- « retravaille la virgule pour une courbe plus arrondu » (Calque) → une virgule droite qui ne tournait qu'au bout,
  un petit j : une seule courbe régulière de l'empreinte au bout (règle 9 bis), reprise par ; ’ ‘ “ ” ;
- une loi coudée (`min`, `max`) pour borner un réglage lève FIDÉLITÉ : écrire une droite qui passe par les deux
  valeurs voulues, et gagner le blanc ailleurs ; quand la valeur doit vraiment prendre la plus grande de deux règles
  (l'une baisse, l'autre monte avec la graisse), un max adouci (`max_doux`, `attachee.py`) — un `max` franc avait
  mis FIDÉLITÉ en alerte sur « e.eb » de Liseron, à 450 ;
- « on ne voit pas l'évasement » (base incise) → c'est voulu en petit (il disparaît sous ~24 px) ; en grand, monter
  `evase` (0,7, 1). « Une petite bosse sous une barre, un éperon au pied d'un fût contre une panse » → un bout tenu
  déclaré libre : `libre='0'`, ou `cote={bout: côté}` (règle 43). « Un coin dépasse à une jonction » → le trait est
  posé sur le bord nominal d'un fût creusé : lire le vrai bord (`Ligne.xat`, `side`, les coins) ;
- la bouche du e ou l'ouverture du 2 qui se ferment en gras avec des bouts ronds → un demi-cercle ajouté au bout de la
  courbe au lieu de prendre sa place (règle 44 : l'outil change les bouts, pas l'étendue) ;
- un empattement dans le blanc d'une lettre, sur la pointe du V ou du A, ou deux empattements qui se touchent → un
  empattement ne se pose que sur un bout libre, sur un repère, jamais sur une pointe, plus court vers une contre-forme
  et en gras (règle 45) ;
- « valide avant déjà les lettre détachées » (une écriture attachée partie de la liaison, scolaire) → d'abord
  l'italique aux lettres détachées, validée, ensuite les liaisons, sans redessiner la lettre (règle 50) ;
- « une petite boucle qui se boucle pour rentrer […] et se joint à l'extrême gauche de la nouvelle forme ronde »,
  « une ligne qui descend un tout petit peu, puis qui remonte vers le haut du U » → on n'entre jamais dans le flanc
  d'une ronde : après un fût, une petite boucle ouverte par son extrême gauche ; d'en haut, une descente puis une
  remontée qui épouse son haut (règle 48) ;
- « le R il pourrait faire son arrondi complet, puis après le Z il part un peu en diagonale » → on ne rogne pas une
  lettre pour la lier : le r garde son bras, c'est l'entrée de la suivante qui s'adapte (règle 49) ;
- « utilise des S liés », « J'ai pas envie d'avoir deux styles de S », « Le S, il est vraiment catastrophique.
  Essaye de t'informer » → un seul s ; étudie une écriture scolaire de référence (rendue, observée, jamais copiée) et
  compare-la à la police sur les mêmes mots : le s cursif ouvert, une liaison d'en haut qui descend au milieu du s
  puis remonte (pas deux liaisons, « double jointure ») (règle 49) ;
- « les G, les J, les Y, leur courbe […] toute bossue » → une courbe dont la corde est plus raide que ses deux
  tangentes fait une bosse : construis le demi-tour en arc de cercle, puis une diagonale droite tangente (règle 48) ;
- « ça se touche mais ça se joint pas » (« ie ») → une entrée qui arrive de biais dans un flanc touche la lettre sans
  s'y fondre : fais-la filer dans un trait de la lettre, dans sa direction (la languette du e) (règle 49) ;
- « fait qu'elle soit un arrondi mais qui rentre pas à l'intérieur de ces formes » → d'une ronde à l'autre, la liaison
  part de l'épaule et entre à l'épaule, tangente, dehors ; une sortie qui part du sommet et descend aussitôt coupe
  l'épaule de la ronde (règle 48) ;
- « fait que le E se voit en bas du R », « tu allonges l'arrondi […] naturellement » → la sortie d'une ronde par le bas
  prolonge son arrondi, large et bas, et un fût se rejoint de côté, en bas ; après un fût, on entre dans le e sous sa
  languette : rien ne monte près de la languette ni ne la déforme (règles 48 et 49) ;
- « T'enlèves le petit arrondi en haut du I et tu colles directement le F » → la barre du f file à sa hauteur, droit
  sur le haut d'un fût : une famille de sortie à elle (règle 49) ;
- « le E et le R, ils sont collés presque. Et le I et le E, ils sont trop espacés » → l'espacement d'une écriture
  liée n'est pas celui des lettres détachées : le même blanc de flanc à flanc (`blanc_lie`), mesuré par
  `liaisons.py --rythme` (règle 47).

## 5. Dire où on en est, sans arrondir

- « Terminé » veut dire : `faire.py` a affiché LIVRABLE et l'épreuve a été regardée en entier.
- Sinon, dis exactement ce qui reste : les alertes, les lettres que tu trouves faibles, ce que tu n'as pas vérifié.
- Un doute nommé vaut mieux qu'un défaut découvert par la personne qui reçoit la police.
