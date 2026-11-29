"""faire.py — LA commande : contrôler, construire, tirer une épreuve et une page d'essai.

    python3 faire.py ma-police.json

Dans l'ordre :
  1. CONTRÔLES (check.py) : chaque alerte nomme la lettre, la graisse et le défaut. Voir guides/06-controles.md.
  2. IDENTITÉ : si le style vient d'une base ("base_de"), part des lettres qui diffèrent de la base.
     Une police qui est la base renommée n'est pas une police.
  3. CONSTRUCTION (build.py) : out_<nom>/<Famille>[wght].ttf et .woff2 (police variable).
  4. ÉPREUVE : out_<nom>/epreuve.png — à REGARDER en entier.
  5. PAGE D'ESSAI : out_<nom>/page.html — la police, à côté de celles de la forge.

La dernière ligne dit LIVRABLE ou PAS ENCORE LIVRABLE, et pourquoi. On ne livre jamais une police « pas encore livrable »
sans le dire : on corrige, ou on explique ce qui reste.
"""
import json, os, re, subprocess, sys
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
SEUIL_IDENTITE = 0.40          # au moins 40 % des lettres doivent différer de la base


def _formes(P):
    import build as B, check as K
    from pen import flat
    C, gl = B.raw_master(P, B.stroke_at(P, P['default_wght']), 0.0)
    out = {}
    for n, g in gl.items():
        cs = B.contours_of(g, {})
        if not cs: continue
        outs, holes = K.union(cs, 16)
        pts = np.array([p for o in outs+holes for p in o], dtype=float)
        if len(pts) < 3: continue
        aire = sum(abs(_aire(o)) for o in outs)-sum(abs(_aire(h)) for h in holes)
        out[n] = (pts-[pts[:, 0].min(), 0.0], aire, pts[:, 0].max()-pts[:, 0].min())
    return out, P['xh']


def _aire(p):
    return 0.5*sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(p, p[1:]+p[:1]))


def identite(P):
    """Part des glyphes dont la forme diffère de celle de la base (largeur, aire ou contour), à la graisse par défaut."""
    import nouveau
    base = nouveau.BASES.get(P.get('base_de', ''))
    if not base: return None
    from style import charger
    A, _ = _formes(charger(os.path.join(ICI, base['style']))); N, xh = _formes(P)
    diff, communs = [], [n for n in N if n in A]
    for n in communs:
        pa, aa, wa = A[n]; pn, an, wn = N[n]
        if abs(wn-wa) > 0.03*max(wa, 1) or abs(an-aa) > 0.04*max(aa, 1): diff.append(n); continue
        d = np.sqrt(((pn[:, None, :]-pa[None, :, :])**2).sum(-1)).min(1).max()     # plus grand écart d'un point au contour de la base
        if d > 0.035*xh: diff.append(n)
    return len(diff)/max(len(communs), 1), sorted(set(communs)-set(diff))


def main(style_path, extra_args):
    from style import charger
    P = charger(style_path); nom = os.path.splitext(os.path.basename(style_path))[0]; out = os.path.join(ICI, 'out_'+nom)
    raisons = []

    print('── 1. CONTRÔLES ' + '─'*60)
    r = subprocess.run([sys.executable, os.path.join(ICI, 'check.py'), style_path]+extra_args, capture_output=True, text=True, cwd=ICI)
    print(r.stdout.rstrip() or r.stderr[-3000:])
    if r.returncode and not r.stdout.strip():
        print('\nPAS ENCORE LIVRABLE : le contrôle a planté (erreur ci-dessus). Une recette ne se trace pas : lis la dernière ligne '
              'de l\'erreur, elle nomme le fichier et la ligne.'); sys.exit(1)
    alertes = [l for l in r.stdout.splitlines() if l.startswith('⚠')]
    if alertes: raisons.append(f"{len(alertes)} alerte(s) de contrôle ({', '.join(sorted({l.split()[1] for l in alertes}))})")

    print('\n── 2. IDENTITÉ ' + '─'*61)
    idt = identite(P)
    if idt is None:
        print('pas de base déclarée ("base_de") : non mesurée')
    else:
        part, memes = idt
        print(f"{part*100:.0f} % des lettres diffèrent de la base « {P['base_de']} »"
              + (f" ; identiques à la base : {' '.join(memes[:40])}{' …' if len(memes) > 40 else ''}" if memes else ''))
        if part < SEUIL_IDENTITE:
            raisons.append(f"la police est presque la base renommée ({part*100:.0f} % de lettres différentes, il en faut {SEUIL_IDENTITE*100:.0f} %) : "
                           "décide ses signatures et dessine-les (guides/03-reglages-et-signatures.md)")
    if 'À ÉCRIRE' in P.get('brief', ''):
        raisons.append('le "brief" du style n\'est pas écrit (projet, usage, signatures)')

    print('\n── 3. CONSTRUCTION ' + '─'*57)
    r = subprocess.run([sys.executable, os.path.join(ICI, 'build.py'), style_path, out], capture_output=True, text=True, cwd=ICI)
    print((r.stdout.strip() or r.stderr[-3000:]).splitlines()[-1] if (r.stdout.strip() or r.stderr.strip()) else '')
    m = re.search(r'^OK (.+?\.ttf)', r.stdout, re.M)
    if not m:
        print(r.stderr[-3000:]); print('\nPAS ENCORE LIVRABLE : la construction a échoué (erreur ci-dessus).'); sys.exit(1)
    ttf = m.group(1); ttf = ttf if os.path.isabs(ttf) else os.path.join(ICI, ttf)

    print('\n── 4. ÉPREUVE ' + '─'*62)
    import epreuve
    epreuve.standard(ttf, os.path.join(out, 'epreuve.png'))

    print('\n── 5. PAGE D\'ESSAI ' + '─'*57)
    import mk_atelier
    man = os.path.join(out, 'essai.json')
    json.dump([dict(name=P['family'], woff2=ttf.replace('.ttf', '.woff2'), group='Nouvelle',
                    desc=P.get('brief', '')[:220])], open(man, 'w', encoding='utf-8'), ensure_ascii=False)
    mk_atelier.main(os.path.join(out, 'page.html'), man, devant=True)

    print('\n' + '═'*76)
    print(f"police : {ttf}\n         {ttf.replace('.ttf', '.woff2')}")
    if raisons:
        print('PAS ENCORE LIVRABLE :\n  - ' + '\n  - '.join(raisons)); sys.exit(1)
    print('LIVRABLE : aucun contrôle en alerte. Reste à REGARDER l\'épreuve (out_%s/epreuve.png) avant de livrer.' % nom)


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
