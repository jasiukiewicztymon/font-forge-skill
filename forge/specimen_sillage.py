"""specimen_sillage.py — spécimen de la famille Sillage (un titre, un paragraphe, les deux alphabets).

    python3 specimen_sillage.py sortie.png
"""
import sys, textwrap
from PIL import Image, ImageDraw, ImageFont
T = 'out_sillage/Sillage Texte[wght].ttf'
D = 'out_sillage/Sillage Titre[slnt,wght].ttf'


def font(path, size, wght=400, slnt=0):
    f = ImageFont.truetype(path, size); vals = []
    for x in f.get_variation_axes():
        nm = x['name']; nm = nm.decode() if isinstance(nm, bytes) else nm
        vals.append(wght if nm.lower().startswith('w') else slnt)
    f.set_variation_by_axes(vals); return f


W = 2400; BG = (246, 246, 243); INK = (19, 19, 22); MUTE = (107, 107, 116); ACC = (210, 51, 31); LINE = (216, 216, 222)
img = Image.new('RGB', (W, 3000), BG); d = ImageDraw.Draw(img)
x0 = 110; y = 100
lab = lambda s, yy: d.text((x0, yy), ' '.join(s.upper()), font=font(T, 24, 600), fill=MUTE)
lab('Sillage Titre · 800, pente 12°', y); y += 60
for ln, col in (('Dernier tour,', INK), ('tout se joue', INK), ('au freinage', ACC)):
    d.text((x0-6, y), ln, font=font(D, 210, 800, -12), fill=col); y += 215
y += 75
d.text((x0, y), 'GRAND PRIX — 58 TOURS — 306,1 KM', font=font(D, 84, 600, 0), fill=INK); y += 125
d.text((x0, y), '1:10.166   +0,348 s   32 °C   P1', font=font(D, 84, 400, -12), fill=INK); y += 170
d.line((x0, y, W-x0, y), fill=LINE, width=2); y += 50
lab('Sillage Texte · 400 et 700', y); y += 60
para = ("À l’extinction des feux, le peloton plonge vers le premier virage. Le pilote de tête garde l’intérieur, retarde son "
        "freinage de quelques mètres et ressort devant. Derrière lui, l’écart se compte en dixièmes : 0,348 s au premier passage, "
        "1,2 s après cinq tours. Les ingénieurs surveillent la température des pneus, la consommation et la fenêtre d’arrêt au "
        "stand ; rien n’est laissé au hasard. « On reste dehors », annonce la radio. Qui craquera le premier ?")
for ln in textwrap.wrap(para, 96):
    d.text((x0, y), ln, font=font(T, 46, 400), fill=INK); y += 68
y += 26
for ln in textwrap.wrap("Vingt monoplaces, cinquante-huit tours, trois dixièmes d’écart : le classement se décide dans le dernier virage.", 92):
    d.text((x0, y), ln, font=font(T, 46, 700), fill=INK); y += 68
y += 50
d.line((x0, y, W-x0, y), fill=LINE, width=2); y += 50
lab('Titre', y); y += 50
for s in ('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz 0123456789'):
    d.text((x0, y), s, font=font(D, 76, 700, -12), fill=INK); y += 104
y += 20
lab('Texte', y); y += 50
for s in ('ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz', '0123456789 € ?!.,;: «» () – — ° éàçùôïœ ÉÀÇ'):
    d.text((x0, y), s, font=font(T, 64, 400), fill=INK); y += 92
img.crop((0, 0, W, y+60)).save(sys.argv[1] if len(sys.argv) > 1 else 'specimen.png')
