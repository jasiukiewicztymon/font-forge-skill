"""planche_construites.py — une même ligne de texte dans plusieurs polices CONSTRUITES, côte à côte.

    python3 planche_construites.py sortie.png "peut-être 5-3 = 2 − 4" polices/v0.1-alpha/claude-fable-5-2/A.ttf polices/v0.1-alpha/claude-fable-5-2/B.ttf ...
    python3 planche_construites.py out_<nom>/avant-apres.png "attendre" "polices/v0.1-alpha/claude-fable-5-2/A[wght].ttf" "out_<nom>/A[wght].ttf"

Pour chaque police, dans l'ordre des arguments : la ligne à la graisse par défaut, puis à la plus grasse. Le texte passe
par la mise en forme complète (ligatures, variantes contextuelles, variantes posées après une lettre, crénage) : c'est
la planche à faire quand ce qu'on veut montrer dépend d'une substitution — un trait d'union qui descend après une
minuscule, un joint. C'est aussi la planche avant / après : la police livrée d'abord, la nouvelle ensuite ; deux
polices du même nom se distinguent par leur dossier (« claude-fable-5-2/A 400 », « out_<nom>/A 400 »).
(planche_texte.py dessine depuis les recettes, sans construire, et n'applique pas les substitutions.)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
from PIL import Image, ImageDraw, ImageFont
import epreuve as E


def planche(sortie, texte, ttfs, corps=84):
    if not E.RAQM: print("attention : sans raqm, les substitutions ne sont pas appliquées")
    try: lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    except OSError: lab = ImageFont.load_default()
    noms = [os.path.basename(t).split('[')[0].replace('.ttf', '') for t in ttfs]
    lignes = []
    for t, nom in zip(ttfs, noms):
        if noms.count(nom) > 1:                     # avant / après : même famille, l'étiquette dit le dossier
            nom = os.path.basename(os.path.dirname(os.path.abspath(t))) + '/' + nom
        ax = E.axes(t); wg = [(d, hi) for tag, lo, d, hi in ax if tag == 'wght'] or [(400, 400)]
        for w in dict.fromkeys(wg[0]): lignes.append((nom, int(w), E.police(t, corps, w, ax)))
    lh = int(corps*1.42); xt = max(250, 24+max(int(lab.getlength(f"{n} {w}")) for n, w, _ in lignes)+36)
    larg = xt+max(int(f.getlength(texte)) for _, _, f in lignes)+60
    im = Image.new('RGB', (larg, 30+lh*len(lignes)), 'white'); d = ImageDraw.Draw(im)
    for i, (nom, w, f) in enumerate(lignes):
        y = 20+i*lh
        d.text((24, y+int(corps*0.42)), f"{nom} {w}", font=lab, fill=(120, 120, 120))
        d.text((xt, y), texte, font=f, fill=(18, 18, 18))
    im.save(sortie); print('planche ->', sortie)


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 3: sys.exit(__doc__)
    planche(a[0], a[1], a[2:])
