"""construire.py — Gabarit en fichiers de police : une police statique par graisse (contours exacts, recalculés
depuis les primitives à chaque épaisseur), en .ttf, .otf et .woff2.

    python3 construire.py            # les 9 graisses
    python3 construire.py 400 900    # seulement celles-ci
"""
import os, shutil, subprocess, sys
import ufoLib2
from fontTools.ttLib import TTFont
from dessin import glyphe, GRAISSES, UPM
from recettes import GLYPHES, XH, CAP, ASC, DESC

ICI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(ICI, '..', 'out_gabarit'))
FAMILLE = 'Gabarit'
VERSION = '0.1'


def _uni(u):
    return u if isinstance(u, int) else ord(u)


def ufo(wght, arrondi=True):
    f = ufoLib2.Font()
    st = GRAISSES.get(wght, f'W{wght}')
    i = f.info
    i.familyName = FAMILLE; i.styleName = st; i.unitsPerEm = UPM
    i.versionMajor, i.versionMinor = 0, 100
    i.xHeight, i.capHeight, i.ascender, i.descender = XH, CAP, ASC+60, DESC-40
    i.openTypeOS2WeightClass = wght
    i.openTypeOS2TypoAscender, i.openTypeOS2TypoDescender, i.openTypeOS2TypoLineGap = 820, -250, 200
    i.openTypeHheaAscender, i.openTypeHheaDescender, i.openTypeHheaLineGap = 950, -300, 0
    i.openTypeOS2WinAscent, i.openTypeOS2WinDescent = 1000, 320
    i.openTypeOS2Selection = [7]
    i.postscriptFontName = f'{FAMILLE}-{st}'
    i.copyright = 'Gabarit — police construite par primitives géométriques (forge, gabarit/)'
    i.openTypeNameDesigner = 'Claude pour Tymon'
    i.postscriptUnderlinePosition, i.postscriptUnderlineThickness = -120, 50
    noms = ['.notdef']+list(GLYPHES)
    nd = f.newGlyph('.notdef'); nd.width = 500
    pen = nd.getPen()
    for c in ([(50, 0), (450, 0), (450, 700), (50, 700)], [(100, 50), (100, 650), (400, 650), (400, 50)]):
        pen.moveTo(c[0]); [pen.lineTo(p) for p in c[1:]]; pen.closePath()
    for n in GLYPHES:
        g = glyphe(n, wght)
        gl = f.newGlyph(n); gl.width = g['chasse']; gl.unicodes = [_uni(GLYPHES[n][0])]
        pen = gl.getPen()
        for c in g['contours']:
            pen.moveTo(c[-1][-1])
            for s in c:
                if s[0] == 'L': pen.lineTo(s[1])
                else: pen.curveTo(*s[1:])
            pen.closePath()
    f.glyphOrder = noms
    f.lib['public.postscriptNames'] = {}
    return f


def construire(graisses):
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, '_ufo'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    sorties = []
    for w in graisses:
        p = os.path.join(tmp, f'{FAMILLE}-{GRAISSES[w]}.ufo')
        ufo(w).save(p, overwrite=True)
        for fmt, ext in (('ttf', 'ttf'), ('otf', 'otf')):
            dst = os.path.join(OUT, f'{FAMILLE}-{GRAISSES[w]}.{ext}')
            r = subprocess.run(['fontmake', '-u', p, '-o', fmt, '--output-path', dst, '--keep-overlaps'],
                               capture_output=True, text=True)
            if r.returncode: print(r.stderr[-3000:]); sys.exit(1)
        t = TTFont(os.path.join(OUT, f'{FAMILLE}-{GRAISSES[w]}.ttf'))
        t.flavor = 'woff2'; t.save(os.path.join(OUT, f'{FAMILLE}-{GRAISSES[w]}.woff2'))
        sorties.append(w); print('✓', w, GRAISSES[w])
    shutil.rmtree(tmp, ignore_errors=True)
    return sorties


if __name__ == '__main__':
    ws = [int(a) for a in sys.argv[1:]] or list(GRAISSES)
    construire(ws)
