# LOG — Sonnet 5.5 — Thermes de Valmont — tour 1

- 11:30 — Lu : cadrage/00-demande.md, GABARIT-TOURS.md, skills/generate-font/SKILL.md, fiche-da.md, lexique.md,
  font-forge-drawing-rules (règles 1-42), font-forge/SKILL.md, `python3 aide.py`, questionnaire.py (format JSON),
  nouveau.py (bases). Cahier des charges = entrée A (rubriques : usage, mots, sensation, références, geste, signatures,
  graisses, caractères, critères de réussite : plus de 5 rubriques de la fiche données). Noms déjà pris dans
  forge/polices/ : Brumell Cadrant Criniere Fondation Kaiten Ornière Terreau Crampon Cuivre Enclume Estampe Fulgure
  Hanovre Semence Graine Larsen Lueur Routage Sceptre Sumi (+ Arpent Faste Sillage Encre Roseau) : à éviter.
- 11:32 — Décision de base. Le geste demandé (fût plus fin au milieu, évasé aux bouts, bouts coupés net et concaves,
  sans empattement) exige un trait de LARGEUR VARIABLE le long de son axe. Seule la base `pinceau` (Encre : g.flow, g.path,
  g.forme, nœuds avec largeur) le permet ; `sans` a une plume à largeur constante, `calame` un bec fixe. Base retenue :
  pinceau, dont je neutralise le caractère « pinceau » (têtes en biais, barres qui montent) dans ma copie des recettes.
  `python3 nouveau.py pinceau "Entaille"` -> entaille.json + entaille_recettes.py (« Entaille » = nom de travail de mes
  fichiers, ce n'est pas un des 3 noms proposés à la fin, ou si : voir TOUR-1).
  Vérifié ce que la forge a : glyphes de base = a-z, A-Z, 0-9, € ° % & « » ' : – — ; composés accentués é è ê à ç ä ö ü.
  MANQUE : ß, ẞ, flèches ← → ↑ ↓, chiffres elzéviriens (onum), CHF (ok : 3 lettres), espace fine insécable (à vérifier),
  et un fût évasé / bouts concaves (à dessiner dans les recettes).
- 11:34 — Lu entaille_recettes.py (copie d'Encre) : shu (fût), heng (barres), diag, vee, arche, ouvert, bowl. Écrit dans MA
  copie des recettes une fonction `ciseau(g, p0, p1, …)` : un fût/une barre/une diagonale = UNE forme fermée (`g.forme`,
  flancs en cubiques) dont la largeur passe de W au milieu à W×(1+évasement) aux bouts, avec une coupe de bout concave
  (cubique, creux = concave×W). Paramètres lus dans le style (evase, evase_long, concave, evase_forme courbe|droit, hbar,
  thin_k, term). Styles d'essai : essai-entaille-prudent.json (evase 0,18 ; concave 0,10) et -pousse.json (0,45 ; 0,22).
  `rise`=0, `head`=0, thin_k=0,78 (contraste faible : pierre, pas pinceau). Tout est une part de W : même structure de points
  à toutes les graisses.
  Commande : `python3 peek.py essai-entaille-prudent.json ../cadrage/images/_t1.png "HLTIE nhm"` -> image _t1.png (5 graisses).
  Vu : l'évasement et la coupe concave se lisent bien sur H L T I E et sur le fût de n h m ; MAIS (1) le jambage droit de
  n h m (dans `arche`) est encore le trait de pinceau, non évasé : à refaire ; (2) les paires H-L, I-E se touchent : l'espacement
  des bases ne compte pas l'évasement : ajouter à sb ; (3) les rondes ne sont pas évasées (voulu pour o, à faire pour les
  bouts de c e s).
- 11:36 — Écrit dans entaille_recettes.py : ciseau() avec bord plat (`flat`) pour les barres posées (L, E, F, T : le bord
  extérieur reste droit, l'évasement ne se fait que vers l'intérieur), coupes concaves par bout (cd=(a,b)), V A M N
  redessinés (bras coupés à plat : `bras`, plat de pointe = `pointe`×W, jambages du M écartés de `ecart`×H). Évasement
  « mi-absolu » : EV×((1-0,6)+0,6×78/W) : le même creux en valeur absolue à 60 % -> relativement plus fort en Light
  (là où la personne veut le voir : titres en grand) et qui disparaît en petit (règle 24 : reste linéaire en W).
  Images : _t1/_t2 (HLTIE nhm prudent / poussé) : à concave 0,22 les coins faisaient des cornes de chauve-souris (gothique) :
  REFUSÉ, ramené à 0,06-0,10. _t3 (VALMONT) : V et A avaient un double creux à la pointe (deux coupes concaves côte à côte) :
  corrigé (bout de pointe plat, sans évasement ni creux). L : encoche au pied (creux du fût sous la barre) : corrigé.
  _t4 (Thermes poussé) : lisible, le e/s/r gardent les fins de courbe du pinceau (oblique) : à dessiner (charte).
  Poids d'essai : 64/78/92/107/122 (Light/Regular/Medium/…).
  Planche Q1 (planche_q1.py) : 4 intensités A aucun, B discret(0,15), C net(0,30), D poussé(0,45) -> images/q1-evasement.png.
  Premier essai : les mots sortaient collés (peek traite « espace » comme séparateur : il faut le NOM `space`) : corrigé.
  Vu : à Light l'évasement est visible dès C ; en petit (taille réelle) A-D se distinguent à peine : critère 3 tenu.
- 11:41 — Ajouté dans les recettes : `romain` (largeurs des capitales de 0 = égales à 1 = romaines : V 600→680, A 620→700,
  M 720→880, N 600→680, T 520→600, O 620→760, L/E 420→480), `pointe`, `pointe_evase`, `ecart` ; ° (rond | carré | octogone
  = deux contours à huit pans) et flèches (chevron | plein) : G('arrowright', 0x2192…) etc. dans entaille_recettes.py.
  Vu à l'image : flèches : tête à chevron correcte, pointe plate ; ° rond d'abord trop épais (trou presque fermé) : réduit
  (0,60 W au lieu de 0,72) et agrandi (rg 0,15 H) ; octogone : trou lisible.
  Q3 : première version, la ligne C (plat large) avait un V dont les deux bras ne se rejoignaient plus : REFUSÉ, refait avec
  pointe 0,5 + pointe évasée (sans creux).
- 11:42 — Nuancier : `python3 nuancier.py ../cadrage/images/directions.png "VALMONT Thermes 34 °C"
  "granit=sans:squareness=0.62,xh=520,a=deux-etages,g=simple" "ciseau=calame:a=deux-etages,g=simple"
  "dalle=course:a=deux-etages,g=simple"` -> directions.png. Vu : sans = fût constant, calame = biseaux obliques d'écriture
  (aucun ne ressemble à un ciseau), course = ronds carrés. Sert à justifier la base ; pas posé comme question.
- 11:44 — Regardé aussi n a e g R k s : a à un étage (à passer à deux étages), g à crochet de pinceau, R et k sans évasement
  aux bouts de jambes : pas montré à la personne (images non utilisées, effacées) ; à dessiner au tour suivant.
  Vérifié la forge : build.py n'a ni `onum` ni `tnum` ; `tabular_figures` existe ; espace insécable U+00A0 oui, U+202F non.
- 11:45 — Écrit TOUR-1.md, questions.json (5 questions), `python3 forge/questionnaire.py cadrage/questions.json
  cadrage/questions.html` -> 5 questions, 1199 ko (images incluses). Outils d'images : cadrage/outils/*.py
  (rangee.py appelle peek.py ; planche_q1/q235/q4 composent les planches) ; styles d'essai dans forge/essai-entaille-*.json.
  Rien de lancé comme faire.py ; les fichiers entaille.json / entaille_recettes.py restent dans forge/ pour la suite.
  Difficulté principale : la forge n'a pas de trait à largeur variable pour les capitales/fûts : j'ai dû écrire `ciseau()`
  (formes fermées) dans MA copie des recettes ; les contrôles (check.py) n'ont pas été lancés (les `forme` ne sont pas
  contrôlées comme des traits) : à voir au dessin.
- 11:52 — RELANCE (retour de l'orchestrateur, 4 points). Faits :
  (1) Q2 réduite au seul flanc (courbe | pans droits) : le creux léger est décidé (cahier : « légèrement concaves »). Q3 pointes
  supprimée (image gardée : images/ecarte-pointes.png) ; plat moyen et M ~3° écrits dans la fiche et la charte. Questions
  renumérotées : Q3 = ° et flèches (images/q3-signes.png), Q4 = capitales (images/q4-capitales.png) ; images régénérées avec les
  nouveaux titres.
  (2) h « à tête en biais » : vérifié sur le contour (flat(g.curves[0]) du h, weight 92, styles c0 et c1) : les deux coins du haut
  sont à (-12,5 ; 740,0) et (104,5 ; 740,0) : symétrique, pas de biais ; le creux (733,6 au centre) est symétrique aussi. Écrit
  dans la charte. En cherchant, j'ai trouvé un vrai défaut : à l'épaule de n h m, le jambage droit (ciseau) commençait 30 u trop
  haut (marche de ~2 u sur le flanc droit) -> départ à yj+3 ; et le haut du jambage, bout CACHÉ, gardait un creux de coupe
  par défaut qui laissait une fente blanche (vue sur les polices construites : trait blanc à l'épaule de h, m) -> `ciseau`
  ne creuse plus un bout non évasé (cd = 0 par défaut).
  (3) Essai en petit refait avec de VRAIES polices construites : `python3 build.py essai-entaille-<e0|e1|e2|e3|c1|c1d>.json
  out_<…>` (build seul : ~18 s chacune, 5 masters, 161 glyphes ; ce n'est pas faire.py) puis rendu PIL (cadrage/outils/
  planche_police.py, qui s'appuie sur epreuve.police/axes). Lignes : « Hammam · Rückzugsraum · Mélèze · minimum », « Bassin
  extérieur · Cabine 12 », « 34 °C · Bassin extérieur → 07:00–22:00 » (Regular et Medium, 18 px). Vu : les accents (assemblés
  à la construction), le · et la flèche → sont bien là ; la ligne tient sur une seule ligne ; aucun signe ne manque. Les
  chiffres, le · et les accents sont ceux de la base (brosse), pas encore ciselés : dit dans la page. Vu aussi : plus de fente
  blanche à l'épaule du h et du m après correction.
  (4) Nouvelle Q5 sans image : le ß (suisse « ss »). Page régénérée : `python3 forge/questionnaire.py cadrage/questions.json
  cadrage/questions.html` -> 5 questions, 709 ko. q2-coupe.png (gros plan du pied H et n, courbe | pans droits) regardée :
  la différence se voit (flanc en arc / flanc droit puis pan).
- 12:50 — DESSIN (réponses de la personne reçues : S-Q1 C net, S-Q2 B pans droits, S-Q3 B ° carré, S-Q4 A régulières, S-Q5 oui ß, S-OK
  « V, A, M trop comme détachées » ; flèches : pas de réponse -> chevron ouvert à pointe plate, décidé et dit ; nom : Entaille).
  Écrit cadrage/DESSIN.md (fiche + charte + chaque réponse citée et ce qu'elle change).
  Style final : entaille.json (evase 0,30 ; concave 0,07 ; evase_forme droit ; pointe 0,5 ; ecart 0,06 ; romain 0 ; degre carre ;
  fleche chevron ; weights 300:58 350:68 400:78 450:88 500:98 ; tabular_figures ; variantes a deux-etages, l pied ; brush_max 1,45).
  Faire : `python3 faire.py entaille.json` a d'abord donné 22 alertes (CONFUSION l/I, CONTRASTE o O 0 : délié attendu 0,46 W alors que
  thin_k = 0,78 -> C.H/HC suivent thin_k ; PINCEAU : brush_max ; TRAIT : fins de courbe : `lie='01'` aux départs/arrivées
  jointes).
- 13:00 — Jonctions (S-OK) : cause trouvée : à pointe=0,5 le bord bas de chaque bras tombait exactement sur le bord de l'autre :
  une couture (arête commune, filet clair à l'antialiasing) -> les bras ne se « fondaient » pas. Réponse : `pointe()` (V A
  v w W, M inférieur) : deux bras à bouts coupés à l'horizontale sur un plat + `apex_plug` : une pièce rectangulaire qui recouvre la
  couture, arrêtée à 2 u sous le croisement des flancs intérieurs (calculé par line_x) : un seul plat, sans fente ni décrochement.
  Pour toute la famille (règle 42) : V A M W v w (pointe), N X x (tenus aux deux bouts, bouts cachés dans les fûts), Y y K k z Z 7 4
  (bras joints sur l'axe du trait rencontré : coupe le long de l'axe, `le_long` marqué 'joint'), circonflexe (chevron + pièce).
  Vu : peek V A M W (_c2) : les quatre pointes sont pleines et plates ; pas de fente.
- 13:10 — Courbes : fins ouvertes (a c e g j r s t f ß C G S J 2 3 5 6 9 parenthèses) = `flowd` : la courbe finit par une
  queue droite évasée à pans droits (`trapeze`) coupée net, creux léger ; crochets (f g j t J l) : tête de fût ciselée + virage +
  queue. Fûts : `shu` -> `ciseau`. Point = carré droit. Virgule = carré + queue à pans droits. ° carré. Guillemets : deux bras
  ciselés qui se rejoignent sur un plat vertical.
  Onum : `FONCTIONS = {"onum": [...]}` ; dix `*.onum` dessinés par la même fonction `figures(SFX, ON)` : 0 1 2 à la hauteur d'x
  (H = X), 6 8 qui montent (H = cap), 3 4 5 7 9 qui descendent jusqu'à dsc/2 (translation `g.pre`, cibles du calage mises à
  dsc/2 : repère exact). Alerte POINTE sur two.onum (courbe qui fait S, le chiffre étant plus bas) : corrigée en ajoutant un nœud
  de panse et en inclinant le départ de la diagonale ; le nœud intermédiaire du 2 est supprimé.
  Ligatures et bout taillé de la base : retirés (LIGATURES = [], CONTEXTUELLES = []).
- 13:20 — `faire.py entaille.json` : LIVRABLE (0 alerte, 62 lettres redessinées). Reste à regarder les épreuves.
- 13:26 — Regardé l'épreuve en grand (epreuve.png, _big1 à _big3 : VALMONT, Thermes, alphabet minuscule Light/Medium) et la planche de
  cohérence : famille cohérente. Défauts vus et corrigés : (1) E F B D : encoche au coin tête/barre et au pied (fût évasé sous une barre
  ou une panse) -> tête et pied carrés quand le fût porte une barre (écart écrit dans la charte) ; (2) capitales collées (VALMONT, MO NT)
  -> sidebearings capitales +20 ; (3) M lourd -> M plus large (770) et diagonales intérieures à 0,88 ; (4) mots collés après t et l ->
  espace 330+0,2 W, pied du t 0,46 X, pied du l 0,40 X. Chiffres elzéviriens vus en peek (_d2) : 3 5 9 déformés au premier essai
  (g.pre qui écrase les directions) -> refaits par hauteur locale H + translation, cibles du calage à dsc/2.
- 13:30 — Critères : planche_criteres.py (planches à partir de la police CONSTRUITE) -> critere-1..4, mots-tests, jeu-de-caracteres.
  Vu chaque image : critère 1 (VALMONT espacé 0,20 em : V A M pointes jointes, pas de retouche), 2 (texte 10 pt / 16 px comparé à
  DejaVu Sans : lisible mais un cran en dessous, dit), 3 (HhnTEI à 330 px puis 13,3 / 16 / 24 px : évasement visible en grand, invisible
  en petit), 4 (34 °C · Bassin extérieur → 07:00–22:00 tient sur une ligne de 16 à 90 px ; onum en dessous). Vérifié par fontTools :
  ß, ← → ↑ ↓, ä ö ü, €, CHF présents ; axe wght 300-500 ; feature onum (10 glyphes) ; 165 glyphes. `check.py --limite` : fût max 142 u,
  Medium à 98 u.
- 13:35 — Livraison : livraison/{Entaille[wght].ttf, .woff2, sources/, RAPPORT.md, images/}. DESSIN.md complété.
- 13:36 — RELANCE (retour de l'orchestrateur : M haut gauche/droite, N bas droite, règle 42 sur toutes les jonctions diagonale/fût, marge du
  critère 1). Vu en grand à 300 et 500 (peek M N, Y K k y 4 7 Z, V A M W v w) : (1) M : la diagonale s'accrochait sur le flanc du fût, le haut du
  fût évasé dépassait seul (cran) ; (2) N : éperon en bas à droite (diagonale coupée à plat qui dépassait à gauche du fût) + petit cran en haut
  à gauche. Cause commune : un bout de diagonale JOINT coupé à l'horizontale a ses coins hors du fût. Corrections : le fût qui porte la diagonale
  garde un coin CARRÉ (écart écrit dans la charte, comme E F B D) ; la diagonale entre dans le flanc du fût par une coupe VERTICALE (N : sur le flanc,
  bords haut et bas sur les lignes de capitale et de base) ou le long du flanc incliné du fût (M : coupe `('d', …)`, M a ses jambages écartés) :
  un seul sommet et un seul pied, sans cran ni pointe. Règle 42 : par défaut, tout bout joint d'une diagonale est maintenant coupé verticalement sur
  l'axe du fût rejoint (K k y Y 4 : rien ne dépasse), ou le long de l'axe du trait rejoint (z Z 7 : coupe horizontale dans la barre ; le Z avait des
  pointes hors des barres : corrigé). Y : les deux bras se croisent de 0,12 fût au lieu de s'arrêter côte à côte (une fente). Pièce de pointe
  (V A W v w, M inférieur, circonflexe) : triangle dont le sommet est le croisement des flancs intérieurs, au lieu d'un rectangle : le creux garde sa
  pointe (le rectangle laissait une petite marche). Le 1 : son drapeau finissait en coupe verticale qui dépassait la hauteur de capitale (REPÈRE
  705) : coupe horizontale cachée. critere-1-valmont.png : marge haute ajoutée (haut de page à 300 px, image 920 px).
  `python3 faire.py entaille.json` : une alerte REPÈRE (one) trouvée, corrigée ; LIVRABLE. livraison/ mise à jour (ttf, woff2, sources, coherence,
  critères).
