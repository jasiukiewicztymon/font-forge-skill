"""proof.py — épreuves : python3 proof.py police.ttf sortie.png "texte" [taille] [graisses] [pentes]"""
import sys
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont


def sheet(font, out, lines, size=120, weights=(100, 400, 700), slants=(0,), width=2400, label=True):
    axes = [a.axisTag for a in TTFont(font)['fvar'].axes]
    rows = [(w, s) for s in slants for w in weights]
    lh = int(size*1.32)
    img = Image.new('L', (width, lh*len(rows)*len(lines)+30), 255); d = ImageDraw.Draw(img)
    y = 10
    small = ImageFont.truetype(font, 22)
    for w, s in rows:
        ft = ImageFont.truetype(font, size)
        ft.set_variation_by_axes([{'wght': w, 'slnt': s}[a] for a in axes])
        for ln in lines:
            d.text((70 if label else 10, y), ln, font=ft, fill=0)
            if label: d.text((4, y+size*0.45), f"{w}\n{s}", font=small, fill=110)
            y += lh
    img.save(out)


if __name__ == '__main__':
    a = sys.argv
    sheet(a[1], a[2], a[3].split('|'), int(a[4]) if len(a) > 4 else 120,
          tuple(int(x) for x in a[5].split(',')) if len(a) > 5 else (100, 400, 700),
          tuple(float(x) for x in a[6].split(',')) if len(a) > 6 else (0,))
