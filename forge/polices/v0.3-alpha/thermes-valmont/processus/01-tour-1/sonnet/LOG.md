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
