"""planches.py — les images des cinq critères de réussite, des mots-tests et des signes, sur la police CONSTRUITE.

    python3 planches.py <police.ttf> <dossier de sortie>

Rendu PIL + raqm (mise en forme complète : crénage, calt, pnum), axes wght et slnt posés comme le ferait un navigateur.
Une ligne est une suite de morceaux (texte, graisse, pente, taille, features) : c'est ce qui permet une citation
penchée au milieu d'un paragraphe droit.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

TTF, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
INK, GRIS, PAPIER = (22, 22, 22), (150, 150, 150), (255, 255, 255)
_cache = {}


def axes_ordre():
    f = ImageFont.truetype(TTF, 20)
    return [a['name'] for a in f.get_variation_axes()]


ORDRE = axes_ordre()


def FF(size, wght=400, slnt=0):
    k = (size, wght, slnt)
    if k not in _cache:
        f = ImageFont.truetype(TTF, size)
        vals = []
        for n in ORDRE:
            n = n.decode() if isinstance(n, bytes) else n
            vals.append(float(wght) if n.lower().startswith('weight') else float(slnt))
        f.set_variation_by_axes(vals)
        _cache[k] = f
    return _cache[k]


def run(d, x, y, txt, size, wght=400, slnt=0, feats=None, fill=INK):
    """Dessine un morceau sur la ligne de base y ; renvoie le x suivant."""
    f = FF(size, wght, slnt)
    asc = f.getmetrics()[0]
    d.text((x, y-asc), txt, font=f, fill=fill, features=feats)
    return x+f.getlength(txt, features=feats)


def label(d, x, y, txt, size=15):
    try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', size)
    except OSError: f = ImageFont.load_default()
    d.text((x, y), txt, font=f, fill=GRIS)


def zoom(img, box, k):
    return img.crop(box).resize(((box[2]-box[0])*k, (box[3]-box[1])*k), Image.NEAREST)


def sauver(img, nom):
    p = os.path.join(OUT, nom); img.save(p); print('->', p)


# ---------------------------------------------------------------- 1. le logo « forge » en Bold, 24 px à 400 px
def critere1():
    W, H = 2200, 900
    img = Image.new('RGB', (W, H), PAPIER); d = ImageDraw.Draw(img)
    label(d, 30, 20, "1. « forge » en Bold 700, sans retouche — 400 px")
    run(d, 30, 420, 'forge', 400, 700)
    x = 30; y = 560
    label(d, 30, y, "même dessin à 96, 48, 32 et 24 px (taille réelle)")
    for s in (96, 48, 32, 24):
        x = run(d, x, y+150, 'forge', s, 700)+60
    # les 24 px agrandis 8 fois, pixel par pixel : ce que l'écran affiche vraiment
    small = Image.new('RGB', (90, 40), PAPIER); ds = ImageDraw.Draw(small); run(ds, 4, 28, 'forge', 24, 700)
    z = small.resize((90*8, 40*8), Image.NEAREST)
    img.paste(z, (1150, 520))
    label(d, 1150, 500, "les 24 px agrandis ×8 (pixels réels)")
    sauver(img, 'critere-1-logo.png')


# ---------------------------------------------------------------- 2. la phrase des noms de fichiers à 16 px
def critere2():
    W, H = 1600, 580
    img = Image.new('RGB', (W, H), PAPIER); d = ImageDraw.Draw(img)
    label(d, 20, 12, "2. 16 px, Regular 400 — taille réelle")
    x = run(d, 20, 70, 'Lance ', 16); x = run(d, x, 70, 'python3 faire.py ville1.json', 16, 500)
    x = run(d, x, 70, ' dans ', 16); run(d, x, 70, 'forge/polices/v0.3-alpha/', 16, 500)
    run(d, 20, 100, 'Lance python3 faire.py ville1.json dans forge/polices/v0.3-alpha/', 16)
    run(d, 20, 130, 'Il1 0O rn m _ - · l I 1 | 0 O · rn m · a_b a-b · ville1.json · v0.3-alpha', 16)
    run(d, 20, 160, 'a;b a:b a,b a.b · ; : , . · « oui ; non : peut-être » · 0O v0.3 0,234 em', 16)
    label(d, 20, 180, "les mêmes lignes agrandies ×3, pixel par pixel")
    z = zoom(img, (16, 52, 520, 168), 3)
    img.paste(z, (20, 205))
    sauver(img, 'critere-2-16px.png')


# ---------------------------------------------------------------- 3. un paragraphe en 18 px
TEXTE = ("Le projet publie ses outils, ses règles de dessin et le journal complet de chaque police : les questions "
         "posées, les réponses citées, les esquisses, les erreurs et leurs corrections. Une lettre y est une liste de "
         "traits ; un trait est un squelette épaissi par un outil, et la graisse n'est que la largeur de cet outil. "
         "On montre comment c'est fait, y compris ce qui a raté : 42 règles, 7 polices, 0 alerte.")


def couper(txt, size, wght, larg, slnt=0, feats=None):
    mots = txt.split(' '); lignes = []; cur = ''
    for m in mots:
        t = (cur+' '+m).strip()
        if FF(size, wght, slnt).getlength(t, features=feats) > larg and cur: lignes.append(cur); cur = m
        else: cur = t
    lignes.append(cur); return lignes


def critere3():
    W, H = 1500, 760
    img = Image.new('RGB', (W, H), PAPIER); d = ImageDraw.Draw(img)
    y = 20
    for size, wght, titre in ((18, 400, "3. paragraphe 18 px, Regular 400, chiffres proportionnels (pnum)"),
                              (16, 400, "16 px, Regular 400"), (13, 400, "13 px (légende), Regular 400"),
                              (18, 700, "18 px, Bold 700")):
        label(d, 20, y, titre); y += 26
        for l in couper(TEXTE, size, wght, 680, feats=['pnum']):
            y += int(size*1.55); run(d, 20, y, l, size, wght, feats=['pnum'])
        y += 26
    # à droite, le même paragraphe en 18 px, agrandi ×2
    sub = Image.new('RGB', (720, 200), PAPIER); ds = ImageDraw.Draw(sub); yy = 10
    for l in couper(TEXTE, 18, 400, 690, feats=['pnum']):
        yy += 28; run(ds, 10, yy, l, 18, 400, feats=['pnum'])
    img.paste(sub.resize((720, 200)), (760, 46)); label(d, 760, 20, "18 px (même rendu, à droite pour comparaison)")
    sauver(img, 'critere-3-paragraphe.png')


# ---------------------------------------------------------------- 4. valeurs chiffrées, chiffres en colonne
def critere4():
    W, H = 1500, 700
    img = Image.new('RGB', (W, H), PAPIER); d = ImageDraw.Draw(img)
    label(d, 20, 12, "4. « wght 300–700 · 7/7 tests · 0 alerte » — 64 px Medium 500, puis 14 px (étiquette) et 18 px")
    run(d, 20, 110, 'wght 300–700 · 7/7 tests · 0 alerte', 64, 500)
    run(d, 20, 160, 'wght 300–700 · 7/7 tests · 0 alerte', 14, 500)
    run(d, 20, 190, 'wght 300–700 · 7/7 tests · 0 alerte', 18, 400)
    label(d, 20, 220, "chiffres tabulaires par défaut : une colonne de résultats s'aligne (32 px, Regular)")
    rows = [('Arpent', '7/7', '0', '1 024', '0,234 em'), ('Encre', '12/12', '3', '988', '0,180 em'),
            ('Roseau', '7/7', '11', '17', '1,005 em'), ('Calque', '10/10', '0', '2 711', '0,111 em')]
    cols = [20, 260, 470, 640, 900]; y = 290
    for i, r in enumerate(rows):
        for j, c in enumerate(r):
            f = FF(32, 400)
            if j == 0: run(d, cols[0], y, c, 32)
            else:
                xr = cols[j]+170
                run(d, xr-f.getlength(c), y, c, 32)        # aligné à droite : les chiffres tombent en colonne
        y += 50
    for j in range(1, 5): d.line((cols[j]+170, 250, cols[j]+170, y-20), fill=(230, 200, 200))
    label(d, 20, y, "le liseré rouge : l'alignement à droite ; chaque chiffre a la même chasse (tabular_figures)")
    y += 50
    run(d, 20, y+30, '0123456789', 40); run(d, 20, y+80, '1111111111', 40); run(d, 20, y+130, '0000000000', 40)
    label(d, 330, y+40, "trois rangées de dix chiffres : même longueur")
    sauver(img, 'critere-4-chiffres.png')


# ---------------------------------------------------------------- 5. l'oblique pour une citation
def critere5():
    W, H = 1500, 560
    img = Image.new('RGB', (W, H), PAPIER); d = ImageDraw.Draw(img)
    label(d, 20, 12, "5. une citation en oblique (slnt −10), au milieu d'un paragraphe droit — 18 px puis 32 px")
    for (size, y0) in ((18, 60), (32, 230)):
        morceaux = [("Au deuxième tour, la personne a répondu ", 0), ("« je pars là-dessus ? »", -10),
                    (", puis a demandé que le 5 garde sa courbe : ", 0), ("« soit tu l'utilises partout, soit nulle part ».", -10),
                    (" La règle 42 est née de ce retour.", 0)]
        x = 20; y = y0; lh = int(size*1.6)
        for txt, sl in morceaux:
            if txt.startswith(' '): x += FF(size, 400, sl).getlength(' ')      # l'espace qui ouvre le morceau (après « »)
            mots_ = txt.split(' ')
            for i_, mot in enumerate(mots_):
                if not mot: continue
                t = mot+(' ' if i_ < len(mots_)-1 else '')
                if x+FF(size, 400, sl).getlength(t) > W-40: x = 20; y += lh
                x = run(d, x, y, t, size, 400, sl)
    label(d, 20, 420, "la même ligne : droite, puis penchée (Regular 400, 40 px)")
    run(d, 20, 480, "« je pars là-dessus ? » Ce que le processus a appris", 40)
    run(d, 20, 540, "« je pars là-dessus ? » Ce que le processus a appris", 40, 400, -10)
    sauver(img, 'critere-5-oblique.png')


# ---------------------------------------------------------------- mots-tests et signes
MOTS = ['forge', 'font-forge-skill', 'Ce que le processus a appris', 'faire.py', 'coherence.py', 'v0.3-alpha',
        'wght 300–700', '42 règles', 'Il1 0O rn m', 'LIVRABLE', '✓ 7/7', '« je pars là-dessus ? »', '0,234 em',
        'Œuvre · Île']


def mots():
    W, H = 2900, 1500
    img = Image.new('RGB', (W, H), PAPIER); d = ImageDraw.Draw(img)
    label(d, 20, 10, "mots-tests du cahier des charges : Light 300 · Regular 400 · Bold 700 (48 px) — à droite : Regular 400, oblique −10°")
    y = 70
    for m in MOTS:
        x = 20
        for wg in (300, 400, 700): x = run(d, x, y, m, 48, wg)+50
        run(d, max(x, 1750), y, m, 48, 400, -10)
        y += 98
    sauver(img, 'mots-tests.png')
    img = Image.new('RGB', (2300, 520), PAPIER); d = ImageDraw.Draw(img)
    label(d, 20, 10, "les mots-tests en petit : 13, 16 et 18 px, Regular 400")
    y = 40
    for s in (13, 16, 18):
        run(d, 20, y+s, '  ·  '.join(MOTS), s); y += 50
    for s in (13, 16, 18):
        run(d, 20, y+s, '  ·  '.join(MOTS), s, 700); y += 50
    sauver(img, 'mots-tests-petit.png')


SIGNES = ["! \" # $ % & ' ( ) * + , - . / : ; < = > ? @ [ \\ ] ^ _ ` { | } ~",
          "− × ÷ ± ≈ ≠ ≤ ≥ ° · – — « » ’ ‘ “ ” …",
          "← → ↑ ↓ ✓ ✗   a_b  a-b  ✓ 7/7  ✗ 0/7",
          "é è ê ë à â ç î ï ô û ù ü ÿ œ æ  É È Ê Ë À Â Ç Î Ï Ô Û Ù Ü Ÿ Œ Æ"]


def signes():
    W, H = 2400, 1300
    img = Image.new('RGB', (W, H), PAPIER); d = ImageDraw.Draw(img)
    label(d, 20, 10, "signes, ponctuation, flèches, coches, accents — Regular 400 et Bold 700, 56 px")
    y = 90
    for t in SIGNES:
        for wg in (400, 700):
            run(d, 20, y, t, 56, wg); y += 95
        y += 30
    label(d, 20, y, "un point est l'empreinte de la pointe : . , ; : · … ’ et le + ont la même fin de trait")
    run(d, 20, y+150, "H.n,o;p:H·n’o+p−H×n÷o=p", 110, 700)
    sauver(img, 'signes.png')


if __name__ == '__main__':
    critere1(); critere2(); critere3(); critere4(); critere5(); mots(); signes()
