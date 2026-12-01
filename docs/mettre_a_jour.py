"""mettre_a_jour.py — recopie dans docs/ les polices du site depuis forge/polices/, et les squelettes de la lettre.

    python3 docs/mettre_a_jour.py

Le site (docs/index.html) est statique : GitHub Pages le sert tel quel, sans construction. Il montre les vraies
polices de la forge ; ce script en recopie les fichiers woff2 sous des noms sans espaces ni crochets
(docs/polices/<nom>.woff2), écrit leurs @font-face (docs/polices/polices.css, plages de graisse et de pente lues dans
chaque fichier), convertit les images listées en WebP (docs/images/), et écrit docs/lettre.js : les traits du mot de
la section « Une lettre », tirés des recettes de Calque à chacune de ses graisses. À relancer quand une police change.
"""
import json, os, sys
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

# (image dans forge/polices, nom sur le site, largeur maximale). Vide pour l'instant : le site dessine lui-même ce qu'il
# montre (la lettre, la démarche) plutôt que d'afficher des captures de planches.
IMAGES = []

# Le mot de la section « Une lettre », dessiné dans la page à partir des squelettes de Calque.
MOT = 'trait'
CALQUE = 'v0.3-alpha/la-forge/claude-opus-5-5'


def squelettes():
    """Écrit docs/lettre.js : pour chaque lettre du MOT, ses traits (squelette, bouts ronds ou cachés) à chaque graisse de
    Calque, placés comme dans la police (approche et crénage lus dans le fichier, par HarfBuzz)."""
    import uharfbuzz as hb
    src = os.path.join(P, CALQUE, 'sources')
    sys.path[:0] = [src, os.path.join(DEPOT, 'forge')]
    from style import charger
    from build import bbox
    import calque_recettes as R
    S = charger(os.path.join(src, 'calque.json'))
    ttf = os.path.join(P, CALQUE, 'Calque[slnt,wght].ttf')
    face = hb.Face(open(ttf, 'rb').read()); font = hb.Font(face)
    traits = {}                                     # lettre -> traits, dans l'ordre où la recette les pose

    def note(g, t):
        traits.setdefault(g.name, []).append(t)

    seg0, stroke0, dot0 = R.Glyph.seg, R.Glyph.stroke, R.Glyph.dot
    def seg(g, p0, p1, w, c0='perp', c1='perp', hide='', rond=None):
        ln = seg0(g, p0, p1, w, c0, c1, hide, rond)
        a, b = g.skel[-1][1], g.skel[-1][2]
        rd = ''.join(k for k in '01' if k not in hide) if rond is None else rond
        note(g, dict(k='seg', segs=[('L', a, b)], w=w, rond=rd, ferme=False)); return ln
    def stroke(g, sk, w=None, c0=None, c1=None, hide='', rond=None):
        st = stroke0(g, sk, w, c0, c1, hide, rond)
        rd = '' if sk.closed else (''.join(k for k in '01' if k not in hide) if rond is None else rond)
        note(g, dict(k='courbe', segs=list(sk.segs), w=g.C.w if w is None else w, rond=rd, ferme=sk.closed)); return st
    def dot(g, cx, cy, r, k=None):
        dot0(g, cx, cy, r, k); note(g, dict(k='point', c=g.f((cx, cy)), r=r))
    R.Glyph.seg, R.Glyph.stroke, R.Glyph.dot = seg, stroke, dot

    masters = []
    for wght, w in sorted((int(k), v) for k, v in S['weights'].items()):
        traits.clear()
        C = R.Ctx(S, w, 0.0); gl = R.build_glyphs(C)
        font.set_variations({'wght': wght, 'slnt': 0})
        buf = hb.Buffer(); buf.add_str(MOT); buf.guess_segment_properties(); hb.shape(font, buf)
        x, lettres = 0, []
        for ch, info, pos in zip(MOT, buf.glyph_infos, buf.glyph_positions):
            ext = font.get_glyph_extents(info.codepoint)
            dx = x + pos.x_offset + ext.x_bearing - bbox(gl[ch].curves)[0]        # recettes -> place dans le mot
            r1 = lambda q: [round(q[0]+dx, 1), round(q[1], 1)]
            out = []
            for t in traits[ch]:
                if t['k'] == 'point':
                    out.append(dict(point=r1(t['c']), r=round(t['r'], 1)))
                else:
                    out.append(dict(d=[[s[0]]+[r1(q) for q in s[1:]] for s in t['segs']], w=round(t['w'], 1),
                                    rond=t['rond'], ferme=t['ferme']))
            lettres.append(dict(c=ch, x=round(x, 1), traits=out))
            x += pos.x_advance
        masters.append(dict(wght=wght, w=w, chasse=x, lettres=lettres))
    R.Glyph.seg, R.Glyph.stroke, R.Glyph.dot = seg0, stroke0, dot0

    forme = lambda m: [[(len(t.get('d', [])), t.get('rond'), t.get('ferme')) for t in l['traits']] for l in m['lettres']]
    if any(forme(m) != forme(masters[0]) for m in masters):
        sys.exit('lettre.js : les traits ne sont pas les mêmes à toutes les graisses (rien à interpoler)')
    data = dict(mot=MOT, xh=S['xh'], cap=S['cap'], asc=S['asc'], dsc=S['dsc'], masters=masters)
    with open(os.path.join(ICI, 'lettre.js'), 'w', encoding='utf-8') as f:
        f.write('// Écrit par docs/mettre_a_jour.py : ne pas modifier à la main. Les traits du mot « %s » en Calque, à chaque '
                'graisse.\nwindow.LETTRE = %s;\n' % (MOT, json.dumps(data, separators=(',', ':'), ensure_ascii=False)))


def main():
    os.makedirs(os.path.join(ICI, 'polices'), exist_ok=True)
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
        os.makedirs(os.path.join(ICI, 'images'), exist_ok=True)
        im = Image.open(os.path.join(P, src)).convert('RGB')
        if im.width > larg: im = im.resize((larg, round(im.height*larg/im.width)), Image.LANCZOS)
        im.save(os.path.join(ICI, 'images', nom + '.webp'), 'WEBP', quality=86, method=6)
    squelettes()
    taille = sum(os.path.getsize(os.path.join(r, x)) for r, _, fs in os.walk(ICI) for x in fs)
    print(f'{len(POLICES)} polices, {len(IMAGES)} images, les traits de « {MOT} » ; docs/ pèse {taille/1e6:.1f} Mo')


if __name__ == '__main__':
    main()
