"""epreuve.py — des épreuves (images) d'une police construite, pour la REGARDER avant de la livrer.

    python3 epreuve.py police.ttf sortie.png                              épreuve standard (grand corps)
    python3 epreuve.py police.ttf sortie.png --petit                      épreuve de texte en petit corps, à l'échelle 1
    python3 epreuve.py police.ttf sortie.png 110 "400|Texte" "700|Texte"  lignes au choix : "graisse|texte"
    python3 epreuve.py police.ttf sortie.png 110 "700,-12|Texte penché"   avec une pente : "graisse,pente|texte"
    python3 epreuve.py police.ttf sortie.png 110 "400|attendre" "400|attendre|-liga,-calt"
                                                                          une feature coupée : "graisse|texte|-liga,-calt"

L'épreuve standard montre ce qu'il faut vérifier à l'œil : un mot témoin et un pangramme aux graisses mini / défaut /
maxi, les capitales, les chiffres et la ponctuation, les accents ; si la police a un axe de pente, les mêmes lignes
penchées (l'axe est droit par défaut : sans ces lignes, la pente ne se verrait nulle part) ; si la police a des
ligatures ou des variantes contextuelles (guide 10), les suites de lettres qui les déclenchent, avec puis sans : on y
vérifie que chaque joint est dessiné et qu'aucune paire n'a été oubliée. L'épreuve en petit corps
montre un paragraphe à 14, 18 et 24 px : c'est là qu'on voit si une police de texte tient (lettres qui se bouchent,
qui se confondent, approche trop serrée). Regarde-les en entier : les défauts qu'aucun contrôle ne mesure sont là.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import sys
from PIL import Image, ImageDraw, ImageFont, features as _pil
from fontTools.ttLib import TTFont

STANDARD = ["Hamburgefonstiv", "Voyez ce jeu exquis : wallon, théâtre, où ?", "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            "abcdefghijklmnopqrstuvwxyz", "0123456789 € . , ; : ! ? ' \" « » ( ) - – — / + = ° ·",
            "Élève zélé, déjà fêté à Noël : çà, l'aïeul, où, garçon"]


def axes(ttf):
    f = TTFont(ttf)
    return [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in f['fvar'].axes] if 'fvar' in f else []


def police(ttf, size, wght, ax, pente=None):
    f = ImageFont.truetype(ttf, size)
    if ax: f.set_variation_by_axes([float(wght) if t == 'wght' else (float(pente) if t == 'slnt' and pente is not None else d) for t, lo, d, hi in ax])
    return f


RAQM = _pil.check('raqm')        # la mise en forme complète (ligatures, variantes, crénage) : sans elle, PIL pose les lettres une à une


def _ligne(x):
    """(graisse, pente ou None, texte, features ou None) depuis ("400", "txt"), ("400,-12", "txt"), (400, "txt"),
    (400, "txt", pente) ou, pour couper des features, ("400", "txt", "-liga,-calt") / (400, "txt", None, ["-liga"])."""
    g, txt = x[0], x[1]; pe = None; ft = None
    for v in x[2:]:
        if isinstance(v, str): ft = [f for f in v.replace(' ', '').split(',') if f]
        elif isinstance(v, (list, tuple)): ft = list(v)
        elif v is not None: pe = v
    if isinstance(g, str) and ',' in g:
        a, b = g.split(',', 1); return float(a), float(b), txt, ft
    return float(g), pe, txt, ft


def joints(ttf, maxi=28):
    """Les suites de lettres qui déclenchent une substitution de la police (ligatures `liga`, variantes contextuelles
    `calt`), lues dans sa table GSUB : « tt ff fi ra re ... ». Chaîne vide si la police n'en a pas."""
    f = TTFont(ttf)
    if 'GSUB' not in f: return ''
    car = {}
    for code, nom in f.getBestCmap().items(): car.setdefault(nom, chr(code))
    mots = []
    def ajoute(noms):
        if all(n in car for n in noms):
            m = ''.join(car[n] for n in noms)
            if m not in mots: mots.append(m)
    for lk in f['GSUB'].table.LookupList.Lookup:
        for st in lk.SubTable:
            st = getattr(st, 'ExtSubTable', st)
            if lk.LookupType == 4 or getattr(st, 'LookupType', 0) == 4:                 # ligatures
                for premier, ligs in getattr(st, 'ligatures', {}).items():
                    for lg in ligs: ajoute([premier]+list(lg.Component))
            elif hasattr(st, 'InputCoverage') and getattr(st, 'LookAheadCoverage', None):   # une lettre devant d'autres
                suite = [n for n in st.LookAheadCoverage[0].glyphs if n in car]
                suite = sorted(suite, key=lambda n: (ord(car[n]) > 127, car[n]))             # a c d e... puis une accentuée
                for a in st.InputCoverage[0].glyphs:
                    for b in suite[:5]+[n for n in suite if ord(car[n]) > 127][:1]: ajoute([a, b])
    return ' '.join(mots[:maxi])


def rendre(ttf, out, rows, size, width=2400):
    ax = axes(ttf); lab = ImageFont.load_default()
    try: lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    except OSError: pass
    rows = [_ligne(r) for r in rows]
    lh = int(size*1.42); img = Image.new('RGB', (width, lh*len(rows)+40), 'white'); d = ImageDraw.Draw(img)
    for i, (wg, pe, txt, ft) in enumerate(rows):
        d.text((8, 20+i*lh+size*0.55), f'{wg:g}' + (f' /{abs(pe):g}°' if pe else ''), font=lab, fill=(150, 150, 150))
        if ft: d.text((8, 20+i*lh+size*0.55+24), ' '.join(ft), font=lab, fill=(190, 120, 60))
        d.text((110, 16+i*lh), txt, font=police(ttf, size, wg, ax, pe), fill=(18, 18, 18), **({'features': ft} if ft and RAQM else {}))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out); print('épreuve ->', out)


def absents(ttf, textes):
    """Les caractères de ces textes que la police n'a pas (ils s'afficheraient comme un pavé noir)."""
    cm = TTFont(ttf).getBestCmap()
    return sorted({ch for t in textes for ch in t if ch != ' ' and ord(ch) not in cm})


def standard(ttf, out, mots=None):
    ax = axes(ttf); w = next(((lo, d, hi) for t, lo, d, hi in ax if t == 'wght'), (400, 400, 400))
    manque = absents(ttf, STANDARD+list(mots or []))
    if manque: print("ATTENTION — caractères ABSENTS de la police (pavés noirs dans l'épreuve) : " + ' '.join(manque))
    sl = next((lo for t, lo, d, hi in ax if t == 'slnt' and lo < hi), None)        # la pente la plus forte (valeur négative)
    rows = [(g, m) for m in (mots or [])[:3] for g in dict.fromkeys((w[1], w[2]))]      # les mots du projet d'abord
    if sl is not None: rows += [(w[2], m, sl) for m in (mots or [])[:3]]
    jt = joints(ttf)
    if jt:                                            # ligatures et variantes : avec (comme à l'usage), puis sans
        rows += [(w[1], jt), (w[1], jt, '-liga,-calt'), (w[2], jt)]
        if not RAQM: print("ATTENTION — cette installation de PIL n'a pas raqm : les ligatures et variantes ne sont pas appliquées dans l'épreuve")
    rows += [(g, t) for t in STANDARD[:2] for g in dict.fromkeys(w)]
    if sl is not None:
        rows += [(g, STANDARD[1], sl) for g in dict.fromkeys(w)]
    rows += [(w[1], t) for t in STANDARD[2:]] + [(w[2], STANDARD[5])]
    if sl is not None:
        rows += [(w[2], STANDARD[2], sl), (w[2], STANDARD[4], sl)]
    rendre(ttf, out, rows, 84)


PARAGRAPHE = ("Il était une fois, dans un village perché au-dessus de la vallée, un atelier où l'on dessinait des lettres. "
              "Chaque matin, à 8 h 15, on y relisait les épreuves de la veille : 1 250 signes, 30 lignes, 0 faute tolérée. "
              "« Illisible ? » demandait le maître. Non : l'œil glisse, le gris est égal, rien n'accroche (ou presque).")


def petit(ttf, out, width=1100):
    """Un paragraphe à 14, 18 et 24 px, à la graisse par défaut puis à la plus grasse : image à regarder SANS la réduire."""
    ax = axes(ttf); w = next(((lo, d, hi) for t, lo, d, hi in ax if t == 'wght'), (400, 400, 400))
    lab = ImageFont.load_default()
    try: lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
    except OSError: pass
    blocs = []
    for wg in dict.fromkeys((w[1], w[2])):
        for size in (14, 18, 24):
            f = police(ttf, size, wg, ax); mots = PARAGRAPHE.split(' '); lignes, cur = [], ''
            for m in mots:
                if f.getlength((cur+' '+m).strip()) > width-60: lignes.append(cur); cur = m
                else: cur = (cur+' '+m).strip()
            lignes.append(cur); blocs.append((wg, size, f, lignes[:4]))
    H = sum(22+len(l)*int(s_*1.5)+14 for _, s_, _, l in blocs)+20
    img = Image.new('RGB', (width, H), 'white'); d = ImageDraw.Draw(img); y = 14
    for wg, size, f, lignes in blocs:
        d.text((30, y), f'{wg:g} — {size} px', font=lab, fill=(150, 150, 150)); y += 22
        for l in lignes: d.text((30, y), l, font=f, fill=(18, 18, 18)); y += int(size*1.5)
        y += 14
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out); print('épreuve en petit corps ->', out)


if __name__ == '__main__':
    a = sys.argv
    if len(a) < 3: sys.exit(__doc__)
    if len(a) == 3: standard(a[1], a[2])
    elif a[3] == '--petit': petit(a[1], a[2])
    else: rendre(a[1], a[2], [x.split('|', 2) for x in a[4:]], int(a[3]))
