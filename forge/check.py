"""check.py — contrôles automatiques. python3 check.py arpent.json

Chaque test répond à une erreur réellement rencontrée en dessinant cette famille :

  PINCEAU      (styles au pinceau) aucun trait n'est plus large que le pinceau : ni demandé par la recette, ni mesuré
               sur le dessin.
  FÛT          le fût de p et q garde sous la ligne l'épaisseur du fût de b et d : un fût porteur ne s'effile pas.
  TRAIT        (styles au pinceau qui s'y soumettent) un trait droit garde sa graisse, aucun trait ne finit en pointe,
               une fin de trait n'ondule pas.
  FIDÉLITÉ     une graisse / pente intermédiaire de la police (interpolation des masters) doit être le
               dessin que le moteur ferait directement à cet endroit. Écart mesuré point par point ; quand un
               point a seulement glissé le long de sa courbe (coin intérieur d'un trait très épais), on mesure
               la distance réelle entre les deux tracés. Alerte au-delà de 2,5 unités.
  STRUCTURE    mêmes contours, mêmes points, même ordre dans tous les masters (par construction ; vérifié).
  SAUT         un trait à largeur variable (plume à pression) passe d'une largeur à l'autre sans marche (règle 65).
  BOUT CACHÉ   un trait qui en rejoint un autre : les deux coins de son bout doivent être DANS l'encre des
               autres traits (sinon : trait « pas vraiment rattaché » ou petit carré qui dépasse).
  POINTE       le bord d'un trait courbe ne se replie jamais sur lui-même : dans un virage plus serré que la
               plume, le moteur dessine un coin net (comme une vraie plume), pas une boucle qui dépasse.
  MORCEAUX     le nombre de morceaux d'encre et de contre-formes fermées ne change pas dans tout l'espace
               (rien ne se décolle, aucun trou ne se bouche ou n'apparaît).
  CONTRE-FORME aucune contre-forme fermée plus petite que (0,55 × trait)² ; ouvertures déclarées >= 0,22 × trait.
               Un style peut être plus exigeant : "hole_min" (épaisseur d'un trou, en traits), "aperture_min"
               (ouvertures), et la liste OUVERTURES de ses recettes (côtés ouverts à mesurer : s, e, a, 3, 5...).
               C'est ce test qui fixe la graisse maximale d'un dessin.
  GOUTTE       une goutte est tangente au bord de la courbe qu'elle termine (pas d'angle : sinon elle paraît posée à
               côté), et le bout du trait est entièrement dans la goutte.
  BLANCS       M, W, m, w : les deux contre-formes sœurs gardent la même largeur à toutes les graisses (±20 %) ;
               les jambes du M gardent la même inclinaison, et leurs pieds ne rentrent jamais.
  CONTACT      aucune paire de lettres ne se touche, crénage compris (bras du f contre le point du i, accents larges,
               crochet du j...). Seuil propre au style : "kern_floor" (part du trait).
  APPROCHE     le blanc entre deux fûts (n n) ne grandit pas quand la graisse augmente (sinon les gras paraissent étirés).
  REPÈRE       haut et bas de chaque lettre/chiffre sur un repère (plat : pile dessus ; rond : dépassement).
  ÉPAISSEUR    l'anneau du o, du O et du 0 garde la même épaisseur tout autour, à toute graisse et toute pente.
  ÉQUILIBRE    0 6 8 9 O o : le sommet et le point bas sont sur le même axe (la lettre ne « tombe » pas).
  RÉFÉRENCE    si le style nomme une police de référence ("reference_ttf"), chaque lettre en a la structure :
               mêmes traits traversés, aux mêmes endroits, à plume égale et sans les ornements (voir analyse.py).
  JEU          la police a tous les caractères du jeu commun de la forge (latin de base, français, ponctuation,
               chiffres) : un caractère absent s'affiche comme un pavé noir chez celui qui l'utilise.
  FORME        chaque lettre a le nombre de morceaux d'encre et de contre-formes fermées qu'on attend d'elle (un o a un
               trou, un B deux, un n aucun, un i deux morceaux) : un signe devenu un pavé noir, une contre-forme
               bouchée, un trait décollé ne passent pas, même si la lettre est « la même à toutes les graisses ».
  POINT        le point n'est jamais plus fin que le fût (au moins 0,9 fût de large).
  FAUX POINT   aucune lettre ne porte, au pied droit, une forme de point (boule, losange) : elle se lirait « t. ».
  SERRÉ        pas plus de 5 % des paires de minuscules à moins d'un tiers de fût de blanc au plus près : sinon, de loin
               ou en petit corps, les lettres « bavent » l'une sur l'autre (surtout en gras). Hors styles à empattements.
  ESPACE       le blanc visible entre deux mots (sorties et bras compris) vaut plus de 2,1 fois le blanc entre deux fûts.
  CONFUSION    (styles qui déclarent "usage": "texte") l, I et 1 ont trois dessins distincts, 0 et O aussi.
  SIGNES       & @ % # ont le plein des lettres (au moins 0,8 fût de capitale) : un signe ne s'allège pas pour tenir en gras,
               il s'élargit. Tirets, + = − /, guillemets, degré et accents : au moins "signes_trait" (0,6) fût (règle 52).
  CHIFFRES     (styles qui déclarent "tabular_figures": true) les dix chiffres ont la même chasse et ne sont pas crénés.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import json, math, os, sys
from style import charger
import pathops
from fontTools.pens.recordingPen import RecordingPen
from pen import flat, area, dist, sub, add, mul, unit, dot
import build as B


# FORME : (morceaux possibles, contre-formes fermées possibles) pour les glyphes dont la forme ne se
# discute pas. g, 0, 4, Q et € admettent plusieurs dessins (g à deux étages, zéro barré ou pointé, 4 ouvert...).
un, zero_ = {1}, {0}
FORME = {n: (un, {1}) for n in 'A D O P R a b d e o p q six nine degree OE'.split()}
FORME.update({n: (un, {2}) for n in 'B eight oe'.split()})
FORME.update({n: (un, zero_) for n in ('C E F G H I J K L M N S T U V W X Y Z c f h k l m n r s t u v w x y z dotlessi one two '
                                       'three five seven period comma hyphen endash emdash slash plus parenleft parenright '
                                       'quotesingle quoteleft quoteright periodcentered').split()})
FORME.update({n: ({2}, zero_) for n in 'i j colon semicolon exclam question dieresis quotedbl quotedblleft quotedblright equal guillemotleft guillemotright'.split()})
FORME.update({'g': (un, {1, 2}), 'zero': ({1, 2}, {1, 2}), 'four': (un, {0, 1}), 'Q': (un, {1, 2}), 'Euro': (un, {0, 1, 2})})
# Les signes des noms et des prix : % a trois morceaux et deux petits zéros ; # ferme un carreau ; @ ferme l'œil de son a
# (deux contre-formes si son grand tour se referme) ; & ferme sa boucle et sa panse (trois si le bras ferme un triangle).
import signes_plus as _SP                          # les signes ajoutés par le moteur (signes_plus.py)
FORME.update(_SP.FORMES)
FORME.update({'percent': ({3}, {2}), 'numbersign': (un, {1}), 'multiply': (un, zero_), 'at': (un, {1, 2}), 'ampersand': (un, {2, 3})})
# Ligatures à barre commune et variantes contextuelles (guide 10) : la barre tient toutes les lettres en UN morceau,
# sans rien fermer (le pied d'un t ne rejoint pas le fût suivant, le bras d'un f non plus) ; devant un i, son point
# reste à part. Une variante a la forme de sa lettre.
FORME.update({n: (un, zero_) for n in 't_t f_f f_t t_f t_t_t t_t_f f_t_t f_t_f f_f_t f_f_f r.rond'.split()})
FORME.update({n: ({2}, zero_) for n in 'f_i f_f_i'.split()})


# OUVERTURES : les lettres et les chiffres dont un côté est ouvert, et où mesurer leur ouverture — 'g' / 'd' près du bord
# gauche / droit, 'm' au milieu (la fente entre deux horizontales : le cou du 5, la gorge du a, la bouche du e). Un
# module de recettes peut donner sa propre table (OUVERTURES = {...}) ; sinon celle-ci vaut pour toutes les bases.
# Retour d'usage : le 5 d'une base gardait 20 u de blanc entre son drapeau et sa panse au plus gras, pour un trait de
# 130 — la table n'existait que pour une base, et personne ne mesurait ce blanc-là dans les autres.
OUVERTURES = {'a': 'gm', 'e': 'dm', 's': 'gdm', 'c': 'd', 'g': 'm', 'S': 'gdm', 'C': 'd', 'G': 'dm', 'two': 'g', 'three': 'gm',
              'five': 'gdm', 'six': 'dm', 'nine': 'gm'}


def dans_la_pente(P, polys):
    """Une pente de DESSIN (« inclinaison » : une italique, une écriture penchée) : les ouvertures se mesurent dans
    l'espace droit du dessin, la colonne suit la pente de la lettre. Penchée, une colonne verticale à 12 % ou 88 % de
    la largeur ne traverse plus le haut ET le bas de la lettre (ils ne sont plus l'un au-dessus de l'autre) : elle ne
    voit pas l'ouverture du c, du s, du 2, ou tombe dans l'angle rentrant sous la barre du G. Sans pente de dessin,
    rien ne change."""
    t = math.tan(math.radians(P.get('inclinaison', 0.0)))
    return polys if not t else [[(p[0]-p[1]*t, p[1]) for p in q] for q in polys]


# JEU : les caractères que toute police de la forge doit avoir (ceux des six bases).
JEU = ('!"#%&\'()+,-./0123456789:;=?@ABCDEFGHIJKLMNOPQRSTUVWXYZ`abcdefghijklmnopqrstuvwxyz¨«°´·¸»ÀÁÂÄÇÈÉÊËÌÍÎÏÓÔÖ×ÙÚÛÜ'
       'àáâäçèéêëìíîïóôöùúûüÿıŒœŸˆ–—‘’“”€−')


def interp_cs(a, b, t):
    L = lambda p, q: (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t)
    return [(L(sa, sb), [tuple([x[0]]+[L(p, q) for p, q in zip(x[1:], y[1:])]) for x, y in zip(ga, gb)])
            for (sa, ga), (sb, gb) in zip(a, b)]


def all_pts(cs):
    return [p for s, g in cs for p in [s]+[q for x in g for q in x[1:]]]


def formes_du_style(P):
    """La table FORME, ajustée aux options du style : avec "boucles" (base attachée), les hampes b h k l ont une
    contre-forme de plus — leur boucle."""
    if not P.get('boucles'): return FORME
    f = dict(FORME)
    for n_ in 'h k l'.split(): f[n_] = ({1}, {1})
    f['b'] = ({1}, {2})
    return f


def union(cs, n=10):
    """Vraie forme d'un glyphe (contours superposés fusionnés) : (morceaux, trous) en listes de points."""
    path = pathops.Path()
    for c in cs:
        pts = flat(c, n)
        path.moveTo(*pts[0])
        for p in pts[1:]: path.lineTo(*p)
        path.close()
    path.fillType = pathops.FillType.WINDING
    res = pathops.simplify(path, fix_winding=True)
    rec = RecordingPen(); res.draw(rec)
    conts, cur = [], []
    for op, args in rec.value:
        if op in ('moveTo', 'lineTo'): cur.append(args[0])
        elif op in ('closePath', 'endPath'):
            if len(cur) > 2: conts.append(cur)
            cur = []
    if not conts: return [], []
    sgn = 1 if area(max(conts, key=lambda c: abs(area(c)))) > 0 else -1
    return [c for c in conts if area(c)*sgn > 0], [c for c in conts if area(c)*sgn < 0]


def winding(p, polys):
    """Nombre d'enroulement de p par rapport à une liste de polygones (encre si ≠ 0)."""
    wn = 0
    for pts in polys:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]+pts[:1]):
            if y0 <= p[1]:
                if y1 > p[1] and (x1-x0)*(p[1]-y0)-(p[0]-x0)*(y1-y0) > 0: wn += 1
            elif y1 <= p[1] and (x1-x0)*(p[1]-y0)-(p[0]-x0)*(y1-y0) < 0: wn -= 1
    return wn


def seg_d(p, a, b):
    ab = sub(b, a); L = dot(ab, ab)
    u = max(0.0, min(1.0, dot(sub(p, a), ab)/L)) if L else 0.0
    return dist(p, add(a, mul(ab, u)))


def shape_gap(c1, c2, n=10):
    """Plus grande distance entre deux tracés (dans les deux sens) : chaque point de l'un à la ligne de l'autre."""
    p1, p2 = flat(c1, n), flat(c2, n)

    def one(a, b):
        eb = list(zip(b, b[1:]+b[:1]))
        return max(min(seg_d(p, q0, q1) for q0, q1 in eb) for p in a)
    return max(one(p1, p2), one(p2, p1))


def points_de_mesure(contour, long=30.0, pas=6.0):
    """Où mesurer l'épaisseur d'un anneau (ÉPAISSEUR, PLUME, CONTRASTE). Un contour courbe, aplati, a des côtés courts :
    un point sur deux, comme toujours. Un contour fait surtout de CÔTÉS DROITS (une lettre brisée : des traits droits
    soudés) n'a de sommets qu'aux coins, où la distance au trou n'est pas l'épaisseur d'un trait : on le mesure alors
    le long de ses côtés, coins exclus."""
    cotes = list(zip(contour, contour[1:]+contour[:1])); longs = [(a, b) for a, b in cotes if dist(a, b) > long]
    if sum(dist(a, b) for a, b in longs) < 0.5*sum(dist(a, b) for a, b in cotes): return contour[::2]
    out = []
    for a, b in longs:
        k = max(int(dist(a, b)//pas), 5)
        out += [add(a, mul(sub(b, a), (i+0.5)/k)) for i in range(k//5, k-k//5)]
    return out


def run(P, verbose=True):
    alerts = []
    ms, fins, kerns, topo, bad, raw = B.family(P)
    name_of = {(m['wght'], m['slant']): m['name'] for m in ms}
    wgs = sorted({m['wght'] for m in ms}); sls = sorted({m['slant'] for m in ms})
    rawcs = {m['name']: {n: B.contours_of(g, topo) for n, g in raw[m['name']][1].items()} for m in ms}
    names = list(rawcs[ms[0]['name']])

    # ---------------- JEU (aucun caractère du jeu commun ne manque)
    a_ = {u for d in fins[ms[0]['name']].values() for u in d['uni']}
    absents = [ch for ch in JEU if ord(ch) not in a_ and ch not in P.get('jeu_absent', '')]
    if absents:
        alerts.append(('JEU', '.notdef', '', 'caractères absents : ' + ' '.join(absents) + " — ils s'afficheront comme un pavé noir. "
                       "Dessine-les (la recette d'un signe voisin sert de modèle), ou une base de la forge les a : "
                       "python3 aide.py recette <base>.json <glyphe>"))

    # ---------------- STRUCTURE
    ref = rawcs[ms[0]['name']]
    for m in ms[1:]:
        for n in names:
            if [[x[0] for x in g] for _, g in rawcs[m['name']][n]] != [[x[0] for x in g] for _, g in ref[n]]:
                alerts.append(('STRUCTURE', n, m['name'], 'points différents'))
    for n in set(bad):
        alerts.append(('SOUDURE', n, '', 'traits droits laissés superposés (topologie changeante)'))

    def at(wght, slant, n):
        """Contours interpolés comme le fera la police (linéaire par morceaux en graisse, linéaire en pente)."""
        lo = max(w for w in wgs if w <= wght); hi = min(w for w in wgs if w >= wght)
        tw = 0 if hi == lo else (wght-lo)/(hi-lo)
        def row(s): return interp_cs(rawcs[name_of[(lo, s)]][n], rawcs[name_of[(hi, s)]][n], tw)
        if len(sls) == 1 or slant == 0: return row(sls[0])
        slo = max(s_ for s_ in sls if s_ <= slant); shi = min(s_ for s_ in sls if s_ >= slant)   # linéaire par morceaux
        return row(slo) if shi == slo else interp_cs(row(slo), row(shi), (slant-slo)/(shi-slo))

    # ---------------- FIDÉLITÉ
    worst = {}
    mids = sorted({(a_+b_)/2 for a_, b_ in zip(sls, sls[1:])})     # entre deux masters de pente : là où l'écart est le plus grand
    samples = [(w, s) for w in range(wgs[0], wgs[-1]+1, 50) for s in ([0.0]+mids+[sls[-1]] if len(sls) > 1 else [0.0])]
    direct = {}
    for w, s in samples:
        C, gl = B.raw_master(P, B.stroke_at(P, w), s)
        direct[(w, s)] = (C, gl)
        for n in names:
            d = 0.0
            for c1, c2 in zip(B.contours_of(gl[n], topo), at(w, s, n)):
                p1, p2 = flat(c1, 6), flat(c2, 6)                               # la FORME (courbes échantillonnées),
                e = max(dist(p, q) for p, q in zip(p1, p2))                     # pas les poignées
                if e > 2.5: e = shape_gap(c1, c2)       # mêmes points au même rang trop loin : mesurer la vraie
                d = max(d, e)                           # distance entre les deux tracés (un point peut glisser
            if d > worst.get(n, (0,))[0]: worst[n] = (d, w, s)                  # le long de sa courbe sans la déformer)
    for n, (d, w, s) in worst.items():
        if d > 2.5: alerts.append(('FIDÉLITÉ', n, f'{w}/{-s:g}', f'écart {d:.1f} u entre la police et le dessin direct'))
    fid = sorted(worst.items(), key=lambda kv: -kv[1][0])

    # ---------------- SAUT (règle 65 : une largeur passe à une autre sans saut). Un trait à largeur variable (la plume
    # à pression de la base attachée garde ses largeurs le long du trait : g.largeurs) ne change pas de largeur plus vite
    # que "saut_max" (2 par défaut : la largeur gagne au plus 2 u par unité de longueur — chaque bord, 45°).
    for (w, s), (C, gl) in direct.items():
        for n, g in gl.items():
            pire = 0.0; ou = None
            for pts, ws in getattr(g, 'largeurs', []):
                for i in range(len(ws)-1):
                    ds = dist(pts[i], pts[i+1])
                    if ds > 0.5 and abs(ws[i+1]-ws[i])/ds > pire: pire, ou = abs(ws[i+1]-ws[i])/ds, pts[i]
            if pire > P.get('saut_max', 2.0):
                alerts.append(('SAUT', n, f'{w}/{-s:g}', f'la largeur saute de {pire:.1f} u par unité de longueur près de '
                               f'({ou[0]:.0f}, {ou[1]:.0f}) : une marche sur le bord (lisser la pression : "pression_douceur")'))

    # ---------------- BOUT CACHÉ (sur le dessin direct, partout dans l'espace)
    for (w, s), (C, gl) in direct.items():
        for n, g in gl.items():
            for i, (kind, shape, ends) in enumerate(g.parts):
                if not ends: continue
                others = []
                for j, (k2, sh2, _) in enumerate(g.parts):
                    if j == i: continue
                    others += [sh2] if k2 == 'poly' else [flat(c, 10) for c in sh2]
                for a, b in ends:
                    mid = mul(add(a, b), 0.5)
                    for q in (add(a, mul(unit(sub(mid, a)), 1.5)), mid, add(b, mul(unit(sub(mid, b)), 1.5))):
                        if winding(q, others) == 0:
                            alerts.append(('BOUT CACHÉ', n, f'{w}/{-s:g}', f'un bout de trait sort de l\'encre en ({q[0]:.0f},{q[1]:.0f})'))
                            break

    # ---------------- POINTE (bord d'un trait courbe replié : petite pointe dans une contre-forme)
    brush = bool(P.get('smooth_handles'))
    for (w, s), (C, gl) in direct.items():
        for n, g in gl.items():
            for start, segs in g.curves:
                cur = start
                for sg in segs:
                    if sg[0] == 'c':
                        c1, c2, p3 = sg[1:]; d0, d3 = sub(c1, cur), sub(p3, c2)
                        a, b = math.hypot(*d0), math.hypot(*d3)
                        if brush:
                            # Pinceau : le long d'une pointe effilée une poignée peut dépasser le croisement des tangentes
                            # sans que rien ne se voie (un S très plat). On cherche donc le vrai repli : la direction du
                            # bord qui fait demi-tour (elle tourne bien plus au total que du début à la fin).
                            Pc = (cur, c1, c2, p3); tot = net = 0.0; prev = None
                            for i_ in range(25):
                                t_ = i_/24.0; u_ = 1-t_
                                dx = 3*(u_*u_*(c1[0]-cur[0])+2*u_*t_*(c2[0]-c1[0])+t_*t_*(p3[0]-c2[0]))
                                dy = 3*(u_*u_*(c1[1]-cur[1])+2*u_*t_*(c2[1]-c1[1])+t_*t_*(p3[1]-c2[1]))
                                if math.hypot(dx, dy) < 1e-6: continue
                                th_ = math.atan2(dy, dx)
                                if prev is not None:
                                    dth = (th_-prev+math.pi) % (2*math.pi)-math.pi; tot += abs(dth); net += dth
                                prev = th_
                            if math.degrees(tot-abs(net)) > 50 and math.hypot(p3[0]-cur[0], p3[1]-cur[1]) > 4:
                                alerts.append(('POINTE', n, f'{w}/{-s:g}', f'le bord d\'un trait courbe fait demi-tour vers ({p3[0]:.0f},{p3[1]:.0f})'))
                        elif a > 1e-6 and b > 1e-6:
                            u0, u3 = unit(d0), unit(d3); den = u0[0]*u3[1]-u0[1]*u3[0]; ch = sub(p3, cur)
                            if abs(den) > 1e-6:
                                la = (ch[0]*u3[1]-ch[1]*u3[0])/den; lb = (u0[0]*ch[1]-u0[1]*ch[0])/den
                                if la > 0 and lb > 0 and (a > la+1.0 or b > lb+1.0):
                                    alerts.append(('POINTE', n, f'{w}/{-s:g}', f'le bord d\'un trait courbe se replie en ({p3[0]:.0f},{p3[1]:.0f})'))
                    cur = sg[-1]

    # ---------------- PINCEAU (aucun trait plus large que le pinceau)
    # Un pinceau a une largeur : la pleine pression la donne, rien ne la dépasse. On vérifie la recette (elle ne demande
    # jamais plus) ET le dessin (la largeur réelle de chaque trait, mesurée en travers du geste : gestes.largeur).
    brush_line = None
    if any(getattr(C, 'wmax', None) for C, gl in direct.values()):
        worst = (0.0, '', 0)
        for (w, s), (C, gl) in direct.items():
            for n in sorted(set(C.brush_asked)):
                alerts.append(('PINCEAU', n, f'{w}', f'la recette demande plus que la largeur du pinceau ({C.wmax:.0f} u) : rabotée'))
            for n, v in C.brush_over:
                alerts.append(('PINCEAU', n, f'{w}', f'trait de {v:.0f} u, plus large que le pinceau ({C.wmax:.0f} u)'))
            if C.brush_seen[0]/C.wmax > worst[0]: worst = (C.brush_seen[0]/C.wmax, C.brush_seen[1], w)
        brush_line = f"pinceau — trait le plus large : {worst[0]:.3f} × la largeur du pinceau ({worst[1]}, graisse {worst[2]})"

    # ---------------- TRAIT (équilibre d'un trait : pas de moitié grasse et moitié maigre, pas de pointe, pas d'ondulation)
    # Retour d'usage sur Encre : un trait droit qui s'effile, une fin en pointe ou une fin qui repart dans l'autre sens
    # déséquilibrent la lettre. La variation de graisse vient du RÔLE du trait (plein, horizontale, montée) et des
    # courbes — pas d'un effilement le long d'un axe. Le style s'y soumet avec "trait_rules": true.
    for (w, s), (C, gl) in direct.items():
        for n, msg in getattr(C, 'trait_bad', []):
            alerts.append(('TRAIT', n, f'{w}', msg))

    # ---------------- MORCEAUX, CONTRE-FORME
    base = {}
    forme = formes_du_style(P)
    if getattr(B.recipes(P), 'FORME_ATTENDUE', None):   # une base qui attend une autre forme d'une lettre (recettes : FORME_ATTENDUE)
        forme = dict(forme); forme.update(B.recipes(P).FORME_ATTENDUE)
    hole_min = P.get('hole_min', 0.0); ap_min = P.get('aperture_min', 0.22)     # seuils propres au style
    OUV = getattr(B.recipes(P), 'OUVERTURES', OUVERTURES)                               # {lettre: côtés ouverts 'g' / 'd'}
    for w, s in samples:
        wst = B.stroke_at(P, w)
        C, gl = direct[(w, s)]
        for n in names:
            outs, holes = union(at(w, s, n))
            key = (len(outs), len(holes))
            if s == 0 and n in forme and n not in P.get('formes_voulues', {}) and (key[0] not in forme[n][0] or key[1] not in forme[n][1]):
                dit = lambda e: ' ou '.join(str(v) for v in sorted(e))
                alerts.append(('FORME', n, f'{w}', f'{key[0]} morceau(x) d\'encre et {key[1]} contre-forme(s) fermée(s) ; on attend '
                               f'{dit(forme[n][0])} morceau(x) et {dit(forme[n][1])} contre-forme(s) : un trou bouché, un trait décollé ou un signe cassé (si c\'est voulu — barre interrompue, o ouvert — déclare-le dans le style : "formes_voulues": {{"' + n + '": "la raison"}})'))
            if n not in base: base[n] = (key, w, s)
            elif key != base[n][0]:
                alerts.append(('MORCEAUX', n, f'{w}/{-s:g}', f'{key[0]} morceaux, {key[1]} trous (au lieu de {base[n][0][0]}, {base[n][0][1]})'))
            ww = wst*(P.get('cap_ratio', 1.08) if gl[n].case in ('uc', 'fig') else 1.0)
            for h in holes:
                if abs(area(h)) < (0.55*ww)**2:
                    alerts.append(('CONTRE-FORME', n, f'{w}/{-s:g}', f'trou de {abs(area(h)):.0f} u² pour un trait de {ww:.0f} u'))
                elif hole_min:                                # une fente : assez d'aire, mais trop mince
                    hx = [p[0] for p in h]; hy = [p[1] for p in h]
                    th = abs(area(h))/max(max(hx)-min(hx), max(hy)-min(hy))
                    if th < hole_min*ww:
                        alerts.append(('CONTRE-FORME', n, f'{w}/{-s:g}', f'trou épais de {th:.0f} u seulement pour un trait de {ww:.0f} u'))
            if s == 0 and n in OUV:                           # ouvertures sur les côtés (s, e, a, 3, 5...) : pas de fente non plus
                import analyse as A
                polys = dans_la_pente(P, [flat(c_, 10) for c_ in at(w, s, n)])
                xs_ = [p[0] for q in polys for p in q]; x0_, x1_ = getattr(gl[n], 'corps_x', (min(xs_), max(xs_)))   # sans empattements
                for side in OUV[n]:                           # 'g' / 'd' : près du bord ; 'm' : au milieu (fente entre deux
                    col = A.runs(polys, x0_+{'g': 0.12, 'd': 0.88, 'm': 0.5}[side]*(x1_-x0_), 0)   # horizontales : 6, 9, a, e, g)
                    gaps = [b_[0]-a_[1] for a_, b_ in zip(col, col[1:])]
                    if gaps and min(gaps) < ap_min*ww:
                        alerts.append(('CONTRE-FORME', n, f'{w}/{-s:g}', f'ouverture de {min(gaps):.0f} u pour un trait de {ww:.0f} u'))
        for k, v in getattr(C, 'apertures', {}).items():
            if v < ap_min*C.w:
                alerts.append(('CONTRE-FORME', k, f'{w}/{-s:g}', f'ouverture de {v:.0f} u pour un trait de {C.w:.0f} u'))

    # ---------------- GOUTTE (la goutte prolonge le bord de la courbe : tangente, sans cassure)
    for (w, s), (C, gl) in direct.items():
        for n, g in gl.items():
            for b_ in getattr(g, 'balls', []):
                rad = unit(sub(b_['Po'], b_['c']))
                ang = math.degrees(math.asin(min(1.0, abs(dot(rad, b_['T'])))))
                if ang > 2.0:
                    alerts.append(('GOUTTE', n, f'{w}/{-s:g}', f'la goutte fait un angle de {ang:.0f}° avec le bord de la courbe (elle paraît posée à côté)'))
                if dist(b_['Pi'], b_['c']) > b_['r']-0.5:
                    alerts.append(('GOUTTE', n, f'{w}/{-s:g}', 'le bout du trait dépasse de la goutte'))

    # ---------------- BLANCS JUMEAUX (M, W, m, w : deux contre-formes sœurs gardent la même largeur ; jambes du M stables)
    import analyse as A_
    twins = {'M': 0.14, 'W': 0.86, 'm': 0.30, 'w': 0.86}        # hauteur de la mesure, en part de la hauteur de la lettre
    # Une pente de dessin (« inclinaison ») est déduite de l'inclinaison des jambes du M.
    incl = P.get('inclinaison', 0.0)
    lean = {}
    for w, s in samples:
        if s != 0: continue
        for n, frac in twins.items():
            if n not in names: continue
            polys = [flat(c_, 10) for c_ in at(w, s, n)]
            Hh = P['cap'] if n.isupper() else P['xh']
            rr = A_.runs(polys, frac*Hh, 1)
            if len(rr) >= 3:
                g0, g1 = rr[1][0]-rr[0][1], rr[-1][0]-rr[-2][1]
                if min(g0, g1) < 0.80*max(g0, g1):
                    alerts.append(('BLANCS', n, f'{w}/0', f'les deux contre-formes n\'ont plus la même largeur : {g0:.0f} u à gauche, {g1:.0f} u à droite'))
            if n == 'M':
                f0, f1 = (0.30, 0.70) if P.get('nib_angle') or P.get('empattements', 'aucun') != 'aucun' else (0.12, 0.88)   # hors des tailles en biais et des dalles
                lo, hi = A_.runs(polys, f0*Hh, 1), A_.runs(polys, f1*Hh, 1)
                if lo and hi:
                    lean[w] = (math.degrees(math.atan2(hi[0][0]-lo[0][0], (f1-f0)*Hh))-incl, math.degrees(math.atan2(lo[-1][1]-hi[-1][1], (f1-f0)*Hh))+incl)
    if lean:
        ws_ = sorted(lean); a0, a1 = lean[ws_[0]], lean[ws_[-1]]
        for side, k_ in (('gauche', 0), ('droite', 1)):
            vals = [lean[w_][k_] for w_ in ws_]
            if max(vals)-min(vals) > 1.0 or min(vals) < -0.3:
                alerts.append(('BLANCS', 'M', f'{ws_[-1]}/0', f'la jambe {side} change d\'inclinaison avec la graisse ({min(vals):+.1f}° à {max(vals):+.1f}° ; négatif = le pied rentre)'))

    # ---------------- FÛT (un fût porteur garde sa matière jusqu'au bout)
    # Règle de lisibilité : le fût de p et de q ne s'effile pas sous la ligne ; au milieu de la descendante il fait
    # la même épaisseur que le fût de b et de d au milieu de l'ascendante. (L'« aiguille » du pinceau le réduisait à
    # un quart : la lettre perdait sa colonne. Les pointes sont pour les fins de traits, pas pour les fûts.)
    if all(n in names for n in 'bdpq'):
        y_up, y_dn = (P['xh']+P['asc'])/2.0, P['dsc']/2.0
        for w, s in samples:
            if s != 0: continue
            run = lambda n, y: max((b_-a_ for a_, b_ in A_.runs([flat(c_, 10) for c_ in at(w, s, n)], y, 1)), default=0.0)
            ref = (run('b', y_up)+run('d', y_up))/2.0
            for n in 'pq':
                v = run(n, y_dn)
                if ref > 0 and v < 0.85*ref:
                    alerts.append(('FÛT', n, f'{w}', f'fût de {v:.0f} u au milieu de la descendante (celui de b, d : {ref:.0f} u) : il s\'effile'))

    # ---------------- POINT (le point n'est jamais plus fin que le fût) et CONFUSION (police de texte : l, I, 1 ; 0, O)
    def _polys(w, s, n): return [flat(c_, 10) for c_ in at(w, s, n)]
    def _larg(w, s, n):
        xs_ = [p[0] for q in _polys(w, s, n) for p in q]
        return max(xs_)-min(xs_) if xs_ else 0.0
    for w, s in samples:
        if s != 0: continue
        if 'l' in names and 'period' in names:
            fut = max((b_-a_ for a_, b_ in A_.runs(_polys(w, s, 'l'), P['xh']/2.0, 1)), default=0.0); pt = _larg(w, s, 'period')
            if fut > 0 and pt < 0.9*fut:
                alerts.append(('POINT', 'period', f'{w}', f'point large de {pt:.0f} u pour un fût de {fut:.0f} u : le point est plus fin que le fût'))
        if P.get('usage') == 'texte' and all(n in names for n in ('l', 'I', 'one', 'O', 'zero')):
            # silhouette d'un fût : ce qui dépasse du fût, à gauche et à droite, en tête et au pied (en épaisseurs de fût).
            # Deux lettres se confondent si aucun de ces quatre débords ne les sépare d'au moins un quart de fût.
            def _debords(n):
                polys = _polys(w, s, n); ys_ = [p[1] for q in polys for p in q]; y0_, y1_ = min(ys_), max(ys_); H_ = y1_-y0_
                mil = max(A_.runs(polys, y0_+0.5*H_, 1), key=lambda r_: r_[1]-r_[0], default=None)
                if not mil: return None
                ft = max(mil[1]-mil[0], 1.0); out_ = []
                for za, zb in ((0.66, 0.99), (0.01, 0.14)):          # la tête : tout le tiers haut (le drapeau du 1 descend)
                    rs = [r_ for k_ in range(9) for r_ in A_.runs(polys, y0_+(za+(zb-za)*k_/8.0)*H_, 1)]
                    out_ += [(mil[0]-min(r_[0] for r_ in rs))/ft, (max(r_[1] for r_ in rs)-mil[1])/ft] if rs else [0.0, 0.0]
                return out_
            sil = {n: _debords(n) for n in ('l', 'I', 'one')}
            proche = lambda a_, b_: sil[a_] and sil[b_] and max(abs(x_-y_) for x_, y_ in zip(sil[a_], sil[b_])) < 0.25
            if proche('l', 'I'):
                alerts.append(('CONFUSION', 'l', f'{w}', 'l et I ont la même silhouette (même tête, même pied) : donne un pied ou une tête au l, ou des empattements au I'))
            for autre in ('l', 'I'):
                if proche('one', autre):
                    alerts.append(('CONFUSION', 'one', f'{w}', f'le 1 a la silhouette du {autre} : donne-lui un drapeau net (et, si le I a des empattements, pas de pied au 1)')); break
            wo, w0 = _larg(w, s, 'O'), _larg(w, s, 'zero')
            ko = len(union(at(w, s, 'zero'))[1])+len(union(at(w, s, 'zero'))[0])
            if w0 > 0.93*wo and ko <= 2:
                alerts.append(('CONFUSION', 'zero', f'{w}', f'0 et O ont presque la même largeur ({w0:.0f} et {wo:.0f} u) : un zéro plus étroit, barré ou pointé'))

    # ---------------- SIGNES (les signes des noms et des prix ont le trait des lettres : c'est leur largeur qui s'adapte)
    def _plein(w, s, n, centile=85, pas=2.0):
        """Le plein d'un glyphe : l'épaisseur de ses traits les plus pleins. On peint le glyphe (1 pixel = `pas` unités) ;
        l'épaisseur en un point est la plus courte des quatre cordes d'encre qui y passent (horizontale, verticale, les
        deux diagonales) ; le plein est le 85e centile de cette épaisseur sur toute l'encre : un délié ne le déplace pas
        (c'est l'encre qui vote, pas la longueur du trait). Pour le fût de référence (H), on prend la MÉDIANE : en gras,
        les deux carrés où sa barre rencontre ses fûts pèsent plus de 15 % de l'encre et gonfleraient la mesure."""
        import numpy as np
        from PIL import Image, ImageDraw
        outs, holes = union(at(w, s, n), 16)
        pts = [p for q in outs for p in q]
        if not pts: return 0.0
        x0, y0 = min(p[0] for p in pts)-pas, min(p[1] for p in pts)-pas
        Wp, Hp = int((max(p[0] for p in pts)-x0)/pas)+3, int((max(p[1] for p in pts)-y0)/pas)+3
        im = Image.new('L', (Wp, Hp), 0); dr = ImageDraw.Draw(im)
        aire = lambda q: abs(sum(q[i][0]*q[(i+1) % len(q)][1]-q[(i+1) % len(q)][0]*q[i][1] for i in range(len(q))))
        for q, noir in sorted([(o, 1) for o in outs]+[(h, 0) for h in holes], key=lambda t: -aire(t[0])):
            dr.polygon([((p[0]-x0)/pas, (p[1]-y0)/pas) for p in q], fill=noir)
        A = np.array(im, dtype=bool)

        def cordes(M):                                             # longueur de la suite d'encre qui passe en chaque pixel, ligne par ligne
            out = np.zeros(M.shape, np.float32)
            for i in range(M.shape[0]):
                d = np.diff(np.concatenate(([0], M[i].astype(np.int8), [0])))
                for a_, b_ in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)): out[i, a_:b_] = b_-a_
            return out

        def biais(M, sens):                                        # la même chose le long d'une diagonale : on cisaille, on mesure, on recale
            h_, w_ = M.shape; S = np.zeros((h_, w_+h_), bool); idx = np.arange(h_) if sens > 0 else np.arange(h_)[::-1]
            for i in range(h_): S[i, idx[i]:idx[i]+w_] = M[i]
            Cc = cordes(S.T).T; out = np.zeros(M.shape, np.float32)
            for i in range(h_): out[i] = Cc[i, idx[i]:idx[i]+w_]
            return out*math.sqrt(2.0)
        ep = np.minimum(np.minimum(cordes(A), cordes(A.T).T), np.minimum(biais(A, 1), biais(A, -1)))
        return float(np.percentile(ep[A], centile))*pas if A.any() else 0.0
    # Chasse fixe : un signe ne peut plus s'élargir, il s'allège (polices de code de référence, en gras : % 0,72 du fût
    # de H, # 0,70, @ 0,85 dans JetBrains Mono ; % 0,63, @ 0,70 dans DejaVu Sans Mono) — seuil 0,70 (opt_chasse_fixe.py).
    seuil_signes = 0.70 if P.get('chasse_fixe') else 0.80
    # Les autres signes et les accents (règle 52, retour d'usage : « les symboles spéciaux et les accents ont parfois des
    # épaisseurs disproportionnées par rapport aux épaisseurs utilisées dans la police ») : leur plein ne tombe pas sous
    # "signes_trait" (0,6 par défaut) fois le fût de leur casse — un guillemet de 0,3 fût, un circonflexe de 0,4 en gras
    # disparaissaient à côté des lettres. Une police dont la plume fait des signes plus légers le déclare (Encre : ses
    # horizontales valent 0,6 fût ; Roseau : l'aigu est un délié du bec).
    seuil_autres = P.get('signes_trait', 0.6)
    autres = ('hyphen plus equal minus slash guillemotleft guillemotright degree acute grave circumflex dieresis cedilla '
              'acute.case grave.case circumflex.case dieresis.case').split()
    for w, s in samples:
        if s != 0 or 'H' not in names: continue
        ref_ = _plein(w, s, 'H', 50)
        for n in ('ampersand', 'at', 'percent', 'numbersign'):
            if n in names and ref_ > 0:
                t_ = _plein(w, s, n)
                if 0 < t_ < seuil_signes*ref_:
                    alerts.append(('SIGNES', n, f'{w}', f'plein de {t_:.0f} u pour un fût de capitale de {ref_:.0f} u : un signe a le trait des '
                                   'lettres ; en gras, c\'est sa largeur et ses blancs qui s\'adaptent, pas son épaisseur'))
        ref_n = _plein(w, s, 'n', 50) if 'n' in names else ref_
        for n in autres:
            if n not in names or not seuil_autres: continue
            r_ = ref_ if n.endswith('.case') else ref_n
            t_ = _plein(w, s, n)
            if 0 < t_ < seuil_autres*r_:
                alerts.append(('SIGNES', n, f'{w}', f'plein de {t_:.0f} u pour un fût de {r_:.0f} u ({t_/r_:.2f}) : un signe, un accent '
                               'prend le trait des lettres — un plein ou un délié de la police, pas un trait à part (règle 52)'))

    # ---------------- FAUX POINT (une boule au pied droit d'une lettre se lit comme un point final)
    # Retour : des « ronds » au bout du t, du c, du e, du s, pris pour un défaut de rendu. C'était une signature (une
    # boule en fin de courbe), mais posée sur la ligne de base, à droite, là où tombe le point final : « t. », « c. ».
    # En petit corps on ne lit plus une terminaison, on lit de la ponctuation. Une boule a sa place en HAUT d'une lettre
    # (a, c, f, r d'un sérif) ou sous la ligne (j, y) ; en bas à droite, une courbe finit par une sortie ou une coupe.
    if 'period' in names:
        def _boite(pts):
            xs_ = [p[0] for p in pts]; ys_ = [p[1] for p in pts]
            return min(xs_), min(ys_), max(xs_), max(ys_), abs(0.5*sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1])))
        for w, s in samples:
            if s != 0: continue
            pp = max((_boite(flat(c_, 10)) for c_ in at(w, s, 'period')), key=lambda b_: b_[4], default=None)
            if not pp: continue
            dp_ = max(pp[2]-pp[0], pp[3]-pp[1]); plein = pp[4]/max((pp[2]-pp[0])*(pp[3]-pp[1]), 1.0)
            for n in names:
                if n in ('i', 'j') or n in _SP.SIGNES or len(n) > 1 and n not in FORME: continue   # (… ¡ ¿ : des points voulus ;
                #   un bout rond de crochet n'est pas une boule de lettre)
                if n not in FORME or 2 in FORME[n][0] and n not in ('zero',): continue        # lettres et chiffres d'un seul morceau
                cs_ = [flat(c_, 10) for c_ in at(w, s, n)]
                if len(cs_) < 2: continue
                xs_ = [p[0] for q in cs_ for p in q]; gx0, gx1 = min(xs_), max(xs_)
                for q in cs_:
                    x0_, y0_, x1_, y1_, a_ = _boite(q); lw, lh = x1_-x0_, y1_-y0_
                    if min(lw, lh) < 1 or not 0.75 < lw/lh < 1.33: continue
                    if not 0.6*dp_ <= max(lw, lh) <= 1.8*dp_ or abs(a_/(lw*lh)-plein) > 0.12: continue
                    cx_, cy_ = (x0_+x1_)/2, (y0_+y1_)/2
                    if -0.15*P['xh'] < cy_ < 0.30*P['xh'] and cx_ > gx0+0.6*(gx1-gx0):
                        alerts.append(('FAUX POINT', n, f'{w}', f'une forme de point (large de {max(lw, lh):.0f} u) au pied droit de la lettre, en ({cx_:.0f}, {cy_:.0f}) : '
                                       'en petit corps elle se lit comme un point final. En bas à droite, finis la courbe par une sortie ou une coupe ; '
                                       'garde les boules pour le haut des lettres')); break

    # ---------------- CONTACT et APPROCHE (masters droits : la pente ne change pas les distances rang par rang)
    import numpy as np
    kf = P.get('kern_floor', 0.0); gaps_nn = []
    lie = getattr(B.recipes(P), 'LIEES', None) or (lambda a_, b_: False)   # écriture attachée : ces paires se touchent
    # par dessin (la sortie de l'une est l'entrée de l'autre) ; joints.py vérifie qu'elles se lient sans trou ni bosse.
    for m in ms:
        if m['slant'] != 0: continue
        fin = fins[m['name']]; kern = kerns[m['wght']]
        names_ = [n for n, d in fin.items() if d['cs'] and d['case'] != 'mark']
        if P.get('tabular_figures'):                                            # CHIFFRES : même chasse, aucun crénage
            lw = {n: fin[n]['width'] for n in B.CHIFFRES if n in fin}
            if len(set(lw.values())) > 1:
                alerts.append(('CHIFFRES', 'zero', f"{m['wght']}", 'chiffres tabulaires demandés mais chasses inégales : ' + ', '.join(f'{n} {v}' for n, v in lw.items())))
            kr = [(a_, b_) for a_, b_ in kern if (a_ in B.CHIFFRES or b_ in B.CHIFFRES)
                  and fin[a_]['case'] in ('fig', 'punct') and fin[b_]['case'] in ('fig', 'punct')]
            if kr:
                alerts.append(('CHIFFRES', 'zero', f"{m['wght']}", f'chiffres tabulaires demandés mais un chiffre est créné avec un chiffre ou une ponctuation ({kr[0][0]} {kr[0][1]})'))
        prof = {n: B.profile(fin[n]['cs']) for n in names_}
        Rg = np.stack([fin[n]['width']-prof[n][1] for n in names_]); Lf = np.stack([prof[n][0] for n in names_])
        thr = 0.75*kf*m['w'] if kf else 2.0
        for i, L in enumerate(names_):
            mn = B.near_all(Rg[i], Lf, max(thr, 12.0))                          # distance en biais comprise
            for j in np.where(mn < 1e8)[0]:
                R_ = names_[j]
                if fin[L]['case'] == 'lc' and fin[R_]['case'] == 'uc' or lie(L, R_): continue
                d_ = mn[j]+kern.get((L, R_), 0)
                if d_ >= thr: continue
                # la boîte de contact dépend de ce qui se fait face : entière entre deux flancs, réduite pour un bout
                thr_ = max(thr*B.contact(Rg[i]+kern.get((L, R_), 0)+Lf[j], m['w'], P.get('kern_tip', 1.0)), 2.0) if kf else thr
                if d_ < thr_:
                    alerts.append(('CONTACT', L+' '+R_, f"{m['wght']}/0", f'les deux lettres se touchent presque : {d_:.0f} u d\'encre à encre (minimum {thr_:.0f})'))
        # SERRÉ : de loin ou en petit corps, deux lettres séparées par un blanc bien plus fin que leurs traits font une
        # seule tache. Repère relevé sur des polices de référence (blancs.py) : moins de 5 % des paires de minuscules
        # ont, au plus près, moins d'un tiers de fût de blanc. (Sérifs : deux empattements fins qui se frôlent ne font
        # pas tache ; le contrôle ne s'applique pas.)
        if not getattr(raw[m['name']][0], 'serif_out', None):
            bas = [n for n in 'abcdefghijklmnopqrstuvwxyz' if n in prof]; lim = m['w']/3.0
            Lb = np.stack([prof[n][0] for n in bas]); ser = []
            for a_ in bas:
                re_ = fin[a_]['width']-prof[a_][1]; mn = B.near_all(re_, Lb, lim+6.0)
                for j, b_ in enumerate(bas):
                    if lie(a_, b_): continue
                    k_ = kern.get((a_, b_), 0)
                    d_ = float(B.near_all(re_+k_, Lb[j:j+1], lim+6.0)[0]) if k_ else float(mn[j])
                    # un simple bout (pied de t, bras de r) peut avancer près de sa voisine ; deux flancs, non
                    if d_ < lim*B.contact(re_+k_+Lb[j], m['w'], P.get('kern_tip', 1.0)): ser.append((d_, a_+b_))
            if len(ser) > 0.05*len(bas)**2:
                ser.sort()
                alerts.append(('SERRÉ', 'n n', f"{m['wght']}/0", f"{len(ser)} paires de minuscules sur {len(bas)**2} ont moins d'un tiers de fût de blanc "
                               f"entre elles ({', '.join(f'{p_} {d_:.0f} u' for d_, p_ in ser[:4])} ; fût {m['w']:.0f} u) : de loin, elles font une "
                               "seule tache. Monte \"kern_floor\" à 0.42 (guides/07-graisses-et-approche.md)"))
        z = (B.YS >= 0.25*P['xh']) & (B.YS <= 0.6*P['xh'])                      # entre deux fûts de n, à mi-hauteur
        # ESPACE : le blanc VISIBLE entre deux mots (du dernier trait d'un mot au premier du suivant, sorties et bras
        # compris) vaut un peu plus de deux fois le blanc entre deux fûts. Relevé sur des références : 2,3 à 2,7.
        if 'space' in fin and all(n in prof for n in 'aeindtsrlpfvcmu'):
            nn_ = float(np.nanmean((fin['n']['width']-prof['n'][1]+prof['n'][0])[z])); vis = []
            Lm = np.stack([prof[n][0] for n in 'dlpfvcmu'])
            for a_ in 'aeindtsr':
                vis += list(B.near_all(fin[a_]['width']+fin['space']['width']-prof[a_][1], Lm, 60.0))
            med_ = float(np.median(vis))
            if med_ < 2.1*nn_ and med_ < 280.0:
                alerts.append(('ESPACE', 'space', f"{m['wght']}/0", f"le blanc visible entre deux mots vaut {med_:.0f} u, soit {med_/nn_:.1f} fois le blanc entre "
                               f"deux fûts ({nn_:.0f} u) : les mots se collent. Élargis l'espace (la ligne « G('space', … » des recettes) d'environ {2.3*nn_-med_:.0f} u"))
        gaps_nn.append((m['wght'], float(np.nanmean((fin['n']['width']-prof['n'][1]+prof['n'][0])[z])), m['w']))
    if P.get('chasse_fixe'):                          # CHASSE : même chasse partout, aucun crénage, l'encre dans sa cellule
        import opt_chasse_fixe
        alerts += opt_chasse_fixe.controle(P, {m['name']: fins[m['name']] for m in ms if m['slant'] == 0}, kerns)
    gaps_nn.sort()
    for (w0_, g0_, _), (w1_, g1_, _) in zip(gaps_nn, gaps_nn[1:]):
        if g1_ > g0_+1.0:
            alerts.append(('APPROCHE', 'n n', f'{w1_}/0', f'le blanc entre deux fûts grandit avec la graisse ({g0_:.0f} u à {w0_}, {g1_:.0f} u à {w1_}) : les gras paraîtront étirés'))

    # ---------------- REPÈRE (masters droits et penchés)
    X, CAP, ASC, DSC = P['xh'], P['cap'], P['asc'], P['dsc']
    ov, ovc = P['ov']*X, P['ov']*CAP
    guides = [0, -ov, -ovc, X, X+ov, CAP, CAP+ovc, ASC, ASC+ov, ASC+ov/2, DSC, DSC-ov, X+(ASC-X)*0.6, DSC/2]
    for m in ms:
        gm = guides+list(getattr(raw[m['name']][0], 'reperes', ()))   # repères que les recettes déclarent (chiffres elzéviriens)
        for n, g in raw[m['name']][1].items():
            if g.case not in ('lc', 'uc', 'fig') or n in ('.notdef',): continue
            cs = rawcs[m['name']][n]
            ys = [p[1] for c in cs for p in flat(c, 12)]
            for v, lab in ((max(ys), 'haut'), (min(ys), 'bas')):
                if lab == 'haut' and getattr(g, 'free', '') == 'top': continue
                d = min(abs(v-gd) for gd in gm)
                if d > 1.2: alerts.append(('REPÈRE', n, m['name'], f'{lab} à {v:.1f} : à {d:.1f} u du repère le plus proche'))

    # ---------------- ÉPAISSEUR, ÉQUILIBRE
    for w, s in samples:
        wst = B.stroke_at(P, w)
        for n in ('o', 'O', 'zero'):
            outs, holes = union(at(w, s, n), 24)
            if len(outs) == 1 and len(holes) == 1:
                th = [min(seg_d(p, a, b) for a, b in zip(holes[0], holes[0][1:]+holes[0][:1])) for p in points_de_mesure(outs[0])]
                ww = wst*(1.0 if n == 'o' else P.get('cap_ratio', 1.08))
                if P.get('nib_angle'):                        # plume plate : le plein vaut la largeur du bec, le délié
                    Cd = direct[(w, s)][0]; pl_, dl_ = Cd.S, 2*Cd.nib.b   # son épaisseur — à toute graisse
                    if abs(max(th)-pl_) > 0.06*pl_ or abs(min(th)-dl_) > max(0.2*dl_, 3.0):
                        alerts.append(('PLUME', n, f'{w}', f'plein {max(th):.1f} (bec {pl_:.1f}), délié {min(th):.1f} (épaisseur du bec {dl_:.1f})'))
                elif P.get('recipes') == 'serif' or P.get('contrast'):   # pleins et déliés : le plein vaut S, le délié vaut H
                    Cd = direct[(w, s)][0]; hh = Cd.H if n == 'o' else Cd.HC
                    if abs(max(th)-ww) > max(0.035*ww, 1.3) or abs(min(th)-hh) > 1.3:
                        alerts.append(('CONTRASTE', n, f'{w}', f'plein {max(th):.1f} (attendu {ww:.1f}), délié {min(th):.1f} (attendu {hh:.1f})'))
                elif P.get('pression'):                       # plume à pression (base attachée) : le plein vaut le fût, à
                    dl_ = ww*(1.0-float(P['pression']))       # 10 % près (la pente n'est pas un nœud de l'anneau) ; le délié,
                    # au plus fin
                    if not 0.88*ww <= max(th) <= 1.05*ww or not 0.8*dl_ <= min(th) <= dl_+0.25*(ww-dl_):
                        alerts.append(('CONTRASTE', n, f'{w}', f'plein {max(th):.1f} (fût {ww:.1f}), délié {min(th):.1f} (attendu {dl_:.1f})'))
                elif max(abs(max(th)-ww), abs(min(th)-ww)) > max(0.035*ww, 1.3):
                    alerts.append(('ÉPAISSEUR', n, f'{w}/{-s:g}', f'trait de {min(th):.1f} à {max(th):.1f} u (attendu {ww:.1f})'))
        if s == 0:
            for n in ('zero', 'six', 'eight', 'nine', 'O', 'o'):
                pts = [p for c in at(w, 0, n) for p in flat(c, 12)]
                pts = [p for p in pts if all(dist(p, c_) > r_+1.0 for c_, r_ in getattr(direct[(w, 0)][1][n], 'bouts_libres', []))]   # sans le bout rond d'un bras
                ys = [p[1] for p in pts]; xs = [p[0] for p in pts]
                xt = sum(p[0] for p in pts if p[1] > max(ys)-3)/sum(1 for p in pts if p[1] > max(ys)-3)
                xb = sum(p[0] for p in pts if p[1] < min(ys)+3)/sum(1 for p in pts if p[1] < min(ys)+3)
                haut_ = max(ys)-min(ys)
                if P.get('pression_sens'):                   # plume pointue : le plein (à gauche) écarte l'encre de son
                    _, trous_ = union(at(w, 0, n), 16)       # squelette d'un seul côté — on mesure au MILIEU du trait,
                    if trous_:                               # entre le bord et le blanc (le 0 étroit, en gras, semblait
                        q_ = max(trous_, key=lambda t_: abs(area(t_)))   # moins penché de 50 u : son blanc, lui, est juste)
                        hy_ = [p[1] for p in q_]
                        it_ = sum(p[0] for p in q_ if p[1] > max(hy_)-3)/sum(1 for p in q_ if p[1] > max(hy_)-3)
                        ib_ = sum(p[0] for p in q_ if p[1] < min(hy_)+3)/sum(1 for p in q_ if p[1] < min(hy_)+3)
                        xt, xb = 0.5*(xt+it_), 0.5*(xb+ib_); haut_ = 0.5*(haut_+max(hy_)-min(hy_))
                lean_ = 2*direct[(w, 0)][0].hx if P.get('nib_angle') else 0.0   # plume plate : l'axe penche de ce que le
                lean_ += haut_*math.tan(math.radians(incl))                      # pente de dessin du style (« inclinaison »)
                # (plume pointue, au milieu du trait : 9 % — l'anneau étroit du 0 garde un peu d'écart en gras)
                if abs(xt-xb-lean_)/(max(xs)-min(xs)) > (0.09 if P.get('pression_sens') else 0.06):   # bec impose (haut à droite), pas plus
                    alerts.append(('ÉQUILIBRE', n, f'{w}', f'sommet à {xt-xb:+.0f} u du point bas'+(f' (le bec en impose {lean_:+.0f})' if lean_ else '')))

    # ---------------- DENT : trois virages serrés dans un mouchoir de 9 u, dont un demi-tour — le bord d'un trait s'est
    # replié et le trait a été coupé EN PLEIN REPLI (un trait de bec arrêté juste après son délié : le e de Roseau en
    # gras). À l'œil : une petite imperfection au bout du trait. Remède : arrêter le trait au délié, ou franchement après.
    import dents as _D
    for w, s in samples:
        for n in names:
            dent = next((d_ for d_ in (_D.dent(c) for c in at(w, s, n)) if d_), None)
            if dent:
                alerts.append(('DENT', n, f'{w}/{-s:g}', f'bord replié puis coupé près de ({dent[0]:.0f},{dent[1]:.0f}) : une petite dent au bout du trait '
                               f'(python3 dents.py <style>.json "{n}")'))

    # ---------------- RÉFÉRENCE : si le style nomme une police de référence, nos lettres doivent en avoir la structure
    alerts += reference(P, verbose)

    # Une base qui ne trace pas de traits (modulaire.py : des modules sur une grille) refait sur sa grille les contrôles
    # qui supposent un trait ; sa table REMPLACES dit lesquels et pourquoi. Les autres bases n'ont pas cette fonction.
    adapte = getattr(B.recipes(P), 'controles', None)
    if adapte: alerts = adapte(P, alerts, dict(ms=ms, raw=raw, at=at, samples=samples), verbose)

    if verbose:
        print(f"masters : {len(ms)} | glyphes : {len(names)} | points testés dans l'espace : {len(samples)}")
        print("fidélité — plus grands écarts police / dessin direct (unités) : "
              + ', '.join(f"{n} {d:.1f}" for n, (d, w, s) in fid[:8]))
        print("approche — blanc entre deux fûts de n, en parts du trait : "
              + ', '.join(f"{w_} : {g_:.0f} u ({g_/s_:.2f})" for w_, g_, s_ in gaps_nn))
        if brush_line: print(brush_line)
        if not alerts: print('OK — aucune alerte.')
        grp = {}
        for k, n, where, msg in alerts: grp.setdefault((k, n), []).append((where, msg))
        for (k, n), lst in sorted(grp.items()):
            print(f"⚠ {k:12} {n:14} {len(lst):2}×  ex. [{lst[0][0]}] {lst[0][1]}")
    return alerts, fid


def reference(P, verbose=True):
    """RÉFÉRENCE : si le style nomme une police de référence ("reference_ttf"), chaque lettre en a la structure. Rend les
    alertes. Un écart voulu se déclare dans "reference_ecarts", par caractère ; une variante choisie compte d'office."""
    alerts = []
    ref_path = P.get('reference_ttf')
    if ref_path and os.path.exists(ref_path):
        import analyse as A
        ours, nm = A.our_polys(P, B.stroke_at(P, P['default_wght']))
        # Écarts voulus : ceux que le style déclare, et les lettres dont il a CHOISI une autre forme que celle des
        # recettes ("variantes") — c'est une décision de dessin, pas une dérive ; leurs lettres accentuées suivent.
        voulus = dict(P.get('reference_ecarts', {}))
        VAR = getattr(B.recipes(P), 'VARIANTES', {})
        for lettre, forme in P.get('variantes', {}).items():
            if lettre in VAR and forme != next(iter(VAR[lettre])):
                voulus.setdefault(lettre, f'variante {forme}')
                for cn, cu, base, _ in getattr(B.recipes(P), 'COMPOSITES', []):
                    if base == lettre: voulus.setdefault(chr(cu), f'variante {forme}')
        import signes_plus as SP                     # les signes ajoutés par le moteur ont SON dessin (règle 63), pas celui
        for n_ in SP.SIGNES:                          # de la référence ; une recette qui les dessine les fait comparer
            if n_ not in getattr(B.recipes(P), 'DESSINE', ()): voulus.setdefault(chr(SP.UNI[n_]), 'signe du moteur (signes_plus.py)')
        rows, al = A.structure_report(A.ref_polys(ref_path), ours, nm, assumes=voulus)
        for t_, p_, n, ch, det in al:
            alerts.append(('RÉFÉRENCE', n, '', f'structure différente de la référence ({t_} lignes, décalage {p_:.1f} %) ' + '; '.join(det[:2])))
        if verbose: print(f"référence : {os.path.basename(ref_path)} — {len(rows)} lettres comparées, {len(P.get('reference_ecarts', {}))} écart(s) voulu(s)")
    elif ref_path and verbose:
        print(f"référence : {ref_path} introuvable — structure non comparée")
    return alerts


def cede(P, w):
    """Ce qui cède en premier si le fût du master le plus gras vaut w, sur le master droit seul (contre-forme trop
    petite, fente, ouverture, forme inattendue, tracé impossible). None si tout tient. Rapide : une graisse, sans
    interpolation ni crénage."""
    try:
        C, gl = B.raw_master(P, w, 0.0)
    except Exception as e:
        return f'tracé impossible ({type(e).__name__} : {e})'
    hole_min = P.get('hole_min', 0.0); ap_min = P.get('aperture_min', 0.22)
    OUV = getattr(B.recipes(P), 'OUVERTURES', OUVERTURES)
    forme = formes_du_style(P)
    import analyse as A
    for n, g in gl.items():
        cs = B.contours_of(g, {})
        if not cs: continue
        outs, holes = union(cs)
        if n in forme and n not in P.get('formes_voulues', {}) and (len(outs) not in forme[n][0] or len(holes) not in forme[n][1]):
            return f'FORME {n} : {len(outs)} morceau(x), {len(holes)} contre-forme(s) fermée(s)'
        ww = w*(P.get('cap_ratio', 1.08) if g.case in ('uc', 'fig') else 1.0)
        for h in holes:
            if abs(area(h)) < (0.55*ww)**2: return f'CONTRE-FORME {n} : trou de {abs(area(h)):.0f} u² pour un trait de {ww:.0f} u'
            if hole_min:
                hx = [p[0] for p in h]; hy = [p[1] for p in h]; th = abs(area(h))/max(max(hx)-min(hx), max(hy)-min(hy))
                if th < hole_min*ww: return f'CONTRE-FORME {n} : trou épais de {th:.0f} u seulement pour un trait de {ww:.0f} u'
        if n in OUV:
            polys = dans_la_pente(P, [flat(c_, 10) for c_ in cs]); xs_ = [p[0] for q in polys for p in q]; x0_, x1_ = getattr(g, 'corps_x', (min(xs_), max(xs_)))
            for side in OUV[n]:
                col = A.runs(polys, x0_+{'g': 0.12, 'd': 0.88, 'm': 0.5}[side]*(x1_-x0_), 0)
                gaps = [b_[0]-a_[1] for a_, b_ in zip(col, col[1:])]
                if gaps and min(gaps) < ap_min*ww: return f'CONTRE-FORME {n} : ouverture de {min(gaps):.0f} u pour un trait de {ww:.0f} u'
    for k, v in getattr(C, 'apertures', {}).items():
        if v < ap_min*C.w: return f'CONTRE-FORME {k} : ouverture de {v:.0f} u pour un trait de {C.w:.0f} u'
    return None


def max_stroke(P, pas=6, upto=72):
    """Graisse maximale que CE dessin supporte : on épaissit le fût le plus gras jusqu'à ce qu'une contre-forme cède.
    Recherche à grands pas puis à pas de 2, sur le master droit seul : une trentaine de secondes."""
    wmax = int(max(P['weights'].values()))
    if cede(P, wmax):                                   # le gras actuel cède déjà : on redescend
        w = wmax
        while w > wmax-60 and cede(P, w): w -= 2
        return w, w+2, cede(P, w+2)
    bon = wmax; mauvais = None
    for w in range(wmax+pas, wmax+upto+1, pas):
        if cede(P, w): mauvais = w; break
        bon = w
    if mauvais is None: return bon, None, ''
    for w in range(bon+2, mauvais, 2):
        if cede(P, w): mauvais = w; break
        bon = w
    return bon, mauvais, cede(P, mauvais)


if __name__ == '__main__':
    P = charger(sys.argv[1])
    if '--limite' in sys.argv:                          # mesure seule, rapide (sans relancer tous les contrôles)
        ok, fail, why = max_stroke(P); gras = max(P['weights'].values())
        print(f"graisse maximale de ce dessin : fût de {ok} u" + (f" (à {fail} u : {why})" if fail else ' au moins (rien ne cède dans la plage essayée)'))
        print(f"le plus gras du style est à {gras:g} u : " + ('au-dessus de la limite, à baisser' if gras > ok else f'il reste {ok-gras:g} u de marge'))
        sys.exit(0)
    alerts, _ = run(P)
    sys.exit(1 if alerts else 0)
