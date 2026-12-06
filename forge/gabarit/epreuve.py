"""epreuve.py — l'épreuve en couches, tout en SVG (vectoriel).

    python3 epreuve.py [sortie.html] [glyphes…]

Pour chaque lettre, trois panneaux à la même échelle :
  1. FORMES      les primitives posées (remplies en clair) et leurs traits de construction prolongés ;
  2. TRACÉS      mon contour par-dessus les traits de construction : points sur la courbe (carrés), poignées
                 (ronds), coins triangulaires aux jonctions (vert) ;
  3. RÉSULTAT    la lettre pleine.
Puis les graisses : chaque lettre de 100 à 900, et les contours de toutes les graisses superposés.
Si la police variable est construite (out_gabarit/), un texte de démonstration est composé avec elle.
"""
import base64, html, os, sys
from dessin import glyphe, path_d, GRAISSES, T_de
from recettes import GLYPHES, XH, CAP, ASC, DESC

ICI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ICI, '..', 'out_gabarit')

ORDRE = (list('abcdefghijklmnopqrstuvwxyz')+['dotlessi']+list('ABCDEFGHIJKLMNOPQRSTUVWXYZ') +
         ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'] +
         ['period', 'comma', 'colon', 'semicolon', 'exclam', 'question', 'hyphen', 'quotesingle', 'quotedbl',
          'quoteright', 'parenleft', 'parenright', 'slash', 'endash', 'emdash', 'guilsinglleft', 'guilsinglright', 'guillemotleft', 'guillemotright'] +
         ['agrave', 'acircumflex', 'adieresis', 'ccedilla', 'eacute', 'egrave', 'ecircumflex', 'edieresis',
          'icircumflex', 'idieresis', 'ocircumflex', 'odieresis', 'ugrave', 'ucircumflex', 'udieresis',
          'Agrave', 'Ccedilla', 'Eacute', 'Egrave', 'Ecircumflex'])

HAUT, BAS = 1000, -300           # cadre vertical commun (unités de police)
COUL_CONS = '#2f6fdf'
COUL_TRACE = '#e0412b'
COUL_AIDE = '#1a9e5c'


def _poly_d(pts):
    return 'M'+' L'.join(f'{x:.1f} {-y:.1f}' for x, y in pts)+' Z'


def _cons_svg(cons, ext=0):
    out = []
    for kind, data in cons:
        if kind == 'ellipse':
            cx, cy, rx, ry = data
            out.append(f'<ellipse cx="{cx:.1f}" cy="{-cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" class="c"/>')
            out.append(f'<circle cx="{cx:.1f}" cy="{-cy:.1f}" r="5" class="cc"/>')
        elif kind == 'ligne':
            (x0, y0), (x1, y1) = data
            out.append(f'<line x1="{x0:.1f}" y1="{-y0:.1f}" x2="{x1:.1f}" y2="{-y1:.1f}" class="ax"/>')
        else:
            out.append(f'<path d="{_poly_d(data)}" class="c"/>')
    return ''.join(out)


def _guides(w):
    lignes = [(0, 'ligne de base'), (XH, 'x'), (CAP, 'capitale'), (ASC, 'ascendante'), (DESC, 'descendante')]
    return ''.join(f'<line x1="-400" x2="{w+400}" y1="{-y}" y2="{-y}" class="g"/>' for y, _ in lignes) + \
        f'<line x1="0" x2="0" y1="{-HAUT}" y2="{-BAS}" class="g"/><line x1="{w}" x2="{w}" y1="{-HAUT}" ' \
        f'y2="{-BAS}" class="g"/>'


def _dir_in(prev, s):
    if s[0] == 'L': a, b = prev, s[1]
    else: a, b = (s[2], s[3]) if s[2] != s[3] else (prev, s[3])
    return (b[0]-a[0], b[1]-a[1])


def _dir_out(prev, s):
    if s[0] == 'L': a, b = prev, s[1]
    else: a, b = (prev, s[1]) if s[1] != prev else (prev, s[2])
    return (b[0]-a[0], b[1]-a[1])


def _anguleux(u, v):
    import math
    nu, nv = math.hypot(*u), math.hypot(*v)
    if nu < 1e-6 or nv < 1e-6: return False
    c = (u[0]*v[0]+u[1]*v[1])/(nu*nv)
    return c < 0.9994                                            # plus de 2° : coin


def _verts(cs, tags):
    """Raccords et pièges (segments ajoutés au lissage), en vert."""
    if not tags: return ''
    out = []
    for c, tg in zip(cs, tags):
        prev = c[-1][-1]
        for s, t in zip(c, tg):
            if t in ('raccord', 'piege', 'coude'):
                d = f'M{prev[0]:.1f} {-prev[1]:.1f} ' + (f'L{s[1][0]:.1f} {-s[1][1]:.1f}' if s[0] == 'L' else
                    'C'+' '.join(f'{p[0]:.1f} {-p[1]:.1f}' for p in s[1:]))
                out.append(f'<path d="{d}" class="v"/>')
            prev = s[-1]
    return ''.join(out)


def _noeuds(cs):
    out = []
    for c in cs:
        prev = c[-1][-1]
        for j, s in enumerate(c):
            if s[0] == 'C':
                (ax, ay), (bx, by), (ex, ey) = s[1], s[2], s[3]
                out.append(f'<line x1="{prev[0]}" y1="{-prev[1]}" x2="{ax}" y2="{-ay}" class="h"/>'
                           f'<line x1="{ex}" y1="{-ey}" x2="{bx}" y2="{-by}" class="h"/>'
                           f'<circle cx="{ax}" cy="{-ay}" r="7" class="hp"/><circle cx="{bx}" cy="{-by}" r="7" class="hp"/>')
            x, y = s[-1]
            nxt = c[(j+1) % len(c)]
            if _anguleux(_dir_in(prev, s), _dir_out(s[-1], nxt)):
                out.append(f'<rect x="{x-9}" y="{-y-9}" width="18" height="18" class="n"/>')
            else:
                out.append(f'<circle cx="{x}" cy="{-y}" r="8" class="nl"/>')
            prev = s[-1]
    return ''.join(out)


def svg_couche(g, couche, haut=150):
    w = g['chasse']
    vb = f'-120 {-HAUT} {w+240} {HAUT-BAS}'
    larg = haut*(w+240)/(HAUT-BAS)
    body = [_guides(w)]
    if couche == 'formes':
        body.append(f'<path d="{path_d(g["contours1"])}" class="f1"/>')
        body.append(_cons_svg(g['cons']))
    elif couche == 'traces':
        body.append(f'<path d="{path_d(g["contours1"])}" class="f1b"/>')
        body.append(_cons_svg(g['cons']))
        body.append(f'<path d="{path_d(g["contours"])}" class="t"/>')
        body.append(_verts(g['contours'], g.get('tags')))
        body.append(_noeuds(g['contours']))
    else:
        body.append(f'<path d="{path_d(g["contours"])}" class="r"/>')
    return f'<svg viewBox="{vb}" width="{larg:.0f}" height="{haut}" class="{couche}">{"".join(body)}</svg>'


def svg_plein(g, haut=70, pad=20):
    w = g['chasse']
    vb = f'{-pad} {-HAUT} {w+2*pad} {HAUT-BAS}'
    return f'<svg viewBox="{vb}" width="{haut*(w+2*pad)/(HAUT-BAS):.0f}" height="{haut}">' \
           f'<path d="{path_d(g["contours"])}"/></svg>'


def svg_superpose(nom, haut=220):
    gs = [glyphe(nom, w) for w in GRAISSES]
    w = max(g['chasse'] for g in gs)
    vb = f'-40 {-HAUT} {w+80} {HAUT-BAS}'
    body = [_guides(w)]
    for i, g in enumerate(gs):
        dx = (w-g['chasse'])/2
        op = 0.25+0.75*i/(len(gs)-1)
        body.append(f'<g transform="translate({dx:.1f} 0)"><path d="{path_d(g["contours"])}" fill="none" '
                    f'stroke="hsl({220-200*i/8:.0f} 70% 45%)" stroke-width="3" opacity="{op:.2f}"/></g>')
    return f'<svg viewBox="{vb}" width="{haut*(w+80)/(HAUT-BAS):.0f}" height="{haut}">{"".join(body)}</svg>'


CSS = """
body{font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;margin:0;background:#f6f5f1;color:#1d1d1b}
header,section{max-width:1400px;margin:0 auto;padding:28px 32px}
h1{font-size:30px;margin:0 0 6px}h2{font-size:20px;margin:28px 0 8px;border-top:1px solid #ccc;padding-top:20px}
.leg span{display:inline-block;margin-right:18px}.sw{display:inline-block;width:22px;height:10px;vertical-align:middle;margin-right:6px}
.cartes{display:flex;flex-wrap:wrap;gap:14px}
.carte{background:#fff;border:1px solid #ddd;border-radius:8px;padding:8px 10px}
.carte h3{margin:0 0 4px;font-size:13px;font-weight:600;color:#555}
.carte .trio{display:flex;gap:2px}
svg .g{stroke:#c9c6bd;stroke-width:2;fill:none}
svg .c{fill:none;stroke:#2f6fdf;stroke-width:2.5;stroke-dasharray:10 6}
svg .cc{fill:#2f6fdf}
svg .ax{stroke:#2f6fdf;stroke-width:2;stroke-dasharray:3 7}
svg .f1{fill:#2f6fdf;fill-opacity:.16}
svg .f1b{fill:#2f6fdf;fill-opacity:.07}
svg .a{fill:#1a9e5c;fill-opacity:.55;stroke:#1a9e5c;stroke-width:2}
svg .t{fill:none;stroke:#e0412b;stroke-width:4}
svg .h{stroke:#e0412b;stroke-width:1.6;opacity:.7}
svg .hp{fill:#fff;stroke:#e0412b;stroke-width:2.5}
svg .n{fill:#e0412b}
svg .nl{fill:#fff;stroke:#e0412b;stroke-width:3}
svg .v{fill:none;stroke:#1a9e5c;stroke-width:9;stroke-linecap:round;opacity:.8}
svg .r{fill:#1d1d1b}
.graisses td{padding:2px 6px;vertical-align:bottom}.graisses th{font-weight:500;color:#777;text-align:right;padding-right:10px;font-size:12px}
.ligne{display:flex;flex-wrap:wrap;align-items:flex-end}
.demo{font-family:Gabarit;line-height:1.15}
.ctl{position:sticky;top:0;background:#f6f5f1;padding:8px 0;z-index:2}
"""


def controle(noms):
    """Le contrôle des graisses intermédiaires : chaque lettre rejouée de 25 en 25."""
    import lisse
    lignes, ok = [], 0
    for n in noms:
        f = lisse.famille(n)
        if not f: continue
        if 'echec' in f: lignes.append(f'<li><b>{n}</b> : échec ({f["echec"]})</li>'); continue
        if f['casse']:
            ws = ', '.join(str(w) for w, _ in f['casse'][:6])
            lignes.append(f'<li><b>{n}</b> : écart à {ws} ({f["casse"][0][1]})</li>')
        else: ok += 1
    m = ''
    p = os.path.join(OUT, 'masters.txt')
    if os.path.exists(p): m = open(p).read().strip()
    return ('<section><h2>Contrôle : toutes les graisses de 25 en 25</h2>'
            f'<p>Chaque lettre est reconnue à 400 (quels bords de quelles primitives forment son contour), puis '
            f'rejouée à chaque graisse de 100 à 900 par pas de 25 : mêmes points partout, et on vérifie qu’on retrouve '
            f'bien la fusion exacte des formes. <b>{ok} glyphes sur {ok+len(lignes)}</b> tiennent à toutes les graisses.'
            + (f'</p><ul>{"".join(lignes)}</ul>' if lignes else '</p>')
            + (f'<p>Police variable : {html.escape(m)}</p>' if m else '') + '</section>')


def page(noms, police=None):
    h = ['<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Gabarit — épreuve en couches</title>',
         f'<style>{CSS}']
    if police:
        b64 = base64.b64encode(open(police, 'rb').read()).decode()
        h.append("@font-face{font-family:Gabarit;src:url(data:font/woff2;base64,%s) format('woff2');"
                 "font-weight:100 900}" % b64)
    h.append('</style></head><body><header><h1>Gabarit — épreuve en couches</h1>')
    h.append('<p>Chaque lettre est d’abord <b>posée uniquement avec des primitives</b> (rectangles, carrés, triangles, '
             'cercles et ellipses, barres = rectangles tournés), puis <b>retracée par-dessus</b> en s’appuyant sur '
             'leurs traits de construction, puis <b>déclinée en graisse</b> : la seule variable est l’épaisseur du '
             'fût (20 unités en Thin, 166 en Black, sur 1000). Tout est vectoriel : courbes de Bézier et segments.</p>')
    h.append('<p class="leg"><span><i class="sw" style="background:#2f6fdf33;border:1px dashed #2f6fdf"></i>'
             'formes et traits de construction</span><span><i class="sw" style="background:#e0412b"></i>mon tracé : '
             '■ coin voulu, ● point lisse, ○ poignée</span><span><i class="sw" style="background:#1a9e5c"></i>'
             'raccord ou piège arrondi (ajouté au lissage)</span><span><i class="sw" style="background:#1d1d1b"></i>résultat</span></p>')
    h.append('</header>')
    if police:
        h.append('<section><div class="ctl">Graisse <input id="w" type="range" min="100" max="900" step="1" value="400" '
                 'oninput="document.querySelectorAll(\'.demo\').forEach(e=>e.style.fontWeight=this.value);'
                 'document.getElementById(\'wv\').textContent=this.value"> <span id="wv">400</span></div>'
                 '<div class="demo" style="font-size:96px">Gabarit</div>'
                 '<div class="demo" style="font-size:44px">Formes, tracés, graisses.</div>'
                 '<div class="demo" style="font-size:22px;max-width:1000px">Une police dessinée au compas et à '
                 'l’équerre : le cercle, le carré et le triangle d’abord, le tracé ensuite. Voilà comment '
                 'elle se construit — 0123456789 ! Où ça ? « Hé ! » Ça, c’est déjà ça.</div></section>')
        h.append('<section><h2>Toute la gamme, de 50 en 50, composée avec la police variable</h2>')
        for w in range(100, 901, 50):
            h.append(f'<div style="font-family:Gabarit;font-weight:{w};font-size:32px;line-height:1.22">'
                     f'<span style="font:12px system-ui;color:#888;display:inline-block;width:70px">{w}'
                     f'</span>Hamburgefonstiv kQ 0123 ?! Équerre</div>')
        h.append('</section>')
    h.append('<section><h2>1 · Formes → 2 · Tracés → 3 · Résultat (Regular, 400)</h2><div class="cartes">')
    for n in noms:
        g = glyphe(n, 400)
        if g['formes'] is None: continue
        h.append(f'<div class="carte"><h3>{html.escape(GLYPHES[n][0] if isinstance(GLYPHES[n][0], str) else chr(GLYPHES[n][0]))}'
                 f' <small>({n})</small></h3><div class="trio">{svg_couche(g, "formes")}{svg_couche(g, "traces")}'
                 f'{svg_couche(g, "resultat")}</div></div>')
    h.append('</div></section>')
    h.append(controle(noms))
    h.append('<section><h2>Les mêmes couches au plus gras (Black, 900)</h2><div class="cartes">')
    for n in [x for x in noms if x in ('a', 'n', 'm', 'e', 's', 'k', 'g', 'A', 'Q', 'R', 'S', 'G', 'six',
                                       'question')]:
        g = glyphe(n, 900)
        h.append(f'<div class="carte"><h3>{n}</h3><div class="trio">{svg_couche(g, "formes")}'
                 f'{svg_couche(g, "traces")}{svg_couche(g, "resultat")}</div></div>')
    h.append('</div></section>')
    h.append('<section><h2>3 · L’épaisseur : les neuf graisses superposées</h2><div class="cartes">')
    for n in [x for x in noms if x in ('a', 'e', 'g', 'n', 's', 'R', 'S', 'G', 'W', 'eight')]:
        h.append(f'<div class="carte"><h3>{n}</h3>{svg_superpose(n)}</div>')
    h.append('</div></section><section><h2>L’alphabet dans chaque graisse (contours, sans la police)</h2>'
             '<table class="graisses">')
    for w in GRAISSES:
        h.append(f'<tr><th>{w}<br>{GRAISSES[w]}</th><td><div class="ligne">'
                 + ''.join(svg_plein(glyphe(n, w), 54, 0) for n in noms if glyphe(n, w)['formes'] is not None)
                 + '</div></td></tr>')
    h.append('</table></section></body></html>')
    return ''.join(h)


if __name__ == '__main__':
    sortie = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, 'epreuve-couches.html')
    noms = sys.argv[2:] or ORDRE
    os.makedirs(os.path.dirname(os.path.abspath(sortie)), exist_ok=True)
    pol = os.path.join(OUT, 'Gabarit[wght].woff2')
    open(sortie, 'w').write(page(noms, pol if os.path.exists(pol) else None))
    print(sortie)
