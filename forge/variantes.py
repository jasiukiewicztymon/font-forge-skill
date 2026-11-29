"""variantes.py — les variantes de lettres : une même lettre, plusieurs formes, choisies dans le style.

Dans le style (le .json) :

    "variantes": {"a": "un-etage"}

Dans un module de recettes :

    VARIANTES = {'a': {'deux-etages': "fût, épaule et petite panse", 'un-etage': "la panse et le fût du d"}}

    def build_glyphs(C):
        var = variantes.acces(C.P, VARIANTES, __name__)
        ...
        if var('a') == 'un-etage':
            g = G('a', 0x61, ...); ...          # la recette de la variante
        else:
            g = G('a', 0x61, ...); ...          # la forme par défaut

La PREMIÈRE entrée de chaque lettre est la forme par défaut de ces recettes : c'est elle qui sort quand le style ne dit
rien. Le choix dépend du STYLE, jamais de la graisse : la même recette sert à tous les masters, sinon la police ne
s'interpole plus (alerte STRUCTURE). Une variante est un réglage : elle ne redessine rien, elle choisit entre deux
dessins qui existent déjà dans les recettes.

    python3 aide.py variantes <style.json>      les variantes disponibles pour ce style, et celle qui est choisie
"""


class VarianteInconnue(ValueError):
    """Le style demande une variante que les recettes n'ont pas."""


def _module(module):
    return f"{module}.py" if module else "ces recettes"


def defaut(VARIANTES, lettre):
    """Le nom de la forme par défaut d'une lettre : la première entrée de son dictionnaire."""
    return next(iter(VARIANTES[lettre]))


def verifier(P, VARIANTES, module=''):
    """Lève VarianteInconnue si la clé "variantes" du style nomme une lettre ou une forme que les recettes n'ont pas.
    Tout est vérifié d'un coup, au début du dessin : une faute de frappe ne passe jamais en silence."""
    dem = P.get('variantes', {})
    if not isinstance(dem, dict):
        raise VarianteInconnue('"variantes" doit être un dictionnaire {lettre: nom de la forme}, par exemple '
                               '"variantes": {"a": "un-etage"} — reçu : ' + repr(dem))
    for lettre, nom in dem.items():
        if lettre not in VARIANTES:
            dispo = ', '.join(sorted(VARIANTES)) or 'aucune'
            raise VarianteInconnue(f'"variantes" nomme la lettre « {lettre} », qui n\'a pas de variante dans {_module(module)}. '
                                   f'Lettres à variantes : {dispo}. (python3 aide.py variantes <style>.json les liste ; pour en '
                                   'ajouter une : guides/04-modifier-une-recette.md, « Variantes de lettres ».)')
        if nom not in VARIANTES[lettre]:
            d = defaut(VARIANTES, lettre)
            dispo = ', '.join(n + (' (défaut)' if n == d else '') for n in VARIANTES[lettre])
            raise VarianteInconnue(f'variante inconnue : "variantes": {{"{lettre}": "{nom}"}} — la lettre « {lettre} » n\'a pas de forme '
                                   f'« {nom} » dans {_module(module)}. Formes possibles : {dispo}.')


def acces(P, VARIANTES, module=''):
    """Rend la fonction var(lettre) -> nom de la forme choisie par le style (la forme par défaut si le style ne dit rien)."""
    verifier(P, VARIANTES, module)
    dem = P.get('variantes', {})

    def var(lettre):
        if lettre not in VARIANTES:
            raise KeyError(f"var('{lettre}') : cette lettre n'est pas déclarée dans VARIANTES de {_module(module)}")
        return dem.get(lettre, defaut(VARIANTES, lettre))
    return var


def choisies(P, VARIANTES):
    """{lettre: (nom choisi, True si c'est la forme par défaut)} pour toutes les lettres à variantes des recettes."""
    dem = P.get('variantes', {}) if isinstance(P.get('variantes', {}), dict) else {}
    out = {}
    for lettre in VARIANTES:
        d = defaut(VARIANTES, lettre); nom = dem.get(lettre, d)
        out[lettre] = (nom, nom == d)
    return out


def connues(P, VARIANTES):
    """La part de "variantes" du style que CES recettes savent dessiner (les autres entrées sont retirées). Sert à
    faire.py : dessiner la police avec les recettes de sa base, même si la police a ajouté des variantes à elle."""
    dem = P.get('variantes', {}) if isinstance(P.get('variantes', {}), dict) else {}
    return {l: n for l, n in dem.items() if l in VARIANTES and n in VARIANTES[l]}
