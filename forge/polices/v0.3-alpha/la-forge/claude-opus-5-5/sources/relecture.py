"""relecture.py <avant.ttf> <après.ttf> <sortie.png> — avant / après des huit points de la relecture, sur les polices
CONSTRUITES (calt, crénage), en 400 et 700, avec trois repères tracés : hauteur d'x, milieu (X/2), ligne de base."""
import sys
from PIL import Image, ImageDraw, ImageFont

AV, AP, OUT = sys.argv[1:4]
X = 530; UPM = 1000
LIGNES = ["a æ ± + ≤ < ≥ ÷", ", ; ’ ‘ “ ” 0 O 0O v0.3", "a;b a-b a:b ; - : , ."]
S = 150                                     # taille en px
lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)


def police(ttf, wght):
    f = ImageFont.truetype(ttf, S)
    noms = [a['name'] for a in f.get_variation_axes()]
    f.set_variation_by_axes([float(wght) if (n.decode() if isinstance(n, bytes) else n).lower().startswith('weight') else 0.0
                             for n in noms])
    return f


blocs = []
for titre, ttf in (("AVANT (police livrée à 15:02)", AV), ("APRÈS la relecture", AP)):
    for wg in (400, 700):
        f = police(ttf, wg)
        for t in LIGNES:
            blocs.append((titre, wg, t, f))
W = 2300; lh = int(S*1.45); H = 60+len(blocs)*lh+2*60
im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
y = 20; dernier = None
for titre, wg, t, f in blocs:
    if titre != dernier:
        d.text((20, y), titre, font=lab, fill=(150, 60, 40) if 'AVANT' in titre else (40, 110, 60)); y += 50; dernier = titre
    base = y+int(S*1.0)
    for v, c in ((0, (120, 120, 120)), (X/2, (210, 120, 120)), (X, (120, 120, 120))):
        yy = base-v*S/UPM; d.line((0, yy, W, yy), fill=c, width=1)
    asc = f.getmetrics()[0]
    d.text((120, base-asc), t, font=f, fill=(20, 20, 20))
    d.text((20, base-40), str(wg), font=lab, fill=(150, 150, 150))
    y += lh
im = im.crop((0, 0, W, y+10)); im.save(OUT); print('->', OUT, im.size)
