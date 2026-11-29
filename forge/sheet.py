"""sheet.py — planche de construction : repères -> squelette -> traits -> lettre finie.

    python3 sheet.py arpent.json planche.svg [lettres] [graisse]
"""
import json, sys
import build as B
from pen import flat


def path_d(c, ox, oy, k):
    s, segs = c
    P = lambda p: f"{ox+p[0]*k:.1f},{oy-p[1]*k:.1f}"
    d = 'M'+P(s)
    for g in segs:
        d += ('L'+P(g[1])) if g[0] == 'l' else ('C'+P(g[1])+' '+P(g[2])+' '+P(g[3]))
    return d+'Z'


def sheet(P, names, wght=400, wght2=700, slant2=None, k=0.20, standalone=True, colw=245):
    slant2 = P.get('slant_max', 0) if slant2 is None else slant2
    topo = B.learn_welds(P)
    C1, g1 = B.raw_master(P, B.stroke_at(P, wght), 0.0)
    C2, g2 = B.raw_master(P, B.stroke_at(P, wght2), slant2)
    X, CAP, ASC, DSC = P['xh'], P['cap'], P['asc'], P['dsc']
    rowh, padx = int((ASC-DSC+150)*k), 30
    heads = ['1 · repères et squelette', '2 · traits (plume)', f'3 · lettre finie ({wght})', (f'4 · gras penché ({wght2}, {slant2:g}°)' if slant2 else f'4 · gras ({wght2})')]
    Wd, Hd = padx*2+colw*4, 46+rowh*len(names)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wd} {Hd}" width="{Wd}" height="{Hd}" class="planche" '
         f'font-family="system-ui,sans-serif" font-size="11"' + (' style="color:#141417;background:#fff"' if standalone else '') + '>']
    if standalone: o.append(f'<rect width="{Wd}" height="{Hd}" fill="#fff"/>')
    for i, h in enumerate(heads):
        o.append(f'<text x="{padx+colw*i}" y="20" fill="currentColor" opacity=".6" letter-spacing=".06em">{h.upper()}</text>')
    for r, n in enumerate(names):
        oy = 46+rowh*r+int((ASC+70)*k)
        for col in range(4):
            ox = padx+colw*col
            G = g2[n] if col == 3 else g1[n]
            cs_all = B.contours_of(G, topo)
            xs = [p[0] for c in cs_all for p in flat(c, 4)]
            ox -= min(xs)*k if col == 3 else 0
            for y, lab in ((0, ''), (X, 'x'), (CAP, 'cap'), (DSC, '')):
                o.append(f'<line x1="{padx+colw*col-6}" x2="{padx+colw*col+colw-26}" y1="{oy-y*k:.1f}" y2="{oy-y*k:.1f}" '
                         f'stroke="currentColor" stroke-opacity=".22" stroke-dasharray="3 3"/>')
            if col == 0:
                for s in G.skel:
                    pts = [s[1], s[2]] if s[0] == 'L' else None
                    if pts:
                        o.append(f'<line x1="{ox+pts[0][0]*k:.1f}" y1="{oy-pts[0][1]*k:.1f}" x2="{ox+pts[1][0]*k:.1f}" y2="{oy-pts[1][1]*k:.1f}" '
                                 f'stroke="#d2452a" stroke-width="1.6" stroke-linecap="round"/>')
                    else:
                        a, c1, c2, b = s[1:]
                        P_ = lambda p: f"{ox+p[0]*k:.1f},{oy-p[1]*k:.1f}"
                        o.append(f'<path d="M{P_(a)}C{P_(c1)} {P_(c2)} {P_(b)}" fill="none" stroke="#d2452a" stroke-width="1.6" stroke-linecap="round"/>')
                    for p in (s[1], s[-1]):
                        o.append(f'<circle cx="{ox+p[0]*k:.1f}" cy="{oy-p[1]*k:.1f}" r="2.1" fill="#d2452a"/>')
            elif col == 1:
                for kind, shape, _ in G.parts:
                    cs = [B.poly_contour(shape)] if kind == 'poly' else shape
                    d = ''.join(path_d(c, ox, oy, k) for c in cs)
                    o.append(f'<path d="{d}" fill="currentColor" fill-opacity=".16" stroke="currentColor" stroke-width="1" stroke-opacity=".8"/>')
            else:
                d = ''.join(path_d(c, ox, oy, k) for c in cs_all)
                o.append(f'<path d="{d}" fill="currentColor"/>')
    o.append('</svg>')
    return '\n'.join(o)


if __name__ == '__main__':
    P = json.load(open(sys.argv[1]))
    names = sys.argv[3].split(',') if len(sys.argv) > 3 else ['n', 'a', 'e', 's', 'R', 'K', 'two', 'y']
    open(sys.argv[2], 'w').write(sheet(P, names, int(sys.argv[4]) if len(sys.argv) > 4 else 400))
