"""aide.py — se repérer dans la forge sans tout lire.

    python3 aide.py                              ce message, les guides, les commandes
    python3 aide.py reglages <style.json>        chaque réglage du style : sa valeur, ce qu'il change, sa plage sûre
    python3 aide.py recette <style.json> <glyphe> [autres glyphes]
                                                 le code qui dessine une lettre (nom de glyphe : n, a, A, two, comma,
                                                 eacute...) avec les variables dont il dépend
    python3 aide.py outils <style.json>          les fonctions de dessin disponibles dans les recettes de ce style
    python3 aide.py glyphes <style.json>         la liste des glyphes et leur casse, ceux qui n'ont pas de code Unicode,
                                                 et les substitutions déclarées (ligatures, variantes contextuelles)
    python3 aide.py variantes <style.json>       les lettres qui existent en plusieurs formes (a, g, y, l, I, 0, 7) :
                                                 leurs noms, leur description, celle que le style a choisie

Les recettes d'un style sont dans le module nommé par "recipes" dans le .json (glyphs.py si absent ; sans_humaniste.py ou
sans_grotesque.py si le style choisit ce "squelette").
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import importlib, inspect, json, os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))

# clé -> (ce que ça change, plage sûre / conseil, recettes concernées : * = toutes)
REGLAGES = {
    'family': ("nom de la police (aussi le nom des fichiers)", "pas de nom de marque existante ni de police existante", '*'),
    'brief': ("le projet, l'usage, et les 3 à 5 signatures de la police", "à écrire avant de dessiner", '*'),
    'base_de': ("la base d'où vient le style (posé par nouveau.py)", "ne pas changer", '*'),
    'mots': ("ce que la police devra écrire : le nom du projet tel qu'il s'écrira, un titre ou une ligne type",
             "une liste de 2 ou 3 textes courts ; faire.py vérifie que la police a tous leurs caractères et les met en tête de l'épreuve", '*'),
    'nom_demande': ("le client a demandé que la police porte le nom du projet", "true seulement dans ce cas ; sinon la police a un nom à elle", '*'),
    'variantes': ("la forme choisie pour les lettres qui en ont plusieurs : {lettre: nom de la forme}, par exemple {\"a\": \"un-etage\"}",
                  "les noms que donne `python3 aide.py variantes <style>.json` ; sans la clé, chaque lettre garde la forme par défaut "
                  "de ses recettes. Un choix de style, le même à toutes les graisses", '*'),
    'usage': ("à quoi sert la police : \"texte\" (lecture courante, interface, petits corps) ou \"titrage\" (enseigne, affiche)",
              "à décider d'après le brief ; \"texte\" active le contrôle CONFUSION (l, I, 1 et 0, O distincts)", '*'),
    'recipes': ("module des recettes (le fichier .py qui dessine les lettres)", "posé par nouveau.py", '*'),
    'xh': ("hauteur d'x (hauteur des minuscules), en unités sur 1000", "texte 480-540, titrage 440-540 ; plus haut = plus lisible en petit, plus bas = plus élégant", '*'),
    'cap': ("hauteur des capitales", "680-730 ; garder cap > xh + 150", '*'),
    'asc': ("hauteur des ascendantes (b d h k l)", "de cap à cap + 80 (au-delà, l'interligne devient difficile)", '*'),
    'dsc': ("profondeur des descendantes (g j p q y), négatif", "-180 à -240", '*'),
    'ov': ("dépassement des rondes au-delà des repères, en part de la hauteur", "0.012-0.022 ; ne pas mettre 0 : un o posé pile sur la ligne paraît plus petit qu'un n", '*'),
    'cap_ratio': ("épaisseur du trait des capitales / celui des minuscules ; base modulaire : 1.0 (le même module partout)", "1.0-1.10", 'glyphs serif garalde course trame attachee'),
    'w_ref': ("épaisseur de trait à laquelle les cotes des recettes ont été réglées", "ne pas changer : toutes les formules en dépendent", '*'),
    'weights': ("les graisses : {valeur wght: épaisseur du fût en unités}. Chaque entrée est un master. Base modulaire : le côté du "
                "MODULE, du plus maigre (sous la cellule : des modules séparés) au plus gras (au-dessus : des traits pleins)",
                "5 entrées bien réparties ; la plus grasse sous la limite donnée par `check.py style.json --limite` (quelques secondes)", '*'),
    'default_wght': ("la graisse par défaut (doit être une des clés de weights)", "une des clés de weights, obligatoirement (un master) : 400 pour du texte, la clé la plus proche de 600-700 pour un titrage", '*'),
    'slant_max': ("pente maximale en degrés (0 = pas d'axe de pente)", "0 ou 8-14 ; vérifié sur sans et course-titre seulement. L'axe est DROIT par défaut : la pente se choisit à l'usage (font-variation-settings: 'slnt' -12)", 'glyphs course'),
    'slant_mid': ("ajoute un master à mi-pente (traits épais + pente)", "true dès que la fidélité dépasse 2,5 u en penché", 'glyphs course'),
    'squareness': ("rondeur des panses des minuscules : 0.5523 = cercle, plus haut = plus carré", "0.55-0.66", 'glyphs attachee'),
    'squareness_uc': ("idem pour les capitales", "un peu moins que squareness", 'glyphs attachee'),
    'roundness': ("rondeur des panses : 0.5523 = ellipse, 0.72+ = rond carré", "serif 0.58-0.68 ; course 0.66-0.80 ; pinceau et calame 0.56-0.64", 'serif garalde course encre roseau'),
    'roundness_uc': ("idem pour les capitales", "un peu moins que roundness", 'serif garalde course encre roseau'),
    'dot': ("taille du point (i, j, ponctuation) en épaisseurs de trait ; base incise : sa largeur en traits (sa hauteur est "
            "celle de sa coupe évasée)", "1.05-1.30 ; base incise 0.85-1.1", 'glyphs incise attachee'),
    'taper': ("amincissement du trait aux jonctions (piège à encre)", "0 = trait pur ; 0.1-0.25 pour une police de petit corps", 'glyphs'),
    'spacing': ("facteur global d'approche (blanc entre les lettres)", "0.9-1.15 ; préférer sb_stem pour régler finement", '*'),
    'spacing_mode': ("'optique' : approche d'un côté = approche d'un fût − blanc que ce côté porte déjà", "laisser 'optique'", '*'),
    'sb_stem': ("approche d'un fût [à la graisse la plus maigre, à la plus grasse], en unités ; base attachée : celle d'un fût "
                "de MINUSCULE (les capitales ont sb_stem_uc), qui ne règle que la lettre seule — entre deux lettres liées, "
                "c'est blanc_lie", "texte 70-85 → 55-65 ; titrage 55-65 → 38-48 ; le gras doit être plus serré",
                'glyphs course attachee'),
    'sb_round': ("approche d'une ronde, en part de celle d'un fût [maigre, gras]", "0.55-0.70", 'course'),
    'sb_depth': ("profondeur jusqu'où le blanc d'un côté ouvert est compté, en part de la hauteur d'x", "0.14-0.20", '*'),
    'sb_depth_fig': ("la même pour les chiffres, en part de sb_depth", "0.55-0.6 : dates et prix gardent un rythme régulier", '*'),
    'sb_overhang': ("poids de ce qui déborde hors de la bande (crochet du j, goutte du f)", "0.35-1.0", '*'),
    'tabular_figures': ("chiffres tabulaires : les dix chiffres ont la même chasse et ne sont pas crénés",
                        "true pour une interface, des tableaux, des heures, des prix, des altitudes ; false (défaut) pour du titrage", '*'),
    'sb_flanc': ("blanc qu'un côté plein (panse, fût) garde devant lui, en fûts : deux flancs voisins ne se collent pas en gras", "0.25", '*'),
    'kern_tip': ("part de kern_floor qui vaut quand un simple bout (pied de t, bras de r, pointe de v) avance vers la voisine", "0.5 ; 1.0 = même distance pour tout", '*'),
    'kern_ouvert_droit': ("lettres dont le côté droit porte du blanc et que le crénage peut resserrer (en plus de r f k v w x y)", "\"t z c e E C Z\"", '*'),
    'sb_min': ("plancher d'approche pour TOUS les côtés, en parts de l'approche d'un fût", "à éviter : préférer sb_flanc, qui laisse les bouts s'emboîter", '*'),
    'kern_open': ("le crénage peut aussi ÉCARTER une paire qui se touche", "laisser true", '*'),
    'kern_floor': ("distance minimale d'encre à encre entre deux flancs, en fûts (la boîte de contact)", "0.5 ; 0.05 pour un sérif (ses empattements se frôlent)", '*'),
    'kern_strength': ("part du blanc en trop que le crénage retire (T, V, Y, A...)", "0.6-0.85", '*'),
    'hole_min': ("épaisseur minimale d'un trou, en traits (contrôle CONTRE-FORME)", "0.3-0.45", '*'),
    'aperture_min': ("ouverture minimale (c, e, a, s...), en traits", "0.22-0.40", '*'),
    'jeu_absent': ("caractères du jeu commun que la police n'a volontairement pas (une chaîne : \"°·\")", "à éviter : une police livrée a le jeu complet", '*'),
    'signes_trait': ("plein minimal des tirets, + = − /, guillemets, degré et accents, en parts du fût (contrôle SIGNES, règle 52)",
                     "0.6 (défaut) ; plus bas seulement si la plume de la police fait ses signes plus légers (calame, pinceau)", '*'),
    'sb_rythme': ("rythme des côtés : [lo, hi, k] — un côté plus lâche que hi × n n (ou plus serré que lo) est ramené de la part "
                  "k de son écart, mesuré comme rythme.py (build.rythme_des_cotes)", "[0.86, 1.12, 0.7] (défaut) ; false : approches posées à la main (écriture attachée)", '*'),
    'accent_blanc': ("blanc minimal entre un accent et la lettre voisine, en parts du fût (build.degager_accents)", "0.5 (défaut)", '*'),
    'formes_voulues': ("lettres dont la forme sort volontairement de l'ordinaire : {glyphe: raison} (barre interrompue, o ouvert)",
                       "déclarer chaque lettre, avec sa raison ; le contrôle FORME ne les juge plus", '*'),
    'reference_ttf': ("police de référence dont on garde la CHARPENTE (contrôle RÉFÉRENCE)", "chemin relatif ; seulement si le brief nomme une police", '*'),
    'reference_ecarts': ("écarts voulus à la référence : {caractère: raison}", "déclarer chaque écart voulu, par caractère (\"=\", \"%\")", '*'),
    'reference': ("ce qu'est la police de référence, en une phrase (pour mémoire ; c'est reference_ttf qui compte)", "texte libre", '*'),
    'base': ("relevé de proportions d'une police de base (analyse.py --proportions)", "ne pas changer sans refaire le relevé", 'course'),
    'width': ("largeur des lettres par rapport à la base", "0.90 (étroit) à 1.30 (large)", 'course'),
    'cut_angle': ("angle de la coupe en biais au bout des traits horizontaux, en degrés", "0 = coupe droite ; 6-16", 'course'),
    'joint': ("épaisseur du trait au fond d'une jonction courbe/fût, en part du trait", "0.4 (entaille marquée) à 1.0 (aucune)", 'course'),
    'joint_p': ("progressivité du pincement", "laisser 1.0", 'course'),
    'l_tail': ("ancien nom du l à pied — écris plutôt \"variantes\": {\"l\": \"pied\"}", "true pour du texte", 'course'),
    'hair0': ("épaisseur du délié : hair0 + hair_k × plein", "8-20 ; plus haut = moins de contraste, plus lisible en petit", 'serif garalde'),
    'hair_k': ("part du plein ajoutée au délié", "serif 0.04-0.12 ; sérif de texte 0.15-0.25", 'serif garalde'),
    'hair_cap': ("délié des capitales / celui des minuscules", "1.0-1.10", 'serif garalde'),
    'serif0': ("débord d'un empattement : serif0 + serif_k × plein", "serif 20-40 ; sérif de texte 15-25", 'serif garalde'),
    'serif_k': ("part du plein ajoutée au débord", "0.12-0.30", 'serif garalde'),
    'ball0': ("rayon d'une goutte : ball0 + ball_k × plein", "10-18", 'serif garalde'),
    'ball_k': ("part du plein ajoutée au rayon", "0.3-0.5", 'serif garalde'),
    'stress': ("exposant de la loi de largeur des traits à épine de la base serif (S s 2 3 5 ? et les arcs tracés sans deux "
               "ovales) : comment le trait passe du délié au plein entre deux points cardinaux. Ce n'est PAS un angle : l'axe des "
               "rondes de la base serif reste droit ; pour un axe oblique, la base serif-texte et sa clé \"biais\"",
               "1 doux, 2 classique (défaut), 3 abrupt (didone) ; 0 supprime le délié des épines, au-delà de 4 le plein arrive "
               "d'un coup", 'serif'),
    'contrast': ("le style a des pleins et des déliés (active le contrôle CONTRASTE)", "ne pas changer", 'encre garalde'),
    'h_ratio': ("épaisseur des barres horizontales / celle des fûts", "0.5-0.8 ; 1.0 = plus de contraste du tout", 'encre'),
    'rise': ("les barres montent vers la droite de tant de degrés", "0-8", 'encre'),
    'head': ("biais de la tête des fûts, en degrés", "0 (plat) à 30", 'encre'),
    'leg_ratio': ("épaisseur des montées « / » / celle des fûts", "0.55-0.8", 'encre'),
    'diag_bow': ("cambrure des diagonales, en part de leur longueur", "0 (droites) à 0.04", 'encre'),
    'diag_appui': ("le trait s'appuie à un bout des diagonales (20-25 % d'écart)", "true / false", 'encre'),
    'brush_max': ("largeur maximale du pinceau, en fûts", "laisser 1.0", 'encre'),
    'trait_rules': ("active les règles d'équilibre du trait (contrôle TRAIT)", "laisser true", 'encre'),
    'smooth_handles': ("poignées exactes pour les traits de largeur variable", "laisser true", 'encre'),
    'nib_angle': ("angle du bec plat, en degrés", "calame 40-65 ; plus bas = verticales plus fines, horizontales plus épaisses", 'roseau'),
    'nib_flat': ("épaisseur du bec / sa largeur", "0.2-0.4 ; plus haut = moins de contraste", 'roseau'),
    # ------------------------------------------------ base serif-texte (garalde.py) : la plume biaise
    'biais': ("angle de la plume : la contre-forme des rondes penche d'autant (plein vers 2 h et 8 h)", "0-14 ; 0 = axe droit, 11 = garalde, 14 = très penché", 'garalde'),
    'tete': ("pente de la tête en biais des fûts du bas de casse, en degrés", "15-30", 'garalde'),
    'serif_t': ("épaisseur d'un empattement, en part du délié", "0.8-1.2", 'garalde'),
    'conge': ("taille des congés qui raccordent les empattements aux traits", "0.6-1.4 ; 0 n'est pas prévu (prendre la base serif)", 'garalde'),
    # ------------------------------------------------ base attachée (attachee.py) : l'écriture liée, à la plume ronde penchée
    'inclinaison': ("pente de DESSIN en degrés, appliquée au squelette (les traits gardent leur épaisseur) ; l'espacement et "
                    "les ouvertures se mesurent le long de cette pente", "8-14 pour une italique", 'attachee'),
    'pas_n': ("pas des fûts du n, en part de x (plus 0,55 trait) : la largeur des minuscules", "0.44-0.56", 'attachee'),
    'branche': ("hauteur où l'arche (n m h r) naît dans le fût, en part de x", "0.50-0.66 ; plus haut = plus italique", 'attachee'),
    'branche_panse': ("hauteur où la panse de a b d g p q naît dans le fût, en part de x", "0.56-0.72", 'attachee'),
    'sb_stem_uc': ("approche d'un fût de capitale [maigre, gras], quand la sortie des minuscules oblige à régler les deux à part",
                   "[90, 75]-[105, 88]", 'attachee'),
    'blanc_lie': ("écriture liée : le blanc entre deux lettres, de flanc à flanc, en part du blanc intérieur du n ; il fixe la "
                  "place de chaque jonction (l'approche optique ne sert plus entre deux lettres liées)",
                  "0.75-1.0 ; plus petit = plus serré ; mesure : python3 liaisons.py <police>.ttf --rythme \"minimum mariage\"", 'attachee'),
    'creux_rond': ("écriture liée : la profondeur du fond de l'arrondi qui joint deux rondes (après o b p), sous la hauteur d'x, "
                   "en part de x ; la liaison quitte la panse à son épaule et y redescend", "0.10-0.20", 'attachee'),
    'sortie_ronde': ("écriture liée : la direction (en degrés) où finit l'arrondi prolongé d'une ronde qui sort par le bas "
                     "(c e œ æ s) ; plus petit = une sortie plus longue et plus basse, plus loin de la languette du e",
                     "25-40", 'attachee'),
    'marge_bras': ("écriture liée : après un bras (r v w), la marge entre la fin du raccord et le premier trait de la "
                   "lettre suivante, en part de x ; plus petit = « ri », « ra » plus serrés", "0.02-0.08", 'attachee'),
    'epaule': ("écriture liée : la tangente (en degrés sous l'horizontale) où la liaison quitte une ronde et entre dans la "
               "suivante ; plus grand = plus bas sur l'épaule", "35-55", 'attachee'),
    # 'creux' (la profondeur du creux d'une liaison haute, après r v w) : avec la base incise, plus bas — la même clé, un autre sens
    'liaison': ("écriture liée : \"semi\" = semi-liée — seules se lient les lettres dont le geste finit vers la suivante ; les "
                "libres (\"libres\") reçoivent la précédente mais ne sortent pas (relevé sur Telma : chantiers/semi-liee.md)",
                "absent (toutes liées) ou \"semi\" ; police de démonstration : Glycine", 'attachee'),
    'libres': ("écriture semi-liée : les minuscules qui ne sortent pas vers la suivante", "\"g j p q y k x z r s\" (défaut : sous la "
               "ligne, en angle, ou un trait à elles)", 'attachee'),
    'pression': ("plume à pression : la largeur du trait suit sa direction — plein dans la pente, délié loin d'elle (la montée "
                 "des liaisons, les horizontales) ; la part du fût que perd le délié", "0 (trait constant) ; 0.6-0.75 pour un script "
                 "(contraste 2,5 à 4, comme les scripts relevés par courbes.py)", 'attachee'),
    'pression_douceur': ("plume à pression : la pression se LISSE le long du trait (écart-type d'une moyenne gaussienne, en "
                         "part de x) — la largeur passe du plein au délié sans saut, même où le trait tourne vite (règle 65)",
                         "absent (largeur par direction seule) ; 0.07-0.12 (Glycine 0.11)", 'attachee'),
    'pression_noeuds': ("plume à pression : le nombre de nœuds par courbe au milieu d'un trait (trois à ses bouts) — plus il y "
                        "en a, plus le passage du plein au délié est souple ; le même à toutes les graisses (masters "
                        "compatibles)", "3 ; 6 avec \"pression_douceur\" (Glycine)", 'attachee'),
    'pression_noeuds_bouts': ("plume à pression : le nombre de nœuds par courbe au bout d'un trait (à longueurs égales avec "
                              "\"pression_douceur\")", "3 ; 4 pour Glycine", 'attachee'),
    'pression_pente': ("plume à pression : la pente maximale de la largeur (u par unité de longueur de trait) — un plein qui "
                       "va vers un délié s'allège sur la longueur qu'il faut, en tournant (règle 65)", "absent ; 0.9 (Glycine)",
                       'attachee'),
    'au_propre': ("plume à pression lissée : la PASSE AU PROPRE (règle 67) — chaque bord sans vague (son virage réparti là "
                  "où il tournait à l'envers), puis ses courbures raccordées d'un morceau au suivant ; la valeur : l'écart "
                  "permis au bord, en unités", "absent ; 1.0 (Glycine)", 'attachee'),
    'pied_trace': ("plume à pression lissée : le pied en crochet TRACÉ par ses deux bords (règle 67) — dehors un grand "
                   "quart de cercle, dedans un petit, l'épaisseur en découle ; le fût s'arrête net au-dessus, la liaison "
                   "repart du bout", "absent ; true (Glycine)", 'attachee'),
    'saut_max': ("contrôle SAUT : ce qu'une largeur peut gagner (en u) par unité de longueur de trait (règle 65)",
                 "2 (chaque bord à 45° au plus)", 'attachee'),
    'pression_seuil': ("plume à pression : l'écart à la pente (degrés) au-delà duquel le trait est un pur délié — un cosinus "
                       "ÉCRÊTÉ : le plein monte largement vers la pente, le délié reste plat autour de l'horizontale (les "
                       "rondes tombent pile sur leurs repères)", "absent (cos^p) ; 60-65 pour un script (Glycine 62, avec "
                       "\"pression_p\" 1)", 'attachee'),
    'pression_p': ("plume à pression : la vitesse à laquelle le trait s'amincit en s'écartant de la pente (exposant du cosinus)",
                   "3-6 ; laisser 4", 'attachee'),
    'pression_sens': ("plume POINTUE (avec \"pression\") : seul le trait qui DESCEND dans la pente appuie ; le même trait qui "
                      "remonte (la montée d'une liaison, le dos gauche d'une ronde parcourue à l'envers) reste en délié — le o a "
                      "son plein à gauche, son délié à droite, comme une anglaise", "false (plume large : le sens ne compte pas) ; "
                      "true pour une script à la plume pointue (Glycine)", 'attachee'),
    'boucles': ("hampes bouclées : b h k l montent en délié à droite de leur fût, tournent en haut et redescendent en plein — "
                "une contre-forme de plus (check.py l'attend)", "false ; true pour une script (Glycine)", 'attachee'),
    'signes_plein': ("écriture : le trait constant des signes et des accents, en part du plein (les points gardent \"dot\" "
                     "fois le plein) ; une plume pointue appuie fort, au plein entier tirets et accents pèsent",
                     "1 (Liseron) ; 0.65-0.75 pour un script à pression (scripts relevés : tiret 0,4 à 0,7 plein)", 'attachee'),
    'boucle': ("hampes bouclées : la hauteur de la boucle, en part de x", "0.30-0.40 ; laisser 0.34", 'attachee'),
    'ronde': ("la panse du o (et de c e), en part du pas du n", "0.47 (italique, Liseron) ; 0.55-0.62 (script : un o presque aussi "
              "large que haut)", 'attachee'),
    'espace': ("chasse de l'espace entre deux mots, en unités (plus 0,2 trait)", "300-360 ; ESPACE (check.py) dit s'il faut l'élargir", 'attachee'),
    # ------------------------------------------------ base incise (incise.py, profil.py) : le trait incisé
    'evase': ("évasement du trait incisé : un trait droit plus fin au milieu, évasé vers ses bouts libres ; 0 = trait constant",
              "0.3-0.7 pour du texte et des titres ; 1 = fort (affiche) ; l'évasement se voit en grand et disparaît en petit", 'incise'),
    'evase_taille': ("de combien le milieu d'un trait droit s'amincit (part du trait, à évasement 1)",
                     "laisser 0.15 : avec evase_bout = 2 × evase_taille, la graisse moyenne ne bouge pas", 'incise'),
    'evase_bout': ("de combien un bout libre s'élargit (part du trait, à évasement 1)", "0.2-0.4", 'incise'),
    'evase_angle': ("sur combien de degrés de son tournant le bout d'une courbe s'évase (sa naissance : le double)", "20-40", 'incise'),
    'evase_p': ("forme de l'évasement : 2 = trompe régulière, plus haut = concentré près du bout", "1.5-3", 'incise'),
    'evase_dedans': ("part de l'évasement du côté creux d'une courbe", "0.3-0.6 ; plus haut fait une lèvre au bout des crochets (j t f)", 'incise'),
    'creux': ("base incise : la flèche de la coupe d'un bout libre, en part de sa largeur. Base attachée (écriture liée) : "
              "la profondeur du creux d'une liaison haute après un bras (r v w), sous la hauteur d'x, en part de x",
              "incise : 0 (coupe droite) à 0.1 ; attachée : 0.04-0.10", 'incise attachee'),
    # ------------------------------------------------ base modulaire (modulaire.py, trame.py) : un module par case
    'cellule': ("base modulaire : le pas de la grille, en unités (le côté d'une case, la hauteur d'un rang). Avec \"chasse_fixe\" : "
                "la largeur de la cellule de chaque caractère", "modulaire 80-110 (xh, cap, asc, dsc en sont des multiples) ; "
                "chasse fixe 600 (l'usage), 550-700, seulement avec chasse_fixe", 'trame *'),
    'proportion': ("largeur d'une case / sa hauteur ; le module suit la case (base modulaire)", "0.75-1.0 ; au-dessus de 1, les horizontales s'amincissent", 'trame'),
    'module': ("la forme du module : carre, rond (des points en maigre), arrondi (base modulaire)", "carre, rond ou arrondi", 'trame'),
    'arrondi': ("arrondi des coins de jonction [au plus maigre, au plus gras], en part du demi-module (base modulaire)",
                "0-1 en maigre ; 0 au plus gras, sinon les modules ne se soudent pas", 'trame'),
    'arrondi_bouts': ("arrondi des coins libres (bouts des traits, coins des rondes), à toutes les graisses (base modulaire)", "0 (vif) à 1 (rond)", 'trame'),
    # ------------------------------------------------ la charpente de la base sans (squelettes.py)
    'squelette': ("la charpente des lettres de la base sans, sur le même outil : \"geometrique\" (défaut), \"humaniste\" "
                  "(ovales tendus, ouvertures larges, arches en biais, a deux étages, g ouvert, largeurs variées) ou "
                  "\"grotesque\" (ouvertures fermées, courbes coupées à l'horizontale, largeurs régulières, G à éperon, a à queue)",
                  "un choix de DA, à décider avant les signatures ; pour redessiner sur une charpente : nouveau.py sans-humaniste / "
                  "sans-grotesque (une copie de glyphs.py ne change pas de charpente)", 'glyphs sans_humaniste sans_grotesque'),
    # ------------------------------------------------ les options du moteur (opt_*.py) : un réglage, pas un dessin
    'bouts': ("la fin des traits : \"plats\" (ceux de la base) ou \"ronds\" (la pointe ronde : demi-cercle de rayon w/2, "
              "angle extérieur rond, point = empreinte de la pointe, virgule = un arc de la même pointe)",
              "\"plats\" (défaut) ou \"ronds\" ; toute la famille, signes compris ; bases sans, course, course-titre", 'glyphs course'),
    'empattements': ("des empattements égyptiens (mécane) sur chaque fût et diagonale d'une lettre ou d'un chiffre qui finit "
                     "libre sur un repère", "\"aucun\" (défaut) ou \"egyptiens\" ; ni sur les pointes, ni sur les signes", 'glyphs course'),
    'empattements_epaisseur': ("épaisseur d'un empattement égyptien, en part du fût", "0.7-1.0 (défaut 0.85)", 'glyphs course'),
    'empattements_debord': ("débord d'un empattement vers l'extérieur [au plus maigre, au plus gras], en unités ; vers une "
                            "contre-forme : 0,7 de cela", "défaut [0.11 x, 0.08 x], jamais moins de 0,36 fût au plus gras ; le gras plus "
                            "court, sinon les lettres s'écartent", 'glyphs course'),
    'empattements_conge': ("un congé entre le trait et l'empattement, en part de ce qui reste de l'empattement sur sa face ; "
                           "seulement dans les angles droits ou obtus", "0 (angle vif, défaut) ; 0.4-0.6 = congé léger", 'glyphs course'),
    'chasse_fixe': ("police à chasse fixe (code, terminal, tableaux) : toutes les chasses égales, aucun crénage, formes "
                    "de code pour les lettres étroites, signes | [ ] { } < > \\ _ ~ ^ * $", "true ou absent ; bases sans, course, course-titre", '*'),
}


def module(P):
    sys.path.insert(0, ICI)
    return importlib.import_module(_mod(P))


def _mod(P):
    import squelettes                                   # "squelette" : glyphs.py passe la main à une autre charpente
    return squelettes.module_du_style(P)


def reglages(path):
    P = json.load(open(path, encoding='utf-8')); mod = _mod(P)
    src = open(os.path.join(ICI, mod+'.py'), encoding='utf-8').read()
    lus = set(re.findall(r"P\.get\('([a-zA-Z_0-9]+)'", src)) | set(re.findall(r"P\['([a-zA-Z_0-9]+)'\]", src))
    if re.search(r"^VARIANTES\s*=", src, re.M): lus.add('variantes')      # lu par variantes.acces, pas par P.get
    if mod in ('glyphs', 'course') or "class Glyph" in src:               # lues par opt_terminaisons.py, pas par les recettes
        lus |= {'bouts', 'empattements'}
    if mod in ('glyphs', 'sans_humaniste', 'sans_grotesque'): lus.add('squelette')      # lue par squelettes.py
    print(f"Style {os.path.basename(path)} — recettes : {mod}.py")
    print("Les plages sont des CONSEILS (lisibilité, équilibre), pas des limites techniques : tu peux en sortir si le brief\n"
          "le demande, les contrôles diront si quelque chose casse. À respecter tels quels : « ne pas changer », « laisser ».\n")
    for k, v in P.items():
        d = REGLAGES.get(k)
        vs = json.dumps(v, ensure_ascii=False); vs = vs if len(vs) < 60 else vs[:57]+'…'
        if d: print(f"  {k:16s} = {vs}\n  {'':16s}   {d[0]}\n  {'':16s}   plage : {d[1]}\n")
        else: print(f"  {k:16s} = {vs}\n  {'':16s}   (réglage non documenté : chercher '{k}' dans {mod}.py)\n")
    autres = sorted(k for k in lus if k not in P and k in REGLAGES)
    if autres:
        print("Réglages que ces recettes lisent et que le style ne fixe pas (valeur par défaut du code) :")
        for k in autres: print(f"  {k:16s} {REGLAGES[k][0]} — plage : {REGLAGES[k][1]}")


def _bloc(lines, i):
    """Le bloc d'une recette : de la ligne qui crée le glyphe jusqu'à la création du glyphe suivant."""
    creation = re.compile(r"^\s*(?:g\s*=\s*)?(?:G|fig|pun|C\.glyph)\(")
    ind = len(lines[i])-len(lines[i].lstrip()); j = i+1
    while j < len(lines) and not creation.match(lines[j]) and not re.match(r"^\s*# [=\-]{6,}", lines[j]) \
            and not re.match(r"^(?:def|class) ", lines[j]):
        l = lines[j]; meme = l.strip() and len(l)-len(l.lstrip()) == ind
        if l.strip() and len(l)-len(l.lstrip()) < ind: break            # on sort de la branche (if / else d'une variante) ou de la fonction
        # une fonction ou un commentaire de section au même retrait, après une ligne vide : la recette est finie
        if meme and (l.lstrip().startswith('def ') or (l.lstrip().startswith('#') and not lines[j-1].strip())): break
        j += 1
    return j


def recette(path, noms):
    P = json.load(open(path, encoding='utf-8')); mod = _mod(P)
    fichier = os.path.join(ICI, mod+'.py'); lines = open(fichier, encoding='utf-8').read().split('\n')
    par_code = {}
    if any(len(n) == 1 and not n.isalpha() for n in noms):          # « 2 », « ? » : on accepte le caractère pour le nom
        try:
            M = module(P); gl = M.build_glyphs(M.Ctx(P, P['weights'][str(P['default_wght'])], 0.0))
            par_code = {u: n for n, g in gl.items() for u in g.uni}
        except Exception: pass
    VAR = re.search(r"^VARIANTES\s*=", '\n'.join(lines), re.M) and getattr(module(P), 'VARIANTES', {}) or {}
    for nom in noms:
        if len(nom) == 1 and ord(nom) in par_code and par_code[ord(nom)] != nom:
            print(f"(« {nom} » est le glyphe {par_code[ord(nom)]})"); nom = par_code[ord(nom)]
        pat = re.compile(r"(?:G|fig|pun|C\.glyph)\(\s*'"+re.escape(nom)+r"'")
        hits = [i for i, l in enumerate(lines) if pat.search(l)]
        if nom in VAR and hits:                                   # une lettre à variantes : une branche par forme
            d0 = next(iter(VAR[nom])); dem = P.get('variantes', {}); choix = dem.get(nom, d0) if isinstance(dem, dict) else d0
            print(f"\n── {nom} : {len(VAR[nom])} formes dans ces recettes (VARIANTES) — "
                  + ', '.join(n + (' (défaut)' if n == d0 else '') for n in VAR[nom])
                  + f". Ce style choisit : {choix}.\n   Chaque bloc ci-dessous est une branche de « if var('{nom}') » ; "
                  f"pour changer de forme : python3 aide.py variantes {os.path.basename(path)}")
        if not hits:
            boucle = [i for i, l in enumerate(lines) if re.search(r"\(\s*['\"]"+re.escape(nom)+r"['\"]\s*,", l) and re.match(r"^\s*for ", l)]
            if not boucle:                                # tuple sur une ligne de suite de la boucle
                for i, l in enumerate(lines):
                    if re.search(r"\(\s*['\"]"+re.escape(nom)+r"['\"]\s*,\s*0x", l):
                        b = i
                        while b >= 0 and not re.match(r"^\s*for ", lines[b]): b -= 1
                        if b >= 0 and i-b <= 4: boucle = [b]; break
            if not boucle:
                print(f"\n── {nom} : pas de ligne « G('{nom}', ...) » dans {mod}.py. C'est peut-être un glyphe composé (lettre + accent, "
                      f"assemblé à la construction) : python3 aide.py glyphes {os.path.basename(path)}")
                continue
            i = boucle[0]; ind = len(lines[i])-len(lines[i].lstrip()); j = i+1
            while j < len(lines) and (not lines[j].strip() or len(lines[j])-len(lines[j].lstrip()) > ind
                                      or lines[j].lstrip().startswith(('(', ')'))): j += 1
            bloc = lines[i:j]
            while bloc and not bloc[-1].strip(): bloc.pop()
            print(f"\n── {nom} — {mod}.py, lignes {i+1} à {i+len(bloc)} : défini dans une BOUCLE " + '─'*12)
            print("  (la même recette dessine plusieurs glyphes : la changer les change tous. Pour n'en changer qu'un, ajoute un test\n"
                  f"   sur son nom dans la boucle — « if name == '{nom}': ... » avec le nom de variable de la boucle — ou sors-le de la boucle.)")
            for k, l in enumerate(bloc): print(f"{i+1+k:4d}  {l}")
            continue
        for i in hits:
            j = _bloc(lines, i)
            if nom in VAR:                                        # remonter à l'en-tête de la branche (if var(...) / else)
                ind = len(lines[i])-len(lines[i].lstrip()); b = i-1
                while b >= 0 and (not lines[b].strip() or len(lines[b])-len(lines[b].lstrip()) >= ind): b -= 1
                if b >= 0 and re.match(r"\s*(?:(?:if|elif)\s+var\(|else\s*:)", lines[b]): i = b
            bloc = lines[i:j]
            while bloc and not bloc[-1].strip(): bloc.pop()
            print(f"\n── {nom} — {mod}.py, lignes {i+1} à {i+len(bloc)} " + '─'*30)
            for k, l in enumerate(bloc): print(f"{i+1+k:4d}  {l}")
            ids = set(re.findall(r"\b([A-Za-z_][A-Za-z_0-9]*)\b", '\n'.join(bloc)))
            deps = []
            for name in sorted(ids):
                if len(name) < 2 or name in ('for', 'in', 'if', 'else', 'lambda', 'def', 'return', 'and', 'or', 'not'): continue
                # dernière définition de la variable ou de la fonction AVANT le bloc
                for b in range(i-1, -1, -1):
                    l = lines[b]
                    if re.match(r"^\s*def "+re.escape(name)+r"\(", l) or \
                            re.search(r"(?:^|;)\s*(?:[\w.]+\s*,\s*)*"+re.escape(name)+r"\s*(?:,\s*[\w.]+\s*)*=[^=]", l):
                        deps.append((b+1, l.strip()[:150])); break
            if deps:
                print("  dépend de (dernière définition avant la recette) :")
                for b, l in sorted(set(deps)): print(f"  {b:4d}  {l}")


def outils(path):
    P = json.load(open(path, encoding='utf-8')); mod = _mod(P)
    src = open(os.path.join(ICI, mod+'.py'), encoding='utf-8').read().split('\n')
    print(f"Fonctions de dessin locales à {mod}.py (définies dans build_glyphs) :\n")
    for i, l in enumerate(src):
        m = re.match(r"^\s{4,8}def (\w+)\((.*?)\):", l)
        if m and not m.group(1).startswith('_') and m.group(1) != 'trace':
            doc = ''
            if i+1 < len(src) and '"""' in src[i+1]: doc = src[i+1].strip().strip('"').split('. ')[0]
            elif '#' in l: doc = l.split('#', 1)[1].strip()
            print(f"  {m.group(1)}({m.group(2)[:70]})  l.{i+1}\n      {doc[:160]}" if doc else f"  {m.group(1)}({m.group(2)[:70]})  l.{i+1}")
    M = module(P)
    C = M.Ctx(P, list(P['weights'].values())[0], 0.0); g = C.glyph('_aide')
    print(f"\nMéthodes d'un glyphe (g.xxx) — {type(g).__module__}.{type(g).__name__} :\n")
    for name, fn in inspect.getmembers(type(g), predicate=inspect.isfunction):
        if name.startswith('_'): continue
        doc = (inspect.getdoc(fn) or '').split('\n')[0]
        try: sig = str(inspect.signature(fn)).replace('(self, ', '(').replace('(self)', '()')
        except (TypeError, ValueError): sig = '(...)'
        print(f"  g.{name}{sig[:90]}\n      {doc[:170]}" if doc else f"  g.{name}{sig[:90]}")


def glyphes(path):
    P = json.load(open(path, encoding='utf-8')); M = module(P)
    C = M.Ctx(P, P['weights'][str(P['default_wght'])], 0.0); gl = M.build_glyphs(C)
    par = {}
    for n, g in gl.items(): par.setdefault(g.case, []).append(n)
    for c, ns in par.items(): print(f"{c:5s} ({len(ns)}) : {' '.join(ns)}")
    comp = getattr(M, 'COMPOSITES', None)
    if comp:
        noms = [c if isinstance(c, str) else c[0] for c in comp]
        print(f"\ncomposés (lettre + accent, assemblés par build.py : on ne les dessine pas) : {len(noms)} — {' '.join(noms)}")
    # Les glyphes sans code Unicode : on ne peut pas les taper. Les uns servent à assembler (accents des capitales,
    # .notdef) ; les autres sont posés par la police à la place d'autres glyphes (ligatures, variantes contextuelles).
    import build as B
    sans = [n for n, g in gl.items() if not g.uni]
    lig, ctx = B.substitutions(P)
    ap = B.apres(P)
    arrivee = {d for _, d in lig} | {d for _, _, d in ctx} | {d for _, _, d in ap}
    if sans:
        autres = [n for n in sans if n not in arrivee]
        print(f"\nsans code Unicode (on ne les tape pas) : {len(sans)}"
              + (f" — pièces d'assemblage : {' '.join(autres)}" if autres else '')
              + (f" — posés par substitution : {' '.join(n for n in sans if n in arrivee)}" if arrivee else ''))
    if ap:
        print("\nvariantes posées APRÈS une lettre (APRES, feature calt) :")
        for src, dr, dst in ap: print(f"    {src} → {dst} après une de ces {len(dr)} lettres : {' '.join(dr[:8])} …")
    if lig or ctx:
        print(f"\nsubstitutions déclarées par {P.get('recipes', 'glyphs')}.py (guides/10-joints-et-variantes-contextuelles.md) : "
              f"{len(lig)} ligature(s), {len(ctx)} variante(s) contextuelle(s)")
        if lig:
            print("  ligatures (feature liga) — cette suite de lettres devient ce glyphe, la plus longue d'abord :")
            lg = sorted(lig, key=lambda x: -len(x[0]))
            for i in range(0, len(lg), 6): print('    ' + ' ; '.join(f"{' '.join(c)} → {d}" for c, d in lg[i:i+6]))
        if ctx:
            print("  variantes contextuelles (feature calt) — la lettre change DEVANT une de ces lettres :")
            bases = {c[0]: c[2] for c in (comp or []) if not isinstance(c, str)}
            for src, dv, dst in ctx:
                nus = [n for n in dv if bases.get(n) not in dv]; acc = [n for n in dv if bases.get(n) in dv]
                print(f"    {src} → {dst} devant {' '.join(nus)}" + (f" (et leurs accents : {' '.join(acc)})" if acc else ''))
                garde = getattr(gl.get(dst), 'chasse_de', None)
                if garde: print(f"      {dst} garde la chasse et le crénage de {garde} : la lettre qui suit ne bouge pas")
        pas_dessines = sorted(n for n in arrivee if n not in gl)
        if pas_dessines: print(f"  ✗ déclaré(s) mais pas dessiné(s) : {' '.join(pas_dessines)} — build.py s'arrêtera")
        print("  Les voir : python3 peek.py " + os.path.basename(path) + " out_" + os.path.splitext(os.path.basename(path))[0]
              + "/joints.png \"" + ' '.join([d for _, d in lig][:3]+[d for _, _, d in ctx][:2]) + "\"\n  À l'usage, sur la police construite : "
              "l'épreuve standard (epreuve.py) et le texte « Joints » de la page d'essai (faire.py).")


def variantes_(path):
    """Les variantes de lettres des recettes de ce style : lettre, noms, description, laquelle est choisie."""
    import variantes as V
    P = json.load(open(path, encoding='utf-8')); mod = _mod(P); nom = os.path.basename(path)
    VAR = getattr(module(P), 'VARIANTES', {})
    print(f"Style {nom} — recettes : {mod}.py")
    if not VAR:
        print("Ces recettes n'ont pas de variantes de lettres. Pour en ajouter une : guides/04-modifier-une-recette.md, « Variantes de lettres ».")
        return
    erreur = None
    try: V.verifier(P, VAR, mod)
    except V.VarianteInconnue as e: erreur = str(e)
    dem = P.get('variantes', {}) if isinstance(P.get('variantes', {}), dict) else {}
    print("Variantes de lettres — une même lettre, plusieurs formes ; le style en choisit une, pour toutes les graisses :\n")
    larg = max(len(n) for d in VAR.values() for n in d)
    for lettre, formes in VAR.items():
        d = V.defaut(VAR, lettre); choix = dem.get(lettre, d)
        for i, (n, desc) in enumerate(formes.items()):
            marque = '← choisie' if n == choix else ''
            print(f"  {(lettre if i == 0 else ''):3s} {n:{larg}s}  {'(défaut)' if n == d else '':8s}  {marque:9s}  {desc}")
        if choix not in formes:
            print(f"  {'':3s} ✗ le style demande « {choix} », qui n'existe pas pour cette lettre")
        print()
    if erreur: print(f"✗ {erreur}\n")
    choisi = {l: dem.get(l, V.defaut(VAR, l)) for l in VAR}
    ex = {l: next(n for n in f if n != choisi[l]) for l, f in VAR.items() if len(f) > 1 and choisi[l] == V.defaut(VAR, l)}
    actuel = json.dumps({'variantes': dem}, ensure_ascii=False)[1:-1] if dem else 'pas de clé "variantes" : toutes les lettres ont leur forme par défaut'
    print(f"Dans {nom} : {actuel}")
    if ex: print("Pour choisir une autre forme, écris dans le style : " + json.dumps({'variantes': ex}, ensure_ascii=False)[1:-1])
    if any(choisi[l] != V.defaut(VAR, l) for l in VAR):
        print('Pour revenir à la forme par défaut d\'une lettre, retire-la de "variantes".')
    if P.get('reference_ttf'):
        print('Ce style compare ses lettres à une police de référence : une variante choisie ici compte comme un écart voulu\n'
              '(le contrôle RÉFÉRENCE ne la signale pas). Les autres écarts se déclarent dans "reference_ecarts".')
    dossier = 'out_'+os.path.splitext(nom)[0]
    print(f"Regarde ensuite la lettre à côté de ses voisines, à toutes les graisses : python3 peek.py {nom} {dossier}/variantes.png \"{' '.join(VAR)} d q o n e\"\n"
          f"puis relance les contrôles : python3 check.py {nom}. Une variante est un réglage : pour faire.py, elle ne compte pas\n"
          "parmi les lettres redessinées. Ajouter une variante à tes recettes : guides/04-modifier-une-recette.md, « Variantes de lettres ».")


def accueil():
    print(__doc__)
    g = os.path.join(ICI, 'guides')
    if os.path.isdir(g):
        print("Guides (à lire selon le besoin) :")
        for f in sorted(os.listdir(g)):
            if f.endswith('.md'):
                titre = open(os.path.join(g, f), encoding='utf-8').readline().lstrip('# ').strip()
                print(f"  guides/{f:38s} {titre}")
    print("""
Commandes :
  python3 nuancier.py [univers | out.png "mots" <univers[:direction]…>]   esquisser 3-4 directions pour un projet, avec ses
                                           mots (rock, moto, tech, bio, luxe, londres, japon… ou nom=base:clé=valeur ; une
                                           charpente ou une option aussi : "huma=sans:squelette=humaniste", "rond=sans:bouts=ronds")
  python3 nuancier.py variantes out.png <direction>   les formes au choix de chaque lettre (a g y l I 0 7 t R 4 1)
  python3 questionnaire.py questions.json out.html   un tour de questions dans une page : images, choix cliquables, champ
                                           libre, réponses à copier (skill generate-font ; exemple : questionnaire-exemple.json) ;
                                           --artefact : prête à publier comme artefact
  python3 nouveau.py                       les quatorze bases, puis : python3 nouveau.py <base> "Nom" (le choix : guide 03 § 1 ;
                                           les options du moteur — chasse fixe, bouts ronds, empattements — : guide 03 § 3)
  python3 faire.py <style.json> [--comparer]   style + contrôles + identité + construction + épreuves + page d'essai
                                           (--comparer : la page d'essai montre aussi les polices de la forge)
  python3 check.py <style.json>            les contrôles seuls
  python3 check.py <style.json> --limite   la graisse maximale que le dessin supporte (quelques secondes)
  python3 coherence.py <style.json> out_<nom>/coherence.png [graisses]   la charte : chaque décision (fins des courbes,
                                           fûts, angles intérieurs, diagonales, becs, point…) sur toutes ses lettres (règle 42)
  python3 hauteurs.py <police.ttf> [--wght=400] [--png=out_<nom>/hauteurs.png] [--viser="+−=<>@x/2"]
                                           la hauteur des signes (+ − = : ; - « » ( ) → …) par rapport aux repères, en
                                           contexte ; --viser montre une option sur une copie (skill font-forge-signs)
  python3 peek.py <style.json> out_<nom>/a.png "n a e" [traits] [échelle] [--raw] [--mesure]
                                           aperçu direct de lettres, sans construire (noms de glyphes ou caractères : "Il1 0O")
  python3 rythme.py <style.json> <wght>    les côtés de lettres et les paires les plus lâches / serrées
  python3 blancs.py police.ttf [graisses]  sur une police construite (ou une référence) : fût, espace, plus petits blancs
  python3 inspiration.py [genre | --prendre <nom>]   polices libres d'inspiration par genre ; --prendre télécharge dans ref/<nom>/ et affiche la fiche (guide 11)
  python3 paire.py                         où le crénage pose la seconde lettre d'une paire, et le blanc réel entre elles
  (joints entre lettres et variantes selon la voisine : guides/10-joints-et-variantes-contextuelles.md)
  python3 joints.py police.ttf [avant.ttf] sur une police construite : ses ligatures et variantes contextuelles se posent-elles
                                           où il faut, sans changer la longueur des mots ni, features coupées, la police d'avant ?
  python3 liaisons.py police.ttf [planche.png] [--rythme "minimum mariage"]
                                           une écriture attachée (base attachee) : chaque paire de minuscules se lie-t-elle
                                           sans trou ni marche (joints.py l'appelle) ; --rythme : le blanc entre les lettres liées
  python3 planche_construites.py out.png "texte" avant.ttf apres.ttf
                                           une planche à montrer : une même ligne dans plusieurs polices construites, substitutions
                                           appliquées (la police livrée puis la nouvelle : la planche avant / après d'un joint)
  python3 analyse.py REF.ttf "S s 5"       la fiche de structure d'une police de référence
  python3 epreuve.py police.ttf out.png    l'épreuve standard de la police construite (--petit : texte en petit corps)
  python3 epreuve.py police.ttf out.png 160 "700|Le nom du projet" "400,-12|penché"
                                           des lignes au choix, en grand : « graisse|texte » ou « graisse,pente|texte »
  python3 planche_variantes.py out.png [lettre "texte" styles...]
                                           une planche à montrer : les formes d'une lettre à variantes, police par police
  python3 planche_variantes_gy.py out.png ["g y" "texte" styles...]
                                           la même planche pour plusieurs lettres à la fois
  python3 planche_texte.py out.png "Il1 O0 & @ %" <style.json> ...
                                           un texte écrit par plusieurs styles, au plus maigre et au plus gras (signes, chiffres, variantes)
  python3 proportions.py <style.json> ["5 6 a e"]
                                           les lettres dont les proportions dérivent entre le plus maigre et le plus gras
  python3 empreinte.py --ecrire avant.json <style.json> ... puis --comparer avant.json <style.json> ...
                                           prouver qu'une modification n'a pas déplacé un point des formes existantes""")


if __name__ == '__main__':
    a = sys.argv
    if len(a) >= 3 and a[1] == 'reglages': reglages(a[2])
    elif len(a) >= 4 and a[1] == 'recette': recette(a[2], a[3:])
    elif len(a) >= 3 and a[1] == 'outils': outils(a[2])
    elif len(a) >= 3 and a[1] == 'glyphes': glyphes(a[2])
    elif len(a) >= 3 and a[1] == 'variantes': variantes_(a[2])
    else: accueil()
