"""inspiration.py — le catalogue des polices d'inspiration : des polices LIBRES, classées par genre, à analyser avant de dessiner.

    python3 inspiration.py                      la liste par genre : nom, base de la forge la plus proche, une ligne
    python3 inspiration.py <genre ou mot>       les polices de ce genre : ce qu'on y apprend, leurs mesures
                                                (un genre, un nom, une base ou un mot du brief : didone, jost, calame, luxe)
    python3 -I inspiration.py --prendre <nom>   télécharge la police et sa licence dans ref/<nom>/, puis affiche sa fiche :
                                                la ligne à écrire dans le style ("reference_ttf": "ref/<nom>/…"), ce qu'on
                                                y apprend, l'espacement (blancs.py), la structure des lettres clés (analyse.py)
    python3 -I inspiration.py --prendre <nom> --lettres "a g k"     la même fiche, avec d'autres lettres
    python3 -I inspiration.py --mesurer REF.ttf le relevé de mesures d'une police, au format du catalogue

Le principe. Quand un brief nomme une police ou un genre, on analyse d'abord la STRUCTURE d'une référence libre — comment
ses lettres sont bâties, ses proportions, son espacement — et on s'appuie dessus, sans rien copier : jamais un contour
repris, jamais le nom de la référence donné à la police qu'on dessine. Seules des polices sous licence libre (SIL OFL ou
Apache 2.0) se téléchargent ; la licence est gardée à côté du fichier. Guide : guides/11-polices-d-inspiration.md.

Le catalogue est ref/catalogue.json. Chaque adresse a été téléchargée et chaque mesure relevée avec analyse.py et
blancs.py : les mesures servent de repères même sans réseau. Un fichier téléchargé est une donnée, pas du code : un
dossier par police (ref/<nom>/), aucun script dedans, et toute commande Python qui le lit se lance avec -I.
"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)                                    # marche aussi avec python3 -I (mode isolé)
import difflib, hashlib, json, re, shutil, subprocess, unicodedata

CATALOGUE = os.path.join(ICI, 'ref', 'catalogue.json')
REF = os.path.join(ICI, 'ref')
DEPOT = 'https://raw.githubusercontent.com/'               # seule origine admise : des fichiers bruts de dépôts GitHub
BASES = ('sans', 'serif', 'course', 'course-titre', 'pinceau', 'calame')
LICENCES = {'OFL-1.1': ('SIL OFL 1.1', ('sil open font license',)),
            'Apache-2.0': ('Apache 2.0', ('apache license', 'version 2.0'))}
LETTRES = 'a g e s R 2 5'
MAXI_POLICE, MAXI_LICENCE = 4_000_000, 200_000
VIDES = {'de', 'du', 'des', 'la', 'le', 'les', 'un', 'une', 'a', 'au', 'aux', 'en', 'et', 'ou', 'd', 'l', 'pour', 'comme',
         'police', 'polices', 'genre', 'style', 'type', 'avec', 'mais'}


class Arret(Exception):
    """Une erreur à dire en clair, sans trace Python. code : 1 = réseau ou catalogue, 2 = commande mal écrite, nom inconnu."""
    def __init__(self, texte, code=1): super().__init__(texte); self.code = code


# ------------------------------------------------------------------ le catalogue

def norm(s):
    s = unicodedata.normalize('NFD', str(s).lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def charger():
    if not os.path.exists(CATALOGUE):
        raise Arret("Le catalogue est introuvable : ref/catalogue.json manque dans la forge.")
    try:
        cat = json.load(open(CATALOGUE, encoding='utf-8'))
        cat['polices'][0]['nom']; cat['genres'][0]['nom']
    except (ValueError, KeyError, IndexError, TypeError) as ex:
        raise Arret(f"Le catalogue ref/catalogue.json est illisible ({ex}).")
    return cat


def par_genre(cat):
    """[(genre, [entrées])] dans l'ordre du catalogue ; un genre absent de la liste des genres va à la fin."""
    ordre = [g['nom'] for g in cat['genres']]
    ordre += [e['genre'] for e in cat['polices'] if e['genre'] not in ordre]
    ordre = list(dict.fromkeys(ordre))
    infos = {g['nom']: g for g in cat['genres']}
    return [(infos.get(n, {'nom': n}), [e for e in cat['polices'] if e['genre'] == n]) for n in ordre]


def chemin_ref(e, absolu=False):
    r = f"ref/{e['nom']}/{e['fichier']}"
    return os.path.join(ICI, *r.split('/')) if absolu else r


def sur_place(e):
    return os.path.exists(chemin_ref(e, True)) and os.path.exists(os.path.join(REF, e['nom'], e['fichier_licence']))


def texte_axe(e):
    v = e.get('variable')
    if not v: return 'un seul fichier, graisse normale'
    lo, d, hi = v['wght']
    return f"variable, graisse {lo:g} à {hi:g}"


def botte(e):
    """Le texte dans lequel on cherche un mot : nom, titre, genre, base, licence, mots du brief."""
    return ' ' + norm(' '.join([e['nom'], e['titre'], e['genre'], 'base ' + e['base'], e['licence'],
                                ' '.join(e.get('mots', []))])) + ' '


def chercher(cat, mots):
    q = [m for m in norm(' '.join(mots)).split() if m not in VIDES] or norm(' '.join(mots)).split()
    exact = [e for e in cat['polices'] if norm(' '.join(mots)) in (norm(e['nom']), norm(e['titre']))]
    if exact: return exact, q
    def dedans(m, b): return (f' {m} ' in b) if len(m) < 3 else (m in b)
    return [e for e in cat['polices'] if all(dedans(m, botte(e)) for m in q)], q


def proches(cat, mot, n=5):
    """Les noms, genres et mots du catalogue qui ressemblent à ce qu'on a tapé."""
    voc = {}
    for e in cat['polices']:
        for w in [e['nom'], e['titre'], e['genre']] + e.get('mots', []):
            voc.setdefault(norm(w), w)
            for p in norm(w).split(): voc.setdefault(p, w)
    m = norm(mot)
    pris = difflib.get_close_matches(m, list(voc), n=n, cutoff=0.6)
    pris += [k for k in voc if len(m) >= 3 and (k.startswith(m[:4]) or m.startswith(k[:4])) and k not in pris]
    return list(dict.fromkeys(voc[k] for k in pris))[:n]


# ------------------------------------------------------------------ l'affichage

def marque(e): return ' (déjà dans ref/)' if sur_place(e) else ''


def couper(s, n):
    return s if len(s) <= n else s[:n-1].rstrip() + '…'


def liste(cat):
    P = cat['polices']
    print(f"Polices d'inspiration — {len(P)} polices libres, par genre. On en lit la CHARPENTE : aucun contour copié, aucun nom repris.")
    print("  nom (pour --prendre)   base proche    ce qu'elle montre")
    for g, es in par_genre(cat):
        if not es: continue
        print(f"\n{g['nom']}" + (f" — {g['resume']}" if g.get('resume') else ''))
        for e in es:
            print(f"  {e['nom']:<22s} {e['base']:<13s}  {e['titre']} — {e['en_bref']}{marque(e)}")
    hors = hors_catalogue(cat)
    if hors:
        print("\nAussi dans ref/, hors catalogue (rien à télécharger) : " + ' ; '.join(hors))
    print("\nEnsuite :")
    print("  python3 inspiration.py <genre ou mot>        ce qu'on y apprend et les mesures      (ex. python3 inspiration.py didone)")
    print("  python3 -I inspiration.py --prendre <nom>    télécharger la police et lire sa fiche (ex. python3 -I inspiration.py --prendre jost)")
    print("  guides/11-polices-d-inspiration.md           la démarche, ce qui est permis, un exemple complet")


def hors_catalogue(cat):
    """Les polices déjà posées dans ref/ que le catalogue ne connaît pas (ex. ref/liberation/)."""
    noms = {e['nom'] for e in cat['polices']}; notes = cat.get('sur_place', {}); out = []
    if not os.path.isdir(REF): return out
    for d in sorted(os.listdir(REF)):
        p = os.path.join(REF, d)
        if d in noms or not os.path.isdir(p): continue
        ttf = sorted(f for f in os.listdir(p) if f.lower().endswith(('.ttf', '.otf')))
        if ttf: out.append(f"ref/{d}/{ttf[-1] if len(ttf) == 1 else '{' + ', '.join(ttf) + '}'}" + (f" ({notes[d]})" if d in notes else ''))
    return out


COLS = [('graisse', 'graisse', 8), ('xh', 'x', 5), ('cap', 'cap', 5), ('asc', 'asc', 5), ('dsc', 'desc', 6), ('fut', 'fût', 5),
        ('plein', 'plein', 6), ('delie', 'délié', 6), ('contraste', 'contraste', 10), ('rondeur', 'rondeur', 8),
        ('largeur_n', 'n', 5), ('largeur_o', 'o', 5), ('largeur_H', 'H', 5), ('largeur_O', 'O', 5),
        ('blanc_nn', 'n-n', 5), ('espace', 'espace', 7), ('petit_blanc', 'serré', 6), ('ouverture_c', 'c ouv.', 7)]
LEGENDE = ["x cap asc desc : hauteurs, la ligne de base à 0. fût : trait du l. plein, délié : traits vertical et horizontal du o ;",
           "contraste = plein / délié. rondeur du o : 0,55 = ellipse, 0,72 et plus = rond carré (— : sans objet, lettre penchée ou",
           "très contrastée). n o H O : largeurs d'encre. n-n : blanc entre deux fûts. serré : 5 % des paires de lettres ont moins",
           "que ce blanc. c ouv. : part de la hauteur du c laissée ouverte à droite, en %. graisse « normale » : un seul fichier."]


def table_mesures(e, marge='    '):
    M = e.get('mesures') or []
    if not M: return [marge + '(pas de mesures dans le catalogue)']
    L = [marge + ''.join(f"{t:>{w}s}" for _, t, w in COLS)]
    for m in M:
        cells = []
        for k, _, w in COLS:
            v = m.get(k)
            if k == 'graisse': t = 'normale' if v is None else format(v, 'g')
            elif v is None: t = '—'
            elif k in ('contraste', 'rondeur'): t = f"{v:.2f}".replace('.', ',')
            else: t = format(v, 'g')
            cells.append(f"{t:>{w}s}")
        L.append(marge + ''.join(cells))
    m = next((x for x in M if x.get('graisse') in (None, 400)), M[0])
    plus = []
    if abs(m.get('pente') or 0) >= 2: plus.append(f"pente du fût du l : {m['pente']}°")
    elif m.get('point'): plus.append(f"point : {forme_point(m['point'])}")
    if e.get('variable') and len(e['variable']) > 1:
        plus.append("autres axes à leur valeur par défaut (" + ', '.join(f"{t} {v[1]:g}" for t, v in e['variable'].items() if t != 'wght') + ")")
    if plus: L.append(marge + ' ; '.join(plus))
    return L


def forme_point(r):
    """La forme du point final, dite d'après la part de son cadre qu'il remplit (disque 0,79 ; carré 1 ; losange 0,5)."""
    t = f"{r:.2f}".replace('.', ',')
    if r >= 0.9: return f"carré (remplit {t} de son cadre)"
    if r <= 0.68: return f"losange (remplit {t} de son cadre)"
    if 0.75 <= r <= 0.85: return f"rond (remplit {t} de son cadre)"
    return f"ni rond ni carré (remplit {t} de son cadre ; un disque 0,79, un carré 1)"


def detail(e, commande=True):
    lic = LICENCES.get(e['licence'], (e['licence'],))[0]
    print(f"{e['titre']}   (nom : {e['nom']}) — {e['genre']} — licence {lic} — {texte_axe(e)}{marque(e)}")
    print(f"  base de la forge la plus proche : {e['base']} — {e['base_note']}")
    print(f"  a : {e['a']} ; g : {e['g']}")
    print("  ce qu'on y apprend :")
    for ph in e['on_y_apprend']: print(f"    - {ph}")
    print("  mesures (unités sur 1000, relevées avec analyse.py et blancs.py) :")
    for l in table_mesures(e): print(l)
    if commande: print(f"  la prendre : python3 -I inspiration.py --prendre {e['nom']}")


def montrer(cat, mots):
    es, q = chercher(cat, mots)
    if not es:
        print(f"Rien dans le catalogue pour « {' '.join(mots)} ».")
        pr = list(dict.fromkeys(p for m in q for p in proches(cat, m)))
        if pr: print("Proche de ce que tu as tapé : " + ', '.join(pr[:6]))
        print("Genres du catalogue : " + ', '.join(g['nom'] for g, es_ in par_genre(cat) if es_))
        print("Tu peux aussi chercher par base (sans, serif, course, course-titre, pinceau, calame) ou lancer "
              "python3 inspiration.py pour la liste entière.")
        return 1
    if len(es) > 6:
        print(f"{len(es)} polices pour « {' '.join(mots)} » — précise un genre ou un nom pour lire le détail :")
        for e in es: print(f"  {e['nom']:<22s} {e['genre']:<34s} base {e['base']:<13s} {couper(e['en_bref'], 70)}")
        return 0
    genres = list(dict.fromkeys(e['genre'] for e in es)); infos = {g['nom']: g for g in cat['genres']}
    for i, e in enumerate(es):
        if i: print()
        detail(e)
    print()
    print("Lire les mesures :")
    for l in LEGENDE: print("  " + l)
    for g in genres:
        if infos.get(g, {}).get('choisir'): print(f"Choisir dans « {g} » : {infos[g]['choisir']}")
    print("Rappel : on garde la charpente, on change la plume ; aucun contour copié, aucun nom repris (guides/11-polices-d-inspiration.md).")
    return 0


# ------------------------------------------------------------------ prendre : télécharger, vérifier, afficher la fiche

def trouver(cat, nom):
    n = norm(nom).replace(' ', '')
    for e in cat['polices']:
        if n and n in (norm(e['nom']).replace(' ', ''), norm(e['titre']).replace(' ', '')): return e
    es, _ = chercher(cat, [nom])
    msg = [f"« {nom} » n'est pas un nom du catalogue."]
    voc = {}
    for e in cat['polices']:
        for w in (e['nom'], e['titre']): voc[norm(w).replace(' ', '')] = e['nom']
    pr = [e['nom'] for e in es] + [voc[k] for k in difflib.get_close_matches(n, list(voc), n=4, cutoff=0.7)]
    pr += [v for k, v in voc.items() if len(n) >= 4 and (n in k or k in n)]
    pr = list(dict.fromkeys(pr))
    if pr: msg.append("Noms proches : " + ', '.join(pr[:6]) + '.')
    msg.append("Tous les noms : " + ', '.join(e['nom'] for e in cat['polices']) + '.')
    msg.append("Pour chercher par genre ou par mot du brief : python3 inspiration.py <mot>.")
    raise Arret('\n'.join(msg), 2)


def valider_entree(e):
    """Le catalogue est une donnée : on ne télécharge que d'une adresse GitHub brute, on n'écrit que dans ref/<nom>/."""
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', e.get('nom', '')): raise Arret(f"Catalogue : nom de dossier refusé ({e.get('nom')!r}).")
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*\.(ttf|otf)', e.get('fichier', '')): raise Arret(f"Catalogue : nom de fichier refusé ({e.get('fichier')!r}).")
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*\.txt', e.get('fichier_licence', '')): raise Arret(f"Catalogue : nom de licence refusé ({e.get('fichier_licence')!r}).")
    if e.get('licence') not in LICENCES: raise Arret(f"Catalogue : licence non admise ({e.get('licence')!r}) — seules SIL OFL et Apache 2.0 se téléchargent.")
    for k in ('url', 'url_licence'):
        if not str(e.get(k, '')).startswith(DEPOT) or re.search(r'[\s"\'<>\\]', e[k]):
            raise Arret(f"Catalogue : adresse refusée pour {e['nom']} ({k}) — seuls des fichiers de {DEPOT} se téléchargent.")


class Reseau(Exception):
    def __init__(self, sorte, texte): super().__init__(texte); self.sorte = sorte


def _lire(url, maxi):
    """Les octets d'une adresse. Reseau('refus' | 'absent' | 'panne' | 'douteux', explication) si ça ne marche pas."""
    import http.client, ssl, urllib.error, urllib.request
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'forge-inspiration'})
        with urllib.request.urlopen(req, timeout=60) as r:
            if not r.geturl().startswith(DEPOT): raise Reseau('douteux', f"l'adresse renvoie vers un autre site ({r.geturl()[:80]})")
            data = r.read(maxi+1)
    except urllib.error.HTTPError as ex:
        if ex.code == 404: raise Reseau('absent', "le serveur répond 404")
        raise Reseau('refus', f"le serveur ou le réseau répond {ex.code}")
    except urllib.error.URLError as ex:
        raison = ex.reason
        if isinstance(raison, ssl.SSLCertVerificationError):
            data = _lire_curl(url, maxi)                    # Python n'a pas les certificats du réseau ; curl a les siens
        elif 'unnel' in str(raison) or 'roxy' in str(raison): raise Reseau('refus', f"le réseau refuse la connexion ({raison})")
        else: raise Reseau('panne', f"pas de connexion ({raison})")
    except (OSError, ValueError, http.client.HTTPException) as ex:
        raise Reseau('panne', f"pas de connexion, ou transfert coupé ({ex or type(ex).__name__})")
    if len(data) > maxi: raise Reseau('douteux', f"le fichier est plus gros que prévu (plus de {maxi} octets)")
    return data


def _lire_curl(url, maxi):
    """Même adresse, même vérification du certificat, avec curl (la commande du guide 02) — un seul essai."""
    if not shutil.which('curl'): raise Reseau('panne', "Python ne peut pas vérifier le certificat du serveur, et curl est absent")
    r = subprocess.run(['curl', '-sSfL', '--proto', '=https', '--proto-redir', '=https', '--max-time', '90',
                        '--max-filesize', str(maxi), url], capture_output=True)
    if r.returncode == 0: return r.stdout
    err = r.stderr.decode('utf-8', 'replace').strip().splitlines()[-1:] or ['']
    if r.returncode == 22 and '404' in err[0]: raise Reseau('absent', "le serveur répond 404")
    sorte = 'refus' if r.returncode in (22, 56, 63) else 'panne'
    raise Reseau(sorte, f"curl : {err[0][:120] or 'code ' + str(r.returncode)}")


def est_police(data): return len(data) > 10_000 and data[:4] in (b'\x00\x01\x00\x00', b'OTTO', b'true')


def bonne_licence(e, data):
    t = ' '.join(data.decode('utf-8', 'replace').lower().split())
    return all(m in t for m in LICENCES[e['licence']][1])


def dossier_propre(e):
    """ref/<nom>/ ne contient que des polices et des textes : jamais de script à côté d'un fichier téléchargé."""
    d = os.path.join(REF, e['nom'])
    if os.path.lexists(d) and (os.path.islink(d) or not os.path.isdir(d)): raise Arret(f"ref/{e['nom']} existe et n'est pas un dossier : je n'y touche pas.")
    if not os.path.isdir(d): return
    autres = [f for f in os.listdir(d) if not f.lower().endswith(('.ttf', '.otf', '.txt'))]
    if autres:
        raise Arret(f"ref/{e['nom']}/ contient autre chose que des polices et des licences ({', '.join(sorted(autres)[:4])}).\n"
                    "Un dossier de référence ne contient que des données : vide-le de ces fichiers, puis relance.")


def telecharger(e):
    """Télécharge la police et sa licence, les vérifie, puis les écrit ensemble dans ref/<nom>/. Renvoie des lignes à dire."""
    d = os.path.join(REF, e['nom'])
    try:
        police = _lire(e['url'], MAXI_POLICE); licence = _lire(e['url_licence'], MAXI_LICENCE)
    except Reseau as ex:
        tete = {'refus': "Le réseau a refusé le téléchargement", 'absent': "Le fichier n'est plus à l'adresse du catalogue",
                'panne': "Pas de réseau pour ce téléchargement", 'douteux': "Téléchargement abandonné"}[ex.sorte]
        L = [f"{tete} : {ex}.", f"  adresse : {e['url']}"]
        if ex.sorte == 'absent':
            L.append("  Le dépôt a pu bouger : signale-le, le catalogue (ref/catalogue.json) est à remettre à jour pour cette entrée.")
        else:
            L.append("  N'insiste pas et ne contourne pas (pas d'autre site, pas de miroir).")
        L += ["Rien n'a été écrit dans ref/. Tu peux continuer sans le fichier :",
              f"  python3 inspiration.py {e['nom']}     ce qu'on y apprend et ses mesures (relevées à l'avance : elles valent hors ligne) ;",
              "  décris sa charpente en quelques lignes (étages du a et du g, jambe du R, forme du G, largeurs relatives) et",
              "  sers-t'en comme liste de vérification (guides/02-brief-et-reference.md) ; sans \"reference_ttf\", pas de contrôle RÉFÉRENCE."]
        raise Arret('\n'.join(L))
    if not est_police(police):
        raise Arret(f"Ce que l'adresse a renvoyé n'est pas une police ({len(police)} octets) : rien n'a été écrit.\n  adresse : {e['url']}")
    if not bonne_licence(e, licence):
        raise Arret(f"Le texte de licence reçu n'est pas une licence {LICENCES[e['licence']][0]} : rien n'a été écrit.\n"
                    f"  adresse : {e['url_licence']}\nSans licence libre vérifiée, on ne garde pas le fichier.")
    if e.get('sha256') and hashlib.sha256(police).hexdigest() != e['sha256']:
        raise Arret(f"Le fichier reçu n'est pas celui que le catalogue a mesuré (empreinte différente) : rien n'a été écrit.\n"
                    f"  adresse : {e['url']}\nLe catalogue (ref/catalogue.json) est à remettre à jour pour cette entrée.")
    os.makedirs(d, exist_ok=True)
    for nom, data in ((e['fichier_licence'], licence), (e['fichier'], police)):
        tmp = os.path.join(d, nom + '.part')
        with open(tmp, 'wb') as f: f.write(data)
        os.replace(tmp, os.path.join(d, nom))
    return [f"Téléchargée dans ref/{e['nom']}/ : {e['fichier']} ({len(police)} octets) et sa licence {e['fichier_licence']} "
            f"({LICENCES[e['licence']][0]}), gardée à côté."]


def deja_la(e):
    data = open(chemin_ref(e, True), 'rb').read(); lic = open(os.path.join(REF, e['nom'], e['fichier_licence']), 'rb').read()
    if not est_police(data): raise Arret(f"{chemin_ref(e)} existe mais n'est pas une police : supprime le dossier ref/{e['nom']}/ et relance.")
    L = [f"Déjà dans ref/{e['nom']}/ : {e['fichier']} et sa licence {e['fichier_licence']} — rien à télécharger."]
    if not bonne_licence(e, lic):
        L.append(f"  Attention : {e['fichier_licence']} ne contient pas le texte d'une licence {LICENCES[e['licence']][0]}. Vérifie-la avant de t'en servir.")
    if e.get('sha256') and hashlib.sha256(data).hexdigest() != e['sha256']:
        L.append("  Attention : ce fichier n'est pas exactement celui que le catalogue a mesuré ; les mesures ci-dessous peuvent")
        L.append("  différer un peu, celles de blancs.py et d'analyse.py (plus bas) font foi.")
    return L


def outil(script, *args):
    """Lance un outil de la forge sur un fichier téléchargé : toujours en mode isolé (-I)."""
    sys.stdout.flush()
    try:
        r = subprocess.run([sys.executable, '-I', os.path.join(ICI, script), *args], cwd=ICI)
    except OSError as ex:
        print(f"  ({script} n'a pas pu être lancé : {ex})"); return False
    if r.returncode != 0: print(f"  ({script} s'est arrêté avec le code {r.returncode} : relance la commande ci-dessus pour voir pourquoi)")
    return r.returncode == 0


def prendre(cat, nom, lettres=None):
    e = trouver(cat, nom); valider_entree(e); dossier_propre(e)
    lignes = deja_la(e) if sur_place(e) else telecharger(e)
    ref = chemin_ref(e); lic = LICENCES[e['licence']][0]; lettres = lettres or e.get('lettres') or LETTRES
    print(f"{e['titre']} — {e['genre']} — licence {lic}")
    for l in lignes: print(l)
    print()
    print("À écrire dans le style (le .json de ta police) :")
    print(f'    "reference_ttf": "{ref}"')
    print("  python3 -I check.py <style.json> lève alors une alerte RÉFÉRENCE pour chaque lettre dont la structure s'écarte.")
    print('  Un écart voulu se déclare, avec sa raison :   "reference_ecarts": {"g": "g à un étage : plus simple en petit corps"}')
    print(f"  Interdit : reprendre un contour de {e['titre']}, ou donner à ta police ce nom ou un nom qui s'en approche.")
    print()
    print(f"Base de la forge la plus proche : {e['base']} — {e['base_note']}")
    print(f"a : {e['a']} ; g : {e['g']}")
    print("Ce qu'on y apprend :")
    for ph in e['on_y_apprend']: print(f"  - {ph}")
    print("Mesures du catalogue (unités sur 1000) :")
    for l in table_mesures(e, '  '): print(l)
    for l in LEGENDE: print("  " + l)
    print()
    print(f"=== Espacement — python3 -I blancs.py {ref}")
    outil('blancs.py', ref)
    print()
    print(f'=== Structure des lettres clés — python3 -I analyse.py {ref} "{lettres}"')
    print("    (chaque lettre : son dessin, puis les traits traversés ligne par ligne, puis ses ouvertures ; environ 35 lignes")
    print('    par lettre — pour en lire moins ou d\'autres : --prendre <nom> --lettres "a g")')
    outil('analyse.py', ref, lettres)
    print("=== Ensuite")
    print("  1. Décide ce que tu GARDES de cette charpente (étages, proportions, largeurs, rythme) et ce que tu CHANGES (l'outil,")
    print("     les terminaisons, le contraste) : écris-le dans le \"brief\" du style, avec tes signatures.")
    print(f'  2. Mets "reference_ttf": "{ref}" dans le style, lance python3 -I check.py <style.json> : chaque alerte')
    print("     RÉFÉRENCE se traite — refaire la recette depuis la fiche, ou déclarer l'écart dans \"reference_ecarts\".")
    print(f'  3. Autres lettres : python3 -I analyse.py {ref} "k t f y Q" ; toutes les proportions, lettre par lettre :')
    print(f"     python3 -I analyse.py {ref} --proportions releve_{e['nom'].replace('-', '_')}.json")
    print("  Guide : guides/11-polices-d-inspiration.md")
    return 0


# ------------------------------------------------------------------ mesurer : le relevé au format du catalogue

def mesurer(chemin):
    """Les mesures d'une police, relevées avec les fonctions d'analyse.py et de blancs.py. Pour une police variable :
    à la graisse la plus maigre, à la graisse par défaut et à la plus grasse (les autres axes à leur valeur par défaut)."""
    import io, math
    import numpy as np
    import analyse as A
    import blancs as Bl
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    f = TTFont(chemin)
    axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in f['fvar'].axes} if 'fvar' in f else {}
    graisses = list(dict.fromkeys(axes['wght'])) if 'wght' in axes else [None]
    brut = open(chemin, 'rb').read(); releves = []
    entier = lambda v: int(v) if float(v).is_integer() else v
    for g in graisses:
        if axes:
            loc = {t: d for t, (lo, d, hi) in axes.items()}
            if g is not None: loc['wght'] = g
            buf = io.BytesIO(); instancer.instantiateVariableFont(TTFont(chemin), loc).save(buf); data = buf.getvalue()
        else:
            data = brut
        ref = A.ref_polys(io.BytesIO(data)); pr = A.proportions(ref, io.BytesIO(data))
        pol = Bl.Police(chemin, g); S = Bl.resume(Bl.releve(pol))
        # pente : l'axe du fût du l, entre le quart et les trois quarts de sa hauteur (0 = droit, positif = penché à droite)
        mn, mx = pol.prof('l'); z = (Bl.YS > 0.25*pr['asc']) & (Bl.YS < 0.75*pr['asc']) & ~np.isnan(mn)
        pente = math.degrees(math.atan(np.polyfit(Bl.YS[z], ((mn+mx)/2)[z], 1)[0])) if z.sum() >= 4 else 0.0
        # point : la part de son cadre que le point final remplit (disque 0,79 ; carré 1 ; losange 0,5)
        pt = ref.get(ord('.')) or []
        xs = [p[0] for poly in pt for p in poly]; ys = [p[1] for poly in pt for p in poly]
        aire = abs(sum(A._area(p) for p in pt)); cadre = (max(xs)-min(xs))*(max(ys)-min(ys)) if pt else 0
        contraste = pr['plume_v']/pr['plume_h']
        ouv = A.ouvertures(A.signature(ref[ord('c')])).get('droite') if ref.get(ord('c')) else None
        # la rondeur du o n'a de sens que pour un ovale droit et peu contrasté (sinon le contre-poinçon fausse la mesure)
        rondeur = round(pr['k_o'], 2) if abs(pente) < 2 and contraste <= 1.6 and pr['k_o'] <= 1.0 else None
        L = pr['lettres']
        releves.append(dict(
            graisse=None if g is None else entier(g), xh=round(pr['xh']), cap=round(pr['cap']), asc=round(pr['asc']), dsc=round(pr['dsc']),
            fut=round(S['fut']), plein=round(pr['plume_v']), delie=round(pr['plume_h']), contraste=round(contraste, 2),
            rondeur=rondeur, pente=round(pente),
            largeur_n=L['n']['l'], largeur_o=L['o']['l'], largeur_H=L['H']['l'], largeur_O=L['O']['l'],
            chasse_n=L['n']['ch'], chasse_o=L['o']['ch'], chasse_H=L['H']['ch'],
            blanc_nn=round(S['nn']), espace=round(S['espace']), petit_blanc=round(S['p05']),
            ouverture_c=(ouv[1]-ouv[0]) if ouv else None,
            point=round(aire/cadre, 2) if cadre else None))
    out = dict(fichier=os.path.basename(chemin), octets=len(brut), sha256=hashlib.sha256(brut).hexdigest())
    if 'wght' in axes: out['variable'] = {t: [entier(lo), entier(d), entier(hi)] for t, (lo, d, hi) in axes.items()}
    out['mesures'] = releves
    return out


# ------------------------------------------------------------------ la commande

def main(a):
    args = a[1:]
    if any(x in ('-h', '--help', '--aide') for x in args): print(__doc__); return 0
    if '--mesurer' in args:
        i = args.index('--mesurer')
        if len(args) <= i+1: raise Arret("Il manque le fichier : python3 -I inspiration.py --mesurer ref/<nom>/<fichier>.ttf", 2)
        if not sys.flags.isolated:                         # on lit un fichier téléchargé : toujours en mode isolé
            return subprocess.run([sys.executable, '-I', os.path.abspath(__file__), *args]).returncode
        if not os.path.exists(args[i+1]): raise Arret(f"Fichier introuvable : {args[i+1]}", 2)
        print(json.dumps(mesurer(args[i+1]), ensure_ascii=False, indent=1)); return 0
    cat = charger()
    lettres = None
    if '--lettres' in args:
        i = args.index('--lettres')
        if len(args) <= i+1: raise Arret('Il manque les lettres : --lettres "a g k"', 2)
        lettres = args[i+1]; del args[i:i+2]
    if '--prendre' in args:
        i = args.index('--prendre'); noms = [x for x in args[i+1:] if not x.startswith('--')]
        if not noms:
            raise Arret("Il manque le nom : python3 -I inspiration.py --prendre <nom>\nLes noms : " + ', '.join(e['nom'] for e in cat['polices']), 2)
        return prendre(cat, ' '.join(noms), lettres)
    inconnues = [x for x in args if x.startswith('--')]
    if inconnues: raise Arret(f"Option inconnue : {inconnues[0]}\n\n" + __doc__.split('\n\n')[1], 2)
    if not args: liste(cat); return 0
    return montrer(cat, args)


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv))
    except Arret as ex:
        print(ex, file=sys.stderr); sys.exit(ex.code)
    except KeyboardInterrupt:
        sys.exit(130)
