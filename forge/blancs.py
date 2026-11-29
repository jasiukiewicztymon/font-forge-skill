"""blancs.py — mesurer le blanc entre les lettres d'une police CONSTRUITE (la tienne ou une référence), graisse par graisse.

    python3 blancs.py police.ttf                  aux graisses mini, défaut et maxi de la police
    python3 blancs.py police.ttf 300 500 700      aux graisses demandées
    python3 blancs.py police.ttf 700 --paires 30  avec les 30 paires les plus serrées

Pour chaque graisse : l'épaisseur du fût, l'espace entre les mots, le blanc entre deux fûts (n n), et surtout le plus
PETIT blanc d'encre à encre entre deux lettres voisines, crénage compris, pour toutes les paires de minuscules, de
capitale + minuscule et de lettre + ponctuation. Tout est donné en unités (sur 1000) et en parts du fût.

À quoi ça sert. De loin ou en petit corps, deux lettres séparées par un blanc bien plus fin que leurs traits se lisent
comme une seule tache : elles « bavent ». Le repère n'est donc pas « elles ne se touchent pas » mais « le plus petit
blanc reste proche de l'épaisseur d'un trait fin ». La commande sert à relever ce repère sur une police de référence
et à vérifier la tienne. Le texte est mis en forme avec HarfBuzz : c'est le crénage réel de la police qui est mesuré.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import io, math
import numpy as np
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.basePen import BasePen

YS = np.arange(-320, 1000, 6)+3.0
BAS = 'abcdefghijklmnopqrstuvwxyz'
CAP = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
PON = '.,;:!?\'’-»'


class _Flat(BasePen):
    def __init__(self, gs, s, n=8):
        super().__init__(gs); self.polys = []; self.s = s; self.n = n

    def _moveTo(self, p): self.cur = [(p[0]*self.s, p[1]*self.s)]; self.polys.append(self.cur)
    def _lineTo(self, p): self.cur.append((p[0]*self.s, p[1]*self.s))

    def _curveToOne(self, a, b, c):
        p0 = self.cur[-1]; s = self.s; a, b, c = [(q[0]*s, q[1]*s) for q in (a, b, c)]
        for i in range(1, self.n+1):
            t = i/self.n; u = 1-t
            self.cur.append(tuple(u*u*u*p0[j]+3*u*u*t*a[j]+3*u*t*t*b[j]+t*t*t*c[j] for j in (0, 1)))


def profil(polys):
    mn = np.full(len(YS), np.nan); mx = np.full(len(YS), np.nan)
    for pts in polys:
        for i in range(len(pts)):
            (x1, y1), (x2, y2) = pts[i], pts[(i+1) % len(pts)]
            if y1 == y2: continue
            sel = (YS >= min(y1, y2)) & (YS < max(y1, y2))
            if not sel.any(): continue
            xs = x1+(YS[sel]-y1)*(x2-x1)/(y2-y1); idx = np.where(sel)[0]
            mn[idx] = np.fmin(mn[idx], xs); mx[idx] = np.fmax(mx[idx], xs)
    return mn, mx


def proche(droite, gauche, portee=240.0, pas=6.0):
    """Plus petite distance d'encre à encre entre un bord droit et un bord gauche (par rang), biais compris."""
    nsh = int(math.ceil(portee/pas)); best = 1e9
    for s in range(-nsh, nsh+1):
        if s == 0: g = droite+gauche
        elif s > 0: g = droite[s:]+gauche[:-s]
        else: g = droite[:s]+gauche[-s:]
        g = g[~np.isnan(g)]
        if not len(g): continue
        d = g if s == 0 else np.hypot(np.maximum(g, 0.0), abs(s)*pas)
        best = min(best, float(d.min()))
    return best


class Police:
    """Une police figée à une graisse : contours aplatis (sur 1000), avances et crénage réels (HarfBuzz)."""
    def __init__(self, chemin, wght=None):
        f = TTFont(chemin); self.axes = {}
        if 'fvar' in f:
            self.axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in f['fvar'].axes}
            loc = {t: d for t, (lo, d, hi) in self.axes.items()}
            if 'wght' in loc and wght is not None: loc['wght'] = max(self.axes['wght'][0], min(self.axes['wght'][2], float(wght)))
            f = instancer.instantiateVariableFont(f, loc)
        buf = io.BytesIO(); f.save(buf); self.data = buf.getvalue()
        self.f = f; self.s = 1000.0/f['head'].unitsPerEm; self.gs = f.getGlyphSet(); self.cm = f.getBestCmap()
        self.hb = hb.Font(hb.Face(self.data)); self._p = {}
        self.xh = (getattr(f['OS/2'], 'sxHeight', 0) or 500/self.s)*self.s

    def a(self, ch): return ord(ch) in self.cm

    def polys(self, ch):
        pen = _Flat(self.gs, self.s); self.gs[self.cm[ord(ch)]].draw(pen); return [p for p in pen.polys if len(p) > 2]

    def prof(self, ch):
        if ch not in self._p: self._p[ch] = profil(self.polys(ch))
        return self._p[ch]

    def avance(self, texte):
        """Avance de chaque glyphe du texte, crénage compris (unités sur 1000)."""
        b = hb.Buffer(); b.add_str(texte); b.guess_segment_properties(); hb.shape(self.hb, b, {'kern': True, 'liga': False})
        return [p.x_advance*self.s for p in b.glyph_positions]

    def blanc(self, g, d):
        """Plus petit blanc d'encre à encre entre g puis d, crénage compris."""
        adv = self.avance(g+d)[0]
        return proche(adv-self.prof(g)[1], self.prof(d)[0])

    def fut(self):
        """Épaisseur du fût : le trait du l (ou du I) à mi-hauteur d'x."""
        for ch in 'lI':
            if not self.a(ch): continue
            mn, mx = self.prof(ch); z = (YS > 0.35*self.xh) & (YS < 0.65*self.xh)
            w = (mx-mn)[z]; w = w[~np.isnan(w)]
            if len(w): return float(np.median(w))
        return 80.0

    def entre_futs(self):
        mn, mx = self.prof('n'); z = (YS > 0.25*self.xh) & (YS < 0.6*self.xh); adv = self.avance('nn')[0]
        return float(np.nanmean((adv-mx+mn)[z]))


def releve(pol):
    """{'fut', 'espace', 'nn', 'paires': [(blanc, 'ab'), ...] triées du plus serré au plus lâche}."""
    bas = [c for c in BAS if pol.a(c)]; cap = [c for c in CAP if pol.a(c)]; pon = [c for c in PON if pol.a(c)]
    paires = [(pol.blanc(a, b), a+b) for a in bas for b in bas]
    paires += [(pol.blanc(a, b), a+b) for a in cap for b in bas]
    paires += [(pol.blanc(a, b), a+b) for a in bas for b in pon]
    paires.sort()
    return dict(fut=pol.fut(), espace=pol.avance(' ')[0] if pol.a(' ') else 0.0, nn=pol.entre_futs(), paires=paires)


def resume(R):
    f = R['fut']; v = np.array([p[0] for p in R['paires']])
    return dict(fut=f, espace=R['espace'], nn=R['nn'], mini=float(v.min()), p05=float(np.percentile(v, 5)),
                mediane=float(np.median(v)), sous_tiers=int((v < f/3.0).sum()), sous_demi=int((v < f/2.0).sum()), n=len(v))


def main(a):
    opts = [x for x in a if x.startswith('--')]; a = [x for x in a if not x.startswith('--')]
    if len(a) < 2: sys.exit(__doc__)
    npaires = 12
    if '--paires' in opts and a[-1].isdigit() and len(a) > 2: npaires = int(a.pop())
    ax = Police(a[1]).axes.get('wght')
    graisses = [float(x) for x in a[2:]] or (list(dict.fromkeys(ax)) if ax else [None])
    print(f"{os.path.basename(a[1])}")
    print("graisse   fût  espace  blanc n-n   plus petit blanc      5 % des paires sous   médiane   paires sous 1/3 de fût")
    for g in graisses:
        R = releve(Police(a[1], g)); S = resume(R); f = S['fut']
        print(f"{'—' if g is None else format(g, 'g'):>7s} {f:5.0f}  {S['espace']:5.0f}   {S['nn']:4.0f} ({S['nn']/f:.2f})   {S['mini']:4.0f} u ({S['mini']/f:.2f} fût)"
              f"     {S['p05']:4.0f} u ({S['p05']/f:.2f})      {S['mediane']:4.0f} u    {S['sous_tiers']} sur {S['n']}")
        print("        les plus serrées : " + '  '.join(f"{p}:{b:.0f}" for b, p in R['paires'][:npaires]))


if __name__ == '__main__':
    main(sys.argv)
