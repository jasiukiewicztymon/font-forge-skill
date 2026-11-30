"""hauteurs.py — OÙ SONT LES SIGNES sur l'axe vertical : la mesure, et la planche en contexte.

    python3 hauteurs.py <police.ttf|.otf|.woff2> [--wght=400] [--png=out_<nom>/hauteurs.png] [--corps=72]
                        [--lignes="a-b A-B|2+2=4"] [--viser="+−=×÷±<>@x/2 ; :;^x"] [--mesure]

Une police place ses signes (+ − = < > : ; - – — « » ( ) * ° → …) par rapport à quelques REPÈRES : la ligne de base,
le milieu des minuscules (x/2), la hauteur d'x, l'axe des chiffres (le milieu de leur hauteur, souvent la moitié de la
capitale), la capitale. Il y a souvent plusieurs façons admises de le faire (skill font-forge-signs) : cet outil dit
où chaque signe est, en unités et en part des repères, pour une police de la forge comme pour une police de référence
(Inter, DejaVu, Liberation… : `fc-list` les trouve), et dessine la planche des contextes qui décident (a-b, A-B,
10:30, 2+2=4, (abc) (ABC), « mot »…) avec les repères tracés.

Il lit aussi les formes sensibles à la casse (`case`) et les variantes contextuelles (`calt`) : un trait d'union relevé
entre capitales, un deux-points relevé entre chiffres. Sans --png, il n'écrit que la mesure (avec --png, ajouter
--mesure pour l'avoir aussi).

--viser montre une OPTION avant de la dessiner : une copie de la police où des groupes de signes vont à un repère
(GROUPE@REPÈRE : centre ; GROUPE^REPÈRE : haut ; GROUPE_REPÈRE : bas ; plusieurs consignes séparées par « ; »). Pour
« : » et « ; », seul le point haut bouge. C'est l'image d'une question à la personne, pas une correction : la
correction se fait ensuite dans la recette.
"""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen

# (caractère, ce qu'on regarde) — l'ordre est celui des familles du skill font-forge-signs
SIGNES = [
    ('-', 'trait d\'union'), ('–', 'tiret demi-cadratin'), ('—', 'tiret cadratin'), ('_', 'tiret bas'),
    ('+', 'plus'), ('−', 'moins'), ('=', 'égal'), ('×', 'multiplié'), ('÷', 'divisé'), ('±', 'plus ou moins'),
    ('<', 'inférieur'), ('>', 'supérieur'), ('≤', 'inférieur ou égal'), ('≈', 'environ'), ('≠', 'différent'),
    ('~', 'tilde'), ('^', 'circonflexe ASCII'),
    (':', 'deux-points'), (';', 'point-virgule'), ('.', 'point'), (',', 'virgule'), ('·', 'point médian'),
    ('•', 'puce'), ('…', 'points de suspension'), ('!', 'point d\'exclamation'), ('?', 'point d\'interrogation'),
    ('(', 'parenthèse'), ('[', 'crochet'), ('{', 'accolade'), ('|', 'barre'), ('/', 'barre oblique'),
    ('«', 'guillemet français'), ('‹', 'guillemet simple'), ('’', 'apostrophe'), ('“', 'guillemet anglais'),
    ('"', 'guillemet droit'), ('*', 'astérisque'), ('°', 'degré'), ('#', 'croisillon'), ('%', 'pour cent'),
    ('@', 'arobase'), ('&', 'esperluette'), ('→', 'flèche'), ('↑', 'flèche haute'),
]
# les contextes qui décident d'une hauteur : un signe se juge entre ses voisins, pas seul
CONTEXTES = [
    'a-b A-B 1-2 a–b 1–2 A—B a_b',
    '2+2=4 x+y A+B 3−1 2×3 6÷2 ±5',
    'a<b A<B 1<2 1≤2 a≈b 1≠2 a~b',
    'a:b A:B 10:30 a;b A;B 1;2',
    '(abc) (ABC) [123] {xy} a|b a/b',
    '« abc » « ABC » ‹a› “abc” "A"',
    'a·b A·B a*b A* 34 °C 50 % #1 @a',
    'a→b A→B 1→2 ↑↓ a… a! A? a.',
]


def reperes(f, gs, cmap):
    """Les repères mesurés sur les lettres elles-mêmes (plus sûr que la table OS/2) : x, capitale, chiffres."""
    def haut(c):
        g = cmap.get(ord(c))
        if not g: return None
        b = BoundsPen(gs); gs[g].draw(b); return b.bounds[3] if b.bounds else None
    X = haut('x') or f['OS/2'].sxHeight; CAP = haut('H') or f['OS/2'].sCapHeight
    FIG = haut('8') or CAP
    return {'base': 0, 'x/2': X/2, 'x': X, 'chiffres/2': FIG/2, 'cap/2': CAP/2, 'cap': CAP, 'chiffres': FIG}


def contours(gs, nom):
    """Les boîtes de chaque contour d'un glyphe (pour trouver le point haut d'un deux-points)."""
    rp = DecomposingRecordingPen(gs); gs[nom].draw(rp); boites, cour = [], []
    def fini():
        if cour:
            b = BoundsPen(gs)
            for op, args in cour: getattr(b, op)(*args)
            if b.bounds: boites.append(b.bounds)
    for op, args in rp.value:
        if op == 'moveTo': fini(); cour = [(op, args)]
        elif op in ('closePath', 'endPath'): cour.append((op, args)); fini(); cour = []
        else: cour.append((op, args))
    fini(); return boites


def substitutions(f, tag):
    """{glyphe: variante} posées par une feature (substitutions simples ; contextuelles : on liste les cibles)."""
    if 'GSUB' not in f: return {}
    G = f['GSUB'].table; out = {}
    idx = {i for r in G.FeatureList.FeatureRecord if r.FeatureTag == tag for i in r.Feature.LookupListIndex}
    def lire(lk, prof=0):
        for st in lk.SubTable:
            if st.LookupType == 7: st = st.ExtSubTable
            if hasattr(st, 'mapping'): out.update(st.mapping)
            for regle in getattr(st, 'SubstLookupRecord', None) or []:
                if prof < 2: lire(G.LookupList.Lookup[regle.LookupListIndex], prof+1)
            ensembles = []
            for att in ('ChainSubRuleSet', 'SubRuleSet', 'ChainSubClassSet', 'SubClassSet'):
                ensembles += [e for e in (getattr(st, att, None) or []) if e]
            for ens in ensembles:
                for att in ('ChainSubRule', 'SubRule', 'ChainSubClassRule', 'SubClassRule'):
                    for r in getattr(ens, att, None) or []:
                        for regle in r.SubstLookupRecord:
                            if prof < 2: lire(G.LookupList.Lookup[regle.LookupListIndex], prof+1)
    for i in sorted(idx): lire(G.LookupList.Lookup[i])
    return out


def mesurer(chemin, wght=None):
    f = TTFont(chemin)
    if 'fvar' in f:
        from fontTools.varLib import instancer
        loc = {a.axisTag: (wght if a.axisTag == 'wght' and wght else a.defaultValue) for a in f['fvar'].axes}
        f = instancer.instantiateVariableFont(f, loc)
    gs = f.getGlyphSet(); cmap = f.getBestCmap(); R = reperes(f, gs, cmap)
    lignes = []
    def ligne(car, quoi, nom):
        b = BoundsPen(gs); gs[nom].draw(b)
        if not b.bounds: return
        y0, y1 = b.bounds[1], b.bounds[3]; c = (y0+y1)/2; extra = ''
        if car in ':;':
            haut_ = max(contours(gs, nom), key=lambda bb: bb[1]); extra = f'point haut {haut_[1]:.0f}–{haut_[3]:.0f}'
        lignes.append((car, quoi, nom, y0, y1, c, extra))
    for car, quoi in SIGNES:
        nom = cmap.get(ord(car))
        if nom: ligne(car, quoi, nom)
    case = {k: v for k, v in substitutions(f, 'case').items() if v in gs}
    calt = {k: v for k, v in substitutions(f, 'calt').items() if v in gs and k in {cmap.get(ord(c)) for c, _ in SIGNES}}
    for src, dst in list(case.items()):
        car = next((c for c, n in cmap.items() if n == src), None)
        if car: ligne(chr(car), 'forme capitale (case)', dst)
    for src, dst in list(calt.items()):
        car = next((c for c, n in cmap.items() if n == src), None)
        if car: ligne(chr(car), 'variante contextuelle (calt)', dst)
    return f, R, lignes, case, calt


def rapport(chemin, f, R, lignes, case, calt, wght):
    nomf = f['name'].getDebugName(4) or os.path.basename(chemin)
    print(f'{nomf}{f"  (wght {wght})" if wght else ""} — unités : {f["head"].unitsPerEm} par em')
    print('repères : ' + ' · '.join(f'{k} {v:.0f}' for k, v in R.items()))
    print(f'formes capitales (case) : {len(case)} glyphe(s)' + (f' — {", ".join(sorted(case))}' if case else '') +
          f' ; variantes contextuelles de signes (calt) : {len(calt)}' + (f' — {", ".join(sorted(calt))}' if calt else ''))
    print(f'{"":3}{"signe":28}{"bas":>6}{"haut":>6}{"centre":>8}{"÷ x":>7}{"÷ cap":>7}   le plus proche')
    for car, quoi, nom, y0, y1, c, extra in lignes:
        proche = min(R.items(), key=lambda kv: abs(kv[1]-c))
        print(f'{car:3}{quoi[:27]:28}{y0:6.0f}{y1:6.0f}{c:8.0f}{c/R["x"]:7.2f}{c/R["cap"]:7.2f}   '
              f'{proche[0]} ({c-proche[1]:+.0f}){"   " + extra if extra else ""}')


def planche(chemin, sortie, R, wght, corps=72, lignes=None):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(chemin, corps)
    try:
        axes = f.get_variation_axes()
        f.set_variation_by_axes([wght if (a.get('name') in (b'Weight', 'Weight') and wght) else a['default'] for a in axes])
    except (OSError, AttributeError):
        pass
    upm = TTFont(chemin)['head'].unitsPerEm; k = corps/upm
    try: lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
    except OSError: lab = ImageFont.load_default()
    cmap = TTFont(chemin).getBestCmap()                  # un mot dont un caractère manque ne se compose pas (pas de tofu)
    ctx = [' '.join(m for m in t.split() if all(ord(c) in cmap for c in m)) for t in (lignes or CONTEXTES)]
    asc = f.getmetrics()[0]; pas = int(corps*1.9)
    W = int(max(f.getlength(t) for t in ctx)) + 190; H = pas*len(ctx) + 40
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    couleurs = {'base': (150, 150, 150), 'x/2': (220, 60, 60), 'x': (150, 150, 150), 'cap/2': (40, 110, 200),
                'chiffres/2': (40, 110, 200), 'cap': (150, 150, 150)}
    for i, t in enumerate(ctx):
        y0 = 30 + i*pas; base = y0 + asc; bas_libre = 1e9
        for nom in ('base', 'x/2', 'cap/2', 'x', 'cap'):          # de bas en haut ; une étiquette ne chevauche pas l'autre
            y = base - R[nom]*k
            d.line((160, y, W-10, y), fill=couleurs[nom], width=1)
            ye = min(y-8, bas_libre-15); bas_libre = ye
            d.text((8, ye), f'{nom} {R[nom]:.0f}', font=lab, fill=couleurs[nom])
        d.text((170, y0), t, font=f, fill=(20, 20, 20))
    os.makedirs(os.path.dirname(os.path.abspath(sortie)), exist_ok=True); im.save(sortie)
    print(f'planche -> {sortie}  (rouge : milieu des minuscules x/2 ; bleu : axe des chiffres ; gris : base, x, capitale)')


def viser(chemin, consignes, sortie):
    """Une COPIE de la police où des groupes de signes sont déplacés vers un repère, pour MONTRER une option avant de
    la dessiner (la recette, elle, se corrige ensuite). consignes : « GROUPE@REPÈRE » (centre sur le repère),
    « GROUPE^REPÈRE » (haut sur le repère), « GROUPE_REPÈRE » (bas sur le repère), séparées par « ; ; ». REPÈRE : base,
    x/2, x, cap/2, chiffres/2, cap, ou un nombre d'unités. Pour « : » et « ; », seul le POINT HAUT bouge.
    Polices à contours TrueType (glyf) seulement ; dans une police variable, le décalage vaut pour toutes les graisses."""
    f = TTFont(chemin); gs = f.getGlyphSet(); cmap = f.getBestCmap(); R = reperes(f, gs, cmap); glyf = f['glyf']
    import re
    faits = []
    for c in [c for c in re.split(r' ; ', consignes) if c]:
        m = re.match(r'^(.+?)([@^_])([a-z/0-9.\-]+)$', c)
        if not m: sys.exit(f'consigne illisible : {c!r} (ex. « +−=<>@x/2 », « :;^x »)')
        groupe, mode, cible = m.groups(); y_cible = R[cible] if cible in R else float(cible)
        for car in groupe:
            nom = cmap.get(ord(car))
            if not nom: continue
            g = glyf[nom]
            if g.isComposite(): g.expand(glyf) if hasattr(g, 'expand') else None
            if g.isComposite() or not g.numberOfContours: continue
            co = g.coordinates; fins = list(g.endPtsOfContours); debuts = [0] + [e+1 for e in fins[:-1]]
            pts = range(len(co))
            if car in ':;':                                    # le point haut : le contour dont le bas est le plus haut
                k = max(range(len(fins)), key=lambda i: min(co[j][1] for j in range(debuts[i], fins[i]+1)))
                pts = range(debuts[k], fins[k]+1)
            ys = [co[j][1] for j in pts]; y0, y1 = min(ys), max(ys)
            ref = {'@': (y0+y1)/2, '^': y1, '_': y0}[mode]; dy = round(y_cible-ref)
            for j in pts: co[j] = (co[j][0], co[j][1]+dy)
            g.recalcBounds(glyf); faits.append(f'{car} {dy:+d}')
    f.save(sortie); print('aperçu décalé -> ' + sortie + ' : ' + ', '.join(faits))
    return sortie


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; o = [x for x in sys.argv[1:] if x.startswith('--')]
    if not a: sys.exit(__doc__)
    opt = {x.split('=')[0][2:]: (x.split('=', 1)[1] if '=' in x else True) for x in o}
    w = float(opt['wght']) if 'wght' in opt else None
    police = a[0]
    if 'viser' in opt:                                     # l'aperçu d'une option, sur une copie de la police
        import tempfile
        police = viser(police, opt['viser'], os.path.join(tempfile.mkdtemp(), os.path.basename(police)))
    f, R, lignes, case, calt = mesurer(police, w)
    if 'png' not in opt or 'mesure' in opt: rapport(police, f, R, lignes, case, calt, w)
    if 'png' in opt:
        planche(police, opt['png'], R, w, int(opt.get('corps', 72)), opt['lignes'].split('|') if 'lignes' in opt else None)
