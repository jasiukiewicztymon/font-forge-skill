"""build.py — du style (JSON) à la police variable (graisse + pente).

    python3 build.py arpent.json out/

Étapes : masters (graisse × pente) -> soudure des traits droits -> approche (blancs latéraux) ->
crénage -> accents composés -> substitutions (ligatures, variantes contextuelles) -> UFO -> designspace ->
fontmake -> drapeaux de chevauchement.

Aucune étape ne « répare » les contours : ils sortent compatibles du moteur, par construction.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import json, math, os, shutil, subprocess, sys
import signes_plus
from style import charger
import numpy as np
import ufoLib2
from fontTools.designspaceLib import (DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor,
                                      AxisLabelDescriptor)
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import flagOverlapSimple

from pen import flat, poly_contour, weld_learn, weld_apply, weld_ok, area
import importlib
import glyphs as _R
import opt_terminaisons as _T


def recipes(P):
    """Module de recettes du style : 'glyphs' (linéale à trait constant) ou 'serif' (pleins et déliés)."""
    return importlib.import_module(P.get('recipes', 'glyphs'))

YS = np.arange(-320, 1000, 6)+3.0


# ----------------------------------------------------------------------------- masters
def design_space(P):
    """Liste des masters : (nom, wght, slnt, épaisseur du trait, pente en degrés)."""
    ws = sorted((int(k), v) for k, v in P['weights'].items())
    sm = float(P.get('slant_max', 0))
    sl = [0.0]+([sm/2] if sm and P.get('slant_mid') else [])+([sm] if sm else [])   # slant_mid : un master à mi-pente (traits épais)
    names = {100: 'Thin', 200: 'ExtraLight', 300: 'Light', 400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold',
             800: 'ExtraBold', 900: 'Black'}
    out = []
    for s in sl:
        for wg, w in ws:
            nm = names.get(wg, f'W{wg}')+('' if not s else ' Oblique' if s == sl[-1] else f' Oblique{s:g}')
            out.append(dict(name=nm, wght=wg, slnt=-s, w=w, slant=s))
    return out


def stroke_at(P, wght):
    """Épaisseur du trait à une graisse quelconque (interpolation linéaire entre les masters)."""
    ws = sorted((int(k), v) for k, v in P['weights'].items())
    for (a, wa), (b, wb) in zip(ws, ws[1:]):
        if a <= wght <= b: return wa+(wb-wa)*(wght-a)/(b-a)
    return ws[0][1] if wght < ws[0][0] else ws[-1][1]


def raw_master(P, w, slant):
    R = recipes(P)
    if P.get('chasse_fixe'):                          # option chasse fixe (police de code) : opt_chasse_fixe.py
        if any(_T.options(P)):
            raise SystemExit('chasse fixe et "bouts" / "empattements" ensemble : pas encore pris en charge '
                             '(opt_chasse_fixe.py trace ses lettres lui-même) ; choisis l\'une ou l\'autre.')
        import opt_chasse_fixe; return opt_chasse_fixe.master(P, R, w, slant)
    C = R.Ctx(P, w, slant); _T.preparer(C)       # options "bouts" et "empattements" (opt_terminaisons.py)
    gl = _T.finir(C, signes_plus.completer(C, R.build_glyphs(C)))   # les signes que la base ne dessine pas
    return C, gl


def learn_welds(P):
    """Topologie de la soudure de chaque lettre, apprise sur un master quelconque (ni extrême, ni droit)."""
    ws = sorted(P['weights'].values())
    C, gl = raw_master(P, (ws[0]+ws[-1])/2+3.7, P.get('slant_max', 0)/2+0.7 if P.get('slant_max', 0) else 0.0)
    topo = {}
    for n, g in gl.items():
        polys = [ln.corners for ln in g.lines]
        if polys: topo[n] = weld_learn(polys)
    return topo


def contours_of(g, topo, strict=None):
    """Contours finaux d'une lettre : traits droits soudés (ou superposés si la soudure ne tient pas) + traits courbes."""
    polys = [ln.corners for ln in g.lines]
    out = []
    if polys:
        t = topo.get(g.name)
        welded = weld_apply(t, polys) if t else None
        if welded is None:
            for p in polys:
                out.append(poly_contour(p if area(p) > 0 else p[::-1]))
        else:
            out += [poly_contour(p) for p in welded]
    return out+list(g.curves)


def check_welds(P, topo, masters_raw):
    """Une soudure n'est gardée que si, rejouée sur TOUS les masters, elle redonne la vraie union."""
    bad = []
    for n in list(topo):
        if topo[n] is None:
            bad.append(n); continue
        for C, gl in masters_raw:
            polys = [ln.corners for ln in gl[n].lines]
            if not weld_ok(weld_apply(topo[n], polys), polys):
                topo[n] = None; bad.append(n); break
    return bad


# ----------------------------------------------------------------------------- approche et crénage
def bbox(cs):
    pts = [p for c in cs for p in flat(c, 6)]
    if not pts: return (0, 0, 0, 0)
    xs, ys = zip(*pts)
    return min(xs), min(ys), max(xs), max(ys)


def mv(cs, dx):
    f = lambda p: (p[0]+dx, p[1])
    return [(f(s), [tuple([x[0]]+[f(q) for q in x[1:]]) for x in g]) for s, g in cs]


CHIFFRES = ('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')


def redresse(cs, t, pivot):
    """Les contours d'une lettre penchée par sa pente de DESSIN, ramenés à l'espace droit (x - (y - pivot) × tan)."""
    f = lambda p: (p[0]-(p[1]-pivot)*t, p[1])
    return [(f(s), [tuple([x[0]]+[f(q) for q in x[1:]]) for x in g]) for s, g in cs]


def rythme_des_cotes(P, sp, bande, sb_min=None):
    """RYTHME DES CÔTÉS (retour d'usage : « il y a toujours un souci d'espacement un peu dans toutes les polices », « le z
    après une lettre est trop loin », le 1 et le 7 loin de leurs voisins). L'approche optique ne compte le blanc d'un côté
    ouvert que jusqu'à `sb_depth` (0,14 x) : sous la barre d'un T, dans le triangle d'un z, sous le drapeau d'un 1, l'œil
    en compte bien plus — ces côtés restaient 20 à 45 % plus lâches que n n (mesure de rythme.py). On mesure donc chaque
    côté comme rythme.py, face au fût de référence (n en bas de casse, H en capitale et en chiffre) : blanc moyen dans la
    bande, chaque hauteur plafonnée à 1,5 fois le blanc n n (H H). Un côté plus lâche que `hi` fois la référence est
    resserré, plus serré que `lo` desserré, de la part `k` de son écart ; jamais sous le plancher (sb_min, ou 0,2 fût).
    Clé du style : "sb_rythme": [lo, hi, k] (défaut [0.86, 1.12, 0.7]) ; false pour s'en passer (une écriture attachée
    dont les approches sont posées à la main)."""
    reg = P.get('sb_rythme', [0.86, 1.12, 0.7])
    if not reg or 'n' not in bande or 'H' not in bande: return
    lo, hi, k = reg
    import numpy as np
    def ref(R):
        b = bande[R]; return b, float(np.nanmean(b['rsb']+b['orr']+b['lsb']+b['ol']))
    refs = {'lc': ref('n'), 'uc': ref('H')}
    def moyenne(cote_voisin, ouvert, sb, plafond):
        g_ = cote_voisin+sb+ouvert
        return float(np.where(np.isnan(g_), plafond, np.minimum(g_, plafond)).mean())
    for n, b in bande.items():
        if n in ('n', 'H') or b['case'] not in ('lc', 'uc', 'fig'): continue
        R, r = refs['lc' if b['case'] == 'lc' else 'uc']
        if len(R['ol']) != len(b['ol']): continue
        plafond = 1.5*r; plancher = max((sb_min or 0.0)*b['T'], 0.2*b['T'])
        nouveau = {}
        for cote, voisin, ouvert in (('lsb', R['rsb']+R['orr'], b['ol']), ('rsb', R['lsb']+R['ol'], b['orr'])):
            sb = b[cote]; m0 = moyenne(voisin, ouvert, sb, plafond)
            cible = hi*r if m0 > hi*r else lo*r if m0 < lo*r else None
            if cible is None: nouveau[cote] = sb; continue
            cible = m0+k*(cible-m0)
            for _ in range(6):                        # le plafond rend la moyenne non linéaire : quelques pas suffisent
                m = moyenne(voisin, ouvert, sb, plafond)
                part = max(float(np.mean(~np.isnan(voisin+ouvert) & (voisin+ouvert+sb < plafond))), 0.3)
                sb -= (m-cible)/part
            nouveau[cote] = max(sb, min(plancher, b[cote]))
        dl, dr = nouveau['lsb']-b['lsb'], nouveau['rsb']-b['rsb']
        if abs(dl) < 0.5 and abs(dr) < 0.5: continue
        s_ = sp[n]; s_['dx'] += dl; s_['ax'] += dl; s_['width'] = round(b['wd']+dl+dr)


def spacing(P, C, gl, topo):
    """Blancs latéraux, mesurés sur le master DROIT de cette graisse (les penchés reprennent les mêmes). Une écriture
    PENCHÉE PAR DESSIN (« inclinaison » : une italique) se mesure le long de sa pente, dans l'espace droit du dessin,
    comme une italique s'espace : sinon un fût penché paraît porter du blanc (son pied avance, sa tête recule), que la
    profondeur limite ne compte qu'en partie — l'approche obtenue n'est plus celle qu'on règle, et en gras le plancher
    d'un flanc prend le relais : le blanc entre deux fûts grandit avec la graisse (APPROCHE)."""
    propre = getattr(recipes(P), 'approche', None)    # une base qui pose elle-même ses chasses (la grille : modulaire.py)
    if propre: return propre(P, C, gl, topo)
    incl = math.tan(math.radians(P.get('inclinaison', 0.0)))
    f = P.get('spacing', 1.0)
    ox0, _, ox1, _ = bbox(contours_of(gl['o'], topo))
    o_sb = ((ox1-ox0-2*C.w)*0.10+C.w*0.22)*f; n_sb = o_sb*1.5
    if getattr(C, 'sb_n', None):                      # les recettes peuvent fixer elles-mêmes le blanc d'un fût
        n_sb = C.sb_n*f; o_sb = 0.62*n_sb
    U = dict(lc_S=n_sb, lc_R=o_sb, uc_S=n_sb*1.32, uc_R=n_sb*1.32*0.58)
    if getattr(C, 'sb', None):                        # ... ou les quatre unités : fût et ronde, bas de casse et capitales
        U = {k: v*f for k, v in C.sb.items()}
    if P.get('sb_stem') and not getattr(C, 'sb', None) and not getattr(C, 'sb_n', None):
        # "sb_stem": [maigre, gras] — l'approche d'un fût donnée aux deux graisses extrêmes, linéaire entre les deux
        # (un gras se serre : sans cela le blanc entre deux fûts grandit avec la graisse). Vaut pour tout style dont
        # les recettes ne fixent pas elles-mêmes leurs unités d'approche.
        ws = sorted(P['weights'].values()); a_, b_ = P['sb_stem']
        n_ = (a_+(b_-a_)*(C.w-ws[0])/((ws[-1]-ws[0]) or 1.0))*f
        U = dict(lc_S=n_, lc_R=0.60*n_, uc_S=1.18*n_, uc_R=0.70*n_)
    at_stem = P.get('stem_spacing', False)            # l'approche d'un fût se mesure AU FÛT, dans la bande de la lettre
    optique = P.get('spacing_mode') == 'optique'; depth = P.get('sb_depth', 0.14)*C.X
    overhang = P.get('sb_overhang', 0.0); fig_depth = P.get('sb_depth_fig', 1.0); sb_min = P.get('sb_min'); sb_flanc = P.get('sb_flanc', 0.0)
    sp = {}; bande = {}                               # bande : le profil de chaque lettre dans sa bande (rythme_des_cotes)
    for n, g in gl.items():
        if g.width is not None:                       # chasse dessinée par la recette (espace ; écriture attachée)
            sp[n] = dict(dx=0.0, width=round(g.width), ax=g.ax); continue
        cs = contours_of(g, topo)
        if incl: cs = redresse(cs, incl, C.pivot)
        key = 'uc' if g.case in ('uc', 'fig') else 'lc'
        Su, Ru = U[key+'_S'], U[key+'_R']
        if g.case == 'fig': Su, Ru = Su*0.85, Ru*0.85
        so = getattr(C, 'serif_out', {}).get(g.case, 0.0)     # un fût à empattements se mesure du bout de l'empattement
        side = lambda v: max(Su-so, 0.2*Su) if v == 'S' else Ru if v == 'R' else Su*0.10 if v == 'D' else Su*v
        x0, _, x1, _ = bbox(cs)
        sb = g.sb if g.case != 'mark' else (0.5, 0.5)
        xl, xr = x0, x1
        if at_stem and g.case in ('lc', 'uc', 'fig') and 'S' in sb:
            # sinon le point du i (plus large que son fût), un bras ou un crochet au-dessus de la bande écartent le fût
            # de ses voisines : le i paraît flotter. On prend le bord de l'encre entre 15 % et 85 % de la hauteur.
            H = C.X if g.case == 'lc' else C.CAP
            mn, mx = profile(cs); z = (YS >= 0.15*H) & (YS <= 0.85*H)
            if sb[0] == 'S' and not np.all(np.isnan(mn[z])): xl = float(np.nanmin(mn[z]))
            if sb[1] == 'S' and not np.all(np.isnan(mx[z])): xr = float(np.nanmax(mx[z]))
        lsb, rsb = side(sb[0]), side(sb[1])
        lref = g.lref
        if optique and g.case in ('lc', 'uc', 'fig'):
            # APPROCHE OPTIQUE (règle relevée sur la police de base, voir analyse.approche) : dans la bande de la lettre,
            # approche d'un côté = approche d'un fût − blanc moyen de ce côté, compté jusqu'à une profondeur limite.
            # Un fût : blanc 0 -> approche pleine. Une ronde, un côté ouvert (r, c, T, L), une diagonale : d'autant
            # moins qu'ils portent déjà du blanc. La règle suit la graisse toute seule (le blanc d'un côté ne change
            # pas, l'approche d'un fût diminue) : c'est ce qui manquait aux facteurs fixes.
            H = C.X if g.case == 'lc' else C.CAP
            mn, mx = profile(cs); z = (YS >= 0) & (YS <= H)
            if not np.all(np.isnan(mn[z])):
                xl, xr = float(np.nanmin(mn[z])), float(np.nanmax(mx[z]))
                dp = depth*(fig_depth if g.case == 'fig' else 1.0)   # chiffres : rythme plus régulier (dates, prix, tableaux)
                ml = float(np.where(np.isnan(mn[z]), dp, np.minimum(mn[z]-xl, dp)).mean())
                mr = float(np.where(np.isnan(mx[z]), dp, np.minimum(xr-mx[z], dp)).mean())
                T = Su*(0.92/0.85 if g.case == 'fig' else 1.0)
                adj = getattr(g, 'sb_adj', (0.0, 0.0))        # retouche voulue d'une lettre, en parts d'approche de fût
                lsb, rsb = T*(1+adj[0])-ml, T*(1+adj[1])-mr; lref = None
                if sb_flanc:
                    # BOÎTE DE CONTACT D'UN FLANC : un côté plein (le flanc d'une panse, un fût) garde au moins sb_flanc
                    # traits de blanc devant lui, pour que deux flancs voisins ne fassent jamais une seule tache en gras
                    # — là où l'approche d'un fût rétrécit alors que le blanc porté par une ronde, lui, ne change pas.
                    # Un côté qui n'avance qu'un BOUT (pied du t, bras du r) n'est pas tenu : c'est le crénage qui le
                    # règle, paire par paire, avec une boîte plus petite (kern_tip).
                    wall = lambda prof_, ext_: contact(np.abs(prof_-ext_)[z], C.w, 0.55)
                    cl_, cr_ = wall(mn, xl), wall(mx, xr)
                    lsb = max(lsb, sb_flanc*C.w*min(1.0, max(0.0, (cl_-0.55)/0.45)))
                    rsb = max(rsb, sb_flanc*C.w*min(1.0, max(0.0, (cr_-0.55)/0.45)))
                if sb_min is not None:
                    # PLANCHER D'APPROCHE : le blanc porté par un côté ouvert (sous le bras d'un r, d'un t, dans la bouche
                    # d'un c) ne se déduit jamais en entier. Sinon, en gras, l'approche d'un fût rétrécit alors que ce
                    # blanc reste : l'approche devient négative, le bras entre chez la voisine, et de loin les deux
                    # lettres font une seule tache. Le point le plus avancé d'un côté garde au moins sb_min × l'approche
                    # d'un fût.
                    lsb, rsb = max(lsb, sb_min*T), max(rsb, sb_min*T)
                if overhang:
                    # DÉBORD HORS BANDE : le crochet d'un j ou d'un y sous la ligne de base, la goutte d'un f au-dessus de
                    # la hauteur d'x avancent chez la voisine sans être vus par la bande ; l'œil, lui, les compte (« au
                    # juge » paraît collé). Leur surface, ramenée à la hauteur de la bande, s'ajoute à l'approche.
                    zo = ~z & ~np.isnan(mn)
                    pl = float(np.where(zo, np.maximum(xl-np.nan_to_num(mn, nan=xl), 0.0), 0.0).sum())*6.0/H
                    pr = float(np.where(zo, np.maximum(np.nan_to_num(mx, nan=xr)-xr, 0.0), 0.0).sum())*6.0/H
                    lsb += min(overhang*pl, 0.6*T); rsb += min(overhang*pr, 0.6*T)
                bande[n] = dict(ol=mn[z]-xl, orr=xr-mx[z], lsb=lsb, rsb=rsb, T=T, case=g.case)
        dx = lsb-(lref if lref is not None else xl)
        wd = xr+dx+rsb
        # ÉCRITURE ATTACHÉE : un côté peut être posé par la jonction d'un raccord. Une forme qui ENTRE commence à la
        # frontière (bord_gauche, dans le dessin) ; une forme qui SORT finit sur sa jonction (bord_droit) : la chasse y
        # tombe pile (dx arrondi en conséquence), là où la lettre suivante prend le raccord. L'autre côté reste optique.
        bg, bd = getattr(g, 'bord_gauche', None), getattr(g, 'bord_droit', None)
        if bg is not None: dx = -bg; wd = xr+dx+rsb; bande.pop(n, None)
        if bd is not None: wd = round(bd+dx); dx = wd-bd; bande.pop(n, None)
        sp[n] = dict(dx=dx, width=round(wd), ax=(g.ax if g.ax is not None else (x0+x1)/2)+dx)
        if n in bande: bande[n]['wd'] = wd
    rythme_des_cotes(P, sp, bande, sb_min)
    for n, g in gl.items():
        # UNE VARIANTE PEUT GARDER LA PLACE DE SA LETTRE : g.chasse_de = 'r' dans la recette de r.rond. Elle prend alors
        # l'approche gauche et la chasse de r, quoi que fasse son bout : la lettre qui suit reste où elle était, et c'est
        # le crénage (boîtes de contact) qui règle la paire. Sans cela l'approche suit le bout : un bras qu'on allonge
        # vers sa voisine la repousse d'autant.
        ref = getattr(g, 'chasse_de', None)
        if ref: sp[n] = dict(dx=sp[ref]['dx'], width=sp[ref]['width'], ax=sp[n]['ax']-sp[n]['dx']+sp[ref]['dx'])
    if P.get('tabular_figures'):
        # CHIFFRES TABULAIRES : les dix chiffres ont la même chasse (la plus large), chacun centré dans la sienne. Des
        # colonnes de nombres s'alignent, une heure ou une altitude qui change ne fait pas bouger la ligne.
        chif = [n for n in CHIFFRES if n in sp]           # les chiffres par défaut ; leurs variantes (zero.onum) gardent leur chasse
        if chif:
            Wt = max(sp[n]['width'] for n in chif)
            for n in chif:
                d = (Wt-sp[n]['width'])/2.0
                sp[n] = dict(dx=sp[n]['dx']+d, width=Wt, ax=sp[n]['ax']+d)
    C.tabular = bool(P.get('tabular_figures'))
    if P.get('chasse_fixe'):                          # chasse fixe : toutes les chasses valent la cellule
        import opt_chasse_fixe; sp = opt_chasse_fixe.chasses(P, C, gl, topo, sp)
    return sp, U


def assemble(gl, topo, sp, COMPOSITES=_R.COMPOSITES, elargir=True):
    """Glyphes finis d'un master : contours décalés de l'approche + accents composés.

    UN ACCENT N'EMPIÈTE PAS (retour d'usage : « fais en sorte que les accents n'empiètent jamais sur les autres
    lettres ») : un accent plus large que sa lettre (le circonflexe du ı, le tréma du I) débordait de la chasse, au-dessus
    de la voisine. La lettre accentuée s'élargit alors de ce qui déborde, de chaque côté (elargir=False : chasse fixe,
    écriture attachée, où la chasse est posée par la grille ou par la liaison)."""
    fin = {}
    for n, g in gl.items():
        fin[n] = dict(cs=mv(contours_of(g, topo), sp[n]['dx']), width=sp[n]['width'], uni=g.uni, case=g.case, ax=sp[n]['ax'])
    for name, uni, base, acc in COMPOSITES:
        b, a = fin[base], fin[acc]
        acs = mv(a['cs'], b['ax']-a['ax']); cs, width, ax = b['cs']+acs, b['width'], b['ax']
        if elargir and acs:
            xs = [p[0] for c in acs for p in flat(c, 8)]
            gauche, droite = max(0.0, -min(xs)), max(0.0, max(xs)-width)
            if gauche > 0.5 or droite > 0.5:
                gauche = math.ceil(gauche); cs = mv(cs, gauche); ax += gauche; width = int(round(width+gauche+math.ceil(droite)))
        fin[name] = dict(cs=cs, width=width, uni=[uni] if uni else [], case=b['case'], ax=ax, base=base, n_base=len(b['cs']))
        # uni None : une lettre accentuée posée par substitution ; n_base : ses premiers contours sont ceux de la lettre
    return fin


def degager_accents(fin, kern, C, part=0.5, lie=None):
    """UN ACCENT GARDE SON BLANC : entre l'accent d'une lettre et l'encre de sa voisine, au moins `part` fût, crénage
    compris (le crénage, qui juge la paire comme celle de la lettre sans accent, rapprochait « fî », « Tê » jusqu'à un
    quart de fût). La paire s'ouvre de ce qui manque, par pas de 5 u. lie(L, R) : paires qui se lient (jamais crénées)."""
    w = part*C.w
    prof = {n: profile(d['cs']) for n, d in fin.items() if d['cs'] and d['case'] not in ('mark',)}
    accs = {n: profile(d['cs'][d['n_base']:]) for n, d in fin.items() if d.get('n_base') is not None and d['cs'][d['n_base']:]}
    for n, (mnA, mxA) in accs.items():
        for v, (mnV, mxV) in prof.items():
            for L, R, g in ((v, n, lambda k: fin[v]['width']+k+mnA-mxV), (n, v, lambda k: fin[n]['width']+k+mnV-mxA)):
                if fin[L]['case'] == 'lc' and fin[R]['case'] == 'uc': continue
                if lie and lie(L, R): continue
                k = kern.get((L, R), 0); gap = g(k)
                if not (~np.isnan(gap)).any(): continue
                m = float(np.nanmin(gap))
                if m < w: kern[(L, R)] = int(k+math.ceil((w-m)/5.0)*5)
    return kern


def profile(cs):
    mn = np.full(len(YS), np.nan); mx = np.full(len(YS), np.nan)
    for c in cs:
        pts = flat(c, 8)
        for i in range(len(pts)):
            (x1, y1), (x2, y2) = pts[i], pts[(i+1) % len(pts)]
            if y1 == y2: continue
            sel = (YS >= min(y1, y2)) & (YS < max(y1, y2))
            if not sel.any(): continue
            xs = x1+(YS[sel]-y1)*(x2-x1)/(y2-y1); idx = np.where(sel)[0]
            mn[idx] = np.fmin(mn[idx], xs); mx[idx] = np.fmax(mx[idx], xs)
    return mn, mx


def near_all(right_edge, left_edges, reach, step=6.0):
    """Plus petite distance d'encre à encre entre le bord droit d'une lettre (par rang de balayage) et le bord gauche
    de toutes les autres [lettre, rang] — y compris EN BIAIS : un point qui se glisse sous la diagonale d'un 4, une
    virgule sous un bras. Rang par rang seulement, ces deux-là « ne se voient pas » et finissent collés."""
    nsh = int(math.ceil(reach/step)); best = np.full(left_edges.shape[0], 1e9)
    for s in range(-nsh, nsh+1):
        if s == 0: g = right_edge[None, :]+left_edges
        elif s > 0: g = right_edge[None, s:]+left_edges[:, :-s]
        else: g = right_edge[None, :s]+left_edges[:, -s:]
        g = np.where(np.isnan(g), 1e9, g)
        d = g if s == 0 else np.hypot(np.maximum(g, 0.0), abs(s)*step)
        best = np.minimum(best, d.min(axis=1))
    return best


LSET = set('A F K L P R T V W X Y r v w x y k f'.split()) | {'quoteright', 'quotedbl', 'quotesingle', 'period', 'comma', 'quoteleft'}
RSET = set('A J T V W X Y v w x y j'.split()) | {'quoteleft', 'quoteright', 'quotedbl', 'quotesingle', 'period', 'comma'}
# Chiffres PROPORTIONNELS (jamais les tabulaires) : un chiffre ouvert d'un côté se crène contre un autre chiffre — le 7
# et le 4 portent du blanc sous leur bras, le 1 sous son drapeau, le 2 et le 3 devant leur panse (rythme.py : « 74 »,
# « 24 », « 17 » à 1,5 fois le blanc de n n, avant)
FIG_L = {'seven', 'two', 'four'}
FIG_R = {'one', 'two', 'three', 'four', 'seven'}


def contact(gap, w, tip):
    """Part de la boîte de contact qui vaut entre deux lettres : 1 quand deux FLANCS se font face (deux fûts, deux
    panses, un fût et une panse : des « espaces pleins »), `tip` quand ce n'est qu'un BOUT qui avance vers la voisine
    (le pied d'un t, le bras d'un r, la pointe d'un v, un empattement). gap = blanc rang par rang entre les deux
    lettres. On mesure la hauteur sur laquelle elles sont au plus près (à 0,3 trait du plus petit blanc) : un bout fait
    face sur moins d'un trait de haut, un flanc sur bien plus. Entre les deux, la part monte en proportion."""
    if tip >= 1.0: return 1.0
    g = gap[~np.isnan(gap)]
    if not len(g): return tip
    h = float((g <= g.min()+0.3*w).sum())*6.0
    return min(1.0, max(tip, h/(1.2*w)))


def kerning(fin, U, C, opening=False, floor_w=0.0, strength=0.6, tip=1.0, lplus=(), rplus=()):
    """Crénage par profils de blanc : on compare le blanc de chaque paire à celui de HH ou nn.

    Chaque lettre a une BOÎTE DE CONTACT : son encre, épaissie d'une marge. Deux lettres peuvent se rapprocher tant que
    leurs boîtes ne se touchent pas (distance d'encre à encre, biais compris, >= floor). La marge dépend de ce qui se
    fait face (voir contact) : entière entre deux flancs, réduite quand un simple bout avance dans le blanc de la
    voisine. Le blanc qu'une lettre porte (au-dessus du pied d'un t, sous le bras d'un r) rapproche donc sa voisine ;
    deux panses ou deux fûts gardent leur distance."""
    prof, ext = {}, {}
    for n, d in fin.items():
        if d['cs'] and d['case'] not in ('mark',):
            prof[n] = profile(d['cs']); _, y0, _, y1 = bbox(d['cs']); ext[n] = (y0, y1)
    case = lambda n: fin[n]['case']
    sub_ = lambda n: 'H' if case(n) in ('uc', 'fig') else 'n' if case(n) == 'lc' else n
    floor = 0.42*U['lc_S']                                    # plus petite distance tolérée entre deux lettres
    if floor_w: floor = max(floor, floor_w*C.w)               # ... au moins une part du trait (styles serrés, gras)
    floor_all = bool(floor_w)

    def metric(L, R):
        gap = (fin[L]['width']-prof[L][1])+prof[R][0]
        lo, hi = max(ext[L][0], ext[R][0]), min(ext[L][1], ext[R][1])
        z = (YS >= lo) & (YS <= hi)
        if z.sum() < 3: return None
        Dk = 0.44*C.CAP if 'uc' in (case(L), case(R)) else 0.42*C.X
        gz = gap[z]; gz = np.where(np.isnan(gz), Dk, np.minimum(gz, Dk))
        both = ~np.isnan(gap)
        return gz.mean(), (np.min(gap[both]) if both.any() else 1e9)
    out = {}
    LS, RS = LSET | set(lplus), RSET | set(rplus)
    fl = lambda L, R: floor*contact((fin[L]['width']-prof[L][1])+prof[R][0], C.w, tip)
    names = list(prof); idx = {n: i for i, n in enumerate(names)}; NM = None
    if floor_all:                                             # distances en biais, toutes paires, une fois pour toutes
        Rg = np.stack([fin[n]['width']-prof[n][1] for n in names]); Lf = np.stack([prof[n][0] for n in names])
        NM = np.stack([near_all(Rg[i], Lf, floor) for i in range(len(names))])
    for L in prof:
        for R in prof:
            bl, br = fin[L].get('base', L), fin[R].get('base', R)
            bl, br = fin[L].get('cote_d', bl), fin[R].get('cote_g', br)   # variante, ligature : la lettre dont elle a le côté
            cl, cr = case(L), case(R)
            fig_fig = cl == 'fig' and cr == 'fig' and (bl in FIG_L or br in FIG_R) and not getattr(C, 'tabular', False)
            if not (bl in LS or br in RS or fig_fig): continue
            if cl == 'lc' and cr == 'uc': continue
            if 'fig' in (cl, cr) and 'punct' not in (cl, cr) and not fig_fig: continue
            if getattr(C, 'tabular', False) and (bl in CHIFFRES or br in CHIFFRES): continue   # chiffres tabulaires : jamais crénés
            if (sub_(L), sub_(R)) == (L, R): continue
            mm = metric(L, R); rr = metric(sub_(L), sub_(R))
            if mm is None or rr is None: continue
            near = mm[1] if NM is None else min(mm[1], float(NM[idx[L], idx[R]]))
            k = max(strength*(rr[0]-mm[0]), fl(L, R)-near, -0.28*C.CAP)
            if k <= -10 or (opening and k >= 10): out[(L, R)] = int(round(k/5)*5)   # k > 0 : on écarte deux lettres qui se touchent (f + i)
    if opening and floor_all:
        # TOUTES les paires, pas seulement les lettres « à crénage » : quand l'approche est serrée, un bras de f, un
        # point de i, un accent large ou le crochet d'un j peuvent toucher n'importe quelle voisine. Distance d'encre
        # à encre, rang par rang ; trop courte -> on écarte la paire de ce qui manque.
        for i, L in enumerate(names):
            mn = NM[i]
            for j in np.where(mn < 1e8)[0]:
                R = names[j]
                if case(L) == 'lc' and case(R) == 'uc': continue
                if getattr(C, 'tabular', False) and (L in CHIFFRES or R in CHIFFRES) \
                        and case(L) in ('fig', 'punct') and case(R) in ('fig', 'punct'): continue   # 12:45 et 11:11 gardent la même largeur
                cur = out.get((L, R), 0); fl_ = fl(L, R); miss = fl_-(mn[j]+cur)
                if miss >= min(4.0, 0.2*fl_): out[(L, R)] = int(cur+math.ceil(miss/5)*5)
    return out


# ----------------------------------------------------------------------------- substitutions (ligatures, variantes)
def substitutions(P, glyphes=None):
    """Les substitutions de glyphes que DÉCLARENT les recettes du style, au niveau du module, à côté de COMPOSITES :

        LIGATURES = [("t t", "t_t"), ("f f i", "f_f_i")]            # cette suite de lettres devient ce glyphe
        CONTEXTUELLES = [("r", "a c d e g o q", "r.rond")]          # r devient r.rond DEVANT une de ces lettres

    Les glyphes d'arrivée se dessinent dans les recettes comme les autres, sans code Unicode : G('t_t', None).
    Les lettres accentuées assemblées (COMPOSITES) suivent leur lettre de base dans la liste « devant » : r devient
    r.rond devant é comme devant e. Renvoie (ligatures, contextuelles) ; deux listes vides si rien n'est déclaré.
    `glyphes` (les noms dessinés) : s'il est donné, tout nom déclaré doit exister — sinon on s'arrête en le nommant.
    Chacune des deux déclarations peut être une FONCTION du style (def CONTEXTUELLES(P): return [...]) quand la liste
    dépend d'un choix du style : une variante de lettre qui retire une lettre de la liste « devant » (guide 10)."""
    R = recipes(P)
    decl = lambda nom: (lambda v: v(P) if callable(v) else v)(getattr(R, nom, []))
    lig = [(tuple(src.split()), dst) for src, dst in decl('LIGATURES')]
    ctx = []
    for src, devant, dst in decl('CONTEXTUELLES'):
        dv = devant.split()
        dv += [c[0] for c in getattr(R, 'COMPOSITES', []) if c[2] in dv and c[0] not in dv]
        ctx.append((src, tuple(dv), dst))
    if glyphes is not None:
        connus = set(glyphes) | {c[0] for c in getattr(R, 'COMPOSITES', [])}     # dessinés, ou assemblés (lettre + accent)
        for quoi, noms, dst in [('LIGATURES', c, d) for c, d in lig]+[('CONTEXTUELLES', (s_,)+dv, d) for s_, dv, d in ctx]:
            manque = [n for n in noms+(dst,) if n not in connus]
            if manque:
                sys.exit(f"{quoi} : glyphe(s) déclaré(s) mais pas dessiné(s) : {' '.join(manque)} (règle « {' '.join(noms)} -> {dst} »). "
                         f"Dessine-le dans les recettes (G('{manque[0]}', None)) ou retire la règle.")
        for comps, dst in lig:
            if len(comps) < 2: sys.exit(f"LIGATURES : « {' '.join(comps)} -> {dst} » : une ligature remplace au moins deux glyphes")
    return lig, ctx


def apres(P, glyphes=None):
    """Les variantes qui se posent APRÈS une lettre, déclarées par les recettes au niveau du module :

        APRES = [("hyphen", "a b c d e", "hyphen.bdc")]             # hyphen devient hyphen.bdc APRÈS une de ces lettres

    C'est le pendant de CONTEXTUELLES (« devant ») : un signe qui se règle sur la lettre qu'il SUIT — le trait d'union,
    centré sur la hauteur des chiffres, redescend au milieu des minuscules quand il est collé à une minuscule. Les
    lettres accentuées assemblées suivent leur lettre de base. Liste ou fonction du style, comme CONTEXTUELLES."""
    R = recipes(P); v = getattr(R, 'APRES', []); out = []
    if P.get('chasse_fixe'): v = []                   # police de code : le trait d'union reste au niveau du moins
    for src, derriere, dst in (v(P) if callable(v) else v):
        dr = derriere.split()
        dr += [c[0] for c in getattr(R, 'COMPOSITES', []) if c[2] in dr and c[0] not in dr]
        out.append((src, tuple(dr), dst))
    if glyphes is not None:
        connus = set(glyphes) | {c[0] for c in getattr(R, 'COMPOSITES', [])}
        for src, dr, dst in out:
            manque = [n for n in (src,)+dr+(dst,) if n not in connus]
            if manque:
                sys.exit(f"APRES : glyphe(s) déclaré(s) mais pas dessiné(s) : {' '.join(manque)} (règle « {src} -> {dst} »). "
                         f"Dessine-le dans les recettes (G('{manque[0]}', None)) ou retire la règle.")
    return out


def debut_de_mot(P, glyphes=None):
    """Les formes de DÉBUT DE MOT, déclarées par les recettes au niveau du module :

        DEBUT_DE_MOT = ("a b c … z", [("a", "a.debut"), ("o", "o.debut")])   # a devient a.debut s'il ne SUIT PAS une de
                                                                               # ces lettres (début de ligne, après une espace)
    Le pendant d'APRES : APRES pose une forme quand une lettre précède, DEBUT_DE_MOT quand aucune ne précède (une
    écriture attachée commence le mot sans trait d'entrée). Écrit dans calt, après APRES : `ignore sub @mot a'; sub a'
    by a.debut;`. Les lettres accentuées suivent leur lettre de base dans la liste des lettres du mot. Rend (lettres du
    mot, [(glyphe, forme de début)]) ; une liste vide si rien n'est déclaré. Tuple ou fonction du style."""
    R = recipes(P); v = getattr(R, 'DEBUT_DE_MOT', None)
    if not v: return (), []
    mot, regles = v(P) if callable(v) else v
    mot = mot.split(); mot += [c[0] for c in getattr(R, 'COMPOSITES', []) if c[2] in mot and c[0] not in mot]
    regles = [(s_, d_) for s_, d_ in regles]
    if glyphes is not None:
        connus = set(glyphes) | {c[0] for c in getattr(R, 'COMPOSITES', [])}
        manque = [n for n in mot+[x for r in regles for x in r] if n not in connus]
        if manque:
            sys.exit(f"DEBUT_DE_MOT : glyphe(s) déclaré(s) mais pas dessiné(s) : {' '.join(sorted(set(manque)))}. "
                     f"Dessine-le dans les recettes (G('{manque[0]}', None)) ou retire la règle.")
    return tuple(mot), regles


def liaisons(P, glyphes=None):
    """Les formes d'une ÉCRITURE ATTACHÉE selon leurs deux voisines, déclarées par les recettes au niveau du module :

        LIAISONS = ({"sort": "n.s a.s …", "suivante": "a b c …"},            # des classes de glyphes, nommées
                    [("sort", "n", "suivante", "n.ebs"),                     # n suit une forme qui sort ET précède une minuscule
                     ("sort", "n", None, "n.eb"), (None, "n", "suivante", "n.s")])

    Une règle (classe derrière, glyphe, classe devant, forme) pose la forme quand le glyphe suit un glyphe de la classe
    « derrière » ET précède un glyphe de la classe « devant » (None : sans condition de ce côté). Écrites en tête de calt,
    dans l'ordre : pour un glyphe, la première qui convient s'applique ; la lettre d'avant a déjà sa forme, celle d'après
    pas encore. C'est ce qui donne à chaque minuscule sa forme isolée, de début, de milieu ou de fin de mot, ce que
    CONTEXTUELLES (devant) et APRES (derrière) ne font pas seules. Rend ({nom: glyphes}, règles) ; vides sans déclaration.
    Tuple ou fonction du style."""
    R = recipes(P); v = getattr(R, 'LIAISONS', None)
    if not v: return {}, []
    classes, regles = v(P) if callable(v) else v
    classes = {k: tuple(c.split()) for k, c in classes.items()}
    regles = [tuple(r) for r in regles]
    if glyphes is not None:
        connus = set(glyphes) | {c[0] for c in getattr(R, 'COMPOSITES', [])}
        manque = sorted({n for c in classes.values() for n in c if n not in connus}
                        | {x for _, s_, _, d_ in regles for x in (s_, d_) if x not in connus})
        inconnues = sorted({k for a_, _, b_, _ in regles for k in (a_, b_) if k and k not in classes})
        if manque or inconnues:
            sys.exit(f"LIAISONS : glyphe(s) déclaré(s) mais pas dessiné(s) : {' '.join(manque[:12])} ; classes inconnues : "
                     f"{' '.join(inconnues)}. Dessine-les dans les recettes ou retire la règle.")
    return classes, regles


def fonctions(P, glyphes=None):
    """Les fonctions OpenType à la demande (que le logiciel active : chiffres elzéviriens, jeux de formes), déclarées par
    les recettes au niveau du module :

        FONCTIONS = {"onum": [("zero", "zero.onum"), ("one", "one.onum"), …],    # chiffres elzéviriens
                     "ss01": [("a", "a.simple")]}                                    # un jeu de formes

    Chaque entrée remplace un glyphe par un autre quand la fonction est active (CSS : font-variant-numeric: oldstyle-nums
    pour onum, font-feature-settings: "ss01" pour un jeu). Les glyphes d'arrivée se dessinent dans les recettes sans code
    Unicode, comme ceux de LIGATURES. Les chiffres tabulaires (`tabular_figures`) ne touchent que les chiffres par
    défaut : des elzéviriens gardent leur chasse et leur crénage (en texte, « 1908 » ne doit pas se lire « 1 908 »).
    Dictionnaire, ou fonction du style comme CONTEXTUELLES."""
    R = recipes(P); v = getattr(R, 'FONCTIONS', {}); out = {}
    for tag, regles in (v(P) if callable(v) else v).items():
        if len(tag) != 4 or not tag.isalnum():
            sys.exit(f"FONCTIONS : « {tag} » n'est pas un nom de fonction OpenType (quatre lettres ou chiffres : onum, ss01…)")
        out[tag] = [(src, dst) for src, dst in regles]
    if glyphes is not None:
        connus = set(glyphes) | {c[0] for c in getattr(R, 'COMPOSITES', [])}
        for tag, regles in out.items():
            for src, dst in regles:
                manque = [n for n in (src, dst) if n not in connus]
                if manque:
                    sys.exit(f"FONCTIONS : glyphe(s) déclaré(s) mais pas dessiné(s) : {' '.join(manque)} ({tag} : « {src} -> {dst} »). "
                             f"Dessine-le dans les recettes (G('{manque[0]}', None)) ou retire la règle.")
    return out


def cotes(P):
    """{glyphe: (lettre dont il a le côté GAUCHE, lettre dont il a le côté DROIT)} pour les glyphes d'arrivée des
    substitutions : une ligature a le côté gauche de sa première lettre et le côté droit de sa dernière, une variante
    les côtés de la lettre qu'elle remplace. Le crénage les traite alors comme ces lettres (r.rond comme r : un bras
    qui s'avance ; t_t comme t des deux côtés) : ils sont espacés et crénés sans rien déclarer de plus."""
    lig, ctx = substitutions(P); out = {}
    for comps, dst in lig:
        out[dst] = (out.get(comps[0], (comps[0],)*2)[0], out.get(comps[-1], (comps[-1],)*2)[1])
    for src, _, dst in ctx+apres(P):
        out[dst] = out.get(src, (src, src))
    for src, dst in debut_de_mot(P)[1]:
        out[dst] = out.get(src, (src, src))
    for _, src, _, dst in liaisons(P)[1]:
        out[dst] = out.get(src, (src, src))
    for regles in fonctions(P).values():
        for src, dst in regles:
            out.setdefault(dst, out.get(src, (src, src)))
    return out


def features_fea(P, glyphes):
    """Le texte de features OpenType (syntaxe .fea) des substitutions déclarées ; '' si les recettes ne déclarent rien.

    `liga` porte les ligatures, `calt` les variantes contextuelles : toutes deux sont actives par défaut (navigateurs,
    traitements de texte, logiciels de mise en page). Les ligatures passent d'abord : une variante contextuelle voit
    donc le glyphe de ligature, pas ses lettres (pour qu'une ligature change elle aussi devant une ronde, déclare
    ("t_t", "a c d e g o q", "t_t.rond")). La feature `kern` n'est pas écrite ici : fontmake la tire du crénage des
    UFO, comme avant, et l'ajoute à ce texte."""
    lig, ctx = substitutions(P, glyphes); ap = apres(P, glyphes); fx = fonctions(P, glyphes)
    mot, dm = debut_de_mot(P, glyphes)
    cl, li = liaisons(P, glyphes)
    if not lig and not ctx and not ap and not fx and not dm and not li: return ''
    L = ['# écrit par build.py depuis LIGATURES et CONTEXTUELLES des recettes — ne pas modifier à la main',
         'languagesystem DFLT dflt;', 'languagesystem latn dflt;', '']
    if lig:
        L.append('feature liga {')
        for comps, dst in sorted(lig, key=lambda x: -len(x[0])):          # la plus longue d'abord : f f i avant f f
            L.append(f"    sub {' '.join(comps)} by {dst};")
        L += ['} liga;', '']
    if ctx or ap or dm or li:
        for k, noms in cl.items():
            L.append(f"@liaison_{k} = [{' '.join(noms)}];")
        for i, (src, dv, dst) in enumerate(ctx):
            L.append(f"@devant_{i+1} = [{' '.join(dv)}];")
        for i, (src, dr, dst) in enumerate(ap):
            L.append(f"@apres_{i+1} = [{' '.join(dr)}];")
        if dm: L.append(f"@mot = [{' '.join(mot)}];")
        L.append('feature calt {')
        for avant, src, apres_, dst in li:                              # écriture attachée : les deux voisines
            L.append(f"    sub {'@liaison_'+avant+' ' if avant else ''}{src}'{' @liaison_'+apres_ if apres_ else ''} by {dst};")
        for i, (src, dv, dst) in enumerate(ctx):
            L.append(f"    sub {src}' @devant_{i+1} by {dst};")
        for i, (src, dr, dst) in enumerate(ap):
            L.append(f"    sub @apres_{i+1} {src}' by {dst};")
        for src, dst in dm:                                            # début de mot : aucune lettre du mot avant
            L += [f"    ignore sub @mot {src}';", f"    sub {src}' by {dst};"]
        L += ['} calt;', '']
    for tag, regles in sorted(fx.items()):                             # à la demande : onum, ss01…
        L.append(f'feature {tag} {{')
        for src, dst in regles:
            L.append(f"    sub {src} by {dst};")
        L += [f'}} {tag};', '']
    return '\n'.join(L)


# ----------------------------------------------------------------------------- fichiers
def write_ufo(path, P, m, fin, kern, order, fea=''):
    f = ufoLib2.Font(); i = f.info
    i.familyName = P['family']; i.styleName = m['name']; i.unitsPerEm = 1000
    i.ascender, i.descender, i.xHeight, i.capHeight = P['asc'], P['dsc'], P['xh'], P['cap']
    i.versionMajor, i.versionMinor = 4, 0; i.openTypeOS2WeightClass = m['wght']
    i.italicAngle = -m['slant']
    i.openTypeOS2TypoAscender, i.openTypeOS2TypoDescender, i.openTypeOS2TypoLineGap = 950, -270, 0
    i.openTypeHheaAscender, i.openTypeHheaDescender, i.openTypeHheaLineGap = 950, -270, 0
    i.openTypeOS2WinAscent, i.openTypeOS2WinDescent = 1050, 330
    i.openTypeOS2Selection = [7]; i.openTypeOS2VendorID = 'NONE'
    i.postscriptUnderlinePosition, i.postscriptUnderlineThickness = -120, 50
    # LES COORDONNÉES RESTENT PRÉCISES jusqu'à la conversion en TrueType (règle 67) : arrondies à l'unité ici, sur des
    # cubiques à poignées courtes, elles cassaient la tangente aux nœuds (un demi-point sur une poignée de 4 u : 7°) —
    # un escalier sur les bords, à chaque nœud. fontmake arrondit les points TrueType, plus espacés, à la fin.
    R = lambda p: (round(float(p[0]), 2), round(float(p[1]), 2))
    for n in order:
        d = fin[n]; gl = f.newGlyph(n); gl.width = d['width']; gl.unicodes = d['uni']
        pen = gl.getPen()
        for s, g in d['cs']:
            pen.moveTo(R(s))
            for k, x in enumerate(g):
                if x[0] == 'l':
                    if k < len(g)-1: pen.lineTo(R(x[1]))
                else:
                    pen.curveTo(R(x[1]), R(x[2]), R(x[3]))
            pen.closePath()
    f.lib['public.glyphOrder'] = order
    f.kerning.update(kern)
    if fea: f.features.text = fea                  # liga, calt ; fontmake y ajoute kern (crénage ci-dessus)
    if os.path.exists(path): shutil.rmtree(path)
    f.save(path)


def family(P):
    """Tous les masters finis. Renvoie (masters, {nom: glyphes}, soudures, soudures refusées)."""
    ms = design_space(P)
    raw = {m['name']: raw_master(P, m['w'], m['slant']) for m in ms}
    topo = learn_welds(P)
    bad = check_welds(P, topo, list(raw.values()))
    fins, kerns = {}, {}
    upright = {m['wght']: m for m in ms if m['slant'] == 0}
    for m in ms:
        Cu, glu = raw[upright[m['wght']]['name']]
        sp, U = spacing(P, Cu, glu, topo)
        C, gl = raw[m['name']]
        fins[m['name']] = assemble(gl, topo, sp, recipes(P).COMPOSITES, elargir=not (P.get('chasse_fixe') or getattr(recipes(P), 'LIEES', None) or getattr(recipes(P), 'crenage', None)))
        for n, (cg, cd) in cotes(P).items():          # variantes et ligatures : crénées comme la lettre dont elles ont le côté
            if n in fins[m['name']]: fins[m['name']][n].update(cote_g=fins[m['name']].get(cg, {}).get('base', cg),
                                                               cote_d=fins[m['name']].get(cd, {}).get('base', cd))
        if m['slant'] == 0 and P.get('chasse_fixe'):  # chasse fixe : aucun crénage
            kerns[m['wght']] = {}
        elif m['slant'] == 0:
            cren = getattr(recipes(P), 'crenage', None)   # une base qui crène elle-même (en cases entières : modulaire.py)
            kerns[m['wght']] = cren(P, fins[m['name']], C) if cren else \
                kerning(fins[m['name']], U, C, P.get('kern_open', False), P.get('kern_floor', 0.0), P.get('kern_strength', 0.6),
                        P.get('kern_tip', 1.0), P.get('kern_ouvert_droit', '').split(), P.get('kern_ouvert_gauche', '').split())
            lie = getattr(recipes(P), 'LIEES', None)  # écriture attachée : deux lettres qui se lient ne se crénent pas (la
            if lie: kerns[m['wght']] = {k: v for k, v in kerns[m['wght']].items() if not lie(*k)}   # liaison bougerait)
            if not getattr(recipes(P), 'crenage', None):
                degager_accents(fins[m['name']], kerns[m['wght']], C, P.get('accent_blanc', 0.5), lie)
            for src, dv, dst in substitutions(P)[1]:
                # UNE VARIANTE QUI GARDE LA PLACE DE SA LETTRE (g.chasse_de) garde aussi son crénage devant les lettres pour
                # lesquelles elle est dessinée : la voisine reste exactement où elle était, la longueur des mots ne change
                # pas. Mesuré sur sa propre forme, un bras allongé donnerait un crénage plus lâche de 5 u ici ou là. La
                # distance à la voisine est donc celle du DESSIN ; c'est le contrôle CONTACT qui dit si elle est trop courte.
                if getattr(gl.get(dst), 'chasse_de', None) == src:
                    k = kerns[m['wght']]
                    for R_ in dv:
                        k.pop((dst, R_), None)
                        if (src, R_) in k: k[(dst, R_)] = k[(src, R_)]
    return ms, fins, kerns, topo, bad, raw


def main(sp, out):
    P = charger(sp); os.makedirs(out, exist_ok=True); fam = P['family']
    ms, fins, kerns, topo, bad, raw = family(P)
    simp = ''
    if P.get('au_propre'):                            # la mise au propre des points (simplifier.py, règle 67)
        import simplifier
        av, ap = simplifier.simplifier([fins[m['name']] for m in ms], tol=0.5)
        simp = f" | points mis au propre : {av} -> {ap} morceaux"
    first = fins[ms[0]['name']]
    for m in ms[1:]:                                  # garde-fou : la structure DOIT être identique partout
        for n, d in fins[m['name']].items():
            a = [[x[0] for x in g] for _, g in d['cs']]; b = [[x[0] for x in g] for _, g in first[n]['cs']]
            assert a == b, f'structure différente : {n} ({m["name"]})'
    welded = sorted(n for n, t in topo.items() if t)
    print(f"{len(ms)} masters, {len(first)} glyphes | traits droits soudés : {len(welded)} lettres"
          +(f" | soudures refusées (traits laissés superposés) : {sorted(set(bad))}" if bad else '')+simp)
    keys = sorted(set().union(*[set(k) for k in kerns.values()]))
    fea = features_fea(P, first)                      # '' si les recettes ne déclarent aucune substitution
    order = ['.notdef', 'space']+sorted(n for n in first if n not in ('.notdef', 'space'))
    ds = DesignSpaceDocument()
    wgs = sorted({m['wght'] for m in ms}); sls = sorted({m['slnt'] for m in ms})
    dflt = P.get('default_wght', wgs[0])
    ax = AxisDescriptor(); ax.tag, ax.name = 'wght', 'Weight'; ax.minimum, ax.default, ax.maximum = wgs[0], dflt, wgs[-1]
    labels = [(v, n) for v, n in [(100, 'Thin'), (200, 'ExtraLight'), (300, 'Light'), (400, 'Regular'), (500, 'Medium'),
                                  (600, 'SemiBold'), (700, 'Bold'), (800, 'ExtraBold'), (900, 'Black')] if wgs[0] <= v <= wgs[-1]]
    ax.axisLabels = [AxisLabelDescriptor(name=n, userValue=v, elidable=(v == 400)) for v, n in labels]
    ds.addAxis(ax)
    if len(sls) > 1:
        a2 = AxisDescriptor(); a2.tag, a2.name = 'slnt', 'Slant'; a2.minimum, a2.default, a2.maximum = sls[0], 0, 0
        a2.axisLabels = [AxisLabelDescriptor(name='Upright', userValue=0, elidable=True),
                         AxisLabelDescriptor(name='Oblique', userValue=sls[0])]
        ds.addAxis(a2)
    for m in ms:
        path = os.path.join(out, f"{fam}-{m['name'].replace(' ', '')}.ufo")
        k = kerns[m['wght']]
        write_ufo(path, P, m, fins[m['name']], {kk: k.get(kk, 0) for kk in keys}, order, fea)
        s = SourceDescriptor(); s.path = path; s.familyName = fam; s.styleName = m['name']
        s.location = {'Weight': m['wght'], **({'Slant': m['slnt']} if len(sls) > 1 else {})}
        ds.addSource(s)
    for sl in (sls[-1], sls[0]) if len(sls) > 1 else sls:
        for v, n in labels:
            i = InstanceDescriptor(); i.familyName = fam
            i.styleName = (n+(' Oblique' if sl else '')).replace('Regular Oblique', 'Oblique')
            i.userLocation = {'Weight': v, **({'Slant': sl} if len(sls) > 1 else {})}
            ds.addInstance(i)
    dsp = os.path.join(out, f'{fam}.designspace'); ds.write(dsp)
    tags = ''.join(['slnt,' if len(sls) > 1 else '', 'wght'])
    ttf = os.path.join(out, f'{fam}[{tags}].ttf')
    r = subprocess.run(['fontmake', '-m', dsp, '-o', 'variable', '--output-path', ttf], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-3000:]); sys.exit(1)
    f = TTFont(ttf)
    for gn in f.getGlyphOrder():                      # les contours se chevauchent : on le dit au moteur de rendu
        g = f['glyf'][gn]
        if g.numberOfContours > 0: g.flags[0] |= flagOverlapSimple
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000F}; f['gasp'] = gasp
    prep = newTable('prep'); prep.program = ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); f['prep'] = prep
    f['maxp'].maxStackElements = max(2, getattr(f['maxp'], 'maxStackElements', 0))
    if P.get('chasse_fixe'):                          # la police se déclare à chasse fixe (post.isFixedPitch, panose)
        import opt_chasse_fixe; opt_chasse_fixe.drapeaux(P, f)
    f.save(ttf); f.flavor = 'woff2'; f.save(ttf.replace('.ttf', '.woff2'))
    if fea:
        lig, ctx = substitutions(P); ctx = ctx+apres(P); fx = fonctions(P); dm = debut_de_mot(P)[1]; li = liaisons(P)[1]
        arr = {d for _, d in lig} | {d for _, _, d in ctx} | {d for r in fx.values() for _, d in r} | {d for _, d in dm} | {d for *_, d in li}
        sans = sorted(n for n in first if not first[n]['uni'] and n in arr)
        print(f"substitutions : {len(lig)} ligature(s) (liga), {len(ctx)} variante(s) contextuelle(s) (calt)"
              + (f", {len(dm)} forme(s) de début de mot (calt)" if dm else '')
              + (f", {len(li)} règle(s) de liaison (calt, {len({d for *_, d in li})} formes liées)" if li else '')
              + ''.join(f", {tag} ({len(r)})" for tag, r in sorted(fx.items())) + f" | glyphes sans code Unicode : {' '.join(sans[:20])}" + (f" … ({len(sans)})" if len(sans) > 20 else ''))
    print('OK', ttf, '| paires de crénage', len(keys))
    return ttf


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
