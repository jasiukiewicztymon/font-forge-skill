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
import json, os, re, shutil, sys, unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))

BASES = {
    'sans': dict(style='sans.json', outil='plume ronde, trait constant',
                 pour="linéale géométrique : interface, texte court, titres sobres ; graisse 100-700 et pente 0-12°"),
    'serif': dict(style='faste.json', outil='plume à deux largeurs (plein et délié), empattements, gouttes',
                  pour="sérif à fort contraste : titres, couvertures, luxe, édition ; graisse 300-800"),
    'course': dict(style='sillage-texte.json', outil='plume ronde, ronds carrés, bras à plat, coupes en biais',
                   pour="linéale technique pour le texte courant : sport, industrie, tech, signalétique ; graisse 300-700"),
    'course-titre': dict(style='sillage-titre.json', outil='la même, plus large et plus carrée, avec une pente',
                         pour="titrage large et dynamique : affiches, sport, événement ; graisse 400-800, pente 0-12°"),
    'pinceau': dict(style='encre.json', outil='pinceau à largeur maximale : fûts pleins, barres légères qui montent',
                    pour="geste d'écriture, contraste doux, chaleur : marque, restauration, culture ; graisse 300-700"),
    'calame': dict(style='roseau.json', outil='bec plat tenu à angle fixe : pleins et déliés donnés par le geste',
                   pour="calligraphie à la plume plate : identité, titres, édition ; graisse 300-700"),
}
A_RETIRER = ('reference', 'reference_ttf', 'reference_ecarts', 'brief')


def slug(nom):
    s = unicodedata.normalize('NFKD', nom).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def lister():
    print(__doc__)
    print('Bases disponibles :\n')
    for k, b in BASES.items():
        P = json.load(open(os.path.join(ICI, b['style']), encoding='utf-8'))
        print(f"  {k:13s} outil : {b['outil']}\n  {'':13s} pour  : {b['pour']}\n  {'':13s} recettes : {P.get('recipes', 'glyphs')}.py\n")


def creer(base, nom):
    if base not in BASES:
        sys.exit(f"base inconnue : {base}. Bases : {', '.join(BASES)}")
    s = slug(nom)
    if not s: sys.exit('nom de police vide')
    dst = os.path.join(ICI, s+'.json'); mod = s.replace('-', '_')+'_recettes'
    if os.path.exists(dst): sys.exit(f"{s}.json existe déjà : choisis un autre nom, ou modifie ce style")
    P = json.load(open(os.path.join(ICI, BASES[base]['style']), encoding='utf-8'))
    src_mod = P.get('recipes', 'glyphs')
    for k in A_RETIRER: P.pop(k, None)
    Q = dict(family=nom, brief='À ÉCRIRE : le projet, le public, l\'usage, les 3 à 5 signatures de la police.',
             base_de=base, recipes=mod)
    Q.update({k: v for k, v in P.items() if k not in ('family', 'recipes')})
    shutil.copyfile(os.path.join(ICI, src_mod+'.py'), os.path.join(ICI, mod+'.py'))
    json.dump(Q, open(dst, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(f"""Créé : {s}.json (style) et {mod}.py (recettes, copie de {src_mod}.py)

Étapes suivantes :
  1. python3 aide.py reglages {s}.json       ce que chaque réglage change, et dans quelle plage
  2. écris le brief et les signatures dans {s}.json ("brief"), puis change les réglages
  3. python3 aide.py recette {s}.json n       lire la recette d'une lettre avant de la modifier dans {mod}.py
  4. python3 faire.py {s}.json                contrôle + construction + épreuve + page d'essai, en une commande
""")


if __name__ == '__main__':
    if len(sys.argv) < 3: lister()
    else: creer(sys.argv[1], ' '.join(sys.argv[2:]))
