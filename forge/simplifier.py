"""simplifier.py — LA MISE AU PROPRE DES POINTS (règle 67) : moins de points, de longues poignées, des points aux extrêmes.

Construite trait par trait, une lettre a beaucoup de petits morceaux de courbe (le bord d'un trait à pression suit les
nœuds de sa largeur : six par courbe, huit par droite qui s'affine). Ils sont lisses tant qu'ils restent en nombres
réels ; mais une police TrueType a des coordonnées ENTIÈRES : arrondie à l'unité, une poignée de 4 u tourne de 7°, une
de 1,4 u de 20°. Mesuré sur Glycine construite : 40 à 70 petits angles par lettre à pression (0 dans le o, fait d'un
seul anneau) — un escalier sur les bords, visible en grand.

Ici, avant l'écriture des masters, les morceaux CONSÉCUTIFS d'un contour sont fusionnés quand une seule cubique les
remplace à `tol` unités près, dans TOUS les masters à la fois (la même décision partout : les masters restent
compatibles). On ne fusionne jamais à travers un coin, un point dont la tangente est horizontale ou verticale (un
extrême : il porte un repère, et le rendu s'y appuie), ni au-delà de 100° de virage ou de six morceaux.
"""
import math
import numpy as np

_T = np.linspace(0.0, 1.0, 9)
_BERN = np.stack([(1-_T)**3, 3*(1-_T)**2*_T, 3*(1-_T)*_T**2, _T**3], axis=1)   # (9, 4)
_T32 = np.linspace(0.0, 1.0, 33)
_BERN32 = np.stack([(1-_T32)**3, 3*(1-_T32)**2*_T32, 3*(1-_T32)*_T32**2, _T32**3], axis=1)


def _unit(v):
    n = math.hypot(v[0], v[1])
    return (v[0]/n, v[1]/n) if n > 1e-9 else (0.0, 0.0)


def _tan_out(seg):
    """La tangente au départ d'une cubique (P0, P1, P2, P3)."""
    P0, P1, P2, P3 = seg
    return _unit((P1[0]-P0[0], P1[1]-P0[1])) if math.hypot(P1[0]-P0[0], P1[1]-P0[1]) > 1e-6 else _unit((P2[0]-P0[0], P2[1]-P0[1]))


def _tan_in(seg):
    """La tangente à l'arrivée d'une cubique."""
    P0, P1, P2, P3 = seg
    return _unit((P3[0]-P2[0], P3[1]-P2[1])) if math.hypot(P3[0]-P2[0], P3[1]-P2[1]) > 1e-6 else _unit((P3[0]-P1[0], P3[1]-P1[1]))


def _angle(u, v):
    return math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0], u[0]*v[0]+u[1]*v[1]))


def _bez(seg, t):
    u = 1-t; P0, P1, P2, P3 = seg
    return (u**3*P0[0]+3*u*u*t*P1[0]+3*u*t*t*P2[0]+t**3*P3[0], u**3*P0[1]+3*u*u*t*P1[1]+3*u*t*t*P2[1]+t**3*P3[1])


def _noeud_libre(a, b, lisse=1.5):
    """Le nœud entre les cubiques a et b peut disparaître : lisse, et pas un EXTRÊME (la courbe n'y change pas de sens
    en hauteur ni en largeur — un nœud presque horizontal sur un bord qui continue de monter peut partir : garder tous
    ceux-là laissait de tout petits morceaux au bas des crochets, que l'arrondi à l'unité cassait)."""
    t1, t2 = _tan_in(a), _tan_out(b)
    if abs(_angle(t1, t2)) > lisse: return False
    P = a[3]; A = _bez(a, 0.9); B = _bez(b, 0.1)
    for k in (0, 1):
        if (P[k]-A[k])*(B[k]-P[k]) <= 0: return False
    return True


def _ajuste(segs, tol):
    """UNE cubique pour la suite de cubiques `segs` (mêmes bouts, mêmes tangentes aux bouts), aux moindres carrés sur des
    points de chaque morceau ; None si elle s'en écarte de plus de tol, ou si ses poignées sortent du sûr."""
    Q = np.concatenate([_BERN[(0 if k == 0 else 1):] @ np.array(s_, dtype=float) for k, s_ in enumerate(segs)])
    P0, P3 = Q[0], Q[-1]; u0 = np.array(_tan_out(segs[0])); u3 = np.array(_tan_in(segs[-1]))
    ch = float(np.hypot(*(P3-P0)))
    if ch < 1e-6: return None
    d = np.hypot(*np.diff(Q, axis=0).T); cum = np.concatenate([[0.0], np.cumsum(d)])
    if cum[-1] < 1e-9: return None
    ts = cum/cum[-1]
    for _ in range(3):
        u = 1-ts; b0, b1, b2, b3 = u**3, 3*u*u*ts, 3*u*ts*ts, ts**3
        A1 = b1[:, None]*u0[None, :]; A2 = -b2[:, None]*u3[None, :]
        R = Q-np.outer(b0+b1, P0)-np.outer(b2+b3, P3)
        c11, c12, c22 = (A1*A1).sum(), (A1*A2).sum(), (A2*A2).sum(); x1, x2 = (A1*R).sum(), (A2*R).sum()
        det = c11*c22-c12*c12
        if abs(det) < 1e-12: return None
        a, b = (x1*c22-c12*x2)/det, (c11*x2-c12*x1)/det
        P1, P2 = P0+a*u0, P3-b*u3
        # reparamétrage : chaque point vers le plus proche de la courbe (un pas de Newton)
        B = np.outer(u**3, P0)+np.outer(3*u*u*ts, P1)+np.outer(3*u*ts*ts, P2)+np.outer(ts**3, P3)
        D1 = 3*(np.outer(u*u, P1-P0)+np.outer(2*u*ts, P2-P1)+np.outer(ts*ts, P3-P2))
        D2 = 6*(np.outer(u, P2-2*P1+P0)+np.outer(ts, P3-2*P2+P1))
        E = B-Q; num = (E*D1).sum(1); den = (D1*D1).sum(1)+(E*D2).sum(1)
        ok = np.abs(den) > 1e-12
        ts = np.where(ok, np.clip(ts-np.where(ok, num/np.where(ok, den, 1.0), 0.0), 0.0, 1.0), ts); ts[0], ts[-1] = 0.0, 1.0
    if not (0.05*ch < a < ch and 0.05*ch < b < ch): return None
    den_ = u0[0]*u3[1]-u0[1]*u3[0]; r_ = P3-P0                  # (jamais au-delà du croisement des tangentes)
    if abs(den_) > 1e-6:
        la = (r_[0]*u3[1]-r_[1]*u3[0])/den_; lb = (u0[0]*r_[1]-u0[1]*r_[0])/den_
        if la > 0 and lb > 0 and (a > la*1.001 or b > lb*1.001): return None
    u = 1-ts
    B = np.outer(u**3, P0)+np.outer(3*u*u*ts, P1)+np.outer(3*u*ts*ts, P2)+np.outer(ts**3, P3)
    if float(np.max(np.hypot(*(B-Q).T))) > tol: return None
    # l'écart dans les DEUX sens, sur une ligne brisée fine du dessin (entre deux points de l'ajustement, la cubique
    # pouvait s'écarter de plus d'une unité)
    Qf = np.concatenate([_BERN32[(0 if k == 0 else 1):] @ np.array(s_, dtype=float) for k, s_ in enumerate(segs)])
    F = _BERN32 @ np.array([P0, P1, P2, P3])
    if _ecart(F, Qf) > tol or _ecart(Qf, F) > tol: return None
    return (tuple(float(v) for v in P1), tuple(float(v) for v in P2))


def _ecart(A, L):
    """La plus grande distance des points A à la ligne brisée L."""
    a0 = L[:-1]; d = L[1:]-a0; dd = (d*d).sum(1); dd[dd < 1e-12] = 1e-12
    t = np.clip(((A[:, None, :]-a0[None, :, :])*d[None, :, :]).sum(2)/dd[None, :], 0.0, 1.0)
    pr = a0[None, :, :]+t[:, :, None]*d[None, :, :]
    return float(np.max(np.min(np.hypot(*(A[:, None, :]-pr).transpose(2, 0, 1)), axis=1)))


def _virage(segs):
    return abs(sum(_angle(_tan_out(s_), _tan_in(s_)) for s_ in segs)+sum(_angle(_tan_in(a), _tan_out(b)) for a, b in zip(segs, segs[1:])))


def simplifier_contours(contours, tol=0.5, run_max=6, virage_max=100.0):
    """contours : un même contour dans chaque master, [(départ, ops)], ops : ('l', p) | ('c', p1, p2, p3). Rend les
    contours fusionnés (même structure dans tous les masters)."""
    nm = len(contours); ops0 = contours[0][1]; n = len(ops0)
    if any(len(c[1]) != n or [o[0] for o in c[1]] != [o[0] for o in ops0] for c in contours): return contours
    segs = []                                          # segs[m][k] : la cubique k du master m (None pour une droite)
    for st, ops in contours:
        cur = st; L = []
        for o in ops:
            L.append((cur, o[1], o[2], o[3]) if o[0] == 'c' else None); cur = o[-1]
        segs.append(L)
    out = [[] for _ in range(nm)]; k = 0
    while k < n:
        if ops0[k][0] != 'c':
            for m in range(nm): out[m].append(contours[m][1][k])
            k += 1; continue
        meilleur = None; j = k+1
        while j < n and j-k < run_max and ops0[j][0] == 'c':
            if not all(_noeud_libre(segs[m][j-1], segs[m][j]) for m in range(nm)): break
            if any(_virage(segs[m][k:j+1]) > virage_max for m in range(nm)): break
            fits = [_ajuste(segs[m][k:j+1], tol) for m in range(nm)]
            if any(f is None for f in fits): break
            meilleur = (j, fits); j += 1
        if meilleur:
            j, fits = meilleur
            for m in range(nm): out[m].append(('c', fits[m][0], fits[m][1], segs[m][j][3]))
            k = j+1
        else:
            for m in range(nm): out[m].append(contours[m][1][k])
            k += 1
    return [(contours[m][0], out[m]) for m in range(nm)]


def simplifier(fins_masters, tol=0.5):
    """fins_masters : les glyphes finis de chaque master ({nom: {'cs': [(départ, ops)], ...}}), modifiés en place.
    Rend (points avant, points après)."""
    av = ap = 0
    noms = fins_masters[0].keys()
    for n in noms:
        ds = [f[n] for f in fins_masters]
        nc = len(ds[0]['cs'])
        if any(len(d['cs']) != nc for d in ds): continue
        for ci in range(nc):
            cs = [d['cs'][ci] for d in ds]
            av += len(cs[0][1]); nouv = simplifier_contours(cs, tol); ap += len(nouv[0][1])
            for d, c in zip(ds, nouv): d['cs'][ci] = c
    return av, ap
