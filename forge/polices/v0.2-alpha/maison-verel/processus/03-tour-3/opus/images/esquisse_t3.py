"""esquisse_t3.py — l'esquisse retenue au tour 3 (Maison Vérel), avec les choix de la personne. Rien n'est construit et
aucun fichier de la forge n'est modifié : l'empattement en coin est substitué EN MÉMOIRE à `SGlyph.serif` (base serif),
l'accent B est posé sur les lettres accentuées à la place de celui de la base.

    python3 out_cadrage/esquisse_t3.py          (depuis forge/)   -> out_cadrage/t3-esquisse.png
"""
import os, sys, math
FORGE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, FORGE); os.chdir(FORGE)
from PIL import Image, ImageDraw, ImageFont
import nuancier as N
import serif as SR
from planche_variantes import Fonte

OUT = os.path.join(FORGE, 'out_cadrage')
K = 3
NOIR, GRIS, ORANGE = (18, 18, 18), (130, 130, 130), (176, 92, 40)
VARIANTES = {'a': 'deux-etages', 'g': 'simple', 'y': 'queue-courbe', '0': 'plein', '7': 'barre', 't': 'droit',
             'R': 'queue', '4': 'ouvert', '1': 'bec'}
TITRE = {'stress': 0, 'hair0': 6, 'hair_k': 0.0, 'ball0': 12, 'ball_k': 0.3, 'xh': 460, 'roundness_uc': 0.56}
TEXTE = dict(TITRE, hair0=20, hair_k=0.03, xh=490, roundness_uc=0.58)      # même dessin, délié gravable

# ---------------------------------------------------------------- l'empattement en coin, flancs creusés
COIN_L, COIN_H, CREUX = 1.45, 0.70, 0.55     # longueur (× débord de la base), hauteur contre le fût (× fût), creux du flanc


def serif_coin(self, x0, x1, y, sides='lr', up=True, L=None, t=None, Ll=None, Lr=None):
    """Coin taillé : plein contre le fût, il s'amincit jusqu'au délié au bout ; son flanc est une courbe CREUSE
    (concave, vers l'angle intérieur), pas une pente droite. Tête (up=False) : le même, retourné."""
    C = self.C
    L = (C.slc if self.cap else C.sl) if L is None else L
    t = (C.stc if self.cap else C.st) if t is None else t
    w = x1-x0; h = t+COIN_H*w; sg = 1 if up else -1
    for side in sides:
        if side not in 'lr': continue
        xs = x0 if side == 'l' else x1
        xt = xs-(L if Ll is None else Ll)*COIN_L if side == 'l' else xs+(L if Lr is None else Lr)*COIN_L
        inw = 1 if side == 'l' else -1                       # vers l'intérieur du fût (bout caché dans son encre)
        P2, P3, coin = (xt, y+sg*t), (xs, y+sg*h), (xs, y+sg*t)
        m = ((P2[0]+P3[0])/2, (P2[1]+P3[1])/2); c = (m[0]+CREUX*(coin[0]-m[0]), m[1]+CREUX*(coin[1]-m[1]))
        flanc = [((1-u)**2*P2[0]+2*(1-u)*u*c[0]+u*u*P3[0], (1-u)**2*P2[1]+2*(1-u)*u*c[1]+u*u*P3[1])
                 for u in (i/20 for i in range(21))]
        pts = [(xs+inw*min(w/2, 8), y), (xt, y)]+flanc+[(xs+inw*min(w/2, 8), y+sg*h)]
        a = sum(pts[i][0]*pts[(i+1) % len(pts)][1]-pts[(i+1) % len(pts)][0]*pts[i][1] for i in range(len(pts)))
        if a < 0: pts = pts[::-1]                             # sens anti-horaire, comme le veut Glyph.poly
        self._orn(self.poly(pts))


SR.SGlyph.serif = serif_coin                                  # en mémoire seulement


# ---------------------------------------------------------------- l'accent B : plein en haut, pointe vers la lettre, couché
def triangle(base, pointe, b):
    dx, dy = pointe[0]-base[0], pointe[1]-base[1]; n = math.hypot(dx, dy); nx, ny = -dy/n*b/2, dx/n*b/2
    return [(base[0]+nx, base[1]+ny), pointe, (base[0]-nx, base[1]-ny)]


def accent_B(kind, x_c, y_bas, S, cap):
    th = math.radians(34); L = 205.0 if cap else 180.0; b = 0.85*S
    dx, dy = L*math.cos(th), L*math.sin(th)
    if kind == 'acute':                                       # plein en haut à droite, pointe en bas à gauche
        pointe = (x_c-dx/2, y_bas+b*0.3); return [triangle((x_c+dx/2, y_bas+b*0.3+dy), pointe, b)]
    if kind == 'grave':
        pointe = (x_c+dx/2, y_bas+b*0.3); return [triangle((x_c-dx/2, y_bas+b*0.3+dy), pointe, b)]
    l2 = 0.62*L; dx2, dy2 = l2*math.cos(th), l2*math.sin(th); apex = (x_c, y_bas+b*0.3+dy2)   # circonflexe
    return [triangle(apex, (x_c-dx2, y_bas+b*0.3), b), triangle(apex, (x_c+dx2, y_bas+b*0.3), b)]


ACCENTS = {'acute': 'acute', 'grave': 'grave', 'circumflex': 'circumflex'}


def forme(F, P, w, nom):
    outs, holes = F.forme(w, nom)
    kind = next((k for k in ACCENTS if nom.lower().endswith(k)), None)
    if not kind: return outs, holes
    base = nom[:-len(kind)]; ob, _ = F.forme(w, base)
    haut = max(p[1] for q in ob for p in q)
    corps = [q for q in outs if min(p[1] for p in q) < haut-5]; acc = [q for q in outs if min(p[1] for p in q) >= haut-5]
    pts = [p for q in acc for p in q]
    if not pts: return outs, holes
    x_c = (min(p[0] for p in pts)+max(p[0] for p in pts))/2; y_bas = min(p[1] for p in pts)
    cap = base[:1].isupper(); S = P['weights'][str(w)]*(P.get('cap_ratio', 1.08) if cap else 1.0)
    return corps+accent_B(kind, x_c, y_bas, S, cap), holes


# ---------------------------------------------------------------- planche
def aire(q): return sum(q[i][0]*q[(i+1) % len(q)][1]-q[(i+1) % len(q)][0]*q[i][1] for i in range(len(q)))/2


def ecrire(d, F, P, w, texte, x, yb, s, track=0.0):
    items, larg = F.ligne(w, texte)
    for i, (n, gx) in enumerate(items):
        outs, holes = forme(F, P, w, n)
        for q, noir in sorted([(o, True) for o in outs]+[(h, False) for h in holes], key=lambda t: -abs(aire(t[0]))):
            d.polygon([((x+(gx+i*track)*s+p[0]*s)*K, (yb-p[1]*s)*K) for p in q], fill=NOIR if noir else 'white')
    return (larg+track*len(items))*s


def police(reg, ws):
    P = N.style('esquisse', 'serif', dict(reg, **VARIANTES))
    return Fonte(dict(P, weights={str(w): P['weights'][str(w)] for w in ws}, default_wght=ws[0], slant_max=0)), P


def main():
    try:
        sous = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
    except OSError:
        sous = ImageFont.load_default()
    FT, PT = police(TITRE, [300, 400, 700]); FX, PX = police(TEXTE, [400])
    W, H = 2300, 1640; M = 40
    im = Image.new('RGB', (W*K, H*K), 'white'); d = ImageDraw.Draw(im); textes = []
    phrase = "Rêverie gravée au Palais-Royal, été 1927 · 40 ml"
    def ligne(F_, P_, w, texte, yb, s, track=0.0):           # réduit l'échelle si la ligne dépasse
        larg = (F_.ligne(w, texte)[1]+track*len(texte))*s
        if larg > W-2*M: s *= (W-2*M)/larg
        ecrire(d, F_, P_, w, texte, M, yb, s, track); return s
    def filet(y): d.line((20*K, y*K, (W-20)*K, y*K), fill=(225, 225, 225), width=K)
    y = 30
    textes.append(((30, y), "1 · la marque : style Titre, graisse 300, capitales espacées (l'enseigne, le logo)", sous, (40, 40, 40)))
    ligne(FT, PT, 300, "MAISON VÉREL", y+250, 0.22, track=140); y += 290; filet(y); y += 12
    textes.append(((30, y), "2 · style Titre, 400 puis 700 : formes choisies (a g y 0 7 t R 4 1), coin creusé, accent B, point rond, gouttes", sous, (40, 40, 40)))
    ligne(FT, PT, 400, "MAISON VÉREL · Iris des Arcades", y+165, 0.14); y += 165
    ligne(FT, PT, 400, phrase, y+130, 0.11); y += 130
    ligne(FT, PT, 700, phrase, y+130, 0.11); y += 175; filet(y); y += 12
    textes.append(((30, y), "3 · le coin, de près (style Titre, 400) : plein contre le fût, flanc creusé, délié au bout ; aussi au bout des diagonales", sous, (40, 40, 40)))
    ligne(FT, PT, 400, "HEnl AMVRkvy", y+300, 0.30); y += 380; filet(y); y += 12
    textes.append(((30, y), "4 · en petit (capitale ≈ 20 px) : le style Titre seul, puis le même dessin au délié gravable (proposition) ; à droite, agrandi 4× au pixel", sous, (40, 40, 40)))
    s_p = 20/716; zooms = []
    for F_, P_, lbl, dy in ((FT, PT, "Titre (B) seul", 70), (FX, PX, "Texte (proposé)", 125)):
        textes.append(((40, y+dy-18), lbl, sous, GRIS))
        lw = ecrire(d, F_, P_, 400, "MAISON VÉREL", 230, y+dy, s_p, track=140)
        ecrire(d, F_, P_, 400, "gravée, été 1927", 230+lw+30, y+dy, s_p)
        zooms.append((y+dy, 230, int(lw)+8))
    y_zoom = y
    im = im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    for i, (yb, x0, cw) in enumerate(zooms):                  # agrandissement au pixel : ce que voit un œil de près
        crop = im.crop((x0-4, yb-26, x0+cw, yb+8)).resize(((cw+4)*4, 34*4), Image.NEAREST)
        im.paste(crop, (W-(cw+4)*4-40, y_zoom+40+i*(34*4+24)))
    d = ImageDraw.Draw(im)
    d.text((30, 8), "Esquisse retenue — Maison Vérel, tour 3. Pas encore la police : coin et accent posés sur la base ; "
           "capitales resserrées, O ovale, V sous la ligne, M inversé : À DESSINER", font=sous, fill=ORANGE)
    for (x, y_), t, f, c in textes: d.text((x, y_+14), t, font=f, fill=c)
    im.save(os.path.join(OUT, 't3-esquisse.png')); print('-> out_cadrage/t3-esquisse.png')


if __name__ == '__main__':
    main()
