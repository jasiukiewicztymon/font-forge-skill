"""variable.py — Gabarit en police variable (axe wght 100–900).

Leçon de l'ancien moteur : le code est la source de vérité, les masters n'en sont que des échantillons. On part
de deux masters (100 et 900) et on regarde TOUTES les graisses de 25 en 25 : là où la police interpolée s'écarte
du dessin exact de plus de TOL unités, on ajoute un master intermédiaire à cet endroit (l'« état intermédiaire »
qui répare). On recommence jusqu'à ce que l'écart tienne partout.

    python3 variable.py            # choisit les masters, construit out_gabarit/Gabarit[wght].ttf / .woff2
"""
import os, shutil, subprocess, sys
import ufoLib2
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools.ttLib import TTFont
from dessin import glyphe, GRAISSES
from recettes import GLYPHES
import lisse
import construire

TOL = 2.0
PAS = lisse.PAS
TESTS = list(range(100, 901, PAS))


def points(nom, w):
    g = glyphe(nom, w)
    pts = [g['chasse']]
    for c in g['contours']:
        for s in c:
            for p in s[1:]: pts.extend(p)
    return pts


def ecart(nom, w, masters):
    lo = max(m for m in masters if m <= w); hi = min(m for m in masters if m >= w)
    if lo == hi: return 0.0
    a, b, v = points(nom, lo), points(nom, hi), points(nom, w)
    if not (len(a) == len(b) == len(v)): return float('inf')
    t = (w-lo)/(hi-lo)
    return max(abs(x+(y-x)*t-z) for x, y, z in zip(a, b, v))


def choisir_masters(noms, verbeux=True):
    masters = [100, 900]
    while True:
        pire = (0.0, None, None)
        for w in TESTS:
            if w in masters: continue
            for n in noms:
                e = ecart(n, w, masters)
                if e > pire[0]: pire = (e, w, n)
        if verbeux: print(f'masters {masters} : écart max {pire[0]:.2f} u ({pire[2]} à {pire[1]})')
        if pire[0] <= TOL or pire[1] is None: return masters, pire
        masters = sorted(masters+[pire[1]])


def incompatibles(noms):
    out = []
    for n in noms:
        sig = None
        for w in TESTS:
            g = glyphe(n, w)
            s = [''.join(x[0] for x in c) for c in g['contours']]
            if sig is None: sig = s
            elif s != sig: out.append(n); break
    return out


def construire_variable(masters):
    out = construire.OUT
    tmp = os.path.join(out, '_var'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    ds = DesignSpaceDocument()
    ax = AxisDescriptor(); ax.name, ax.tag, ax.minimum, ax.default, ax.maximum = 'Weight', 'wght', 100, 400, 900
    ds.addAxis(ax)
    if 400 not in masters: masters = sorted(masters+[400])          # le master par défaut doit exister
    for w in masters:
        p = os.path.join(tmp, f'Gabarit-m{w}.ufo')
        f = construire.ufo(w, arrondi=False); f.info.styleName = f'm{w}'; f.save(p, overwrite=True)
        s = SourceDescriptor(); s.path = p; s.location = {'Weight': w}; s.familyName = 'Gabarit'
        s.styleName = f'm{w}'
        ds.addSource(s)
    for w, nm in GRAISSES.items():
        i = InstanceDescriptor(); i.familyName = 'Gabarit'; i.styleName = nm; i.location = {'Weight': w}
        i.name = f'Gabarit {nm}'; ds.addInstance(i)
    dsp = os.path.join(tmp, 'Gabarit.designspace'); ds.write(dsp)
    dst = os.path.join(out, 'Gabarit[wght].ttf')
    r = subprocess.run(['fontmake', '-m', dsp, '-o', 'variable', '--output-path', dst], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-4000:]); sys.exit(1)
    t = TTFont(dst); t.flavor = 'woff2'; t.save(os.path.join(out, 'Gabarit[wght].woff2'))
    shutil.rmtree(tmp, ignore_errors=True)
    return dst, masters


if __name__ == '__main__':
    noms = list(GLYPHES)
    inc = incompatibles(noms)
    if inc: print('INCOMPATIBLES (pas de police variable possible) :', inc); sys.exit(1)
    m, pire = choisir_masters(noms)
    dst, m = construire_variable(m)
    open(os.path.join(construire.OUT, 'masters.txt'), 'w').write(
        f'{len(m)} masters ({", ".join(map(str, m))}) ; écart maximal entre la police interpolée et le dessin exact : '
        f'{pire[0]:.1f} unités sur 1000 (contrôlé de 25 en 25).')
    print('✓', dst, 'masters', m)
