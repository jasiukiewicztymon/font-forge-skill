#!/usr/bin/env python3
"""croquis.py — LES MOUVEMENTS D'UNE ÉCRITURE, d'après des croquis au stylet ou à la souris (la page de capture de
gabarit_ecriture.py) : découper les essais, effacer le tremblé, réduire chaque trait à quelques nœuds aux extrêmes
(règle 67) et relever comment la main a tracé (le ductus).

    python3 croquis.py traits.json|dossier_de_cases/ [-o squelettes.json] [--png planche.png] [--cases min-a,min-b]

Entrée : l'export de la page de capture ({"cases": {id: case}}), une case seule, ou un dossier de cases (une par
fichier, comme la base de la page). Une case : {"lire": "a", "traits": [{"x": [...], "y": [...], "t": [...]}]}, en
unités de police (ligne de base 0, hauteur d'x 450, y vers le haut).

Pour chaque case :
  1. LES ESSAIS. Plusieurs lettres dans une case (« a a a ») : les traits sont groupés par l'étendue qu'ils couvrent en
     largeur (deux traits qui se chevauchent ou se suivent de près font la même lettre) ; un point (i, j) rejoint
     l'essai le plus proche.
  2. LE TREMBLÉ. Chaque trait est rééchantillonné tous les 3 u, coupé à ses COINS (un rebroussement, la pointe d'un v,
     l'angle d'un z : là où il tourne de plus de 70° en 18 u), débarrassé de ses accrocs (un coin à moins de 20 u d'un
     bout), puis lissé morceau par morceau (gaussienne, les bouts et leur tangente gardés).
  3. LA MISE À L'ÉCHELLE. Chaque essai est redressé (sa pente, mesurée sur ses traits presque verticaux, est retirée :
     on la redonne ensuite, au choix) et ses niveaux mesurés — le bas de ses fûts et de ses panses, le haut de son corps,
     de ses hampes, de ses jambages — sont ramenés sur ceux de la police (0, 450, 760, −250) par une échelle par paliers.
  4. AU PROPRE. Les nœuds : les bouts, les coins, et les EXTRÊMES (où la courbe change de sens en hauteur ou en largeur,
     d'au moins 10 u) ; la tangente y est horizontale ou verticale. Entre deux nœuds, UNE cubique aux tangentes fixées
     (moindres carrés sur la longueur des poignées), coupée en deux seulement si elle s'écarte du trait lissé de plus de
     `tol` ; presque droite, une droite.

Sortie (JSON) : pour chaque case et chaque essai, les traits au propre (des cubiques), le croquis remis à la même
échelle (pour comparer), et les mesures (pente, chasse, niveaux trouvés, sens de rotation de chaque trait, boucles,
rebroussements). --png dessine une planche : le croquis en gris, le propre en noir, les nœuds en rouge.
"""
import argparse, glob, json, math, os, sys
import numpy as np

XH, ASC, DSC = 450.0, 760.0, -250.0
PAS = 3.0                 # rééchantillonnage (u)
SIGMA = 15.0              # lissage (u)
COIN_A, COIN_L = 70.0, 18.0
ACCROC = 20.0
PROEM = 10.0              # un extrême compte s'il dépasse ses voisins d'au moins PROEM
TOL = 6.0


# ----------------------------------------------------------------------------------------------------- lecture
def charger(chemin):
    """{id: case} depuis un export de la page, une case seule ou un dossier de cases."""
    if os.path.isdir(chemin):
        out = {}
        for f in sorted(glob.glob(os.path.join(chemin, '*.json'))):
            d = json.load(open(f, encoding='utf-8'))
            out[d.get('case') or os.path.basename(f)[:-5]] = d
        return out
    d = json.load(open(chemin, encoding='utf-8'))
    if 'cases' in d: return d['cases']
    return {d.get('case', 'case'): d}


def _tableau(tr):
    P = np.array([tr['x'], tr['y']], dtype=float).T
    if len(P) > 1:
        d = np.hypot(*np.diff(P, axis=0).T)
        P = P[np.concatenate([[True], d > 1e-9])]
    return P


def _longueur(P):
    return float(np.hypot(*np.diff(P, axis=0).T).sum()) if len(P) > 1 else 0.0


def est_point(P):
    return len(P) <= 3 or _longueur(P) < 25.0


# ----------------------------------------------------------------------------------------------------- essais
def essais(traits, ecart=55.0):
    """Les traits groupés en essais (lettres) : [[indices des traits]], dans l'ordre de la case."""
    T = [_tableau(t) for t in traits]
    lignes = [k for k, P in enumerate(T) if len(P) and not est_point(P)]
    points = [k for k, P in enumerate(T) if len(P) and est_point(P)]
    groupes = []                                       # [x0, x1, [k...]]
    for k in lignes:
        x0, x1 = float(T[k][:, 0].min()), float(T[k][:, 0].max())
        touche = [g for g in groupes if x0 <= g[1]+ecart and x1 >= g[0]-ecart]
        if touche:
            g = touche[0]
            for h in touche[1:]:
                g[0], g[1] = min(g[0], h[0]), max(g[1], h[1]); g[2] += h[2]; groupes.remove(h)
            g[0], g[1] = min(g[0], x0), max(g[1], x1); g[2].append(k)
        else:
            groupes.append([x0, x1, [k]])
    for k in points:
        if not groupes: groupes.append([T[k][0, 0], T[k][0, 0], [k]]); continue
        x = float(T[k][:, 0].mean())
        g = min(groupes, key=lambda g: 0.0 if g[0] <= x <= g[1] else min(abs(x-g[0]), abs(x-g[1])))
        g[2].append(k)
    groupes.sort(key=lambda g: g[0])
    return [sorted(g[2]) for g in groupes]


# ----------------------------------------------------------------------------------------------------- lissage
def reechantillonner(P, pas=PAS):
    if len(P) < 2: return P.copy()
    s = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    n = max(2, int(round(s[-1]/pas))+1)
    u = np.linspace(0.0, s[-1], n)
    return np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], 1)


def lisser(P, sigma=SIGMA, pas=PAS):
    """Gaussienne le long du trait ; aux bouts, le trait est prolongé par symétrie centrale (le bout reste en place, sa
    tangente aussi)."""
    n = len(P)
    if n < 4: return P.copy()
    s = sigma/pas; k = int(3*s)+1
    i = np.minimum(np.arange(1, k+1), n-1)
    A = np.concatenate([2*P[0]-P[i][::-1], P, 2*P[-1]-P[n-1-i]])
    g = np.exp(-0.5*(np.arange(-k, k+1)/s)**2); g /= g.sum()
    return np.stack([np.convolve(A[:, 0], g, 'valid'), np.convolve(A[:, 1], g, 'valid')], 1)


def _virages(P, w):
    n = len(P); a = np.zeros(n)
    for j in range(w, n-w):
        u = P[j]-P[j-w]; v = P[j+w]-P[j]
        nu, nv = math.hypot(*u), math.hypot(*v)
        if nu < 1e-9 or nv < 1e-9: continue
        a[j] = math.degrees(math.acos(max(-1.0, min(1.0, float(u@v)/(nu*nv)))))
    return a


def coins(P, angle=COIN_A, l=COIN_L, pas=PAS):
    """Les indices des coins d'un trait rééchantillonné (légèrement lissé d'abord)."""
    Q = lisser(P, 4.0, pas)
    w = max(2, int(round(l/pas)))
    a = _virages(Q, w)
    out = []
    j = 0
    while j < len(a):
        if a[j] > angle:
            k = j
            while k+1 < len(a) and a[k+1] > angle: k += 1
            m = j+int(np.argmax(a[j:k+1])); out.append(m); j = k+1
        else:
            j += 1
    return out


def morceaux(P, pas=PAS):
    """Le trait coupé à ses coins, sans ses accrocs, chaque morceau lissé : [(tableau, coin_au_debut, coin_a_la_fin)]."""
    R = reechantillonner(P, pas)
    if len(R) < 4: return [(R, False, False)]
    C = coins(R)
    a = int(round(ACCROC/pas))
    while C and C[0] <= a: R = R[C[0]:]; C = [c-C[0] for c in C[1:]]
    while C and C[-1] >= len(R)-1-a: R = R[:C[-1]+1]; C = C[:-1]
    bornes = [0]+C+[len(R)-1]
    out = []
    for i0, i1 in zip(bornes, bornes[1:]):
        if i1-i0 < 2: continue
        M = R[i0:i1+1]
        out.append((lisser(M, SIGMA, pas), i0 > 0, i1 < len(R)-1))
    # deux morceaux voisins se rejoignent au même point (le coin) : on recolle les bouts lissés au coin vrai
    for k in range(1, len(out)):
        c = (out[k-1][0][-1]+out[k][0][0])/2
        out[k-1][0][-1] = c; out[k][0][0] = c
    return out


# ----------------------------------------------------------------------------------------------------- échelle
def _zigzag(v, h):
    """Les extrêmes d'une suite (indices, +1 max / -1 min), chacun dépassant ses voisins d'au moins h (sans les bouts)."""
    out = []; n = len(v)
    if n < 3: return out
    sens = 0; ref = 0
    for j in range(1, n):
        if sens == 0:
            if v[j]-v[0] >= h: sens = 1; ref = int(np.argmax(v[:j+1]))
            elif v[0]-v[j] >= h: sens = -1; ref = int(np.argmin(v[:j+1]))
            continue
        if sens > 0:
            if v[j] >= v[ref]: ref = j
            elif v[ref]-v[j] >= h: out.append((ref, 1)); sens = -1; ref = j
        else:
            if v[j] <= v[ref]: ref = j
            elif v[j]-v[ref] >= h: out.append((ref, -1)); sens = 1; ref = j
    return out


def pente(morcs):
    """La pente (degrés, positive vers la droite) des traits presque verticaux (à moins de 15°), pondérée par leur
    longueur, et cette longueur ; None s'il y a trop peu de vertical."""
    angs, poids = [], []
    for M in morcs:
        if len(M) < 4: continue
        w = 5
        for j in range(0, len(M)-w, w):
            d = M[j+w]-M[j]; L = math.hypot(*d)
            if L < 1e-6: continue
            a = math.degrees(math.atan2(d[0], d[1]))          # 0 = vertical vers le haut
            if a > 90: a -= 180
            if a < -90: a += 180
            if abs(a) <= 15: angs.append(a); poids.append(L)
    if sum(poids) < 150: return None
    return _mediane(angs, poids), float(sum(poids))


def _mediane(v, p):
    o = np.argsort(v); a = np.array(v, dtype=float)[o]; c = np.cumsum(np.array(p, dtype=float)[o])
    return float(a[np.searchsorted(c, c[-1]/2)])


def niveaux(morcs):
    """Les niveaux mesurés d'un essai : base, corps (hauteur d'x), hampe, jambage (None si absents). La base est le plus
    bas des creux du trait (le bas des fûts, des panses, des crochets : la lettre se pose sur la ligne) ; le corps est le plus haut des sommets du corps ; un bout
    compte comme sommet (ou comme bas de jambage) s'il est le point extrême de ses 60 derniers u et que le trait y arrive
    plutôt à la verticale (à moins de 60°) : le haut d'un fût, le bout d'un bras de k, le pied d'un fût de p."""
    hauts, creux, bouts_bas = [], [], []
    for M in morcs:
        y = M[:, 1]
        for i, s in _zigzag(y, PROEM):
            (hauts if s > 0 else creux).append(float(y[i]))
        k = min(len(M)-1, int(round(60.0/PAS)))
        for j, S in ((0, M[:k+1]), (len(M)-1, M[len(M)-1-k:])):
            d = (S[-1]-S[0]) if j == 0 else (S[0]-S[-1])        # du bout vers l'intérieur du trait
            L = math.hypot(*d)
            if L < 1e-6 or abs(d[1]) < 0.5*L: continue
            if d[1] < 0 and M[j, 1] >= S[:, 1].max()-1e-6: hauts.append(float(M[j, 1]))
            if d[1] > 0 and M[j, 1] <= S[:, 1].min()+1e-6: bouts_bas.append(float(M[j, 1]))
    corps = [v for v in hauts if 230 <= v <= 600]
    base = [v for v in creux if -100 <= v <= 150]
    tout = hauts+creux+bouts_bas
    return {'base': min(base) if base else None,
            'corps': max(corps) if corps else None,
            'hampe': max(v for v in tout if v > 600) if any(v > 600 for v in tout) else None,
            'jambage': min(v for v in tout if v < -120) if any(v < -120 for v in tout) else None}


def echelle(nv):
    """La fonction y mesuré → y de la police (affine par paliers), et ses paliers."""
    pts = [(nv['base'] if nv['base'] is not None else 0.0, 0.0)]
    if nv['corps'] is not None and nv['corps'] > pts[0][0]+100: pts.append((nv['corps'], XH))
    if nv['hampe'] is not None and nv['hampe'] > pts[-1][0]+80: pts.append((nv['hampe'], ASC))
    if nv['jambage'] is not None and nv['jambage'] < pts[0][0]-80: pts.insert(0, (nv['jambage'], DSC))
    if len(pts) == 1: pts.append((pts[0][0]+XH, XH))
    xs = np.array([p[0] for p in pts]); ys = np.array([p[1] for p in pts])

    def f(y):
        y = np.asarray(y, dtype=float)
        r = np.interp(y, xs, ys)
        lo = y < xs[0]; hi = y > xs[-1]
        r = np.where(lo, ys[0]+(y-xs[0])*(ys[1]-ys[0])/(xs[1]-xs[0]), r)
        r = np.where(hi, ys[-1]+(y-xs[-1])*(ys[-1]-ys[-2])/(xs[-1]-xs[-2]), r)
        return r
    return f, [[round(a, 1), b] for a, b in pts]


# ----------------------------------------------------------------------------------------------------- au propre
def _unit(v):
    n = math.hypot(*v)
    return np.array(v, dtype=float)/n if n > 1e-9 else np.array([0.0, 0.0])


def _bezier(seg, t):
    P0, P1, P2, P3 = (np.asarray(p) for p in seg); t = np.asarray(t)[:, None]; u = 1-t
    return u**3*P0+3*u*u*t*P1+3*u*t*t*P2+t**3*P3


def _ajuste(Q, u0, u3):
    """Une cubique de Q[0] à Q[-1], de tangentes u0 (départ) et u3 (arrivée) ; (seg, écart max)."""
    P0, P3 = Q[0], Q[-1]
    ch = float(np.hypot(*(P3-P0)))
    d = np.hypot(*np.diff(Q, axis=0).T); cum = np.concatenate([[0.0], np.cumsum(d)])
    if cum[-1] < 1e-9 or ch < 1e-9: return [P0, P0, P3, P3], 0.0
    ts = cum/cum[-1]
    a = b = ch/3
    for _ in range(4):
        u = 1-ts; b0, b1, b2, b3 = u**3, 3*u*u*ts, 3*u*ts*ts, ts**3
        A1 = b1[:, None]*u0[None, :]; A2 = -b2[:, None]*u3[None, :]
        R = Q-np.outer(b0+b1, P0)-np.outer(b2+b3, P3)
        c11, c12, c22 = (A1*A1).sum(), (A1*A2).sum(), (A2*A2).sum(); x1, x2 = (A1*R).sum(), (A2*R).sum()
        det = c11*c22-c12*c12
        if abs(det) > 1e-12: a, b = (x1*c22-c12*x2)/det, (c11*x2-c12*x1)/det
        L = cum[-1]
        a = min(max(a, 0.08*ch), 1.2*L); b = min(max(b, 0.08*ch), 1.2*L)
        P1, P2 = P0+a*u0, P3-b*u3
        B = np.outer(u**3, P0)+np.outer(3*u*u*ts, P1)+np.outer(3*u*ts*ts, P2)+np.outer(ts**3, P3)
        D1 = 3*(np.outer(u*u, P1-P0)+np.outer(2*u*ts, P2-P1)+np.outer(ts*ts, P3-P2))
        E = B-Q; num = (E*D1).sum(1); den = (D1*D1).sum(1)
        ts = np.clip(ts-np.where(den > 1e-12, num/np.where(den > 1e-12, den, 1.0), 0.0), 0.0, 1.0); ts[0], ts[-1] = 0.0, 1.0
    seg = [P0, P0+a*u0, P3-b*u3, P3]
    F = _bezier(seg, np.linspace(0, 1, 64))
    e1 = max(float(np.min(np.hypot(*(F-q).T))) for q in Q)
    return seg, e1


def _tangente(M, i, cote):
    """La direction du trait en i, mesurée sur ~12 u du côté donné (+1 vers l'avant, -1 vers l'arrière)."""
    n = len(M); k = max(2, int(round(12.0/PAS)))
    if cote > 0: j = min(n-1, i+k); return _unit(M[j]-M[i])
    j = max(0, i-k); return _unit(M[i]-M[j])


def noeuds(M):
    """Les nœuds d'un morceau lissé : [(indice, genre)] — genre 'bout', 'y' (extrême en hauteur : tangente
    horizontale), 'x' (extrême en largeur : tangente verticale)."""
    n = len(M)
    ext = [(i, 'y') for i, _ in _zigzag(M[:, 1], PROEM)]+[(i, 'x') for i, _ in _zigzag(M[:, 0], PROEM)]
    ext = [e for e in ext if 2 <= e[0] <= n-3]
    ext.sort()
    garde = []
    for e in ext:                                      # deux nœuds à moins de 12 u : on garde l'extrême en hauteur
        if garde and abs(e[0]-garde[-1][0])*PAS < 12:
            if e[1] == 'y' and garde[-1][1] == 'x': garde[-1] = e
            continue
        garde.append(e)
    return [(0, 'bout')]+garde+[(n-1, 'bout')]


def au_propre(M, tol=TOL):
    """Le morceau lissé M en cubiques : [[P0, P1, P2, P3], ...] (une droite a ses poignées au tiers)."""
    nds = noeuds(M)

    def tan(i, genre, cote):
        t = _tangente(M, i, cote) if cote else _unit(M[min(len(M)-1, i+1)]-M[max(0, i-1)])
        if genre == 'y': return np.array([1.0 if t[0] >= 0 else -1.0, 0.0])
        if genre == 'x': return np.array([0.0, 1.0 if t[1] >= 0 else -1.0])
        return t

    def span(i0, g0, i1, g1, prof=0):
        Q = M[i0:i1+1]
        u0 = tan(i0, g0, +1 if g0 == 'bout' or g0 == 'coupe' else 0)
        u3 = tan(i1, g1, -1 if g1 == 'bout' or g1 == 'coupe' else 0)
        if g0 == 'coupe': u0 = _unit(M[min(len(M)-1, i0+2)]-M[max(0, i0-2)])
        if g1 == 'coupe': u3 = _unit(M[min(len(M)-1, i1+2)]-M[max(0, i1-2)])
        ch = Q[-1]-Q[0]; L = math.hypot(*ch)
        if L > 40 and len(Q) > 2:                       # presque droit : une droite
            nrm = np.array([-ch[1], ch[0]])/L
            dev = float(np.max(np.abs((Q-Q[0])@nrm)))
            if dev < 2.5 and abs(float(u0@ch)/L) > 0.99 and abs(float(u3@ch)/L) > 0.99:
                return [[Q[0], Q[0]+ch/3, Q[0]+2*ch/3, Q[-1]]]
        seg, e = _ajuste(Q, u0, u3)
        if e <= tol or i1-i0 < 6 or prof > 6: return [seg]
        F = _bezier(seg, np.linspace(0, 1, 64))
        dist = np.array([float(np.min(np.hypot(*(F-q).T))) for q in Q])
        m = i0+int(np.argmax(dist[2:-2]))+2
        return span(i0, g0, m, 'coupe', prof+1)+span(m, 'coupe', i1, g1, prof+1)

    segs = []
    for (i0, g0), (i1, g1) in zip(nds, nds[1:]):
        segs += span(i0, g0, i1, g1)
    return [[[round(float(v), 1) for v in p] for p in s] for s in segs]


# ----------------------------------------------------------------------------------------------------- mesures
def _aire(P):
    x, y = P[:, 0], P[:, 1]
    return 0.5*float(np.sum(x[:-1]*y[1:]-x[1:]*y[:-1]))


def _virage_total(P):
    d = np.diff(P, axis=0); a = np.arctan2(d[:, 1], d[:, 0])
    da = np.diff(a); da = (da+np.pi) % (2*np.pi)-np.pi
    return float(np.degrees(da.sum()))


def _se_croise(P):
    """Le trait se recoupe-t-il (une boucle) ?"""
    n = len(P)
    if n < 8: return False
    Q = P[::2]; m = len(Q)
    for i in range(m-1):
        a, b = Q[i], Q[i+1]
        for j in range(i+3, m-1):
            c, d = Q[j], Q[j+1]
            def cr(p, q, r): return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
            if cr(a, b, c)*cr(a, b, d) < 0 and cr(c, d, a)*cr(c, d, b) < 0: return True
    return False


def _ou(p, x0, x1):
    x, y = p
    h = 'en haut' if y > 0.75*XH else ('en bas' if y < 0.25*XH else 'à mi-hauteur')
    if y > XH+120: h = 'au haut de la hampe'
    if y < -120: h = 'au bas du jambage'
    r = (x-x0)/max(1.0, x1-x0)
    c = 'à gauche' if r < 0.33 else ('à droite' if r > 0.67 else 'au milieu')
    return h+' '+c


# ----------------------------------------------------------------------------------------------------- une case
FUTS = set('abdfhijklmnpqrtuy')                    # les lettres à fût : c'est sur elles qu'on lit la pente


def _groupes(case):
    traits = case.get('traits', [])
    if len(case.get('lire', '').strip()) > 1:          # un mot, une ligne : un seul essai
        return traits, [list(range(len(traits)))]
    return traits, essais(traits)


def _preparer(case):
    traits, groupes = _groupes(case)
    out = []
    for groupe in groupes:
        brut = [_tableau(traits[k]) for k in groupe]
        morcs = [(k, [(P.copy(), False, False)] if est_point(P) else morceaux(P)) for k, P in zip(groupe, brut)]
        lisses = [M for _, ms in morcs for (M, _, _) in ms if len(M) > 3]
        out.append((brut, morcs, lisses, pente(lisses)))
    return out


def pente_d_ensemble(cases):
    """LA pente de l'écriture : la médiane (pondérée par la longueur de vertical) des pentes des essais des lettres à
    fût. Une lettre isolée tracée à la souris penche de ±10° au hasard ; la main, elle, a une pente."""
    v, p = [], []
    for case in cases.values():
        lire = case.get('lire', '').strip()
        if not lire or not set(lire) <= FUTS: continue
        for _, _, _, pt in _preparer(case):
            if pt: v.append(pt[0]); p.append(pt[1])
    return _mediane(v, p) if v else 0.0


def etudier_case(case, pente_ecriture=None):
    out = []
    for brut, morcs, lisses, pt in _preparer(case):
        a = pente_ecriture if pente_ecriture is not None else (pt[0] if pt else 0.0)
        cis = math.tan(math.radians(a))

        def redresse(P): return np.stack([P[:, 0]-P[:, 1]*cis, P[:, 1]], 1)
        lisses_r = [redresse(M) for M in lisses]
        nv = niveaux(lisses_r)
        f, paliers = echelle(nv)

        def remet(P):
            R = redresse(P); return np.stack([R[:, 0], f(R[:, 1])], 1)
        tous = [remet(P) for P in brut]
        x0 = min(float(P[:, 0].min()) for P in tous)
        decale = np.array([x0-0.0, 0.0])
        essai = {'traits': [], 'croquis': [], 'pente': round(a, 1), 'pente_essai': round(pt[0], 1) if pt else None,
                 'paliers': paliers}
        for (k, ms), P in zip(morcs, brut):
            Pr = remet(P)-decale
            essai['croquis'].append([[round(float(x), 1), round(float(y), 1)] for x, y in Pr[::2]] +
                                    ([[round(float(Pr[-1, 0]), 1), round(float(Pr[-1, 1]), 1)]] if len(Pr) % 2 == 0 else []))
            if est_point(P):
                c = Pr.mean(0)
                essai['traits'].append({'trait': k+1, 'point': [round(float(c[0]), 1), round(float(c[1]), 1)]})
                continue
            segs, pieces = [], []
            for M, c0, c1 in ms:
                Mr = remet(M)-decale
                if len(Mr) < 2: continue
                Mr = reechantillonner(Mr)              # (l'échelle a pu étirer les pas)
                pieces.append(Mr)
                segs.append(au_propre(Mr))
            if not segs: continue
            L = np.concatenate([pieces[0]]+[p[1:] for p in pieces[1:]])
            ferme = math.hypot(*(L[-1]-L[0])) < 60
            essai['traits'].append({
                'trait': k+1, 'morceaux': segs,
                'part': _ou(L[0], 0.0, 1.0), 'fin': None,
                'virage': round(_virage_total(L)), 'boucle': _se_croise(L), 'coins': len(segs)-1,
                'rebroussements': sum(1 for i in range(1, len(pieces)) if float(_unit(pieces[i-1][-1]-pieces[i-1][-4])
                                                                             @ _unit(pieces[i][3]-pieces[i][0])) < -0.8),
                'ferme': ferme, 'debut': [round(float(v), 1) for v in L[0]], 'arrivee': [round(float(v), 1) for v in L[-1]]})
        tous_r = [np.array(c) for c in essai['croquis']]
        X0 = 0.0; X1 = max(float(P[:, 0].max()) for P in tous_r)
        essai['chasse'] = round(X1, 1)
        for t in essai['traits']:
            if 'morceaux' in t:
                t['part'] = _ou(t['debut'], X0, X1); t['fin'] = _ou(t['arrivee'], X0, X1)
        out.append(essai)
    return out


def etudier(cases, choix=None):
    p = pente_d_ensemble(cases)
    res = {}
    for cid, case in cases.items():
        if choix and cid not in choix: continue
        res[cid] = {'lire': case.get('lire', ''), 'essais': etudier_case(case, p)}
    return res, p


def planche(res, chemin, s=0.22):
    from PIL import Image, ImageDraw
    lignes = []
    for cid, r in res.items():
        es = r['essais']
        if not es: continue
        W = int(sum(e['chasse']+160 for e in es)*s)+40; H = int(1250*s)+24
        im = Image.new('RGB', (max(W, 200), H), 'white'); dr = ImageDraw.Draw(im)
        Y = lambda y: H-24-(y+330)*s
        for yy in (0, XH, ASC, DSC):
            dr.line([(0, Y(yy)), (im.width, Y(yy))], fill=(205, 215, 245))
        ox = 20
        for e in es:
            X = lambda x: ox+x*s
            for c in e['croquis']:
                if len(c) > 1: dr.line([(X(x), Y(y)) for x, y in c], fill=(190, 190, 190), width=1)
            for t in e['traits']:
                if 'point' in t:
                    x, y = t['point']; dr.ellipse([X(x)-3, Y(y)-3, X(x)+3, Y(y)+3], fill='black'); continue
                for segs in t['morceaux']:
                    for sg in segs:
                        F = _bezier(sg, np.linspace(0, 1, 24))
                        dr.line([(X(x), Y(y)) for x, y in F], fill='black', width=2)
                        x, y = sg[0]; dr.ellipse([X(x)-2, Y(y)-2, X(x)+2, Y(y)+2], fill=(220, 40, 40))
                    x, y = segs[-1][-1]; dr.ellipse([X(x)-2, Y(y)-2, X(x)+2, Y(y)+2], fill=(220, 40, 40))
                x, y = t['debut']; dr.text((X(x)+3, Y(y)-12), str(t['trait']), fill=(40, 90, 200))
            dr.text((X(0), H-16), '%.0f°' % e['pente'], fill=(120, 120, 120))
            ox += (e['chasse']+160)*s
        dr.text((4, 4), cid, fill='black')
        lignes.append(im)
    Wm = max(i.width for i in lignes); P = Image.new('RGB', (Wm, sum(i.height for i in lignes)), 'white'); y = 0
    for i in lignes: P.paste(i, (0, y)); y += i.height
    P.save(chemin)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('entree')
    ap.add_argument('-o', '--sortie', default='squelettes.json')
    ap.add_argument('--png')
    ap.add_argument('--cases', help='ids séparés par des virgules')
    a = ap.parse_args()
    cases = charger(a.entree)
    res, p = etudier(cases, set(a.cases.split(',')) if a.cases else None)
    with open(a.sortie, 'w', encoding='utf-8') as f:
        json.dump({'unites': {'xh': XH, 'asc': ASC, 'dsc': DSC}, 'pente': round(p, 1), 'cases': res}, f, ensure_ascii=False)
    n = sum(len(r['essais']) for r in res.values())
    print('%d cases, %d essais, pente de l\'écriture %.1f° → %s' % (len(res), n, p, a.sortie))
    if a.png: planche(res, a.png); print('planche →', a.png)


if __name__ == '__main__':
    main()
