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
"""
import json, math, os, sys
from style import charger
import pathops
from fontTools.pens.recordingPen import RecordingPen
from pen import flat, area, dist, sub, add, mul, unit, dot
import build as B


def interp_cs(a, b, t):
    L = lambda p, q: (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t)
    return [(L(sa, sb), [tuple([x[0]]+[L(p, q) for p, q in zip(x[1:], y[1:])]) for x, y in zip(ga, gb)])
            for (sa, ga), (sb, gb) in zip(a, b)]


def all_pts(cs):
    return [p for s, g in cs for p in [s]+[q for x in g for q in x[1:]]]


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


def run(P, verbose=True):
    alerts = []
    ms, fins, kerns, topo, bad, raw = B.family(P)
    name_of = {(m['wght'], m['slant']): m['name'] for m in ms}
    wgs = sorted({m['wght'] for m in ms}); sls = sorted({m['slant'] for m in ms})
    rawcs = {m['name']: {n: B.contours_of(g, topo) for n, g in raw[m['name']][1].items()} for m in ms}
    names = list(rawcs[ms[0]['name']])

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
    hole_min = P.get('hole_min', 0.0); ap_min = P.get('aperture_min', 0.22)     # seuils propres au style
    OUV = getattr(B.recipes(P), 'OUVERTURES', {})                               # {lettre: côtés ouverts 'g' / 'd'}
    for w, s in samples:
        wst = B.stroke_at(P, w)
        C, gl = direct[(w, s)]
        for n in names:
            outs, holes = union(at(w, s, n))
            key = (len(outs), len(holes))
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
                polys = [flat(c_, 10) for c_ in at(w, s, n)]
                xs_ = [p[0] for q in polys for p in q]; x0_, x1_ = min(xs_), max(xs_)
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
                f0, f1 = (0.30, 0.70) if P.get('nib_angle') else (0.12, 0.88)   # plume plate : hors des tailles en biais
                lo, hi = A_.runs(polys, f0*Hh, 1), A_.runs(polys, f1*Hh, 1)
                if lo and hi:
                    lean[w] = (math.degrees(math.atan2(hi[0][0]-lo[0][0], (f1-f0)*Hh)), math.degrees(math.atan2(lo[-1][1]-hi[-1][1], (f1-f0)*Hh)))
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

    # ---------------- CONTACT et APPROCHE (masters droits : la pente ne change pas les distances rang par rang)
    import numpy as np
    kf = P.get('kern_floor', 0.0); gaps_nn = []
    for m in ms:
        if m['slant'] != 0: continue
        fin = fins[m['name']]; kern = kerns[m['wght']]
        names_ = [n for n, d in fin.items() if d['cs'] and d['case'] != 'mark']
        prof = {n: B.profile(fin[n]['cs']) for n in names_}
        Rg = np.stack([fin[n]['width']-prof[n][1] for n in names_]); Lf = np.stack([prof[n][0] for n in names_])
        thr = 0.75*kf*m['w'] if kf else 2.0
        for i, L in enumerate(names_):
            mn = B.near_all(Rg[i], Lf, max(thr, 12.0))                          # distance en biais comprise
            for j in np.where(mn < 1e8)[0]:
                R_ = names_[j]
                if fin[L]['case'] == 'lc' and fin[R_]['case'] == 'uc': continue
                d_ = mn[j]+kern.get((L, R_), 0)
                if d_ < thr:
                    alerts.append(('CONTACT', L+' '+R_, f"{m['wght']}/0", f'les deux lettres se touchent presque : {d_:.0f} u d\'encre à encre (minimum {thr:.0f})'))
        z = (B.YS >= 0.25*P['xh']) & (B.YS <= 0.6*P['xh'])                      # entre deux fûts de n, à mi-hauteur
        gaps_nn.append((m['wght'], float(np.nanmean((fin['n']['width']-prof['n'][1]+prof['n'][0])[z])), m['w']))
    gaps_nn.sort()
    for (w0_, g0_, _), (w1_, g1_, _) in zip(gaps_nn, gaps_nn[1:]):
        if g1_ > g0_+1.0:
            alerts.append(('APPROCHE', 'n n', f'{w1_}/0', f'le blanc entre deux fûts grandit avec la graisse ({g0_:.0f} u à {w0_}, {g1_:.0f} u à {w1_}) : les gras paraîtront étirés'))

    # ---------------- REPÈRE (masters droits et penchés)
    X, CAP, ASC, DSC = P['xh'], P['cap'], P['asc'], P['dsc']
    ov, ovc = P['ov']*X, P['ov']*CAP
    guides = [0, -ov, -ovc, X, X+ov, CAP, CAP+ovc, ASC, ASC+ov, ASC+ov/2, DSC, DSC-ov, X+(ASC-X)*0.6, DSC/2]
    for m in ms:
        for n, g in raw[m['name']][1].items():
            if g.case not in ('lc', 'uc', 'fig') or n in ('.notdef',): continue
            cs = rawcs[m['name']][n]
            ys = [p[1] for c in cs for p in flat(c, 12)]
            for v, lab in ((max(ys), 'haut'), (min(ys), 'bas')):
                if lab == 'haut' and getattr(g, 'free', '') == 'top': continue
                d = min(abs(v-gd) for gd in guides)
                if d > 1.2: alerts.append(('REPÈRE', n, m['name'], f'{lab} à {v:.1f} : à {d:.1f} u du repère le plus proche'))

    # ---------------- ÉPAISSEUR, ÉQUILIBRE
    for w, s in samples:
        wst = B.stroke_at(P, w)
        for n in ('o', 'O', 'zero'):
            outs, holes = union(at(w, s, n), 24)
            if len(outs) == 1 and len(holes) == 1:
                th = [min(seg_d(p, a, b) for a, b in zip(holes[0], holes[0][1:]+holes[0][:1])) for p in outs[0][::2]]
                ww = wst*(1.0 if n == 'o' else P.get('cap_ratio', 1.08))
                if P.get('nib_angle'):                        # plume plate : le plein vaut la largeur du bec, le délié
                    Cd = direct[(w, s)][0]; pl_, dl_ = Cd.S, 2*Cd.nib.b   # son épaisseur — à toute graisse
                    if abs(max(th)-pl_) > 0.06*pl_ or abs(min(th)-dl_) > max(0.2*dl_, 3.0):
                        alerts.append(('PLUME', n, f'{w}', f'plein {max(th):.1f} (bec {pl_:.1f}), délié {min(th):.1f} (épaisseur du bec {dl_:.1f})'))
                elif P.get('recipes') == 'serif' or P.get('contrast'):   # pleins et déliés : le plein vaut S, le délié vaut H
                    Cd = direct[(w, s)][0]; hh = Cd.H if n == 'o' else Cd.HC
                    if abs(max(th)-ww) > max(0.035*ww, 1.3) or abs(min(th)-hh) > 1.3:
                        alerts.append(('CONTRASTE', n, f'{w}', f'plein {max(th):.1f} (attendu {ww:.1f}), délié {min(th):.1f} (attendu {hh:.1f})'))
                elif max(abs(max(th)-ww), abs(min(th)-ww)) > max(0.035*ww, 1.3):
                    alerts.append(('ÉPAISSEUR', n, f'{w}/{-s:g}', f'trait de {min(th):.1f} à {max(th):.1f} u (attendu {ww:.1f})'))
        if s == 0:
            for n in ('zero', 'six', 'eight', 'nine', 'O', 'o'):
                pts = [p for c in at(w, 0, n) for p in flat(c, 12)]
                ys = [p[1] for p in pts]; xs = [p[0] for p in pts]
                xt = sum(p[0] for p in pts if p[1] > max(ys)-3)/sum(1 for p in pts if p[1] > max(ys)-3)
                xb = sum(p[0] for p in pts if p[1] < min(ys)+3)/sum(1 for p in pts if p[1] < min(ys)+3)
                lean_ = 2*direct[(w, 0)][0].hx if P.get('nib_angle') else 0.0   # plume plate : l'axe penche de ce que le
                if abs(xt-xb-lean_)/(max(xs)-min(xs)) > 0.06:                    # bec impose (haut à droite), pas plus
                    alerts.append(('ÉQUILIBRE', n, f'{w}', f'sommet à {xt-xb:+.0f} u du point bas'+(f' (le bec en impose {lean_:+.0f})' if lean_ else '')))

    # ---------------- RÉFÉRENCE : si le style nomme une police de référence, nos lettres doivent en avoir la structure
    ref_path = P.get('reference_ttf')
    if ref_path and os.path.exists(ref_path):
        import analyse as A
        ours, nm = A.our_polys(P, B.stroke_at(P, P['default_wght']))
        rows, al = A.structure_report(A.ref_polys(ref_path), ours, nm, assumes=P.get('reference_ecarts', {}))
        for t_, p_, n, ch, det in al:
            alerts.append(('RÉFÉRENCE', n, '', f'structure différente de la référence ({t_} lignes, décalage {p_:.1f} %) ' + '; '.join(det[:2])))
        if verbose: print(f"référence : {os.path.basename(ref_path)} — {len(rows)} lettres comparées, {len(P.get('reference_ecarts', {}))} écart(s) voulu(s)")
    elif ref_path and verbose:
        print(f"référence : {ref_path} introuvable — structure non comparée")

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


def max_stroke(P, step=2, upto=60):
    """Graisse maximale que CE dessin supporte : on épaissit le master le plus gras jusqu'à la première alerte
    de contre-forme (ou jusqu'à ce qu'une lettre devienne impossible à tracer)."""
    wmax = max(P['weights'].values()); kmax = max(P['weights'], key=lambda k: P['weights'][k])
    last = None
    for w in range(int(wmax)-10, int(wmax)+upto, step):
        Q = json.loads(json.dumps(P)); Q['weights'][kmax] = w
        try:
            al, _ = run(Q, verbose=False)
        except ValueError as e:
            return last, w, f'tracé impossible ({e})'
        hard = [a for a in al if a[0] in ('CONTRE-FORME', 'MORCEAUX', 'BOUT CACHÉ')]
        if hard: return last, w, f'{hard[0][0]} {hard[0][1]} : {hard[0][3]}'
        last = w
    return last, None, ''


if __name__ == '__main__':
    P = charger(sys.argv[1])
    alerts, _ = run(P)
    if '--limite' in sys.argv:
        ok, fail, why = max_stroke(P)
        print(f"graisse maximale de ce dessin : trait de {ok} u" + (f" (à {fail} : {why})" if fail else ''))
    sys.exit(1 if alerts else 0)
