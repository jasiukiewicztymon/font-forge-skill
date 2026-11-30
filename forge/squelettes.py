"""squelettes.py — des CHARPENTES interchangeables pour la base « sans » : le même outil (plume ronde, trait constant,
bouts coupés droit), d'autres squelettes de lettres.

Dans le style (le .json) :

    "squelette": "geometrique"    glyphs.py — la charpente de la base sans (Arpent) : rondes presque circulaires,
                                  ouvertures moyennes, coupes perpendiculaires au trait, largeurs très contrastées
                                  (O rond et large, E étroit). C'est le défaut : sans la clé, rien ne change.
    "squelette": "humaniste"      sans_humaniste.py — ovales tendus, ouvertures larges, coupes qui suivent le geste,
                                  arches et panses qui partent du fût en biais, a à deux étages, g à un étage ouvert,
                                  largeurs variées (O, C, D larges ; E, F, L, S étroits).
    "squelette": "grotesque"      sans_grotesque.py — ouvertures fermées, bouts des courbes coupés à l'horizontale
                                  (crochets coupés à la verticale), largeurs régulières, R à jambe droite, G à éperon,
                                  a à deux étages à queue.

Le squelette est la CHARPENTE des lettres (où va le trait), l'outil est la plume qui l'épaissit : changer de squelette
ne change ni la plume, ni l'approche, ni le jeu de caractères. Les trois charpentes ont les mêmes variantes de lettres
(mêmes lettres, mêmes noms : "variantes": {"a": "un-etage"} marche sur les trois) ; la forme par défaut est celle de la
charpente.

Comment la clé agit :
  - un style dessiné par glyphs.py (la base sans, "recipes" absent ou "glyphs") : glyphs.build_glyphs passe la main
    aux recettes du squelette demandé ;
  - pour REDESSINER les lettres d'un squelette, on part de sa base : `python3 nouveau.py sans-humaniste "Nom"` copie
    sans_humaniste.py (et non glyphs.py) dans <nom>_recettes.py, et le style garde "squelette": "humaniste" (c'est ce
    que faire.py compare pour la mesure d'identité) ;
  - une COPIE de glyphs.py (une police créée avant de choisir son squelette) ne change pas de charpente en silence :
    la clé y lève une erreur qui dit quoi faire.
Un nom inconnu arrête tout, avec la liste des noms possibles.
"""
import importlib

# nom -> (module de recettes, description courte)
SQUELETTES = {
    'geometrique': ('glyphs', "rondes presque circulaires, ouvertures moyennes, coupes perpendiculaires, largeurs "
                              "contrastées (O rond, E étroit) ; a à deux étages, g à un étage fermé"),
    'humaniste': ('sans_humaniste', "ovales tendus, ouvertures larges, coupes qui suivent le geste, arches et panses "
                                    "en biais, a à deux étages, g à un étage ouvert, largeurs variées"),
    'grotesque': ('sans_grotesque', "ouvertures fermées, courbes coupées à l'horizontale, largeurs régulières, "
                                    "R à jambe droite, G à éperon, a à deux étages à queue"),
}
DEFAUT = 'geometrique'

# Les bases de nouveau.py qui démarrent une police sur un autre squelette (nouveau.py les ajoute à sa liste).
BASES = {
    'sans-humaniste': dict(style='lisiere.json', outil='plume ronde, trait constant — squelette humaniste',
                           pour="linéale humaniste : texte courant, édition, signalétique, interface chaleureuse ; graisse "
                                "100-700 et pente 0-12°",
                           ecarts="l'angle d'arrêt des courbes ouvertes (c e s a r f j) ; le départ en biais des arches et des "
                                  "panses (A_N) ; la largeur des ovales ; la forme des points ; l à pied, I à empattements ; "
                                  "les terminaisons (coupe droite, en biais, à l'horizontale)"),
    'sans-grotesque': dict(style='socle.json', outil='plume ronde, trait constant — squelette néo-grotesque',
                           pour="néo-grotesque : interface, signalétique, identité neutre, titres serrés ; graisse 100-700 "
                                "et pente 0-12°",
                           ecarts="l'angle d'arrêt des courbes (plus ou moins fermées) ; la coupe des bouts (horizontale, "
                                  "en biais) ; la queue du a, l'éperon du G, la jambe du R ; la largeur commune des lettres ; "
                                  "la forme des points"),
}


class SqueletteInconnu(ValueError):
    """Le style demande un squelette que la forge n'a pas, ou que ces recettes ne savent pas dessiner."""


def nom(P):
    """Le squelette demandé par le style ("squelette"), vérifié ; 'geometrique' si le style ne dit rien."""
    s = P.get('squelette', DEFAUT)
    if s not in SQUELETTES:
        dispo = ', '.join(n + (' (défaut)' if n == DEFAUT else '') for n in SQUELETTES)
        raise SqueletteInconnu(f'squelette inconnu : "squelette": "{s}". Squelettes possibles : {dispo}.')
    return s


def module_du_style(P):
    """Le nom du module qui dessine vraiment les lettres d'un style : "recipes" (glyphs par défaut), ou, quand c'est
    glyphs.py et que le style choisit une autre charpente, les recettes de ce squelette (pour lire la bonne recette)."""
    m = P.get('recipes', 'glyphs')
    return SQUELETTES[nom(P)][0] if m == 'glyphs' else m


def charpente(P, module):
    """Appelé en tête de glyphs.build_glyphs (module = __name__) : les recettes du squelette demandé, ou None pour la
    charpente géométrique (glyphs.py lui-même)."""
    s = nom(P)
    if s == DEFAUT: return None
    if module != 'glyphs':
        raise SqueletteInconnu(
            f'"squelette": "{s}" — ces recettes ({module}.py) sont une copie de glyphs.py : elles dessinent le squelette '
            f'géométrique, et une copie ne change pas de charpente en silence (tes retouches seraient perdues). Pour le '
            f'squelette {s}, démarre la police avec python3 nouveau.py sans-{s} "Nom" (sa copie des recettes est alors '
            f'{SQUELETTES[s][0]}.py), ou retire la clé "squelette".')
    return importlib.import_module(SQUELETTES[s][0])


def verifier(P, attendu, module):
    """En tête des recettes d'un squelette (sans_humaniste.py, sans_grotesque.py et leurs copies) : le style ne demande
    pas une autre charpente que celle que ces recettes dessinent. Sans la clé, rien à vérifier."""
    if 'squelette' not in P: return
    s = nom(P)
    if s != attendu:
        raise SqueletteInconnu(
            f'"squelette": "{s}" — ces recettes ({module}.py) dessinent le squelette {attendu}. Pour le squelette {s}, '
            f'pars de ses recettes ({SQUELETTES[s][0]}.py : python3 nouveau.py ' + ('sans' if s == DEFAUT else f'sans-{s}')
            + ' "Nom"), ou écris "squelette": "' + attendu + '".')
