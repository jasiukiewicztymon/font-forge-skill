"""mk_atelier.py — le banc d'essai : UNE page pour essayer toutes les polices de la forge.

    python3 mk_atelier.py [sortie.html] [polices_en_plus.json]

Sans argument : les polices de la forge (dossier polices/alpha-test/, voir polices/README.md), vers
atelier/index.html. Le second argument ajoute d'autres polices (un tableau JSON de {"name", "woff2", "desc", "group"}),
par exemple une police qu'on vient de faire.
Chaque police est lue avec fontTools : ses axes, ses graisses et son jeu de caractères viennent du fichier lui-même.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import base64, json, os, sys
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
# les six polices d'essai du développement (plusieurs modèles), puis les démonstrations des bases et des options
# ajoutées ensuite (polices/README.md)
DOSSIER = 'polices/alpha-test'
FORGE = [
    dict(name='Arpent', woff2=f'{DOSSIER}/Arpent[slnt,wght].woff2', group='Forge',
         desc="Linéale géométrique à trait constant. La première police de la forge : graisse et pente variables."),
    dict(name='Faste', woff2=f'{DOSSIER}/Faste[wght].woff2', group='Forge',
         desc="Sérif à fort contraste, bâti sur la charpente d'une grotesque. Une police de titrage."),
    dict(name='Sillage Texte', woff2=f'{DOSSIER}/Sillage Texte[wght].woff2', group='Forge',
         desc="Linéale à ronds carrés, esprit course automobile. La version pour le texte courant."),
    dict(name='Sillage Titre', woff2=f'{DOSSIER}/Sillage Titre[slnt,wght].woff2', group='Forge',
         desc="La version de titrage de Sillage : plus large, plus carrée, avec une pente."),
    dict(name='Encre', woff2=f'{DOSSIER}/Encre[wght].woff2', group='Forge',
         desc="Les gestes du pinceau de l'écriture régulière chinoise et japonaise, sans ses pointes."),
    dict(name='Roseau', woff2=f'{DOSSIER}/Roseau[wght].woff2', group='Forge',
         desc="Le calame de l'écriture arabe : un bec plat tenu à 58°, qui ne tourne jamais."),
    # les polices de démonstration des bases et des options ajoutées ensuite (polices/alpha-test/chantiers/)
    dict(name='Lisière', woff2=f'{DOSSIER}/Lisière[slnt,wght].woff2', group='Bases et options',
         desc="La plume ronde sur une charpente humaniste : ovales tendus, ouvertures larges, arches en biais."),
    dict(name='Socle', woff2=f'{DOSSIER}/Socle[slnt,wght].woff2', group='Bases et options',
         desc="La plume ronde sur une charpente néo-grotesque : ouvertures fermées, courbes coupées à l'horizontale."),
    dict(name='Galet', woff2=f'{DOSSIER}/Galet[slnt,wght].woff2', group='Bases et options',
         desc="L'option bouts ronds sur la base sans : la pointe ronde d'un stylo technique."),
    dict(name='Madrier', woff2=f'{DOSSIER}/Madrier[slnt,wght].woff2', group='Bases et options',
         desc="L'option empattements égyptiens sur la base sans : une mécane."),
    dict(name='Lutrin', woff2=f'{DOSSIER}/Lutrin[wght].woff2', group='Bases et options',
         desc="Un sérif de texte, une garalde à la plume biaise : axe oblique, empattements en congé."),
    dict(name='Psautier', woff2=f'{DOSSIER}/Psautier[wght].woff2', group='Bases et options',
         desc="La lettre brisée : une textura modernisée, au bec plat tenu à 40°, aux coins vifs."),
    dict(name='Liseron', woff2=f'{DOSSIER}/Liseron[wght].woff2', group='Bases et options',
         desc="L'écriture attachée : une italique monoligne à la plume ronde, dont les minuscules se lient (calt)."),
    dict(name='Linteau', woff2=f'{DOSSIER}/Linteau[wght].woff2', group='Bases et options',
         desc="Le trait incisé : plus fin au milieu, évasé vers ses bouts, coupés en léger creux."),
    dict(name='Trame', woff2=f'{DOSSIER}/Trame[wght].woff2', group='Bases et options',
         desc="Un module par case d'une grille : des modules séparés en maigre, des traits pleins en gras."),
    dict(name='Réglette', woff2=f'{DOSSIER}/Réglette[wght].woff2', group='Bases et options',
         desc="L'option chasse fixe sur la base course : une police de code."),
    dict(name='Ajour', woff2=f'{DOSSIER}/Ajour[slnt,wght].woff2', group='Bases et options',
         desc="L'option pochoir sur la base sans : un pont avant chaque intersection droite."),
    dict(name='Persienne', woff2=f'{DOSSIER}/Persienne[wght].woff2', group='Bases et options',
         desc="L'option pochoir sur la base serif : le plein reste entier, le délié s'arrête."),
]


def fiche(i, f, base):
    path = f['woff2'] if os.path.isabs(f['woff2']) else os.path.join(base, f['woff2'])
    tt = TTFont(path); axes = {a.axisTag: a for a in tt['fvar'].axes} if 'fvar' in tt else {}
    w = axes.get('wght'); s = axes.get('slnt')
    lo, hi, df = (int(w.minValue), int(w.maxValue), int(w.defaultValue)) if w else (400, 400, 400)
    n = 5 if hi > lo else 1
    steps = sorted({int(round((lo+(hi-lo)*k/(n-1))/10.0)*10) for k in range(n)}) if n > 1 else [lo]
    chars = ''.join(chr(c) for c in sorted(tt.getBestCmap()) if c > 32 and c != 0xA0)
    data = base64.b64encode(open(path, 'rb').read()).decode()
    css = f'F{i}'
    face = (f'@font-face{{font-family:"{css}";src:url(data:font/woff2;base64,{data}) format("woff2");'
            f'font-weight:{lo} {hi};font-display:block}}')
    return face, dict(id=css+'-'+f['name'].lower().replace(' ', '-'), css=css, name=f['name'], desc=f.get('desc', ''),
                      group=f.get('group', 'Forge'), min=lo, max=hi, **{'def': df}, steps=steps,
                      slnt=[s.minValue, s.maxValue] if s else None, chars=chars)


def main(out, extra=None, devant=False, seule=False):
    """devant : les polices en plus passent AVANT celles de la forge (la nouvelle police s'ouvre en premier).
    seule : la page ne contient QUE les polices en plus (page légère, à remettre à un client)."""
    fonts = [] if (seule and extra) else [(f, HERE) for f in FORGE if os.path.exists(os.path.join(HERE, f['woff2']))]
    if extra:
        plus = [(f, os.path.dirname(os.path.abspath(extra))) for f in json.load(open(extra, encoding='utf-8'))]
        fonts = plus+fonts if devant else fonts+plus
    faces, data = zip(*(fiche(i, f, base) for i, (f, base) in enumerate(fonts)))
    tpl = open(os.path.join(HERE, 'atelier_tpl.html'), encoding='utf-8').read()
    nombres = {1: 'Une', 2: 'Deux', 3: 'Trois', 4: 'Quatre', 5: 'Cinq', 6: 'Six', 7: 'Sept', 8: 'Huit', 9: 'Neuf', 10: 'Dix'}
    html = (tpl.replace('__FONT_FACES__', '\n'.join(faces))
               .replace('__FONTS_JSON__', json.dumps(list(data), ensure_ascii=False))
               .replace('__COUNT__', nombres.get(len(data), str(len(data)))))
    if any(d['group'].startswith('Essais') for d in data):
        html = html.replace("pour les comparer d'un coup d'œil.</p>",
                            "pour les comparer d'un coup d'œil. Les « essais » sont des polices dessinées par d'autres modèles, "
                            "à partir d'un brief fictif, pour éprouver la méthode : ce ne sont pas des polices finies.</p>")
    if len(data) == 1:                                  # une seule police : pas de comparaison, titre à son nom
        nom = data[0]['name']
        html = (html.replace('Une polices variables · dessinées par le code', 'Police variable · dessinée par le code')
                    .replace("<title>Banc d'essai des polices</title>", f"<title>{nom} — page d'essai</title>")
                    .replace("<h1>Banc d'essai des polices</h1>", f"<h1>{nom}</h1>")
                    .replace("Choisis une police, tape ton texte, bouge la graisse. Plus bas, la même phrase dans toutes les polices, pour les comparer d'un coup d'œil.",
                             "Tape ton texte, bouge la graisse et la taille. Plus bas, toutes les graisses et le jeu de caractères.")
                    .replace('<section class="card" aria-label="Toutes les polices côte à côte">',
                             '<section class="card" aria-label="Toutes les polices côte à côte" hidden>')
                    .replace('<div class="group"><span>Police</span>', '<div class="group" hidden><span>Police</span>'))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(html)
    print(f"{len(html)//1024} ko, {len(data)} police{'s' if len(data) > 1 else ''} -> {out}")


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'atelier', 'index.html'),
         sys.argv[2] if len(sys.argv) > 2 else None)
