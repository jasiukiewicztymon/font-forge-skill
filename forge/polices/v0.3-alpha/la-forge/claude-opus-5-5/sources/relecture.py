"""relecture.py <avant.ttf> <après.ttf> <sortie.png> ["ligne|ligne"] — avant / après sur les polices CONSTRUITES
(calt, crénage), en 400 et 700, avec les repères tracés : ligne de base, milieu des minuscules (X/2, rouge), axe des
signes (0,55 X, bleu), centre des capitales (CAP/2, vert), hauteur d'x et capitale (gris)."""
import sys
from PIL import Image, ImageDraw, ImageFont

AV, AP, OUT = sys.argv[1:4]
X = 530; CAP = 700; UPM = 1000
LIGNES = sys.argv[4].split('|') if len(sys.argv) > 4 else ["a æ ± + ≤ < ≥ ÷", ", ; ’ ‘ “ ” 0 O 0O v0.3", "a;b a-b a:b ; - : , ."]
REPERES = [(0, (120, 120, 120), 'base'), (X/2, (210, 110, 110), 'x/2'), (X, (120, 120, 120), 'x')]
if len(sys.argv) > 4:
    REPERES += [(0.55*X, (90, 120, 220), '0,55 x'), (CAP/2, (80, 160, 90), 'cap/2'), (CAP, (170, 170, 170), 'cap')]
petit = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
S = 150                                     # taille en px
lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)


def police(ttf, wght):
    f = ImageFont.truetype(ttf, S)
    noms = [a['name'] for a in f.get_variation_axes()]
    f.set_variation_by_axes([float(wght) if (n.decode() if isinstance(n, bytes) else n).lower().startswith('weight') else 0.0
                             for n in noms])
    return f


blocs = []
for titre, ttf in (("AVANT", AV), ("APRÈS", AP)):
    for wg in (400, 700):
        f = police(ttf, wg)
        for t in LIGNES:
            blocs.append((titre, wg, t, f))
W = int(max(2300, 450+max(f.getlength(t) for _, _, t, f in blocs))); lh = int(S*1.45); H = 60+len(blocs)*lh+2*60
im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
y = 20; dernier = None
for titre, wg, t, f in blocs:
    if titre != dernier:
        d.text((20, y), titre, font=lab, fill=(150, 60, 40) if 'AVANT' in titre else (40, 110, 60)); y += 50; dernier = titre
    base = y+int(S*1.0)
    for i_, (v, c, nom) in enumerate(REPERES):
        yy = base-v*S/UPM; d.line((0, yy, W, yy), fill=c, width=2 if nom in ('x/2', '0,55 x', 'cap/2') else 1)
        if len(sys.argv) > 4 and nom in ('x/2', '0,55 x', 'cap/2'):
            d.text((W-90-{'x/2': 0, '0,55 x': 70, 'cap/2': 140}[nom], yy-20), nom, font=petit, fill=c)
    asc = f.getmetrics()[0]
    d.text((120, base-asc), t, font=f, fill=(20, 20, 20))
    d.text((20, base-40), str(wg), font=lab, fill=(150, 150, 150))
    y += lh
im = im.crop((0, 0, W, y+10)); im.save(OUT); print('->', OUT, im.size)
