"""planche_variantes.py — une planche à montrer : les variantes d'une lettre, police par police.

    python3 planche_variantes.py sortie.png                       les six polices de la forge, la lettre a
    python3 planche_variantes.py sortie.png a "hamac à la plage" arpent.json faste.json ...

Pour chaque police : les deux formes de la lettre côte à côte, à la graisse la plus maigre et à la plus grasse,
étiquetées par leur nom de variante (et « défaut ») ; puis une ligne de texte dans chaque forme, à la graisse par
défaut, avec les lettres accentuées (elles sont assemblées depuis la lettre : on voit où tombent les accents).
Tout est dessiné depuis les recettes (masters, approche, crénage, accents composés : build.family), sans construire de
police. Les étiquettes sont écrites avec la base « sans » de la forge.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
from PIL import Image, ImageDraw
import build as B, check as K
from style import charger
import variantes as V

ICI = os.path.dirname(os.path.abspath(__file__))
POLICES = ['arpent.json', 'faste.json', 'sillage-texte.json', 'sillage-titre.json', 'encre.json', 'roseau.json']
OUTILS = {'glyphs': 'plume ronde, trait constant', 'serif': 'pleins, déliés, empattements', 'course': 'ronds carrés, coupes en biais',
          'encre': 'pinceau', 'roseau': 'calame (bec plat à angle fixe)'}
SS = 3                                   # suréchantillonnage
NOIR, GRIS, CLAIR, FILET = (20, 20, 20), (95, 95, 95), (150, 150, 150), (225, 228, 232)


class Fonte:
    """Les glyphes finis d'un style à ses graisses (masters droits), pour écrire du texte : contours, chasses, crénage."""

    def __init__(self, P):
        self.P = P
        ms, fins, kerns, topo, bad, raw = B.family(P)
        self.wghts = sorted(m['wght'] for m in ms if m['slant'] == 0)
        self.fin = {m['wght']: fins[m['name']] for m in ms if m['slant'] == 0}
        self.kern = kerns
        self.code = {u: n for n, d in self.fin[self.wghts[0]].items() for u in d['uni']}
        self._formes = {}

    def forme(self, wght, nom):
        """(morceaux, trous) d'un glyphe : la vraie forme, traits superposés fusionnés."""
        k = (wght, nom)
        if k not in self._formes: self._formes[k] = K.union(self.fin[wght][nom]['cs'], 16)
        return self._formes[k]

    def ligne(self, wght, texte):
        """[(nom, x)] et largeur totale d'un texte (approche et crénage compris), en unités."""
        out = []; x = 0.0; prec = None
        for ch in texte:
            n = self.code.get(ord(ch))
            if n is None: raise SystemExit(f"planche : la police {self.P['family']} n'a pas le caractère « {ch} »")
            if prec is not None: x += self.kern[wght].get((prec, n), 0)
            out.append((n, x)); x += self.fin[wght][n]['width']; prec = n
        return out, x


def ecrire(d, F, wght, texte, x, y, s, fill=NOIR):
    """Écrit `texte` à partir de (x, y = ligne de base), à l'échelle s (pixels suréchantillonnés par unité). Rend la largeur."""
    items, larg = F.ligne(wght, texte)
    for n, gx in items:
        outs, holes = F.forme(wght, n)
        # du plus grand au plus petit : un morceau posé DANS une contre-forme (le point d'un zéro pointé) reste visible
        aire = lambda q: abs(sum(q[i][0]*q[(i+1) % len(q)][1]-q[(i+1) % len(q)][0]*q[i][1] for i in range(len(q))))
        for q, noir in sorted([(o, True) for o in outs]+[(h, False) for h in holes], key=lambda t: -aire(t[0])):
            d.polygon([(x+(gx+p[0])*s, y-p[1]*s) for p in q], fill=fill if noir else 'white')
    return larg*s


def formes_de(P, lettre):
    """(nom de la forme par défaut, nom de l'autre forme) pour une lettre, d'après les recettes du style."""
    VAR = getattr(B.recipes(P), 'VARIANTES', {})
    if lettre not in VAR or len(VAR[lettre]) < 2:
        raise SystemExit(f"planche : les recettes {P.get('recipes', 'glyphs')}.py n'ont pas de variante pour « {lettre} »")
    noms = list(VAR[lettre])
    return noms[0], noms[1]


def planche(sortie, lettre='a', texte='hamac à la plage', styles=POLICES):
    E = Fonte(charger(os.path.join(ICI, 'sans.json')))            # la fonte des étiquettes
    we = 400
    accents = ' '.join(c for c in {'a': 'àâä', 'e': 'éèêë', 'i': 'îï', 'o': 'ôö', 'u': 'ùûü', 'y': 'ÿ'}.get(lettre, ''))
    phrase = texte + ('   ' + accents if accents else '')
    blocs = []
    for st in styles:
        P = charger(st if os.path.isabs(st) else os.path.join(ICI, st))
        dft, autre = formes_de(P, lettre)
        Pv = dict(P); Pv['variantes'] = dict(P.get('variantes', {})); Pv['variantes'][lettre] = autre
        P0 = dict(P); P0['variantes'] = {k: v for k, v in P.get('variantes', {}).items() if k != lettre}
        blocs.append((P, dft, autre, Fonte(P0), Fonte(Pv)))
        print(f"  {P['family']} : {dft} (défaut), {autre}")

    # ------------------------------------------------------------------ mise en page (pixels finaux, puis × SS)
    Wp, marge = 2900, 70
    h_tete, h_bloc = 150, 410
    x_let, cell, entre, x_txt = 390, 250, 36, 1500                 # quatre cases de `cell` px : maigre (2 formes), gras (2 formes)
    s_let = 0.34                                                   # grandes lettres : 1000 unités = 340 px
    larg_max = max(F.ligne(P['default_wght'], phrase)[1] for P, _, _, F0, Fv in blocs for F in (F0, Fv))
    s_txt = min(0.135, (Wp-marge-x_txt)/larg_max)                  # la même échelle de texte pour toutes les polices
    Hp = h_tete+h_bloc*len(blocs)+30
    img = Image.new('RGB', (Wp*SS, Hp*SS), 'white'); d = ImageDraw.Draw(img)
    px = lambda v: v*SS
    eti = lambda txt, x, y, corps, fill=GRIS: ecrire(d, E, we, txt, px(x), px(y), px(corps)/E.P['cap'], fill)   # corps = hauteur de capitale, en px

    def encre_x(F, wg, nom):
        """Bords gauche et droit de l'encre d'un glyphe (unités, approche comprise)."""
        xs = [p[0] for o in F.forme(wg, nom)[0] for p in o]
        return min(xs), max(xs)

    eti(f"Variantes de lettres : le {lettre}", marge, 78, 40, NOIR)
    eti('la forme se choisit dans le style, par la clé "variantes" ; pour chaque police : la forme par défaut, puis l\'autre forme',
        marge, 122, 17, GRIS)
    for i, (P, dft, autre, F0, Fv) in enumerate(blocs):
        y0 = h_tete+i*h_bloc
        d.line([(px(marge), px(y0)), (px(Wp-marge), px(y0))], fill=FILET, width=SS)
        mod = P.get('recipes', 'glyphs')
        eti(P['family'], marge, y0+66, 30, NOIR)
        eti(f"recettes {mod}.py", marge, y0+104, 15, GRIS)
        eti(OUTILS.get(mod, ''), marge, y0+130, 15, CLAIR)
        wmin, wmax = F0.wghts[0], F0.wghts[-1]
        base_y = y0+268                                            # ligne de base des grandes lettres
        nom_l = F0.code[ord(lettre)]
        for j, (wg, nom_g) in enumerate(((wmin, 'maigre'), (wmax, 'gras'))):
            xg = x_let+j*(2*cell+entre)
            eti(f"{nom_g}  {wg}", xg, y0+50, 15, GRIS)
            for k_, (F, nom, tag) in enumerate(((F0, dft, 'défaut'), (Fv, autre, ''))):
                x = xg+k_*cell; x0, x1 = encre_x(F, wg, nom_l)
                ecrire(d, F, wg, lettre, px(x)-x0*px(s_let), px(base_y), px(s_let))      # l'encre part du bord gauche de la case
                eti(nom, x, base_y+64, 15, NOIR)
                if tag: eti(tag, x, base_y+90, 14, CLAIR)
        for k_, (F, nom, tag) in enumerate(((F0, dft, 'défaut'), (Fv, autre, ''))):
            yb = y0+160+k_*150
            eti(nom + (f"  ·  {tag}" if tag else ''), x_txt, yb-98, 15, GRIS if tag else NOIR)
            ecrire(d, F, P['default_wght'], phrase, px(x_txt), px(yb), px(s_txt))
    img = img.resize((Wp, Hp), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(sortie)), exist_ok=True); img.save(sortie)
    print(f"planche -> {sortie}  ({Wp} × {Hp} px ; texte à la graisse par défaut de chaque police)")


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    planche(a[0], a[1] if len(a) > 1 else 'a', a[2] if len(a) > 2 else 'hamac à la plage', a[3:] or POLICES)
