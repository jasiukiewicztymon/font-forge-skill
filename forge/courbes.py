"""courbes.py — lire les TENDANCES DE COURBES d'une écriture (script, cursive) : comment ses lettres sont TRACÉES, pas
leurs contours. Pour s'en inspirer sans rien copier (guide 11) : on mesure des tendances, on les réécrit avec nos outils.

    python3 courbes.py police.ttf [--wght=400] [--png=out.png] [--lettres="a n o e"]

Pour chaque lettre, on peint le glyphe (pathops : la vraie forme), on en tire l'AXE du trait (squelette par
amincissement de Zhang-Suen) et, en chaque point de l'axe, l'ÉPAISSEUR (deux fois la distance au bord, chanfrein 3-4),
et la DIRECTION locale du trait (axe principal des points de l'axe voisins). On lit alors :

  PROPORTIONS  hauteur d'x, ascendantes, descendantes, capitales (en parts du corps) ; chasse du n et du o (en x).
  PENTE        l'angle des traits presque verticaux, pondéré par leur longueur : la pente de l'écriture.
  PLUME        l'épaisseur selon la direction du trait (par tranches de 15°) : où sont les pleins, où sont les déliés.
               Une plume large fait ses pleins dans une direction fixe et ses déliés à angle droit ; une plume pointue
               ou un pinceau les fait dans les traits proches de la pente ; un trait constant n'a pas de pente de plume.
  CONTRASTE    plein / délié : 90e et 10e centiles de l'épaisseur le long de l'axe.
  PANSE        l'ovale du o : rapport largeur / hauteur, inclinaison de son grand axe, et ses TOURNANTS — où la courbe
               tourne le plus serré (angle autour du centre, rayon en part de la hauteur d'x). Un ovale de script tourne
               serré en haut à droite et en bas à gauche (il est « pointu » dans l'axe de la pente).
  ARCHE        où l'arche du n quitte le fût (en part de la hauteur d'x) et où est son sommet (en part de la chasse).
  BOUCLES      les hampes et les jambages bouclés : contre-formes en plus de celles attendues (b d h k l, f g j y).
  LIAISONS     quelles paires de minuscules se TOUCHENT dans le texte (crénage et calt compris) et à quelle hauteur :
               liée (plus de 85 % des paires), semi-liée (de 25 à 85 %), détachée ; et, lettre par lettre, la part des
               voisines qu'elle rejoint à droite et à gauche (qui sort, qui entre).

Le relevé dit des TENDANCES (des rapports, des angles, des parts) : c'est elles qu'on réutilise, avec les outils de la
forge (attachee.py : Chemin, crochets, sorties), jamais un contour.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import io, math
import numpy as np
import pathops
from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.recordingPen import RecordingPen

MIN = 'abcdefghijklmnopqrstuvwxyz'


class _Plat(BasePen):
    """Contours aplatis (polylignes) d'un glyphe."""
    def __init__(self, gs, n=10):
        super().__init__(gs); self.polys = []; self.n = n
    def _moveTo(self, p): self.cur = [p]; self.polys.append(self.cur)
    def _lineTo(self, p): self.cur.append(p)
    def _curveToOne(self, a, b, c):
        p0 = self.cur[-1]
        for i in range(1, self.n+1):
            t = i/self.n; u = 1-t
            self.cur.append(tuple(u**3*p0[k]+3*u*u*t*a[k]+3*u*t*t*b[k]+t**3*c[k] for k in (0, 1)))
    def _qCurveToOne(self, a, b):
        p0 = self.cur[-1]
        for i in range(1, self.n+1):
            t = i/self.n; u = 1-t
            self.cur.append(tuple(u*u*p0[k]+2*u*t*a[k]+t*t*b[k] for k in (0, 1)))
    def _closePath(self): pass


class Police:
    def __init__(self, chemin, wght=None):
        f = TTFont(chemin)
        if 'fvar' in f and wght is not None:
            from fontTools.varLib import instancer
            f = instancer.instantiateVariableFont(f, {'wght': wght})
        self.f = f; self.upm = f['head'].unitsPerEm; self.gs = f.getGlyphSet(); self.cmap = f.getBestCmap()
        buf = io.BytesIO(); f.save(buf); self.data = buf.getvalue()

    def nom(self, c): return self.cmap.get(ord(c))

    def polys(self, nom):
        p = _Plat(self.gs); self.gs[nom].draw(p)
        return [q for q in p.polys if len(q) > 2]

    def forme(self, polys):
        """(morceaux, trous) : la vraie forme, contours superposés fusionnés."""
        path = pathops.Path()
        for q in polys:
            path.moveTo(*q[0])
            for p in q[1:]: path.lineTo(*p)
            path.close()
        path.fillType = pathops.FillType.WINDING
        res = pathops.simplify(path, fix_winding=True); rec = RecordingPen(); res.draw(rec)
        conts, cur = [], []
        for op, args in rec.value:
            if op in ('moveTo', 'lineTo'): cur.append(args[0])
            elif op == 'qCurveTo' or op == 'curveTo': cur += list(args)
            elif op in ('closePath', 'endPath'):
                if len(cur) > 2: conts.append(cur)
                cur = []
        aire = lambda q: 0.5*sum(q[i][0]*q[(i+1) % len(q)][1]-q[(i+1) % len(q)][0]*q[i][1] for i in range(len(q)))
        outs = [q for q in conts if aire(q) > 0]; holes = [q for q in conts if aire(q) <= 0]
        if sum(abs(aire(q)) for q in outs) < sum(abs(aire(q)) for q in holes): outs, holes = holes, outs
        return outs, holes


# ----------------------------------------------------------------------------- le trait : axe, épaisseur, direction
def peindre(outs, holes, pas):
    pts = [p for q in outs for p in q]
    x0, y0 = min(p[0] for p in pts)-3*pas, min(p[1] for p in pts)-3*pas
    W, H = int((max(p[0] for p in pts)-x0)/pas)+4, int((max(p[1] for p in pts)-y0)/pas)+4
    im = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(im)
    aire = lambda q: abs(sum(q[i][0]*q[(i+1) % len(q)][1]-q[(i+1) % len(q)][0]*q[i][1] for i in range(len(q))))
    for q, v in sorted([(o, 1) for o in outs]+[(h, 0) for h in holes], key=lambda t: -aire(t[0])):
        dr.polygon([((p[0]-x0)/pas, H-1-(p[1]-y0)/pas) for p in q], fill=v)
    return np.array(im, dtype=np.uint8), (x0, y0, H)


def amincir(A):
    """Zhang-Suen : l'axe du trait, un pixel d'épaisseur."""
    I = A.copy()
    while True:
        change = False
        for etape in (0, 1):
            P = np.pad(I, 1)
            p2, p3, p4, p5 = P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:], P[2:, 2:]
            p6, p7, p8, p9 = P[2:, 1:-1], P[2:, :-2], P[1:-1, :-2], P[:-2, :-2]
            B = p2.astype(int)+p3+p4+p5+p6+p7+p8+p9
            seq = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
            Acnt = sum(((seq[i] == 0) & (seq[i+1] == 1)).astype(int) for i in range(8))
            c = ((p2*p4*p6 == 0) & (p4*p6*p8 == 0)) if etape == 0 else ((p2*p4*p8 == 0) & (p2*p6*p8 == 0))
            m = (I == 1) & (B >= 2) & (B <= 6) & (Acnt == 1) & c
            if m.any(): I[m] = 0; change = True
        if not change: return I


def distance(A):
    """Distance au bord (chanfrein 3-4, en pixels)."""
    INF = 10**6; D = np.where(A > 0, INF, 0).astype(np.int64); H, W = D.shape
    for y in range(H):
        for x in range(W):
            if D[y, x]:
                v = D[y, x]
                if x: v = min(v, D[y, x-1]+3)
                if y:
                    v = min(v, D[y-1, x]+3)
                    if x: v = min(v, D[y-1, x-1]+4)
                    if x < W-1: v = min(v, D[y-1, x+1]+4)
                D[y, x] = v
    for y in range(H-1, -1, -1):
        for x in range(W-1, -1, -1):
            if D[y, x]:
                v = D[y, x]
                if x < W-1: v = min(v, D[y, x+1]+3)
                if y < H-1:
                    v = min(v, D[y+1, x]+3)
                    if x < W-1: v = min(v, D[y+1, x+1]+4)
                    if x: v = min(v, D[y+1, x-1]+4)
                D[y, x] = v
    return D/3.0


def axe(police, nom, pas):
    """Points de l'axe du trait d'un glyphe : [(x, y, épaisseur, direction°)] dans les unités de la police, et le nombre
    de contre-formes."""
    outs, holes = police.forme(police.polys(nom))
    if not outs: return [], 0
    A, (x0, y0, H) = peindre(outs, holes, pas)
    S = amincir(A); D = distance(A)
    ys, xs = np.nonzero(S)
    P = np.stack([xs, ys], 1).astype(float); out = []
    for i in range(len(P)):
        d2 = ((P-P[i])**2).sum(1); voisins = P[d2 <= 16]
        if len(voisins) < 3: continue
        c = voisins-voisins.mean(0); u, s, vt = np.linalg.svd(c, full_matrices=False)
        dx, dy = vt[0]; ang = math.degrees(math.atan2(-dy, dx)) % 180.0     # image : y vers le bas
        out.append((x0+P[i, 0]*pas, y0+(H-1-P[i, 1])*pas, 2*D[ys[i], xs[i]]*pas, ang))
    return out, len(holes)


# ----------------------------------------------------------------------------- les mesures
def pente(points):
    """Angle des traits presque verticaux (à 35° près), pondéré : positif = penché à droite."""
    a = [90.0-p[3] for p in points if abs(p[3]-90.0) < 35.0]
    return float(np.median(a)) if a else 0.0


def plume(points):
    """Épaisseur moyenne par tranche de direction (15°) : {direction: épaisseur}."""
    b = {}
    for _, _, e, a in points: b.setdefault(int(a//15)*15, []).append(e)
    return {k: float(np.median(v)) for k, v in sorted(b.items()) if len(v) > 8}


def boucle_ordonnee(points, cx, cy):
    """Les points de l'axe d'un anneau, rangés par angle autour de son centre."""
    return sorted(points, key=lambda p: math.atan2(p[1]-cy, p[0]-cx))


def panse(police, pas):
    """L'ovale du o : (largeur/hauteur, inclinaison du grand axe, [(angle, rayon/x)] des deux tournants les plus serrés)."""
    nom = police.nom('o'); pts, _ = axe(police, nom, pas)
    if len(pts) < 20: return None
    X = np.array([(p[0], p[1]) for p in pts]); c = X.mean(0)
    u, s, vt = np.linalg.svd(X-c, full_matrices=False)
    gx, gy = vt[0]; incl = math.degrees(math.atan2(gy, gx)) % 180.0
    larg = X[:, 0].max()-X[:, 0].min(); haut = X[:, 1].max()-X[:, 1].min()
    o = boucle_ordonnee(pts, *c); n = len(o); k = max(3, n//24)
    tour = []
    for i in range(n):
        a = o[(i-k) % n]; b = o[i]; d = o[(i+k) % n]
        v1 = (b[0]-a[0], b[1]-a[1]); v2 = (d[0]-b[0], d[1]-b[1])
        L = math.hypot(*v1)+math.hypot(*v2)
        th = abs(math.atan2(v1[0]*v2[1]-v1[1]*v2[0], v1[0]*v2[0]+v1[1]*v2[1]))
        if L > 0 and th > 1e-6: tour.append((L/2/th, math.degrees(math.atan2(b[1]-c[1], b[0]-c[0])) % 360.0))
    tour.sort(); serres = []
    for r, ang in tour:
        if all(min(abs(ang-a2), 360-abs(ang-a2)) > 60 for _, a2 in serres): serres.append((r, ang))
        if len(serres) == 2: break
    return larg/haut, incl, serres


def arche(police, pas, X):
    """Où l'arche du n quitte le fût : la hauteur (en x) du premier point de l'axe, en montant, qui s'écarte du fût de
    gauche vers la droite ; et la place du sommet de l'arche (en part de la largeur de l'axe)."""
    pts, _ = axe(police, police.nom('n'), pas)
    if not pts: return None
    xs = [p[0] for p in pts]; xg, xd = min(xs), max(xs); larg = xd-xg
    fut = [p for p in pts if p[0] < xg+0.22*larg]
    if not fut: return None
    yb = min(p[1] for p in pts)
    # le fût : la droite des points de gauche ; l'arche : les points à plus de 0,25 largeur à droite du fût, au-dessus
    # de la mi-hauteur. La naissance : le plus bas point de l'arche qui touche encore la bande du fût.
    def x_fut(y):
        sel = [p[0] for p in fut if abs(p[1]-y) < 0.06*X]
        return min(sel) if sel else xg
    milieu = [p for p in pts if xg+0.25*larg < p[0] < xd-0.25*larg]
    if not milieu: return None
    som = max(milieu, key=lambda p: p[1])
    gauche = [p for p in pts if x_fut(p[1])+0.10*larg < p[0] < som[0] and p[1] > yb+0.2*X]
    nais = min(gauche, key=lambda p: p[1])[1] if gauche else None
    return ((nais-yb)/X if nais is not None else None), (som[0]-xg)/larg, (som[1]-yb)/X


def proportions(police):
    def ext(c, haut=True):
        n = police.nom(c)
        if not n: return None
        ys = [p[1] for q in police.polys(n) for p in q]
        return (max(ys) if haut else min(ys)) if ys else None
    u = police.upm
    X = ext('x'); res = dict(x=X/u, asc=ext('l')/u if ext('l') else None, desc=ext('p', False)/u if ext('p', False) else None,
                             cap=ext('H')/u if ext('H') else None)
    hm = police.f['hmtx']
    res['n'] = hm[police.nom('n')][0]/X; res['o'] = hm[police.nom('o')][0]/X
    return res


def boucles(police, pas):
    """Contre-formes en plus de celles attendues : les hampes et jambages bouclés."""
    attendu = {c: 0 for c in 'hkl fjy'.replace(' ', '')}; attendu.update(b=1, d=1, g=1)
    out = {}
    for c, a in attendu.items():
        n = police.nom(c)
        if n:
            _, holes = police.forme(police.polys(n))
            gros = [h for h in holes if abs(sum(h[i][0]*h[(i+1) % len(h)][1]-h[(i+1) % len(h)][0]*h[i][1] for i in range(len(h))))/2 > (0.03*police.upm)**2]
            out[c] = len(gros)-a
    return out


def liaisons(police):
    """Paires de minuscules qui se touchent dans le texte (HarfBuzz : calt et crénage compris)."""
    import uharfbuzz as hb
    face = hb.Face(police.data); font = hb.Font(face); u = police.upm
    def encre(texte):
        buf = hb.Buffer(); buf.add_str(texte); buf.guess_segment_properties(); hb.shape(font, buf, {})
        x = 0; res = []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            nom = police.f.getGlyphOrder()[info.codepoint]
            res.append([[(p[0]+x+pos.x_offset, p[1]+pos.y_offset) for p in q] for q in police.polys(nom)])
            x += pos.x_advance
        return res
    YS = np.arange(-0.3*u, 1.0*u, u/200.0)
    def profil(polys, droite):
        v = np.full(len(YS), np.nan)
        for q in polys:
            for i in range(len(q)):
                (x1, y1), (x2, y2) = q[i], q[(i+1) % len(q)]
                if y1 == y2: continue
                sel = (YS >= min(y1, y2)) & (YS < max(y1, y2))
                if sel.any():
                    xs = x1+(YS[sel]-y1)*(x2-x1)/(y2-y1); idx = np.where(sel)[0]
                    v[idx] = np.fmax(v[idx], xs) if droite else np.fmin(v[idx], xs)
        return v
    lie, hauteurs, sortie, entree = {}, [], {c: 0 for c in MIN}, {c: 0 for c in MIN}
    for a in MIN:
        for b in MIN:
            g = encre('n'+a+b+'n')                       # au milieu d'un mot : les formes du texte courant
            if len(g) != 4: continue
            ecart = profil(g[2], False)-profil(g[1], True)
            if (~np.isnan(ecart)).any():
                m = float(np.nanmin(ecart)); touche = m <= 0.004*u
                lie[a+b] = touche
                if touche:
                    sortie[a] += 1; entree[b] += 1; hauteurs.append(float(YS[np.nanargmin(ecart)])/u)
    return lie, hauteurs, sortie, entree


def releve(chemin, wght=None):
    police = Police(chemin, wght); u = police.upm; pas = u/220.0
    P = proportions(police); X = P['x']*u
    pts = []
    for c in 'abcdeghmnopqu':
        n = police.nom(c)
        if n: pts += axe(police, n, pas)[0]
    lie, hauteurs, sortie, entree = liaisons(police)
    part = sum(lie.values())/max(1, len(lie))
    return dict(nom=police.f['name'].getDebugName(4), P=P, pente=pente(pts), plume=plume(pts),
                contraste=(float(np.percentile([p[2] for p in pts], 90))/max(1e-6, float(np.percentile([p[2] for p in pts], 10)))) if pts else 0,
                plein=float(np.percentile([p[2] for p in pts], 90))/X if pts else 0,
                panse=panse(police, pas), arche=arche(police, pas, X), boucles=boucles(police, pas),
                liaisons=part, hauteurs=hauteurs, sortie=sortie, entree=entree, police=police)


def imprimer(r):
    P = r['P']
    print(f"=== {r['nom']}")
    print(f"PROPORTIONS  x {P['x']:.3f} · ascendantes {P['asc']:.3f} · descendantes {P['desc']:.3f} · capitales {P['cap']:.3f}"
          f" (en corps) ; chasse du n {P['n']:.2f} x, du o {P['o']:.2f} x")
    print(f"PENTE        {r['pente']:.1f}°")
    pl = r['plume']
    if pl:
        kmax = max(pl, key=pl.get); kmin = min(pl, key=pl.get)
        print(f"PLUME        pleins vers {kmax}-{kmax+15}° ({pl[kmax]:.0f} u), déliés vers {kmin}-{kmin+15}° ({pl[kmin]:.0f} u) ; "
              + ' '.join(f"{k}°:{v:.0f}" for k, v in pl.items()))
    print(f"CONTRASTE    {r['contraste']:.1f} (plein {r['plein']:.3f} x)")
    if r['panse']:
        a, i, s = r['panse']
        print(f"PANSE        o : largeur/hauteur {a:.2f}, grand axe à {i:.0f}° ; tournants serrés : "
              + ', '.join(f"{ang:.0f}° (rayon {rad/(P['x']*r['police'].upm):.2f} x)" for rad, ang in s))
    if r['arche']:
        nais, xs, ys = r['arche']
        print(f"ARCHE        n : naît à {nais:.2f} x dans le fût ; sommet à {xs:.2f} de la largeur, {ys:.2f} x de haut"
              if nais is not None else f"ARCHE        n : sommet à {xs:.2f} de la largeur")
    print(f"BOUCLES      " + ' '.join(f"{c}:{'boucle' if v > 0 else '—'}" for c, v in r['boucles'].items()))
    h = r['hauteurs']
    genre = 'liée' if r['liaisons'] > 0.85 else 'semi-liée' if r['liaisons'] > 0.25 else 'détachée'
    print(f"LIAISONS     {100*r['liaisons']:.0f} % des paires se touchent : {genre}"
          + (f" ; hauteur des jonctions : médiane {np.median(h):.2f} corps (bas {np.percentile(h, 10):.2f}, haut {np.percentile(h, 90):.2f})" if h else ''))
    s, e = r['sortie'], r['entree']
    print("  sort vers (part des 26 voisines) : " + ' '.join(f"{c}{100*s[c]//26}" for c in MIN))
    print("  entre après                       : " + ' '.join(f"{c}{100*e[c]//26}" for c in MIN))


def main(a):
    if len(a) < 2: sys.exit(__doc__)
    opts = {x.split('=')[0]: x.split('=')[1] if '=' in x else True for x in a if x.startswith('--')}
    for chemin in [x for x in a[1:] if not x.startswith('--')]:
        r = releve(chemin, float(opts['--wght']) if '--wght' in opts else None); imprimer(r)


if __name__ == '__main__':
    main(sys.argv)
