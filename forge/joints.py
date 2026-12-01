"""joints.py — vérifier, sur la police CONSTRUITE, ses ligatures et ses variantes contextuelles (guide 10).

    python3 joints.py police.ttf                 ce que la police substitue, et si tout se comporte comme prévu
    python3 joints.py police.ttf avant.ttf       en plus : features coupées, redonne-t-elle la police d'avant ?

    python3 joints.py "out_encre/Encre[wght].ttf" "polices/alpha-test/Encre[wght].ttf"

Le texte est mis en forme par HarfBuzz, comme dans un navigateur. Lu dans la police elle-même (table GSUB), puis vérifié :
  SUBSTITUTIONS  chaque suite déclarée donne bien son glyphe ; une variante contextuelle se pose devant chacune de ses
                 lettres (accents compris), et nulle part ailleurs (devant n, i, s, une espace, une capitale).
  LONGUEUR       ce dont un mot s'allonge (+) ou raccourcit (−) quand la substitution s'applique, aux graisses mini,
                 défaut et maxi. Une variante qui garde la place de sa lettre (g.chasse_de) doit donner 0 partout.
                 Une ligature dessinée au pas de la police reste à quelques unités ; au-delà de 20 u, c'est signalé :
                 le pas d'une formule est à revoir, ou un bout de la ligature échappe à l'approche (il sort de la
                 hauteur d'x : la lettre suivante vient alors bien trop près).
  CRÉNAGE        le crénage s'applique toujours, y compris contre une ligature et une variante.
  AVANT          (avec avant.ttf) features `liga` et `calt` coupées : mêmes glyphes, mêmes chasses, mêmes contours, même
                 crénage que la police d'avant, pour toutes les paires de caractères. C'est ce que verra un logiciel
                 qui n'active pas ces features.
La dernière ligne dit TOUT EST CONFORME, ou le nombre d'écarts ; le code de sortie suit.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import itertools
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.varLib.instancer import instantiateVariableFont

SANS = {'liga': False, 'calt': False}
TEXTE = ("Voyez ce jeu exquis : wallon, théâtre, où ? Élève zélé, déjà fêté à Noël : çà, l'aïeul, garçon. AVATAR Tokyo « 14,50 € » "
         "attendre lettre effort fictif office rare travail ration carte forêt trifft Schifffahrt Hamburgefonstiv")


class Police:
    def __init__(self, chemin):
        import uharfbuzz as hb
        self.hb = hb; self.chemin = chemin; self.tt = TTFont(chemin)
        self.face = hb.Face(hb.Blob.from_file_path(chemin)); self.ordre = self.tt.getGlyphOrder()
        self.car = {}
        for code, nom in sorted(self.tt.getBestCmap().items()): self.car.setdefault(nom, chr(code))
        ax = next((a for a in self.tt['fvar'].axes if a.axisTag == 'wght'), None) if 'fvar' in self.tt else None
        self.graisses = list(dict.fromkeys((int(ax.minValue), int(ax.defaultValue), int(ax.maxValue)))) if ax else [400]

    def forme(self, txt, wght, feats=None):
        """(noms des glyphes, longueur, chasses) du texte mis en forme à cette graisse."""
        f = self.hb.Font(self.face)
        if 'fvar' in self.tt: f.set_variations({'wght': wght})
        b = self.hb.Buffer(); b.add_str(txt); b.guess_segment_properties(); self.hb.shape(f, b, feats or {})
        return [self.ordre[i.codepoint] for i in b.glyph_infos], sum(p.x_advance for p in b.glyph_positions), [p.x_advance for p in b.glyph_positions]

    def substitutions(self):
        """(ligatures [(suite de caractères, glyphe)], contextuelles [(caractère, glyphe, caractères devant lesquels,
        caractères derrière lesquels — '' sans contexte arrière, None si aucun caractère ne donne un glyphe du contexte)])"""
        lig, ctx = [], []
        if 'GSUB' not in self.tt: return lig, ctx
        LL = self.tt['GSUB'].table.LookupList.Lookup
        for lk in LL:
            for st in lk.SubTable:
                st = getattr(st, 'ExtSubTable', st)
                if hasattr(st, 'ligatures'):
                    for premier, ligs in st.ligatures.items():
                        for lg in ligs:
                            noms = [premier]+list(lg.Component)
                            if all(n in self.car for n in noms): lig.append((''.join(self.car[n] for n in noms), lg.LigGlyph))
                elif hasattr(st, 'InputCoverage') and getattr(st, 'LookAheadCoverage', None):
                    cible = {}
                    for rec in st.SubstLookupRecord:
                        for s2 in LL[rec.LookupListIndex].SubTable: cible.update(getattr(getattr(s2, 'ExtSubTable', s2), 'mapping', {}))
                    devant = ''.join(self.car[n] for n in st.LookAheadCoverage[0].glyphs if n in self.car)
                    arr = getattr(st, 'BacktrackCoverage', None)
                    derriere = (''.join(self.car[n] for n in arr[0].glyphs if n in self.car) or None) if arr else ''
                    for a in st.InputCoverage[0].glyphs:
                        if a in self.car and a in cible: ctx.append((self.car[a], cible[a], devant, derriere))
        return sorted(lig, key=lambda x: (-len(x[0]), x[0])), ctx


def verifier(chemin, avant=None):
    try: N = Police(chemin)
    except ImportError: sys.exit("joints.py a besoin de HarfBuzz : pip install uharfbuzz")
    lig, ctx = N.substitutions(); ecarts = []; gs = N.graisses; g0 = gs[min(1, len(gs)-1)]
    def dit(ok, quoi, detail=''):
        if not ok: ecarts.append(quoi)
        print(f"  {'ok ' if ok else 'NON'} {quoi}" + (f" — {detail}" if detail else ''))
    print(f"{os.path.basename(chemin)} : {len(lig)} ligature(s), {len(ctx)} variante(s) contextuelle(s) ; graisses vérifiées : {', '.join(map(str, gs))}")
    import liaisons                                   # écriture attachée : chaque paire de minuscules se lie-t-elle
    att = liaisons.verifier(N, dit)                   # sans trou ni bosse ? (None : la police n'est pas attachée ; les
    if not lig and not ctx:                           # écarts sont comptés par dit, une ligne par graisse)
        print("  la police n'a ni ligature ni variante contextuelle (pas de feature liga / calt) : rien à vérifier ici" if att is None
              else "  pas de ligature ni de variante posée devant une lettre : les formes posées par calt sont vérifiées ci-dessus")
        if not avant:
            if att is not None: print("TOUT EST CONFORME" if not ecarts else f"{len(ecarts)} ÉCART(S) — lignes « NON » ci-dessus")
            return ecarts

    if lig or ctx: print("SUBSTITUTIONS")
    faux = [(s, N.forme(s, g0)[0]) for s, d in lig if N.forme(s, g0)[0] != [d]]
    if lig: dit(not faux, f"{len(lig)} ligature(s) : " + ' '.join(s for s, _ in lig), '; '.join(f"« {s} » donne {' '.join(g)}" for s, g in faux[:4]))
    # Une variante à contexte ARRIÈRE (l'entrée d'une liaison : a.ebs = un a qui reçoit un trait de la famille b et sort)
    # ne se pose qu'après certaines formes, elles-mêmes posées par calt : la tester seule, c'est la trouver « absente ».
    # Dans une écriture attachée, LIAISONS ci-dessus l'a vérifiée paire par paire ; ailleurs, on la teste derrière un
    # caractère qui donne un glyphe de son contexte, s'il en est un.
    arriere = [x for x in ctx if x[3] != '']
    if arriere and att is not None:
        dit(True, f"{len(arriere)} variante(s) à contexte arrière (entrées de liaison) : vérifiées en contexte par LIAISONS ci-dessus")
    ctx_seuls = [x for x in ctx if x[3] == '' or att is None]
    for a, d, devant, derriere in ctx_seuls:
        if derriere is None:
            dit(True, f"{a} devient {d} (contexte arrière fait de variantes) : pas de caractère pour le poser seul, non testé"); continue
        av = derriere[:1]; i_ = len(av)
        # une écriture attachée peut poser une forme PLUS PRÉCISE de la même variante (r.sk : r qui sort vers l'entrée
        # du s, à la place de r.s) : elle compte
        pose = lambda g_: g_ == d or (att is not None and g_.startswith(d))
        rate = [c for c in devant if not pose(N.forme(av+a+c, g0)[0][i_])]
        dit(not rate, f"{a} devient {d} devant {' '.join(devant)}", "pas devant : " + ' '.join(rate) if rate else '')
        ailleurs = [c for c in 'nisuvlt .,' + 'AOH' + a if c not in devant and (c == ' ' or ord(c) in N.tt.getBestCmap())]
        trop = [c for c in ailleurs if N.forme(av+a+c, g0)[0][i_] == d] + (['(seul)'] if N.forme(av+a, g0)[0][i_] == d else [])
        dit(not trop, f"{a} reste {a} ailleurs (devant {' '.join(repr(c) if c == ' ' else c for c in ailleurs)}, en fin de mot)", "posé à tort devant : " + ' '.join(trop) if trop else '')

    if lig or ctx: print("LONGUEUR — mot avec la substitution − mot sans, en unités, aux graisses " + ' / '.join(map(str, gs)))
    for s, d in lig:
        e = [N.forme('n'+s+'n', w)[1]-N.forme('n'+s+'n', w, SANS)[1] for w in gs]
        # Un joint RESSERRE : une fois les barres réunies, elles n'ont plus à se tenir à distance, le second fût vient
        # là où se placerait un fût nu. Le mot raccourcit donc, c'est voulu. Ce qui est à revoir : un mot qui s'ALLONGE
        # de plus de 20 u (le joint écarte les lettres), ou qui raccourcit de plus de 120 u (elles s'écrasent).
        dit(max(e) <= 20 and min(e) >= -120, f"{d:8s} « n{s}n »  " + ' / '.join(f'{x:+d}' for x in e) + ('   (resserré par le joint)' if min(e) < -20 else ''),
            "le joint écarte les lettres de plus de 20 u, ou les resserre de plus de 120 u : le pas de la ligature est à revoir" if not (max(e) <= 20 and min(e) >= -120) else '')
    for a, d, devant, _ in ctx_seuls:
        e = {c: [N.forme('n'+a+c+'n', w)[1]-N.forme('n'+a+c+'n', w, SANS)[1] for w in gs] for c in devant}
        pire = max(abs(x) for v in e.values() for x in v); bouge = [c for c, v in e.items() if any(v)]
        print(f"  {'ok ' if pire == 0 else '···'} {d:8s} devant {len(devant)} lettres : " + ("0 partout — la lettre qui suit ne bouge pas" if pire == 0 else
              f"jusqu'à {pire} u (devant {' '.join(bouge[:8])}) — normal pour une variante laissée à l'approche optique ; avec g.chasse_de, ce devrait être 0"))

    print("CRÉNAGE")
    # Dans une écriture attachée, deux lettres LIÉES ne se crènent pas : c'est la liaison qui fixe leur distance (règle 47).
    essais = ['AV', 'To'] + [s+'v' for s, _ in lig[-2:]] + ['V'+s for s, _ in lig[-1:]] + ['T'+x[0]+x[2][0] for x in ctx_seuls[:1]] \
        + ([x[0]+x[2][0]+'v' for x in ctx_seuls[:1]] if att is None else [])
    for t in essais:
        if any(c != ' ' and ord(c) not in N.tt.getBestCmap() for c in t): continue
        avec, sans = N.forme(t, g0), N.forme(t, g0, {'kern': False})
        dit(avec[1] != sans[1], f"« {t} » ({' '.join(avec[0])})", f"{avec[1]} u avec le crénage, {sans[1]} u sans")

    if avant:
        V = Police(avant); print(f"AVANT — features liga et calt coupées, contre {os.path.basename(avant)}")
        pire = 0; memes = True
        for w in gs:
            a, b = N.forme(TEXTE, w, SANS), V.forme(TEXTE, w)
            memes &= a[0] == b[0]; pire = max(pire, abs(a[1]-b[1]), max(abs(x-y) for x, y in zip(a[2], b[2])) if len(a[2]) == len(b[2]) else 9999)
        dit(memes and pire == 0, f"texte d'essai ({len(TEXTE)} signes) : mêmes glyphes, mêmes chasses", f"plus grand écart {pire} u" if pire else '')
        anciens = V.ordre
        dit(set(anciens) <= set(N.ordre) and N.tt.getBestCmap() == V.tt.getBestCmap(), f"les {len(anciens)} glyphes d'avant sont là, même table de caractères ({len(N.ordre)-len(anciens)} glyphe(s) en plus)")
        diff = []
        for w in gs + ([(gs[0]+gs[-1])//2+25] if len(gs) > 1 else []):
            iN, iV = (instantiateVariableFont(TTFont(p), {'wght': w}) if 'fvar' in N.tt else TTFont(p) for p in (chemin, avant))
            sN, sV = iN.getGlyphSet(), iV.getGlyphSet()
            for n in anciens:
                pa, pb = RecordingPen(), RecordingPen(); sN[n].draw(pa); sV[n].draw(pb)
                if pa.value != pb.value or iN['hmtx'][n] != iV['hmtx'][n]: diff.append(f'{n}@{w}')
        dit(not diff, f"contours et chasses des {len(anciens)} glyphes d'avant identiques dans le fichier (graisses des masters et une intermédiaire)", ' '.join(diff[:10]))
        cars = [c for c in V.car.values() if c not in '  ']; pire = 0; n = 0
        for w in gs:
            for a_, b_ in itertools.product(cars, cars):
                pire = max(pire, abs(N.forme(a_+b_, w, SANS)[1]-V.forme(a_+b_, w)[1])); n += 1
        dit(pire == 0, f"crénage : les {n} paires de caractères ont la même longueur qu'avant", f"plus grand écart {pire} u" if pire else '')
    print("TOUT EST CONFORME" if not ecarts else f"{len(ecarts)} ÉCART(S) — lignes « NON » ci-dessus")
    return ecarts


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    sys.exit(1 if verifier(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None) else 0)
