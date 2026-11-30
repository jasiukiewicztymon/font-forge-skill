"""liaisons.py — vérifier, sur la police CONSTRUITE, qu'une écriture attachée se lie sans trou ni bosse (guide 10).

    python3 liaisons.py police.ttf                  toutes les paires de minuscules, aux graisses mini, défaut et maxi
    python3 liaisons.py police.ttf planche.png      et une planche : les liaisons en défaut, sinon un échantillon, en grand

    python3 liaisons.py "out_<nom>/<Police>[wght].ttf" out_<nom>/liaisons.png

joints.py l'appelle tout seul : une police dont les minuscules se touchent par dessin (« nn ») est une écriture
attachée, et ses liaisons sont vérifiées avec le reste.

Chaque paire est mise en forme par HarfBuzz, comme dans un navigateur (calt compris : les formes d'entrée et de sortie
que la police pose selon la voisine). À la frontière des deux lettres (l'avance de la première), on lit l'encre
colonne par colonne sur ±F unités, contours des deux lettres réunis :
  TROU     à la frontière, l'encre de la première lettre et celle de la seconde ne se rejoignent pas ;
  BOSSE    la hauteur d'encre de la liaison varie de plus de TOL unités dans la fenêtre : un bout rond qui dépasse,
           deux traits décalés, un coude. Coupé à la verticale, un trait droit garde la même hauteur de coupe.
Les paires sans calt (logiciel qui ignore la feature) ne sont pas vérifiées : une liaison posée par calt y est coupée,
c'est voulu (chaque lettre finit proprement, la suivante garde sa forme par défaut).
La dernière ligne dit TOUT EST CONFORME, ou le nombre d'écarts ; le code de sortie suit.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import math
import pathops
from fontTools.pens.recordingPen import RecordingPen

F = 10.0             # demi-longueur de liaison lue de part et d'autre de la jonction (unités)
TOL = 1.5            # variation tolérée de l'épaisseur, en travers de la liaison (unités)
LETTRES = 'abcdefghijklmnopqrstuvwxyzéèàçôœ'


def _plat(rec, n=12):
    """Contours (listes de points) d'un enregistrement de stylo : droites, quadratiques (TrueType), cubiques."""
    out, cur = [], []
    for op, a in rec.value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'curveTo':
            p0 = cur[-1]; c1, c2, p3 = a
            for i in range(1, n+1):
                t = i/n; u = 1-t
                cur.append((u**3*p0[0]+3*u*u*t*c1[0]+3*u*t*t*c2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*c1[1]+3*u*t*t*c2[1]+t**3*p3[1]))
        elif op == 'qCurveTo':
            pts = list(a); p0 = cur[-1]
            ctrl, fin = pts[:-1], pts[-1]
            for k, c in enumerate(ctrl):                    # points sur la courbe sous-entendus entre deux contrôles
                p1 = fin if k == len(ctrl)-1 else ((c[0]+ctrl[k+1][0])/2, (c[1]+ctrl[k+1][1])/2)
                for i in range(1, n+1):
                    t = i/n; u = 1-t
                    cur.append((u*u*p0[0]+2*u*t*c[0]+t*t*p1[0], u*u*p0[1]+2*u*t*c[1]+t*t*p1[1]))
                p0 = p1
        elif op in ('closePath', 'endPath'):
            if len(cur) > 2: out.append(cur)
            cur = []
    return out


def _encre(N, wght, noms_x):
    """Les contours réunis (pathops) de glyphes posés à leurs abscisses, à la graisse donnée."""
    f = N.hb.Font(N.face)
    if 'fvar' in N.tt: f.set_variations({'wght': wght})
    path = pathops.Path(); pen = path.getPen()
    for nom, x in noms_x:
        rec = RecordingPen(); f.draw_glyph_with_pen(N.tt.getGlyphID(nom), rec)
        for c in _plat(rec):
            pen.moveTo((c[0][0]+x, c[0][1]))
            for p in c[1:]: pen.lineTo((p[0]+x, p[1]))
            pen.closePath()
    path.fillType = pathops.FillType.WINDING
    rec = RecordingPen(); pathops.simplify(path, fix_winding=True).draw(rec)
    return _plat(rec)


def _colonne(polys, x):
    """Les intervalles d'encre [(bas, haut)] sur la verticale x (contours sans chevauchement : pair / impair)."""
    ys = []
    for c in polys:
        for (x0, y0), (x1, y1) in zip(c, c[1:]+c[:1]):
            if (x0 <= x < x1) or (x1 <= x < x0):
                ys.append(y0+(x-x0)*(y1-y0)/(x1-x0))
    ys.sort()
    return list(zip(ys[0::2], ys[1::2]))


def _paire(N, txt, wght):
    """(glyphes, frontière, contours de la 1re lettre, de la 2de, des deux) d'une paire mise en forme."""
    noms, _, avances = N.forme(txt, wght)
    if len(noms) != 2: return None
    b = float(avances[0])
    A = _encre(N, wght, [(noms[0], 0.0)]); Bc = _encre(N, wght, [(noms[1], b)]); U = _encre(N, wght, [(noms[0], 0.0), (noms[1], b)])
    return noms, b, A, Bc, U


def _coupe(polys, P0, d):
    """Les intervalles d'encre [(t0, t1)] le long de la droite P0 + t·d (contours sans chevauchement : pair / impair)."""
    ts = []
    for c in polys:
        for (x0, y0), (x1, y1) in zip(c, c[1:]+c[:1]):
            ex, ey = x1-x0, y1-y0; den = d[0]*ey-d[1]*ex
            if abs(den) < 1e-12: continue
            qx, qy = x0-P0[0], y0-P0[1]
            t = (qx*ey-qy*ex)/den; u = (qx*d[1]-qy*d[0])/den
            if 0.0 <= u < 1.0: ts.append(t)
    ts.sort()
    return list(zip(ts[0::2], ts[1::2]))


def _proche(runs, y):
    """L'intervalle le plus proche de y (celui de la liaison), ou None."""
    return min(runs, key=lambda r_: abs(0.5*(r_[0]+r_[1])-y)) if runs else None


def mesurer(N, txt, wght, jonctions=None):
    """('ok' | 'trou' | 'marche', détail, épaisseur du trait à la jonction) d'une paire à une graisse ; None si la paire
    n'est pas faite de deux glyphes.
      1. La JONCTION : là où l'encre des deux lettres se recouvre, près de la frontière (dans une police penchée, elle
         est un peu à côté de l'avance : la pente s'applique au dessin, pas aux chasses). Aucune : un TROU.
      2. L'axe de la liaison, lu sur l'entrée de la seconde lettre seule (un trait droit, juste après la jonction).
      3. En travers de cet axe, sur ±4 u (où les deux traits sont entiers), les bords de l'encre de chaque lettre : ils
         doivent coïncider au moins d'un côté (de l'autre, une lettre peut longer un autre de ses traits : le pont du o
         quitte l'épaule de la panse), et aucun ne doit rentrer dans le trait. Sinon : une MARCHE (deux traits décalés,
         d'épaisseur ou d'angle différents).
      4. La liaison ne s'interrompt pas sur ±F le long de l'axe (sinon : un TROU)."""
    pr = _paire(N, txt, wght)
    if pr is None: return None
    noms, b, A, Bc, U = pr
    def dans(polys, x, y): return any(r_[0] <= y <= r_[1] for r_ in _colonne(polys, x))
    pt = next(((b+dx, y) for dx, y in (jonctions or []) if dans(A, b+dx, y) and dans(Bc, b+dx, y)), None)
    if pt is None:
        if jonctions:
            return 'trou', f"{' '.join(noms)} : à aucun des points de jonction de la police les deux lettres ne se rejoignent", None
        zone = []
        for k in range(-60, 61):
            x = b+2.0*k
            com = [(max(a[0], c[0]), min(a[1], c[1])) for a in _colonne(A, x) for c in _colonne(Bc, x) if min(a[1], c[1]) > max(a[0], c[0])]
            if com: zone.append((x, com[0]))
        if not zone:
            return 'trou', f"{' '.join(noms)} : près de la frontière, les deux lettres ne se rejoignent pas", None
        x_, com = zone[len(zone)//2]; pt = (x_, 0.5*(com[0]+com[1]))
    xj, yc = pt
    r1, r2 = _proche(_colonne(Bc, xj+4.0), yc), _proche(_colonne(Bc, xj+10.0), yc)
    if r1 is None or r2 is None:
        return 'trou', f"{' '.join(noms)} : la seconde lettre n'a pas d'entrée à la jonction", None
    c1, c2 = (xj+4.0, 0.5*(r1[0]+r1[1])), (xj+10.0, 0.5*(r2[0]+r2[1]))
    d = (c2[0]-c1[0], c2[1]-c1[1]); n_ = math.hypot(*d); d = (d[0]/n_, d[1]/n_)
    C0 = (xj, c1[1]+(xj-c1[0])*d[1]/d[0])
    for _ in range(4):                                 # affiner : le milieu d'une coupe d'un trait droit est sur son axe
        m = []
        for s in (2.0, 10.0):
            P = (C0[0]+s*d[0], C0[1]+s*d[1]); r = _proche(_coupe(Bc, P, (-d[1], d[0])), 0.0)
            if r is None: break
            m.append((P[0]-d[1]*0.5*(r[0]+r[1]), P[1]+d[0]*0.5*(r[0]+r[1])))
        if len(m) < 2: break
        d = (m[1][0]-m[0][0], m[1][1]-m[0][1]); n_ = math.hypot(*d); d = (d[0]/n_, d[1]/n_)
        C0 = (m[0][0]-2.0*d[0], m[0][1]-2.0*d[1])
    nrm = (-d[1], d[0])
    ep = []
    for k in range(-2, 3):
        P0 = (C0[0]+2.0*k*d[0], C0[1]+2.0*k*d[1])
        a, c = _proche(_coupe(A, P0, nrm), 0.0), _proche(_coupe(Bc, P0, nrm), 0.0)
        if a is None or c is None or not (a[0] <= 0.0 <= a[1] and c[0] <= 0.0 <= c[1]):
            return 'trou', f"{' '.join(noms)} : les deux traits ne se recouvrent pas à la jonction", None
        e_ = c[1]-c[0]; ep.append(e_)
        accord = abs(a[0]-c[0]) <= TOL or abs(a[1]-c[1]) <= TOL
        if not accord or min(a[0], c[0]) > -0.5*e_+TOL or max(a[1], c[1]) < 0.5*e_-TOL:
            return 'marche', (f"{' '.join(noms)} : à la jonction, les bords des deux traits ne coïncident pas "
                              f"({a[0]:+.1f} / {a[1]:+.1f} contre {c[0]:+.1f} / {c[1]:+.1f} u)"), None
    for k in range(-int(F/2), int(F/2)+1):
        r = _proche(_coupe(U, (C0[0]+2.0*k*d[0], C0[1]+2.0*k*d[1]), nrm), 0.0)
        if r is None or not r[0] <= 0.0 <= r[1]:
            return 'trou', f"{' '.join(noms)} : la liaison s'interrompt à {2*k:+d} u de la jonction", None
    return 'ok', '', sum(ep)/len(ep), (C0[0]-b, C0[1])


def attachee(N):
    """La police est-elle une écriture attachée ? (deux n se touchent à la frontière, par dessin)"""
    if not all(ord(c) in N.tt.getBestCmap() for c in 'nn'): return False
    r = mesurer(N, 'nn', N.graisses[0])
    return r is not None and r[0] != 'trou'


def jonctions(N, wght):
    """Les points de jonction de la police à cette graisse, en (décalage depuis la frontière, hauteur) : toutes les
    liaisons d'une écriture attachée partent et arrivent sur une même droite, donc au même point par rapport à la
    frontière — celui de « nn » pour la liaison basse, et un autre pour une liaison haute (« on », « vn »...). Les
    mesurer une fois évite de chercher la jonction paire par paire (en gras, l'entrée touche souvent la lettre d'avant
    ailleurs qu'à la jonction)."""
    def chemin(polys):
        P = pathops.Path(); pen = P.getPen()
        for c in polys:
            pen.moveTo(c[0])
            for q in c[1:]: pen.lineTo(q)
            pen.closePath()
        return P
    out = []
    for p in ('nn', 'on', 'bn', 'vn', 'wn', 'rn'):
        if not all(ord(c) in N.tt.getBestCmap() for c in p): continue
        pr = _paire(N, p, wght)
        if pr is None: continue
        noms, b, A, Bc, U = pr
        # le recouvrement des deux encres près de la frontière : deux bouts de trait sur une même droite, symétriques
        # autour de la jonction — son centre de gravité EST la jonction
        rec = RecordingPen(); pathops.op(chemin(A), chemin(Bc), pathops.PathOp.INTERSECTION).draw(rec)
        mor = [c for c in _plat(rec) if len(c) > 2]
        if not mor: continue
        def cg(c):
            a_ = sum(c[i][0]*c[(i+1) % len(c)][1]-c[(i+1) % len(c)][0]*c[i][1] for i in range(len(c)))/2 or 1e-9
            return (sum((c[i][0]+c[(i+1) % len(c)][0])*(c[i][0]*c[(i+1) % len(c)][1]-c[(i+1) % len(c)][0]*c[i][1]) for i in range(len(c)))/(6*a_),
                    sum((c[i][1]+c[(i+1) % len(c)][1])*(c[i][0]*c[(i+1) % len(c)][1]-c[(i+1) % len(c)][0]*c[i][1]) for i in range(len(c)))/(6*a_))
        g_ = min((cg(c) for c in mor), key=lambda q: abs(q[0]-b))
        j = (g_[0]-b, g_[1])
        if all(abs(j[0]-o[0]) > 6 or abs(j[1]-o[1]) > 6 for o in out): out.append(j)
    return out


def verifier(N, dit, planche=None):
    """Les liaisons de toutes les paires de minuscules (LETTRES × LETTRES), aux graisses de N. Rend la liste des écarts,
    ou None si la police n'est pas une écriture attachée. `dit(ok, quoi, détail)` écrit une ligne (joints.py)."""
    if not attachee(N): return None
    cm = N.tt.getBestCmap(); lettres = [c for c in LETTRES if ord(c) in cm]
    print(f"LIAISONS — écriture attachée : {len(lettres)}×{len(lettres)} paires de minuscules, calt compris ; bords des deux "
          f"traits à la jonction (±{TOL:g} u), liaison continue sur ±{F:g} u")
    ecarts, vus = [], []
    for w in N.graisses:
        faux, hs = [], []
        J = jonctions(N, w)
        print(f"  graisse {w} : point(s) de jonction (depuis la frontière) : " + ', '.join(f"({dx:+.0f} ; {y:.0f})" for dx, y in J))
        for a in lettres:
            for c in lettres:
                r = mesurer(N, a+c, w, J)
                if r is None: continue
                if r[0] != 'ok': faux.append((a+c, r))
                else: hs.append(r[2])
        detail = '; '.join(r[1] for _, r in faux[:3])
        dit(not faux, f"graisse {w} : {len(lettres)**2-len(faux)} paires liées sans trou ni marche sur {len(lettres)**2}"
            + (f" (épaisseur du trait à la jonction : {min(hs):.1f} à {max(hs):.1f} u)" if hs else ''), detail)
        ecarts += [f'{p}@{w}' for p, _ in faux]; vus += [(p, w) for p, _ in faux]
    if planche: dessiner(N, planche, [p for p, _ in vus][:12] or ['nn', 'on', 'oe', 'ba', 'vi', 'gn', 'rs', 'ou', 'jo', 'ze', 'ki', 'œu'])
    return ecarts


def dessiner(N, sortie, paires, corps=220):
    """Une planche : chaque paire en grand, aux graisses de N, la frontière marquée d'un trait fin."""
    from PIL import Image, ImageDraw
    s = corps/1000.0; marge = 40; lh = int(1.25*corps)
    larg = int(marge*2+len(N.graisses)*1.6*corps*1.15); H = marge+len(paires)*lh
    im = Image.new('RGB', (larg, H), 'white'); d = ImageDraw.Draw(im)
    for i, p in enumerate(paires):
        for j, w in enumerate(N.graisses):
            pr = _paire(N, p, w)
            if pr is None: continue
            noms, b, A, Bc, U = pr
            x0 = marge+j*1.6*corps*1.15+0.3*corps; y0 = marge+i*lh+0.85*corps
            aire = lambda q: sum(q[k][0]*q[(k+1) % len(q)][1]-q[(k+1) % len(q)][0]*q[k][1] for k in range(len(q)))
            sg = 1 if U and aire(max(U, key=lambda q: abs(aire(q)))) > 0 else -1
            for c in sorted(U, key=lambda q: -abs(aire(q))):             # du plus grand au plus petit : les trous par-dessus
                d.polygon([(x0+q[0]*s, y0-q[1]*s) for q in c], fill=(20, 20, 20) if aire(c)*sg > 0 else 'white')
            d.line([(x0+b*s, y0-0.95*corps), (x0+b*s, y0+0.25*corps)], fill=(220, 60, 60), width=1)
            d.text((x0-0.25*corps, y0-0.95*corps), f"{p} {w}", fill=(120, 120, 120))
    im.save(sortie); print('planche ->', sortie)


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    import joints
    N = joints.Police(sys.argv[1]); ec = []

    def dit(ok, quoi, detail=''):
        print(f"  {'ok ' if ok else 'NON'} {quoi}" + (f" — {detail}" if detail else ''))
    r = verifier(N, dit, sys.argv[2] if len(sys.argv) > 2 else None)
    if r is None: print("pas une écriture attachée (deux n ne se touchent pas) : rien à vérifier"); sys.exit(0)
    print("TOUT EST CONFORME" if not r else f"{len(r)} ÉCART(S) — lignes « NON » ci-dessus")
    sys.exit(1 if r else 0)
