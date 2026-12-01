"""mettre_a_jour.py — recopie dans docs/ les polices et les images du site, depuis forge/polices/.

    python3 docs/mettre_a_jour.py

Le site (docs/index.html) est statique : GitHub Pages le sert tel quel, sans construction. Il montre les vraies
polices de la forge ; ce script en recopie les fichiers woff2 sous des noms sans espaces ni crochets
(docs/polices/<nom>.woff2), écrit leurs @font-face (docs/polices/polices.css, plages de graisse et de pente lues dans
chaque fichier) et convertit les images de processus en WebP (docs/images/). À relancer quand une police change.
"""
import os, sys
from fontTools.ttLib import TTFont
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.dirname(ICI)
P = os.path.join(DEPOT, 'forge', 'polices')

# (fichier dans forge/polices, nom sur le site)
POLICES = [
    ('v0.3-alpha/la-forge/claude-opus-5-5/Calque[slnt,wght].woff2', 'calque'),
    ('v0.3-alpha/thermes-valmont/claude-opus-5-5/Bisse[wght].woff2', 'bisse'),
    ('v0.3-alpha/thermes-valmont/claude-sonnet-5-5/Entaille[wght].woff2', 'entaille'),
    ('v0.3-alpha/thermes-valmont/claude-haiku-5-5/Lapide[wght].woff2', 'lapide'),
    ('v0.3-alpha/maison-verel/claude-opus-5-5/Intaille Titre[wght].woff2', 'intaille-titre'),
    ('v0.3-alpha/maison-verel/claude-opus-5-5/Intaille Texte[wght].woff2', 'intaille-texte'),
    ('v0.3-alpha/maison-verel/claude-sonnet-5-5/Arcade Titre[wght].woff2', 'arcade-titre'),
    ('v0.3-alpha/maison-verel/claude-sonnet-5-5/Arcade Texte[wght].woff2', 'arcade-texte'),
    ('v0.3-alpha/maison-verel/claude-haiku-5-5/Burin[wght].woff2', 'burin'),
    ('alpha-test/Arpent[slnt,wght].woff2', 'arpent'),
    ('alpha-test/Faste[wght].woff2', 'faste'),
    ('alpha-test/Sillage Texte[wght].woff2', 'sillage-texte'),
    ('alpha-test/Sillage Titre[slnt,wght].woff2', 'sillage-titre'),
    ('alpha-test/Encre[wght].woff2', 'encre'),
    ('alpha-test/Roseau[wght].woff2', 'roseau'),
    # les polices de démonstration des bases et des options (forge/polices/alpha-test/chantiers/)
    ('alpha-test/Lisière[slnt,wght].woff2', 'lisiere'),
    ('alpha-test/Socle[slnt,wght].woff2', 'socle'),
    ('alpha-test/Galet[slnt,wght].woff2', 'galet'),
    ('alpha-test/Madrier[slnt,wght].woff2', 'madrier'),
    ('alpha-test/Lutrin[wght].woff2', 'lutrin'),
    ('alpha-test/Psautier[wght].woff2', 'psautier'),
    ('alpha-test/Linteau[wght].woff2', 'linteau'),
    ('alpha-test/Trame[wght].woff2', 'trame'),
    ('alpha-test/Réglette[wght].woff2', 'reglette'),
    ('alpha-test/Ajour[slnt,wght].woff2', 'ajour'),
    ('alpha-test/Persienne[wght].woff2', 'persienne'),
    ('alpha-test/Liseron[wght].woff2', 'liseron'),
] + [(f'v0.1-alpha/claude-{m}-5-5/{n}.woff2', f'v01-{m}-{n.split("[")[0].lower().replace("è", "e")}')
     for m, noms in (('haiku', 'Criniere[slnt,wght] Ornière[wght] Cadrant[wght] Terreau[wght] Brumell[wght] Kaiten[wght] Fondation[slnt,wght]'),
                     ('sonnet', 'Larsen[slnt,wght] Crampon[slnt,wght] Routage[wght] Graine[slnt,wght] Sceptre[wght] Sumi[wght] Lueur[wght]'),
                     ('opus', 'Fulgure[wght] Crampon[slnt,wght] Cuivre[wght] Semence[wght] Hanovre[wght] Estampe[wght] Enclume[wght]'))
     for n in noms.split()]

# (image dans forge/polices, nom sur le site, largeur maximale)
IMAGES = [
    ('v0.3-alpha/la-forge/processus/02-dessin/images/traits.png', 'construction', 1600),
    ('v0.3-alpha/la-forge/processus/02-dessin/images/coherence.png', 'coherence-calque', 1400),
    ('v0.3-alpha/la-forge/processus/01-fiche/images/esquisses-A-B.png', 'esquisses-calque', 1600),
    ('v0.3-alpha/la-forge/processus/04-hauteurs/hauteurs-avant-apres.png', 'hauteurs-calque', 1600),
    ('v0.3-alpha/la-forge/processus/04-hauteurs/page-questions.png', 'page-questions', 1100),
    ('v0.3-alpha/la-forge/processus/03-relecture/images/relecture-glyphes-avant-apres.png', 'relecture-calque', 1600),
    ('v0.3-alpha/maison-verel/comparaison.png', 'maison-verel', 1600),
]


def main():
    os.makedirs(os.path.join(ICI, 'polices'), exist_ok=True); os.makedirs(os.path.join(ICI, 'images'), exist_ok=True)
    css = ['/* Écrit par docs/mettre_a_jour.py : ne pas modifier à la main. */']
    for src, nom in POLICES:
        chemin = os.path.join(P, src)
        if not os.path.exists(chemin): sys.exit(f'police introuvable : {chemin}')
        data = open(chemin, 'rb').read(); open(os.path.join(ICI, 'polices', nom + '.woff2'), 'wb').write(data)
        f = TTFont(chemin); ax = {a.axisTag: a for a in f['fvar'].axes}
        w = ax['wght']; style = ''
        if 'slnt' in ax: style = f'\n  font-style: oblique 0deg {abs(ax["slnt"].minValue):g}deg;'
        css.append(f'@font-face {{\n  font-family: "F-{nom}";\n  src: url("{nom}.woff2") format("woff2");\n'
                   f'  font-weight: {w.minValue:g} {w.maxValue:g};{style}\n  font-display: swap;\n}}')
    open(os.path.join(ICI, 'polices', 'polices.css'), 'w').write('\n'.join(css) + '\n')
    for src, nom, larg in IMAGES:
        im = Image.open(os.path.join(P, src)).convert('RGB')
        if im.width > larg: im = im.resize((larg, round(im.height*larg/im.width)), Image.LANCZOS)
        im.save(os.path.join(ICI, 'images', nom + '.webp'), 'WEBP', quality=86, method=6)
    taille = sum(os.path.getsize(os.path.join(r, x)) for r, _, fs in os.walk(ICI) for x in fs)
    print(f'{len(POLICES)} polices, {len(IMAGES)} images ; docs/ pèse {taille/1e6:.1f} Mo')


if __name__ == '__main__':
    main()
