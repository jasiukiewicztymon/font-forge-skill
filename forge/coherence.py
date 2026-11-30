"""coherence.py — la PLANCHE DE COHÉRENCE : chaque point de la charte, toutes les lettres qu'il touche, sur une ligne.

    python3 coherence.py <style.json> out_<nom>/coherence.png [graisses]

Une police tient par quelques décisions prises une fois pour toutes (la fin des courbes, les pieds des fûts, les
angles intérieurs, les diagonales, les points et les accents, les becs) et appliquées à TOUS les caractères qu'elles
touchent, signes et ponctuation compris (règle 42 bis : si le + a des bouts creusés, le point aussi). Une forme posée sur une seule lettre (un congé dans le seul 5) casse la famille. La planche aligne, pour
chaque point, les lettres qui le partagent : un traitement qui diffère d'une lettre à l'autre saute aux yeux.
Règle 42 du skill font-forge-drawing-rules ; la charte s'écrit dans la fiche DA (skill generate-font).

[graisses] : des valeurs wght séparées par des virgules (par défaut : la graisse par défaut et la plus grasse).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
from PIL import Image, ImageDraw, ImageFont
from style import charger

ICI = os.path.dirname(os.path.abspath(__file__))
# point de la charte : (ce qu'on décide une fois, les caractères qui le partagent)
CHARTE = [
    ("fins des courbes ouvertes", "goutte, coupe, pointe… la même partout", "a c e f g j r s y C G J S 2 3 5 6 9"),
    ("têtes et pieds des fûts", "empattement, coin, biseau… le même partout", "b d h i k l m n p q u B D E F H I K L N P R T U"),
    ("angles intérieurs et raccords", "vifs ou adoucis : tous, ou aucun", "E F L T Z z 2 4 5 7"),
    ("diagonales et pointes", "même pied, même pointe, même contraste", "A K M N V W X Y k v w x y z"),
    ("rondes fermées", "même axe, même ovale, même contraste", "o b d p q O Q D C G 0 6 8 9"),
    ("becs, drapeaux, crochets", "même départ, même longueur, attachés au fût", "1 f j r t y J"),
    ("points, accents, ponctuation", "même forme de point, même coupe que les lettres", "i j ! ? . , ; : · ’ « » é è ê ë à ç ô"),
    ("signes", "un bout de signe est un bout de trait : même coupe (règle 42 bis)", "+ − × ÷ = ± < > – — - _ / | & @ % # * ( ) [ ] ← → ↑ ↓ °"),
]


def planche(style, sortie, graisses=None):
    from planche_variantes import Fonte, ecrire, SS
    P = charger(style if os.path.isabs(style) else os.path.join(ICI, style))
    ws = sorted(P['weights'], key=float); w0 = str(P.get('default_wght', ws[len(ws)//2]))
    if graisses: choix = [str(g) for g in graisses]
    else: choix = list(dict.fromkeys([w0, ws[-1]]))
    P = dict(P, weights={k: P['weights'][k] for k in choix if k in P['weights']}, default_wght=int(float(choix[0])), slant_max=0)
    F = Fonte(P)
    try:
        lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
        sous = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
    except OSError:
        lab = sous = ImageFont.load_default()
    s = 0.085; lh = int(1000*s*1.05); k = SS
    lignes = [(t, q, ' '.join(ch for ch in chars.split() if ord(ch) in {u for u in F.code})) for t, q, chars in CHARTE]
    larg = max(F.ligne(int(float(w)), txt)[1]*s for _, _, txt in lignes for w in P['weights'] if txt)
    W = int(max(1200, 60+larg+40)); H = 20+len(lignes)*(58+len(P['weights'])*lh+12)
    im = Image.new('RGB', (W*k, H*k), 'white'); d = ImageDraw.Draw(im); y = 16; eti = []
    for j, (titre, quoi, txt) in enumerate(lignes):
        if j: d.line((30*k, (y-6)*k, (W-30)*k, (y-6)*k), fill=(225, 225, 225), width=k)
        eti.append((y, titre, quoi)); y += 58
        for w in P['weights']:
            ecrire(d, F, int(float(w)), txt, 30*k, (y+int(lh*0.78))*k, s*k); y += lh
        y += 12
    im = im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    for y_, t, q in eti:
        d.text((30, y_), t, font=lab, fill=(40, 40, 40)); d.text((30, y_+28), q, font=sous, fill=(140, 90, 50))
    os.makedirs(os.path.dirname(os.path.abspath(sortie)), exist_ok=True); im.save(sortie)
    print(f"cohérence -> {sortie}  ({len(lignes)} points de la charte, graisses {', '.join(P['weights'])})")
    print("Pour chaque ligne : toutes les lettres ont-elles le MÊME traitement ? Une seule qui diffère, c'est un défaut "
          "(ou un écart à écrire dans la charte, avec sa raison).")


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    planche(a[0], a[1], a[2].split(',') if len(a) > 2 else None)
