"""planche_texte.py — une planche à montrer : UN texte, écrit par plusieurs styles, à la graisse la plus maigre et à la plus
grasse de chacun. Rien n'est construit : tout est dessiné depuis les recettes (masters, approche, crénage, accents).

    python3 planche_texte.py sortie.png "Il1 O0 7 & @ % # × + = −" sans.json faste.json encre.json
    python3 planche_texte.py sortie.png "Illico 1070 & 7 %" essai-sans-texte.json sans.json     # variantes contre défaut

Sert à comparer d'un coup d'œil des signes, des chiffres ou des variantes entre polices : est-ce que les signes ont le
trait des lettres, est-ce que l, I et 1 se distinguent, est-ce qu'une variante tient en gras. Les substitutions
(ligatures, variantes contextuelles) ne sont pas appliquées : pour elles, construis la police et utilise epreuve.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
from PIL import Image, ImageDraw
from style import charger
from planche_variantes import Fonte, ecrire, ICI, SS, NOIR, GRIS, FILET


def planche(sortie, texte, styles):
    E = Fonte(charger(os.path.join(ICI, 'sans.json')))                   # la fonte des étiquettes
    blocs = []
    for st in styles:
        P = charger(st if os.path.isabs(st) else os.path.join(ICI, st)); F = Fonte(P)
        wg = sorted(int(k) for k in P['weights'])
        blocs.append((P, F, (wg[0], wg[-1])))
    marge, h_tete, h_ligne, s_txt = 60, 40, 150, 0.125
    larg_eti = lambda txt, corps: E.ligne(400, txt)[1]*corps/E.P['cap']       # largeur d'une étiquette, en pixels
    x_txt = int(max(250, marge+60+max(max(larg_eti(P['family'], 22),
                                          larg_eti(' '.join(f'{k} {n}' for k, n in P.get('variantes', {}).items()) or ' ', 11)) for P, F, ws in blocs)))
    larg = max(F.ligne(w_, texte)[1] for P, F, ws in blocs for w_ in ws)
    Wp = int(x_txt+larg*s_txt+marge); Hp = h_tete+len(blocs)*(2*h_ligne+40)+20
    img = Image.new('RGB', (Wp*SS, Hp*SS), 'white'); d = ImageDraw.Draw(img)
    eti = lambda txt, x, y, corps, fill=GRIS: ecrire(d, E, 400, txt, x*SS, y*SS, corps*SS/E.P['cap'], fill)
    for i, (P, F, ws) in enumerate(blocs):
        y0 = h_tete+i*(2*h_ligne+40)
        d.line([(marge*SS, y0*SS), ((Wp-marge)*SS, y0*SS)], fill=FILET, width=SS)
        eti(P['family'], marge, y0+48, 22, NOIR)
        v = P.get('variantes')
        if v: eti(' '.join(f'{k} {n}' for k, n in v.items()), marge, y0+76, 11)
        for j, w_ in enumerate(ws):
            yb = y0+(j+1)*h_ligne-22
            eti(str(w_), x_txt-46, yb, 12)
            ecrire(d, F, w_, texte, x_txt*SS, yb*SS, s_txt*SS, NOIR)
    img = img.resize((Wp, Hp), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(sortie)) or '.', exist_ok=True); img.save(sortie)
    print(f"planche -> {sortie}  ({Wp} × {Hp} px ; {len(blocs)} style(s), graisse la plus maigre puis la plus grasse)")


if __name__ == '__main__':
    if len(sys.argv) < 4: sys.exit(__doc__)
    planche(sys.argv[1], sys.argv[2], sys.argv[3:])
