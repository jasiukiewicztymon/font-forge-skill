"""epreuve.py — une épreuve (image) d'une police construite, pour la REGARDER avant de la livrer.

    python3 epreuve.py police.ttf sortie.png                           épreuve standard, aux graisses mini / défaut / maxi
    python3 epreuve.py police.ttf sortie.png 110 "400|Texte" "700|Texte"   lignes au choix : "graisse|texte"

L'épreuve standard montre ce qu'il faut vérifier à l'œil : un mot témoin, un pangramme, les capitales, les chiffres et
la ponctuation, les accents. Regarde-la en entier : c'est là que se voient les défauts qu'aucun contrôle ne mesure.
"""
import sys
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

STANDARD = ["Hamburgefonstiv", "Voyez ce jeu exquis : wallon, théâtre, où ?", "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            "abcdefghijklmnopqrstuvwxyz", "0123456789 € . , ; : ! ? ' \" « » ( ) - – — / + = ° ·",
            "Élève zélé, déjà fêté à Noël : çà, l'aïeul, où, garçon"]


def axes(ttf):
    f = TTFont(ttf)
    return [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in f['fvar'].axes] if 'fvar' in f else []


def police(ttf, size, wght, ax):
    f = ImageFont.truetype(ttf, size)
    if ax: f.set_variation_by_axes([float(wght) if t == 'wght' else d for t, lo, d, hi in ax])
    return f


def rendre(ttf, out, rows, size, width=2400):
    ax = axes(ttf); lab = ImageFont.load_default()
    try: lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    except OSError: pass
    lh = int(size*1.42); img = Image.new('RGB', (width, lh*len(rows)+40), 'white'); d = ImageDraw.Draw(img)
    for i, (wg, txt) in enumerate(rows):
        d.text((16, 20+i*lh+size*0.55), str(int(float(wg))), font=lab, fill=(150, 150, 150))
        d.text((90, 16+i*lh), txt, font=police(ttf, size, wg, ax), fill=(18, 18, 18))
    img.save(out); print('épreuve ->', out)


def standard(ttf, out):
    ax = axes(ttf); w = next(((lo, d, hi) for t, lo, d, hi in ax if t == 'wght'), (400, 400, 400))
    rows = [(g, t) for t in STANDARD[:2] for g in dict.fromkeys(w)]
    rows += [(w[1], t) for t in STANDARD[2:]] + [(w[2], STANDARD[5])]
    rendre(ttf, out, rows, 84)


if __name__ == '__main__':
    a = sys.argv
    if len(a) < 3: sys.exit(__doc__)
    if len(a) == 3: standard(a[1], a[2])
    else: rendre(a[1], a[2], [x.split('|', 1) for x in a[4:]], int(a[3]))
