"""faire.py — LA commande : contrôler, construire, tirer une épreuve et une page d'essai.

    python3 faire.py ma-police.json [--comparer]

Dans l'ordre :
  0. STYLE : le fichier de style est-il complet et cohérent (usage décidé, graisse par défaut existante...) ?
  1. CONTRÔLES (check.py) : chaque alerte nomme la lettre, la graisse et le défaut. Voir guides/06-controles.md.
  2. IDENTITÉ : si le style vient d'une base ("base_de"), deux mesures. « Écart à la base » : part des lettres qui
     diffèrent de la base telle qu'elle est livrée. « Dessin » : les lettres et chiffres dont la RECETTE a changé (la
     police comparée à ce que les recettes de la base donneraient avec les mêmes réglages). Changer une largeur ou une
     hauteur d'x déplace toutes les lettres sans en redessiner aucune : la première mesure monte, la seconde reste à zéro.
     Une police qui est la base renommée, ou la base avec d'autres proportions, n'est pas une police.
     Les variantes de lettres choisies par le style ("variantes": {"a": "un-etage"}) sont affichées ici. Ce sont des
     réglages : la base est tracée avec le même choix, la lettre ne compte donc pas parmi les lettres redessinées.
  3. CONSTRUCTION (build.py) : out_<nom>/<Famille>[wght].ttf et .woff2 (police variable). Si les recettes déclarent
     des ligatures ou des variantes contextuelles (guide 10), une ligne « substitutions : … » le rappelle.
  4. ÉPREUVES : out_<nom>/epreuve.png (grand corps, toutes les graisses, la pente s'il y en a une) et
     out_<nom>/epreuve-petit.png (texte en petit corps, à l'échelle 1) — à REGARDER en entier. Les "mots" du style
     (le nom du projet, un titre type) sont en tête de l'épreuve ; un caractère qu'ils demandent et que la police n'a
     pas empêche LIVRABLE.
  5. PAGE D'ESSAI : out_<nom>/page.html — la police seule ; avec --comparer, à côté de celles de la forge. Une police
     à ligatures ou à variantes contextuelles y reçoit un texte d'exemple « Joints » (les mots MOTS_JOINTS de ses
     recettes, sinon les suites de lettres lues dans la police) ; l'épreuve standard les montre déjà, avec puis sans.

La dernière ligne dit LIVRABLE ou PAS ENCORE LIVRABLE, et pourquoi. On ne livre jamais une police « pas encore livrable »
sans le dire : on corrige, ou on explique ce qui reste.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # marche aussi avec python3 -I (mode isolé)
import json, os, re, subprocess, sys
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
SEUIL_IDENTITE = 0.40          # au moins 40 % des lettres doivent différer de la base telle qu'elle est livrée
SEUIL_DESSIN = 12              # et au moins 12 lettres ou chiffres doivent avoir une recette redessinée (pas seulement d'autres réglages)
LETTRES = list('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')+['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']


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


def _differents(A, N, xh):
    """Les glyphes de N dont la forme n'est pas celle de A (largeur, aire ou contour) ; un glyphe absent de A est nouveau."""
    diff = []
    for n in N:
        if n not in A: diff.append(n); continue
        pa, aa, wa = A[n]; pn, an, wn = N[n]
        if abs(wn-wa) > 0.03*max(wa, 1) or abs(an-aa) > 0.04*max(aa, 1): diff.append(n); continue
        d = np.sqrt(((pn[:, None, :]-pa[None, :, :])**2).sum(-1)).min(1).max()     # plus grand écart d'un point au contour de la base
        if d > 0.035*xh: diff.append(n)
    return diff


def identite(P):
    """(part des glyphes qui diffèrent de la base livrée, lettres et chiffres dont la recette a changé, lettres et
    chiffres au dessin inchangé), à la graisse par défaut. None si le style ne vient pas d'une base."""
    import nouveau
    base = nouveau.BASES.get(P.get('base_de', ''))
    if not base: return None
    from style import charger
    PB = charger(os.path.join(ICI, base['style']))
    A, _ = _formes(PB); N, xh = _formes(P)
    ecart = len(_differents(A, N, xh))/max(len(N), 1)
    Q = dict(P); Q['recipes'] = PB.get('recipes', 'glyphs')          # les recettes de la base, avec les réglages de la police
    if 'variantes' in Q:
        # ... y compris ses VARIANTES : la base est dessinée avec le même choix (a à un étage contre a à un étage), donc
        # une variante choisie ne compte pas comme une lettre redessinée. Une variante que la police a ajoutée à SES
        # recettes et que la base ne connaît pas est retirée : la base garde sa forme, la lettre compte comme redessinée.
        import importlib, variantes as V
        Q['variantes'] = V.connues(Q, getattr(importlib.import_module(Q['recipes']), 'VARIANTES', {}))
    try: D, _ = _formes(Q)
    except Exception: return ecart, None, []
    redessines = set(_differents(D, N, xh))
    return ecart, [n for n in LETTRES if n in redessines], [n for n in LETTRES if n in N and n not in redessines]


def variantes_du_style(P):
    """(lignes à afficher, erreur ou None) : les variantes de lettres que le style choisit, parmi celles de ses recettes."""
    import importlib, variantes as V
    try: VAR = getattr(importlib.import_module(P.get('recipes', 'glyphs')), 'VARIANTES', {})
    except Exception: return [], None
    try: V.verifier(P, VAR, P.get('recipes', 'glyphs'))
    except V.VarianteInconnue as e: return [], str(e)
    if P.get('chasse_fixe'):                          # chasse fixe : ses formes par défaut, et les lettres qu'elle redessine
        import opt_chasse_fixe; return opt_chasse_fixe.variantes_affichees(P, VAR), None
    ch = V.choisies(P, VAR)
    return [f"{l} = {n}" + ('' if d else f" (forme par défaut de ces recettes : {V.defaut(VAR, l)})") for l, (n, d) in ch.items()], None


def joints_de_la_page(page, P, ttf):
    """Si la police a des ligatures ou des variantes contextuelles, ajoute à la page d'essai un texte d'exemple
    « Joints » où elles apparaissent : les mots que les recettes proposent (MOTS_JOINTS, au niveau du module), sinon les
    suites de lettres lues dans la police. Rend le texte ajouté ('' si la police n'a pas de joints, ou si le gabarit de
    la page n'a plus sa liste d'exemples : on le dit alors, on ne casse pas la page)."""
    import importlib, epreuve
    suites = epreuve.joints(ttf)
    if not suites: return ''
    try: mots = getattr(importlib.import_module(P.get('recipes', 'glyphs')), 'MOTS_JOINTS', '')
    except Exception: mots = ''
    texte = mots or suites
    html = open(page, encoding='utf-8').read()
    i = html.find('const SAMPLES = ['); j = html.find('\n];', i)
    if i < 0 or j < 0:
        print("(le gabarit de la page d'essai n'a plus sa liste SAMPLES : texte « Joints » non ajouté — tape dans la page : " + texte + ")")
        return ''
    html = html[:j] + ',\n  ["Joints", ' + json.dumps(texte, ensure_ascii=False) + ']' + html[j:]
    open(page, 'w', encoding='utf-8').write(html)
    return texte


def valider(P):
    """Les erreurs de style qui, sinon, donnent une erreur obscure plus loin. Rend la liste des problèmes."""
    pb = []
    for k in ('family', 'weights', 'default_wght', 'xh', 'cap', 'asc', 'dsc'):
        if k not in P: pb.append(f'il manque "{k}" dans le style')
    if pb: return pb
    _, err = variantes_du_style(P)
    if err: pb.append(err + ' (python3 aide.py variantes <style>.json)')
    if P.get('chasse_fixe') or 'cellule' in P:        # option chasse fixe (opt_chasse_fixe.py)
        import opt_chasse_fixe; pb += opt_chasse_fixe.valider(P)
    cles = list(P['weights'])
    if str(P['default_wght']) not in cles:
        pb.append(f'"default_wght" vaut {P["default_wght"]} mais ce n\'est pas une des graisses de "weights" ({", ".join(cles)}) : '
                  'la graisse par défaut doit être un master')
    vals = [P['weights'][k] for k in sorted(cles, key=float)]
    if any(b <= a for a, b in zip(vals, vals[1:])):
        pb.append('"weights" : l\'épaisseur du fût doit augmenter avec la graisse (' + ', '.join(f'{k}: {P["weights"][k]}' for k in sorted(cles, key=float)) + ')')
    if not (P['dsc'] < 0 < P['xh'] < P['cap'] <= P['asc']):
        pb.append(f'repères incohérents : il faut dsc < 0 < xh < cap <= asc (dsc {P["dsc"]}, xh {P["xh"]}, cap {P["cap"]}, asc {P["asc"]})')
    if P.get('base_de'):
        mots = P.get('mots')
        if not (isinstance(mots, list) and mots and all(isinstance(m, str) and m.strip() and 'À ÉCRIRE' not in m for m in mots)):
            pb.append('"mots" n\'est pas rempli : la liste de ce que la police devra écrire (le nom du projet tel qu\'il s\'écrira, '
                      'un titre ou une ligne type). Ex. "mots": ["Mie & Croûte", "Pain au levain 4,50 €"]')
    if P.get('base_de') and P.get('usage') not in ('texte', 'titrage'):
        pb.append('"usage" n\'est pas décidé : écris "texte" (lecture courante, interface, petits corps : l, I, 1 et 0, O doivent '
                  'se distinguer) ou "titrage" (enseigne, affiche, gros corps)')
    return pb


def dossier_de_sortie(style_path):
    """Le dossier où faire.py écrit tout : out_<nom du fichier de style>, à l'intérieur de la forge (jamais le nom de
    famille : « Lisière » s'écrit dans out_lisiere/ parce que le style s'appelle lisiere.json)."""
    return os.path.join(ICI, 'out_'+os.path.splitext(os.path.basename(style_path))[0])


def porte_le_nom_du_projet(P, mots):
    """La police porte-t-elle le nom du client ou du projet (un des mots du projet) sans l'avoir demandé ?"""
    famille = P['family'].strip().lower()
    return not P.get('nom_demande') and any(famille == x.strip(' «»"\'.,!?').lower() for m_ in mots for x in [m_]+m_.split())


def conclusion(out, ttf, P):
    """Les deux dernières lignes d'une police LIVRABLE : où regarder les épreuves, comment montrer un titre en grand."""
    d = os.path.basename(out)
    return ['LIVRABLE : aucun contrôle en alerte. Reste à REGARDER les épreuves (%s/epreuve.png et epreuve-petit.png) avant de livrer.' % d,
            'Un mot ou un titre du projet, en grand : python3 epreuve.py "%s" %s/titre.png 160 "%s|Le titre du projet"'
            % (os.path.relpath(ttf, ICI), d, P['default_wght'])]


def main(style_path, extra_args):
    from style import charger
    P = charger(style_path); out = dossier_de_sortie(style_path)
    raisons = []; comparer = '--comparer' in extra_args; extra_args = [a for a in extra_args if a != '--comparer']

    pb = valider(P)
    if pb:
        print('── 0. STYLE ' + '─'*64); print('\n'.join('✗ '+x for x in pb))
        fatals = [x for x in pb if '"usage"' not in x and '"mots"' not in x]
        if fatals:
            print('\nPAS ENCORE LIVRABLE : corrige le style ci-dessus (python3 aide.py reglages ' + os.path.basename(style_path) + ').'); sys.exit(1)
        raisons += pb; print()

    print('── 1. CONTRÔLES ' + '─'*60)
    r = subprocess.run([sys.executable, '-I', os.path.join(ICI, 'check.py'), style_path]+extra_args, capture_output=True, text=True, cwd=ICI)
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
        ecart, dessin, memes = idt
        print(f"écart à la base « {P['base_de']} » : {ecart*100:.0f} % des lettres (réglages et dessin confondus ; il en faut {SEUIL_IDENTITE*100:.0f} %)")
        if dessin is not None:
            print(f"dessin : {len(dessin)} lettres ou chiffres ont une recette redessinée (il en faut {SEUIL_DESSIN})"
                  + (f" : {' '.join(dessin)}" if dessin else '')
                  + (f"\n  dessin de la base, inchangé : {' '.join(memes)}" if memes else ''))
        if ecart < SEUIL_IDENTITE:
            raisons.append(f"la police est presque la base renommée ({ecart*100:.0f} % de lettres différentes, il en faut {SEUIL_IDENTITE*100:.0f} %) : "
                           "décide ses signatures et dessine-les (guides/03-reglages-et-signatures.md)")
        elif dessin is not None and len(dessin) < SEUIL_DESSIN:
            raisons.append(f"la police est la base avec d'autres réglages : {len(dessin)} lettres ou chiffres redessinés, il en faut {SEUIL_DESSIN}. "
                           "Une signature se DESSINE dans les recettes (guides/04-modifier-une-recette.md) : une terminaison, un "
                           "raccord, une forme de point, une lettre repensée, appliqués à toute la famille de lettres concernée")
    vs, _ = variantes_du_style(P)
    if vs:
        print("variantes de lettres : " + ' ; '.join(vs))
        if P.get('variantes'):
            print("  une variante est un réglage, pas un dessin : elle ne compte pas parmi les lettres redessinées (pour la mesure "
                  "« dessin », la base\n  est tracée avec le même choix). Les autres formes : python3 aide.py variantes " + os.path.basename(style_path))
        else:
            print("  (formes par défaut ; les autres formes : python3 aide.py variantes " + os.path.basename(style_path) + ")")
    if 'À ÉCRIRE' in P.get('brief', ''):
        raisons.append('le "brief" du style n\'est pas écrit (projet, usage, signatures)')

    print('\n── 3. CONSTRUCTION ' + '─'*57)
    r = subprocess.run([sys.executable, '-I', os.path.join(ICI, 'build.py'), style_path, out], capture_output=True, text=True, cwd=ICI)
    print((r.stdout.strip() or r.stderr[-3000:]).splitlines()[-1] if (r.stdout.strip() or r.stderr.strip()) else '')
    subs = re.search(r'^substitutions : .+$', r.stdout, re.M)     # ligatures et variantes contextuelles (guide 10) : build.py les annonce
    if subs: print(subs.group(0))
    m = re.search(r'^OK (.+?\.ttf)', r.stdout, re.M)
    if not m:
        print(r.stderr[-3000:]); print('\nPAS ENCORE LIVRABLE : la construction a échoué (erreur ci-dessus).'); sys.exit(1)
    ttf = m.group(1); ttf = ttf if os.path.isabs(ttf) else os.path.join(ICI, ttf)

    # les mots du projet : la police sait-elle les écrire ? et porte-t-elle le nom du client ?
    mots = [m for m in P.get('mots', []) if isinstance(m, str) and 'À ÉCRIRE' not in m]
    if mots:
        import epreuve as _e
        for m_ in mots:
            manque = _e.absents(ttf, [m_])
            if manque:
                raisons.append(f"la police ne sait pas écrire « {m_} » : il lui manque {' '.join(manque)} (pavé noir à l'usage). Dessine ce signe "
                               "(guides/04-modifier-une-recette.md, « Ajouter un signe »), ou livre en disant clairement que le projet doit l'écrire autrement")
        if porte_le_nom_du_projet(P, mots):
            raisons.append(f"la police porte le nom du projet (« {P['family']} » est dans \"mots\") : donne-lui un nom à elle. Si le client a "
                           "demandé ce nom, écris \"nom_demande\": true dans le style")

    print('\n── 4. ÉPREUVES ' + '─'*61)
    import epreuve
    epreuve.standard(ttf, os.path.join(out, 'epreuve.png'), mots)
    epreuve.petit(ttf, os.path.join(out, 'epreuve-petit.png'))

    print('\n── 5. PAGE D\'ESSAI ' + '─'*57)
    import mk_atelier
    man = os.path.join(out, 'essai.json')
    json.dump([dict(name=P['family'], woff2=ttf.replace('.ttf', '.woff2'), group='Nouvelle',
                    desc=P.get('brief', '')[:220])], open(man, 'w', encoding='utf-8'), ensure_ascii=False)
    mk_atelier.main(os.path.join(out, 'page.html'), man, devant=True, seule=not comparer)
    jt = joints_de_la_page(os.path.join(out, 'page.html'), P, ttf)
    if jt: print(f"texte d'exemple « Joints » ajouté à la page (ligatures et variantes contextuelles) : {jt}")

    print('\n' + '═'*76)
    print(f"police : {ttf}\n         {ttf.replace('.ttf', '.woff2')}")
    if subs:
        print(subs.group(0).split(' | ')[0] + " — à dire en livrant : actives par défaut dans les navigateurs ; un interlettrage ou un\n"
              "  logiciel qui ignore liga / calt redonnent les lettres ordinaires (guides/10-joints-et-variantes-contextuelles.md, « Les limites »)")
    if raisons:
        print('PAS ENCORE LIVRABLE :\n  - ' + '\n  - '.join(raisons)); sys.exit(1)
    print('\n'.join(conclusion(out, ttf, P)))


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
