"""rythme.py — le RYTHME des blancs : entre deux lettres voisines, le blanc doit paraître le même partout.

    python3 rythme.py style.json [graisse]          tableau : côtés de lettres trop lâches / trop serrés, pires paires
    python3 rythme.py style.json 800 image.png "mot1 mot2"   image : les blancs mesurés, dessinés entre les lettres

Mesure : entre deux lettres, à chaque hauteur de la bande où elles se font face (ligne de base -> hauteur d'x pour
les bas de casse, -> hauteur de capitale pour les capitales et les chiffres), la distance d'encre à encre, crénage
compris. Un blanc qui s'enfonce dans une lettre ouverte (c, e, r, T, L…) ne compte que jusqu'à une profondeur
limite (1,5 fois le blanc de référence). On compare la moyenne à celle de la paire de référence : n n (ou H H). 1,00 = même blanc.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import json, sys
from style import charger
import numpy as np
import build as B

LC = 'abcdefghijklmnopqrstuvwxyz'
UC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
FIG = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']


class Rythme:
    def __init__(self, P, fin, kern, cap=1.5):
        self.P, self.fin, self.kern = P, fin, kern
        self.X, self.CAP = P['xh'], P['cap']
        self.prof = {n: B.profile(d['cs']) for n, d in fin.items() if d['cs'] and d['case'] != 'mark'}
        self.cap = cap                                         # un blanc ne compte que jusqu'à 1,5 fois le blanc de référence
        self.ref = {'x': self._raw('n', 'n', 'x'), 'c': self._raw('H', 'H', 'c')}

    def zone(self, L, R):
        cl, cr = self.fin[L]['case'], self.fin[R]['case']
        return 'x' if 'lc' in (cl, cr) else 'c'

    def gaps(self, L, R, zone=None):
        """Distance d'encre à encre à chaque hauteur de la bande (nan = l'une des deux n'a pas d'encre là)."""
        zone = zone or self.zone(L, R)
        hi = self.X if zone == 'x' else self.CAP
        z = (B.YS >= 0) & (B.YS <= hi)
        gap = (self.fin[L]['width']-self.prof[L][1])+self.prof[R][0]+self.kern.get((L, R), 0)
        return gap[z], B.YS[z]

    def _raw(self, L, R, zone):
        g, _ = self.gaps(L, R, zone)
        return float(np.nanmean(g))

    def blanc(self, L, R):
        """(blanc moyen plafonné, rapport au blanc de référence, plus petite distance)."""
        zone = self.zone(L, R); g, _ = self.gaps(L, R, zone); ref = self.ref[zone]
        cap = self.cap*ref
        gz = np.where(np.isnan(g), cap, np.minimum(g, cap))
        return float(gz.mean()), float(gz.mean()/ref), (float(np.nanmin(g)) if (~np.isnan(g)).any() else cap)

    def cotes(self, names):
        """Pour chaque lettre : rapport moyen de son côté gauche et de son côté droit, face à un fût et à une ronde."""
        out = {}
        for n in names:
            if n not in self.prof: continue
            lc = self.fin[n]['case'] == 'lc'
            S, O = ('n', 'o') if lc else ('H', 'O')
            g = np.mean([self.blanc(S, n)[1], self.blanc(O, n)[1]])
            d = np.mean([self.blanc(n, S)[1], self.blanc(n, O)[1]])
            out[n] = (float(g), float(d))
        return out


def upright(P, wght):
    """(glyphes finis, crénage) du master droit le plus proche de `wght` — ou interpolés si la graisse est entre deux."""
    ms, fins, kerns, topo, bad, raw = B.family(P)
    wgs = sorted(kerns)
    w = min(wgs, key=lambda v: abs(v-wght))
    m = next(m for m in ms if m['wght'] == w and m['slant'] == 0)
    return fins[m['name']], kerns[w], w


def report(P, wght, lo=0.80, hi=1.22):
    fin, kern, w = upright(P, wght)
    R = Rythme(P, fin, kern)
    print(f"{P['family']} — graisse {w} — blanc de référence : n n = {R.ref['x']:.0f} u, H H = {R.ref['c']:.0f} u")
    print(f"(contre-forme du n : {contre_n(fin):.0f} u ; blanc n n / contre-forme = {R.ref['x']/contre_n(fin):.2f})")
    names = [c for c in LC+UC]+FIG
    cs = R.cotes(names)
    bad = [(n, g, d) for n, (g, d) in cs.items() if not (lo <= g <= hi and lo <= d <= hi)]
    print(f'côtés de lettres hors de {lo:.2f}–{hi:.2f} (1,00 = le blanc de n n) :')
    for n, g, d in bad: print(f'   {n:6s} gauche {g:.2f}   droite {d:.2f}')
    if not bad: print('   aucun')
    pairs = []
    for a in names:
        for b in names:
            if a in R.prof and b in R.prof:
                ca, cb = fin[a]['case'], fin[b]['case']
                if ca == 'lc' and cb == 'uc': continue
                if 'fig' in (ca, cb) and ca != cb: continue
                pairs.append((R.blanc(a, b)[1], a, b))
    pairs.sort()
    print('paires les plus serrées :', '  '.join(f'{a}{b} {r:.2f}' for r, a, b in pairs[:10]))
    print('paires les plus lâches  :', '  '.join(f'{a}{b} {r:.2f}' for r, a, b in pairs[-10:]))
    return R, cs, pairs


def contre_n(fin):
    mn, mx = B.profile(fin['n']['cs'])
    # largeur intérieure du n à mi-hauteur d'x : entre les deux fûts (on la lit sur un rang de balayage)
    import analyse as A
    polys = [B.flat(c, 8) for c in fin['n']['cs']]
    ys = [p[1] for q in polys for p in q]; y = min(ys)+0.4*(max(ys)-min(ys))
    runs = A.runs(polys, y, 1)
    return runs[1][0]-runs[0][1] if len(runs) >= 2 else float('nan')


def image(P, wght, out, text, size=0.5):
    """Dessine le texte et, entre chaque paire, une barre dont la largeur est le blanc mesuré (rouge si hors rythme)."""
    from PIL import Image, ImageDraw
    fin, kern, w = upright(P, wght); R = Rythme(P, fin, kern)
    cm = {u: n for n, d in fin.items() for u in d['uni']}
    words = text.split(' '); H = int((P['asc']-P['dsc']+260)*size)
    img = Image.new('RGB', (2600, H*len(words)+20), (255, 255, 255)); d = ImageDraw.Draw(img)
    for r, word in enumerate(words):
        names = [cm[ord(c)] for c in word if ord(c) in cm]
        x = 40/size; base = (r+1)*H-int((-P['dsc']+150)*size)
        for i, n in enumerate(names):
            if i:
                x += kern.get((names[i-1], n), 0)
                _, ratio, _ = R.blanc(names[i-1], n)
                col = (210, 51, 31) if not 0.80 <= ratio <= 1.22 else (150, 150, 158)
                d.text((x*size-14, base+int(40*size)), f'{ratio:.2f}'.replace('.', ','), fill=col)
            for s, g in fin[n]['cs']:
                pts = [((x+p[0])*size, base-p[1]*size) for p in B.flat((s, g), 8)]
                d.polygon(pts, fill=(20, 20, 23))
            x += fin[n]['width']
    img.save(out)


if __name__ == '__main__':
    P = charger(sys.argv[1]); wght = int(sys.argv[2]) if len(sys.argv) > 2 else P['default_wght']
    if len(sys.argv) > 4: image(P, wght, sys.argv[3], sys.argv[4])
    else: report(P, wght)
