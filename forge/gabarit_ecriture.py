#!/usr/bin/env python3
"""gabarit_ecriture.py — les planches où l'on écrit À LA MAIN le croquis des mouvements d'une police liée.

Une écriture liée se juge à ses MOUVEMENTS : par où la plume entre dans la lettre, comment elle tourne, où elle remonte
vers la suivante. Plutôt que de les inventer, on les relève sur l'écriture de l'auteur : il remplit ces planches, les
scanne, et la forge en tire les squelettes (le croquis) avant de les mettre au propre aux proportions de la police.

    python3 gabarit_ecriture.py [style.json] [-o dossier]

Écrit dans le dossier (par défaut : le dossier courant) :
  gabarit-ecriture.pdf    9 pages A4 : le mode d'emploi, puis 8 planches (minuscules seules, liaisons basses n_n,
                          liaisons hautes o_o, mots, capitales, chiffres-signes-accents, grandes lettres, texte libre)
  capture-ecriture.html   la même suite de cases en PAGE DE CAPTURE, pour écrire au stylet sur une tablette (à publier
                          comme Artifact avec la capacité db) : chaque trait y est enregistré avec son sens, son temps et
                          la pression du stylet, en unités de la police — un document `croquis/<case>` par case
  gabarit-ecriture.json   le PLAN de chaque page, en mm depuis le coin haut gauche : les centres des quatre repères,
                          le code de la page, et pour chaque case son cadre, ce qu'on doit y lire et ses lignes (haut des
                          ascendantes, hauteur d'x, ligne de base, bas des descendantes). C'est ce plan qui permet de
                          redresser un scan et d'en découper les cases sans rien deviner.

Les lignes sont aux proportions du style (xh, asc, dsc, cap) ; elles sont bleu clair, presque blanches dans le canal
bleu d'un scan (elles s'effacent d'elles-mêmes), et gris clair si on imprime en noir et blanc. Aucune oblique : la pente
de l'auteur est une donnée, on la mesure. Sans dépendance : le PDF est écrit à la main (Helvetica, la police de base de
tout lecteur PDF).
"""
import argparse, json, os, unicodedata, zlib

MM = 72/25.4
LARGEUR, HAUTEUR = 210.0, 297.0                       # A4, en mm
REPERES = [(11.0, 11.0), (199.0, 11.0), (11.0, 286.0), (199.0, 286.0)]   # centres : haut-g, haut-d, bas-g, bas-d
COTE_REPERE = 6.0
X0, X1 = 15.0, 195.0                                  # la largeur utile
Y0, Y1 = 24.0, 278.0                                  # la hauteur utile (l'en-tête et le code sont hors de là)
CODE_X, CODE_Y, CODE_PAS, CODE_COTE, CODE_BITS = 84.0, 286.0, 5.5, 3.2, 5

BLEU = (0.45, 0.68, 0.95)                             # la ligne de base
BLEU_CLAIR = (0.66, 0.82, 0.98)                       # hauteur d'x, ascendantes, descendantes
TEINTE = (0.935, 0.965, 0.998)                        # la zone des minuscules
GRIS = (0.50, 0.51, 0.55)
GRIS_CLAIR = (0.80, 0.81, 0.84)
NOIR = (0.0, 0.0, 0.0)

# chasses Helvetica (Adobe AFM), caractères 32 à 126, pour 1000
_CH = {'F1': [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556, 556,
              556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278,
              500, 667, 556, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469,
              556, 333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333, 500,
              278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584],
       'F2': [278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556, 556,
              556, 556, 556, 556, 556, 333, 333, 584, 584, 584, 611, 975, 722, 722, 722, 722, 667, 611, 778, 722, 278,
              556, 722, 611, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 333, 278, 333, 584,
              556, 333, 556, 611, 556, 611, 556, 333, 611, 611, 278, 278, 556, 278, 889, 611, 611, 611, 611, 389, 556,
              333, 611, 556, 778, 556, 556, 500, 389, 280, 389, 584]}
_CH['F3'] = _CH['F1']
_AUTRES = {'œ': 944, 'Œ': 1000, 'æ': 889, 'Æ': 1000, '€': 556, '«': 556, '»': 556, '’': 222, '‘': 222, '“': 333,
           '”': 333, '—': 1000, '–': 556, '…': 1000, '·': 278, '°': 400, '£': 556, '×': 584}


def chasse(s, taille, police='F1'):
    """La largeur du texte s, en mm, au corps `taille` (points)."""
    t = 0
    for c in s:
        if c in _AUTRES: t += _AUTRES[c]; continue
        b = unicodedata.normalize('NFD', c)[0]
        t += _CH[police][ord(b)-32] if 32 <= ord(b) < 127 else 556
    return t*taille/1000/MM


def _chaine_pdf(s):
    out = []
    for o in s.encode('cp1252', errors='replace'):
        if o in (0x28, 0x29, 0x5c): out.append('\\'+chr(o))
        elif o < 32 or o > 126: out.append('\\%03o' % o)
        else: out.append(chr(o))
    return '('+''.join(out)+')'


class Page:
    """Une page : des opérations PDF, en coordonnées mm depuis le coin haut gauche."""

    def __init__(self):
        self.ops = []

    @staticmethod
    def _p(x, y):
        return '%.3f %.3f' % (x*MM, (HAUTEUR-y)*MM)

    def trait(self, x0, y0, x1, y1, ep=0.4, coul=NOIR, tirets=None):
        d = '[%.2f %.2f] 0 d' % (tirets[0]*MM, tirets[1]*MM) if tirets else '[] 0 d'
        self.ops.append('%.3f %.3f %.3f RG %.2f w 1 J %s %s m %s l S' % (*coul, ep, d, self._p(x0, y0), self._p(x1, y1)))

    def rect(self, x, y, w, h, plein=None, contour=None, ep=0.3):
        r = '%.3f %.3f %.3f %.3f re' % (x*MM, (HAUTEUR-y-h)*MM, w*MM, h*MM)
        if plein: self.ops.append('%.3f %.3f %.3f rg %s f' % (*plein, r))
        if contour: self.ops.append('%.3f %.3f %.3f RG %.2f w [] 0 d %s S' % (*contour, ep, r))

    def texte(self, x, y, s, taille=9.0, police='F1', coul=NOIR, centre=False):
        """y : la ligne de base du texte. Le caractère □ devient une case à cocher dessinée."""
        if centre: x -= chasse(s, taille, police)/2
        morceaux = s.split('□')
        for k, m in enumerate(morceaux):
            if m:
                self.ops.append('BT /%s %.2f Tf %.3f %.3f %.3f rg %s Td %s Tj ET' % (police, taille, *coul, self._p(x, y), _chaine_pdf(m)))
                x += chasse(m, taille, police)
            if k < len(morceaux)-1:
                c = taille*0.30                        # (en mm : un peu plus que la hauteur des capitales du texte)
                self.rect(x+0.3, y-c*1.05, c*1.1, c*1.1, contour=NOIR, ep=0.5)
                x += c*1.1+1.6

    def paragraphe(self, x, y, w, segments, taille=9.0, interligne=None, coul=NOIR):
        """segments : [(texte, police)] ; coupe aux espaces dans la largeur w (mm). Rend le y sous le dernier ligne."""
        il = (interligne or taille*1.32)/MM
        mots, fin_espace = [], True
        for t, pol in segments:
            for k, m in enumerate(t.split(' ')):
                if m: mots.append((m, pol, k == 0 and not fin_espace))
            fin_espace = t.endswith(' ')
        lignes, cour, lw = [], [], 0.0
        for m, pol, colle in mots:
            ww = chasse(m, taille, pol); esp = 0.0 if (colle or not cour) else chasse(' ', taille, pol)
            if cour and lw+esp+ww > w:
                lignes.append(cour); cour, lw, esp = [], 0.0, 0.0
            cour.append((m, pol, lw+esp)); lw += esp+ww
        if cour: lignes.append(cour)
        for li in lignes:
            for m, pol, dx in li: self.texte(x+dx, y, m, taille, pol, coul)
            y += il
        return y


def repere(pg, cx, cy, anneau=False):
    c = COTE_REPERE
    pg.rect(cx-c/2, cy-c/2, c, c, plein=NOIR)
    if anneau: pg.rect(cx-c*0.22, cy-c*0.22, c*0.44, c*0.44, plein=(1, 1, 1))


def habillage(pg, code, titre, consigne):
    """Les quatre repères (celui du haut à gauche évidé : il dit où est le haut), l'en-tête, le code de la page."""
    for k, (cx, cy) in enumerate(REPERES): repere(pg, cx, cy, anneau=(k == 0))
    pg.texte(19.5, 11.6, titre, 10.5, 'F2')
    if consigne: pg.texte(19.5, 17.2, consigne, 8.0, 'F1', GRIS)
    for b in range(CODE_BITS):                        # le code : 5 cases, pleines pour les bits à 1 (poids fort à gauche)
        x = CODE_X+b*CODE_PAS
        plein = (code >> (CODE_BITS-1-b)) & 1
        pg.rect(x-CODE_COTE/2, CODE_Y-CODE_COTE/2, CODE_COTE, CODE_COTE, plein=NOIR if plein else None, contour=NOIR, ep=0.5)
    pg.texte(CODE_X+CODE_BITS*CODE_PAS+1.5, CODE_Y+1.2, 'page %d · ne pas écrire sur les carrés noirs' % code, 7.0, 'F1', GRIS)


class Gabarit:
    def __init__(self, P):
        self.xh, self.asc, self.dsc = P['xh'], P['asc'], P['dsc']
        self.cap = P.get('cap', round(self.asc*0.9))
        self.famille = P.get('family', 'la police')
        self.pages, self.plan = [], []

    def hauteur_bande(self, e):
        return (self.asc-self.dsc)*e/self.xh

    def bande(self, pg, x0, x1, y_asc, e, cap=False, legere=False):
        """Les lignes d'écriture, la ligne des ascendantes en y_asc ; e : la hauteur d'x en mm. Rend les y des lignes."""
        u = e/self.xh
        yb = y_asc+self.asc*u; yx = yb-self.xh*u; yd = yb-self.dsc*u; yc = yb-self.cap*u
        pg.rect(x0, yx, x1-x0, yb-yx, plein=TEINTE)
        if not legere:
            pg.trait(x0, y_asc, x1, y_asc, 0.45, BLEU_CLAIR, tirets=(0.7, 1.3))
            pg.trait(x0, yd, x1, yd, 0.45, BLEU_CLAIR, tirets=(0.7, 1.3))
            if cap: pg.trait(x0, yc, x1, yc, 0.45, BLEU_CLAIR, tirets=(2.5, 1.5))
            else:                                       # la hauteur des capitales : deux petits traits aux bouts
                pg.trait(x0, yc, x0+2.5, yc, 0.6, BLEU_CLAIR); pg.trait(x1-2.5, yc, x1, yc, 0.6, BLEU_CLAIR)
        pg.trait(x0, yx, x1, yx, 0.5, BLEU_CLAIR)
        pg.trait(x0, yb, x1, yb, 0.9, BLEU)
        return {'asc': round(y_asc, 3), 'cap': round(yc, 3), 'xh': round(yx, 3), 'base': round(yb, 3), 'dsc': round(yd, 3)}

    def case(self, pg, cases, id_, x, y, w, e, lire, etiquette=None, cap=False, cadre=True, legere=False, haut=5.2, bas=2.2):
        """Une case : son étiquette grise (ce qu'il faut écrire), ses lignes. Rend le bas de la case."""
        h = haut+self.hauteur_bande(e)+bas
        if cadre: pg.rect(x, y, w, h, contour=GRIS_CLAIR, ep=0.35)
        if etiquette: pg.texte(x+1.8, y+3.5, etiquette, 7.8, 'F1', GRIS)
        lignes = self.bande(pg, x+1.2, x+w-1.2, y+haut, e, cap=cap, legere=legere)
        cases.append({'id': id_, 'lire': lire, 'cadre': [round(x, 3), round(y, 3), round(w, 3), round(h, 3)],
                      'etiquette': [round(x, 3), round(y, 3), round(w, 3), 4.6] if etiquette else None,
                      'hauteur_x_mm': e, 'lignes': lignes})
        return y+h

    def nouvelle(self, code, titre, consigne):
        pg = Page(); self.pages.append(pg)
        habillage(pg, code, titre, consigne)
        cases = []
        self.plan.append({'code': code, 'titre': titre, 'consigne': consigne, 'cases': cases})
        return pg, cases

    def grille(self, code, titre, consigne, items, e, colonnes=3, prefixe='c', cap=False, ecart=3.0):
        """items : [(id, lire, étiquette)] en grille de `colonnes` colonnes."""
        pg, cases = self.nouvelle(code, titre, consigne)
        w = (X1-X0-(colonnes-1)*ecart)/colonnes
        y = Y0
        for i in range(0, len(items), colonnes):
            bas = y
            for j, (id_, lire, et) in enumerate(items[i:i+colonnes]):
                bas = self.case(pg, cases, prefixe+'-'+id_, X0+j*(w+ecart), y, w, e, lire, et, cap=cap)
            y = bas+ecart
        assert y-ecart <= Y1+0.01, (titre, y)

    def lignes(self, code, titre, consigne, items, e, prefixe='l', ecart=2.0):
        """items : [(lire, étiquette)] ; une ligne pleine largeur par item."""
        pg, cases = self.nouvelle(code, titre, consigne)
        y = Y0
        for k, (lire, et) in enumerate(items):
            y = self.case(pg, cases, '%s-%02d' % (prefixe, k+1), X0, y, X1-X0, e, lire, et, haut=4.6, bas=1.8)+ecart
        assert y-ecart <= Y1+0.01, (titre, y)


LETTRES = 'abcdefghijklmnopqrstuvwxyz'
TEXTE_LIBRE = ("Ce matin, le vieux jardinier a planté des glycines le long du mur de briques. Il fredonnait en "
               "travaillant, chapeau de paille rejeté en arrière, quand une pie effrontée est venue chiper sa ficelle. "
               "Quelle journée !")


def mode_d_emploi(g):
    pg = Page(); g.pages.insert(0, pg)
    g.plan.insert(0, {'code': 1, 'titre': "mode d'emploi", 'consigne': '', 'cases': []})
    habillage(pg, 1, '%s — ton écriture, en croquis' % g.famille, '')
    x, w = X0, X1-X0
    y = 26.0
    y = pg.paragraphe(x, y, w, [("Ce que tu écris ici me donne les ", 'F1'), ("mouvements", 'F2'),
                                (" de la police liée : par où la plume entre dans chaque lettre, comment elle tourne, où "
                                 "elle remonte vers la suivante. Je ne copie pas ton trait : je le relève, je fais la "
                                 "moyenne de tes essais, puis je le mets au propre aux proportions de %s. Écris donc "
                                 "naturellement — les petites irrégularités ne gênent pas." % g.famille, 'F1')], 10.0)
    sections = [
        ("1. Le matériel", [
            "Imprime les 9 pages en A4, à 100 % (taille réelle), en couleur si tu peux : les lignes bleu clair "
            "s'effacent d'elles-mêmes au scan.",
            "Un feutre fin ou un stylo-bille noir (0,3 à 0,5 mm) : un trait net, d'épaisseur égale — c'est le mouvement "
            "que je lis. Bleu foncé si tu n'as pas de noir ; pas de crayon à papier, trop pâle.",
            "Tu écris aussi à la plume pointue ou au feutre-pinceau ? Refais en plus les planches 4 et 7 avec : là, je "
            "lirai aussi où ton trait grossit."]),
        ("2. Comment écrire", [
            "À ta vitesse habituelle, comme une carte à un ami — sauf sur la planche 7, où tu peux dessiner.",
            "Le pied des minuscules sur la ligne bleue appuyée, le haut du o sur la ligne fine ; les hampes (b, d, l…) "
            "et les jambages (g, p, y…) vers les pointillés, sans obligation de les toucher.",
            "Ta pente à toi : il n'y a pas de lignes obliques exprès, je la mesure.",
            "Ne repasse jamais sur un trait. Une lettre ratée ? Refais-la juste à côté, sans gommer : avec plusieurs "
            "essais, je garde ce qui revient.",
            "Les mots en gris au-dessus des cases disent quoi écrire ; ce ne sont pas des modèles.",
            "Dans les liaisons (planches 2 et 3), écris d'un seul geste si c'est ton habitude ; si tu lèves la plume "
            "entre deux lettres, lève-la : c'est une information aussi.",
            "Laisse propres les carrés noirs des coins et les petites cases du bas : ils me servent à redresser et à "
            "reconnaître chaque page."]),
        ("3. Les planches", [
            "1  les minuscules seules, trois fois chacune — 2  chaque lettre entre deux n (nan, nbn…) : les liaisons "
            "basses — 3  chaque lettre entre deux o (oao, obo…) : les liaisons hautes — 4  des mots et des phrases — "
            "5  les capitales, seules puis avec un mot — 6  chiffres, signes et accents — 7  les grandes lettres, à "
            "dessiner — 8  un texte libre, à ta taille habituelle.",
            "Les planches 1 à 4 sont indispensables pour les minuscules liées ; les autres complètent. Compte cinq "
            "minutes par planche (dix pour la 7)."]),
        ("4. Me les envoyer", [
            "Scan : 300 dpi au moins (600, c'est mieux), en couleur, en PDF ou en PNG.",
            "Ou photo : la feuille à plat, une bonne lumière sans ombre ni flash, le téléphone bien parallèle, les "
            "quatre carrés noirs dans l'image.",
            "Tablette et stylet : ouvre ce PDF dans une app d'annotation, écris dessus et exporte en PDF ; ou utilise "
            "la page de capture (lien dans la conversation), qui enregistre aussi le sens, la vitesse et la pression "
            "de chaque trait.",
            "Puis joins les fichiers à ton message, dans l'ordre des pages."]),
        ("5. Ce que j'en fais ensuite", [
            "Je redresse chaque page sur ses quatre carrés, je découpe les cases et j'efface les lignes bleues ; je "
            "réduis chaque trait à sa ligne centrale, je le mets à l'échelle de %s (hauteur d'x %d) et je superpose "
            "tes essais ; je refais chaque courbe au propre (peu de points, des extrêmes nets, pas de bosses) ; la "
            "plume de %s habille ces squelettes ; et je te montre côte à côte ton croquis et la lettre au propre."
            % (g.famille, g.xh, g.famille)]),
    ]
    for tete, paras in sections:
        y += 3.2
        pg.texte(x, y, tete, 10.5, 'F2'); y += 5.2
        for p in paras:
            pg.texte(x+1.0, y, '–', 9.0, 'F1', GRIS)
            y = pg.paragraphe(x+4.5, y, w-4.5, [(p, 'F1')], 9.0)+0.9
    y += 4.0
    pg.rect(x, y-1.0, w, 30.0, contour=GRIS_CLAIR, ep=0.4)
    yy = y+5.0
    pg.texte(x+3, yy, 'La fiche (à remplir, elle part avec les planches)', 9.5, 'F2'); yy += 7.0
    pg.texte(x+3, yy, 'Main qui écrit :   □ droite     □ gauche', 9.0); yy += 6.5
    pg.texte(x+3, yy, 'Outil :   □ feutre fin     □ stylo-bille     □ plume     □ feutre-pinceau     □ autre : '
                      '……………………………', 9.0); yy += 6.5
    pg.texte(x+3, yy, "D'habitude, ton écriture est :   □ attachée     □ à moitié attachée     □ en lettres détachées", 9.0)
    assert yy < Y1, yy


def construire(P):
    g = Gabarit(P)
    e = 6.5                                           # la hauteur d'x des cases, en mm
    g.grille(2, 'Planche 1/8 — les minuscules seules',
             "Trois fois chaque lettre, détachées, avec l'attaque et la sortie que tu leur fais d'habitude.",
             [(c, c, c) for c in LETTRES]+[('autres', '', 'tes autres formes (r, s, z… si tu en as deux)')], e, prefixe='min')
    g.grille(3, 'Planche 2/8 — les liaisons basses : la lettre entre deux n',
             "Deux fois le mot gris (une fois s'il est long), d'un seul geste, comme au milieu d'un mot.",
             [(c, 'n%sn' % c, 'n%sn' % c) for c in LETTRES]+[('nnn', 'nnn', 'nnn')], e, prefixe='n')
    g.grille(4, 'Planche 3/8 — les liaisons hautes : la lettre entre deux o',
             "Deux fois le mot gris, d'un seul geste : après le o, la plume part du haut de la lettre.",
             [(c, 'o%so' % c, 'o%so' % c) for c in LETTRES]+[('vw', 'vov wow', 'vov wow')], e, prefixe='o')
    # une ligne écrite tient dans 180 mm : à 6,5 mm de hauteur d'x, ~26 signes (une écriture courante prend 0,8 à 1,1
    # hauteur d'x par lettre, espaces compris)
    mots = ['minimum, aluminium, nommer', 'bonjour, ouvrir, brosse', 'vivre, wagon, ovale, vœu', 'effet, gaffe, souffle',
            'illusion, passer, attaque', 'zèbre, gazelle, kayak, yak', 'jongler, pyjama, quinquina',
            'Portez ce vieux whisky au', 'juge blond qui fume.', 'eeee llll ssss rrrr tttt', 'thym, fifre, chef, gâteau']
    g.lignes(5, 'Planche 4/8 — des mots et des phrases', "Une fois chaque ligne, à ta vitesse habituelle.",
             [(m, m) for m in mots], e, prefixe='mots')
    caps = ['Avec', 'Bien', 'Comme', 'Dans', 'Encore', 'Fin', 'Grand', 'Hier', 'Ici', 'Jour', 'Kilo', 'Lune', 'Main',
            'Nuit', 'Oui', 'Pour', 'Quand', 'Rien', 'Sous', 'Tout', 'Une', 'Vous', 'Wagon', 'Xavier', 'Yeux', 'Zoé']
    g.grille(6, 'Planche 5/8 — les capitales',
             "La capitale seule, puis le mot : on voit si tu la lies à la lettre suivante.",
             [(m[0], '%s %s' % (m[0], m), '%s · %s' % (m[0], m)) for m in caps]+[('acc', 'Été Île Ça', 'Été · Île · Ça')],
             e, prefixe='cap', cap=True)
    signes = [(t, t) for t in ['0 1 2 3 4 5 6 7 8 9', '1789, 2026, 3,50 €', '12 h 30, 50 %, n° 7',
                                '. , ; : ! ? \' ’ " « » ( ) [ ] - – / *', '& @ # $ € £ % + = < >',
                                'à â ä é è ê ë î ï ô ö ù û ü ÿ ç', 'élève, forêt, naïf, où, çà', "Noël, ex æquo, l'œuf, Ève",
                                'À Â É È Ê Ë Î Ô Ù Û Ç Œ Æ', '« Où es-tu ? » (enfin !)']]
    signes.append(('', 'libre : un signe que tu fais à ta façon'))
    g.lignes(7, 'Planche 6/8 — chiffres, signes et accents', "Une fois chaque ligne ; espace bien les signes.",
             signes, e, prefixe='sig')
    grandes = ['a o', 'e c', 'g y', 's z', 'n m', 'f k', 'b d', 'S G', '& ?', '2 3']
    g.grille(8, 'Planche 7/8 — les grandes lettres, à dessiner',
             "Ici tu peux DESSINER : grand, lentement, ta plus belle version. Une fois chaque lettre.",
             [(m.replace(' ', ''), m, m.replace(' ', '   ')) for m in grandes], 17.5, colonnes=2, prefixe='grand', ecart=2.6)
    # le texte libre : des lignes de base seules, à 11 mm (un cahier ordinaire) — la taille de l'auteur, on la mesure
    pg, cases = g.nouvelle(9, 'Planche 8/8 — un texte libre, à ta taille habituelle',
                           "Recopie le texte gris à ta vitesse normale, puis continue avec ce que tu veux.")
    y = pg.paragraphe(X0, Y0+1.0, X1-X0, [(TEXTE_LIBRE, 'F3')], 9.0, coul=GRIS)+2.0
    k = 0
    while y+11.0 <= Y1:
        k += 1; yb = y+8.0
        pg.trait(X0, yb, X1, yb, 0.7, BLEU)
        cases.append({'id': 'libre-%02d' % k, 'lire': TEXTE_LIBRE if k == 1 else '',
                      'cadre': [X0, round(y, 3), X1-X0, 11.0], 'etiquette': None, 'hauteur_x_mm': None,
                      'lignes': {'base': round(yb, 3)}})
        y += 11.0
    mode_d_emploi(g)
    return g


SECTIONS_CAPTURE = [
    ('min', 2, 'Minuscules', 'Minuscules', 'case',
     "Trois fois la lettre, détachées, avec l'attaque et la sortie que tu leur fais d'habitude."),
    ('n', 3, 'Liaisons basses', 'Liaisons n', 'case',
     "Deux fois le mot, d'un seul geste, comme au milieu d'un mot (une fois s'il est long)."),
    ('o', 4, 'Liaisons hautes', 'Liaisons o', 'case',
     "Deux fois le mot, d'un seul geste : après le o, la plume part du haut de la lettre."),
    ('mots', 5, 'Mots et phrases', 'Mots', 'ligne', "Une fois la ligne, à ta vitesse habituelle."),
    ('cap', 6, 'Capitales', 'Capitales', 'case',
     "La capitale seule, puis le mot : on voit si tu la lies à la lettre suivante."),
    ('sig', 7, 'Chiffres, signes et accents', 'Signes', 'ligne', "Une fois la ligne ; espace bien les signes."),
    ('grand', 8, 'Grandes lettres', 'Grandes', 'grand',
     "Ici tu peux dessiner : grand, lentement, ta plus belle version. Une fois chaque lettre."),
    ('libre', 9, 'Texte libre', 'Libre', 'libre', "Recopie la ligne à ta vitesse normale."),
]


def page_capture(g, chemin):
    """La page de capture au stylet : les mêmes cases que les planches (mêmes identifiants), le texte libre découpé en
    lignes courtes."""
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'capture_ecriture_tpl.html'), encoding='utf-8').read()
    par_code = {p['code']: p for p in g.plan}
    cases, sections = [], []
    for sid, code, nom, court, taille, consigne in SECTIONS_CAPTURE:
        sections.append({'id': sid, 'nom': nom, 'court': court, 'consigne': consigne})
        if sid == 'libre':
            lignes, cour = [], ''
            for m in TEXTE_LIBRE.split(' '):
                if cour and len(cour)+1+len(m) > 30: lignes.append(cour); cour = m
                else: cour = (cour+' '+m).strip()
            lignes.append(cour)
            for k, li in enumerate(lignes+['', '']):
                cases.append({'id': 'libre-%02d' % (k+1), 'section': sid, 'taille': taille, 'lire': li, 'montre': li,
                              'court': str(k+1), **({} if li else {'vide': 'ce que tu veux'})})
            continue
        for k, c in enumerate(par_code[code]['cases']):
            et = c['lire']; court_ = et
            if sid == 'cap': et = c['lire'].replace(' ', ' · ', 1) if c['lire'] else ''; court_ = c['lire'].split(' ')[0]
            if sid == 'cap' and c['id'] == 'cap-acc': et, court_ = 'Été · Île · Ça', 'ÉÎÇ'
            if sid == 'grand': et = c['lire'].replace(' ', '   ')
            if sid in ('mots', 'sig'): court_ = str(k+1)
            d = {'id': c['id'], 'section': sid, 'taille': taille, 'lire': c['lire'], 'montre': et, 'court': court_ or '+'}
            if not c['lire']:
                d['vide'] = 'tes autres formes de lettres' if sid == 'min' else 'un signe à ta façon'
                d['consigne'] = ("Si tu fais certaines lettres de deux façons (r, s, z…), écris ici les autres formes."
                                 if sid == 'min' else "Un signe que tu fais à ta façon (§, ¶, une flèche, un cœur…).")
            cases.append(d)
    unites = {'xh': g.xh, 'asc': g.asc, 'dsc': g.dsc, 'cap': g.cap}
    cle = unicodedata.normalize('NFD', g.famille).encode('ascii', 'ignore').decode().lower().replace(' ', '-') or 'police'
    j = lambda v: json.dumps(v, ensure_ascii=False).replace('<', '\\u003c')
    html = (tpl.replace('/*CASES*/[]', j(cases)).replace('/*SECTIONS*/[]', j(sections)).replace('/*UNITES*/{}', j(unites))
            .replace('__POLICE__', g.famille).replace('__XH__', str(g.xh)).replace('__CLE__', cle))
    with open(chemin, 'w', encoding='utf-8') as f: f.write(html)
    return len(cases)


def ecrire_pdf(pages, chemin):
    objs = {1: '<< /Type /Catalog /Pages 2 0 R >>'}
    polices = {'F1': 'Helvetica', 'F2': 'Helvetica-Bold', 'F3': 'Helvetica-Oblique'}
    for k, (nom, base) in enumerate(polices.items()):
        objs[3+k] = '<< /Type /Font /Subtype /Type1 /BaseFont /%s /Encoding /WinAnsiEncoding >>' % base
    res = '<< /Font << %s >> >>' % ' '.join('/%s %d 0 R' % (nom, 3+k) for k, nom in enumerate(polices))
    kids = []; n = 6
    flux = {}
    for pg in pages:
        flux[n+1] = zlib.compress('\n'.join(pg.ops).encode('latin-1'), 9)
        objs[n] = ('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %.3f %.3f] /Resources %s /Contents %d 0 R >>'
                   % (LARGEUR*MM, HAUTEUR*MM, res, n+1))
        kids.append(n); n += 2
    objs[2] = '<< /Type /Pages /Kids [%s] /Count %d >>' % (' '.join('%d 0 R' % k for k in kids), len(kids))
    out = bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n'); off = {}
    for i in range(1, n):
        off[i] = len(out)
        if i in flux:
            out += b'%d 0 obj\n<< /Length %d /Filter /FlateDecode >>\nstream\n' % (i, len(flux[i])) + flux[i] + b'\nendstream\nendobj\n'
        else:
            out += ('%d 0 obj\n%s\nendobj\n' % (i, objs[i])).encode('latin-1')
    x = len(out)
    out += ('xref\n0 %d\n0000000000 65535 f \n' % n).encode()
    for i in range(1, n): out += ('%010d 00000 n \n' % off[i]).encode()
    out += ('trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (n, x)).encode()
    with open(chemin, 'wb') as f: f.write(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('style', nargs='?', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'glycine.json'))
    ap.add_argument('-o', '--sortie', default='.')
    a = ap.parse_args()
    P = json.load(open(a.style, encoding='utf-8'))
    g = construire(P)
    os.makedirs(a.sortie, exist_ok=True)
    pdf = os.path.join(a.sortie, 'gabarit-ecriture.pdf'); plan = os.path.join(a.sortie, 'gabarit-ecriture.json')
    ecrire_pdf(g.pages, pdf)
    doc = {'police': g.famille, 'unites': {'xh': g.xh, 'cap': g.cap, 'asc': g.asc, 'dsc': g.dsc},
           'page_mm': [LARGEUR, HAUTEUR], 'reperes_mm': REPERES, 'cote_repere_mm': COTE_REPERE,
           'repere_evide': 0, 'code': {'x0_mm': CODE_X, 'y_mm': CODE_Y, 'pas_mm': CODE_PAS, 'cote_mm': CODE_COTE,
                                       'bits': CODE_BITS, 'poids_fort': 'gauche'},
           'pages': g.plan}
    with open(plan, 'w', encoding='utf-8') as f: json.dump(doc, f, ensure_ascii=False, indent=1)
    n = sum(len(p['cases']) for p in g.plan)
    print('%s (%d pages) et %s (%d cases)' % (pdf, len(g.pages), plan, n))
    cap = os.path.join(a.sortie, 'capture-ecriture.html')
    print('%s (%d cases à écrire au stylet)' % (cap, page_capture(g, cap)))


if __name__ == '__main__':
    main()
