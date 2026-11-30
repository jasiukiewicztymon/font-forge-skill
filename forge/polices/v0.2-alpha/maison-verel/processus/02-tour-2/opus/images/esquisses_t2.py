"""esquisses_t2.py — les images des questions du tour 2 (Maison Vérel). Rien n'est construit : on dessine depuis les
contours des esquisses du nuancier (base serif, réglages sur mesure), et un schéma pour les fins de traits.

    python3 out_cadrage/esquisses_t2.py            (depuis forge/)
    -> out_cadrage/t2-q1-facettes.png, t2-q2-accent.png, t2-q3-fins.png
"""
import os, sys, math
FORGE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, FORGE); os.chdir(FORGE)
from PIL import Image, ImageDraw, ImageFont
import nuancier as N
from planche_variantes import Fonte

OUT = os.path.join(FORGE, 'out_cadrage')
DIRS = {   # les mêmes réglages que la planche t2-directions.png
    'gravure': {'stress': 0, 'hair0': 20, 'hair_k': 0.03, 'ball0': 9, 'ball_k': 0.15, 'xh': 490, 'roundness_uc': 0.58},
    'enseigne': {'stress': 0, 'hair0': 6, 'hair_k': 0.0, 'ball0': 9, 'ball_k': 0.15, 'xh': 460, 'roundness_uc': 0.56},
}
K = 3                                   # suréchantillonnage
NOIR, GRIS, ORANGE = (18, 18, 18), (130, 130, 130), (176, 92, 40)


def police(nom, w=400):
    P = N.style(nom, 'serif', DIRS[nom])
    return Fonte(dict(P, weights={str(w): P['weights'][str(w)]}, default_wght=w, slant_max=0)), P


def fontes():
    try:
        return (ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22),
                ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16))
    except OSError:
        f = ImageFont.load_default(); return f, f


def aire(q): return sum(q[i][0]*q[(i+1) % len(q)][1]-q[(i+1) % len(q)][0]*q[i][1] for i in range(len(q)))/2


def peindre(d, polys, x, y, s):
    """polys = [(contour, noir?)] en unités ; (x, y) = origine sur la ligne de base, en pixels ; s = px/unité."""
    for q, noir in sorted(polys, key=lambda t: -abs(aire(t[0]))):
        d.polygon([((x+p[0]*s)*K, (y-p[1]*s)*K) for p in q], fill=NOIR if noir else 'white')


# ---------- Q1 : les facettes — Douglas-Peucker sur le creux des courbes ----------

def rdp(pts, tol):
    if len(pts) < 3: return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]; L = math.hypot(x1-x0, y1-y0) or 1e-9
    dmax, imax = 0, 0
    for i in range(1, len(pts)-1):
        dd = abs((x1-x0)*(y0-pts[i][1])-(x0-pts[i][0])*(y1-y0))/L
        if dd > dmax: dmax, imax = dd, i
    if dmax <= tol: return [pts[0], pts[-1]]
    return rdp(pts[:imax+1], tol)[:-1]+rdp(pts[imax:], tol)


def tailler_tout(q, tol):
    i0 = 0; i1 = max(range(len(q)), key=lambda i: math.hypot(q[i][0]-q[0][0], q[i][1]-q[0][1]))
    a = rdp(q[i0:i1+1], tol); b = rdp(q[i1:]+[q[0]], tol)
    return a[:-1]+b[:-1]


def tailler_creux(q, tol):
    """Garde l'extérieur des courbes (sommets convexes) ; remplace chaque suite de sommets creux par des pans."""
    n = len(q); o = 1 if aire(q) > 0 else -1
    def sinus(i):
        a, b, c = q[i-1], q[i], q[(i+1) % n]
        ux, uy, vx, vy = b[0]-a[0], b[1]-a[1], c[0]-b[0], c[1]-b[1]
        nu, nv = math.hypot(ux, uy) or 1e-9, math.hypot(vx, vy) or 1e-9
        return (ux*vy-uy*vx)/(nu*nv)
    convexe = [sinus(i)*o > 0.002 for i in range(n)]
    if not any(convexe): return tailler_tout(q, tol)
    s = convexe.index(True); r = q[s:]+q[:s]; cv = convexe[s:]+convexe[:s]
    out = []; i = 0
    while i < n:
        out.append(r[i]); j = i+1
        while j < n and not cv[j]: j += 1
        bout = r[j] if j < n else r[0]
        if j > i+1: out += rdp(r[i:j]+[bout], tol)[1:-1]
        i = j
    return out


def facettes():
    F, P = police('enseigne'); lab, sous = fontes()
    niveaux = [("0 · sans facette", "la courbe lisse de l'esquisse « Enseigne »", None),
               ("1 · discret", "des pans qu'on devine, seulement au creux des courbes et dans les contre-formes", ('creux', 3)),
               ("2 · franc", "des pans qu'on compte, au même endroit : l'extérieur des courbes reste lisse", ('creux', 9)),
               ("3 · poussé", "taillé dedans ET dehors, comme le flacon : le O devient une pierre taillée", ('tout', 9))]
    sg, sp = 0.30, 0.085                # grand (O o e n a) et petit (le nom)
    W, rh = 1900, 300; H = 70+rh*len(niveaux)
    im = Image.new('RGB', (W*K, H*K), 'white'); d = ImageDraw.Draw(im); textes = []
    for r, (titre, ss, mode) in enumerate(niveaux):
        y0 = 50+r*rh
        if r: d.line((20*K, (y0-12)*K, (W-20)*K, (y0-12)*K), fill=(225, 225, 225), width=K)
        textes.append(((30, y0), titre, lab, (40, 40, 40))); textes.append(((30, y0+28), ss, sous, GRIS))
        for texte, s, x, yb in (("Oonea", sg, 30, y0+265), ("MAISON VÉREL", sp, 1000, y0+200)):
            items, _ = F.ligne(400, texte)
            for nm, gx in items:
                outs, holes = F.forme(400, nm)
                if mode:
                    m, tol = mode
                    outs = [tailler_tout(q, tol) if m == 'tout' else tailler_creux(q, tol) for q in outs]
                    holes = [tailler_tout(q, tol) for q in holes]
                peindre(d, [(q, True) for q in outs]+[(q, False) for q in holes], x+gx*s, yb, s)
    im = im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((30, 10), "Q1 — les facettes du cristal : où, et jusqu'où (esquisse « Enseigne », graisse 400 ; pans taillés "
           "par le programme sur les contours, pas encore dessinés)", font=sous, fill=ORANGE)
    for (x, y), t, f, c in textes: d.text((x, y), t, font=f, fill=c)
    im.save(os.path.join(OUT, 't2-q1-facettes.png')); print('-> out_cadrage/t2-q1-facettes.png')


# ---------- Q2 : le triangle de l'É, le point ----------

def accent(F, nom_compose, base):
    """Les contours de la lettre accentuée, séparés : (corps, accent) ; et la boîte de l'accent (x0, y0, x1, y1)."""
    outs, holes = F.forme(400, nom_compose); ob, _ = F.forme(400, base)
    haut = max(p[1] for q in ob for p in q)
    corps = [q for q in outs if min(p[1] for p in q) < haut-5]; acc = [q for q in outs if min(p[1] for p in q) >= haut-5]
    pts = [p for q in acc for p in q]
    return corps, holes, (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))


def triangle(cx, cy, L, b, theta, plein_haut):
    u = (math.cos(math.radians(theta)), math.sin(math.radians(theta))); n = (-u[1], u[0])
    hi = (cx+u[0]*L/2, cy+u[1]*L/2); lo = (cx-u[0]*L/2, cy-u[1]*L/2)
    base, pointe = (hi, lo) if plein_haut else (lo, hi)
    return [(base[0]+n[0]*b/2, base[1]+n[1]*b/2), pointe, (base[0]-n[0]*b/2, base[1]-n[1]*b/2)]


def accents():
    F, P = police('enseigne'); lab, sous = fontes()
    S = P['weights']['400']*P.get('cap_ratio', 1.08)
    corps, trous, (ax0, ay0, ax1, ay1) = accent(F, 'Eacute', 'E')
    cap = P['cap']; L, b = 280.0, 0.85*S; gap = 55.0
    opts = [("A", "plein en haut, pointe vers la lettre, dressé", 62, True),
            ("B", "plein en haut, pointe vers la lettre, couché", 34, True),
            ("C", "plein près de la lettre, pointe qui s'échappe, dressé", 62, False),
            ("D", "plein près de la lettre, pointe qui s'échappe, couché", 34, False)]
    s = 0.34; cw = 450; W = 40+cw*4; H = 900
    im = Image.new('RGB', (W*K, H*K), 'white'); d = ImageDraw.Draw(im); textes = []
    wE = F.fin[400]['E']['width']
    for c, (t, ss, th, ph) in enumerate(opts):
        x = 40+c*cw+(cw-wE*s)/2; yb = 470
        ext = L*math.sin(math.radians(th))+b*math.cos(math.radians(th))
        tri = triangle((ax0+ax1)/2, cap+gap+ext/2, L, b, th, ph)
        peindre(d, [(q, True) for q in corps]+[(q, False) for q in trous]+[(tri, True)], x, yb, s)
        textes.append(((40+c*cw, 50), t, lab, (40, 40, 40)))
        for k, ligne in enumerate(ss.split(', ')): textes.append(((80+c*cw, 52+k*20), ligne, sous, GRIS))
    # le point du i et le point final, en trois formes
    oi, hi_ = F.forme(400, 'i'); op, _ = F.forme(400, 'period')
    xh = P['xh']
    fut = [q for q in oi if min(p[1] for p in q) < xh*0.8]; pt = [q for q in oi if min(p[1] for p in q) >= xh*0.8]
    ptp = [p for q in pt for p in q]; pcx = (min(p[0] for p in ptp)+max(p[0] for p in ptp))/2
    pcy = (min(p[1] for p in ptp)+max(p[1] for p in ptp))/2; rr = (max(p[1] for p in ptp)-min(p[1] for p in ptp))/2
    pp = [p for q in op for p in q]; qcx = (min(p[0] for p in pp)+max(p[0] for p in pp))/2; qcy = (min(p[1] for p in pp)+max(p[1] for p in pp))/2
    def point(fm, X, Y):
        if fm == 'rond': return [(X+rr*math.cos(a/24*2*math.pi), Y+rr*math.sin(a/24*2*math.pi)) for a in range(24)]
        if fm == 'losange': e = rr*math.sqrt(math.pi/2); return [(X, Y+e*1.15), (X+e*0.87, Y), (X, Y-e*1.15), (X-e*0.87, Y)]
        e = rr*1.55; return [(X-e*0.62, Y+e*0.55), (X+e*0.62, Y+e*0.55), (X, Y-e*0.95)]       # triangle, pointe en bas
    wi = F.fin[400]['i']['width']
    for c, (fm, ss) in enumerate((('rond', "rond (l'esquisse)"), ('losange', "losange taillé (une facette)"),
                                   ('triangle', "triangle du burin (comme l'accent A ou B)"))):
        x = 120+c*600; yb = 860; s2 = 0.28
        peindre(d, [(q, True) for q in fut]+[(point(fm, pcx, pcy), True), (point(fm, wi+qcx, qcy), True)], x, yb, s2)
        # é bas de casse avec l'accent A, pour voir la même règle en minuscule
        textes.append(((x+130, 780), ss, sous, GRIS))
    im = im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((40, 10), "Q2 — le triangle de l'É (esquisse « Enseigne », 400 ; l'accent est un triangle posé à la main, "
           "à la place de celui de la base)", font=sous, fill=ORANGE)
    d.line((30, 545, W-30, 545), fill=(225, 225, 225), width=1)
    d.text((40, 557), "et le point du i, du point final (et donc de : ; ! ?) :", font=lab, fill=(40, 40, 40))
    for (x, y), t, f, col in textes: d.text((x, y), t, font=f, fill=col)
    im.save(os.path.join(OUT, 't2-q2-accent.png')); print('-> out_cadrage/t2-q2-accent.png')


# ---------- Q3 : fins de traits — un schéma ----------

def trait(phis, R, largeur):
    """Un trait courbe : centre (0, 0), rayon R ; largeur(phi) en unités. Rend le contour (bord extérieur puis intérieur)."""
    ext = [((R+largeur(f)/2)*math.cos(f), (R+largeur(f)/2)*math.sin(f)) for f in phis]
    inn = [((R-largeur(f)/2)*math.cos(f), (R-largeur(f)/2)*math.sin(f)) for f in phis]
    return ext+inn[::-1]


def fins():
    lab, sous = fontes()
    S, Hd = 95.0, 16.0; R = 260.0; br = 9+0.15*88+12
    d2r = math.radians
    def w_courbe(f):                              # axe vertical : plein sur le flanc gauche, délié en haut
        c = -math.cos(f); return Hd+(S-Hd)*max(0.0, c)**1.6
    def phis(a, b, n=160): return [d2r(a+(b-a)*i/(n-1)) for i in range(n)]
    panneaux = []
    # a : goutte
    f_end = 38
    def goutte():
        P = [trait(phis(250, f_end), R, w_courbe)]
        fe = d2r(f_end); cx, cy = (R+Hd/2-br)*math.cos(fe), (R+Hd/2-br)*math.sin(fe)
        P.append([(cx+br*math.cos(a/30*2*math.pi), cy+br*math.sin(a/30*2*math.pi)) for a in range(30)])
        return P, None
    def coupe():
        def w(f):                                 # le délié reprend du plein avant la coupe (plein interrompu)
            deg = math.degrees(f); return w_courbe(f) if deg >= 90 else Hd+(0.9*S-Hd)*min(1.0, (90-deg)/56)**0.9
        return [trait(phis(250, 26), R, w)], ('coupe', R*math.cos(d2r(34)))
    def pointe(tronq):
        fin = 15.0
        def w(f):
            deg = math.degrees(f)
            if deg >= 90: return w_courbe(f)
            t = (90-deg)/(90-fin)                 # 0 au délié, 1 au bout
            v = Hd*(1-t)+0.5*S*math.sin(math.pi*t)
            return max(v, Hd) if tronq else max(v, 0.5)
        return [trait(phis(250, fin if not tronq else 24), R, w)], None
    panneaux = [("a · goutte", "la base aujourd'hui (a c f r y 2 9…)", goutte()),
                ("b · coupe nette", "plein interrompu, coupé droit : ton S", coupe()),
                ("c · pointe de burin", "reprend du plein, puis finit en pointe", pointe(False)),
                ("d · pointe tronquée", "la même, arrêtée au délié gravable", pointe(True))]
    s = 0.62; cw = 470; W = 40+cw*4; H = 900
    im = Image.new('RGB', (W*K, H*K), 'white'); d = ImageDraw.Draw(im); textes = []
    for c, (t, ss, (polys, cut)) in enumerate(panneaux):
        x = 40+c*cw+cw*0.55; yb = 380
        peindre(d, [(q, True) for q in polys], x, yb, s)
        if cut:                                   # coupe verticale : on efface ce qui dépasse
            d.rectangle(((x+cut[1]*s)*K, (yb-400*s)*K, (x+400*s)*K, (yb+50*s)*K), fill='white')
        textes.append(((40+c*cw, 60), t, None, None)); textes.append(((40+c*cw, 88), ss, sous, GRIS))
    y0f, y1f = int((380+20)*K), int((380+R*0.62+40)*K)          # du bas du flanc à la fin du dessin de l'arc
    masque = Image.new('L', im.size, 0); dm = ImageDraw.Draw(masque)
    for yy in range(y0f, min(y1f, im.size[1])):
        dm.line((0, yy, int(1880*K), yy), fill=int(255*min(1.0, (yy-y0f)/max(1, (y1f-y0f)*0.6))))
    im.paste(Image.new('RGB', im.size, 'white'), (0, 0), masque); d = ImageDraw.Draw(im)
    # empattements : un fût et son pied
    st = S; sl = 30+0.18*88; hfut = 380
    def pied(kind):
        x0, x1 = -st/2, st/2; P = [[(x0, 0), (x1, 0), (x1, hfut), (x0, hfut)]]
        if kind == 'fil':
            P.append([(x0-sl*1.6, 0), (x1+sl*1.6, 0), (x1+sl*1.6, Hd), (x0-sl*1.6, Hd)])
        else:
            e = sl*1.7; hc = st*0.95; bout = 0.0 if kind == 'coin' else Hd
            P.append([(x0, hc), (x0-e, bout), (x0-e, 0), (x0, 0)]); P.append([(x1, hc), (x1+e, bout), (x1+e, 0), (x1, 0)])
        return P
    pieds = [("e · fil plat", "un délié net, sans congé (didone)", 'fil'),
             ("f · coin taillé", "plein contre le fût, pointe au bout (burin)", 'coin'),
             ("g · coin tronqué", "le même, arrêté au délié gravable", 'tronque')]
    for c, (t, ss, kind) in enumerate(pieds):
        x = 40+c*600+300; yb = 860
        peindre(d, [(q, True) for q in pied(kind)], x, yb, s)
        textes.append(((40+c*600, 520), t, None, None)); textes.append(((40+c*600, 548), ss, sous, GRIS))
    im = im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((40, 12), "Q3 — la fin des traits : un SCHÉMA (un trait de courbe et un pied de fût), pas encore la police",
           font=sous, fill=ORANGE)
    d.text((40, 32), "en haut : le bout d'une courbe ouverte (haut du c, du a, du r, bouts du s ; C G S en capitale)",
           font=sous, fill=(40, 40, 40))
    d.line((30, 500, W-30, 500), fill=(225, 225, 225), width=1)
    d.text((40, 590), "en bas : le pied d'un fût (les empattements)", font=sous, fill=(40, 40, 40))
    for (x, y), t, f, col in textes: d.text((x, y), t, font=f or lab, fill=col or (40, 40, 40))
    im.save(os.path.join(OUT, 't2-q3-fins.png')); print('-> out_cadrage/t2-q3-fins.png')


if __name__ == '__main__':
    quoi = sys.argv[1:] or ['facettes', 'accents', 'fins']
    for q in quoi: globals()[q]()
