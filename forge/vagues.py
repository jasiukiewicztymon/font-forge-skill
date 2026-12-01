"""vagues.py — trouver les VAGUELETTES et les COUDES dans les traits d'une police tracée par gestes (le squelette).

    python3 vagues.py style.json                 les minuscules, à la graisse la plus maigre, par défaut et la plus grasse
    python3 vagues.py style.json --tout          tous les glyphes (capitales, chiffres, signes)
    python3 vagues.py style.json 48,84           à ces épaisseurs de fût

Une courbe bien tracée tourne d'UN seul sens entre deux droites : un arc de cercle, une boucle, un crochet. Une
vaguelette, c'est un petit tour à l'envers collé à un grand : la courbe tourne un peu d'un côté, puis franchement de
l'autre — le trait « ondule » (« j'ai pas envie des petites vaguelettes en plein milieu »). On suit chaque trait (les
segments du squelette qui se touchent bout à bout), on y lit la direction pas à pas, et on découpe ses tours en LOBES
(des tours d'un même sens). Est signalé :
  VAGUE   un lobe de moins de SEUIL degrés, dont la FLÈCHE (l'écart à sa corde) dépasse FLECHE unités, à côté d'un lobe de
          sens contraire au moins 1,5 fois plus grand. Un S voulu (le creux d'une liaison haute, deux lobes égaux) ne
          l'est pas ; une inflexion de quelques degrés sur toute une liaison (flèche d'une unité) non plus : elle ne se voit
          pas.
  COUDE   un saut de direction de 2 à 60° entre deux segments qui se suivent, dont l'un au moins est une courbe (au-delà
          de 60°, c'est une pointe voulue).
Un trait fait seulement de droites n'est pas lu : c'est une ligne brisée voulue (le bec de la gothique) ou le squelette
de construction d'une base qui calcule ses contours à part (la plume biaise de serif-texte) — pas la forme dessinée.
La cause habituelle : une courbe dont les deux tangentes ne sont pas symétriques autour de sa corde, tracée avec des
poignées égales — elle part un peu à l'envers. Remède (attachee.py, Chemin.vers) : les poignées vont vers le sommet où se
croisent les deux tangentes ; et quand la corde sort de l'angle des tangentes (la courbe DOIT onduler), changer le point
ou la direction visés, pas les poignées.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import math

SEUIL, FLECHE = 20.0, 1.5


def _points(seg, n=40):
    """(point, dérivée) le long d'un segment du squelette ('L', a, b) ou ('C', p0, p1, p2, p3)."""
    if seg[0] == 'L':
        a, b = seg[1], seg[2]; d = (b[0]-a[0], b[1]-a[1])
        return [((a[0]+d[0]*i/n, a[1]+d[1]*i/n), d) for i in range(n+1)]
    p0, p1, p2, p3 = seg[1:]
    out = []
    for i in range(n+1):
        t = i/n; u = 1-t
        p = tuple(u**3*p0[j]+3*u*u*t*p1[j]+3*u*t*t*p2[j]+t**3*p3[j] for j in (0, 1))
        d = tuple(3*u*u*(p1[j]-p0[j])+6*u*t*(p2[j]-p1[j])+3*t*t*(p3[j]-p2[j]) for j in (0, 1))
        out.append((p, d))
    return out


def traits(skel):
    """Les traits d'un glyphe : les segments du squelette qui se suivent bout à bout."""
    ch = []
    for s in skel:
        if ch and math.dist(ch[-1][-1][-1], s[1]) < 0.5: ch[-1].append(s)
        else: ch.append([s])
    return ch


def _ang(d): return math.degrees(math.atan2(d[1], d[0]))
def _wrap(a): return (a+180.0) % 360.0-180.0


def defauts(trait, seuil=SEUIL, fleche=FLECHE):
    """Les vaguelettes et les coudes d'un trait : [('VAGUE', tour°, flèche, point) | ('COUDE', saut°, 0, point)]."""
    out, th, P = [], [], []
    if all(s[0] == 'L' for s in trait): return out
    for i, s in enumerate(trait):
        pd = _points(s)
        if i and th and math.hypot(*pd[0][1]) > 1e-6 and 'C' in (s[0], trait[i-1][0]):
            saut = _wrap(_ang(pd[0][1])-th[-1])
            if 2.0 < abs(saut) < 60.0: out.append(('COUDE', round(saut, 1), 0.0, tuple(round(v) for v in pd[0][0])))
        for p, d in pd:
            if math.hypot(*d) > 1e-6: th.append(_ang(d)); P.append(p)
    lobes = []                                        # [signe, tour, premier indice, dernier indice]
    for k in range(1, len(th)):
        dt = _wrap(th[k]-th[k-1])
        if abs(dt) < 1e-3: continue
        sg = 1 if dt > 0 else -1
        if lobes and lobes[-1][0] == sg: lobes[-1][1] += dt; lobes[-1][3] = k
        else: lobes.append([sg, dt, k-1, k])
    for k, (sg, t, i0, i1) in enumerate(lobes):
        A, B = P[i0], P[i1]; L = math.dist(A, B) or 1.0
        f = max(abs((q[0]-A[0])*(B[1]-A[1])-(q[1]-A[1])*(B[0]-A[0]))/L for q in P[i0:i1+1])
        voisins = [lobes[j][1] for j in (k-1, k+1) if 0 <= j < len(lobes)]
        if 0.5 <= abs(t) < seuil and f > fleche and any(abs(v) > 1.5*abs(t) for v in voisins):
            out.append(('VAGUE', round(t, 1), round(f, 1), tuple(round(v) for v in P[(i0+i1)//2])))
    return out


def glyphes(gl, tout=False, seuil=SEUIL, fleche=FLECHE):
    """{nom: [défauts]} pour les glyphes d'un master (dessin direct : build.raw_master), minuscules seules par défaut."""
    res = {}
    for n, g in sorted(gl.items()):
        if not getattr(g, 'skel', None) or (not tout and getattr(g, 'case', None) != 'lc'): continue
        d = [x for tr in traits(g.skel) for x in defauts(tr, seuil, fleche)]
        if d: res[n] = d
    return res


def main(a):
    if len(a) < 2: sys.exit(__doc__)
    import build as B
    from style import charger
    P = charger(a[1]); tout = '--tout' in a; a = [x for x in a if not x.startswith('--')]
    ws = [float(x) for x in a[2].split(',')] if len(a) > 2 else \
        sorted({min(P['weights'].values()), B.stroke_at(P, P.get('default_wght', 400)), max(P['weights'].values())})
    n = 0
    for w in ws:
        C, gl = B.raw_master(P, w, 0.0)[:2]
        res = glyphes(gl, tout)
        for nom, ds in res.items():
            for d in ds: print(f"  {d[0]:5} trait {w:.0f} u  {nom:12} {d[1]:+6.1f}°" + (f", flèche {d[2]:.1f} u" if d[0] == 'VAGUE' else '') + f" en {d[3]}")
        n += sum(len(v) for v in res.values())
    print("AUCUNE VAGUELETTE" if not n else f"{n} DÉFAUT(S)")
    return 1 if n else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
