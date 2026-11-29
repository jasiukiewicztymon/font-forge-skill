"""planche_variantes_gy.py — une planche à montrer : les variantes de PLUSIEURS lettres (g et y), police par police.

    python3 planche_variantes_gy.py sortie.png                       les six polices qui ont ces variantes, lettres g et y
    python3 planche_variantes_gy.py sortie.png "g y" "yoga gypse bagage" arpent.json faste.json ...

Pour chaque police : pour chaque lettre, ses deux formes côte à côte à la graisse la plus maigre et à la plus grasse,
étiquetées par leur nom de variante (et « défaut ») ; puis une ligne de texte avec les formes par défaut et la même
ligne avec les autres formes, à la graisse par défaut (le ÿ montre où tombe le tréma : il est assemblé depuis le y).
Même principe que planche_variantes.py (une seule lettre), dont ce fichier reprend les outils : tout est dessiné
depuis les recettes (masters, approche, crénage, accents composés : build.family), sans construire de police. Les
étiquettes sont écrites avec la base « sans » de la forge, dans ses formes par défaut.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
from PIL import Image, ImageDraw
from style import charger
from planche_variantes import Fonte, ecrire, formes_de, ICI, OUTILS, SS, NOIR, GRIS, CLAIR, FILET

POLICES = ['arpent.json', 'faste.json', 'sillage-texte.json', 'sillage-titre.json', 'roseau.json', 'encre.json']
ACCENTS = {'a': 'àâä', 'e': 'éèêë', 'i': 'îï', 'o': 'ôö', 'u': 'ùûü', 'y': 'ÿ'}


def planche(sortie, lettres=('g', 'y'), texte='yoga gypse bagage', styles=POLICES):
    E = Fonte(charger(os.path.join(ICI, 'sans.json'))); we = 400          # la fonte des étiquettes
    accents = ' '.join(c for l in lettres for c in ACCENTS.get(l, ''))
    phrase = texte + ('   ' + accents if accents else '')
    blocs = []
    for st in styles:
        P = charger(st if os.path.isabs(st) else os.path.join(ICI, st))
        formes = {l: formes_de(P, l) for l in lettres}                    # {lettre: (forme par défaut, autre forme)}
        reste = {k: v for k, v in P.get('variantes', {}).items() if k not in lettres}
        P0 = dict(P); P0['variantes'] = dict(reste)
        Pv = dict(P); Pv['variantes'] = dict(reste, **{l: formes[l][1] for l in lettres})
        blocs.append((P, formes, Fonte(P0), Fonte(Pv)))
        print(f"  {P['family']} : " + ' ; '.join(f"{l} {formes[l][0]} (défaut), {formes[l][1]}" for l in lettres))

    # ------------------------------------------------------------------ mise en page (pixels finaux, puis × SS)
    marge, h_tete, h_bloc = 70, 150, 440
    x_let, cell, entre, groupe = 380, 208, 30, 64                         # par lettre : maigre (2 formes), gras (2 formes)
    s_let = 0.30                                                          # grandes lettres : 1000 unités = 300 px
    l_lettre = 4*cell+entre                                               # largeur du groupe d'une lettre
    x_txt = x_let+len(lettres)*l_lettre+(len(lettres)-1)*groupe+70
    s_txt = 0.135
    larg_max = max(F.ligne(P['default_wght'], phrase)[1] for P, _, F0, Fv in blocs for F in (F0, Fv))
    Wp = int(x_txt+larg_max*s_txt+marge)
    Hp = h_tete+h_bloc*len(blocs)+30
    img = Image.new('RGB', (Wp*SS, Hp*SS), 'white'); d = ImageDraw.Draw(img)
    px = lambda v: v*SS
    eti = lambda txt, x, y, corps, fill=GRIS: ecrire(d, E, we, txt, px(x), px(y), px(corps)/E.P['cap'], fill)   # corps = hauteur de capitale, en px

    def encre_x(F, wg, nom):
        """Bords gauche et droit de l'encre d'un glyphe (unités, approche comprise)."""
        xs = [p[0] for o in F.forme(wg, nom)[0] for p in o]
        return min(xs), max(xs)

    eti('Variantes de lettres : ' + ' et '.join(f'le {l}' for l in lettres), marge, 78, 40, NOIR)
    eti('la forme se choisit dans le style, par la clé "variantes" ; pour chaque police et chaque lettre : la forme par défaut, puis l\'autre forme',
        marge, 122, 17, GRIS)
    for i, (P, formes, F0, Fv) in enumerate(blocs):
        y0 = h_tete+i*h_bloc
        d.line([(px(marge), px(y0)), (px(Wp-marge), px(y0))], fill=FILET, width=SS)
        mod = P.get('recipes', 'glyphs')
        eti(P['family'], marge, y0+66, 30, NOIR)
        eti(f"recettes {mod}.py", marge, y0+104, 15, GRIS)
        eti(OUTILS.get(mod, ''), marge, y0+130, 15, CLAIR)
        wmin, wmax = F0.wghts[0], F0.wghts[-1]
        base_y = y0+250                                                   # ligne de base des grandes lettres
        for a, l in enumerate(lettres):
            dft, autre = formes[l]; nom_l = F0.code[ord(l)]
            xl = x_let+a*(l_lettre+groupe)
            for j, (wg, nom_g) in enumerate(((wmin, 'maigre'), (wmax, 'gras'))):
                xg = xl+j*(2*cell+entre)
                eti(f"{l}  ·  {nom_g}  {wg}", xg, y0+50, 15, GRIS)
                for k_, (F, nom, tag) in enumerate(((F0, dft, 'défaut'), (Fv, autre, ''))):
                    x = xg+k_*cell; x0, x1 = encre_x(F, wg, nom_l)
                    ecrire(d, F, wg, l, px(x)-x0*px(s_let), px(base_y), px(s_let))      # l'encre part du bord gauche de la case
                    eti(nom, x, base_y+100, 15, NOIR)
                    if tag: eti(tag, x, base_y+126, 14, CLAIR)
        noms0 = ', '.join(f"{l} {formes[l][0]}" for l in lettres); noms1 = ', '.join(f"{l} {formes[l][1]}" for l in lettres)
        for k_, (F, nom, tag) in enumerate(((F0, noms0, 'défaut'), (Fv, noms1, ''))):
            yb = y0+170+k_*160
            eti(nom + (f"  ·  {tag}" if tag else ''), x_txt, yb-98, 15, GRIS if tag else NOIR)
            ecrire(d, F, P['default_wght'], phrase, px(x_txt), px(yb), px(s_txt))
    img = img.resize((Wp, Hp), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(sortie)), exist_ok=True); img.save(sortie)
    print(f"planche -> {sortie}  ({Wp} × {Hp} px ; texte à la graisse par défaut de chaque police)")


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    planche(a[0], tuple(a[1].split()) if len(a) > 1 else ('g', 'y'), a[2] if len(a) > 2 else 'yoga gypse bagage', a[3:] or POLICES)
