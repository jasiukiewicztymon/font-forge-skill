"""nuancier.py — montrer des DIRECTIONS à quelqu'un qui ne sait pas encore ce qu'il veut (skill generate-font).

    python3 nuancier.py                                       les directions, avec la police qui montre chacune
    python3 nuancier.py out.png "Les mots du projet" pochoir didone pinceau-japonais

Chaque direction est montrée par une police déjà construite avec la forge (polices/alpha-test/ et polices/v0.1-alpha/),
composée avec les mots du projet, à sa graisse par défaut. Ce sont des repères pour choisir une direction, pas la police
à livrer : la police qu'on dessinera ensuite doit s'en écarter (contrôle d'identité de faire.py).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
from PIL import Image, ImageDraw, ImageFont
import epreuve as E

HERE = os.path.dirname(os.path.abspath(__file__))
A, O = 'polices/alpha-test', 'polices/v0.1-alpha/claude-opus-5-5'
# clé : (ce qu'on voit, base de la forge, fichier qui la montre[, pente montrée en degrés])
DIRECTIONS = {
    'geometrique':      ("ronds parfaits, trait constant, sobre", 'sans', f'{A}/Arpent[slnt,wght].ttf'),
    'ronde':            ("bouts et coins arrondis, doux, très lisible", 'sans', f'{O}/Semence[wght].ttf'),
    'egyptienne':       ("empattements plats et épais, robuste, rétro", 'sans', f'{O}/Enclume[wght].ttf'),
    'technique':        ("ronds carrés, bras à plat, coupes en biais", 'course', f'{A}/Sillage Texte[wght].ttf'),
    'chanfrein':        ("aucune courbe, pans coupés à 45°, circuit", 'course', f'{O}/Cuivre[wght].ttf'),
    'titrage-penche':   ("large, carré, dynamique, avec une pente", 'course-titre', f'{A}/Sillage Titre[slnt,wght].ttf', -12),
    'pochoir':          ("lettres peintes au pochoir, ponts dans les formes", 'course-titre', f'{O}/Crampon[slnt,wght].ttf'),
    'didone':           ("contraste fort, empattements filiformes, luxe", 'serif', f'{A}/Faste[wght].ttf'),
    'garalde':          ("contraste doux, empattements raccordés, gravure ancienne", 'serif', f'{O}/Hanovre[wght].ttf'),
    'pinceau':          ("fûts pleins, barres légères, geste chaleureux", 'pinceau', f'{A}/Encre[wght].ttf'),
    'pinceau-japonais': ("appuis et crochets du pinceau japonais", 'pinceau', f'{O}/Estampe[wght].ttf'),
    'calame':           ("bec plat à angle fixe, pleins et déliés calligraphiques", 'calame', f'{A}/Roseau[wght].ttf'),
    'anguleux':         ("courbes brisées en pointe, fins taillées, rock", 'calame', f'{O}/Fulgure[wght].ttf'),
}


def liste():
    print("Directions (python3 nuancier.py out.png \"mots du projet\" <direction> <direction> ...) :\n")
    for k, (quoi, base, f, *_) in DIRECTIONS.items():
        ok = '' if os.path.exists(os.path.join(HERE, f)) else '   (fichier absent)'
        print(f"  {k:17s} {quoi}\n  {'':17s} base {base} · {os.path.basename(f).split('[')[0]}{ok}")
    print("\nMontre 3 ou 4 directions au plus, choisies pour être DIFFÉRENTES, et demande laquelle est la plus proche,"
          "\npuis ce qu'il faudrait changer (« plus de…, moins de… »).")


def planche(sortie, texte, cles, corps=78):
    inconnues = [k for k in cles if k not in DIRECTIONS]
    if inconnues: sys.exit(f"direction inconnue : {', '.join(inconnues)} (python3 nuancier.py pour la liste)")
    try:
        lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
        sous = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
    except OSError:
        lab = sous = ImageFont.load_default()
    lignes = []
    for i, k in enumerate(cles):
        quoi, base, f, *pente = DIRECTIONS[k]; t = os.path.join(HERE, f)
        if not os.path.exists(t): sys.exit(f"{f} manque : cette direction ne peut pas être montrée ici")
        ax = E.axes(t); w = [d for tag, lo, d, hi in ax if tag == 'wght'] or [400]
        lignes.append((f"{chr(65+i)} · {k}", f"base {base} · {quoi}", E.police(t, corps, w[0], ax, pente[0] if pente else None)))
    lh = int(corps*1.25)+44
    larg = max(1200, 60+max(int(f.getlength(texte)) for _, _, f in lignes))
    im = Image.new('RGB', (larg, 20+lh*len(lignes)), 'white'); d = ImageDraw.Draw(im)
    for i, (titre, ss, f) in enumerate(lignes):
        y = 16+i*lh
        d.text((30, y), titre, font=lab, fill=(40, 40, 40)); d.text((30+lab.getlength(titre)+16, y+4), ss, font=sous, fill=(130, 130, 130))
        d.text((30, y+34), texte, font=f, fill=(18, 18, 18))
        if i: d.line((30, y-10, larg-30, y-10), fill=(225, 225, 225), width=1)
    os.makedirs(os.path.dirname(os.path.abspath(sortie)), exist_ok=True)
    im.save(sortie); print('nuancier ->', sortie)


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 3: liste()
    else: planche(a[0], a[1], a[2:])
