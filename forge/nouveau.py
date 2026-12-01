"""nouveau.py — démarrer une nouvelle police à partir d'une base de la forge.

    python3 nouveau.py                          liste les bases
    python3 nouveau.py <base> "Nom de la police"   crée le style et SA copie des recettes

Une base, c'est un OUTIL d'écriture (plume ronde, plume à contraste, pinceau, calame...) avec un alphabet complet qui
passe tous les contrôles. On ne repart jamais d'une page blanche : on choisit l'outil qui convient au brief, puis on
change ce qui fera que la police n'est PAS la base (réglages du style, puis recettes des lettres).

Ce que la commande crée, dans le dossier de la forge :
    <nom>.json            le style : repères, graisses, réglages (voir `python3 aide.py reglages <nom>.json`)
    <nom>_recettes.py     une copie privée des recettes de la base : c'est ce fichier-là qu'on modifie, jamais la base
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import json, os, re, shutil, sys, unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))

BASES = {
    'sans': dict(style='sans.json', outil='plume ronde, trait constant',
                 pour="linéale géométrique : interface, texte court, titres sobres ; graisse 100-700 et pente 0-12°",
                 ecarts="la forme des bouts de traits (coupes droites, en biais, arrondies) ; la rondeur des panses (squareness) ; "
                        "des lettres repensées (a à un étage, g, t, y, pied du l, R, Q, chiffres) ; la forme des points"),
    'serif': dict(style='faste.json', outil='plume à deux largeurs (plein et délié), empattements, gouttes',
                  pour="sérif à fort contraste : titres, couvertures, luxe, édition ; graisse 300-800",
                  ecarts="le contraste (hair0, hair_k : bas = didone, haut = garalde) ; la forme des empattements (fins et plats, "
                         "à congé, en biseau) ; le passage du délié au plein dans les épines (stress : 1 doux, 3 abrupt ; l'axe des "
                         "rondes reste droit — pour un axe oblique, la base serif-texte) ; gouttes ou terminaisons coupées ; "
                         "l'œil du e, la queue du Q, du R"),
    'serif-texte': dict(style='lutrin.json', outil='plume biaise : pleins et déliés, axe des rondes oblique, empattements en congé',
                        pour="sérif de texte, une garalde : livres, sites, texte long, à lire de 9 à 14 pt ; graisse 300-700, "
                             "chiffres elzéviriens à la demande (onum)",
                        ecarts="l'axe des rondes (biais : 0 = droit, 14 = très penché) et la pente des têtes (tete) ; le contraste "
                               "(hair0, hair_k) ; la taille des congés (conge) et des empattements (serif0, serif_k) ; la forme des "
                               "gouttes ou des coupes au bout des courbes ; le g (deux étages, sa boucle, son lien) ; la jambe du R, la "
                               "queue du Q ; des capitales plus ou moins romaines"),
    'course': dict(style='sillage-texte.json', outil='plume ronde, ronds carrés, bras à plat, coupes en biais',
                   pour="linéale technique pour le texte courant : sport, industrie, tech, signalétique ; graisse 300-700",
                   ecarts="l'angle et le sens des coupes (cut_angle) ; les ronds plus ou moins carrés (roundness) ; l'entaille des "
                          "jonctions (joint) ; des lettres repensées (a, g, t, y, pied du l, 1, 4, 7) ; la forme des points"),
    'course-titre': dict(style='sillage-titre.json', outil='la même, plus large et plus carrée, avec une pente',
                         pour="titrage large et dynamique : affiches, sport, événement ; graisse 400-800, pente 0-12°",
                         ecarts="les mêmes que « course », plus : la largeur (width), des capitales à pans coupés, des barres "
                                "décalées ou interrompues (A, E, F, H), des chiffres de dossard"),
    'pinceau': dict(style='encre.json', outil='pinceau à largeur maximale : fûts pleins, barres légères qui montent',
                    pour="geste d'écriture, contraste doux, chaleur : marque, restauration, culture ; graisse 300-700",
                    ecarts="la montée des barres (rise) et leur épaisseur (h_ratio) ; le biais des têtes (head) ; la cambrure des "
                           "diagonales (diag_bow) ; la forme des points (carré posé, goutte, trait court) ; les crochets de f g j t ; "
                           "des panses plus ouvertes ou plus fermées"),
    'calame': dict(style='roseau.json', outil='bec plat tenu à angle fixe : pleins et déliés donnés par le geste',
                   pour="calligraphie à la plume plate : identité, titres, édition ; graisse 300-700",
                   ecarts="l'angle du bec (nib_angle : 30° = humanistique, 45° = italique, 58° = calame) et son épaisseur (nib_flat) ; "
                          "les attaques et les sorties des fûts ; la longueur des liaisons sur la ligne ; la profondeur des cuvettes ; "
                          "la forme du point ; des capitales qui portent le même geste que les minuscules"),
    'modulaire': dict(style='trame.json', outil='un module (carré, rond ou arrondi) par case pleine d\'une grille ; sa taille fait la graisse',
                      pour="lettres en cases, sobres : signalétique, affiches, écrans, jeux, tech ; graisse 300 (modules séparés) à 700 (traits pleins)",
                      ecarts="la forme du module (\"module\" : carre, rond, arrondi ; \"arrondi\", \"arrondi_bouts\") ; la cellule et sa proportion "
                             "(étroite) ; les lettres redessinées case par case dans les recettes (a, g, k, M, W, &, @, chiffres) ; la fin des "
                             "courbes ouvertes (à plat ou avec un retour) ; le pas des diagonales ; la forme du point, de la virgule et des accents"),
    'incise': dict(style='linteau.json', outil='trait incisé (profil.py) : fûts creusés au milieu, bouts libres évasés et coupés en creux',
                   pour="lettres gravées, glyphiques, lapidaires : signalétique, enseigne, inscription, titres, identité ; "
                        "graisse 300-700 ; l'évasement se voit en grand et disparaît en petit",
                   ecarts="la force de l'évasement (evase : 0 = trait constant, 1 = fort) et de la taille (evase_taille, evase_bout) ; "
                          "le creux des coupes (creux) ; la longueur de l'évasement des courbes (evase_angle, evase_dedans) ; des "
                          "squelettes repensés (capitales romaines, a et g à un étage, R, Q à longue queue) ; la forme du point"),
    # les deux options du moteur (opt_terminaisons.py), posées sur la base sans : un autre outil, les mêmes recettes
    'sans-ronde': dict(style='galet.json', outil='pointe ronde de stylo technique : bouts en demi-cercle (option "bouts": "ronds")',
                       pour="linéale arrondie : signalétique, interface douce, enfance, technique amicale ; graisse 100-700 et pente 0-12°",
                       ecarts="les mêmes que « sans » : rondeur des panses, lettres repensées (a, g, t, y, l, R, chiffres), proportions ; "
                              "une linéale arrondie se distingue d'une autre par ses squelettes, pas par ses bouts. La même option "
                              "vaut sur course : \"bouts\": \"ronds\" dans un style de course"),
    'mecane': dict(style='madrier.json', outil='plume ronde et empattements égyptiens (option "empattements": "egyptiens")',
                   pour="égyptienne (mécane) : titres solides, presse, affiche, western, édition technique ; graisse 100-700 et pente 0-12°",
                   ecarts="l'épaisseur et le débord des empattements (empattements_epaisseur, empattements_debord), un congé léger "
                          "(empattements_conge) ; des becs dessinés aux bras de E F L T Z ; la forme du point ; des lettres repensées "
                          "(a, g, R, 1). La même option vaut sur course : une égyptienne technique"),
    'gothique': dict(style='psautier.json', outil='bec plat aux coins vifs tenu à 40° : fûts à losanges, courbes brisées en ogive',
                     pour="lettre brisée (textura modernisée) : bière, métal, tatouage, menus, affiches, titres ; graisse 300-700",
                     ecarts="l'angle du bec (nib_angle : 35-45°) et la pente des pleins d'ogive (brisure) ; la longueur du losange de "
                            "tête et de pied (losange) et la taille du point (point) ; l'ouverture des contre-formes (cn, ck dans les "
                            "recettes) ; la parure des capitales (l'épine, un délié doublant le fût, des capitales rondes) ; des lettres "
                            "repensées (a, g, k, s, v w y, r rond, z à barre) ; une rotunda (ogives arrondies) ou une fraktur (capitales courbes)"),
    'attachee': dict(style='liseron.json', outil="plume ronde à bouts ronds, penchée par dessin : une italique monoligne dont "
                                                "les minuscules se lient (calt)",
                     pour="écriture attachée (cursive) : mariage, pâtisserie, cosmétique, enseigne, signature ; titrage ; "
                          "graisse 300-700. Seule, la lettre est l'italique validée ; dans le mot, calt lui donne sa forme "
                          "selon ses deux voisines",
                     ecarts="la pente (inclinaison) ; la largeur (pas_n) ; la hauteur où naissent les arches et les panses "
                            "(branche, branche_panse) ; le blanc de l'écriture liée (blanc_lie) et le creux des liaisons "
                            "hautes (creux) ; la sortie (le crochet) ; des capitales cursives ; la forme du point. Garder : "
                            "une seule sortie par famille, les jonctions sur la frontière, le blanc égal de flanc à flanc"),
}
A_RETIRER = ('reference', 'reference_ttf', 'reference_ecarts', 'brief')
import squelettes; BASES.update(squelettes.BASES)        # sans-humaniste, sans-grotesque : la base sans sur une autre charpente


def slug(nom):
    s = unicodedata.normalize('NFKD', nom).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def lister():
    print(__doc__)
    print('Bases disponibles :\n')
    for k, b in BASES.items():
        P = json.load(open(os.path.join(ICI, b['style']), encoding='utf-8'))
        print(f"  {k:13s} outil : {b['outil']}\n  {'':13s} pour  : {b['pour']}\n  {'':13s} police de la forge faite avec : {P.get('family', '?')}"
              f"\n  {'':13s} recettes : {P.get('recipes', 'glyphs')}.py\n")


def creer(base, nom):
    if base not in BASES:
        sys.exit(f"base inconnue : {base}. Bases : {', '.join(BASES)}")
    s = slug(nom)
    if not s: sys.exit('nom de police vide')
    dst = os.path.join(ICI, s+'.json'); mod = s.replace('-', '_')+'_recettes'
    if os.path.exists(dst): sys.exit(f"{s}.json existe déjà : choisis un autre nom, ou modifie ce style")
    P = json.load(open(os.path.join(ICI, BASES[base]['style']), encoding='utf-8'))
    src_mod = P.get('recipes', 'glyphs'); deja = P.get('brief', ''); famille = P.get('family', base)
    for k in A_RETIRER: P.pop(k, None)
    Q = dict(family=nom, brief='À ÉCRIRE : le projet, le public, l\'usage, les 3 à 5 signatures de la police.',
             usage='À CHOISIR : texte ou titrage',
             mots=['À ÉCRIRE : le nom du projet tel qu\'il s\'écrira', 'À ÉCRIRE : un titre ou une ligne type du projet'],
             base_de=base, recipes=mod)
    Q.update({k: v for k, v in P.items() if k not in ('family', 'recipes', 'usage', 'mots', 'nom_demande')})
    shutil.copyfile(os.path.join(ICI, src_mod+'.py'), os.path.join(ICI, mod+'.py'))
    json.dump(Q, open(dst, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(f"""Créé : {s}.json (style) et {mod}.py (recettes, copie de {src_mod}.py)

Ce que la base est DÉJÀ (la police « {famille} » de la forge) :
  {deja[:420] or BASES[base]['pour']}
Ta police ne doit pas être celle-là. Si ton brief ressemble à cette description, cherche d'abord ce qui l'en distingue.
Là où une police faite sur cette base peut s'écarter :
  {BASES[base]['ecarts']}

Le nom « {nom} » : un mot à toi. Pas celui d'une marque ni d'une police existante, et pas celui du client ou du projet
(son nom est sa marque : c'est à lui de décider de le donner à une police). Si le nom ne convient pas, supprime les deux
fichiers et recommence avec un autre.

Étapes suivantes :
  1. dans {s}.json : écris le "brief" (projet, public, usage, 3 à 5 signatures), choisis "usage" : "texte" ou "titrage",
     et mets dans "mots" ce que la police devra écrire (le nom du projet, un titre type) : faire.py vérifie qu'elle le peut
  2. python3 aide.py reglages {s}.json       ce que chaque réglage change, et dans quelle plage
     python3 aide.py variantes {s}.json      les lettres qui existent déjà en plusieurs formes (a, g, y, l, I, 0, 7) :
                                             un choix à écrire dans le style, "variantes": {{"a": "…"}} — un réglage, pas un dessin
  3. python3 aide.py recette {s}.json n       lire la recette d'une lettre avant de la modifier dans {mod}.py
  4. python3 faire.py {s}.json                style + contrôles + identité + construction + épreuves + page d'essai
""")


if __name__ == '__main__':
    if len(sys.argv) < 3: lister()
    else: creer(sys.argv[1], ' '.join(sys.argv[2:]))
