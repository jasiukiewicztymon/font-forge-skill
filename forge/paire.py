"""paire.py — où le crénage pose la seconde lettre d'une paire, et le plus petit blanc réel entre les deux.

    python3 paire.py <style.json> "r a" "r.rond a" "t_t e"

Pour dessiner un bout en regardant la lettre qui suit (guide 10), il faut savoir OÙ elle sera. Par master et par
paire (noms de glyphes, variantes et ligatures comprises) :
    pas     chasse de la première lettre + crénage de la paire
    D       bord gauche de la seconde lettre, dans les cotes BRUTES de la première (celles de sa recette)
    blanc   plus petite distance d'encre à encre, en biais compris, en unités et en fûts, et où elle se trouve
            (cotes brutes de la première lettre)
Les contours sont découpés finement, droites comprises : mesuré de point à point sur un contour grossier, un blanc
paraît 15 u plus grand qu'il n'est.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import numpy as np
import build as B
from style import charger
from pen import flat


def points(cs, pas=3.0):
    """Points d'un glyphe, tous les `pas` u le long de ses contours (les droites aussi : flat ne les découpe pas)."""
    out = []
    for c in cs:
        p = flat(c, 60)
        for a, b in zip(p, p[1:]+p[:1]):
            n = max(1, int(np.hypot(b[0]-a[0], b[1]-a[1])//pas))
            out += [(a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n) for k in range(n)]
    return np.array(out)


def mesure(P, paires, dire=True):
    """{(fût, gauche, droite): (pas, D, blanc, lieu)} pour chaque master droit ; l'écrit si `dire`."""
    ms, fins, kerns, topo, bad, raw = B.family(P); res = {}
    for m in ms:
        if m['slant'] != 0: continue
        fin = fins[m['name']]; k = kerns[m['wght']]; gl = raw[m['name']][1]; out = []
        for L, R in paires:
            for n in (L, R):
                if n not in fin: sys.exit(f"paire : glyphe inconnu « {n} » (noms : python3 aide.py glyphes <style.json>)")
            a = points(fin[L]['cs']); pas = fin[L]['width']+k.get((L, R), 0)
            dx = a[:, 0].min()-points(B.contours_of(gl[L], topo))[:, 0].min()   # décalage d'approche de la première lettre
            b0 = points(fin[R]['cs']); b = b0+np.array([pas, 0.0])
            d = np.hypot(a[:, None, 0]-b[None, :, 0], a[:, None, 1]-b[None, :, 1]); i, _ = np.unravel_index(d.argmin(), d.shape)
            res[(m['w'], L, R)] = (pas, pas+b0[:, 0].min()-dx, float(d.min()), (a[i][0]-dx, a[i][1]))
            out.append(f"{L} {R} : pas {pas} (crénage {k.get((L, R), 0)}), D {res[(m['w'], L, R)][1]:.0f}, "
                       f"blanc {d.min():.0f} u = {d.min()/m['w']:.2f} fût en ({a[i][0]-dx:.0f}, {a[i][1]:.0f})")
        if dire: print(f"{m['wght']} (fût {m['w']:g})\n    " + '\n    '.join(out))
    return res


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    mesure(charger(sys.argv[1]), [tuple(x.split()) for x in sys.argv[2:]])
