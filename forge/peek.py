"""peek.py — aperçu direct des recettes (sans compiler la police).
python3 peek.py style.json sortie.png "n a e two period" [traits] [échelle] [--raw] [--pente=12] [--mesure]

Le 3e argument : des NOMS de glyphes séparés par des espaces (n, two, period, eacute...) ou des suites de caractères
(« Il1 0O »). [traits] : des ÉPAISSEURS DE FÛT séparées par des virgules (les valeurs de "weights", ex. 54,122), pas des
valeurs wght ; par défaut, toutes celles du style. --raw montre le contour de chaque trait en rouge.
--mesure écrit, pour chaque lettre et chaque épaisseur, où elle commence et finit (gauche, droite, bas, haut) : pour
voir de combien une lettre dépasse d'un repère sans avoir à le deviner sur l'image.
Écris l'image dans le dossier de sortie de la police (out_<nom>/...), pas ailleurs : le dossier est créé au besoin."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import json, sys
from style import charger
from PIL import Image, ImageDraw
import build as B, check as K
from pen import flat

def main(a):
    opts = [x for x in a if x.startswith('--')]; a = [x for x in a if not x.startswith('--')]
    if len(a) < 4: sys.exit(__doc__)
    P = charger(a[1]); demandes = a[3].split()
    ws = [float(x) for x in a[4].split(',')] if len(a) > 4 else sorted(P['weights'].values())
    sc = float(a[5]) if len(a) > 5 else 0.28; raw = '--raw' in opts; mesure = '--mesure' in opts
    sl = next((float(x.split('=')[1]) for x in opts if x.startswith('--pente=')), 0.0)
    SS = 3; s = sc*SS
    rows = []
    for w in ws:
        C, gl = B.raw_master(P, w, sl); x = 30/sc; items = []
        # un mot = un NOM de glyphe (n, eacute, two, period...) ou, s'il n'existe pas, une suite de CARACTÈRES (« Il1 », « 0O »)
        par_code = {u: n for n, g in gl.items() for u in g.uni}
        names = []
        for d in demandes:
            if d in gl: names.append(d); continue
            inconnus = [ch for ch in d if ord(ch) not in par_code]
            if inconnus:
                sys.exit(f"peek : « {d} » n'est ni un nom de glyphe ni une suite de caractères dessinés (inconnu : {' '.join(inconnus)}). "
                         f"Les lettres accentuées sont assemblées à la construction : regarde la lettre et l'accent séparément "
                         f"(e, acute). Noms disponibles : python3 aide.py glyphes {a[1]}")
            names += [par_code[ord(ch)] for ch in d]
        for n in names:
            g = gl[n]; cs = B.contours_of(g, {})
            xs = [p[0] for c in cs for p in flat(c, 8)] or [0, 300]
            if mesure and cs:
                ys = [p[1] for c in cs for p in flat(c, 8)]
                print(f"  fût {w:g}  {n:12s} gauche {min(xs):7.1f}  droite {max(xs):7.1f}  bas {min(ys):7.1f}  haut {max(ys):7.1f}")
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
            # du plus grand au plus petit : un morceau posé DANS une contre-forme (le point d'un zéro pointé) reste visible
            aire = lambda q: abs(sum(q[i][0]*q[(i+1) % len(q)][1]-q[(i+1) % len(q)][0]*q[i][1] for i in range(len(q))))
            for q, noir in sorted([(o, True) for o in outs]+[(h, False) for h in holes], key=lambda t: -aire(t[0])):
                d.polygon([T(p, dx) for p in q], fill=(20, 20, 20) if noir else 'white')
            if raw:
                for c in cs:
                    pts = [T(p, dx) for p in flat(c, 12)]; d.line(pts+[pts[0]], fill=(230, 40, 40), width=SS)
    img = img.resize((img.width//SS, img.height//SS), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(a[2])), exist_ok=True); img.save(a[2])
    if mesure: print(f"  repères : ligne de base 0, hauteur d'x {P['xh']}, capitales {P['cap']}, ascendantes {P['asc']}, descendantes {P['dsc']}")
    print(f"aperçu -> {a[2]}  ({len(rows)} épaisseur(s) de fût : {', '.join(f'{r[0]:g}' for r in rows)} ; une ligne par épaisseur)")

main(sys.argv)
