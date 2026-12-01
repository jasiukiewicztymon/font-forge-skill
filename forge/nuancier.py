"""nuancier.py — ESQUISSER des directions pour un projet, avec ses mots, avant de dessiner la police (skill generate-font).

    python3 nuancier.py                                   les univers et leurs directions
    python3 nuancier.py bio                               les directions d'un univers, avec leurs réglages
    python3 nuancier.py out.png "Pommes bio 3,90 €" bio   esquisse ces directions avec les mots du projet
    python3 nuancier.py out.png "Pommes bio 3,90 €" bio:ronde-douce "maraicher=sans:squareness=0.62,xh=540,a=deux-etages"
    python3 nuancier.py variantes out.png bio:ronde-douce     les formes au choix de chaque lettre (a, g, y, l, I, 0, 7, t,
                                                          R, 4, 1), dessinées dans cette direction, pour les faire choisir

Une direction est une ESQUISSE : une base de la forge, des réglages (contraste, largeur, hauteur d'x, rondeur, angle du
bec, coupes…) et des formes de lettres (a et g à un ou deux étages…), dessinée depuis les recettes, sans rien
construire. Elle montre une texture et une allure, pas la police finie : les signatures se dessinent ensuite.

Une direction sur mesure s'écrit nom=base:clé=valeur,clé=valeur. Les clés sont les réglages de la base
(python3 aide.py reglages <style de la base>.json), les lettres à variantes (a=un-etage, g=deux-etages, l=pied, 0=barre…)
et `pente` (en degrés, pour voir l'allure penchée). Choisis 3 ou 4 directions qui répondent TOUTES au projet, mais par
des chemins différents.
"""
import os, sys, json, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
from PIL import Image, ImageDraw, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
BASES = {'sans': 'sans.json', 'serif': 'faste.json', 'course': 'sillage-texte.json', 'course-titre': 'sillage-titre.json',
         'pinceau': 'encre.json', 'calame': 'roseau.json',
         'serif-texte': 'lutrin.json', 'modulaire': 'trame.json', 'incise': 'linteau.json', 'gothique': 'psautier.json',
         'attachee': 'liseron.json',
         'sans-humaniste': 'lisiere.json', 'sans-grotesque': 'socle.json', 'sans-ronde': 'galet.json', 'mecane': 'madrier.json'}
# Les clés qui ne sont pas des réglages de recettes mais des choix du style : la charpente de la base sans
# ("squelette=humaniste"), les options du moteur ("bouts=ronds", "empattements=egyptiens", "pochoir=true",
# "chasse_fixe=true"). Elles s'écrivent comme les autres : nom=base:clé=valeur.

# univers : [(direction, ce que l'esquisse montre, base, réglages et variantes, ce qui se dessinera ensuite)]
# Des réponses DIFFÉRENTES au même projet. L'esquisse montre la texture (outil, contraste, largeur, proportions) ;
# la dernière colonne dit les signatures qui feront la police.
UNIVERS = {
    'rock': ("rock, metal, festival, années 70-80", [
        ('metal', "contraste du bec plat, capitales élancées", 'calame', {'nib_angle': 32, 'nib_flat': 0.16},
         "rondes brisées en ogive, fins taillées en biseau, points en losange"),
        ('new-wave', "ronds parfaits, géométrique, net", 'sans', {'squareness': 0.5523, 'xh': 470, 'a': 'un-etage'},
         "rondes coupées à l'horizontale, capitales très larges"),
        ('affiche', "large, carré, penché comme une affiche de tournée", 'course-titre', {'width': 1.38, 'cut_angle': 20, 'pente': -12},
         "coupes en biais plus vives, bouts des barres en flèche, chiffres larges"),
        ('glam', "contraste extrême, gouttes, petite hauteur d'x", 'serif', {'hair_k': 0.0, 'xh': 450, 'ball_k': 0.6},
         "empattements filiformes, gouttes en larme, capitales hautes"),
        ('gothique', "lettre brisée au bec plat : la textura des pochettes de metal", 'gothique', {'brisure': 38},
         "capitales plus ornées (épine, délié doublant le fût), losanges plus longs, ogives plus pointues"),
    ]),
    'moto': ("sport mécanique, moto-cross, course, garage", [
        ('plaque', "très large, coupes obliques, penché", 'course-titre', {'width': 1.45, 'cut_angle': 18, 'pente': -12},
         "chiffres de plaque larges, coupes à 45°, points carrés"),
        ('pochoir', "étroit, ronds carrés, coupes droites, pochoir classique : le marquage d'atelier", 'course',
         {'width': 0.9, 'cut_angle': 0, 'xh': 530, 'pochoir': True},
         "la largeur des ponts ; ou le pochoir minimal (un pont par contre-forme, désaxé), à dessiner"),
        ('carree', "rondes presque rectangulaires, grande hauteur d'x", 'sans', {'squareness': 0.86, 'squareness_uc': 0.84, 'xh': 545},
         "coins à pan coupé, contre-formes rectangulaires, bouts coupés droit"),
        ('terre', "pinceau large, barres qui montent fort", 'pinceau', {'rise': 12, 'head': 32},
         "attaques griffées, bouts secs, pas de rondeur"),
    ]),
    'tech': ("informatique, web, numérique, start-up", [
        ('geometrique', "ronds parfaits, trait constant", 'sans', {'squareness': 0.5523, 'a': 'un-etage'},
         "un détail sur les lettres-clés (t, f, a, g) : coupe à 45° ou angle droit"),
        ('circuit', "ronds très carrés, coupes droites", 'course', {'roundness': 0.86, 'cut_angle': 0, 'width': 1.08},
         "aucune courbe : pans coupés à 45°, points en pastilles"),
        ('dynamique', "large, coupes en biais, pente légère", 'course-titre', {'width': 1.2, 'cut_angle': 16, 'pente': -6},
         "terminaisons en flèche, barres qui dépassent d'un côté"),
        ('humaniste', "linéale souple, ronds ovales, g à deux étages", 'sans', {'squareness': 0.6, 'xh': 520, 'g': 'deux-etages'},
         "bouts coupés en biais comme à la plume"),
        ('modulaire', "des cases sur une grille, un module par case : net, sans effet « pixel »", 'modulaire', {},
         "la forme du module (carré, rond, arrondi), le dessin case par case des lettres-clés (a g k M W)"),
    ]),
    'bio': ("bio, épicerie, marché, alimentaire, artisanal", [
        ('ronde-douce', "ronde, ouverte, grande hauteur d'x", 'sans', {'squareness': 0.56, 'xh': 535, 'a': 'deux-etages'},
         "bouts arrondis partout, crochets sur a d l u, chiffres alignés pour les prix"),
        ('marche', "le pinceau de l'ardoise : fûts pleins, barres qui montent", 'pinceau', {'rise': 9, 'roundness': 0.58, 'xh': 520},
         "bouts arrondis du pinceau, a à deux étages, chiffres alignés"),
        ('epicerie', "sérif douce, peu contrastée, gouttes rondes", 'serif', {'hair_k': 0.22, 'serif_k': 0.12, 'ball_k': 0.7, 'xh': 530},
         "empattements courts et arrondis, gouttes généreuses"),
        ('plume', "plume plate, contraste doux", 'calame', {'nib_angle': 40, 'nib_flat': 0.45, 'xh': 520},
         "attaques de plume, sorties légères, lettres un peu larges"),
    ]),
    'luxe': ("luxe, hôtel, mode, joaillerie, cosmétique, mariage", [
        ('didone', "contraste extrême, axe vertical, passage abrupt du délié au plein", 'serif', {'hair_k': 0.0, 'stress': 3.0, 'xh': 460},
         "empattements filiformes, gouttes rondes, capitales larges"),
        ('garalde', "contraste doux, axe incliné (la plume biaise)", 'serif-texte', {'biais': 12.0, 'xh': 430},
         "capitales amples, gouttes plus marquées, une ligature ou un paraphe discret"),
        ('lineale-fine', "linéale légère, grandes capitales", 'sans', {'squareness': 0.5523, 'xh': 460},
         "capitales larges, contraste léger, espacement généreux"),
        ('calligraphie', "plume plate élégante, contraste net", 'calame', {'nib_angle': 30, 'nib_flat': 0.2, 'xh': 470},
         "attaques et sorties de plume, une capitale à paraphe discret"),
        ('attachee', "écriture attachée : italique monoligne à la plume ronde (l'esquisse montre les lettres détachées ; "
         "les liaisons, posées par calt, se voient sur la police construite)", 'attachee', {},
         "des capitales cursives, une sortie et des entrées à la main de la police, relues mot par mot (liaisons.py --rythme)"),
    ]),
    'londres': ("Londres, Angleterre, époque géorgienne, victorienne ou 1916", [
        ('georgien', "contraste plus franc, axe moins incliné : la gravure du XVIIIᵉ", 'serif-texte', {'biais': 7.0, 'hair_k': 0.16, 'xh': 450},
         "empattements plus fins et plus plats, gouttes rondes, capitales larges"),
        ('victorien', "contraste fort, gouttes lourdes : les affiches victoriennes", 'serif', {'hair_k': 0.02, 'ball_k': 0.5, 'xh': 520},
         "contraste massif en gras (fat face), capitales larges"),
        ('metro-1916', "linéale aux ronds pleins, l à pied : le métro de 1916", 'sans', {'squareness': 0.5523, 'xh': 480, 'l': 'pied'},
         "proportions romaines, point du i et du j en losange"),
    ]),
    'japon': ("Japon, sushi, culture japonaise", [
        ('pinceau', "attaque appuyée, tête en biais, barres qui montent", 'pinceau', {'head': 32, 'rise': 8},
         "pied des fûts en biais (tome), crochets qui se relèvent (hane) ; une sortie balayée dosée, pas sur toutes les jambes"),
        ('imprimerie', "horizontales fines, verticales pleines", 'pinceau', {'h_ratio': 0.35, 'rise': 2},
         "écailles triangulaires au bout des horizontales (logique des caractères d'imprimerie)"),
        ('bec', "bec plat presque à plat : pleins verticaux, déliés horizontaux", 'calame', {'nib_angle': 15, 'nib_flat': 0.25},
         "attaques carrées du bec, angles nets"),
        ('trait-sobre', "trait constant, ronds carrés, très lisible", 'course', {'roundness': 0.8, 'cut_angle': 0},
         "un détail en écaille sur les barres, angles droits"),
    ]),
    'enfance': ("enfance, jeu, ludique, famille", [
        ('ronde', "ronde, large, a à un étage", 'sans', {'squareness': 0.5523, 'xh': 540, 'a': 'un-etage'},
         "bouts ronds, points ronds généreux"),
        ('pinceau-gai', "pinceau souple, barres qui montent", 'pinceau', {'rise': 12, 'roundness': 0.56},
         "bouts arrondis, crochets qui rebondissent"),
        ('carree', "ronds carrés, solide", 'course', {'roundness': 0.82, 'width': 1.12},
         "bouts ronds sur une charpente carrée"),
    ]),
    'institution': ("institution, finance, juridique, santé", [
        ('lineale', "linéale calme, régulière", 'sans', {'squareness': 0.58, 'xh': 510},
         "chiffres alignés, l à pied, détails discrets"),
        ('technique', "ronds carrés, sérieux, lisible", 'course', {'cut_angle': 0},
         "coupes droites, chiffres alignés"),
        ('serif-edition', "sérif de texte sobre, contraste modéré, axe à peine oblique", 'serif-texte', {'biais': 8.0, 'xh': 460},
         "détails discrets : la tête des fûts, la goutte, la queue du Q (les elzéviriens sont déjà dans la base)"),
    ]),
}


def _valeur(v):
    try: return json.loads(v)
    except ValueError: return v


def directions(args):
    """Les directions demandées : un univers entier, univers:direction, ou nom=base:clé=valeur,…"""
    out = []
    for a in args:
        if '=' in a.split(':')[0]:
            nom, reste = a.split('=', 1); base, _, kv = reste.partition(':')
            if base not in BASES: sys.exit(f"base inconnue : {base} ({', '.join(BASES)})")
            reg = {k: _valeur(v) for k, v in (p.split('=', 1) for p in kv.split(',') if p)}
            out.append((nom, 'sur mesure', base, reg, ''))
        elif a in BASES:
            out.append((a, 'la base telle quelle', a, {}, ''))
        else:
            u, _, d = a.partition(':')
            if u not in UNIVERS: sys.exit(f"univers inconnu : {u} ({', '.join(UNIVERS)}) ; ou direction sur mesure : nom=base:clé=valeur")
            ds = [x for x in UNIVERS[u][1] if not d or x[0] == d]
            if not ds: sys.exit(f"{u} n'a pas de direction « {d} » : {', '.join(x[0] for x in UNIVERS[u][1])}")
            out += ds
    return out


def style(nom, base, reg):
    """Le style de la base, avec les réglages et les variantes de la direction."""
    from style import charger
    import build as B
    P = copy.deepcopy(charger(os.path.join(ICI, BASES[base])))
    var = set(getattr(B.recipes(P), 'VARIANTES', {}))
    P['family'] = nom; P['variantes'] = dict(P.get('variantes', {}))
    for k, v in reg.items():
        if k == 'pente': continue
        if k in var: P['variantes'][k] = v
        elif k in P or len(k) > 2: P[k] = v
        else: sys.exit(f"{nom} : « {k} » n'est ni un réglage ni une lettre à variantes de la base {base}")
    return P


def planche(sortie, texte, ds):
    from planche_variantes import Fonte, SS
    try:
        lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
        sous = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
    except OSError:
        lab = sous = ImageFont.load_default()
    blocs = []; etiquettes = []
    for i, (nom, quoi, base, reg, sig) in enumerate(ds):
        P = style(nom, base, reg); F = None
        ws = sorted(P['weights'], key=float); w0 = str(P.get('default_wght', ws[len(ws)//2]))
        # deux graisses seulement (la graisse par défaut, la plus grasse que ces réglages supportent), et pas de pente :
        # l'esquisse se dessine vite, et la pente se montre en penchant le dessin
        for wmax in reversed(ws[ws.index(w0) if w0 in ws else 0:]):
            Q = dict(P, weights={k: P['weights'][k] for k in dict.fromkeys((w0, wmax)) if k in P['weights']},
                     default_wght=int(float(w0)), slant_max=0)
            try: F = Fonte(Q); break
            except ValueError as e: print(f"  {nom} : {e} à {wmax} — on essaie la graisse d'en dessous")
        if F is None: print(f"  {nom} : ces réglages ne se dessinent pas, direction écartée"); continue
        regl = ', '.join(f"{k} {v}" for k, v in reg.items())
        blocs.append((f"{chr(65+len(blocs))} · {nom}", f"base {base} · {quoi}" + (f"  —  {regl}" if regl else ''), sig, F,
                      tuple(sorted({int(float(w0)), int(float(wmax))})), math.tan(math.radians(-reg.get('pente', 0)))))
    s = 0.11; lh = int(1000*s*1.05); larg = 0; k = SS                    # dessin suréchantillonné, réduit à la fin
    for _, _, _, F, ws, _ in blocs:
        for w in ws: larg = max(larg, F.ligne(w, texte)[1]*s)
    W = int(max(1300, 60+larg+40)); H = 20+len(blocs)*(84+2*lh+10)
    im = Image.new('RGB', (W*k, H*k), 'white'); d = ImageDraw.Draw(im); y = 16
    for j, (titre, ss, sig, F, ws, sh) in enumerate(blocs):
        if j: d.line((30*k, (y-8)*k, (W-30)*k, (y-8)*k), fill=(225, 225, 225), width=k)
        etiquettes.append((y, titre, ss, sig)); y += 84
        for w in ws:
            yb = y+int(lh*0.8)
            items, _ = F.ligne(w, texte)
            for n, gx in items:
                outs, holes = F.forme(w, n)
                aire = lambda q: abs(sum(q[i][0]*q[(i+1) % len(q)][1]-q[(i+1) % len(q)][0]*q[i][1] for i in range(len(q))))
                for q, noir in sorted([(o, True) for o in outs]+[(h, False) for h in holes], key=lambda t: -aire(t[0])):
                    d.polygon([((30+(gx+p[0]+p[1]*sh)*s)*k, (yb-p[1]*s)*k) for p in q], fill=(18, 18, 18) if noir else 'white')
            y += lh
        y += 10
    im = im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    for y_, titre, ss, sig in etiquettes:
        d.text((30, y_), titre, font=lab, fill=(40, 40, 40)); d.text((30, y_+32), ss, font=sous, fill=(130, 130, 130))
        if sig: d.text((30, y_+54), 'à dessiner ensuite : '+sig, font=sous, fill=(176, 92, 40))
    os.makedirs(os.path.dirname(os.path.abspath(sortie)), exist_ok=True)
    im.save(sortie); print(f"nuancier -> {sortie}  ({len(blocs)} directions, chacune à sa graisse par défaut puis à la plus grasse)")


# un mot par lettre, sans AUTRE lettre à variantes : dans une colonne, seule la lettre de la ligne change de forme
MOTS = {'a': 'papa', 'g': 'gong', 'y': 'yoyo', 'l': 'lili', 'I': 'IBIS', '0': '2080', '7': '2727',
        't': 'tête', 'R': 'RÊVER', '4': '2468', '1': '2112'}


def planche_variantes(sortie, d):
    """Chaque lettre à variantes de la direction, une ligne par lettre, ses formes côte à côte (graisse par défaut)."""
    from planche_variantes import Fonte, SS
    import build as B
    nom, quoi, base, reg, sig = d
    P0 = style(nom, base, reg); V = getattr(B.recipes(P0), 'VARIANTES', {})
    w0 = str(P0.get('default_wght')); w0 = w0 if w0 in P0['weights'] else sorted(P0['weights'], key=float)[len(P0['weights'])//2]
    imposees = {k: v for k, v in reg.items() if k in V}
    lettres = [l for l in V if l not in imposees]
    colonnes = []                                  # colonne i : chaque lettre dans sa i-ème forme (au plus 3 constructions)
    for i in range(max(len(V[l]) for l in lettres)):
        P = dict(P0, weights={w0: P0['weights'][w0]}, default_wght=int(float(w0)), slant_max=0,
                 variantes=dict(P0.get('variantes', {}), **{l: list(V[l])[i] for l in lettres if i < len(V[l])}))
        colonnes.append(Fonte(P))
    try:
        lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
        sous = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    except OSError:
        lab = sous = ImageFont.load_default()
    k = SS; s = 0.12; cw, rh, x0 = 430, 190, 90
    W, H = x0+cw*len(colonnes)+20, 70+rh*len(lettres)
    im = Image.new('RGB', (W*k, H*k), 'white'); dr = ImageDraw.Draw(im); textes = []
    for r, l in enumerate(lettres):
        y = 60+r*rh
        if r: dr.line((20*k, (y-6)*k, (W-20)*k, (y-6)*k), fill=(225, 225, 225), width=k)
        textes.append(((24, y+60), l, lab, (40, 40, 40)))
        for c, F in enumerate(colonnes):
            formes = list(V[l])
            if c >= len(formes): continue
            x = x0+c*cw
            textes.append(((x, y), f"{formes[c]}" + ("  (défaut)" if c == 0 else ''), sous, (130, 130, 130)))
            dx_mot = max(120, F.ligne(int(float(w0)), l)[1]*s*1.25+24)      # le mot commence après la lettre en grand
            for txt, sc, yb, dx in ((l, s*1.25, y+150, 0), (MOTS.get(l, l), s*0.55, y+150, dx_mot)):
                items, _ = F.ligne(int(float(w0)), txt)
                for n, gx in items:
                    outs, holes = F.forme(int(float(w0)), n)
                    aire = lambda q: abs(sum(q[i][0]*q[(i+1) % len(q)][1]-q[(i+1) % len(q)][0]*q[i][1] for i in range(len(q))))
                    for q, noir in sorted([(o, True) for o in outs]+[(h, False) for h in holes], key=lambda t: -aire(t[0])):
                        dr.polygon([((x+dx+(gx+p[0])*sc)*k, (yb-p[1]*sc)*k) for p in q], fill=(18, 18, 18) if noir else 'white')
    im = im.resize((W, H), Image.LANCZOS); dr = ImageDraw.Draw(im)
    dr.text((24, 16), f"{nom} — base {base} : les formes au choix", font=lab, fill=(40, 40, 40))
    for (x, y), t, f, col in textes: dr.text((x, y), t, font=f, fill=col)
    os.makedirs(os.path.dirname(os.path.abspath(sortie)), exist_ok=True)
    im.save(sortie)
    print(f"variantes -> {sortie}  ({len(lettres)} lettres{', déjà fixées : ' + ', '.join(imposees) if imposees else ''})")
    print("Une forme voulue qui n'est pas dans la liste (un 1 sans drapeau, un drapeau courbe…) se DESSINE : c'est une"
          "\nsignature de la police, à écrire dans la fiche DA (guide 04).")


def liste(u=None):
    if u:
        if u not in UNIVERS: sys.exit(f"univers inconnu : {u} ({', '.join(UNIVERS)})")
        print(f"{u} — {UNIVERS[u][0]}\n")
        for nom, quoi, base, reg, sig in UNIVERS[u][1]:
            print(f"  {u}:{nom:15s} base {base:13s} {quoi}\n  {'':{len(u)+16}s} réglages : {', '.join(f'{k}={v}' for k, v in reg.items())}\n  {'':{len(u)+16}s} à dessiner ensuite : {sig}")
        return
    print("Univers (python3 nuancier.py <univers> pour leurs directions) :\n")
    for k, (quoi, ds) in UNIVERS.items():
        print(f"  {k:12s} {quoi} — {', '.join(x[0] for x in ds)}")
    print(__doc__.split('\n\n', 2)[2])


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'variantes':
        if len(a) != 3: sys.exit("python3 nuancier.py variantes out.png <direction>")
        planche_variantes(a[1], directions([a[2]])[0])
    elif len(a) < 3: liste(a[0] if a else None)
    else: planche(a[0], a[1], directions(a[2:]))
