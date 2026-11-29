"""empreinte.py — l'empreinte d'une police : un hash de TOUS ses contours, à tous les masters.

    python3 empreinte.py <style.json> [autres styles]          affiche l'empreinte de chaque style
    python3 empreinte.py --ecrire avant.json <styles...>       l'écrit dans un fichier (glyphe par glyphe)
    python3 empreinte.py --comparer avant.json <styles...>     compare à un fichier écrit plus tôt

Sert à PROUVER qu'un changement d'outillage ou de recettes n'a pas déplacé un seul point des formes existantes
(par exemple : ajouter une variante de lettre sans toucher à la forme par défaut). L'empreinte couvre, pour chaque
master (graisse × pente) : les contours de chaque glyphe (accents composés compris), sa chasse, et le crénage.
Les coordonnées sont prises telles quelles (repr des flottants) : un écart d'un millième d'unité change l'empreinte.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import hashlib, json


def empreinte(chemin):
    """{'total': hash, 'glyphes': {nom: hash}, 'crenage': hash, 'masters': n} pour un style."""
    import build as B
    from style import charger
    P = charger(chemin)
    ms, fins, kerns, topo, bad, raw = B.family(P)
    par = {}
    for m in ms:
        for n, d in sorted(fins[m['name']].items()):
            par.setdefault(n, hashlib.sha256()).update(repr((m['name'], d['cs'], d['width'], d['ax'])).encode())
    gl = {n: h.hexdigest()[:16] for n, h in sorted(par.items())}
    kr = hashlib.sha256(repr(sorted((wg, sorted(k.items())) for wg, k in kerns.items())).encode()).hexdigest()[:16]
    tot = hashlib.sha256(repr((sorted(gl.items()), kr)).encode()).hexdigest()[:16]
    return dict(total=tot, glyphes=gl, crenage=kr, masters=len(ms))


def main(a):
    mode = None; fichier = None
    if a and a[0] in ('--ecrire', '--comparer'):
        if len(a) < 3: sys.exit(__doc__)
        mode, fichier, a = a[0], a[1], a[2:]
    if not a: sys.exit(__doc__)
    res = {os.path.basename(s): empreinte(s) for s in a}
    if mode == '--ecrire':
        os.makedirs(os.path.dirname(os.path.abspath(fichier)), exist_ok=True)
        json.dump(res, open(fichier, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    ref = json.load(open(fichier, encoding='utf-8')) if mode == '--comparer' else {}
    ok = True
    for s, e in res.items():
        ligne = f"{s:22s} {e['masters']:2d} masters, {len(e['glyphes'])} glyphes   empreinte {e['total']}   crénage {e['crenage']}"
        if mode == '--comparer':
            r = ref.get(s)
            if r is None: ligne += '   (absent du fichier de comparaison)'; ok = False
            elif r['total'] == e['total']: ligne += '   IDENTIQUE'
            else:
                diff = sorted(n for n in set(r['glyphes']) | set(e['glyphes']) if r['glyphes'].get(n) != e['glyphes'].get(n))
                ligne += f"   DIFFÉRENT : {len(diff)} glyphe(s) {' '.join(diff[:30])}" + ('' if r['crenage'] == e['crenage'] else ' + crénage'); ok = False
        print(ligne)
    if mode == '--ecrire': print(f"écrit -> {fichier}")
    if mode == '--comparer':
        print("Aucun point n'a bougé." if ok else "Des formes ont changé (liste ci-dessus)."); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main(sys.argv[1:])
