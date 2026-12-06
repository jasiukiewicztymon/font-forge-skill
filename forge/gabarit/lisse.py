"""lisse.py — des formes fusionnées à des contours lisses, explicites et compatibles à toutes les graisses.

Le contour fusionné (pathops) d'une lettre est une suite de morceaux de BORDS de primitives : un côté de rectangle,
un arc d'ellipse… Ce module :

1. RECONNAÎT, à la graisse de référence (400), sur quel bord passe chaque morceau. Le contour devient une suite
   de « courses » (un bord, d'un nœud au suivant) ; chaque nœud est le croisement de deux bords.
2. REJOUE cette suite à chaque graisse : il recalcule les croisements sur les primitives de cette graisse et
   retrace les arcs avec un nombre FIXE de courbes. Toutes les graisses ont donc exactement les mêmes points :
   c'est ce qui permet la police variable (leçon de l'ancien moteur : « soudure rejouée », jamais d'appariement
   forcé). Si, à une graisse, la suite rejouée ne redonne plus la vraie fusion, la lettre CASSE à cette graisse :
   c'est signalé (et c'est la recette qu'il faut réparer).
3. TRAITE chaque nœud selon une règle, décidée une fois pour toutes à la référence :
     coin     — angle saillant (bout coupé, pointe, angle d'un fût) ou angle rentrant entre deux droites :
                coin VOULU, gardé net ;
     raccord  — angle rentrant où une courbe rencontre un autre bord : remplacé par une courbe tangente aux
                deux bords (le passage courbe → droit devient fluide) ;
     piège    — angle rentrant très fermé (creux d'un v, d'un A, jonction panse/fût serrée) : encoche ARRONDIE,
                tangente aux deux bords — elle creuse sans casser la courbe ; sa taille suit la graisse ;
     lisse    — nœud déjà tangent, ou petit coude (< 35°) : raccord doux.
"""
import math
from functools import lru_cache
from fontTools.pens.recordingPen import RecordingPen
import geo
from recettes import GLYPHES, Params, K

REF = 400
PAS = 25
GRAISSES_TEST = list(range(100, 901, PAS))


def T_de(w): return 20+(w-100)*146/800.0


# ----------------------------------------------------------------------------- géométrie
def add(a, b): return (a[0]+b[0], a[1]+b[1])
def sub(a, b): return (a[0]-b[0], a[1]-b[1])
def mul(a, k): return (a[0]*k, a[1]*k)
def cross(a, b): return a[0]*b[1]-a[1]*b[0]
def dot(a, b): return a[0]*b[0]+a[1]*b[1]
def norm(a): return math.hypot(*a)
def unit(a):
    n = norm(a); return (a[0]/n, a[1]/n) if n > 1e-12 else (0.0, 0.0)


def bez(Q, t):
    u = 1-t
    return (u**3*Q[0][0]+3*u*u*t*Q[1][0]+3*u*t*t*Q[2][0]+t**3*Q[3][0],
            u**3*Q[0][1]+3*u*u*t*Q[1][1]+3*u*t*t*Q[2][1]+t**3*Q[3][1])


def dbez(Q, t):
    u = 1-t
    return (3*u*u*(Q[1][0]-Q[0][0])+6*u*t*(Q[2][0]-Q[1][0])+3*t*t*(Q[3][0]-Q[2][0]),
            3*u*u*(Q[1][1]-Q[0][1])+6*u*t*(Q[2][1]-Q[1][1])+3*t*t*(Q[3][1]-Q[2][1]))


def split(Q, t):
    P0, P1, P2, P3 = Q
    l = lambda a, b: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
    A, B, C = l(P0, P1), l(P1, P2), l(P2, P3)
    D, E = l(A, B), l(B, C); F = l(D, E)
    return (P0, A, D, F), (F, E, C, P3)


# ----------------------------------------------------------------------------- les bords
class Bord:
    def __init__(s, el):
        s.kind = el[0]
        if s.kind == 'L':
            s.p0, s.p1 = el[1], el[2]; s.d = sub(s.p1, s.p0); s.u = unit(s.d)
        else:
            s.q = el[1]
            s._ech = [(i/100.0, s.pt(i/100.0)) for i in range(400)]

    def pt(s, x):
        if s.kind == 'L': return add(s.p0, mul(s.d, x))
        q = int(math.floor(x)) % 4; t = x-math.floor(x)
        return bez(s.q[q], t)

    def tan(s, x):
        if s.kind == 'L': return s.u
        q = int(math.floor(x)) % 4; t = x-math.floor(x)
        d = dbez(s.q[q], min(max(t, 1e-6), 1-1e-6))
        return unit(d)

    def dist(s, p):
        """(distance, paramètre) du point p au bord."""
        if s.kind == 'L':
            L2 = dot(s.d, s.d)
            if L2 < 1e-9: return (norm(sub(p, s.p0)), 0.0)
            x = dot(sub(p, s.p0), s.d)/L2
            return (abs(cross(s.u, sub(p, s.p0))), x)
        best = min(s._ech, key=lambda e: (e[1][0]-p[0])**2+(e[1][1]-p[1])**2)
        x0 = best[0]; lo, hi = x0-0.012, x0+0.012
        for _ in range(40):
            m1, m2 = lo+(hi-lo)/3, hi-(hi-lo)/3
            if norm(sub(s.pt(m1), p)) < norm(sub(s.pt(m2), p)): hi = m2
            else: lo = m1
        x = (lo+hi)/2
        return (norm(sub(s.pt(x), p)), x % 4)


def croise(A, B, ga, gb):
    """Croisement des bords A et B près des paramètres ga, gb. Rend (xa, xb) ou None."""
    if A.kind == 'L' and B.kind == 'L':
        den = cross(A.d, B.d)
        if abs(den) < 1e-9: return None
        w = sub(B.p0, A.p0)
        return (cross(w, B.d)/den, cross(w, A.d)/den)
    if A.kind == 'E' and B.kind == 'L':
        r = croise(B, A, gb, ga); return None if r is None else (r[1], r[0])
    if A.kind == 'L' and B.kind == 'E':
        f = lambda x: cross(A.u, sub(B.pt(x), A.p0))
        best = None
        for w in (0.08, 0.2, 0.45):
            n = 60; xs = [gb-w+2*w*i/n for i in range(n+1)]; fs = [f(x) for x in xs]
            for i in range(n):
                if fs[i] == 0 or fs[i]*fs[i+1] < 0:
                    lo, hi = xs[i], xs[i+1]
                    for _ in range(50):
                        m = (lo+hi)/2
                        if f(lo)*f(m) <= 0: hi = m
                        else: lo = m
                    x = (lo+hi)/2
                    if best is None or abs(x-gb) < abs(best-gb): best = x
            if best is not None: break
        if best is None:                                       # contact tangent : pas de changement de signe
            lo, hi = gb-0.1, gb+0.1
            for _ in range(60):
                m1, m2 = lo+(hi-lo)/3, hi-(hi-lo)/3
                if abs(f(m1)) < abs(f(m2)): hi = m2
                else: lo = m1
            if abs(f((lo+hi)/2)) > 0.8: return None
            best = (lo+hi)/2
        L2 = dot(A.d, A.d)
        return (dot(sub(B.pt(best), A.p0), A.d)/L2, best)
    # ellipse × ellipse : Newton
    xa, xb = ga, gb
    for _ in range(60):
        F = sub(A.pt(xa), B.pt(xb))
        if norm(F) < 1e-7: break
        qa = int(math.floor(xa)) % 4; qb = int(math.floor(xb)) % 4
        da = dbez(A.q[qa], xa-math.floor(xa)); db = dbez(B.q[qb], xb-math.floor(xb))
        det = -da[0]*db[1]+db[0]*da[1]
        if abs(det) < 1e-9: return None
        dxa = (-F[0]*(-db[1])+db[0]*(-F[1]))/det
        dxb = (da[0]*(-F[1])-(-F[0])*da[1])/det
        dxa = max(-0.1, min(0.1, dxa)); dxb = max(-0.1, min(0.1, dxb))
        xa += dxa; xb += dxb
    if norm(sub(A.pt(xa), B.pt(xb))) > 0.01:
        # contact tangent : on prend le point de A le plus proche de B, près de la supposition
        lo, hi = ga-0.1, ga+0.1
        for _ in range(60):
            m1, m2 = lo+(hi-lo)/3, hi-(hi-lo)/3
            if B.dist(A.pt(m1))[0] < B.dist(A.pt(m2))[0]: hi = m2
            else: lo = m1
        xa = (lo+hi)/2; d, xb = B.dist(A.pt(xa))
        if d > 0.8: return None
    return (xa, xb)


# ----------------------------------------------------------------------------- appel d'une recette, en passe 2
def appel(nom, T):
    f = GLYPHES[nom][1]
    reg = geo.reg_debut()
    try:
        k = K(Params(T, True)); path = f(k, k.P)
    finally:
        geo.REG = None
    return path, [Bord(e) for e in reg]


def segments(path):
    rp = RecordingPen(); path.draw(rp)
    cs, cur, p0 = [], None, None
    for op, a in rp.value:
        if op == 'moveTo': cur = []; p0 = a[0]; last = a[0]
        elif op == 'lineTo': cur.append(('L', last, a[0])); last = a[0]
        elif op == 'curveTo': cur.append(('C', last)+tuple(a)); last = a[-1]
        elif op in ('closePath', 'endPath'):
            if norm(sub(last, p0)) > 1e-6: cur.append(('L', last, p0))
            cs.append(cur)
    return cs


def aire(cs):
    """Aire signée de contours (segments), lignes et cubiques comprises."""
    A = 0.0
    for c in cs:
        for s in c:
            if s[0] == 'L': (x0, y0), (x1, y1) = s[1], s[2]; A += (x0*y1-x1*y0)/2
            else:
                pts = [bez(s[1:], i/16) for i in range(17)]
                A += sum((a[0]*b[1]-b[0]*a[1])/2 for a, b in zip(pts, pts[1:]))
    return A


# ----------------------------------------------------------------------------- 1. reconnaître
TOL_L, TOL_C = 0.6, 1.2


def _candidats(seg, bords):
    if seg[0] == 'L':
        a, b = seg[1], seg[2]
        if norm(sub(a, b)) < 0.3: return None                    # morceau nul : il suit ses voisins
        return {i for i, B in enumerate(bords) if B.kind == 'L' and B.dist(a)[0] < TOL_L and B.dist(b)[0] < TOL_L}
    Q = seg[1:]
    pts = [bez(Q, t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    return {i for i, B in enumerate(bords) if B.kind == 'E' and all(B.dist(p)[0] < TOL_C for p in pts)}


def reconnaitre(path, bords):
    """Contours -> liste de contours, chacun une liste de courses [bord, nb de morceaux, morceaux]."""
    out = []
    for c in segments(path):
        cand = [_candidats(s, bords) for s in c]
        if any(x is not None and not x for x in cand): return None
        runs = []
        for s, cs in zip(c, cand):
            if runs and (cs is None or runs[-1]['set'] & cs):
                if cs is not None: runs[-1]['set'] &= cs
                runs[-1]['segs'].append(s)
            else:
                if cs is None: cs = set(range(len(bords)))
                runs.append({'set': set(cs), 'segs': [s]})
        if len(runs) > 1 and runs[0]['set'] & runs[-1]['set']:
            runs[0]['set'] &= runs[-1]['set']; runs[0]['segs'] = runs[-1]['segs']+runs[0]['segs']; runs.pop()
        for r in runs:
            r['bord'] = min(r['set'])
        out.append(runs)
    return out


def _arc_params(B, segs):
    a = segs[0][1]; b = segs[-1][-1]
    xa, xb = B.dist(a)[1], B.dist(b)[1]
    m = bez(segs[0][1:], 0.5) if segs[0][0] == 'C' else segs[0][1]
    xm = B.dist(m)[1]
    sens = 1 if ((xm-xa) % 4) < 2 else -1
    span = ((xb-xa)*sens) % 4
    if span < 1e-3: span = 4.0
    return xa, sens, span


def schema(nom):
    """La structure de la lettre à la référence : courses, nœuds, traitements."""
    path, bords = appel(nom, T_de(REF))
    if path is None: return None
    rec = reconnaitre(path, bords)
    if rec is None: return {'echec': 'reconnaissance'}
    conts = []
    for runs in rec:
        cr = []
        for r in runs:
            B = bords[r['bord']]
            d = {'bord': r['bord'], 'kind': B.kind}
            if B.kind == 'E':
                xa, sens, span = _arc_params(B, r['segs'])
                d.update(sens=sens, span=span, n=max(1, math.ceil(span/0.9-1e-6)))
            d['a'] = r['segs'][0][1]; d['b'] = r['segs'][-1][-1]
            cr.append(d)
        conts.append(cr)
    return {'conts': conts, 'nb_bords': len(bords)}


# ----------------------------------------------------------------------------- 2. rejouer
def _noeuds(sch, bords, guess):
    """Pour chaque contour, les paramètres des nœuds (fin de la course i-1 = début de la course i)."""
    res = []
    for ci, cr in enumerate(sch['conts']):
        if len(cr) == 1: res.append([]); continue
        nn = []
        for i, r in enumerate(cr):
            p = cr[i-1]; A, B = bords[p['bord']], bords[r['bord']]
            g = guess[ci][i] if guess else (A.dist(r['a'])[1], B.dist(r['a'])[1])
            x = croise(A, B, g[0], g[1])
            if x is None: return None
            nn.append(x)
        res.append(nn)
    return res


def _fit(B, x0, x1):
    P0, P3 = B.pt(x0), B.pt(x1)
    d0, d3 = B.tan(x0), B.tan(x1)
    if x1 < x0: d0, d3 = mul(d0, -1), mul(d3, -1)
    M = B.pt((x0+x1)/2)
    rhs = mul(sub(M, mul(add(P0, P3), 0.5)), 1/0.375)
    det = d0[0]*(-d3[1])-(-d3[0])*d0[1]
    if abs(det) < 1e-6:
        L = norm(sub(P3, P0))/3; a = b = L
    else:
        a = (rhs[0]*(-d3[1])-(-d3[0])*rhs[1])/det
        b = (d0[0]*rhs[1]-rhs[0]*d0[1])/det
    return ('C', P0, add(P0, mul(d0, a)), sub(P3, mul(d3, b)), P3)


def rejouer(sch, bords, noeuds):
    """Courses rejouées -> contours bruts (chaque course = liste de segments), même structure à toute graisse."""
    out = []
    for ci, cr in enumerate(sch['conts']):
        B0 = bords[cr[0]['bord']]
        if len(cr) == 1:                                           # contour fait d'un seul bord (o, O, 0)
            r = cr[0]
            if r['kind'] == 'L': return None
            segs = [('C',)+tuple(q) for q in B0.q]
            if r['sens'] < 0: segs = [('C', s[4], s[3], s[2], s[1]) for s in segs[::-1]]
            out.append([segs]); continue
        nn = noeuds[ci]; runs = []
        for i, r in enumerate(cr):
            B = bords[r['bord']]
            xa = nn[i][1]; xb = nn[(i+1) % len(cr)][0]
            if r['kind'] == 'L':
                runs.append([('L', B.pt(xa), B.pt(xb))])
            else:
                span = ((xb-xa)*r['sens']) % 4
                if abs(span-r['span']) > 2: span = span+4 if span < r['span'] else span-4
                n = r['n']; xs = [xa+r['sens']*span*j/n for j in range(n+1)]
                runs.append([_fit(B, xs[j], xs[j+1]) for j in range(n)])
        out.append(runs)
    return out


# ----------------------------------------------------------------------------- 3. traiter les nœuds
def _dir_fin(s):
    if s[0] == 'L': return unit(sub(s[2], s[1]))
    d = sub(s[4], s[3]) if norm(sub(s[4], s[3])) > 1e-6 else sub(s[4], s[2])
    return unit(d)


def _dir_debut(s):
    if s[0] == 'L': return unit(sub(s[2], s[1]))
    d = sub(s[2], s[1]) if norm(sub(s[2], s[1])) > 1e-6 else sub(s[3], s[1])
    return unit(d)


def _longueur(s):
    if s[0] == 'L': return norm(sub(s[2], s[1]))
    pts = [bez(s[1:], i/12) for i in range(13)]
    return sum(norm(sub(b, a)) for a, b in zip(pts, pts[1:]))


def _t_a_distance(s, d, depuis_fin):
    """Paramètre t où la distance (le long du segment) à son début, ou à sa fin, vaut d."""
    if s[0] == 'L':
        L = _longueur(s); f = d/L if L > 1e-9 else 0
        return 1-f if depuis_fin else f
    Q = s[1:]; pts = [bez(Q, i/64) for i in range(65)]
    acc = [0.0]
    for a, b in zip(pts, pts[1:]): acc.append(acc[-1]+norm(sub(b, a)))
    L = acc[-1]; cible = L-d if depuis_fin else d
    for i in range(64):
        if acc[i+1] >= cible:
            f = (cible-acc[i])/max(1e-9, acc[i+1]-acc[i]); return (i+f)/64
    return 1.0


def _coupe(s, t, garder):
    if s[0] == 'L':
        p = add(s[1], mul(sub(s[2], s[1]), t))
        return ('L', s[1], p) if garder == 'debut' else ('L', p, s[2])
    a, b = split(s[1:], t)
    return ('C',)+a if garder == 'debut' else ('C',)+b


def classer(sch, brut):
    """Décide, à la référence, le traitement de chaque nœud."""
    out = []
    for runs in brut:
        cl = []
        n = len(runs)
        for i in range(n):
            if n == 1: break
            s1 = runs[i-1][-1]; s2 = runs[i][0]
            u1, u2 = _dir_fin(s1), _dir_debut(s2)
            tour = math.degrees(math.atan2(cross(u1, u2), dot(u1, u2)))
            courbe = s1[0] == 'C' or s2[0] == 'C'
            if abs(tour) < 2: c = 'lisse'
            elif abs(tour) < 35 and courbe: c = 'coude'
            elif tour > 0: c = 'coin'                               # saillant : bout coupé, pointe, angle de fût
            elif tour < -115 and not courbe and _oblique(u1) and _oblique(u2):
                c = 'piege'                                         # creux d'un V, d'un A, d'un chevron
            elif courbe: c = 'raccord'                              # rentrant, courbe contre bord
            else: c = 'coin'                                        # rentrant entre deux droites : voulu
            cl.append(c)
        out.append(cl)
    return out


def _oblique(u):
    return 0.15 < abs(u[0]) < 0.985


def _poignee(tour_deg):
    th = math.radians(min(abs(tour_deg), 179))
    if th < 1e-3: return 1/3
    return 4/3*math.tan(th/4)/math.tan(th/2)


def traiter(brut, cl, T):
    """Applique raccords et pièges ; la structure obtenue ne dépend que de la classification."""
    out, tags = [], []
    for runs, cls in zip(brut, cl):
        runs = [list(r) for r in runs]
        n = len(runs)
        inserts = {}
        for i in range(n if n > 1 else 0):
            c = cls[i]
            if c in ('lisse', 'coin'): continue
            r1, r2 = runs[i-1], runs[i]
            s1, s2 = r1[-1], r2[0]
            C = s1[-1]
            if c == 'piege': d = 0.40*T+3
            elif c == 'coude': d = 0.55*T+10
            else: d = 0.34*T+8
            d1 = min(d, 0.45*_longueur(s1)); d2 = min(d, 0.45*_longueur(s2))
            t1 = _t_a_distance(s1, d1, True); t2 = _t_a_distance(s2, d2, False)
            s1n = _coupe(s1, t1, 'debut'); s2n = _coupe(s2, t2, 'fin')
            A, B = s1n[-1], s2n[1]
            u1, u2 = _dir_fin(s1n), _dir_debut(s2n)
            if c == 'piege':
                b = unit(sub(u1, u2)); dep = 0.14*T
                Dp = add(C, mul(b, dep)); td = unit(add(u1, u2))
                if norm(td) < 1e-6: td = (-b[1], b[0])
                la = norm(sub(Dp, A)); lb = norm(sub(B, Dp))
                ins = [('C', A, add(A, mul(u1, 0.45*la)), sub(Dp, mul(td, 0.40*la)), Dp),
                       ('C', Dp, add(Dp, mul(td, 0.40*lb)), sub(B, mul(u2, 0.45*lb)), B)]
            else:
                tour = math.degrees(math.atan2(cross(u1, u2), dot(u1, u2)))
                k = _poignee(tour)
                ins = [('C', A, add(A, mul(u1, k*d1)), sub(B, mul(u2, k*d2)), B)]
            r1[-1] = s1n; r2[0] = s2n
            inserts[i] = ins
        segs, tg = [], []
        for i in range(n):
            if i in inserts: segs.extend(inserts[i]); tg.extend([cls[i]]*len(inserts[i]))
            segs.extend(runs[i]); tg.extend([None]*len(runs[i]))
        out.append(segs); tags.append(tg)
    return out, tags


# ----------------------------------------------------------------------------- la famille entière
@lru_cache(maxsize=None)
def famille(nom):
    """Contours lissés à chaque graisse de GRAISSES_TEST (et diagnostics)."""
    sch = schema(nom)
    if sch is None: return None
    if 'echec' in sch: return {'echec': sch['echec']}
    ordre = [REF]+[w for w in range(REF+PAS, 901, PAS)]+[w for w in range(REF-PAS, 99, -PAS)]
    res, casse, guess_par = {}, [], {}
    cl = None; ref_brut = None
    for w in ordre:
        T = T_de(w)
        path, bords = appel(nom, T)
        if len(bords) != sch['nb_bords']: casse.append((w, 'primitives')); continue
        g = guess_par.get(REF if w == REF else (w-PAS if w > REF else w+PAS))
        nn = _noeuds(sch, bords, g)
        if nn is None: casse.append((w, 'croisement introuvable')); continue
        guess_par[w] = nn
        brut = rejouer(sch, bords, nn)
        if brut is None: casse.append((w, 'rejeu')); continue
        a_vraie = abs(aire(segments(path))); a_brut = abs(aire([sum(r, []) for r in brut]))
        if abs(a_vraie-a_brut) > 0.005*a_vraie+20:
            casse.append((w, f'topologie ({a_brut-a_vraie:+.0f} u²)'))
        rep = _replis(sch, brut, ref_brut)
        if rep: casse.append((w, rep))
        if cl is None: cl = classer(sch, brut); ref_brut = brut
        res[w], tags = traiter(brut, cl, T)
    if REF not in res: return {'echec': f'référence : {casse[0][1] if casse else "?"}'}
    return {'contours': res, 'casse': sorted(casse), 'classes': cl, 'tags': tags}


def _replis(sch, brut, ref):
    """Une course droite qui change de sens, ou un arc qui change d'étendue, = la lettre se replie."""
    if ref is None: return None
    for ci, (runs, rruns) in enumerate(zip(brut, ref)):
        for i, (r, rr) in enumerate(zip(runs, rruns)):
            if r[0][0] == 'L':
                v, vr = sub(r[0][2], r[0][1]), sub(rr[0][2], rr[0][1])
                if norm(vr) > 2 and dot(v, vr) <= 0: return f'repli (contour {ci}, course {i})'
    return None


def compatible(fam):
    sig = None
    for w, cs in fam['contours'].items():
        s = [''.join(x[0] for x in c) for c in cs]
        if sig is None: sig = s
        elif s != sig: return False
    return True


if __name__ == '__main__':
    import sys
    noms = sys.argv[1:] or list(GLYPHES)
    for n in noms:
        f = famille(n)
        if f is None: continue
        if 'echec' in f: print(f'{n:14s} ÉCHEC {f["echec"]}'); continue
        cs = f['casse']
        from collections import Counter
        cc = Counter(c for cl in f['classes'] for c in cl)
        print(f'{n:14s} {"ok " if not cs and compatible(f) else "!! "} {dict(cc)} '
              + (f'casse: {cs[:4]}{"…" if len(cs) > 4 else ""}' if cs else ''))
