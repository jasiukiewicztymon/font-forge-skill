"""peek.py — aperçu direct des recettes (sans compiler la police).
python3 peek.py style.json sortie.png "noms séparés par des espaces" [traits] [échelle] [--raw] [--pente=12]"""
import json, sys
from style import charger
from PIL import Image, ImageDraw
import build as B, check as K
from pen import flat

def main(a):
    P = charger(a[1]); names = a[3].split()
    ws = [float(x) for x in a[4].split(',')] if len(a) > 4 else sorted(P['weights'].values())
    sc = float(a[5]) if len(a) > 5 else 0.28; raw = '--raw' in a
    sl = next((float(x.split('=')[1]) for x in a if x.startswith('--pente=')), 0.0)
    SS = 3; s = sc*SS
    rows = []
    for w in ws:
        C, gl = B.raw_master(P, w, sl); x = 30/sc; items = []
        for n in names:
            g = gl[n]; cs = B.contours_of(g, {})
            xs = [p[0] for c in cs for p in flat(c, 8)] or [0, 300]
            items.append((n, cs, x-min(xs))); x += max(xs)-min(xs)+70
        rows.append((w, items, x))
    Wd = int(max(r[2] for r in rows)*s)+40; rh = int((P['cap']-P['dsc']+190)*s)
    img = Image.new('RGB', (Wd, rh*len(rows)), 'white'); d = ImageDraw.Draw(img)
    for i, (w, items, _) in enumerate(rows):
        y0 = i*rh+int((P['cap']+110)*s)
        T = lambda p, dx: (int((p[0]+dx)*s), int(y0-p[1]*s))
        for gy in (0, P['xh'], P['cap'], P['dsc']):
            d.line([(0, y0-gy*s), (Wd, y0-gy*s)], fill=(205, 225, 245), width=1)
        for n, cs, dx in items:
            outs, holes = K.union(cs, 16)
            for o in outs: d.polygon([T(p, dx) for p in o], fill=(20, 20, 20))
            for h in holes: d.polygon([T(p, dx) for p in h], fill='white')
            if raw:
                for c in cs:
                    pts = [T(p, dx) for p in flat(c, 12)]; d.line(pts+[pts[0]], fill=(230, 40, 40), width=SS)
    img = img.resize((img.width//SS, img.height//SS), Image.LANCZOS); img.save(a[2])

main(sys.argv)
