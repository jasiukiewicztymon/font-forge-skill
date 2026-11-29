"""style.py — charger un style (le fichier .json d'une police).

    P = style.charger('ma-police.json')

Un style peut nommer une police de référence par un chemin RELATIF ("reference_ttf": "ref/titillium/...") : il est
cherché à côté du style, puis dans la forge. Ainsi la forge marche telle quelle une fois copiée ailleurs.
"""
import json, os

ICI = os.path.dirname(os.path.abspath(__file__))


def charger(chemin):
    P = json.load(open(chemin, encoding='utf-8'))
    r = P.get('reference_ttf')
    if r and not os.path.isabs(r):
        for base in (os.path.dirname(os.path.abspath(chemin)), ICI):
            if os.path.exists(os.path.join(base, r)):
                P['reference_ttf'] = os.path.join(base, r); break
    return P
