"""attachee.py — recettes de la base « attachée » (police de démonstration : Liseron).

Une écriture attachée se construit en DEUX TEMPS : d'abord une police penchée normale, aux lettres détachées, validée
seule ; ensuite les raccords entre ses lettres, avec de petites adaptations si nécessaire.

  TEMPS 1 (validé) : une ITALIQUE normale, monoligne, à la plume ronde, aux lettres DÉTACHÉES — la lettre seule, ce
     que montrent un logiciel sans calt et une minuscule isolée.
  TEMPS 2 (ce module) : les RACCORDS, posés par calt (LIAISONS) selon les deux voisines de chaque minuscule. Le corps de
     la lettre ne change pas : une forme lui ajoute une entrée ou prolonge sa sortie, sans jamais la rogner — c'est
     l'entrée de la lettre suivante qui s'adapte. Toutes les paires de minuscules se lient, accents et œ æ compris.
     Quatre familles de sortie, une jonction chacune, posée sur la frontière : le crochet d'un fût ('b'), le bas d'une
     ronde ('c'), le sommet d'une ronde ('h'), le bout d'un bras ou d'une barre ('k'). Après une sortie haute, la
     liaison descend un peu (le creux) et remonte vers le HAUT de la lettre suivante : elle ne lui casse pas sa
     structure. On entre dans une ronde par son extrême gauche (après un fût) ou par le haut (de loin ou d'en haut),
     jamais par un raccord droit dans son flanc. Un seul s, le s validé, seul ou lié : il entre comme une ronde.
     L'ESPACEMENT de l'écriture liée est le sien : un même blanc entre le dernier flanc d'une lettre et le premier de la
     suivante (`blanc_lie`), quelle que soit la liaison ; chaque sortie finit à une distance connue de son flanc.

LA CHARTE (une décision par point, tenue sur toutes les lettres — règles 42 et 42 bis) :
  - l'outil : une plume RONDE, trait constant, chaque bout est un demi-disque ; aucune coupe droite ;
  - la pente : `inclinaison` (12°), appliquée au squelette — les traits gardent leur épaisseur ;
  - le haut des fûts : un bout rond, sans attaque (i j m n p r u v w y, et les montantes b d h k l) ;
  - les ARCHES (h m n r, la panse de b p) naissent DANS le fût, haut (`branche`), et en partent en biais : la branche
    de l'italique ; la panse de a d g q naît de même dans le fût de droite. Le u et le y sont le n retourné ;
  - le pied d'un fût qui FINIT la lettre (a d h i l m n t u) : la SORTIE, un court crochet qui tourne sur la ligne et
    remonte à 50° — le même partout ; le pied d'un fût suivi d'une arche (h m n p r, le premier fût) : un bout rond ;
  - les jambages (f g j y) : le même crochet, en miroir, plus grand, en courbe tendue ; ceux de p et q : un bout rond ;
  - les courbes ouvertes (c e s, le haut du f, le bras du r) finissent sur un bout rond, la tangente à ~45° ;
  - les diagonales (k v w) : droites, bouts ronds ; deux diagonales partagent leur pointe (angle net dedans, rond
    dehors) ; le x et le z sont ceux des écritures scolaires : deux arrondis dos à dos (« ɔc ») ; une arche, la
    diagonale, et un jambage ;
  - les rondes : le o est un anneau ; c e et les panses en dérivent (mêmes hauteurs, même dépassement) ;
  - le point : un disque un peu plus large que le trait (`dot`) ; virgule, guillemets, accents : la même plume ;
  - les capitales : des romaines écrites à la même plume, penchées de même.
"""
import math
import glyphs as G0
from glyphs import F
from pen import Sk, Stroke, KC, add, sub, mul, unit, left, dist, cross, dot, super_arc, oval_contour, _contour, _rev, flat
import variantes

VARIANTES = {}


def vd(a):
    """Vecteur unitaire de direction a (degrés, 0 = droite, 90 = haut)."""
    r = math.radians(a)
    return (math.cos(r), math.sin(r))


def angle(v):
    return math.degrees(math.atan2(v[1], v[0]))


# ----------------------------------------------------------------------------- la plume ronde : bouts en demi-disque
def _demi_disque(A, B):
    """Demi-cercle de A à B (deux coins d'un bout de trait), bombé vers l'extérieur : deux quarts de cercle."""
    m = unit(sub(B, A)); r = dist(A, B)/2; o = (m[1], -m[0])               # o : vers l'extérieur du trait
    c = mul(add(A, B), 0.5); S = add(c, mul(o, r)); k = KC*r
    return [('C', A, add(A, mul(o, k)), sub(S, mul(m, k)), S), ('C', S, add(S, mul(m, k)), add(B, mul(o, k)), B)]


def capsule(st, bouts='01'):
    """Le contour d'un trait (pen.Stroke) dont les bouts nommés sont arrondis par la plume : un seul contour, le bord
    du trait, puis un demi-disque, l'autre bord, l'autre demi-disque. Même nombre de points à toutes les graisses."""
    segs = list(st.R)
    if '1' in bouts: segs += _demi_disque(st.R[-1][-1], st.L[-1][-1])
    segs += [_rev(s) for s in reversed(st.L)]
    if '0' in bouts: segs += _demi_disque(st.L[0][1], st.R[0][1])
    return _contour(segs)


class Chemin:
    """Un geste, dans l'espace droit : départ, droites, courbes tangentes aux directions données (cubiques d'Hermite).
    Les directions sont des angles en degrés. Une courbe dont les deux directions diffèrent de θ prend des poignées de
    longueur k × corde, k = 2 / (3 (1 + cos θ/2)) : c'est la cubique la plus proche d'un arc de cercle."""

    def __init__(self, g, x, y, a, l=None):
        self.g = g; self.sk = g.sk(); self.sk.move(x, y, l); self.p = (float(x), float(y)); self.d = vd(a)

    def droite(self, x, y):
        q = (float(x), float(y)); self.d = unit(sub(q, self.p)); self.sk.line(*q); self.p = q
        return self

    def avance(self, L):
        """Une droite de longueur L dans la direction courante."""
        return self.droite(*add(self.p, mul(self.d, L)))

    def vers(self, x, y, a, k=None, l=None):
        """Une courbe jusqu'à (x, y), où elle arrive dans la direction a. l : la largeur du trait à son bout (un trait dont
        le départ a reçu une largeur, comme la virgule)."""
        q = (float(x), float(y)); d1 = vd(a); L = dist(self.p, q)
        if k is None:
            th = math.acos(max(-1.0, min(1.0, dot(self.d, d1))))
            # SANS VAGUELETTE : si les deux tangentes se croisent devant le départ et derrière l'arrivée (au sommet V), les
            # poignées vont vers V, chacune dans sa proportion (celle d'un arc de cercle du même tour) : le polygone est
            # convexe, la courbe tourne d'un seul sens. Pour un arc symétrique, c'est exactement la courbe d'avant ; pour
            # un arc dissymétrique, des poignées égales le faisaient d'abord tourner un peu à l'envers (une vaguelette).
            den = cross(self.d, d1); r = sub(q, self.p)
            if abs(den) > 1e-6 and th < math.radians(170.0):
                s0, s1 = cross(r, d1)/den, cross(self.d, r)/den
                if s0 > 0 and s1 > 0:
                    f = (4.0/3.0)*math.tan(th/4)/math.tan(th/2)
                    self.sk.curve(add(self.p, mul(self.d, f*s0)), sub(q, mul(d1, f*s1)), q, l)
                    self.p, self.d = q, d1
                    return self
            k = 2.0/(3.0*(1.0+math.cos(th/2)))
        self.sk.curve(add(self.p, mul(self.d, k*L)), sub(q, mul(d1, k*L)), q, l)
        self.p, self.d = q, d1
        return self

    def arc(self, cx, cy, rx, ry, a0, a1, k=None):
        """Un arc d'ovale (angles en degrés, sens donné par a0 -> a1), qui part du point courant."""
        k = self.g.C.sq if k is None else k
        self.sk.arc(cx, cy, rx, ry, a0, a1, k)
        P = super_arc(cx, cy, rx, ry, k, a0, a1)[-1]
        self.p, self.d = P[3], unit(sub(P[3], P[2]))
        return self


def sur_arc(cx, cy, rx, ry, k, a0, a1):
    """(point, direction en degrés) au bout a1 d'un arc d'ovale parcouru de a0 vers a1."""
    P = super_arc(cx, cy, rx, ry, k, a0, a1)[-1]
    return P[3], angle(sub(P[3], P[2]))


class Ctx(G0.Ctx):
    """Un master. La pente de dessin (`inclinaison`) s'ajoute à celle de l'axe : elle est appliquée au squelette."""

    def __init__(self, P, w, slant=0.0):
        super().__init__(P, w, slant+P.get('inclinaison', 12.0))
        w = self.w; X = self.X
        # LA PLUME À PRESSION (option "pression", relevée sur les scripts : courbes.py, chantiers/semi-liee.md) : la largeur
        # du trait suit sa DIRECTION — le plein dans la pente (le geste qui descend appuie), le délié loin d'elle (la montée
        # des liaisons, les horizontales) ; largeur = délié + (plein − délié) × cos(écart à la pente)^p.
        self.pression = float(P.get('pression', 0.0)); self.pp = float(P.get('pression_p', 4.0))
        self.sens = bool(P.get('pression_sens', False)); self.boucles = bool(P.get('boucles', False))
        self.ap = 90.0-math.degrees(math.atan(self.t))  # la direction des pleins : la pente, dans l'espace final
        hw = largeur_plume(self, (1.0, 0.0), w) if self.pression else w   # le haut et le bas d'une ronde : un délié
        self.hw = hw
        self.yb = -self.ov+hw/2                        # squelette du bas d'une ronde, d'un crochet (son BORD sur la ligne)
        self.top = X+self.ov-hw/2                      # squelette du haut d'une ronde, d'une arche
        self.tc = X-w/2                                # squelette du haut d'un fût (le bout rond touche la hauteur d'x)
        self.pn = P.get('pas_n', 0.50)*X+0.55*w        # le pas des fûts du n, d'axe à axe
        self.ybr = P.get('branche', 0.56)*X            # où l'arche naît dans le fût
        self.ybp = P.get('branche_panse', 0.62)*X      # où la panse de a d g q (b p) naît dans le fût
        self.rc = 0.10*X+0.35*w                        # rayon du crochet de sortie (plus grand qu'un demi-trait au plus gras)
        self.rd = 0.11*X+0.38*w                        # rayon du crochet d'un jambage (f g j y)
        # L'APPROCHE D'UN FÛT, minuscules et capitales, donnée aux deux graisses extrêmes (linéaire entre les deux). Les
        # deux se règlent à part : le fût d'une minuscule porte la sortie, qui avance déjà vers la voisine ; celui d'une
        # capitale n'a rien (sinon, au rapport fixe de sb_stem, les capitales se serrent : « HIJKLMN » se touche presque).
        ws = sorted(P['weights'].values()); f_ = (w-ws[0])/((ws[-1]-ws[0]) or 1.0)
        lc, uc = P.get('sb_stem', [56, 36]), P.get('sb_stem_uc', [100, 84])
        n_, u_ = lc[0]+(lc[1]-lc[0])*f_, uc[0]+(uc[1]-uc[0])*f_
        self.sb = dict(lc_S=n_, lc_R=0.60*n_, uc_S=u_, uc_R=0.70*u_)
        # --- LES RACCORDS (temps 2). Deux sortes de jonction, posées sur la frontière entre deux lettres.
        # Basse : la sortie (le crochet) continue tout droit sous l'angle `al` ; de part et d'autre de la frontière, sur Lj,
        # la sortie de l'une et l'entrée de l'autre sont DROITES et se recouvrent de 2 e : le bout rond de chacune est
        # caché dans l'autre (Lj ≥ 2 e + ½ trait). Haute (après b o p, et f r v w) : la sortie descend un peu sous la
        # hauteur d'x (le creux), y file à plat sur Lh, et l'entrée remonte vers le haut de la lettre suivante. Là, les
        # deux traits finissent COUPÉS sur la jonction (sans bout rond : rien à cacher) ; il suffit qu'ils soient droits
        # et confondus sur 2 e (Lh ≥ 2 e) : la liaison haute reste courte, la lettre suivante vient près du bras du r.
        self.e = 5.0
        self.Lj = 16.0+0.5*w
        self.al = P.get('sortie', 50.0)                # la direction où finit le crochet : le raccord la garde
        self.u = vd(self.al)
        # PLUME LISSÉE : la liaison basse n'est plus droite de part et d'autre de la jonction, mais COURBE — la sortie y
        # arrive en tournant de `dlz` degrés, l'entrée en repart en tournant encore d'autant : du bas du crochet au fût
        # suivant, la liaison tourne d'un seul sens (droite sur 2 × Lj, elle se raidissait en gras : Lj grandit avec le
        # trait — « plus on grossit, plus les courbes sont droites, surtout sur les liaisons »). Au raccord, les deux
        # traits gardent la même direction (al) et se recouvrent tout droit sur ± e : leurs bouts restent cachés.
        self.dlz = 10.0 if self.pression and P.get('pression_douceur') else 0.0
        self.uE, self.uS = vd(self.al-self.dlz/2), vd(self.al+self.dlz/2)   # les cordes de la sortie et de l'entrée
        # le bout du crochet : à 50°, 0,62 rayon au-dessus de la ligne ; plus couché, plus bas d'autant
        self.yE = self.yb+0.62*self.rc*math.tan(math.radians(self.al))/math.tan(math.radians(50.0))
        if self.dlz:                                   # (plume lissée : le bout du crochet là où son dernier arc tourne
            self.yE = self.yb+0.8*self.rc*math.tan(math.radians((self.al-self.dlz)/2))   # RÉGULIÈREMENT — sa corde
        #                                                à mi-virage ; plus haut, la corde était presque dans la direction
        #                                                d'arrivée et l'arc tournait d'un coup en bas : un coin au pied)
        self.yJ = self.yE+self.Lj*self.uE[1]           # la jonction basse, sur la frontière
        self.S0 = (self.Lj*self.uS[0], self.yJ+self.Lj*self.uS[1])    # fin de la partie droite (ou courbe) d'une entrée basse
        # LA SORTIE D'UNE RONDE PAR LE BAS (c e œ æ s, famille 'c') : l'arrondi du bas SE PROLONGE, large et bas (rayon
        # Rc), jusqu'à la direction `alc`, puis tout droit sur Lj jusqu'à sa jonction, plus basse et plus couchée que celle
        # du crochet d'un fût. La liaison monte loin de la languette du e, d'un mouvement naturel (« tu allonges
        # l'arrondi comme ça, naturellement, il arrive facilement à là où il doit arriver »).
        self.alc = P.get('sortie_ronde', 30.0)
        self.uc = vd(self.alc)
        self.Rc = 2.2*self.rc
        self.yEc = self.yb+self.Rc*(1.0-math.cos(math.radians(self.alc)))
        self.ucE, self.ucS = vd(self.alc-self.dlz/2), vd(self.alc+self.dlz/2)
        self.yJc = self.yEc+self.Lj*self.ucE[1]
        self.S0c = (self.Lj*self.ucS[0], self.yJc+self.Lj*self.ucS[1])
        self.Lh = 2.0*self.e+2.0                       # partie droite d'un raccord haut, de chaque côté (bouts coupés)
        self.yc = self.tc-P.get('creux', 0.06)*X       # la jonction haute d'un bras (r v w), au fond du creux
        # celle d'une ronde (o b p) : plus bas, au fond de l'ARRONDI qui joint deux rondes — la sortie quitte la panse sur
        # son épaule, tangente, et descend un peu ; l'entrée remonte épouser la ronde suivante de même : la liaison reste
        # dehors, elle n'entre dans aucune des deux formes
        self.yh = self.tc-P.get('creux_rond', 0.15)*X
        # celle de la barre du f : à sa hauteur, sans creux ; devant un fût, la barre file droit sur le haut du fût
        self.haut = {'h': self.yh, 'k': self.yc, 'f': self.tc}
        # celle du r (famille 'r') : le bras du r, qui finit en retombant (ar sous l'horizontale), CONTINUE sa descente
        # tout droit jusqu'à sa jonction ; la lettre suivante y entre en passant par un petit creux et remonte dans son
        # flanc, sous son sommet (« que le R descende en une seule fois […] avec une ligne smooth reliée à un autre point
        # de la lettre suivante » : remonter au sommet de la suivante, après le bras, dessinait « une sorte de cœur »)
        self.ar = 38.0; self.ur = vd(-self.ar)
        self.Lr = self.Lj                              # ses parties droites (plus courtes, la liaison partait plus haut et
        #                                                devait aller plus loin pour descendre sous le sommet suivant)
        self.ybr_r = self.top-0.06*X                   # le bout du bras du r
        self.yJr = self.ybr_r-self.Lr*math.sin(math.radians(self.ar))
        self.S0r = (self.Lr*self.ur[0], self.yJr+self.Lr*self.ur[1])
        self.ep = P.get('epaule', 45.0)                # la tangente où la liaison quitte une ronde, et où elle y entre
        self.rh = 0.55*w+8.0                           # rayon du coin où le dernier bras de v w tourne à plat
        self.rxo = P.get('ronde', 0.47)*self.pn; self.rxc = 0.92*self.rxo   # 'ronde' : la panse du o (0,47 : l'italique ; 0,6 : le script)
        # LE RYTHME DE L'ÉCRITURE LIÉE : entre le dernier flanc d'une lettre et le premier de la suivante, un même blanc
        # (`blanc_lie`, en part du blanc intérieur du n), quelle que soit la liaison qui les joint. Pour le tenir, chaque
        # sortie finit à une distance connue de son dernier flanc (`flanc`, depuis la jonction : négatif, le flanc est
        # avant elle) : une par famille de sorties — le crochet d'un fût ('b'), le bas d'une ronde ('c'), le sommet d'une
        # ronde ('h'), le bout d'un bras ou d'une barre ('k', dont le flanc n'est qu'une pointe : le blanc y est réduit).
        cosj = self.Lj*self.uE[0]
        self.run = lambda dy: 1.6*abs(dy)+0.04*X       # la longueur d'une descente douce de dy (sans coude, en gras aussi)
        self.monte = lambda dy: max(1.3*abs(dy), 0.6*w)  # celle d'une entrée qui remonte du creux en pointe au haut d'un fût
        self.flanc = {'b': 0.5*w-1.8*self.rc-cosj,
                      'c': self.rxc+0.5*w-self.Rc*math.sin(math.radians(self.alc))-self.Lj*self.ucE[0],
                      'h': self.rxo+0.5*w-self.run(self.top-self.yc)-self.Lh,
                      'k': None,
                      'r': 0.5*w-0.78*self.pn-self.Lr*math.cos(math.radians(self.ar))}   # le fût du r, depuis sa jonction
        W = P.get('blanc_lie', 0.85)*(self.pn-w)
        self.blanc = {'b': W, 'c': W, 'h': W, 'k': W, 'r': W}
        # après un bras ou une barre (f r v w), la lettre suivante vient aussi près que le raccord le permet : son premier
        # trait à Lh + kroom de la jonction ; c'est la sortie qui s'allonge, si son flanc (à mi-hauteur) le demande.
        self.kroom = P.get('marge_bras', 0.08)*X
        self.flanc['k'] = self.Lh+self.kroom-0.5*w-W
        self.flanc['f'] = self.flanc['k']; self.blanc['f'] = W
        # ... et ce blanc est celui que l'ŒIL voit : une ronde, un côté ouvert (c e, x z) creusent le blanc au-dessus et
        # au-dessous de leur flanc ; la lettre s'approche d'autant (optique(), lu sur les lettres seules).
        self.bords, self.optL, self.optR, self.departs = {}, {}, {}, {}

    def glyph(self, name, uni=None, case='lc', sb=('S', 'S'), ax=None, lref=None):
        g = Plume(self, name, uni, case, sb, ax, lref)
        g.crochets = []                                # les crochets de sortie dessinés (squelette) : un seul dessin
        self.glyphs[name] = g
        return g

def _appui(C, e):
    """La part du plein, pour un trait à e degrés de la pente : cos^p, ou — "pression_seuil" (degrés) — un cosinus ÉCRÊTÉ,
    nul au-delà du seuil : le délié est alors exactement plat autour de l'horizontale (le bas d'une ronde tombe pile sur
    son repère ; en cos², il en débordait de 2 u) et le plein monte LARGEMENT vers la pente, comme dans les scripts
    relevés (Telma : 0,75 du plein à 30° de la pente, 0,45 à 45°, presque rien à 60°)."""
    c = math.cos(math.radians(e)); s = C.P.get('pression_seuil')
    if s is None: return max(0.0, c)**C.pp
    c0 = math.cos(math.radians(s)); t = max(0.0, (c-c0)/(1.0-c0))**C.pp
    return t*t*(3.0-2.0*t)                            # sans coude au seuil ni au plein (un coude de la loi : une marche)


def largeur_plume(C, d, w, sens=False):
    """La plume à pression : la largeur du trait dans la direction d (espace final). sens=True (option "pression_sens",
    la plume POINTUE) : seul le trait qui DESCEND appuie ; celui qui monte, même dans la pente, reste un délié (la
    montée d'une boucle, la remontée droite d'un o)."""
    if sens and getattr(C, 'sens', False):
        a = math.degrees(math.atan2(d[1], d[0])) % 360.0; bas = (C.ap+180.0) % 360.0
        e_ = min(abs(a-bas), 360.0-abs(a-bas))
        delie = w*(1.0-C.pression)
        return delie+(w-delie)*_appui(C, e_) if e_ < 90.0 else delie
    a = math.degrees(math.atan2(d[1], d[0])) % 180.0
    e = min(abs(a-C.ap), 180.0-abs(a-C.ap))
    delie = w*(1.0-C.pression)
    return delie+(w-delie)*_appui(C, e)


def _t_longueurs(P, k, n=96):
    """Les paramètres t qui coupent la cubique P en k morceaux de même longueur (t_0 = 0 ... t_k = 1)."""
    from pen import bez
    pts = [bez(P, i/n) for i in range(n+1)]; cum = [0.0]
    for a_, b_ in zip(pts, pts[1:]): cum.append(cum[-1]+dist(a_, b_))
    out = [0.0]; j = 0
    for q in range(1, k):
        cible = cum[-1]*q/k
        while cum[j+1] < cible: j += 1
        f = (cible-cum[j])/max(1e-12, cum[j+1]-cum[j]); out.append((j+f)/n)
    return out+[1.0]


def _subdiviser(sk, k, interieur=None):
    """Coupe chaque cubique du squelette en k morceaux (de Casteljau) : plus de nœuds pour la plume à pression.
    interieur : un autre nombre pour les cubiques qui ne sont ni la première ni la dernière du trait."""
    segs, meta = [], []; n_ = len(sk.segs)
    for j_, (sg, m) in enumerate(zip(sk.segs, sk.meta if len(sk.meta) == n_ else [None]*n_)):
        if sg[0] != 'C': segs.append(sg); meta.append(m); continue
        k_ = interieur if interieur and 0 < j_ < n_-1 and not getattr(sk, 'closed', False) else k
        P = [sg[1], sg[2], sg[3], sg[4]]
        ts = _t_longueurs(P, k_) if getattr(sk, 'longueurs_egales', False) else None
        t_pris = 0.0
        for i in range(k_, 1, -1):                      # on détache le premier 1/i du reste, k-1 fois
            t = 1.0/i
            if ts is not None:                          # (morceaux de MÊME LONGUEUR : le paramètre t les faisait de 49
                T_ = ts[k_-i+1]; t = (T_-t_pris)/(1.0-t_pris); t_pris = T_   # à 152 u sur une même courbe)
            a = add(P[0], mul(sub(P[1], P[0]), t)); b = add(P[1], mul(sub(P[2], P[1]), t)); c = add(P[2], mul(sub(P[3], P[2]), t))
            ab = add(a, mul(sub(b, a), t)); bc = add(b, mul(sub(c, b), t)); m_ = add(ab, mul(sub(bc, ab), t))
            segs.append(('C', P[0], a, ab, m_)); meta.append(m)
            P = [m_, bc, c, P[3]]
        segs.append(('C', P[0], P[1], P[2], P[3])); meta.append(m)
    sk.segs = segs; sk.meta = meta


def _largeurs(C, ch, w, reperes=True):
    """Les largeurs d'un geste à la plume à pression. La direction donne la largeur (largeur_plume), puis la PRESSION
    SE LISSE LE LONG DU TRAIT ("pression_douceur", en part de x : l'écart-type d'une moyenne gaussienne sur la longueur
    du trait) : la main n'appuie ni ne relâche d'un coup. Sans ce lissage, là où le trait tourne vite (l'épaule d'un n,
    le pied d'un fût qui repart en crochet, le haut d'une boucle), la largeur sautait du délié au plein en quelques
    unités : une marche sur le bord, des bosses (retour : « à la place d'avoir un trait gras puis, à un moment, ça
    s'adoucit, on a un saut »). Chaque courbe est coupée en trois, chaque droite en quatre (des nœuds pour que la
    largeur varie sans facettes) ; leur NOMBRE ne dépend pas de la graisse (les masters restent compatibles)."""
    sk = ch.sk
    # trois morceaux par courbe au BOUT du trait (plus, une courbe courte — la fin d'une liaison — donnait des segments
    # de 4 u dont le bord se pliait : une DENT), six au milieu (à trois, la largeur, interpolée en ligne droite entre
    # deux nœuds éloignés, faisait un angle sur le bord d'une longue courbe : la panse du a, du g)
    if C.P.get('pression_douceur'): sk.longueurs_egales = True   # (plume lissée : des nœuds réguliers)
    _subdiviser(sk, C.P.get('pression_noeuds_bouts', 3), interieur=C.P.get('pression_noeuds', 3))
    if C.P.get('pression_douceur'): _couper_droites(sk, getattr(ch, 'pieces', 4))   # (huit pour un droit qui s'affine)
    sens = not getattr(ch, 'sans_sens', False)        # un trait droit de ligne() n'a pas d'ordre : sans le sens
    ws = [largeur_plume(C, d, w, sens) for d in _tangentes(sk.segs)]
    if getattr(ch, 'appui_debut', False): ws[0] = w   # un départ appuyé : le plein au premier nœud
    sig = C.P.get('pression_douceur', 0.0)*C.X
    ferme = getattr(sk, 'closed', False); ancres = []
    if sig > 0 and len(ws) > 2:
        pts = [sk.segs[0][1]]+[sg[-1] for sg in sk.segs]
        cum = [0.0]
        for a, b in zip(pts, pts[1:]): cum.append(cum[-1]+dist(a, b))
        per = cum[-1]
        # la longueur VUE par le lissage : une droite compte triple — la pression change là où le trait tourne (un trait
        # droit qui s'affine fait un goulot : le pied d'un fût, étranglé puis arrondi en boule ; une courbe qui s'affine
        # reste ronde). Un trait sans droite (un anneau, une courbe) n'est pas touché.
        fac = [3.0 if sg[0] == 'L' and C.P.get('pression_pente') else 1.0 for sg in sk.segs]
        cumM = [0.0]
        for k_, (a, b) in enumerate(zip(pts, pts[1:])): cumM.append(cumM[-1]+fac[k_]*dist(a, b))
        perM = cumM[-1]
        ecartM = (lambda a, b: min(abs(a-b), perM-abs(a-b))) if ferme else (lambda a, b: a-b)
        ecart = (lambda a, b: min(abs(a-b), per-abs(a-b))) if ferme else (lambda a, b: a-b)   # (un anneau : en boucle)
        dl = w*(1.0-C.pression); lis = []; tg = _tangentes(sk.segs)
        reps = [C.X+C.ov, -C.ov, C.ASC+C.ov, C.DSC-C.ov, C.CAP+C.ovc, -C.ovc, C.X, 0.0, C.ASC, C.CAP, C.DSC]
        # les ANCRES : les extrêmes en y du trait (tangente horizontale entre deux nœuds), près d'un repère
        ancres = [i for i in range(1, len(pts)-1)
                  if ((pts[i][1]-pts[i-1][1])*(pts[i+1][1]-pts[i][1]) <= 0 and abs(tg[i][1]) < 0.35*math.hypot(*tg[i])
                      and min(abs(pts[i][1]-r_) for r_ in reps) < 0.6*w
                      and pts[i][1] < (getattr(ch, 'ancres_sous', None) or 1e9))]   # (pas dans une boucle posée par l'encre)
        # la pression lissée sur le trait ENTIER, pas sur ses seuls nœuds : la largeur de la direction est prise tous
        # les 4 u le long du squelette, lissée, puis relevée aux nœuds (sur des nœuds espacés de 80 u, un lissage de
        # 30 u ne lissait rien : la largeur sautait de 56 à 109 d'un nœud au suivant, un coude sur le bord du s)
        from pen import dbez
        ds_, dw_ = [], []; kseg = []; kbout = []      # (kseg : la plus forte courbure de chaque segment, mesurée ;
        #                                               kbout : à ses deux bouts)
        for k_, sg in enumerate(sk.segs):
            L_ = cum[k_+1]-cum[k_]; m_ = max(2, int(math.ceil(L_/4.0))); km = 0.0; a_prec = None; ks_ = []
            for q in range(m_+1):
                t_ = q/m_; d_ = sub(sg[2], sg[1]) if sg[0] == 'L' else dbez(sg[1:], t_)
                if math.hypot(*d_) < 1e-9: d_ = tg[k_] if q == 0 else tg[k_+1]
                a_ = math.atan2(d_[1], d_[0])
                if a_prec is not None and L_ > 1e-6:
                    ks_.append(abs((a_-a_prec+math.pi) % (2*math.pi)-math.pi)/(L_/m_)); km = max(km, ks_[-1])
                a_prec = a_
                if q < m_: ds_.append(cumM[k_]+fac[k_]*L_*t_); dw_.append(largeur_plume(C, d_, w, sens))
            kbout.append((ks_[0] if ks_ else 0.0, ks_[-1] if ks_ else 0.0))
            kseg.append(km)
        if not ferme: ds_.append(cumM[-1]); dw_.append(ws[-1])
        # (plume lissée à pente bornée : la main ne devance pas le geste — le lissage regarde deux fois moins loin DEVANT
        # que derrière, dans le sens du trait : l'appui se relâche EN tournant, pas avant ; symétrique, il amincissait le
        # fût avant le virage du pied, un goulot)
        av = 0.5 if C.P.get('pression_pente') and not ferme else 1.0
        for i, si in enumerate(cum):
            num = den = 0.0
            for sj, wj in zip(ds_, dw_):
                e_ = ecartM(cumM[i], sj); sg_ = sig*av if (sj > cumM[i] and not ferme) else sig
                g_ = math.exp(-0.5*(e_/sg_)**2); num += g_*wj; den += g_
            # le lissage s'efface là où le trait POSE la lettre sur ses repères — un extrême (le haut d'une ronde, le bas
            # d'un crochet) près d'un repère — : la largeur y reste celle de la direction, sur laquelle ces repères sont
            # calculés (lissée, elle les faisait déborder de 2 à 10 u). L'effacement se règle sur la LONGUEUR de trait
            # (en S, sur 1,5 écart-type) : réglé sur l'angle, il se faisait en un segment dans un virage serré (le haut
            # d'une boucle) — une marche. (Pas aux bouts : un bout qui entre dans une lettre y gardait le plein brut de
            # sa direction ; les bouts posés sur un repère le sont par poser().)
            a = 1.0
            if reperes:
                for c_ in ancres:
                    u = min(1.0, abs(si-cum[c_])/(1.5*sig)); a = min(a, u*u*(3.0-2.0*u))
            v = ws[i]+(num/den-ws[i])*a
            # un virage plus serré que le demi-trait : le bord intérieur se replierait (une DENT au bout d'une entrée,
            # dès que le trait s'alourdit) — le trait n'y est jamais plus large que 1,2 fois son rayon de courbure
            # (règle 37 : les deux bords d'un trait ne se croisent pas)
            # la courbure AU NŒUD (mesurée de part et d'autre : prise sur tout le morceau voisin, celle du milieu d'un
            # virage bornait déjà le nœud où il commence — le fût s'allégeait sur sa droite, un goulot au pied), et, par
            # sécurité, celle du morceau entier (un pic de courbure entre deux nœuds), plus largement (1,8 rayon)
            k_n = max([kbout[i-1][1]] if i >= 1 and i-1 < len(kbout) else [0.0])
            k_n = max([k_n]+([kbout[i][0]] if i < len(kbout) else []))
            if k_n > 1e-9: v = min(v, 1.2/k_n)
            for j0 in (i-1, i):
                if 0 <= j0 < len(kseg) and kseg[j0] > 1e-9: v = min(v, 1.8/kseg[j0])
            lis.append(max(dl, v))
        # UNE PENTE BORNÉE : la largeur ne change jamais de plus de `pression_pente` (en u par unité de longueur de trait,
        # 0,7 : chaque bord à 19° au plus) — un plein qui arrive sur un délié ou un virage serré s'allège AVANT, sur la
        # longueur qu'il faut (retour : « quand on passe d'un truc gros à fin, au max, la transition n'est pas fluide »).
        # On n'amincit que le plein (l'enveloppe par-dessous) : les déliés, et ce qui touche les repères, ne bougent pas.
        kp = C.P.get('pression_pente')
        if kp:
            n_ = len(lis); env = list(lis)
            dd = lambda i, j: abs(cum[i]-cum[j]) if not ferme else min(abs(cum[i]-cum[j]), per-abs(cum[i]-cum[j]))
            for i in range(n_):
                for j in range(n_):
                    if lis[j]+kp*dd(i, j) < env[i]: env[i] = lis[j]+kp*dd(i, j)
            # l'enveloppe est faite de rampes droites : la largeur décroît à pente constante puis s'arrête net, et le
            # bord fait un genou à chaque changement de pente — elle est LISSÉE à son tour (sur un demi-écart-type ; une
            # moyenne garde la pente bornée). Les ancres, posées sur leur repère, gardent leur largeur.
            s2 = 0.5*sig; lis2 = []; fix = set(ancres) if reperes else set()
            for i in range(n_):
                if i in fix: lis2.append(lis[i]); continue
                num = den = 0.0
                for j in range(n_):
                    if ferme and j == n_-1: continue
                    g_ = math.exp(-0.5*(dd(i, j)/s2)**2); num += g_*env[j]; den += g_
                lis2.append(max(dl, num/den))
            lis = lis2
        ws = lis
    if getattr(ch, 'depart_delie', False) and sig > 0:   # (un départ en délié, qui s'épaissit en S sur 1,5 écart-type)
        dl = w*(1.0-C.pression); pts = [sk.segs[0][1]]+[sg[-1] for sg in sk.segs]; s_ = 0.0
        for i in range(len(ws)):
            if i: s_ += dist(pts[i-1], pts[i])
            u = min(1.0, s_/max(1.5*sig, getattr(ch, 'rampe', 0.0))); ws[i] = dl+(ws[i]-dl)*_rampe(ch, u)
    if getattr(ch, 'fin_delie', False) and sig > 0:   # (une fin en délié : le trait s'allège avant de rejoindre un délié)
        dl = w*(1.0-C.pression); pts = [sk.segs[0][1]]+[sg[-1] for sg in sk.segs]; s_ = 0.0
        for i in range(len(ws)-1, -1, -1):
            if i < len(ws)-1: s_ += dist(pts[i+1], pts[i])
            u = min(1.0, s_/max(1.5*sig, getattr(ch, 'rampe', 0.0))); ws[i] = dl+(ws[i]-dl)*_rampe(ch, u)
    if sig > 0 and not C.P.get('pression_pente'):     # des bords qui suivent le trait, sans ondulation (avec la pente
        ws = _bords_sans_contre_virage([sk.segs[0][1]]+[sg[-1] for sg in sk.segs], _tangentes(sk.segs), ws, ferme,
                                       fixes=set(ancres) if reperes else set())
    if sig > 0 and ancres and reperes:                # ET SANS DÉBORD : l'extrême posé sur un repère donne le haut (ou
        ws = _sous_les_ancres(C, [sk.segs[0][1]]+[sg[-1] for sg in sk.segs], _tangentes(sk.segs), ws, ancres, w)   # le bas)
    sk.ws = ws[:len(sk.segs)] if ferme else ws         # (une boucle : une largeur par segment, comme Sk.close)
    if sig > 0: sk.lisse = True                       # des bords lisses (pen._stroke_lisse)
    if sig > 0 and C.P.get('au_propre'):              # (la passe au propre : pen._sans_vagues, pen._lisser_rail ; les
        sk.au_propre = C.P['au_propre']; sk.ancres_idx = list(ancres) if reperes else []   # ancres ne bougent pas)
    if sig > 0 and getattr(ch, 'pied', False) and C.P.get('pression_pente') and not ferme:
        sk.ws_g, sk.ws_d = _pied_interieur(C, sk, ws, w)


def _pied_interieur(C, sk, ws, w):
    """LE PIED D'UN FÛT S'ALLÈGE PAR SON BORD INTÉRIEUR (dessin de l'auteur sur le i : le bord droit du fût commence
    à rentrer vers 0,4 x et descend en une seule courbe douce jusqu'au crochet ; le bord gauche reste droit). Le trait
    descend puis tourne à gauche (vers la droite de la lettre) : son bord intérieur est à GAUCHE du tracé. Sa largeur vue
    de ce côté suit une rampe douce (tangente à ses deux bouts) du plein, à 0,42 x, au délié, au bas du crochet ; le
    bord extérieur garde la largeur du trait (sinon : un goulot, puis une boule)."""
    pts = [sk.segs[0][1]]+[sg[-1] for sg in sk.segs]
    cum = [0.0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1]+dist(a, b))
    # le bas du crochet : le nœud le plus bas près de la ligne de base
    bas = min(range(len(pts)), key=lambda i: pts[i][1])
    if abs(pts[bas][1]-C.yb) > 0.5*w: return list(ws), list(ws)
    haut = next((i for i in range(bas, -1, -1) if pts[i][1] >= 0.42*C.X), 0)
    L = cum[bas]-cum[haut]
    if L < 1e-6: return list(ws), list(ws)
    dl = w*(1.0-C.pression); g_ = list(ws); d_ = list(ws)
    # LA RAMPE VA JUSQU'AU BOUT DU CROCHET, pas jusqu'à son bas (retour : « on aurait dit un jean qui sort d'un truc
    # tout gros […] on fait ça progressif vers la fin […] un peu plus large pour devenir moins large après, en utilisant
    # la courbe. C'est pas binaire ») : au bas du crochet, le trait garde encore une part de son plein, posée DANS la
    # courbe (le bord intérieur ; le bord extérieur reste sur la ligne), et s'allège en remontant jusqu'au délié de la
    # liaison. La largeur ne dépasse jamais 1,6 rayon de courbure (le bord intérieur se replierait).
    fin = next((i for i in range(bas+1, len(pts)) if pts[i][1] >= C.yE-1.0), len(pts)-1)
    if cum[fin]-cum[bas] > 4.0*C.rc: fin = bas        # (le trait continue loin après le pied : la rampe d'avant)
    tg = _tangentes(sk.segs)
    # deux rampes en S, tangentes à leurs bouts : du plein (0,42 x) à la largeur TENUE du bas du crochet (jusqu'à 0,4 du
    # plein au-dessus du délié), puis de celle-ci au délié, au bout du crochet. (Une seule rampe jusqu'au bout tenait le
    # plein trop bas dans le fût : la courbe intérieure se resserrait au bas, un genou.)
    # (la largeur tenue est bornée par la REMONTÉE du crochet : sur la remontée, la largeur baisse au rythme où le trait
    # monte — en S sur sa hauteur —, et le bord intérieur ne redescend jamais tant qu'elle perd moins de 1,33 fois ce
    # que le trait gagne en hauteur : plus large, il faisait une vague avant la pointe)
    dy = pts[fin][1]-pts[bas][1]
    r_bas = dl+min(0.4*(w-dl), 1.2*max(0.0, dy)) if fin > bas else dl

    def rampe_(i):                                     # (deux rampes en S, tangentes à leurs bouts : le bord intérieur
        if i <= bas: u = (cum[bas]-cum[i])/L           # rentre en UNE courbe douce, du fût au bas du crochet)
        else: u = 1.0-min(1.0, max(0.0, (pts[i][1]-pts[bas][1])/max(1e-6, dy)))
        a, b = (r_bas, w) if i <= bas else (dl, r_bas)
        return a+(b-a)*u*u*(3.0-2.0*u)
    for i in range(haut, fin+1):
        j0, j1 = max(i-1, 0), min(i+1, len(pts)-1)    # (la courbure au nœud, sur ses deux voisins)
        a_ = abs(math.atan2(cross(tg[j0], tg[j1]), dot(tg[j0], tg[j1])))
        k_ = a_/max(1e-6, cum[j1]-cum[j0]); cap = 1.6/k_ if k_ > 1e-9 else w
        # (sans borne par la largeur de la direction au bas du virage — le délié : la rampe y était coupée net, un genou)
        g_[i] = max(dl, min(rampe_(i), cap, w))
    # le bord EXTÉRIEUR : plein jusqu'où le fût commence à tourner, puis il s'affine dans le virage seulement (sur la
    # droite, il rentrait : un genou, à l'entrée du virage)
    tour = next((i for i in range(bas, haut, -1) if sk.segs[i-1][0] == 'L'), None)
    if tour is not None and cum[bas] > cum[tour]:
        Lt = cum[bas]-cum[tour]; w0 = max(ws[haut:tour+1] or [ws[tour]])
        tg_ = _tangentes(sk.segs); ligne = C.yb-dl/2   # (le bord du bas, sur la ligne)
        for i in range(haut, bas+1):
            if i <= tour: d_[i] = max(ws[i], w0)
            else:
                u = (cum[bas]-cum[i])/Lt; d_[i] = max(ws[i], dl+(w0-dl)*u*u*(3.0-2.0*u))
                tx = unit(tg_[i])[0]                   # (dans le virage, le bord extérieur ne passe pas sous la ligne :
                if tx > 0.05: d_[i] = max(ws[i], min(d_[i], 2.0*(pts[i][1]-ligne)/tx))   # un virage serré — le pied
                #                                         d'une jambe de capitale — le faisait déborder de 2 u)
    return g_, d_


def _rampe(ch, u):
    """La montée du délié au plein d'un trait qui naît (ou finit) en délié, u de 0 à 1 le long de la rampe. Il prolonge
    un autre trait (la sortie d'une panse, la queue du 9) : en S, tangent à ses deux bouts — son bord quitte celui de
    l'autre trait sans angle. Il part d'un COIN (le haut du 1, la fin du fût du 5 : ch.coin) : la plume appuie d'abord
    vite puis se pose — le bord ne tourne que d'un côté (en S, il faisait une marche : on la lisait comme une bosse)."""
    return u*(2.0-u) if getattr(ch, 'coin', False) else u*u*(3.0-2.0*u)


def _sous_les_ancres(C, pts, tg, ws, ancres, w):
    """Aucun nœud ne dépasse l'encre de l'extrême qui pose le trait sur son repère (une ancre) : lissée sur une plus
    grande longueur, la largeur des nœuds voisins grossissait plus vite que le trait ne s'écartait du repère — le bas
    du J, le haut du z passaient le repère de 1 à 2 u. Près d'une ancre du haut, l'encre d'un nœud reste dessous ; près
    d'une ancre du bas, dessus (jamais plus fin que le délié)."""
    dl = w*(1.0-C.pression); ws = list(ws); n = len(ws)
    cum = [0.0]
    for a_, b_ in zip(pts, pts[1:]): cum.append(cum[-1]+dist(a_, b_))
    portee = 0.35*C.X+w                                # (les nœuds voisins de l'ancre, le long du trait)
    for a in ancres:
        dy = 0.0                                       # un HAUT (le trait redescend de part et d'autre) ou un BAS — lu
        for pas in (-1, 1):                            # sur le trait, pas sur le repère le plus proche (le bas d'un
            j = a+pas                                  # jambage, près de la descendante sans débord, passait pour un haut
            while 0 <= j < n and abs(pts[j][1]-pts[a][1]) < 0.5: j += pas   # et écrasait le fût)
            if 0 <= j < n: dy += pts[j][1]-pts[a][1]
        if dy == 0.0: continue
        haut = dy < 0
        e = ws[a]/2*abs(unit(tg[a])[0])                # (|n_y| = |t_x| : la demi-largeur, verticalement)
        lim = pts[a][1]+e-1.0 if haut else pts[a][1]-e+1.0   # (1 u de marge : entre deux nœuds, le bord peut encore
        for i in range(n):                                   # dépasser un peu les nœuds)
            if i in ancres or abs(cum[i]-cum[a]) > portee: continue
            ny = abs(unit(tg[i])[0])
            if ny < 0.05: continue
            if haut and pts[i][1]+ws[i]/2*ny > lim: ws[i] = max(dl, 2*(lim-pts[i][1])/ny)
            if not haut and pts[i][1]-ws[i]/2*ny < lim: ws[i] = max(dl, 2*(pts[i][1]-lim)/ny)
    return ws


def _bords_sans_contre_virage(pts, tg, ws, ferme, tours=60, fixes=frozenset()):
    """LES BORDS SUIVENT LE TRAIT (règle 66) : là où le trait tourne, ses deux bords tournent du même côté que lui. Dans
    un virage serré où la largeur passe vite du plein au délié (le bas du 0, le haut du 9, l'attaque d'une panse), le
    bord intérieur se tordait dans l'autre sens — une ondulation dans la contre-forme, qu'on lit comme un tremblement.
    On y adoucit la largeur (moyenne avec les deux nœuds voisins), nœud par nœud, jusqu'à ce qu'aucun bord ne tourne à
    l'envers. Ailleurs, la largeur ne bouge pas."""
    n = len(ws); ws = list(ws)
    idx = range(n-1) if ferme else range(1, n-1)      # (une boucle : le dernier nœud est le premier)
    m = n-1 if ferme else n

    def vois(i): return ((i-1) % m, (i+1) % m) if ferme else (i-1, i+1)

    def tour(a, b, c):
        u, v = sub(b, a), sub(c, b); return math.atan2(cross(u, v), dot(u, v))
    for _ in range(tours):
        fautes = []
        for i in idx:
            a, c = vois(i); t0 = tour(pts[a], pts[i], pts[c])
            if abs(t0) < math.radians(0.5): continue
            for sg in (-1.0, 1.0):
                E = [add(pts[j], mul(left(unit(tg[j])), sg*ws[j]/2)) for j in (a, i, c)]
                te = tour(*E)
                if te*t0 < 0.3*t0*t0: fautes.append(i); break   # (au moins 30 % du virage du trait : à zéro, le bord
                #                                                   devenait droit, puis cassait au nœud suivant)
        if not fautes: break
        nv = list(ws)
        for i in fautes:                               # (une ancre, posée sur son repère, ne bouge pas)
            if i in fixes: continue
            a, c = vois(i); nv[i] = 0.5*ws[i]+0.25*(ws[a]+ws[c])
        if ferme: nv[n-1] = nv[0]
        ws = nv
    return ws


def _couper_droites(sk, n):
    """Coupe chaque droite du squelette en n morceaux égaux (un nombre fixe : les masters restent compatibles)."""
    segs, meta = [], []
    for sg, m in zip(sk.segs, sk.meta if len(sk.meta) == len(sk.segs) else [None]*len(sk.segs)):
        if sg[0] != 'L': segs.append(sg); meta.append(m); continue
        for j in range(n):
            segs.append(('L', add(sg[1], mul(sub(sg[2], sg[1]), j/n)), add(sg[1], mul(sub(sg[2], sg[1]), (j+1)/n))))
            meta.append(m)
    sk.segs, sk.meta = segs, meta


def _tangentes(segs):
    """La tangente en chaque nœud d'un squelette (le départ, puis la fin de chaque segment)."""
    out = []
    for i, sg in enumerate(segs):
        if sg[0] == 'L': d0 = d1 = sub(sg[2], sg[1])
        else:
            p0, p1, p2, p3 = sg[1:]
            d0 = sub(p1, p0) if dist(p1, p0) > 1e-6 else sub(p2, p0)
            d1 = sub(p3, p2) if dist(p3, p2) > 1e-6 else sub(p3, p1)
        if i == 0: out.append(d0)
        out.append(d1)
    return out


class Plume(G0.Glyph):
    """Une lettre écrite à la plume ronde. `dx` décale tout le dessin (pour une forme contextuelle, au temps 2)."""
    dx = 0.0

    def f(self, p):
        if isinstance(p, F): return (p[0], p[1])
        return self.C.tf((p[0]+self.dx, p[1]))

    def chemin(self, x, y, a, l=None):
        return Chemin(self, x, y, a, l)

    def trait(self, ch, bouts='01', w=None):
        """Épaissit un geste (Chemin) du trait de la plume ; ses bouts sont des demi-disques."""
        if getattr(ch, 'pied_geo', None): return self._trait_pied(ch, bouts, w)
        w = self.C.w if w is None else w
        if self.C.pression and getattr(ch.sk, 'ws', None) is None:          # la plume à pression : une largeur par nœud
            _largeurs(self.C, ch, w)
            pts = [ch.sk.segs[0][1]]+[sg[-1] for sg in ch.sk.segs]          # (pour le contrôle SAUT : la largeur le
            self.largeurs = getattr(self, 'largeurs', [])+[(pts, list(ch.sk.ws))]   # long du trait)
        if getattr(ch, 'coupe_debut', False): bouts = bouts.replace('0', '')   # bout coupé sur une jonction haute
        if getattr(ch, 'coupe_fin', False): bouts = bouts.replace('1', '')
        try: st = Stroke(ch.sk, w)
        except ValueError as e:
            from pen import _frame
            segs = ch.sk.segs
            coude = next((i for i in range(len(segs)-1) if abs(cross(_frame(segs[i], 1)[1], _frame(segs[i+1], 0)[1])) > 0.035
                          or dot(_frame(segs[i], 1)[1], _frame(segs[i+1], 0)[1]) < 0), None)
            raise ValueError(f"{self.name} : {e} — coude après le segment {coude} de {len(segs)}"
                             + (f", en ({segs[coude][-1][0]:.0f}, {segs[coude][-1][1]:.0f})" if coude is not None else ''))
        c = capsule(st, bouts)
        self.curves.append(c); self.skel += list(ch.sk.segs); self.parts.append(('curve', [c], []))
        return st

    def _droit(self, p):
        """D'un point de l'espace final à l'espace droit (l'inverse de f)."""
        C = self.C
        return (p[0]-(p[1]-C.pivot)*C.t-self.dx, p[1])

    def _trait_pied(self, ch, bouts, w):
        """LE PIED TRACÉ (règle 67, retour de l'auteur : « à la place de jouer avec les largeurs, faire un tracé externe,
        un tracé interne, puis comme ça, on garde une géométrie ») : le fût descend plein et s'arrête net au-dessus du
        pied ; le pied est un contour dessiné par ses DEUX BORDS — dehors, une droite puis un GRAND quart de cercle (le
        rayon du crochet plus le demi-fût) posé sur la ligne, puis une courbe régulière jusqu'au bout du crochet ;
        dedans, une droite plus longue puis un PETIT quart de cercle, puis une courbe jusqu'au même bout. L'épaisseur
        en découle : pleine dans le virage, elle va d'elle-même au délié du bout. La liaison repart du bout. (Tiré d'un
        squelette et d'une largeur, le bord intérieur faisait un genou, une vague ou un entonnoir selon la graisse.)"""
        C = self.C; geo = ch.pied_geo; k0, x, p0, d0 = geo['k0'], geo['x'], geo['p0'], geo['d0']
        r = C.rc; dl = C.hw; y0 = -C.ov; al = C.al-C.dlz; ua = vd(al)
        segs, meta = list(ch.sk.segs), list(ch.sk.meta)
        # 1. le fût, coupé net au-dessus du pied (caché dedans)
        fut = _copie(ch); fut.pied_geo = None; fut.pied = False
        fut.sk.segs, fut.sk.meta = segs[:k0], meta[:k0]; fut.sk.cur = self.f(p0); fut.p, fut.d = p0, d0
        dem = 0.5*largeur_plume(C, (-C.t, -1.0), C.w, True)*math.hypot(1.0, C.t)   # (demi-fût, à l'horizontale)
        yj = y0+r+dem+8.0
        fut.droite(x, yj); fut.coupe_fin = True
        st = self.trait(fut, bouts, w)
        a_, b_ = self._droit(st.R[-1][-1]), self._droit(st.L[-1][-1])
        (xl, ya), (xr, yb_) = sorted((a_, b_))
        # 2. le pied, par ses deux bords
        E = (x+1.8*r, C.yE)
        # (le bout se décale PERPENDICULAIREMENT DANS LA PENTE, comme les bords de la liaison qui en repart : décalé dans
        # l'espace droit, il ne tombait pas sur eux une fois penché — un cran à la jonction)
        Ef = self.f(E); uf = unit((ua[0]+C.t*ua[1], ua[1])); nf = (uf[1], -uf[0])
        Eb, Et = self._droit(add(Ef, mul(nf, dl/2))), self._droit(sub(Ef, mul(nf, dl/2)))
        Ro = (x-xl)+r; yl1 = y0+Ro                     # dehors : le grand rayon
        Ri = max(0.12*C.X, 0.35*r)                     # dedans : le petit rayon
        tb = dl+0.3*((xr-xl)-dl)                       # l'épaisseur tenue au bas du virage...
        tb = max(dl, min(tb, Et[1]-y0-2.0))            # ... sous le bout du crochet (le bord intérieur y remonte)
        ybi = y0+tb; yi1 = ybi+Ri; k = 0.5523

        def vers_(B, u0, P, u1):                       # (la courbe de B, dans u0, à P, dans u1 : poignées d'arc)
            den = cross(u0, u1); rr = sub(P, B)
            if abs(den) > 1e-6:
                s0, s1 = cross(rr, u1)/den, cross(u0, rr)/den
                if s0 > 0 and s1 > 0:
                    th = math.acos(max(-1.0, min(1.0, dot(u0, u1)))); f_ = (4.0/3.0)*math.tan(th/4)/math.tan(th/2)
                    return (add(B, mul(u0, f_*s0)), sub(P, mul(u1, f_*s1)), P)
            L_ = dist(B, P)/3
            return (add(B, mul(u0, L_)), sub(P, mul(u1, L_)), P)
        Bo, Bi = (xl+Ro, y0), (xr+Ri, ybi)
        ext = [('l', (xl, yl1)), ('c', (xl, yl1-k*Ro), (xl+Ro-k*Ro, y0), Bo), ('c',)+vers_(Bo, (1.0, 0.0), Eb, ua)]
        rb = dl/2; Mf = add(Ef, mul(uf, rb)); Ebf, Etf = add(Ef, mul(nf, rb)), sub(Ef, mul(nf, rb))
        D = self._droit                                # (le bout : un demi-disque tangent aux deux bords, rond dans la
        bout = [('c', D(add(Ebf, mul(uf, k*rb))), D(add(Mf, mul(nf, k*rb))), D(Mf)),   # pente — un disque posé à part
                ('c', D(sub(Mf, mul(nf, k*rb))), D(add(Etf, mul(uf, k*rb))), Et)]      # faisait une boule et un cran)
        q1, q2, _ = vers_(Bi, (1.0, 0.0), Et, ua)
        suite_ = len(segs) > k0+3
        if suite_:                                     # (une liaison suit : le pied finit COUPÉ au délié, un peu au-delà
            ext[-1] = ext[-1][:3]+(add(Eb, mul(ua, 0.5)),)   # du bout, et la liaison y repart coupée au délié, dans
            bout = [('l', add(Et, mul(ua, 0.5)))]      # la même direction : leurs bords se suivent, sans angle)
            q1, q2, _ = vers_(Bi, (1.0, 0.0), add(Et, mul(ua, 0.5)), ua)
        inte = bout+[('c', q2, q1, Bi), ('c', (xr+Ri-k*Ri, ybi), (xr, yi1-k*Ri), (xr, yi1)), ('l', (xr, yb_+1.0))]
        F_ = lambda p: self.f(p)
        ops = [(o[0],)+tuple(F_(p) for p in o[1:]) for o in ext+inte]+[('l', F_((xl, ya+1.0)))]
        c = (F_((xl, ya+1.0)), ops)
        self.curves.append(c); self.parts.append(('curve', [c], [])); self.skel += segs[k0:k0+3]
        # 3. la suite : la liaison, qui repart du bout ; sinon, le bout rond du crochet
        if suite_:
            suite = _copie(ch); suite.pied_geo = None; suite.pied = False
            suite.sk.segs, suite.sk.meta = segs[k0+3:], meta[k0+3:]
            suite.appui_debut = False; suite.ancres_sous = None
            suite.coupe_debut = True; suite.depart_delie = True   # (coupée, et au délié dès son départ)
            self.trait(suite, bouts, w)
        return st

    def rond(self, cx, cy, rx, ry, k=None):
        k = self.C.sq if k is None else k
        if not self.C.pression: return self.ring(cx, cy, rx, ry, self.C.w, k)
        t = self.C.t                                   # la plume à pression : la largeur suit la tangente de l'anneau

        def wf(a):
            r = math.radians(a); d = (-rx*math.sin(r), ry*math.cos(r))
            return largeur_plume(self.C, (d[0]+d[1]*t, d[1]), self.C.w, True)
        if not self.C.P.get('pression_douceur'):
            return self.stroke(self.sk().arc(cx, cy, rx, ry, 0, 360, k, wf=wf).close(), None)
        # PLUME LISSÉE : la panse à DEUX OVALES des dessinateurs — le bord extérieur et la contre-forme sont chacun un
        # ovale ; la contre-forme, plus étroite du côté du plein (à gauche : la plume pointue y descend), en est décalée.
        # L'épaisseur monte et descend d'elle-même, sans palier, et les deux bords sont lisses par construction (tracée
        # comme un trait, la largeur passait vite du délié au plein dans les bouts serrés d'un ovale étroit : la
        # contre-forme du 0 et du 9 ondulait). Les largeurs sont prises à l'horizontale dans l'espace droit : divisées
        # par le cosinus de la pente, elles donnent, une fois la lettre penchée, le plein et le délié perpendiculaires.
        cp = 1.0/math.hypot(1.0, t); hw = self.C.hw
        wq = {0: hw/cp, 90: hw, 180: self.C.w/cp, 270: hw}
        return self.stroke(self.sk().arc(cx, cy, rx, ry, 0, 360, k, wq=wq).close(), None)
        def anneau(cy_, ry_):                          # le même tracé qu'un trait : une largeur par nœud, lissée le long
            sk = self.sk()                             # du trait (ici en boucle). (Par quarts de 45°, la largeur prise au
            for a in range(0, 360, 15): sk.arc(cx, cy_, rx, ry_, a, a+15, k)   # milieu d'un long morceau donnait au 0 9 %
            sk.close()                                 # de plein en trop ; par morceaux de 15° à largeur propre, le bord
            class _Ch: pass                            # avançait par paliers : un o bosselé.)
            c_ = _Ch(); c_.sk = sk
            _largeurs(self.C, c_, self.C.w, reperes=False)   # (l'encre est posée sur les repères ci-dessous)
            return sk
        h2 = 0.5*self.C.hw; haut, bas = cy+ry+h2, cy-ry-h2   # l'ENCRE sur les repères : le plein, exact, arrive près du
        cy_, ry_ = cy, ry                              # sommet d'un ovale étroit et le soulevait (le 0, de 5 u en gras)
        for _ in range(2):
            ys = [p[1] for c in Stroke(anneau(cy_, ry_), None).contours for p in flat(c, 10)]
            et, eb = max(ys)-haut, bas-min(ys)
            ry_ -= 0.5*(et+eb); cy_ -= 0.5*(et-eb)
        return self.stroke(anneau(cy_, ry_), None)

    def point(self, cx, cy, d):
        c = oval_contour(self.f((cx, cy)), d/2, KC)
        self.curves.append(c); self.parts.append(('curve', [c], []))



# ----------------------------------------------------------------------------- les gestes communs
def crochet(g, ch, x):
    """LA SORTIE : un fût qui descend en x tourne vers la droite sur la ligne et remonte un peu, à 50°. Court : c'est
    la fin naturelle du geste, pas un trait de liaison. Le même pour toutes les lettres (g.crochets le garde)."""
    C = g.C; r = C.rc
    ch.pied = True                                     # (plume lissée : le pied s'allège par son bord intérieur)
    if C.pression and C.P.get('pied_trace'):           # (le pied TRACÉ par ses deux bords : Plume._trait_pied)
        ch.pied_geo = {'k0': len(ch.sk.segs), 'x': x, 'p0': ch.p, 'd0': ch.d}
    ch.droite(x, C.yb+r).vers(x+r, C.yb, 0).vers(x+1.8*r, C.yE, C.al-C.dlz)
    g.crochets.append(ch.sk.segs[-2:])
    return ch


def jambage(g, ch, x):
    """Le crochet d'un jambage (f g j y) : la sortie en miroir, plus grande, sous la ligne. Une courbe tendue : le fût
    commence à tourner tôt (sur 1,6 rayon de haut) et le crochet s'ouvre en douceur, sans brusque changement de courbure."""
    C = g.C; r = C.rd; yd = C.DSC-C.ov+C.hw/2
    fin_ = lambda c, y: c.droite(x, y+1.6*r).vers(x-1.05*r, y, 180).vers(x-1.8*r, y+0.5*r, 125)
    yd = poser(C, lambda y: fin_(_copie(ch), y), yd, C.DSC-C.ov, bas=True)
    return fin_(ch, yd)


def hampe(g, x, haut, depart=None):
    """Le haut d'un fût d'ascendante (b h k l) : seul, le Chemin part du haut et descend ; avec "boucles", il naît dans le
    fût (à 0,62 x, caché), monte à droite en délié, tourne en haut et redescend en plein sur le fût — la boucle des
    scripts relevés (Dancing Script, Rosaline, Telma : h k l b). Le Chemin rendu finit sur l'axe du fût, en descendant.
    Le haut de la boucle est une ronde : son BORD (un délié, à la plume pointue) se pose sur la hampe, avec le débord.
    depart = (y, angle) : où la montée quitte le fût — pour le h, là où naît l'arche et dans sa direction (partie plus
    haut, la montée recoupait l'arche : en gras, un petit trou entre le fût, l'arche et la boucle)."""
    C = g.C
    if not C.boucles or haut < C.ASC-C.w: return g.chemin(x, haut, -90)
    L = C.P.get('boucle', 0.34)*C.X                    # la largeur de la boucle
    y0, a0 = depart or (0.62*C.X, 66.0)

    def boucle_(ht):
        ch = g.chemin(x, y0, a0).vers(x+L, ht-0.85*L, 90.0).vers(x+0.42*L, ht, 180.0).vers(x, ht-0.80*L, -90.0)
        ch.coupe_debut = True; ch.ancres_sous = 1.2*C.X   # (son haut est posé par l'encre, ci-dessous : le lissage n'a
        return ch                                      #  pas à s'y effacer — dans ce virage serré, il y faisait un creux)
    wt = largeur_plume(C, (-1.0, 0.0), C.w, True) if C.pression else C.w
    ht = C.ASC+C.ov-wt/2
    if C.pression:                                     # le délié s'épaissit juste après le sommet : on pose l'ENCRE
        for _ in range(2): ht -= _encre_haut(C, boucle_(ht).droite(x, 0.3*C.X))-(C.ASC+C.ov)   # (l'essai continue
        #   dans le fût, comme le trait réel : le lissage y voit le même trait)
    return boucle_(ht)


def _copie(ch):
    """Une copie d'un Chemin (un essai qu'on prolonge sans toucher au trait réel)."""
    c = Chemin.__new__(Chemin); c.g = ch.g; c.sk = Sk(ch.sk.tf)
    c.sk.segs, c.sk.meta, c.sk.cur = list(ch.sk.segs), list(ch.sk.meta), ch.sk.cur
    c.p, c.d = ch.p, ch.d
    for a in ('coupe_debut', 'coupe_fin', 'sans_sens', 'appui_debut', 'ancres_sous', 'depart_delie', 'fin_delie', 'rampe', 'pieces', 'coin', 'pied'):
        if hasattr(ch, a): setattr(c, a, getattr(ch, a))
    return c


def poser(C, faire, y, cible, bas=False):
    """Pose l'ENCRE d'un trait sur un repère : faire(y) rend le trait ENTIER (tel qu'il sera tracé) avec son extrême
    du squelette en y ; on mesure l'encre (largeurs lissées comprises) et on corrige y, deux fois. Sans lissage de la
    pression, rien ne change."""
    if not (C.pression and C.P.get('pression_douceur')): return y
    for _ in range(2):
        try: y -= _encre_haut(C, faire(y), bas)-cible
        except ValueError: break
    return y


def _encre_haut(C, ch, bas=False):
    """Le haut (ou le bas) de l'encre d'un Chemin tracé à la plume à pression (sans le tracer dans la lettre)."""
    sk = Sk(ch.sk.tf); sk.segs = list(ch.sk.segs); sk.meta = list(ch.sk.meta); sk.cur = ch.sk.cur
    class _Ch: pass
    c_ = _Ch(); c_.sk = sk; c_.sans_sens = getattr(ch, 'sans_sens', False)
    c_.ancres_sous = getattr(ch, 'ancres_sous', None)
    for a in ('appui_debut', 'depart_delie', 'fin_delie', 'rampe', 'pieces', 'coin', 'pied'):   # (la même largeur que le vrai trait)
        if hasattr(ch, a): setattr(c_, a, getattr(ch, a))
    _largeurs(C, c_, C.w)
    bouts = ('' if getattr(ch, 'coupe_debut', False) else '0')+('' if getattr(ch, 'coupe_fin', False) else '1')
    ys = [p[1] for p in flat(capsule(Stroke(sk, C.w), bouts), 12)]   # (bouts ronds compris : ils dépassent aussi)
    return min(ys) if bas else max(ys)


def arche(g, xa, xb):
    """Une arche qui naît DANS le fût en xa (à la branche ybr, en biais) et redescend en xb : le Chemin qui descend."""
    C = g.C; d = xb-xa
    # (plume lissée : elle part à 84°, plus près du fût — à 72°, presque sur sa corde, elle montait droit puis tournait
    # d'un coup au sommet : un rayon de 6 u, où le délié se repliait en crochet)
    a_ = 84.0 if C.pression and C.P.get('pression_douceur') else 72.0
    ch = g.chemin(xa, C.ybr, a_).vers(xa+0.50*d, C.top, 0).vers(xb, C.top-0.48*d, -90)
    if C.pression: ch.coupe_debut = True               # plume à pression : le départ, caché dans le fût, sans bout rond
    return ch                                          # (née bas, l'arche le faisait dépasser du fût)


def cuvette(ch, xa, xb):
    """L'arche retournée (u, y) : le fût en xa (le Chemin qui y descend) tourne en bas et remonte rentrer dans le fût
    en xb."""
    C = ch.g.C; d = xb-xa
    a_ = 84.0 if C.pression and C.P.get('pression_douceur') else 72.0   # (comme l'arche : un bas sans coin)
    return ch.droite(xa, C.yb+0.48*d).vers(xa+0.50*d, C.yb, 0).vers(xb, C.X-C.ybr, a_)


def noeuds_panse_gauche(C, xs, d):
    """La panse de a d g q æ, à gauche du fût en xs : elle naît dans le fût (ybp), fait le tour et y rentre en bas."""
    cy = 0.5*(C.top+C.yb)
    return [(xs, C.ybp, 108), (xs-0.52*d, C.top, 180), (xs-d, cy, -90), (xs-0.48*d, C.yb, 0), (xs, C.X-C.ybp, 72)]


def trace(g, noeuds):
    """Le Chemin qui passe par des nœuds (x, y, direction), courbes de Chemin.vers."""
    ch = g.chemin(*noeuds[0])
    for n in noeuds[1:]: ch.vers(*n)
    return ch


def sur(n0, n1, t, envers=False):
    """(point, direction) à t sur la courbe que Chemin.vers trace du nœud n0 au nœud n1 (mêmes poignées) ; envers : la
    direction du parcours inverse. Pour poser un raccord EXACTEMENT sur un trait de la lettre."""
    p, q = (n0[0], n0[1]), (n1[0], n1[1]); d0, d1 = vd(n0[2]), vd(n1[2]); L = dist(p, q)
    th = math.acos(max(-1.0, min(1.0, dot(d0, d1)))); k = 2.0/(3.0*(1.0+math.cos(th/2)))
    P0, P1, P2, P3 = p, add(p, mul(d0, k*L)), sub(q, mul(d1, k*L)), q
    s = 1.0-t
    pt = add(add(mul(P0, s**3), mul(P1, 3*s*s*t)), add(mul(P2, 3*s*t*t), mul(P3, t**3)))
    dv = add(add(mul(sub(P1, P0), 3*s*s), mul(sub(P2, P1), 6*s*t)), mul(sub(P3, P2), 3*t*t))
    return pt, angle(dv)+(180.0 if envers else 0.0)


def _ecart(a, b):
    return abs((a-b+180.0) % 360.0-180.0)


def _affine(f, x, pas, n=40):
    """Le minimum de f près de x (à ±pas), par trichotomie : une recherche sur une grille donne un point qui SAUTE d'un
    pas à l'autre quand la graisse change — l'interpolation entre deux masters ne le suit pas (FIDÉLITÉ)."""
    a, b = x-pas, x+pas
    for _ in range(n):
        m1, m2 = a+(b-a)/3, b-(b-a)/3
        if f(m1) < f(m2): b = m2
        else: a = m1
    return 0.5*(a+b)


def _seuil(f, a, b, n=40):
    """Le point de [a, b] où f change de signe (f(a), f(b) de signes contraires), par dichotomie."""
    fa = f(a)
    for _ in range(n):
        m = 0.5*(a+b)
        if (f(m) > 0) == (fa > 0): a, fa = m, f(m)
        else: b = m
    return 0.5*(a+b)


def tangente(n0, n1, cible, envers=False):
    """(point, direction) sur la courbe de n0 à n1 (Chemin.vers), là où sa direction est la plus proche de `cible`."""
    e = lambda t: _ecart(sur(n0, n1, min(1.0, max(0.0, t)), envers)[1], cible)
    t = _affine(e, min((k/80.0 for k in range(1, 80)), key=e), 1/80.0)
    return sur(n0, n1, min(1.0, max(0.0, t)), envers)


def tangente_arc(cx, cy, rx, ry, k, a0, cible, sens):
    """(point, direction) sur l'arc d'ovale parcouru depuis l'angle a0 (sens -1 : horaire, +1 : antihoraire), là où sa
    direction est la plus proche de `cible`."""
    return sur_arc(cx, cy, rx, ry, k, a0, angle_tangente(cx, cy, rx, ry, k, a0, cible, sens))


def angle_tangente(cx, cy, rx, ry, k, a0, cible, sens):
    """L'angle de l'arc d'ovale parcouru depuis a0 (sens -1 : horaire, +1 : antihoraire) où sa direction est la plus
    proche de `cible` (comme tangente_arc, mais rend l'angle, pour y faire commencer l'arc)."""
    e = lambda a: _ecart(sur_arc(cx, cy, rx, ry, k, a0, a)[1], cible)
    return _affine(e, min((a0+sens*0.5*i for i in range(2, 179)), key=e), 0.5)


def sur_droite(A, B, y):
    """Le point d'un segment AB à la hauteur y."""
    return (A[0]+(B[0]-A[0])*(y-A[1])/(B[1]-A[1]), y)


# ----------------------------------------------------------------------------- les raccords (temps 2)
# Chaque minuscule existe en dix formes, posées par calt (LIAISONS) selon ses voisines :
#   ''    seule : la lettre validée, détachée ;           '.s'    début de mot : elle sort vers la suivante ;
#   '.eb' fin de mot, après une sortie basse qui part d'un fût (crochet, boucle d'un jambage, jambe du k x, z, q) ;
#   '.ec' ... après une sortie basse qui part du bas d'une ronde (c e œ æ s), dont le flanc est loin à droite ;
#   '.eh' ... après une sortie haute qui part du sommet d'une ronde (o b p) ;
#   '.ek' ... après une sortie haute qui part du bout d'un bras ou d'une barre (f r v w) ;
#   '.ebs' … '.eks' : milieu de mot (elle entre et elle sort).
# Le corps de la lettre ne change pas : une forme lui AJOUTE une entrée (un trait qui part de la frontière gauche et
# finit SUR la lettre) ou PROLONGE sa sortie jusqu'à la frontière droite. On ne rogne jamais une lettre validée pour la
# lier : c'est l'entrée de la suivante qui s'adapte. Deux lettres liées se rencontrent sur la frontière, où leurs deux
# traits sont droits et se recouvrent : la jonction ne se voit pas.
ENTREES = 'bchkfr'
HAUTES_E = 'hkf'                               # entrées qui viennent d'en haut (du creux, de la barre du f)
FORMES = {'': (None, False), '.s': (None, True)}
FORMES.update({'.e'+k+s_: (k, s_ == 's') for k in ENTREES for s_ in ('', 's')})
# Le r DEVANT UN S sort comme un bras (famille 'k', à plat sous le sommet) : sa sortie à lui descend, et le s, qui
# commence en haut, à sa pointe, demandait une descente puis une remontée (« le RS […] c'est pas fluide […] tu fais pas
# la petite descente, puis tu commences le S directement en haut »). Des formes de plus pour le r seul, posées par calt
# quand la lettre suivante est un s.
FORMES_R = {'.sk': (None, 'k')}
FORMES_R.update({'.e'+k+'sk': (k, 'k') for k in ENTREES})


def max_doux(a, b, k=4.0):
    """Le plus grand de a et b, sans coude : au-dessus des deux, d'au plus k quand ils sont égaux, de presque rien quand
    ils s'écartent. Pour une valeur qui dépend de la graisse : l'interpolation entre deux masters la suit (FIDÉLITÉ)."""
    return 0.5*(a+b)+math.sqrt(0.25*(a-b)**2+k*k)


def _f(g, x, y):
    """Un point donné depuis la frontière gauche, dans les coordonnées du corps de la lettre (décalé de g.dx)."""
    return (x-g.dx, y)


# --- les sorties : elles finissent toutes sur une jonction, posée sur la frontière droite, à une distance connue du
#     dernier flanc de la lettre (C.flanc), pour que le blanc qui suit soit toujours le même.
def sortie_basse(ch):
    """Le Chemin finit en E (hauteur yE, direction al) : tout droit sur Lj jusqu'à la jonction, et e au-delà. Rend
    l'abscisse de la jonction (corps)."""
    C = ch.g.C; J = add(ch.p, mul(C.uE, C.Lj))
    if C.dlz: ch.vers(*J, C.al)                        # (plume lissée : un arc jusqu'à la jonction, puis tout droit sur e)
    ch.droite(*add(J, mul(C.u, C.e)))
    return J[0]


def vers_sortie(ch, xE=None):
    """Du bas d'une lettre (le Chemin y file à plat vers la droite) : la dernière courbe du crochet jusqu'en E, puis la
    sortie basse. xE : où mettre E (pour tenir le blanc qui suit) ; au plus près, la courbe du crochet."""
    C = ch.g.C
    x = ch.p[0]+0.8*C.rc if xE is None else max(xE, ch.p[0]+0.8*C.rc)
    ch.vers(x, C.yE, C.al-C.dlz)
    return sortie_basse(ch)


def sortie_creux(ch, J, epaule=None):
    """La sortie haute : de là où le Chemin quitte la lettre (en haut), elle descend un peu jusqu'au creux, y file à
    plat jusqu'à la jonction J et e au-delà. J est reculé s'il faut, pour que la descente reste douce, et pour que la
    jonction soit hors de l'épaule de la ronde (epaule : son bord, à la hauteur du creux). Rend J (corps)."""
    C = ch.g.C
    dy = ch.p[1]-C.yc                                  # le bout du bras du r est à la hauteur du creux : rien à descendre
    J = max(J, ch.p[0]+(C.run(dy) if abs(dy) > 2.0 else 0.02*C.X)+C.Lh, (epaule or -1e9)+C.e+2.0)
    ch.vers(J-C.Lh, C.yc, 0).droite(J+C.e, C.yc)
    ch.coupe_fin = True                                # le bout est coupé : il finit dans l'entrée d'en face
    return J


def sortie_ronde(ch, xE=None, court=1.0):
    """La sortie d'une ronde par le bas (c e œ æ s) : du bas de la panse (le Chemin y file à plat vers la droite),
    l'arrondi se prolonge, large et bas, jusqu'en E (direction alc), puis tout droit sur Lj jusqu'à la jonction, et e
    au-delà. xE : où mettre E (pour tenir le blanc qui suit) ; au plus près, l'arrondi de rayon Rc. Rend l'abscisse de
    la jonction (corps)."""
    C = ch.g.C
    x = ch.p[0]+court*C.Rc*math.sin(math.radians(C.alc))   # court < 1 : un arrondi plus court (toujours d'un seul sens
    ch.vers(x if xE is None else max(xE, x), C.yEc, C.alc-C.dlz)  # au-dessus de 0,4 : la corde reste sous la direction d'arrivée)
    J = add(ch.p, mul(C.ucE, C.Lj))
    if C.dlz: ch.vers(*J, C.alc)                       # (plume lissée : un arc jusqu'à la jonction)
    ch.droite(*add(J, mul(C.uc, C.e)))
    return J[0]


def sortie_epaule(ch, J):
    """La sortie haute d'une ronde (o b p) : le Chemin part de l'ÉPAULE de la panse, tangent (C.ep sous l'horizontale),
    donc dehors ; il descend en arrondi jusqu'au fond de la liaison (yh), y file à plat jusqu'à la jonction J et e
    au-delà. J est reculé s'il faut, pour que la descente reste douce. Rend J (corps)."""
    C = ch.g.C
    J = max(J, ch.p[0]+C.run(ch.p[1]-C.yh)+C.Lh)
    ch.vers(J-C.Lh, C.yh, 0).droite(J+C.e, C.yh)
    ch.coupe_fin = True                                # le bout est coupé : il finit dans l'entrée d'en face
    if C.pression:                                     # plume à pression : à l'épaule, la panse REMONTE (un délié) et la
        ch.coupe_debut = True; ch.depart_delie = True  # sortie, qui descend, appuierait : elle NAÎT en délié et s'épaissit
        #                                                en s'éloignant (un bout rond y faisait une bosse, un bout coupé un cran)
    return J


def boucle(ch, x, large=0.9):
    """La sortie d'un jambage (g j y) : le jambage descend, fait demi-tour en bas vers la gauche, et remonte en UNE
    diagonale droite, dans l'axe de la liaison (C.al) : elle croise le fût sous la ligne et file jusqu'à la jonction,
    sans bosse ni vaguelette (« j'ai envie d'une ligne droite […] bien lisses »)."""
    C = ch.g.C; r = C.rd; yd = C.DSC-C.ov+C.hw/2
    def tour(c, y):                                    # le demi-tour et la diagonale de sortie, pour un bas en y
        xB_ = x-large*r; cxy_ = (xB_, y+r); phi_ = math.radians(C.al+90.0)
        Q_ = (cxy_[0]+r*math.cos(phi_), cxy_[1]+r*math.sin(phi_))
        E_ = (Q_[0]+(C.yE-Q_[1])/math.tan(math.radians(C.al)), C.yE)
        return c.droite(x, y+1.2*r).vers(xB_, y, 180).vers(xB_-r, y+r, 90).vers(Q_[0], Q_[1], C.al).droite(*E_)
    if C.pression and C.sens:                          # plume pointue : le délié s'épaissit juste avant le bas, on pose
        if C.P.get('pression_douceur'):                # l'ENCRE (sur le trait entier : le lissage y voit le même trait)
            yd = poser(C, lambda y: tour(_copie(ch), y), yd, C.DSC-C.ov, bas=True)
        else:
            xB_ = x-large*r
            for _ in range(2):
                essai = ch.g.chemin(x, yd+1.2*r+20.0, -90.0).droite(x, yd+1.2*r).vers(xB_, yd, 180).vers(xB_-r, yd+r, 90)
                yd -= _encre_haut(C, essai, bas=True)-(C.DSC-C.ov)
    # le demi-tour est un ARC DE CERCLE (rayon r, centre au-dessus du bas) : le bas, l'extrême gauche, puis le point où
    # sa tangente est l'axe de la liaison ; de là, la diagonale droite, tangente à l'arc (ni coude ni bosse)
    xB = x-large*r; cxy = (xB, yd+r)                   # large : l'écart du demi-tour au jambage
    phi = math.radians(C.al+90.0)
    Q = (cxy[0]+r*math.cos(phi), cxy[1]+r*math.sin(phi))
    E = (Q[0]+(C.yE-Q[1])/math.tan(math.radians(C.al)), C.yE)
    ch.droite(x, yd+1.2*r).vers(xB, yd, 180).vers(xB-r, yd+r, 90).vers(Q[0], Q[1], C.al).droite(*E)
    return sortie_basse(ch)


def pied_sortie(ch):
    """Une diagonale qui descend vers la droite (jambe du k, du x) tourne sur la ligne et finit par la sortie basse."""
    C = ch.g.C; d = ch.d
    Q = add(ch.p, mul(d, (C.yb+0.5*C.rc-ch.p[1])/d[1]))
    if C.pression and C.P.get('pression_douceur'):     # plume lissée : un arc RÉGULIER (ses deux tangentes de même
        V = add(Q, mul(d, (C.yb-Q[1])/d[1]))           # longueur jusqu'à leur croisement) — fini 0,55 rayon plus
        ch.droite(*Q).vers(V[0]+dist(Q, V), C.yb, 0)   # loin, il tournait presque tout d'un coup (un rayon de 2 u :
    else: ch.droite(*Q).vers(Q[0]+0.55*C.rc, C.yb, 0)  # le bord intérieur s'y repliait, au pied du k)
    return vers_sortie(ch)


# --- les entrées : elles partent d'une jonction, sur la frontière gauche, et finissent sur la lettre.
def depart(g, ent):
    """Le début de toute entrée : de la jonction, tout droit dans la direction de la sortie d'en face (cachée dedans).
    Rend le Chemin, au bout de cette partie droite."""
    C = g.C
    if ent == 'r': J, a, L = (0.0, C.yJr), -C.ar, C.Lr
    elif ent and ent in HAUTES_E: J, a, L = (0.0, C.haut[ent]), 0.0, C.Lh
    elif ent == 'c': J, a, L = (0.0, C.yJc), C.alc, C.Lj
    else: J, a, L = (0.0, C.yJ), C.al, C.Lj
    d = vd(a)
    if C.dlz and ent != 'r' and not (ent and ent in HAUTES_E):   # plume lissée, jonction basse : de la jonction, un ARC
        dS = vd(a+C.dlz/2)                                       # qui tourne encore de dlz (la liaison ne se raidit plus)
        ch = g.chemin(*_f(g, J[0]-C.e*d[0], J[1]-C.e*d[1]), a).droite(*_f(g, *J)).vers(*_f(g, J[0]+L*dS[0], J[1]+L*dS[1]), a+C.dlz)
    else:
        ch = g.chemin(*_f(g, J[0]-C.e*d[0], J[1]-C.e*d[1]), a).droite(*_f(g, J[0]+L*d[0], J[1]+L*d[1]))
    ch.coupe_debut = bool(ent and ent in HAUTES_E)     # jonction haute : le départ est coupé, dans la sortie d'en face
    return ch


def entrer(g, ent, cible):
    """L'entrée : depart(), puis une courbe jusqu'au point de la lettre où elle finit, dans la direction donnée ; sans
    direction, elle y arrive en pointe, un peu plus redressée que la corde (une courbe qui monte sans onduler) ou,
    après un creux, en remontant."""
    P, a = cible[:2]
    ch = depart(g, ent)
    for v in (cible[2] if len(cible) > 2 else ()):   # des points de passage (x, y, direction), avant d'arriver
        ch.vers(*v)
    if a == 'corde':                                   # une entrée droite : elle arrive dans la direction de sa corde
        a = angle(sub(P, ch.p))
    if a is None and ent == 'f' and abs(P[1]-g.C.tc) < 0.05*g.C.X:
        a = 0.0                                        # la barre du f file à plat sur ce qui est à sa hauteur (v w x)
    if a is None:
        cd = angle(sub(P, ch.p))
        a = min(80.0, max(50.0, cd+14.0)) if ent not in HAUTES_E else min(60.0, max(25.0, cd+12.0))
    ch.vers(P[0], P[1], a)
    if len(cible) > 3 and cible[3].get('coupe'): ch.coupe_fin = True   # (contre un bord : bout coupé, à fleur)
    g.trait(ch)


def place(C, ent, gauche):
    """Le décalage du corps qui met son premier flanc (gauche, au milieu de la hauteur d'x) au blanc voulu du dernier
    flanc de la lettre d'avant."""
    return C.flanc[ent]+C.blanc[ent]-gauche


def cote(C, g, x, y_max=None, fam='b'):
    """Le point où une entrée basse rejoint un fût en x DE CÔTÉ : à la hauteur où la courbe y arrive naturellement (corde
    à 57°), entre un peu au-dessus de la partie droite et y_max. fam : la famille de la sortie d'avant ('b' ou 'c')."""
    S = _f(g, *(C.S0c if fam == 'c' else C.S0))
    y = S[1]+(x-S[0])*math.tan(math.radians(57.0))
    haut = C.tc-0.30*C.X if y_max is None else y_max   # bornes ADOUCIES (FIDÉLITÉ : un min ou un max franc fait un coude)
    y = -max_doux(-max_doux(y, S[1]+0.08*C.X, 8.0), -haut, 8.0)
    if C.dlz:                                          # plume lissée : elle arrive PARALLÈLE au fût, CONTRE son bord
        # gauche (son propre bord sur celui du fût), bout coupé : les deux bords se fondent l'un dans l'autre. À 64°,
        # le délié butait sur le fût en angle ; arrivé sur l'axe après un dernier virage serré, ce virage dépassait du
        # bord : une bosse.
        off = (C.w-C.w*(1.0-C.pression))/2*math.hypot(1.0, C.t)
        return (x-off, y), 90.0, (), {'coupe': True}
    return (x, y), 64.0


def bord_au_creux(C, g):
    """Le bord droit de l'encre déjà dessinée d'une lettre (sa panse), dans la bande où passera le trait d'une sortie
    haute (le creux, ± ½ trait), dans l'espace du corps : la jonction se pose au-delà, hors de l'épaule de la ronde."""
    from pen import flat
    y0, y1 = C.yc-0.5*C.w-1.0, C.yc+0.5*C.w+1.0
    xs = []
    for q in [list(ln.corners) for ln in g.lines]+[flat(c, 24) for c in g.curves]:
        for a, b in zip(q, q[1:]+q[:1]):
            if y0 <= a[1] <= y1: xs.append(a[0]-(a[1]-C.pivot)*C.t)
            for y in (y0, y1):
                if (a[1]-y)*(b[1]-y) < 0:
                    xs.append(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1])-(y-C.pivot)*C.t)
    return max(xs)-g.dx if xs else None


def optique(C, K=1.0, plafond=0.55):
    """LE BLANC VU. De 0,1 à 0,9 x, ligne par ligne, redressée (la pente ôtée), l'encre de chaque lettre seule s'écarte
    de son flanc (une ronde s'arrondit, un côté s'ouvre : c e, x z) : ce creux, en moyenne (chaque ligne plafonnée à
    `plafond` × le blanc lié), s'ajoute au blanc entre deux lettres. La lettre s'approche d'autant (K : la part rendue).
    optL[lettre] : son côté gauche (toutes) ; optR[lettre] : son côté droit (o b p : leur sortie s'avance ; c e : le
    blanc de leur famille, `blanc['c']`, diminue). Jamais négatif : une barre (t f) ou un bras (r) ne repoussent pas."""
    from pen import flat
    cap = plafond*C.blanc['b']; ys = [C.X*k/80.0 for k in range(8, 73)]
    for nom, (gauche, droite) in C.bords.items():
        if nom == 's': continue                        # le s lié est placé depuis son flanc à mi-hauteur (son spine), sans optique
        g = C.glyphs[nom]
        polys = [list(ln.corners) for ln in g.lines]+[flat(c, 32) for c in g.curves]
        L, R = [], []
        for y in ys:
            xs = [a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]) for q in polys for a, b in zip(q, q[1:]+q[:1])
                  if (a[1] <= y < b[1]) or (b[1] <= y < a[1])]
            if xs:
                d_ = (y-C.pivot)*C.t; L.append(min(xs)-d_); R.append(max(xs)-d_)
        if not L: continue
        C.optL[nom] = max(0.0, K*sum(min(v-gauche, cap) for v in L)/len(L))
        if droite is not None: C.optR[nom] = max(0.0, K*sum(min(droite-v, cap) for v in R)/len(R))
    W = C.blanc['b']
    C.blanc['c'] = W-sum(C.optR.get(n, 0.0) for n in ('c', 'e'))/2.0
    # LA SORTIE HAUTE d'une ronde (o b p) : sa jonction se pose hors de l'épaule (bord_au_creux) et au bout d'une descente
    # douce depuis le sommet ; flanc['h'] est donc lu sur les lettres, pas posé d'avance : la plus courte distance de la
    # jonction au flanc, pour que la lettre suivante soit placée depuis le FLANC (blanc['h'], moins le creux de la ronde).
    d = []
    for n, Pe in C.departs.items():
        droite = C.bords[n][1]
        J = Pe[0]+C.run(Pe[1]-C.yh)+C.Lh
        d.append(droite-J)
    if d: C.flanc['h'] = min(d)
    C.blanc['h'] = W-sum(C.optR.get(n, 0.0) for n in C.departs)/max(1, len(C.departs))


# ----------------------------------------------------------------------------- les minuscules
def minuscules(C, sfx=''):
    """Toutes les minuscules dans une forme (FORMES) : sfx '' (la lettre seule, validée), '.s', '.eb', '.ebs', …"""
    ent, sor = FORMES[sfx] if sfx in FORMES else FORMES_R[sfx]
    w, X, ASC, DSC = C.w, C.X, C.ASC, C.DSC
    yb, top, tc, q = C.yb, C.top, C.tc, C.pn
    cy = 0.5*(top+yb); ry = 0.5*(top-yb)
    ya = ASC-w/2                                                         # haut d'une montante
    dd = C.P.get('dot', 1.25)*w                                          # le point : un disque un peu plus large que le trait
    t_s = X+0.6*(ASC-X)                                                  # hauteur du t et du haut du point (un repère)
    y_pt = t_s-dd/2                                                      # le point du i et du j
    x0 = w/2                                                             # l'axe du premier fût
    cosj = C.Lj*C.uE[0]
    # 'b' (bas, proche), 'c' (bas, loin), 'H' (haut, d'une ronde), 'K' (haut, d'un bras : r v w q), 'F' (la barre du f)
    grp = {'f': 'F', 'k': 'K'}.get(ent, 'H') if ent and ent in HAUTES_E else ent

    def G(nom, uni, ax, gauche, cibles=None, recul=None, droite=None, barre=None, haut=None, exact=False):
        """Le glyphe d'une forme : décalé pour tenir le blanc voulu après la lettre d'avant ; `cibles(g)` donne, pour
        chaque groupe d'entrée, le point de la lettre où l'entrée finit et sa direction d'arrivée (None : en pointe)."""
        g = C.glyph(nom+sfx, None if sfx else uni, 'lc', ax=ax)
        if not sfx: C.bords[nom] = (gauche, droite)                     # pour optique()
        g.dx = place(C, ent, gauche+C.optL.get(nom, 0.0)) if ent else 0.0
        if ent:
            # ... mais jamais plus près que la place qu'il faut à l'entrée pour monter ou descendre sans revenir en arrière
            S = (C.Lh, C.haut[ent]) if grp in 'HKF' else C.S0c if grp == 'c' else C.S0r if grp == 'r' else C.S0
            cible = cibles(g).get(grp) or cibles(g)['H']                 # 'F' : comme 'H', sauf devant un fût
            P, a_ = cible[:2]
            r_ = recul(grp) if recul else None
            # d'en haut : la place de remonter en pointe (un fût) ou d'épouser une ronde ; celle d'une courbe en S, plus
            # longue, pour filer à plat dans une barre (t f) ou le haut du z ; rien, si l'on file déjà à sa hauteur
            # après un r, assez de place pour que la liaison, qui descend, rejoigne le point visé d'un seul arc (sa corde
            # pas plus raide que 20° : plus raide, elle tournait trop serré, et en gras le bord ne suivait plus : FIDÉLITÉ) ; une recherche du « plus haut point possible » sautait d'un point à l'autre selon
            # la graisse (FIDÉLITÉ)
            if not r_ and grp == 'r':                  # (et au moins 0,9 trait : en gras, l'arc tournait plus serré
                dy = S[1]-P[1]; r_ = max(0.10*X, dy/math.tan(math.radians(20.0))); r_ = max_doux(r_, 0.9*w, 6.0) if C.pression else r_   # que le trait : une DENT)
            if not r_ and grp in 'HKF':
                dy = P[1]-S[1]
                r_ = (C.monte(dy) if a_ is None or abs(a_) > 1.0 else C.run(dy)) if abs(dy) > 1.0 else 0.04*X
            # (un max ADOUCI : la place voulue diminue avec la graisse, le plancher augmente ; un max franc fait un coude
            # entre deux masters, que l'interpolation ne suit pas — FIDÉLITÉ, « e.eb » à 450)
            g.dx = max_doux(g.dx, max(S[0]+(r_ if r_ else 0.06*X if grp == 'b' else 0.10*X)-P[0],
                                      S[0]+(0.02*X if grp in 'HKF' else 0.04*X)-gauche))
            # exact : la lettre est placée PAR son entrée (le e : la liaison est une droite qui file dans la languette ;
            # plus loin, elle devrait s'aplatir puis remonter, une vaguelette)
            if exact and grp in 'bc' and r_: g.dx = S[0]+r_-P[0]
            # une barre à la hauteur d'x (t f), qui s'avance à gauche : loin de la barre du t d'avant, qui finit sur la
            # jonction (« tf », « tt ») — un max ADOUCI, lui aussi (un max franc faisait un coude dans « t » lié entre 300
            # et 400 : FIDÉLITÉ)
            if barre is not None and grp in 'bc': g.dx = max_doux(g.dx, 0.06*X-barre)
            # après c e s, une lettre dont l'entrée monte jusqu'en haut à gauche (une barre, le haut d'une diagonale :
            # t f v w x z) ne prend pas le blanc réduit de la famille (optique) : sa montée, plus raide, barrerait
            # l'œil du e ou l'ouverture du c (« ef », « et », « ct »)
            if haut is not None and grp == 'c':
                g.dx = max_doux(g.dx, C.flanc['c']+C.blanc['b']-gauche-C.optL.get(nom, 0.0))
            g.bord_gauche = 0.0                                          # l'entrée part de la frontière gauche
            entrer(g, ent, cible)
        if ax is not None: g.ax = ax+g.dx
        return g

    def fin(g, jx):
        """La frontière droite est la jonction de sortie."""
        if not sor: return
        if ent: g.width = jx+g.dx
        else: g.bord_droit = jx+g.dx

    def apres_r(g, x, y_max=None):
        """Après un r, dans un fût en x : de S0r (la liaison descend, à ar), un arc ÉQUILIBRÉ jusqu'au FLANC du fût, où
        elle arrive presque à plat (10°), là où la corde descend de 15° — nettement sous le sommet (au haut du fût, à
        plat, le bras du r en faisait l'arche d'un n : « rn » se lisait « m » ; en arrivant raide, 64°, l'arc tournait
        serré au bout et son bord se repliait en gras : une dent)."""
        S = _f(g, *C.S0r)
        y = S[1]-(x-S[0])*math.tan(math.radians(15.0))
        y = -max_doux(-max_doux(y, 0.45*X, 8.0), -(tc-0.16*X if y_max is None else y_max), 8.0)
        return (x, y), 10.0

    def fut(x, y_top=tc, y_max=None):
        """Les entrées d'une lettre qui commence par un fût en x : de côté après une sortie basse proche ; en pointe au
        haut du fût après une sortie basse lointaine ou un creux (une montante : de côté, près de la hauteur d'x)."""
        if y_top > X+1:
            return lambda g: {'b': cote(C, g, x, y_max), 'c': ((x, tc-0.06*X), None), 'H': ((x, tc-0.03*X), None),
                              'K': ((x, C.yc), 0.0), 'F': ((x, tc), 0.0), 'r': apres_r(g, x)}
        # après c e s, de côté et en bas comme après un fût : une liaison qui monterait au haut du fût longerait le e et
        # déformerait sa languette (« fait que le E se voit en bas du R »)
        # après un bras (r v w q), À PLAT dans le fût, à la hauteur du creux, comme la barre du f : remonter en pointe au
        # haut du fût, après le bras du r qui vient de descendre, dessinait « une sorte de cœur » (« que le R descende en
        # une seule fois […] avec une ligne smooth reliée à un autre point de la lettre suivante »)
        return lambda g: {'b': cote(C, g, x, y_max), 'c': cote(C, g, x, y_max, 'c'), 'H': ((x, tc), None),
                          'K': ((x, C.yc), 0.0), 'F': ((x, tc), 0.0), 'r': apres_r(g, x)}

    def epaule(g): return bord_au_creux(C, g)

    def ronde(P, cx, rx, k=None):
        """Les entrées d'une ronde (extrême gauche P, ovale de centre cx) : jamais de raccord droit dans son flanc. Après
        une sortie basse proche, la liaison monte et s'enroule dans la ronde par son extrême gauche, à la tangente
        verticale ; venue de loin (après c e s) ou d'en haut (après un creux), elle remonte épouser le haut de la ronde,
        tangente, à gauche du sommet."""
        k = C.sq if k is None else k
        H = tangente_arc(cx, cy, rx, ry, k, 180.0, C.ep, -1)

        def de_loin(g):
            # le point le plus HAUT de la ronde où la liaison arrive d'un seul arc (sa direction d'arrivée au moins 6° au-
            # dessus de sa corde) : plus haut, elle devait monter raide puis se recourber, un S
            S = _f(g, *C.S0c)
            ok = lambda a1: (lambda Pd: Pd[1]-angle(sub(Pd[0], S))-6.0)(sur_arc(cx, cy, rx, ry, k, 180.0, a1))
            grille = [180.0-2.5*i for i in range(1, 23)][::-1]
            for i, a1 in enumerate(grille):
                if ok(a1) >= 0:
                    if i: a1 = _seuil(ok, grille[i-1], a1)      # le point exact où l'arc d'une seule courbe devient possible
                    return sur_arc(cx, cy, rx, ry, k, 180.0, a1)
            return P, 90.0
        K_ = tangente_arc(cx, cy, rx, ry, k, 180.0, 28.0, -1)   # après un bras : près du sommet, sans creux à remonter
        R_ = sur_arc(cx, cy, rx, ry, k, 180.0, 155.0)  # après un r : un point FIXE du flanc gauche, où la ronde monte raide
        #                                                (plus haut, l'arc tournait trop serré : une dent en gras)
        return lambda g: {'b': (P, 90.0), 'c': de_loin(g), 'H': H, 'K': K_, 'r': R_}

    def ronde_noeuds(nds_):
        """Les mêmes entrées, pour une panse tracée par nœuds (a d g q æ : nds_[1] son sommet, nds_[2] son extrême gauche)."""
        H = tangente(nds_[1], nds_[2], C.ep, envers=True)

        def de_loin(g):
            # comme pour une ronde : le point le plus haut de la panse où la liaison arrive d'un seul arc
            S = _f(g, *C.S0c)
            ok = lambda t: (lambda Pd: (Pd[1] % 360.0 if Pd[1] % 360.0 <= 180.0 else -1e3)-angle(sub(Pd[0], S))-6.0)(
                sur(nds_[1], nds_[2], t, envers=True))
            grille = [0.20+0.025*i for i in range(33)]
            for i, t in enumerate(grille):
                if ok(t) >= 0:
                    if i: t = _seuil(ok, grille[i-1], t)
                    Pt, dt = sur(nds_[1], nds_[2], t, envers=True)
                    return Pt, dt % 360.0
            return (nds_[2][0], nds_[2][1]), 90.0
        K_ = tangente(nds_[1], nds_[2], 28.0, envers=True)
        R_ = sur(nds_[1], nds_[2], 0.70, envers=True)
        R_ = (R_[0], R_[1] % 360.0)
        # plume à pression : après la barre du f, l'entrée file à plat jusqu'au SOMMET de la panse (vers l'épaule, elle
        # devait se retourner et faisait une petite boucle, visible dans un délié)
        F_ = {'F': ((nds_[1][0], nds_[1][1]), 0.0)} if C.pression else {}
        return lambda g: {'b': ((nds_[2][0], nds_[2][1]), 90.0), 'c': de_loin(g), 'H': H, 'K': K_, 'r': R_, **F_}

    # --- i ı j l : un fût et sa sortie (j : son jambage, ou la boucle qui sort).
    for nom, uni in (('dotlessi', 0x131), ('i', 0x69)):
        g = G(nom, uni, x0, x0-w/2, fut(x0))
        ch = crochet(g, g.chemin(x0, tc, -90), x0)
        jx = sortie_basse(ch) if sor else None
        g.trait(ch); fin(g, jx)
        if nom == 'i': g.point(x0, y_pt, dd)
    xj = x0+1.2*C.rd
    g = G('j', 0x6A, xj, xj-w/2, fut(xj)); ch = g.chemin(xj, tc, -90)
    if sor: jx = boucle(ch, xj)
    else: jambage(g, ch, xj); jx = None
    g.trait(ch); fin(g, jx); g.point(xj, y_pt, dd)
    g = G('l', 0x6C, x0, x0-w/2, fut(x0, ya))
    ch = crochet(g, hampe(g, x0, ya), x0)
    jx = sortie_basse(ch) if sor else None
    g.trait(ch); fin(g, jx)

    # --- n m h : un fût jusqu'au pied, des arches nées dans le fût, la sortie.
    qm = 0.80*q
    for nom, uni, haut, pas_ in (('n', 0x6E, tc, [q]), ('m', 0x6D, tc, [qm, qm]), ('h', 0x68, ya, [q])):
        g = G(nom, uni, x0+0.5*sum(pas_), x0-w/2, fut(x0, haut))
        # (plume lissée : la boucle du h monte d'abord DANS le fût, à 90° — partie au même angle que l'arche, elle s'en
        # écartait si lentement qu'un petit trou se fermait entre elles et le fût, en maigre)
        a_h = 90.0 if C.pression and C.P.get('pression_douceur') else 72.0
        g.trait(hampe(g, x0, haut, (C.ybr, a_h) if nom == 'h' else None).droite(x0, w/2))
        x = x0; jx = None
        for i_, d in enumerate(pas_):
            ch = arche(g, x, x+d); x += d
            if i_ < len(pas_)-1: ch.droite(x, w/2)
            else:
                crochet(g, ch, x)
                if sor: jx = sortie_basse(ch)
            g.trait(ch)
        fin(g, jx)

    # --- r : le fût, et le bras : le début d'une arche, qui s'arrête en retombant un peu. Il sort au bout du bras, entier
    #     (rien n'est rogné) : la sortie CONTINUE la descente du bras, tout droit, jusqu'à sa jonction (famille 'r') ;
    #     devant un s, il sort à plat au creux, comme un bras (famille 'k', formes r.sk).
    g = G('r', 0x72, x0+0.3*q, x0-w/2, fut(x0))
    g.trait(g.chemin(x0, tc, -90).droite(x0, w/2))
    # (le bout du bras est un peu AU-DESSUS du creux : la sortie y descend d'un seul geste ; à sa hauteur, elle devait
    # passer dessous et remonter, une vaguelette à la sortie du r)
    a_r = 84.0 if C.pression and C.P.get('pression_douceur') else 72.0   # (comme l'arche : un sommet sans coin)
    ch = g.chemin(x0, C.ybr, a_r).vers(x0+0.50*q, top, 0).vers(x0+0.78*q, C.ybr_r, -C.ar)
    jx = None
    if sor == 'k':                                     # devant un s : comme un bras, à plat au creux, sous le sommet
        jx = sortie_creux(ch, x0+w/2-C.flanc['k'])
    elif sor:                                          # la sortie : le bras continue sa descente, tout droit, jusqu'à la jonction
        J = add(ch.p, mul(C.ur, C.Lr)); ch.droite(*add(J, mul(C.ur, C.e))); jx = J[0]
    g.trait(ch); fin(g, jx)

    # --- u y : l'arche retournée, le second fût et sa sortie (u) ou son jambage (y).
    for nom, uni in (('u', 0x75), ('y', 0x79)):
        g = G(nom, uni, x0+0.5*q, x0-w/2, fut(x0))
        g.trait(cuvette(g.chemin(x0, tc, -90), x0, x0+q))
        ch = g.chemin(x0+q, tc, -90); jx = None
        if nom == 'u':
            crochet(g, ch, x0+q)
            if sor: jx = sortie_basse(ch)
        elif sor: jx = boucle(ch, x0+q, 0.72)           # plus étroite : son croisement passe sous le raccord du creux
        else: jambage(g, ch, x0+q)
        g.trait(ch); fin(g, jx)

    # --- a d g q : la panse née dans le fût de droite ; le fût finit par la sortie (a d), un jambage (g), un bout rond (q).
    #     Le q se lie PAR LE HAUT (« le Q, je le joindrai par en haut ») : du haut du fût, un départ file à droite et
    #     descend au creux, comme la sortie du r (famille 'k') ; son jambage reste droit.
    xs = x0+q
    nds = noeuds_panse_gauche(C, xs, q)
    for nom, uni, haut, bas in (('a', 0x61, tc, 'sortie'), ('d', 0x64, ya, 'sortie'), ('g', 0x67, tc, 'jambage'),
                                ('q', 0x71, tc, 'rond')):
        g = G(nom, uni, xs-0.45*q, nds[2][0]-w/2, ronde_noeuds(nds))
        g.trait(trace(g, nds))
        ch = g.chemin(xs, haut, -90); jx = None
        if bas == 'sortie':
            crochet(g, ch, xs)
            if sor: jx = sortie_basse(ch)
        elif bas == 'jambage':
            if sor: jx = boucle(ch, xs)
            else: jambage(g, ch, xs)
        else:
            ch.droite(xs, DSC+w/2)
            if sor:
                ch2 = g.chemin(xs, tc, 0.0)                 # à plat du haut du fût, puis le creux (comme v w)
                jx = sortie_creux(ch2, xs+w/2-C.flanc['k']); g.trait(ch2)
        g.trait(ch); fin(g, jx)

    # --- b p : le fût ; la panse naît dans le fût comme une arche. b : le fût tourne en bas et remonte la panse. Ils
    #     sortent du haut de la panse, comme le o.
    g = G('b', 0x62, x0+0.5*q, x0-w/2, fut(x0, ya), droite=x0+q+w/2)
    Pe, de = tangente((x0+q, cy, 90), (x0+0.48*q, top, 180), -C.ep, envers=True)   # l'épaule de la panse
    if not sfx: C.departs['b'] = Pe                                    # d'où partira sa sortie haute (optique())
    g.trait(hampe(g, x0, ya).droite(x0, yb+0.48*q).vers(x0+0.52*q, yb, 0).vers(x0+q, cy, 90).vers(x0+0.48*q, top, 180)
            .vers(x0, C.ybp, -108))
    jx = None
    if sor:
        ch = g.chemin(Pe[0], Pe[1], de); jx = sortie_epaule(ch, x0+q+w/2-C.flanc['h']); g.trait(ch)
    fin(g, jx)
    g = G('p', 0x70, x0+0.5*q, x0-w/2, fut(x0), droite=x0+q+w/2)
    Pe, de = tangente((x0+0.52*q, top, 0), (x0+q, cy, -90), -C.ep)
    if not sfx: C.departs['p'] = Pe
    g.trait(g.chemin(x0, tc, -90).droite(x0, DSC+w/2))
    g.trait(trace(g, [(x0, C.ybp, 72), (x0+0.52*q, top, 0), (x0+q, cy, -90), (x0+0.48*q, yb, 180), (x0, X-C.ybp, 108)]))
    jx = None
    if sor:
        ch = g.chemin(Pe[0], Pe[1], de); jx = sortie_epaule(ch, x0+q+w/2-C.flanc['h']); g.trait(ch)
    fin(g, jx)

    # --- o c e œ æ : l'anneau, et ce qui en dérive.
    rxo, rxc = C.rxo, C.rxc
    cxo = rxo+w/2
    g = G('o', 0x6F, cxo, cxo-rxo-w/2, ronde((cxo-rxo, cy), cxo, rxo), droite=cxo+rxo+w/2)
    Pe, de = tangente_arc(cxo, cy, rxo, ry, C.sq, 90.0, -C.ep, -1)
    if not sfx: C.departs['o'] = Pe
    g.rond(cxo, cy, rxo, ry)
    jx = None
    if sor:
        ch = g.chemin(Pe[0], Pe[1], de); jx = sortie_epaule(ch, cxo+rxo+w/2-C.flanc['h']); g.trait(ch)
    fin(g, jx)
    cxc = rxc+w/2
    g = G('c', 0x63, cxc, cxc-rxc-w/2, ronde((cxc-rxc, cy), cxc, rxc), droite=cxc+rxc+w/2)
    if sor:
        # (une sortie plus COURTE : le côté droit du c est ouvert, la lettre suivante peut venir plus près ; partie avant
        # le bas de l'arrondi, elle relevait le bas du c au-dessus de son repère)
        ch = arc_trait(g, cxc, cy, rxc, ry, 46, 270); jx = sortie_ronde(ch, court=0.6); g.trait(ch); fin(g, jx)
    else: g.trait(arc_trait(g, cxc, cy, rxc, ry, 46, 314))

    rxe = rxc

    # LE E EST UNE BOUCLE D'ÉCRITURE : la languette part du croisement, bas (yk), presque à plat (a_lie), file loin à
    # droite, monte, fait la boucle et redescend à gauche en recoupant son départ, puis le bas. Lié d'en bas, la liaison
    # arrive au croisement dans la direction de la languette : c'est UNE ligne, qui traverse le côté gauche du e (« partir
    # plus en horizontal, faire la boucle et revenir en bas » ; « il faut vraiment s'imaginer une ligne continue »)
    a_lie = C.alc                                      # la languette à 30°, la direction des liaisons d'une ronde (après
    # un fût, la liaison, à 35°, s'y couche de 5° sur toute sa longueur ; plus raide, en gras la languette montait moins
    # vite que sa corde et tournait d'abord vers le bas)
    yk = 0.26*X+0.60*w
    if a_lie > 25.0:
        # la languette monte d'un seul sens (6° de marge sur sa corde) et le côté droit de la boucle reste SOUS le haut de
        # la panse (0,4 rayon) : une panse large ("ronde" 0,68, Glycine) le faisait passer, en gras, au-dessus de x — le e
        # s'étroitise alors (les scripts relevés ont un e plus étroit que leur o)
        rxe = min(rxe, (top-yk)/(0.40+2*math.tan(math.radians(a_lie+6.0))))

    def oeil(g, xl, y0, a0=20.0):
        """L'œil du e, d'un seul geste : de la gauche, la barre monte vers la droite (a0) et tourne dans la panse, qui
        passe par son départ, fait le bas et finit comme le c — ou sort. Rend la jonction de sortie (ou None)."""
        # le côté droit de la boucle, assez haut pour que la languette monte d'un seul sens, avec 6° de marge sur sa
        # corde (en gras, la boucle s'élargit et la languette, partie à 30°, n'y montait presque plus)
        def oeil_(t):
            yr_ = 0.5*(y0+t)+0.03*X
            if a0 > 25.0: yr_ = max_doux(yr_, y0+2*rxe*math.tan(math.radians(a0+6.0)), 6.0)   # (le e ; pas l'œ, à 20°)
            return g.chemin(xl, y0, a0).vers(xl+2*rxe, yr_, 90).vers(xl+rxe, t, 180).vers(xl, y0, -90).vers(xl+rxe, yb, 0)
        te = poser(C, oeil_, top, X+C.ov)              # (un virage serré en gras : son encre sur le repère)
        ch = oeil_(te)
        if sor:
            jx = sortie_ronde(ch); g.trait(ch)
            return jx
        P1, a1 = sur_arc(xl+rxe, cy, rxe, ry, C.sq, 180, 314)
        g.trait(ch.vers(P1[0], P1[1], a1))
        return None

    def cibles_e(xl, y0):
        n2, n3 = (xl+rxe, top, 180), (xl, y0, -90)
        # d'en bas (après un fût, après c e s), la liaison FILE DANS LA LANGUETTE, dans sa direction : elle la prolonge vers
        # la gauche, comme quand on écrit un e attaché (« ça se touche mais ça se joint pas » : une entrée qui arrivait
        # de biais dans le flanc touchait le e sans s'y fondre)
        # elle arrive en ARC (de la direction de la sortie d'avant à celle de la languette, plus couchée), et le e est placé
        # pour que la corde de cet arc tombe sur le croisement : une courbe d'un seul sens, sans vaguelette
        # après un r, la liaison, qui descend, épouse le côté gauche du e en descendant (une seule courbe)
        return lambda g: {'b': ((xl, y0), a_lie), 'c': ((xl, y0), a_lie), 'H': tangente(n2, n3, C.ep, envers=True),
                          'r': tangente(n2, n3, -98.0 if C.pression else -108.0)}   # (plume à pression : -108°, son
        #   dernier virage, sur un e plus étroit, faisait un crochet qui se repliait — une DENT, cachée dans le dos du e)
    ye = 0.42*X+0.30*w                                                   # la barre de l'œ part assez haut pour garder l'œil ouvert en gras
    pente_e = lambda k: (yk-(C.S0c if k == 'c' else C.S0)[1])/math.tan(math.radians(0.5*((C.alc if k == 'c' else C.al)+C.dlz+a_lie)))
    g = G('e', 0x65, x0+rxe, x0-w/2, cibles_e(x0, yk), droite=x0+2*rxe+w/2,
          recul=lambda k: pente_e(k) if k in ('b', 'c') else None, exact=True)
    fin(g, oeil(g, x0, yk, a_lie))
    g = G('oe', 0x153, cxo, cxo-rxo-w/2, ronde((cxo-rxo, cy), cxo, rxo))
    g.rond(cxo, cy, rxo, ry)
    fin(g, oeil(g, cxo+rxo, ye))
    # æ : la panse du a s'attache au flanc gauche du e (pas de fût : le flanc du e en tient lieu).
    g = G('ae', 0xE6, xs, nds[2][0]-w/2, ronde_noeuds(nds))
    g.trait(trace(g, nds))
    fin(g, oeil(g, xs, cy))

    # --- s : UN SEUL s dans la police, le s CURSIF OUVERT, seul ou lié, sur le modèle des écritures scolaires (étudié
    #     sur Belle Allure, de Jean Boyault : on en tire des principes et des proportions, aucun contour) : la liaison
    #     monte en courbe jusqu'à une pointe ; de la pointe, le trait descend vers la droite, se gonfle en ventre (le plus
    #     large vers 0,4 x), tourne en bas sous la pointe et remonte à gauche en crochet ouvert, vers 0,2 x. Il sort par le
    #     bas, en prolongeant l'arrondi de son ventre. D'en haut, la liaison arrive à la pointe ; seul, il a sa montée.
    xp, yp = x0+0.34*X, X+C.ov-w/2                      # la pointe, sur le repère des rondes (un plein y arrive)
    # de la pointe, le trait descend vers la droite, se gonfle (le plus large à 0,40 x), tourne en bas sous la pointe
    # et remonte à gauche en crochet COURT (0,13 x), loin de la montée et de la liaison d'en haut : plus haut, il les
    # touchait dès la graisse 400 et fermait le s
    # (plume lissée : la descente part à -25° — à -45°, presque sur sa corde, la courbe restait droite puis tournait d'un
    # coup avant le ventre ; le bord intérieur, épaissi, y cassait — elle tourne maintenant régulièrement)
    a_s = -25.0 if C.pression and C.P.get('pression_douceur') else -45.0
    corps_ = lambda y_: [(xp, y_, a_s), (xp+0.50*X, 0.40*X, -90), (xp+0.14*X, yb, 180), (xp-0.02*X, yb+0.13*X, 110)]
    if C.pression and C.P.get('pression_douceur'):  # sans départ appuyé (une boule à la pointe : du bruit), la pointe
        essai = Plume(C, '.essai', None, 'lc', ('S', 'S'), None, None)   # pose son ENCRE sur le repère des rondes
        yp = X+C.ov-0.5*w*(1.0-C.pression)             # (un départ en délié : la première estimation)
        def essai_(y_):                                # (la pointe NAÎT en délié et s'ouvre : un départ à son plein
            c_ = trace(essai, corps_(y_)); c_.depart_delie = c_.coin = True   # direct y posait un bout gras rond, une
            return c_                                  # boule sur la pointe)
        for _ in range(2): yp -= _encre_haut(C, essai_(yp))-(X+C.ov)
    corps = corps_(yp)
    gs = xp-0.10*X-w/2                                 # son flanc gauche : le crochet
    # d'en haut (après o b p, v w q, le r devant un s, la barre du f) : DROIT À LA POINTE, sans descendre d'abord ; le s
    # commence en haut et redescend (« tu fais pas la petite descente, puis tu commences le S directement en haut, et
    # juste tu reviens en bas »). (Au huitième tour, la liaison descendait jusqu'au milieu du s puis remontait à la
    # pointe : « le RS […] c'est pas fluide ».)
    haut_ = {'H': ((xp, yp), None), 'K': ((xp, yp), None), 'F': ((xp, yp), 40.0), 'r': ((xp, yp), None)}
    cib = {'b': ((xp, yp), None), 'c': ((xp, yp), None), **haut_}
    g = G('s', 0x73, xp, gs, lambda g: cib,
          recul=lambda k: 0.30*X if k == 'b' else None)
    if not ent:                                        # seul ou en début de mot : SA montée, une courbe couchée au départ,
        S = (xp-0.52*X, yb+0.03*X)                     # raide à la pointe (comme une liaison basse)
        g.trait(g.chemin(S[0], S[1], 15.0).vers(xp, yp, 72.0))
    ch_s = trace(g, corps); ch_s.appui_debut = not C.P.get('pression_douceur')   # (sans lissage : la plume appuie à la pointe, son bout
    if C.pression and C.P.get('pression_douceur'): ch_s.depart_delie = ch_s.coin = True
    g.trait(ch_s)                                      # rond, un plein, touche le repère quel que soit le trait qui y arrive)
    if sor:
        ch = g.chemin(xp+0.14*X, yb, 0)
        jx = sortie_ronde(ch, xp+0.50*X+w/2-C.flanc['c']-C.Lj*C.ucE[0]); g.trait(ch); fin(g, jx)

    # --- t : un fût (sans attaque) qui monte au repère du t, et sa sortie ; la barre à la hauteur d'x, plus longue à droite.
    #     Venue d'en haut, l'entrée file dans la barre ; de loin (après c e s), elle monte en pointe au bout de la barre ;
    #     après un fût, elle rejoint le fût de côté.
    xt = x0+0.14*X
    # (après un r, la barre loin de la liaison qui passe dessous — sinon elle s'y refermait en gras — : la place de
    # l'entrée la compte, d'un seul terme ; un max de plus faisait un coude entre deux graisses, FIDÉLITÉ)
    ct_ = ((xt, tc-0.10*X), None) if C.pression else ((xt-0.12*X, tc), None)   # pression : après c e, dans le fût, sous la barre
    # la barre, une horizontale : à pression, son délié pose son bord sur x (ligne()) ; l'entrée d'en haut la rejoint à
    # CETTE hauteur (posée à tc, elle arrivait un demi-délié trop bas et s'arrêtait au bord : décollée, puis soudée en gras)
    ybt = X-_wd(C, (0.0, tc), (1.0, tc))/2 if C.pression and abs(tc-(X-w/2)) < 0.5 else tc
    g = G('t', 0x74, xt, xt-w/2, lambda g: {'b': cote(C, g, xt, tc-0.18*X), 'c': ct_,
                                             'H': ((xt-0.14*X, ybt), 0.0), 'r': apres_r(g, xt, tc-0.32*X)},
          barre=xt-0.14*X-w/2, haut=xt-0.14*X-w/2, recul=lambda k: 0.26*X+w/2 if k == 'r' else None)
    ch = crochet(g, g.chemin(xt, t_s-w/2, -90), xt)
    jx = sortie_basse(ch) if sor else None
    g.trait(ch); barre_t(g, (xt-0.14*X, ybt), (xt+0.24*X, ybt)); fin(g, jx)

    # --- f : l'italique à jambage — le haut tourne à droite, le bas à gauche (courbes tendues) ; la barre, qui sort en
    #     haut : entière, puis le creux.
    rf = C.rd; xf = x0+1.8*rf; yfa = ASC+C.ov-C.hw/2; yfd = DSC-C.ov+C.hw/2
    cf_ = ((xf, tc-0.10*X), None) if C.pression else ((xf-0.14*X, tc), None)
    # comme le t : la barre seule (ligne) pose le bord de son délié sur x ; l'entrée d'en haut la rejoint à cette hauteur
    # (à tc, elle restait décollée en maigre et se soudait en gras : MORCEAUX). La barre qui sort reste à tc (la jonction).
    ybf = X-_wd(C, (0.0, tc), (1.0, tc))/2 if C.pression and not sor and abs(tc-(X-w/2)) < 0.5 else tc
    g = G('f', 0x66, xf, xf-w/2, lambda g: {'b': cote(C, g, xf, tc-0.18*X), 'c': cf_,
                                             'H': ((xf-0.16*X, ybf), 0.0), 'r': apres_r(g, xf, tc-0.32*X)},
          barre=xf-0.16*X-w/2, haut=xf-0.16*X-w/2, recul=lambda k: 0.28*X+w/2 if k == 'r' else None)
    trait_f = lambda a_, d_: (g.chemin(xf+1.8*rf, a_-0.5*rf, 125).vers(xf+1.05*rf, a_, 180).vers(xf, a_-1.6*rf, -90)
                              .droite(xf, d_+1.6*rf).vers(xf-1.05*rf, d_, 180).vers(xf-1.8*rf, d_+0.5*rf, 125))
    yfa = poser(C, lambda y: trait_f(y, yfd), yfa, ASC+C.ov)          # (le crochet du haut, le jambage : leur encre
    yfd = poser(C, lambda y: trait_f(yfa, y), yfd, DSC-C.ov, bas=True)  #  sur les repères)
    g.trait(trait_f(yfa, yfd))
    if sor:
        # la barre file à sa hauteur jusqu'à la jonction (famille 'f', sans creux) : devant un fût, droit sur son haut
        jx = max(xf+0.26*X, xf+w/2-C.flanc['f'])
        ch = g.chemin(xf-0.16*X, tc, 0).droite(jx+C.e, tc); ch.coupe_fin = True
        g.trait(ch); fin(g, jx)
    else: barre_t(g, (xf-0.16*X, ybf), (xf+0.26*X, ybf))

    # --- k : le fût, le bras et la jambe (des diagonales : bouts ronds) ; la jambe part du bras, et sort au pied.
    g = G('k', 0x6B, x0+0.3*q, x0-w/2, fut(x0, ya))
    g.trait(hampe(g, x0, ya).droite(x0, w/2))
    A0, A1 = (x0, 0.30*X), (x0+0.80*q, tc)
    if C.pression and C.sens:                          # (plume pointue : le bras MONTE, un délié posé sous x par son bout)
        for _ in range(2): A1 = (A1[0], X-_wds(C, A0, A1)/2)
    ligne_sens(g, A0, A1)
    K = add(A0, mul(sub(A1, A0), 0.40)); Fk = (x0+0.86*q, w/2)
    if sor:
        ch = g.chemin(K[0], K[1], angle(sub(Fk, K))); jx = pied_sortie(ch); g.trait(ch); fin(g, jx)
    else: ligne_sens(g, K, Fk)

    # --- v w x : des diagonales ; l'entrée rejoint le premier bras de côté (après un fût), ou monte en pointe à son
    #     sommet ; le dernier bras de v w tourne à plat en haut et sort par le creux.
    V = 0.92*q
    A, B_, T_ = (x0, tc), (x0+0.5*V, yb), (x0+V, tc)
    if C.pression:                                     # les pointes du v : chaque bras touche ses repères de son bout rond
        wl_, wr_ = _wd(C, A, B_), _wd(C, B_, T_)
        A, B_, T_ = (x0, X-wl_/2), (x0+0.5*V, -C.ov+max(wl_, wr_)/2), (x0+V, X-wr_/2)
        if C.sens:                                     # plume pointue : le bras droit REMONTE en délié, seul le bras
            for _ in range(3):                         # gauche touche encore le bas ; le haut du bras, dont la direction a
                B_ = (B_[0], -C.ov+_wd(C, A, B_)/2); A = (A[0], X-_wd(C, A, B_)/2)   # changé, est reposé avec lui
            if not sor: T_ = (T_[0], X-_wds(C, B_, T_)/2)   # (le délié touche x de son bout)
            if _pointe_v(C): B_ = (B_[0], -C.ov+C.hw/2)    # (le plein s'allège jusqu'à la pointe : posée au délié)

    def bras(A_, B__):
        def c_(g):
            # d'en bas : le point du bras où la corde de la liaison (57°, comme cote) le rencontre — pris à la verticale
            # du haut du bras puis glissé sur le bras, il fuyait à droite et la liaison tournait d'abord vers le bas
            def sur_le_bras(S, a):
                u_, v_ = vd(a), sub(B__, A_)
                return S[1]+cross(sub(A_, S), v_)/cross(u_, v_)*u_[1]
            S = _f(g, *C.S0)
            y = -max_doux(-max_doux(sur_le_bras(S, 57.0), S[1]+0.08*C.X, 8.0), -(C.tc-0.30*C.X), 8.0)
            Sr = _f(g, *C.S0r)                       # après un r : un petit creux, puis le bras en montant, sous son sommet
            yr = -max_doux(-max_doux(sur_le_bras(Sr, -15.0), 0.45*C.X, 8.0), -(C.tc-0.20*C.X), 8.0)
            return {'b': (sur_droite(A_, B__, y), 64.0), 'c': (A_, None), 'H': (A_, None), 'K': (sur_droite(A_, B__, C.yc), 0.0),
                    'r': (sur_droite(A_, B__, yr), 10.0)}
        return c_

    def bras_sortie(g, B, T):
        a = angle(sub(T, B)); d = vd(a); lt = C.rh*math.tan(math.radians(a)/2)
        ch = g.chemin(B[0], B[1], a).droite(*sub(T, mul(d, lt))).vers(T[0]+lt, tc, 0)
        J = sortie_creux(ch, sur_droite(B, T, cy)[0]+w/2-C.flanc['k']); g.trait(ch)
        return J
    # après la barre du f : un peu de barre droite avant le coin du premier bras, sinon le bras tombe sur la jonction
    # après un bras ou un r, le haut du premier bras loin de la jonction (plus près, il la touchait : « qv », « vv »)
    recul_vw = lambda k: 0.10*X if k == 'F' else 0.14*X if k == 'K' else 0.16*X if k == 'r' else None
    g = G('v', 0x76, x0+0.5*V, sur_droite(A, B_, cy)[0]-w/2, bras(A, B_), haut=x0-w/2, recul=recul_vw)
    ligne_sens(g, A, B_, fin=True)
    if sor: fin(g, bras_sortie(g, B_, T_))
    else: ligne_sens(g, B_, T_)
    Ww = 1.50*q; ym = 0.80*X-w/2
    pts = [(x0, tc), (x0+0.25*Ww, yb), (x0+0.5*Ww, ym), (x0+0.75*Ww, yb), (x0+Ww, tc)]
    if C.pression:                                     # les pointes du w, comme celles du v
        ws_ = [(_wds if C.sens else _wd)(C, pts[i], pts[i+1]) for i in range(4)]   # (plume pointue : délié qui monte)
        pts = [(pts[0][0], X-ws_[0]/2), (pts[1][0], -C.ov+max(ws_[0], ws_[1])/2), pts[2],
               (pts[3][0], -C.ov+max(ws_[2], ws_[3])/2), (pts[4][0], X-ws_[3]/2)]
        if sor and C.sens:
            for _ in range(2): pts[3] = (pts[3][0], -C.ov+_wd(C, pts[2], pts[3])/2)
        if _pointe_v(C):                               # (les pleins finissent en pointe, au délié)
            pts[1] = (pts[1][0], -C.ov+C.hw/2); pts[3] = (pts[3][0], -C.ov+C.hw/2)
        if sor:                                        # (la sortie tourne à plat sur le haut d'un FÛT, tc : posé pour le
            pts[4] = (pts[4][0], X-_wd(C, pts[3], pts[4])/2)   # délié, le haut du bras dépassait le virage, qui
            #                                                    redescendait — un repli, une DENT en gras)
    g = G('w', 0x77, x0+0.5*Ww, sur_droite(pts[0], pts[1], cy)[0]-w/2, bras(pts[0], pts[1]), haut=x0-w/2, recul=recul_vw)
    ligne_sens(g, pts[0], pts[1], fin=True); ligne_sens(g, pts[1], pts[2]); ligne_sens(g, pts[2], pts[3], fin=True)
    if sor: fin(g, bras_sortie(g, pts[3], pts[4]))
    else: ligne_sens(g, pts[3], pts[4])
    # --- x : DEUX ARRONDIS DOS À DOS, « ɔc », comme dans les écritures scolaires (observé sur Belle Allure, aucun
    #     contour) : un c retourné, puis un c qui le touche à la taille. Chaque arrondi est un seul geste : d'en bas, la
    #     liaison monte et ENTRE dans le premier à sa tangente ; d'en haut, elle l'épouse à l'épaule, comme une ronde ; la
    #     sortie part du bas du second, comme celle du c. (Les deux diagonales droites cassaient la lettre à la liaison :
    #     « ça casse la structure de la lettre ».)
    rx_ = 0.85*rxc                                     # deux c RONDS (plus étroits, leur sommet tournait plus serré que
    #                                                    le trait en gras : le bord se repliait, une dent)
    x1 = x0+0.87*rx_; x2 = x1+2*rx_+0.25*w             # les centres : le premier finit à gauche sur x0, le second le touche
    phi_b = 178.0                                      # d'en bas : la liaison entre là, à la tangente, presque au plus à
    #                                                    gauche (plus haut, sa montée l'écartait de la lettre d'avant)
    Pxb, dxb = sur_arc(x1, cy, rx_, ry, KC, 180.0, phi_b)
    phi_h = angle_tangente(x1, cy, rx_, ry, KC, 180.0, C.ep, -1)   # d'en haut : à l'épaule
    PxH, dxH = sur_arc(x1, cy, rx_, ry, KC, 180.0, phi_h)
    phi_k = angle_tangente(x1, cy, rx_, ry, KC, 180.0, 28.0, -1)   # après un bras : près du sommet
    PxK, dxK = sur_arc(x1, cy, rx_, ry, KC, 180.0, phi_k)
    phi_r = 134.0                                      # après un r (qui descend) : un petit creux, puis la liaison
    #   remonte à 44° dans le haut du c retourné (à 165°, sur sa gauche, elle devait y arriver presque verticale : un
    #   demi-tour de 113° au fond du creux, une pointe en V — et un trou de 0 u² en 450 ; à 150°, une dent). Le creux
    #   a au moins 1,2 trait de large (à 0,9, en gras, son bord intérieur se repliait : un trou de 0,01 u²)
    Pxr, dxr = sur_arc(x1, cy, rx_, ry, KC, 180.0, phi_r)
    phi_x = {None: 134.0, 'b': phi_b, 'c': phi_b, 'K': phi_k, 'r': phi_r}.get(grp, phi_h)
    pente_x = lambda k: (Pxb[1]-(C.S0c if k == 'c' else C.S0)[1])/math.tan(math.radians(0.5*((C.alc if k == 'c' else C.al)+C.dlz+dxb)))
    g = G('x', 0x78, x1+rx_, x0-w/2, lambda g: {'b': (Pxb, dxb), 'c': (Pxb, dxb), 'H': (PxH, dxH), 'K': (PxK, dxK), 'r': (Pxr, dxr)},
          droite=x2+rx_+w/2, recul=lambda k: pente_x(k) if k in ('b', 'c') else
          (lambda r0: max_doux(r0, 1.2*w, 6.0) if C.pression else r0)(max(0.10*X, (C.S0r[1]-Pxr[1])/math.tan(math.radians(22.0)))) if k == 'r' else None)   # après un r : un creux, puis le c retourné
    # (après un r, le c retourné commence 3° AVANT l'arrivée de l'entrée : les deux traits, tangents au même point, s'y
    # recouvrent franchement — bout à bout, leurs bords presque confondus laissaient un trou de 0,01 u² en gras)
    g.trait(arc_trait(g, x1, cy, rx_, ry, phi_x+(3.0 if grp == 'r' else 0.0), -115.0, KC))
    if sor:
        # la sortie du second c : l'arrondi large du c, prolongé (serré, il faisait « une ligne bizarre » dans « xi »)
        ch = arc_trait(g, x2, cy, rx_, ry, 46, 240, KC)
        jx = sortie_ronde(ch, x2+rx_+w/2-C.flanc['c']-C.Lj*C.ucE[0]); g.trait(ch); fin(g, jx)
    else: g.trait(arc_trait(g, x2, cy, rx_, ry, 46, 314, KC))

    # --- z : ses deux angles vifs (en haut à droite, en bas à gauche) font le z ; c'est l'ATTAQUE qui s'arrondit : un
    #     crochet qui monte et file dans la barre du haut. D'en bas, la liaison arrive dans ce crochet, à sa tangente : une
    #     seule ligne, jusqu'au bout de la barre ; d'en haut, elle file droit dans la barre ; la barre du bas file dans la
    #     sortie. (Les trois traits droits, la liaison plantée dans le coin, cassaient la lettre ; une arche à la place de
    #     la barre du haut en faisait un 2 ; un jambage, à boucle ou ouvert, nouait ou se lisait mal.)
    Zw = 0.80*q
    # la partie du haut est plus longue que celle du bas, à gauche : la liaison la rejoint plus tôt, loin du coin du bas
    # (« je rallongerai sa partie du haut pour lui donner un peu plus d'espace »)
    T0 = (x0-0.04*Zw, tc-0.36*X, 87.0)                 # le départ du crochet : bas et presque droit, une montée — la
    #                                                    liaison y arrive plus tôt et le z vient plus près (« le z après
    #                                                    une lettre est trop loin ») ; plus loin à gauche, il poussait le
    #                                                    corps du z vers la droite
    tz, bz = X-C.hw/2, C.hw/2                          # les barres du z : des horizontales (un délié à pression)
    B0 = (x0+(0.14 if C.pression and C.P.get('pression_douceur') else 0.06)*Zw, tz, 0.0)   # il file dans la barre du
    #                                                    haut (plume lissée : un peu plus loin — à 0,06, le crochet
    #                                                    montait droit et tournait d'un coup : un rayon de 1 u, un repli)
    TR, D = (x0+Zw, tz), (x0+0.10*Zw, bz)              # les deux angles (le coin du bas un peu à droite : la liaison,
    #                                                    qui monte à l'attaque, passe à sa gauche sans éloigner le z)
    pente_z = lambda k: (T0[1]-(C.S0c if k == 'c' else C.S0)[1])/math.tan(math.radians(0.5*((C.alc if k == 'c' else C.al)+C.dlz+T0[2])))
    g = G('z', 0x7A, x0+0.5*Zw, x0-w/2, lambda g: {'b': ((T0[0], T0[1]), T0[2]), 'c': ((T0[0], T0[1]), T0[2]),
                                                    'H': ((B0[0], B0[1]), 0.0), 'r': ((T0[0], T0[1]), T0[2])},
          recul=lambda k: pente_z(k) if k in ('b', 'c') else
          max(0.10*X, (C.S0r[1]-T0[1])/math.tan(math.radians(14.0))) if k == 'r' else None)   # (« rz » : rare ; un virage doux)
    ch = g.chemin(*T0).vers(*B0) if grp not in ('H', 'K', 'F') else g.chemin(*B0)
    g.trait(ch.droite(*TR))
    # la diagonale, plus pleine que ses barres (plume à pression) : ses bouts sont posés pour que son bout rond touche
    # le repère, comme le bord des barres
    wd = largeur_plume(C, sub(g.f(TR), g.f(D)), w) if C.pression else w
    if C.pression and C.P.get('pression_douceur'):     # plume lissée : elle naît et finit en délié DANS les barres (ses
        droit(g, (TR[0], tz), (D[0], bz), depart=True, fin=True)   # bouts gras ronds débordaient des coins : du fin
    else: ligne(g, (TR[0], X-wd/2), (D[0], wd/2))      # au gros sans transition)
    ch = g.chemin(D[0], D[1], 0.0).droite(x0+Zw, bz)
    jx = vers_sortie(ch) if sor else None
    g.trait(ch); fin(g, jx)
    if not sfx: optique(C)                             # les lettres seules sont là : ce qu'elles creusent de chaque côté


# ----------------------------------------------------------------------------- capitales, chiffres, signes
# Des romaines écrites à la même plume ronde, penchées comme les minuscules : mêmes bouts ronds, mêmes panses. Deux
# traits qui se rejoignent en un point y font un angle net dedans et rond dehors : c'est ce que fait une plume ronde.
def ligne(g, p0, p1):
    """Un trait droit, bouts ronds. Plume à pression : un bout posé sur un repère (à un demi-fût de lui, comme le veut le
    trait constant) est posé à une demi-largeur de CE trait, pour que son bout rond touche le repère."""
    C = g.C
    if C.pression:
        q0, q1 = p0, p1; wd = _wd(C, p0, p1)
        for _ in range(4):                             # reposer les bouts change la direction, donc la largeur : on itère
            reps = [(y0-C.w/2, y0-wd/2) for y0 in (C.CAP, C.X, C.ASC)]+[(y0+C.w/2, y0+wd/2) for y0 in (0.0, C.DSC, C.DSC/2)]
            pose = lambda p: next(((p[0], y1) for y0, y1 in reps if abs(p[1]-y0) < 0.5), p)
            p0, p1 = pose(q0), pose(q1); wd = _wd(C, p0, p1)
    ch = g.chemin(p0[0], p0[1], angle(sub(p1, p0))).droite(*p1); ch.sans_sens = True
    g.trait(ch)


def barre_t(g, p0, p1):
    """La barre du t et du f : plume lissée, un délié COUPÉ À PLAT dans la pente (« la barre horizontale du t, pourquoi
    elle est arrondie ? ») ; sinon, une ligne à bouts ronds."""
    C = g.C
    if C.pression and C.P.get('pression_douceur'): g.seg(p0, p1, _wd(C, p0, p1), 'v', 'v')
    else: ligne(g, p0, p1)


def _wds(C, p0, p1):
    """_wd avec le SENS du trait (plume pointue) : qui monte reste un délié, qui descend appuie."""
    d = sub(p1, p0)
    return largeur_plume(C, (d[0]+d[1]*C.t, d[1]), C.w, True) if C.pression else C.w


def ligne_sens(g, p0, p1, fin=False):
    """Un trait droit (bouts ronds, déjà posés) qui garde le sens de la plume pointue : un bras qui MONTE est un délié
    (tracés sans sens, les deux bras du v, du w, le bras du k étaient deux pleins à bouts ronds — des lettres grasses
    même au plus maigre, une tache dans la ligne). fin : le plein s'allège jusqu'à la pointe (plume lissée)."""
    C = g.C
    if C.pression and C.sens:
        return droit(g, p0, p1, sens=True, fin=fin and bool(C.P.get('pression_douceur')), rampe=0.55 if fin else 0.0)
    return ligne(g, p0, p1)


def _pointe_v(C):
    """La plume lissée finit un plein de v ou de w EN POINTE, au délié : son bas est posé à un demi-délié."""
    return bool(C.pression and C.sens and C.P.get('pression_douceur'))


def _wd(C, p0, p1):
    """La largeur d'un trait droit de p0 à p1 (espace droit) : celle de la plume à pression dans sa direction finale."""
    d = sub(p1, p0)
    return largeur_plume(C, (d[0]+d[1]*C.t, d[1]), C.w) if C.pression else C.w


def droit(g, p0, p1, sens=False, depart=False, fin=False, rampe=0.0):
    """Un trait droit SANS pose sur les repères (le dessin les donne), pour la plume lissée : `sens` (il a un sens : qui
    monte reste en délié), `depart` / `fin` (il naît / finit en délié : un trait qui part d'un coin ou en rejoint un
    autre n'y pose pas un bout gras rond — une marche du délié au plein)."""
    ch = g.chemin(p0[0], p0[1], angle(sub(p1, p0))).droite(*p1); ch.sans_sens = not sens
    ch.depart_delie = depart; ch.fin_delie = fin
    if depart or fin:                                  # un droit qui s'affine depuis un coin : huit morceaux (des nœuds
        ch.pieces = 8; ch.coin = True                  # dans la rampe), la rampe sur 45 % du trait (en part du trait)
        ch.rampe = (rampe or 0.45)*dist(p0, p1)
    g.trait(ch); return ch


def arc_trait(g, cx, cy, rx, ry, a0, a1, k=None):
    """Un Chemin qui commence par un arc d'ovale (de a0 vers a1) : à épaissir ou à prolonger."""
    k = g.C.sq if k is None else k
    P = super_arc(cx, cy, rx, ry, k, a0, a1)[0]
    return g.chemin(P[0][0], P[0][1], angle(sub(P[1], P[0]))).arc(cx, cy, rx, ry, a0, a1, k)


def pied_libre(ch):
    """Le pied d'un plein de capitale qui descend (vertical ou en diagonale) : il tourne sur la ligne en arc régulier et
    remonte en crochet, comme le pied d'une minuscule, sans liaison (relevé de Telma : le plein d'une capitale finit
    au pied en crochet, pas en bout rond)."""
    C = ch.g.C; d = ch.d; yb = -C.ovc+C.hw/2          # (le bas d'une ronde CAPITALE : son débord à elle)
    Q = add(ch.p, mul(d, (yb+C.rc-ch.p[1])/d[1]))      # (le virage d'un pied de minuscule : un rayon plein — à un
    #                                                    demi-rayon, il tournait si serré que le plein chutait d'un coup)
    V = add(Q, mul(d, (yb-Q[1])/d[1]))
    ch.droite(*Q).vers(V[0]+dist(Q, V), yb, 0).vers(V[0]+dist(Q, V)+0.8*C.rc, C.yE+(yb-C.yb), C.al-C.dlz)
    ch.pied = True
    return ch


def capitales(C):
    w, H = C.w, C.CAP
    t, b = H-w/2, w/2                                                    # squelette d'un haut et d'un bas plats
    tO, bO = H+C.ovc-C.hw/2, -C.ovc+C.hw/2                               # ... d'un haut et d'un bas ronds (un délié)
    cy = 0.5*(tO+bO); ry = 0.5*(tO-bO); ym = 0.52*H; x0 = w/2
    sq = C.sqc

    def G(nom, uni, ax=None): return C.glyph(nom, uni, 'uc', ax=ax)
    lis = C.pression and C.P.get('pression_douceur'); tH, bH = H-C.hw/2, C.hw/2   # (le milieu des barres déliées)

    def L_(g, p0, p1, dep=False, fin=False):
        """Plume lissée : un trait droit de capitale AVEC SON SENS (ce qui monte reste en délié, ce qui descend
        appuie, comme les minuscules : sans le sens, les deux bras du V, les deux jambes du A étaient pleins, et leurs
        coins des bouts gras ronds). Un bout en coin (dep / fin) naît ou finit en délié au milieu du délié qui le
        rejoint ; un bout libre posé sur un repère y pose son encre (sa largeur, dans son sens)."""
        d_ = sub(p1, p0); wd_ = largeur_plume(C, (d_[0]+d_[1]*C.t, d_[1]), C.w, True)
        if not (dep or fin) and all(min(abs(p[1]-t), abs(p[1]-b)) < 0.5 for p in (p0, p1)):   # deux bouts sur
            #                                            leurs lignes : COUPÉS À PLAT, comme les
            def ligne_(p):                             # pleins (en bout rond, le délié du A finissait en boule sur la
                if abs(p[1]-t) < 0.5: return (p[0], H), 'h'   # ligne — « pourquoi elle est arrondie ? ») ; un bout
                if abs(p[1]-b) < 0.5: return (p[0], 0.0), 'h'  # caché dans un autre trait, coupé droit
                return p, 'perp'
            (q0, c0), (q1, c1) = ligne_(p0), ligne_(p1)
            g.seg(q0, q1, wd_, c0, c1); return
        def pose(p, coin):
            if abs(p[1]-t) < 0.5: return (p[0], tH if coin else H-wd_/2)
            if abs(p[1]-b) < 0.5: return (p[0], bH if coin else wd_/2)
            return p
        droit(g, pose(p0, dep), pose(p1, fin), sens=True, depart=dep, fin=fin)

    def P_(g, p0, p1):
        """Plume lissée : un PLEIN de capitale, comme Telma (relevé : un plein garde à peu près sa largeur, ses bords
        droits, et finit COUPÉ À PLAT sur la ligne — jamais un gros bout rond, jamais une corne effilée, qui « bavaient »).
        p0 en haut, p1 en bas (le sens : il descend, il appuie) ; ses deux bouts coupés à l'horizontale à leur hauteur."""
        d_ = sub(p1, p0); wd_ = largeur_plume(C, (d_[0]+d_[1]*C.t, d_[1]), C.w, True)
        g.seg(p0, p1, wd_, 'h', 'h')

    def PP_(g, p0, p1):
        """Plume lissée : un plein qui descend jusqu'à la ligne et y finit EN CROCHET (le haut coupé à plat sur la
        hauteur des capitales, le pied qui tourne comme celui d'une minuscule) : la moitié haute est un plein droit ; le
        crochet part de dessous, bout coupé, caché dans ce plein."""
        m_ = add(p0, mul(sub(p1, p0), 0.5)); P_(g, p0, m_)
        a_ = add(p0, mul(sub(p1, p0), 0.45)); ch = g.chemin(a_[0], a_[1], angle(sub(p1, p0))); ch.coupe_debut = True
        g.trait(pied_libre(ch))

    def fut_(g, x, haut=False, bas=False, pied=False):
        """Le fût d'une capitale. Plume lissée : un bout qui rejoint une barre ou une panse déliée en coin y s'affine
        dans le délié, posé au milieu de la barre (un bout gras rond y débordait : du fin au gros, sans transition) ;
        un bout libre (un pied) reste plein et rond."""
        if lis and pied: PP_(g, (x, H), (x, 0.0))      # (plume lissée : un fût libre finit en crochet ;
        elif lis: P_(g, (x, H), (x, 0.0))             # à une barre, coupé à plat, à fleur d'elle)
        else: ligne(g, (x, b), (x, t))

    def panse_droite(g, y0, y1, xd, ou=1.0):
        """Une panse à droite d'un fût (B D P R) : du fût, à plat, un demi-ovale, retour au fût."""
        r = 0.5*(y0-y1)
        g.trait(g.chemin(x0, y0, 0).droite(xd, y0).vers(xd+r*ou, 0.5*(y0+y1), -90).vers(xd, y1, 180).droite(x0, y1))

    WA = 0.60*H+0.6*w; g = G('A', 0x41, WA/2)
    if lis: L_(g, (0, b), (WA/2, t)); P_(g, (WA/2, H), (WA, 0.0))   # (le délié monte ; le plein, une barre droite)
    else: ligne(g, (0, b), (WA/2, t)); ligne(g, (WA/2, t), (WA, b))
    yA = 0.30*H; f_ = (yA-b)/(t-b); barre_t(g, (f_*WA/2, yA), (WA-f_*WA/2, yA))
    g = G('B', 0x42); fut_(g, x0, True, True)
    tP, bP = (tH, bH) if lis else (t, b)                 # (plume lissée : les panses posées sur les repères, comme
    ymB = ym-0.4*C.hw if lis else ym                    # (plume lissée : les deux panses ne se superposent plus
    panse_droite(g, tP, ym, 0.25*H, 0.95); panse_droite(g, ymB, bP, 0.29*H, 1.0)   # exactement au milieu : leurs
    #                                                     bords, de largeurs un peu différentes, s'y croisaient en fente)
    rxO = 0.34*H+0.10*w; cxO = rxO+w/2
    g = G('C', 0x43, cxO); g.trait(arc_trait(g, cxO, cy, 0.94*rxO, ry, 48, 312, sq))
    g = G('D', 0x44); fut_(g, x0, True, True)
    g.trait(g.chemin(x0, tP, 0).droite(0.20*H, tP).vers(0.62*H, 0.5*H, -90).vers(0.20*H, bP, 180).droite(x0, bP))
    WE = 0.40*H+0.5*w
    g = G('E', 0x45); fut_(g, x0, True, True); ligne(g, (x0, t), (WE, t)); ligne(g, (x0, ym), (0.86*WE, ym)); ligne(g, (x0, b), (WE, b))
    g = G('F', 0x46); fut_(g, x0, True); ligne(g, (x0, t), (WE, t)); ligne(g, (x0, ym), (0.86*WE, ym))
    g = G('G', 0x47, cxO)
    g.trait(arc_trait(g, cxO, cy, rxO, ry, 48, 360, sq))
    ligne(g, (cxO+rxO, cy), (cxO+0.30*rxO, cy))
    WH = 0.50*H+w
    g = G('H', 0x48, WH/2); fut_(g, x0); fut_(g, WH-x0); ligne(g, (x0, ym), (WH-x0, ym))
    g = G('I', 0x49, x0); fut_(g, x0)
    rJ = 0.16*H+0.2*w; xJ = 2*rJ+w/2
    g = G('J', 0x4A, xJ-rJ)
    if lis:                                            # (le haut coupé à plat, comme celui du I — en bout rond, le J
        P_(g, (xJ, H), (xJ, 0.45*H))                   # était la seule capitale droite à finir en boule ; le crochet
        ch = g.chemin(xJ, 0.50*H, -90); ch.coupe_debut = True   # part de dessous, caché dans le plein)
        g.trait(ch.droite(xJ, bO+rJ).vers(xJ-rJ, bO, 180).vers(xJ-2*rJ, bO+0.7*rJ, 100))
    else: g.trait(g.chemin(xJ, t, -90).droite(xJ, bO+rJ).vers(xJ-rJ, bO, 180).vers(xJ-2*rJ, bO+0.7*rJ, 100))
    WK = 0.44*H+0.6*w
    g = G('K', 0x4B); fut_(g, x0)
    pK = (x0+0.36*(WK-x0), 0.40*H+0.36*(t-0.40*H))
    if lis:                                            # (le bras monte en délié ; la jambe, une barre droite qui naît
        L_(g, (x0, 0.40*H), (WK, t))                   # DANS le fût : coupée le long de son axe, cachée dedans)
        wK = 0.9*C.w                                   # (un PLEIN, comme chez Telma : au sens de la plume, une
        a_ = g.f((x0, 0.40*H)); ax_ = unit((C.t, 1.0))  # diagonale vers la droite tombait presque en délié)
        g.seg(F(a_), (WK, 0.0), wK, (a_, ax_), 'h')
    else: ligne(g, (x0, 0.40*H), (WK, t)); ligne(g, pK, (WK, b))
    g = G('L', 0x4C); fut_(g, x0, bas=True); ligne(g, (x0, b), (0.90*WE, b))
    WM = 0.68*H+1.0*w
    g = G('M', 0x4D, WM/2)
    if lis:                                            # (délié qui monte, plein qui descend, délié qui remonte, plein :
        d_ = 0.5*(C.w-C.hw); xl_ = x0-d_               # les pleins coupés à plat sur les lignes ; le premier délié
        L_(g, (xl_, b), (xl_, t)); P_(g, (x0, H), (WM/2-d_, 0.0))   # contre le bord gauche du plein : la jambe gauche
        L_(g, (WM/2-d_, b), (WM-x0, t)); P_(g, (WM-x0, H), (WM-x0, 0.0))   # garde son inclinaison à toutes les
        #                                                 graisses ; la pointe du bas recule d'autant : les deux
        #                                                 contre-formes restent égales — contrôle BLANCS)
    else:
        ligne(g, (x0, b), (x0, t)); ligne(g, (x0, t), (WM/2, b)); ligne(g, (WM/2, b), (WM-x0, t)); ligne(g, (WM-x0, t), (WM-x0, b))
    WN = 0.52*H+w
    g = G('N', 0x4E, WN/2)
    if lis: L_(g, (x0, b), (x0, t)); P_(g, (x0, H), (WN-x0, 0.0)); L_(g, (WN-x0, b), (WN-x0, t))
    else: ligne(g, (x0, b), (x0, t)); ligne(g, (x0, t), (WN-x0, b)); ligne(g, (WN-x0, b), (WN-x0, t))
    g = G('O', 0x4F, cxO); g.rond(cxO, cy, rxO, ry, sq)
    yP = 0.42*H
    g = G('P', 0x50); fut_(g, x0, True); panse_droite(g, tP, yP, 0.24*H)
    g = G('Q', 0x51, cxO); g.rond(cxO, cy, rxO, ry, sq)
    if lis:                                            # (la queue : un geste COURBE qui part en délié du bas de la
        a_ = math.radians(-112.0)                      # panse, sous la lettre, appuie en descendant et s'allonge en délié ;
        q0 = (cxO+rxO*math.cos(a_), cy+ry*math.sin(a_))   # droite et monoligne, elle était d'une autre police ; partie de
        yq = C.DSC/2+C.hw/2                            # (son bas, horizontal, est un délié posé sur la mi-descendante)
        ch = g.chemin(q0[0], q0[1], -38.0).vers(cxO+0.75*rxO, yq, 0.0).vers(cxO+1.30*rxO, yq+0.035*H, 14.0)   # la
        ch.depart_delie = True; ch.fin_delie = True; g.trait(ch)   # contre-forme, elle y faisait une feuille)
    else: ligne(g, (cxO+0.25*rxO, 0.18*H), (cxO+1.10*rxO, C.DSC/2+w/2))
    g = G('R', 0x52); fut_(g, x0, True); panse_droite(g, tP, yP, 0.24*H)
    if lis:                                            # (la jambe : une barre droite et PLEINE, du dessous de la panse
        # à la ligne ; elle part du bord droit du fût, où la panse le rejoint — entrée DANS le fût à toutes les graisses :
        # partie à 0,24 H, elle touchait le fût en gras seulement, et la soudure, différente d'un master à l'autre, était
        # refusée)
        g.seg((x0+0.5*C.w, yP), (0.52*H+0.3*w, 0.0), 0.9*C.w, 'h', 'h')
    else: ligne(g, (0.24*H, yP), (0.52*H+0.3*w, b))
    WS = 0.46*H+0.6*w
    g = G('S', 0x53, WS/2)
    g.trait(g.chemin(0.93*WS, 0.80*H, 110).vers(0.52*WS, tO, 180).vers(x0+0.02*WS, 0.74*H, -90).vers(0.50*WS, 0.51*H, -10)
            .vers(WS-x0, 0.25*H, -90).vers(0.48*WS, bO, 180).vers(0.03*WS, 0.20*H, 115))
    WT = 0.48*H+0.6*w
    g = G('T', 0x54, WT/2)
    if lis:                                            # (sa barre, un DEMI-PLEIN : en délié, elle était trop fine pour
        wT = 0.5*(C.w+C.hw); yT = H-wT/2               # porter la lettre — « pourquoi la barre du T est aussi fine ? »)
        g.seg((0.0, yT), (WT, yT), wT, 'v', 'v')      # (coupée à plat, dans la pente, comme les fûts : en bouts ronds,
        #                                                 une barre de caractère de titrage, pas de capitale droite)
    else: ligne(g, (0, t), (WT, t))
    if lis: P_(g, (WT/2, H), (WT/2, 0.0))             # (une barre droite, à fleur de la barre du haut)
    else: ligne(g, (WT/2, t), (WT/2, b))
    rU = 0.24*H+0.25*w
    g = G('U', 0x55, x0+rU)
    g.trait(g.chemin(x0, t, -90).droite(x0, bO+rU).vers(x0+rU, bO, 0).vers(x0+2*rU, bO+rU, 90).droite(x0+2*rU, t))
    WV = 0.56*H+0.5*w
    g = G('V', 0x56, WV/2)
    if lis: P_(g, (0, H), (WV/2, 0.0)); L_(g, (WV/2, b), (WV, t))   # (le plein, coupé à plat ; le délié remonte)
    else: ligne(g, (0, t), (WV/2, b)); ligne(g, (WV/2, b), (WV, t))
    WW = 0.90*H+0.8*w
    g = G('W', 0x57, WW/2)
    if lis:                                            # (les pleins naissent et finissent en délié aux pointes)
        P_(g, (0, H), (0.25*WW, 0.0)); L_(g, (0.25*WW, b), (0.5*WW, t), fin=True)   # (deux V : le délié monte jusqu'au
        P_(g, (0.5*WW, H), (0.75*WW, 0.0)); L_(g, (0.75*WW, b), (WW, t))           # haut du second plein et y finit
        #                                                 caché ; arrêté à 0,78 H, le plein du milieu faisait un moignon)
    else:
        for a_, b_ in (((0, t), (0.25*WW, b)), ((0.25*WW, b), (0.5*WW, 0.78*H)), ((0.5*WW, 0.78*H), (0.75*WW, b)), ((0.75*WW, b), (WW, t))):
            ligne(g, a_, b_)
    WX = 0.52*H+0.6*w
    g = G('X', 0x58, WX/2)
    if lis: L_(g, (0, b), (WX, t)); P_(g, (0, H), (WX, 0.0))
    else: ligne(g, (0, b), (WX, t)); ligne(g, (0, t), (WX, b))
    WY = 0.54*H+0.6*w; yY = 0.44*H
    g = G('Y', 0x59, WY/2)
    if lis:                                            # le bras plein et le fût : UN polygone, joint EN ONGLET (les
        A0, J_, S0 = g.f((0.0, H)), g.f((WY/2, yY)), g.f((WY/2, 0.0))   # bords prolongés jusqu'à leur croisement ;
        da, ds = unit(sub(J_, A0)), unit(sub(S0, J_))  # coupés l'un le long de l'autre, le bord extérieur du coude
        wa = largeur_plume(C, da, C.w, True)           # gardait un cran)
        na, ns = left(da), left(ds)

        def x_(p, d, q, e):                            # (le croisement des droites p + t·d et q + u·e)
            den = cross(d, e); t_ = cross(sub(q, p), e)/den if abs(den) > 1e-9 else 0.0
            return add(p, mul(d, t_))
        cote = []
        for sg in (1, -1):
            pa, ps = add(A0, mul(na, sg*wa/2)), add(J_, mul(ns, sg*C.w/2))
            cote.append((x_(pa, da, (0.0, H), (1.0, 0.0)), x_(pa, da, ps, ds), x_(ps, ds, (0.0, 0.0), (1.0, 0.0))))
        pts = [cote[0][0], cote[0][1], cote[0][2], cote[1][2], cote[1][1], cote[1][0]]
        aire = sum(cross(pts[i], pts[(i+1) % 6]) for i in range(6))
        g.poly([F(p) for p in (pts if aire > 0 else pts[::-1])])
        L_(g, (WY/2, yY), (WY, t))
    else: ligne(g, (0, t), (WY/2, yY)); ligne(g, (WY, t), (WY/2, yY)); ligne(g, (WY/2, yY), (WY/2, b))
    WZ = 0.48*H+0.6*w
    g = G('Z', 0x5A, WZ/2); ligne(g, (0.04*WZ, t), (WZ, t)); ligne(g, (0, b), (WZ, b))
    if lis: P_(g, (WZ, H), (0.0, 0.0))                # (le plein, coupé à plat à fleur des barres)
    else: ligne(g, (WZ, t), (0, b))
    WA2 = 0.30*H+0.9*w; g = G('AE', 0xC6, WA2)        # (le triangle du A garde son blanc en gras)
    if lis: L_(g, (0, b), (WA2, t)); fut_(g, WA2)
    else: ligne(g, (0, b), (WA2, t)); ligne(g, (WA2, t), (WA2, b))
    ligne(g, (WA2, t), (WA2+0.36*H, t))
    ligne(g, (WA2, ym), (WA2+0.32*H, ym)); ligne(g, (WA2, b), (WA2+0.36*H, b))
    yA2 = 0.28*H; ligne(g, (WA2*(yA2-b)/(t-b), yA2), (WA2, yA2))
    rxo = 0.30*H+0.1*w; xso = 2*rxo+w/2
    g = G('OE', 0x152, rxo+w/2)
    g.rond(rxo+w/2, cy, rxo, ry, sq); fut_(g, xso, True, True)
    ligne(g, (xso, t), (xso+0.30*H, t)); ligne(g, (xso, ym), (xso+0.26*H, ym)); ligne(g, (xso, b), (xso+0.30*H, b))

    # --- LES CAPITALES QUI SE LIENT (A H K M N R, CAP_LIEES) : celles qui finissent en bas à droite sur un trait qui
    #     descend. Leur forme '.s' (posée par calt devant une minuscule) garde la lettre telle quelle ; seul ce dernier
    #     trait tourne sur la ligne par le crochet des minuscules et finit sur la jonction basse ('b') : la minuscule
    #     suivante entre comme après un n. (« on va plutôt se concentrer sur le truc de lier ») Le N : sa diagonale
    #     rejoint le fût au-dessus du crochet, pas dans son coin (elle y ferait une bosse).
    def L(nom, ax=None): return C.glyph(nom+'.s', None, 'uc', ax=ax)

    def fut_sortie(g, x):
        if lis:                                        # (plume lissée : le haut, un plein coupé à plat ; le crochet part
            P_(g, (x, H), (x, 0.5*H))                  # de dessous, bout coupé, caché dans ce plein)
            ch = crochet(g, g.chemin(x, 0.56*H, -90), x); ch.coupe_debut = True
        else: ch = crochet(g, g.chemin(x, t, -90), x)
        jx = sortie_basse(ch); g.trait(ch); g.bord_droit = jx

    def jambe_sortie(g, p0, p1, naissance=False):
        if lis and naissance:                          # (une jambe qui part du bras ou de la panse y NAÎT EN DÉLIÉ et
            ch = g.chemin(p0[0], p0[1], angle(sub(p1, p0))); ch.depart_delie = True   # s'épaissit en descendant —
        elif lis:                                      # règle 65 ; un plein coupé à plat sur un délié en sortait par
            m_ = add(p0, mul(sub(p1, p0), 0.45)); y_ = p0[1] if abs(p0[1]-t) > 0.5 else H   # son haut, et laissait
            P_(g, (p0[0], y_), m_)                     # un trou en gras)
            ch = g.chemin(*add(p0, mul(sub(p1, p0), 0.40)), angle(sub(p1, p0))); ch.coupe_debut = True
            ch.pied = True                             # (le bord extérieur garde le plein jusqu'au virage, l'intérieur
            #                                            s'allège au pied : allégée des deux côtés dès la mi-hauteur, la
            #                                            jambe du A lié faisait un ENTONNOIR — retour « Ab »)
        else: ch = g.chemin(p0[0], p0[1], angle(sub(p1, p0)))
        jx = pied_sortie(ch); g.trait(ch); g.bord_droit = jx
    g = L('A', WA/2)
    if lis: L_(g, (0, b), (WA/2, t))
    else: ligne(g, (0, b), (WA/2, t))
    jambe_sortie(g, (WA/2, t), (WA, b)); barre_t(g, (f_*WA/2, yA), (WA-f_*WA/2, yA))
    g = L('H', WH/2); fut_(g, x0, pied=True); fut_sortie(g, WH-x0); ligne(g, (x0, ym), (WH-x0, ym))
    g = L('K'); fut_(g, x0, pied=True)
    if lis: L_(g, (x0, 0.40*H), (WK, t))
    else: ligne(g, (x0, 0.40*H), (WK, t))
    jambe_sortie(g, (x0+0.36*(WK-x0), 0.40*H+0.36*(t-0.40*H)), (WK, b), naissance=True)
    g = L('M', WM/2)
    if lis:
        d_ = 0.5*(C.w-C.hw); xl_ = x0-d_
        L_(g, (xl_, b), (xl_, t)); P_(g, (x0, H), (WM/2-d_, 0.0)); L_(g, (WM/2-d_, b), (WM-x0, t))
    else: ligne(g, (x0, b), (x0, t)); ligne(g, (x0, t), (WM/2, b)); ligne(g, (WM/2, b), (WM-x0, t))
    fut_sortie(g, WM-x0)
    g = L('N', WN/2)
    if lis: L_(g, (x0, b), (x0, t)); P_(g, (x0, H), (WN-x0, C.yb+C.rc))
    else: ligne(g, (x0, b), (x0, t)); ligne(g, (x0, t), (WN-x0, C.yb+C.rc))
    fut_sortie(g, WN-x0)
    g = L('R'); fut_(g, x0, pied=True); panse_droite(g, tP, yP, 0.24*H)
    jambe_sortie(g, (0.24*H, yP), (0.52*H+0.3*w, b), naissance=True)


def chiffres(C):
    w, H = C.w, C.CAP
    t, b = H-w/2, w/2
    tO, bO = H+C.ovc-C.hw/2, -C.ovc+C.hw/2
    sq = C.sqc

    def G(nom, uni, ax=None): return C.glyph(nom, uni, 'fig', ax=ax)
    Wf = 0.40*H+1.0*w                                                    # largeur commune des chiffres ronds
    r0 = 0.5*Wf-w/2
    g = G('zero', 0x30, Wf/2); g.rond(Wf/2, 0.5*(tO+bO), r0, 0.5*(tO-bO), sq)
    x1 = 0.20*H+w/2
    lis = C.pression and C.P.get('pression_douceur')   # plume lissée : un trait qui part d'un coin y naît en délié
    tH = H-C.hw/2                                      # (le haut d'un délié sur la capitale)
    g = G('one', 0x31)
    if lis: droit(g, (x1-0.20*H, 0.72*H), (x1, tH), sens=True); g.seg((x1, H), (x1, 0.0), C.w, 'h', 'h')   # (plein à plat)
    else: ligne(g, (x1-0.20*H, 0.72*H), (x1, t)); ligne(g, (x1, t), (x1, b))
    g = G('two', 0x32, Wf/2)
    a2 = math.radians(-128.0)                          # plume à pression : le bout de la diagonale descend sur la ligne
    y2 = _wd(C, (0.0, 0.0), (math.cos(a2), math.sin(a2)))/2 if C.pression else b   # et recouvre la barre (un délié)
    g.trait(g.chemin(0.06*Wf, 0.70*H, 72).vers(0.50*Wf, tO, 0).vers(Wf-w/2, 0.70*H, -90).vers(w/2, y2, -128))
    if lis:                                            # la base du 2 : un DEMI-PLEIN, comme la barre du T (un plein
        wB = 0.5*(C.w+C.hw)                            # entier, sans pression, faisait une barre grasse même au plus
        ch = g.chemin(w/2, wB/2, 0.0).droite(Wf, wB/2); ch.sk.ws = [wB]*(len(ch.sk.segs)+1); g.trait(ch)   # maigre)
    else:
        p_ = C.pression; C.pression = 0.0             # la base du 2 : un plein (la base appuyée des scripts)
        ligne(g, (w/2, b), (Wf, b)); C.pression = p_
    g = G('three', 0x33, Wf/2)
    ch = g.chemin(0.06*Wf, 0.80*H, 65).vers(0.50*Wf, tO, 0).vers(0.90*Wf-w/2, 0.76*H, -90).vers(0.42*Wf, 0.53*H, 180)
    ch.fin_delie = bool(lis); g.trait(ch)                # (au milieu du 3, les deux traits se rejoignent en délié)
    ch = g.chemin(0.42*Wf, 0.53*H, 0).vers(Wf-w/2, 0.27*H, -90).vers(0.50*Wf, bO, 180).vers(0.03*Wf, 0.20*H, 115)
    ch.depart_delie = bool(lis); g.trait(ch)
    W4 = 0.46*H+w; x4 = 0.70*W4; y4 = 0.28*H
    g = G('four', 0x34)
    if lis:                                            # la diagonale monte en délié, le fût naît au coin
        droit(g, (w/2, y4), (x4, tH), sens=True); ligne(g, (w/2, y4), (W4, y4)); g.seg((x4, H), (x4, 0.0), C.w, 'h', 'h')
    else: ligne(g, (x4, t), (w/2, y4)); ligne(g, (w/2, y4), (W4, y4)); ligne(g, (x4, t), (x4, b))
    g = G('five', 0x35, Wf/2)
    x5 = 0.16*Wf+w/2
    ligne(g, (x5, t), (0.95*Wf, t))
    if lis: droit(g, (x5, t), (x5-0.02*H, 0.56*H), fin=True, rampe=0.7)   # (il s'allège sur sa moitié basse et finit
    else: ligne(g, (x5, t), (x5-0.02*H, 0.56*H))                          # en délié dans celui de la panse)
    g.trait(g.chemin(x5-0.02*H, 0.56*H, 20).vers(0.52*Wf, 0.60*H, 0).vers(Wf-w/2, 0.31*H, -90).vers(0.48*Wf, bO, 180).vers(0.03*Wf, 0.18*H, 115))
    ry6 = 0.30*H; cy6 = bO+ry6
    g = G('six', 0x36, Wf/2); g.rond(Wf/2, cy6, r0, ry6, sq)
    if lis:                                            # le 6 s'écrit en DESCENDANT : sa tige appuie et se fond dans le
        ch = g.chemin(0.92*Wf, 0.88*H, 140).vers(0.55*Wf, tO, 180).vers(w/2, cy6, -90)   # plein de la panse (montée
        ch.coupe_fin = True; g.trait(ch)               # depuis la panse, elle partait en délié d'un plein : une marche)
    else: g.trait(g.chemin(w/2, cy6, 90).vers(0.55*Wf, tO, 0).vers(0.92*Wf, 0.88*H, -40))
    g = G('nine', 0x39, Wf/2); g.rond(Wf/2, tO-ry6, r0, ry6, sq)
    if lis:                                            # la queue du 9 NAÎT dans le délié de la panse, à droite de son
        P9, d9 = sur_arc(Wf/2, tO-ry6, r0, ry6, sq, 90.0, 50.0)   # sommet, le suit et s'épaissit en descendant (partie
        ch = g.chemin(P9[0], P9[1], d9).arc(Wf/2, tO-ry6, r0, ry6, 50.0, 0.0, sq)   # de son flanc, elle y posait un
        ch.vers(0.45*Wf, bO, 180).vers(0.08*Wf, 0.12*H, 140)                         # bout gras rond : du très fin au
        ch.coupe_debut = True; ch.depart_delie = True; g.trait(ch)                    # gros, sans transition)
    else: g.trait(g.chemin(Wf-w/2, tO-ry6, -90).vers(0.45*Wf, bO, 180).vers(0.08*Wf, 0.12*H, 140))
    g = G('seven', 0x37); ligne(g, (0.02*Wf, t), (Wf, t))
    if lis:
        d7 = sub((0.30*Wf, 0.0), (Wf, H)); g.seg((Wf, H), (0.30*Wf, 0.0), largeur_plume(C, (d7[0]+d7[1]*C.t, d7[1]), C.w, True), 'h', 'h')
    else: ligne(g, (Wf, t), (0.30*Wf, b))
    g = G('eight', 0x38, Wf/2)
    ryl = 0.27*H; ryu = 0.5*(tO-bO)-ryl
    g.rond(Wf/2, bO+ryl, r0, ryl, sq); g.rond(Wf/2, bO+2*ryl+ryu, 0.86*r0, ryu, sq)
    We = 0.44*H+w
    g = G('euro', 0x20AC, We/2)
    cye, rye = 0.5*(tO+bO), 0.5*(tO-bO)
    if C.pression and C.P.get('pression_douceur'):   # un arc étroit : son haut et son bas, serrés, voisins de pleins
        for _ in range(2):                           # lissés, soulevaient l'encre — elle est posée sur les repères
            ch_ = arc_trait(g, 0.55*We, cye, 0.5*We-w/2, rye, 48, 312, sq)
            et = _encre_haut(C, ch_)-(H+C.ovc); eb = (-C.ovc)-_encre_haut(C, ch_, bas=True)
            rye -= 0.5*(et+eb); cye -= 0.5*(et-eb)
    g.trait(arc_trait(g, 0.55*We, cye, 0.5*We-w/2, rye, 48, 312, sq))
    for y_ in (0.40*H, 0.60*H): ligne(g, (0.02*We, y_), (0.62*We, y_))


def _au_trait_des_signes(C, dessin):
    """Signes et accents : un trait constant (ni délié ni pression), à "signes_plein" du plein (1 par défaut). Une plume
    pointue appuie fort dans ses pleins : à leur trait, tirets, guillemets et accents d'un script deviennent lourds (les
    scripts relevés les tiennent entre 0,4 et 0,7 plein) ; les points (de "dot" fois le PLEIN) gardent leur taille."""
    p_, w_, W_ = C.pression, C.w, C.W; f = C.P.get('signes_plein', 1.0)
    C.pression = 0.0; C.w_plein = w_; C.w, C.W = w_*f, W_*f
    try: dessin(C)
    finally: C.pression, C.w, C.W = p_, w_, W_; del C.w_plein


def signes(C):
    lettre = bool(C.pression and C.P.get('pression_douceur'))   # (plume lissée : le & s'écrit comme une lettre)
    _au_trait_des_signes(C, lambda C_: _signes(C_, esperluette=not lettre))   # règle 52 : les signes gardent un
    if lettre: _esperluette(C); _signes_plume(C)                               # trait de lettre


def _signes_plume(C):
    """Plume à pression lissée : les signes qui s'écrivent comme des lettres — ( ) # % @ — reprennent la plume des
    lettres, pleins et déliés (relevé : Telma, Rosaline, Dancing Script, Pencerio les contrastent tous). Au trait
    constant, ils étaient gras et monolignes même au plus maigre : des taches dans une ligne de script. Les tirets,
    guillemets et accents gardent leur trait constant, allégé. Mêmes squelettes que _signes ; les extrêmes horizontaux,
    des déliés, sont posés à un demi-délié de leurs repères."""
    w, X, H, DSC = C.w, C.X, C.CAP, C.DSC
    e_ = C.hw; axe = 0.5*H

    def G(nom, uni, ax=None): return C.glyph(nom, uni, 'punct', ax=ax)
    pt, pb = H+0.08*H, DSC*0.55; cyp = 0.5*(pt+pb); ryp = 0.5*(pt-pb)-w/2; rxp = 0.9*ryp
    g = G('parenleft', 0x28); g.trait(arc_trait(g, rxp+w/2, cyp, rxp, ryp, 118, 242, KC))
    g = G('parenright', 0x29); g.trait(arc_trait(g, -rxp*math.cos(math.radians(62))+w/2, cyp, rxp, ryp, 62, -62, KC))
    pn = 0.14*H; en = 0.22*H+0.55*w; Wn = 0.34*H+pn+en+1.0*w; xn = 0.5*(Wn-pn-en)
    g = G('numbersign', 0x23, Wn/2)                   # (les montants, des pleins ; les barres, des déliés)
    for x_ in (xn, xn+en): ligne(g, (x_, 0.5*w+0.02*H), (x_+pn, H-0.5*w-0.02*H))
    for y_ in (axe-0.5*en, axe+0.5*en): ligne(g, (0, y_), (Wn, y_))
    ryp_ = 0.22*H-0.5*w+0.25*w; rxp_ = 0.10*H+0.34*w; lp_ = 2*rxp_+w; Wp = 2*lp_+0.14*H+0.7*w
    g = G('percent', 0x25)                            # (deux zéros, panses à deux ovales comme le 0)
    g.rond(0.5*lp_, H+C.ovc-e_/2-ryp_, rxp_, ryp_, C.sqc); g.rond(Wp-0.5*lp_, -C.ovc+e_/2+ryp_, rxp_, ryp_, C.sqc)
    ligne(g, (0.5*(Wp-0.5*H), w/2), (0.5*(Wp+0.5*H), H-w/2))
    Wat = 0.95*H+1.45*w; hat, bat = 0.97*H, 0.55*DSC
    cya = 0.5*(hat+bat); Rya = 0.5*(hat-bat)-e_/2; Rxa = 0.5*Wat-w/2
    r2x = 0.078*H+0.68*w; xsa = Wat-w/2-2*r2x
    rya_ = 0.24*(hat-bat)-e_/2; rxa_ = 0.5*(xsa-1.5*w-(0.22*H-0.5*w))
    g = G('at', 0x40, Wat/2)                          # (un a — panse à deux ovales et fût — que son fût entoure)
    g.rond(xsa-rxa_, cya, rxa_, rya_, C.sqc)
    g.trait(g.chemin(xsa, cya+rya_+0.25*w, -90).droite(xsa, cya).arc(xsa+r2x, cya, r2x, 0.80*rya_, 180, 360, KC)
            .arc(0.5*Wat, cya, Rxa, Rya, 0, 300, C.sqc))


def _signes(C, esperluette=True):
    w, X, H, DSC = C.w, C.X, C.CAP, C.DSC
    dd = C.P.get('dot', 1.25)*getattr(C, 'w_plein', w); r = dd/2
    axe = 0.5*H                                                          # l'axe des signes des chiffres (règle 27)

    def G(nom, uni, ax=None): return C.glyph(nom, uni, 'punct', ax=ax)

    def virgule(g, x, y, ouvrante=False):
        """La virgule PART DU POINT (règle 9 bis) : un seul trait, large comme le point à sa tête (le bout rond de la
        plume appuyée), qui s'affine en tournant d'une seule courbe vers le bas et la gauche. Ouvrante (‘ “) : la même,
        retournée, la tête en bas."""
        if ouvrante:
            g.trait(g.chemin(x, y, 120, dd).vers(x+0.70*r, y+2.1*r, 55, l=0.62*w))
        else:
            g.trait(g.chemin(x, y, -60, dd).vers(x-0.70*r, y-2.1*r, -125, l=0.62*w))
    g = G('period', 0x2E); g.point(r, r, dd)
    g = G('comma', 0x2C); virgule(g, r, r)
    g = G('colon', 0x3A); g.point(r, r, dd); g.point(r, X-r, dd)
    g = G('semicolon', 0x3B); virgule(g, r, r); g.point(r, X-r, dd)
    # le bas du trait du ! et du ? reste au-dessus du point, d'un blanc : quand le point grandit plus que le trait (une
    # plume pointue en gras : "signes_plein" < 1, le point de "dot" fois le PLEIN), ils se touchaient
    y_pt = max_doux(0.32*H, dd+0.5*w+0.06*H, 8.0)
    g = G('exclam', 0x21); ligne(g, (r, H-w/2), (r, y_pt)); g.point(r, r, dd)
    Wq = 0.34*H+0.6*w
    g = G('question', 0x3F)
    g.trait(g.chemin(0.04*Wq, 0.76*H, 70).vers(0.50*Wq, H+C.ovc-w/2, 0).vers(Wq-w/2, 0.74*H, -90).vers(0.50*Wq, 0.46*H, -120)
            .vers(0.42*Wq, y_pt-0.02*H, -90))
    g.point(0.42*Wq, r, dd)
    yq = H-r; yo = H-3.1*r
    g = G('quoteright', 0x2019); virgule(g, r, yq)
    g = G('quoteleft', 0x2018); virgule(g, r, yo, True)
    g = G('quotedblright', 0x201D); virgule(g, r, yq); virgule(g, 3.4*r, yq)
    g = G('quotedblleft', 0x201C); virgule(g, r, yo, True); virgule(g, 3.4*r, yo, True)
    g = G('quotesingle', 0x27); ligne(g, (w/2, H-w/2), (w/2, H-0.28*H))
    g = G('quotedbl', 0x22); ligne(g, (w/2, H-w/2), (w/2, H-0.28*H)); ligne(g, (2.4*w+30, H-w/2), (2.4*w+30, H-0.28*H))
    Wh = 0.26*H+0.3*w
    g = G('hyphen', 0x2D, Wh/2); ligne(g, (0, axe), (Wh, axe))
    g = G('hyphen.bdc', None, Wh/2); ligne(g, (0, 0.5*X), (Wh, 0.5*X))
    g = G('endash', 0x2013); ligne(g, (0, axe), (0.70*H, axe))
    g = G('emdash', 0x2014); ligne(g, (0, axe), (1.30*H, axe))
    pw = 0.54*H
    g = G('minus', 0x2212); ligne(g, (0, axe), (pw, axe))
    g = G('plus', 0x2B); ligne(g, (0, axe), (pw, axe)); ligne(g, (pw/2, axe-pw/2), (pw/2, axe+pw/2))
    de = 0.10*H+0.45*w
    g = G('equal', 0x3D); ligne(g, (0, axe+de), (pw, axe+de)); ligne(g, (0, axe-de), (pw, axe-de))
    sx = 0.36*pw
    g = G('multiply', 0xD7); ligne(g, (0, axe-sx), (2*sx, axe+sx)); ligne(g, (0, axe+sx), (2*sx, axe-sx))
    g = G('slash', 0x2F); ligne(g, (0, -0.12*H), (0.34*H, H+0.04*H))
    pt, pb = H+0.08*H, DSC*0.55; cyp = 0.5*(pt+pb); ryp = 0.5*(pt-pb)-w/2; rxp = 0.9*ryp
    g = G('parenleft', 0x28); g.trait(arc_trait(g, rxp+w/2, cyp, rxp, ryp, 118, 242, KC))
    g = G('parenright', 0x29); g.trait(arc_trait(g, -rxp*math.cos(math.radians(62))+w/2, cyp, rxp, ryp, 62, -62, KC))
    hg = 0.42*X+0.3*w; dg = 0.18*H+0.3*w; yg = 0.5*X; stg = 0.62*dg+1.2*w

    def chevron(g, xa, xo):
        ligne(g, (xo, yg+hg/2), (xa, yg)); ligne(g, (xa, yg), (xo, yg-hg/2))
    g = G('guillemotleft', 0xAB); chevron(g, w/2, w/2+dg); chevron(g, w/2+stg, w/2+stg+dg)
    g = G('guillemotright', 0xBB); chevron(g, w/2+dg, w/2); chevron(g, w/2+stg+dg, w/2+stg)
    # les signes des noms et des prix (& @ % #) et le degré : le trait des LETTRES (règle 52), pas celui, allégé
    # ("signes_plein"), des tirets et des guillemets
    C.w = getattr(C, 'w_plein', C.w); C.W = C.w*C.P.get('cap_ratio', 1.08); w = C.w
    rdg = 0.09*H+0.25*w
    g = G('degree', 0xB0); g.ring(rdg+w/2, H-rdg-w/2, rdg, rdg, 0.8*w, KC)
    g = G('periodcentered', 0xB7); g.point(r, 0.5*X, dd)
    pn = 0.14*H; en = 0.22*H+0.55*w; Wn = 0.34*H+pn+en+1.0*w; xn = 0.5*(Wn-pn-en)
    g = G('numbersign', 0x23, Wn/2)
    for x_ in (xn, xn+en): ligne(g, (x_, 0.5*w+0.02*H), (x_+pn, H-0.5*w-0.02*H))
    for y_ in (axe-0.5*en, axe+0.5*en): ligne(g, (0, y_), (Wn, y_))
    ryp_ = 0.22*H-0.5*w+0.25*w; rxp_ = 0.10*H+0.34*w; lp_ = 2*rxp_+w; Wp = 2*lp_+0.14*H+0.7*w
    g = G('percent', 0x25)
    g.ring(0.5*lp_, H+C.ovc-w/2-ryp_, rxp_, ryp_, w, C.sqc); g.ring(Wp-0.5*lp_, -C.ovc+w/2+ryp_, rxp_, ryp_, w, C.sqc)
    ligne(g, (0.5*(Wp-0.5*H), w/2), (0.5*(Wp+0.5*H), H-w/2))
    # @ : un a (anneau et fût), dont le fût tourne sous la lettre, remonte à droite et l'entoure d'un seul geste.
    Wat = 0.95*H+1.45*w; hat, bat = 0.97*H, 0.55*DSC
    cya = 0.5*(hat+bat); Rya = 0.5*(hat-bat)-w/2; Rxa = 0.5*Wat-w/2
    r2x = 0.078*H+0.68*w; xsa = Wat-w/2-2*r2x
    rya_ = 0.24*(hat-bat)-w/2; rxa_ = 0.5*(xsa-1.5*w-(0.22*H-0.5*w))
    g = G('at', 0x40, Wat/2)
    g.ring(xsa-rxa_, cya, rxa_, rya_, w, C.sqc)
    g.trait(g.chemin(xsa, cya+rya_+0.25*w, -90).droite(xsa, cya).arc(xsa+r2x, cya, r2x, 0.80*rya_, 180, 360, KC)
            .arc(0.5*Wat, cya, Rxa, Rya, 0, 300, C.sqc))
    if esperluette: _esperluette(C)
    g = C.glyph('space', [0x20, 0xA0], 'punct', None); g.width = C.P.get('espace', 330)+0.2*w
    g = C.glyph('.notdef', None, 'uc'); g.stem(210, 0, H, 420)


def _esperluette(C):
    """& : un seul geste (signes.py) — jambe, boucle du haut, traverse, panse du bas, bras. Plume à pression lissée : il
    s'écrit comme une lettre, avec ses pleins et ses déliés (au trait constant des signes, il faisait tache : un & gras
    et monoligne au milieu de lettres à contraste) ; ses extrêmes, horizontaux, sont des déliés posés sur les repères."""
    import signes as S_
    w, H = C.w, C.CAP
    e_ = C.hw if C.pression else w                    # (l'épaisseur aux extrêmes : le délié, à la plume à pression)
    He = H+2*C.ovc-e_; y0e = -C.ovc+e_/2
    rxb_e = 0.262*He+0.13*w; rxt_e = 0.178*He+0.10*w
    panse_e = (w/2+rxb_e, y0e+0.270*He, rxb_e, 0.270*He)
    boucle_e = (w/2+rxb_e+0.038*He, y0e+He-0.192*He, rxt_e, 0.192*He)
    pied_e = (w/2+2.60*rxb_e, w/2)
    t1e, t2e, b1e = S_.esperluette(pied_e, boucle_e, panse_e, KC)
    pb_, tb_ = S_.sur_ovale(panse_e, KC, -32.0, 1)
    P1 = super_arc(boucle_e[0], boucle_e[1], boucle_e[2], boucle_e[3], KC, t1e, t2e)[0][0]
    g = C.glyph('ampersand', 0x26, 'punct')
    g.trait(g.chemin(*pied_e, angle(sub(P1, pied_e))).arc(*boucle_e, t1e, t2e, KC).arc(*panse_e, b1e, 328.0, KC)
            .droite(pb_[0]+(0.24*He+0.22*w)*tb_[0], pb_[1]+(0.24*He+0.22*w)*tb_[1]))


def accents(C):
    _au_trait_des_signes(C, _accents)                 # les accents aussi : un trait constant, lisible au-dessus de la lettre


def _accents(C):
    """Les accents : de petits traits de la même plume (la graisse du texte), posés au-dessus de la hauteur d'x ; « .case »,
    au-dessus des capitales, un peu plus bas sur elles. Centrés sur x = 0 (ax = 0) : build.py les pose sur l'axe de la lettre."""
    w = C.w; dd = C.P.get('dot', 1.25)*getattr(C, 'w_plein', w)
    for sfx, base_y, k, ok in (('', C.X, 1.0, True), ('.case', C.CAP, 0.80, False)):
        y0 = base_y+0.10*C.X+0.5*w; ha = (0.20*C.X+0.2*w)*k
        g = C.glyph('acute'+sfx, 0xB4 if ok else None, 'mark', ax=0.0); ligne(g, (-0.30*ha, y0), (0.30*ha, y0+ha))
        g = C.glyph('grave'+sfx, 0x60 if ok else None, 'mark', ax=0.0); ligne(g, (0.30*ha, y0), (-0.30*ha, y0+ha))
        Wc = 0.26*C.X+1.2*w
        g = C.glyph('circumflex'+sfx, 0x2C6 if ok else None, 'mark', ax=0.0)
        ligne(g, (-Wc/2, y0), (0, y0+0.9*ha)); ligne(g, (0, y0+0.9*ha), (Wc/2, y0))
        gap = 0.9*dd+0.10*C.X
        g = C.glyph('dieresis'+sfx, 0xA8 if ok else None, 'mark', ax=0.0)
        g.point(-gap/2, y0+0.45*dd, 0.92*dd); g.point(gap/2, y0+0.45*dd, 0.92*dd)
    rc = 0.06*C.X+0.25*w
    g = C.glyph('cedilla', 0xB8, 'mark', ax=0.0)
    g.trait(g.chemin(0.0, 0.0, -80).vers(0.6*rc, -0.10*C.X-rc, -90).vers(-0.4*rc, -0.10*C.X-2.2*rc, 200))



def build_glyphs(C):
    for sfx in FORMES: minuscules(C, sfx)
    for sfx in FORMES_R:                               # le r seul (les autres lettres de ces formes ne servent pas)
        avant = set(C.glyphs); minuscules(C, sfx)
        for n in set(C.glyphs)-avant:
            if n != 'r'+sfx: del C.glyphs[n]
    capitales(C); chiffres(C); signes(C); accents(C)
    return C.glyphs


# ----------------------------------------------------------------------------- déclarations (build.py, check.py)
MINUSCULES = 'a b c d e f g h i j k l m n o p q r s t u v w x y z dotlessi oe ae'.split()
CAP_LIEES = 'A H K M N R'.split()                # les capitales qui finissent en bas à droite et se lient (forme '.s')
SORTIES = {'h': 'b o p',                       # du sommet d'une ronde : le creux, puis la lettre suivante remonte
           'k': 'v w q',                       # du bout d'un bras (du haut du fût du q) : de même, flanc plus court
           'r': 'r',                           # du bras du r, qui continue sa descente
           'f': 'f',                           # de la barre du f, à sa hauteur : devant un fût, droit sur son haut
           'c': 'c e oe ae s x'}               # du bas d'une ronde ; toutes les autres : du crochet d'un fût ('b')
_COMPO = [c for c in G0.COMPOSITES if c[2] in MINUSCULES]            # à á â ä ç é è ê ë ì í î ï ó ô ö ù ú û ü ÿ
COMPOSITES = list(G0.COMPOSITES)+[(n+sfx, None, b+sfx, a) for n, u, b, a in _COMPO for sfx in FORMES if sfx]
COMPOSITES += [(n+sfx, None, b+sfx, a) for n, u, b, a in _COMPO if b == 'r' for sfx in FORMES_R]
_BASE = {n: b for n, u, b, a in COMPOSITES}
_SEULES = MINUSCULES+[c[0] for c in _COMPO]                          # les minuscules telles que le texte les donne


def _sortie(lettre):
    return next((k for k, v in SORTIES.items() if lettre in v.split()), 'b')


def forme(nom):
    """(entrée, sortie) d'un glyphe : None ou la famille de la jonction ('b', 'c', 'h', 'k') de chaque côté ; (None,
    None) pour ce qui n'est pas une minuscule, ou pour la lettre seule."""
    b = _BASE.get(nom, nom)
    lettre, _, s_ = b.partition('.')
    s_ = '.'+s_ if s_ else ''
    lettre = _BASE.get(lettre, lettre)
    if lettre in CAP_LIEES and s_ == '.s': return None, 'b'                 # une capitale qui se lie : elle sort, du crochet
    if lettre not in MINUSCULES or (s_ not in FORMES and not (lettre == 'r' and s_ in FORMES_R)): return None, None
    ent, sor = FORMES[s_] if s_ in FORMES else FORMES_R[s_]
    return ent, (sor if isinstance(sor, str) else _sortie(lettre) if sor else None)


def LIEES(gauche, droite):
    """Vrai si la paire est faite de formes LIÉES : la gauche sort, ou la droite entre. calt ne pose une forme qui sort que
    devant une minuscule, et une forme qui entre qu'après une forme qui sort, de la même famille : dans le texte, une
    telle paire se touche par dessin. build.py ne la crène pas, check.py ne la compte pas comme deux lettres qui se
    touchent ; joints.py (liaisons.py) vérifie qu'elle se lie sans trou ni marche."""
    return forme(gauche)[1] is not None or forme(droite)[0] is not None


def _liaisons(libres=()):
    """Les règles de calt qui donnent à chaque minuscule sa forme selon ses deux voisines (build.py : LIAISONS).
    libres : les lettres qui ne SORTENT pas (écriture semi-liée) — elles reçoivent la précédente, mais la suivante
    commence à neuf."""
    libre = lambda n: _BASE.get(n, n) in libres
    classes = {'suivante': ' '.join(_SEULES)}
    for k in ENTREES:
        classes['sortie_'+k] = ' '.join(n+s_ for n in _SEULES if _sortie(_BASE.get(n, n)) == k and not libre(n)
                                        for s_ in ['.s']+['.e'+e_+'s' for e_ in ENTREES])
    # le r devant un s : ses formes à sortie de bras sont dans la classe 'k', et posées avant les autres
    if 'r' not in libres: classes['sortie_k'] += ' '+' '.join(n+s_ for n in _SEULES if _BASE.get(n, n) == 'r' for s_ in FORMES_R)
    classes['sortie_b'] += ' '+' '.join(n+'.s' for n in CAP_LIEES)              # les capitales qui se lient
    classes['suivante_s'] = ' '.join(n for n in _SEULES if _BASE.get(n, n) == 's')
    regles = []
    for n in _SEULES:
        if libre(n):                                                               # semi-liée : elle entre, ne sort pas
            regles += [('sortie_'+k, n, None, n+'.e'+k) for k in ENTREES]
            continue
        if _BASE.get(n, n) == 'r':
            regles += [('sortie_'+k, n, 'suivante_s', n+'.e'+k+'sk') for k in ENTREES]
            regles.append((None, n, 'suivante_s', n+'.sk'))
        regles += [('sortie_'+k, n, 'suivante', n+'.e'+k+'s') for k in ENTREES]   # milieu de mot
        regles += [('sortie_'+k, n, None, n+'.e'+k) for k in ENTREES]             # fin de mot
        regles.append((None, n, 'suivante', n+'.s'))                               # début de mot
    regles += [(None, n, 'suivante', n+'.s') for n in CAP_LIEES]                   # une capitale devant une minuscule
    vides = {k for k, v in classes.items() if not v.split()}                       # semi-liée : une famille dont toutes
    classes = {k: v for k, v in classes.items() if k not in vides}                 # les lettres sont libres ne sort plus
    regles = [r for r in regles if r[0] not in vides and r[2] not in vides]
    return classes, regles


LIBRES = 'g j p q y k x z r s'.split()          # semi-liée : les lettres dont le geste finit sous la ligne (g j p q y), en
#                                                angle (k x z), ou par un trait à elles (r s) — relevé sur Telma


def LIAISONS(P):
    """Les règles de calt du style : toutes les minuscules liées, ou, avec "liaison": "semi", toutes sauf les libres
    ("libres", par défaut LIBRES)."""
    lib = P.get('libres', LIBRES)
    return _liaisons((lib.split() if isinstance(lib, str) else lib) if P.get('liaison') == 'semi' else ())
# Les ouvertures que check.py mesure sur les côtés : celles de toutes les bases, sauf le s, qui est ici le s cursif
# ouvert — une ouverture à gauche (entre le crochet et la montée) et au milieu ; à droite, un ventre rond, fermé (une
# colonne près de son bord frôle son intérieur : ce n'est pas une fente).
import check as _check
OUVERTURES = dict(_check.OUVERTURES, s='gm')
# Le trait d'union collé à une minuscule descend au milieu des minuscules (règle 27), comme dans toutes les bases : après
# toutes les formes des minuscules.
APRES = [('hyphen', ' '.join(n+s_ for n in _SEULES for s_ in FORMES), 'hyphen.bdc')]
MOTS_JOINTS = "bonjour ouvert mariage pâtisserie — on vous a vu, bravo"
