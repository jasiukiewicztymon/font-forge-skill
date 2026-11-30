"""profil.py — un OUTIL À LARGEUR VARIABLE LE LONG DU TRAIT : la loi w(t) du trait incisé.

Le trait incisé (lettres gravées, glyphiques, dans l'esprit des capitales lapidaires) n'est ni la plume ronde (trait
constant) ni la plume à contraste (plein et délié selon la direction) : sa largeur change LE LONG du trait, selon la
place du point entre ses deux bouts.

    * un trait droit (fût, barre, diagonale) est plus fin en son milieu — la TAILLE — et s'évase vers ses bouts ;
    * un bout LIBRE s'évase et se coupe net, en léger creux ; un bout TENU (caché dans un autre trait, ou posé contre
      lui) garde la taille et se coupe droit : le trait ne s'évase que vers ses bouts libres ;
    * une courbe garde le trait ; ses bouts libres s'évasent sur les derniers degrés de son tournant (moins vers
      l'intérieur du virage), et elle NAÎT d'un autre trait par la taille de celui-ci ;
    * les deux bords s'écartent chacun de son côté : ils ne se croisent jamais (règle 37), la largeur ne s'inverse pas.

La loi, pour une largeur nominale w (la graisse) et un évasement e (de 0 à 1, clé "evase" du style) :

    taille (le plus fin d'un trait droit)  w_m = w·(1 − e·m)      m = "evase_taille" (0,15)
    bout libre                             w_b = w·(1 + e·b)      b = "evase_bout"   (0,30)
    bout tenu                              w_m (il garde la taille)

    trait droit, de la taille (x = 0) à un bout libre (x = 1) :   w(x) = w_m + (w_b − w_m)·x^p    (une trompe, p = 2)
        libre à ses deux bouts (fût du H), la taille est au milieu ; libre à un seul bout (fût du T sous sa barre, bras
        du Y), elle est au bout tenu ; tenu à ses deux bouts (barre du H, diagonale du N), c'est une liaison, à la
        taille tout du long ; dans un trait courbe, une partie droite qui finit par un bout libre (le fût de droite du n,
        celui du u, la hampe du j) a sa taille au RACCORD avec la courbe ;
    courbe, à la distance s d'un bout libre (ℓ : les "evase_angle" derniers degrés du tournant, 28°) :
                                                            w(s) = w + (w_b' − w)·(1 − s/ℓ)^p
        w_b' = w_b du côté bombé, w·(1 + e·b·d) du côté creux (d = "evase_dedans", 0,4) ;
    courbe qui naît d'un trait (bout tenu, ou raccord avec une partie droite creusée), sur 2 × "evase_angle" :
                                                            de w_m à w, en 3u² − 2u³ (sans cassure aux deux bouts).

Avec m = 0,15, b = 0,30 et p = 2, un fût libre à ses deux bouts a en moyenne la largeur w : la graisse ne change pas
quand l'évasement monte. Avec e = 0, w = w partout : le trait est constant (la plume ronde). La coupe d'un bout libre
est creusée de "creux" × sa largeur (0,06) ; "creux": 0 la laisse droite.

Toutes les cotes sont linéaires en w (règle 24) : la taille, les bouts, le creux. La longueur d'un évasement sur une
courbe suit l'angle, donc la lettre, comme la taille d'un fût suit sa longueur. La structure des points ne dépend que
du squelette et des bouts déclarés libres : elle est la même à toutes les graisses.

L'OUTIL, pour n'importe quelle base :
    prof = Profil.du_style(P)                          les réglages du style (ou Profil(evase=0.4, ...))
    tr = trait(segs, w, prof, libre='01', cut0=..., cut1=..., plat=..., cote=..., droit=...)
         segs : le squelette (espace final, segments ('L', a, b) et ('C', p0, c1, c2, p3) qui se suivent sans angle)
         tr.contours, tr.ends (coins de chaque bout), tr.R / tr.L (les deux bords), tr.largeur(i, t) (la loi voulue)
    Classe = outiller(glyphs.Glyph)                    une classe de glyphe dont seg, stem, bar, diag, zig, band et
                                                       stroke tracent au profil ; point(cx, cy, d) : le point du profil ;
                                                       un trait droit rend une Ligne : son axe et ses VRAIS bords
                                                       (xat, side, corners), où poser les traits qui le rejoignent
    bords_croises(tr)                                  la règle 37 vérifiée sur un trait (None si les bords ne se croisent pas)
Le Ctx de la base porte le profil : C.profil = Profil.du_style(P). Voir incise.py (la base « incise »).
"""
import math
from pen import (F, Line, KC, add, sub, mul, dot, cross, unit, left, dist, norm, bez, dbez, split,
                 offset_var, offset_seg, repair_rail, _contour, _rev, _check_smooth, _handles)


# ----------------------------------------------------------------------------- la loi
class Profil:
    """Les réglages du trait incisé (voir l'en-tête du module)."""
    DEFAUTS = dict(evase=0.5, evase_taille=0.15, evase_bout=0.30, evase_angle=28.0, evase_p=2.0, evase_dedans=0.4,
                   creux=0.06)

    def __init__(self, evase=0.5, taille=0.15, bout=0.30, angle=28.0, p=2.0, creux=0.06, dedans=0.4):
        self.e, self.m, self.b = float(evase), float(taille), float(bout)
        self.phi, self.p, self.creux, self.dedans = float(angle), float(p), float(creux), float(dedans)
        if self.e < 0 or self.m < 0 or self.b < 0:
            raise ValueError("profil : l'évasement, la taille et le bout ne sont jamais négatifs")
        if self.e*self.m >= 0.8:
            raise ValueError(f"profil : une taille de {self.e*self.m:.2f} × le trait étranglerait le fût (évasement × taille < 0,8)")
        if not 1.0 < self.p <= 4.0:
            raise ValueError("profil : evase_p doit être entre 1 (exclu) et 4 — à 1 le bord ferait un angle à la taille")
        if not 5.0 <= self.phi <= 45.0:
            raise ValueError("profil : evase_angle entre 5° et 45°")
        if not 0.0 <= self.creux <= 0.2:
            raise ValueError("profil : creux entre 0 et 0,2 (au-delà, la coupe n'est plus une coupe)")
        if not 0.0 <= self.dedans <= 1.0:
            raise ValueError("profil : evase_dedans entre 0 (le côté creux d'une courbe ne s'évase pas) et 1 (autant que l'autre)")

    @classmethod
    def du_style(cls, P):
        d = cls.DEFAUTS
        return cls(P.get('evase', d['evase']), P.get('evase_taille', d['evase_taille']), P.get('evase_bout', d['evase_bout']),
                   P.get('evase_angle', d['evase_angle']), P.get('evase_p', d['evase_p']), P.get('creux', d['creux']),
                   P.get('evase_dedans', d['evase_dedans']))

    def k_taille(self): return 1.0-self.e*self.m
    def k_bout(self): return 1.0+self.e*self.b
    def taille(self, w): return w*self.k_taille()
    def bout(self, w): return w*self.k_bout()

    def S(self, x, trompe):
        """(S(x), S'(x)) : la part de l'évasement à la distance relative x de la taille (0) vers un bout (1). Au-delà du
        bout (x > 1 : le bord d'un trait coupé en biais dépasse le point où l'axe touche la coupe), la loi continue en
        ligne droite, avec la pente qu'elle a au bout : le bord ne se retourne pas (sinon le bord d'un bout tenu, qui
        arrive à plat, repartirait vers l'intérieur et ferait une petite onde)."""
        if x > 1.0:
            s1, d1 = self.S(1.0, trompe)
            return s1+d1*(x-1.0), d1
        if trompe:
            if x <= 0.0: return 0.0, 0.0
            return x**self.p, self.p*x**(self.p-1)
        return x*x*(3.0-2.0*x), 6.0*x*(1.0-x)


# ----------------------------------------------------------------------------- géométrie
_GL = [(-0.9602898564975363, 0.1012285362903763), (-0.7966664774136267, 0.2223810344533745),
       (-0.5255324099163290, 0.3137066458778873), (-0.1834346424956498, 0.3626837833783620),
       (0.1834346424956498, 0.3626837833783620), (0.5255324099163290, 0.3137066458778873),
       (0.7966664774136267, 0.2223810344533745), (0.9602898564975363, 0.1012285362903763)]


def _longueur(P, t0=0.0, t1=1.0):
    """Longueur d'une cubique entre t0 et t1 (Gauss-Legendre à 8 points)."""
    h = (t1-t0)/2; c = (t1+t0)/2
    return h*sum(wg*norm(dbez(P, c+h*x)) for x, wg in _GL)


def _sous(P, t0, t1):
    """La cubique P restreinte à [t0, t1]."""
    Q = P
    if t1 < 1.0: Q = split(Q, t1)[0]
    if t0 > 0.0: Q = split(Q, t0/t1)[1]
    return Q


def _tangente(P, t):
    d = dbez(P, t)
    if norm(d) < 1e-9: d = sub(P[3], P[0])
    return unit(d)


def _angle(P, t):
    d = _tangente(P, t)
    return math.atan2(d[1], d[0])


def _tournant(P, t0, t1):
    """De combien la tangente tourne entre t0 et t1 (degrés, valeur absolue ; arcs de moins d'un demi-tour)."""
    a = _angle(P, t0); b = _angle(P, t1)
    return abs(math.degrees((b-a+math.pi) % (2*math.pi)-math.pi))


def _t_tournant(P, phi, depuis_fin):
    """Le paramètre où la tangente a tourné de phi degrés depuis le début (ou depuis la fin) de la cubique."""
    lo, hi = 0.0, 1.0
    for _ in range(60):
        m = (lo+hi)/2
        v = _tournant(P, m, 1.0) if depuis_fin else _tournant(P, 0.0, m)
        if (v < phi) != depuis_fin: lo = m
        else: hi = m
    return (lo+hi)/2


def _sur_axe(a, d, cut):
    """Le paramètre s où l'axe a + d·s rencontre la droite de coupe (point, direction)."""
    den = cross(d, cut[1])
    if abs(den) < 1e-9: raise ValueError('coupe parallèle au trait')
    return cross(sub(cut[0], a), cut[1])/den


def _creux(P, Q, k):
    """La coupe de P à Q, creusée de k × |PQ| en son milieu vers la gauche de PQ (l'intérieur du trait) ; k = 0 : droite."""
    if k <= 0: return ('L', P, Q)
    dep = k*dist(P, Q)/0.75                                        # une cubique symétrique monte des 3/4 de sa flèche
    inw = left(unit(sub(Q, P)))
    return ('C', P, add(add(P, mul(sub(Q, P), 1/3)), mul(inw, dep)), add(add(P, mul(sub(Q, P), 2/3)), mul(inw, dep)), Q)


# ----------------------------------------------------------------------------- le trait
class Trace:
    """Un trait tracé au profil. .contours, .ends [(R0, L0), (R1, L1)], .R / .L (bords droit et gauche, dans le sens
    du tracé), .w0 / .w1 (largeur aux deux bouts), .largeur(i, t) (la largeur voulue au morceau i, paramètre t)."""


def trait(segs, w, prof, libre='01', cut0=None, cut1=None, plat=None, cote=None, droit=False):
    """Trace un trait au profil.

    segs   : le squelette, dans l'espace final : ('L', a, b) et ('C', p0, c1, c2, p3), qui se suivent sans angle ;
    w      : la largeur nominale (la graisse) — ou (w0, w1) : elle va de w0 à w1 le long du trait (une virgule) ;
    libre  : les bouts libres, '0' (début), '1' (fin), '01' ou '' : ils s'évasent et leur coupe est creusée ;
    cut0/1 : la coupe d'un bout le long d'une droite (point, direction), comme pen.Stroke — le segment du bout est droit ;
             sans coupe, le bout est coupé en travers du trait ;
    plat   : 'R' ou 'L' — le bord de ce côté (dans le sens du tracé) reste droit sur tout le trait (une barre posée sur
             un repère garde ce bord sur le repère) ;
    cote   : {0: 'R'|'L', 1: ...} — à ce bout, seul ce côté s'évase. Bout libre : l'autre côté rejoint le trait (le pied
             d'un fût contre une panse). Bout tenu : ce côté s'évase quand même, la coupe reste droite (le coin d'un E) ;
    droit  : le trait est un trait droit à lui seul (fût, barre, diagonale) : il a sa taille même tenu à ses deux bouts.
             Dans un trait courbe, une partie droite n'a de taille que si elle porte un bout qui s'évase."""
    segs = [tuple(s) for s in segs]
    if not segs: raise ValueError('trait vide')
    _check_smooth(segs, False)
    n = len(segs); cote = dict(cote or {})
    if plat not in (None, 'R', 'L'): raise ValueError("plat : 'R' ou 'L'")
    lens = [dist(s[1], s[2]) if s[0] == 'L' else _longueur(s[1:]) for s in segs]
    tot = max(sum(lens), 1e-9); debut = [sum(lens[:i]) for i in range(n)]
    w0, w1 = (float(w[0]), float(w[1])) if isinstance(w, (tuple, list)) else (float(w), float(w))
    var = abs(w1-w0) > 1e-12
    wn = lambda S_: (w0+(w1-w0)*S_/tot, (w1-w0)/tot)               # largeur nominale à la distance S_ du début, et sa pente
    lib = {0: '0' in libre, 1: '1' in libre}

    def evase(sd, k):
        if plat == sd: return False
        c = cote.get(k)
        return (c is None or c == sd) if lib[k] else c == sd

    kt, kb = prof.k_taille(), prof.k_bout()
    # une partie droite est creusée si elle est un trait droit à elle seule, ou si elle porte un bout qui s'évase
    creuse = [s_[0] == 'L' and (droit or (i == 0 and (evase('R', 0) or evase('L', 0)))
                                or (i == n-1 and (evase('R', 1) or evase('L', 1)))) for i, s_ in enumerate(segs)]
    pieces = []          # (axe du morceau (pour repair), {sd: (bord, spec, fonction exacte)}, loi(t) -> {sd: h})
    for i, s_ in enumerate(segs):
        endA = 0 if i == 0 else None; endB = 1 if i == n-1 else None
        if s_[0] == 'L':
            a, b = s_[1], s_[2]; d = unit(sub(b, a)); nrm = left(d)
            cA = cut0 if endA is not None else None; cB = cut1 if endB is not None else None
            sA = _sur_axe(a, d, cA) if cA else 0.0
            sB = _sur_axe(a, d, cB) if cB else lens[i]
            flA = {sd: endA is not None and evase(sd, endA) for sd in 'RL'}
            flB = {sd: endB is not None and evase(sd, endB) for sd in 'RL'}
            taille = creuse[i]
            anyA, anyB = any(flA.values()), any(flB.values())
            # Le trait ne s'évase que vers un bout libre ; là où il est TENU, il garde sa taille. Où est la taille :
            #   un trait droit libre à ses deux bouts (fût du H, du l) : au milieu ;
            #   libre à un seul bout (fût du T sous sa barre, bras du Y) : au bout tenu, et il s'ouvre jusqu'à l'autre ;
            #   tenu à ses deux bouts (barre du H, du e, du A ; diagonale du N, du M, du Z) : partout — une liaison ;
            #   la partie droite d'un trait courbe qui finit par un bout libre (le fût de droite du n, celui du u, la
            #   hampe du j) : au RACCORD avec la courbe — sinon elle serait pleine au raccord, creusée plus bas, et les
            #   deux fûts du n n'auraient pas la même allure.
            if not taille: mode = 'const'
            elif endA is not None and endB is not None:
                mode = 'milieu' if anyA and anyB else 'depuisA' if anyB else 'depuisB' if anyA else 'taille'
            else: mode = 'depuisA' if endB is not None else 'depuisB'
            sw = (sA+sB)/2
            lois = {}
            for sd in 'RL':
                km = kt if taille and plat != sd else 1.0
                kA = kb if flA[sd] else km; kB = kb if flB[sd] else km
                const = (mode in ('const', 'taille') or plat == sd or not (flA[sd] or flB[sd])) and not var
                lois[sd] = (const, km, kA, kB)

            def h_droite(sd, s, lois=lois, sA=sA, sw=sw, sB=sB, S0=debut[i], mode=mode):
                # vers un bout libre, la loi est une trompe : le bord tourne toujours du même côté, sans inflexion ;
                # elle part à plat de la taille, donc aussi du raccord avec une courbe
                const, km, kA, kB = lois[sd]
                nw, dnw = wn(S0+s)
                if mode in ('const', 'taille'):
                    return nw*km/2, dnw*km/2
                if mode == 'depuisA':
                    H = max(sB-sA, 1e-9); x = (s-sA)/H; dx = 1.0/H; kE = kB
                elif mode == 'depuisB':
                    H = max(sB-sA, 1e-9); x = (sB-s)/H; dx = -1.0/H; kE = kA
                elif s <= sw:
                    H = max(sw-sA, 1e-9); x = (sw-s)/H; dx = -1.0/H; kE = kA
                else:
                    H = max(sB-sw, 1e-9); x = (s-sw)/H; dx = 1.0/H; kE = kB
                Sx, dS = prof.S(x, True)
                f = km+(kE-km)*Sx; df = (kE-km)*dS*dx
                return nw*f/2, (dnw*f+nw*df)/2

            if n == 1: h_seul = h_droite                                 # la loi du trait droit, pour sa géométrie (Ligne)

            def bord(sd, s, a=a, d=d, nrm=nrm, h=h_droite):
                sg = -1.0 if sd == 'R' else 1.0; hh, dh = h(sd, s)
                return add(add(a, mul(d, s)), mul(nrm, sg*hh)), add(d, mul(nrm, sg*dh))

            def limite(sd, cut, s0, bord=bord):
                """Le paramètre où le bord sd touche la droite de coupe (Newton depuis l'axe)."""
                if cut is None: return s0
                s = s0
                for _ in range(40):
                    p, dp = bord(sd, s)
                    g_ = cross(sub(p, cut[0]), cut[1]); dg = cross(dp, cut[1])
                    if abs(dg) < 1e-12: break
                    st = g_/dg; s -= st
                    if abs(st) < 1e-10: break
                return s
            lo = {sd: limite(sd, cA, sA) for sd in 'RL'}
            hi = {sd: limite(sd, cB, sB) for sd in 'RL'}
            coupes = [None, sw, None] if mode == 'milieu' else [None, None]
            for j in range(len(coupes)-1):
                morceau = {}
                for sd in 'RL':
                    p0_ = lo[sd] if j == 0 else coupes[j]; p1_ = hi[sd] if j == len(coupes)-2 else coupes[j+1]
                    P0, D0 = bord(sd, p0_); P3, D3 = bord(sd, p1_); L_ = p1_-p0_
                    sg = -1.0 if sd == 'R' else 1.0
                    if lois[sd][0]:
                        hc = w0*lois[sd][1]/2                         # un côté qui ne s'évase pas garde la taille (km)
                        rail = ('L', P0, P3); spec = ('lin', sg*hc, sg*hc)
                    else:
                        # poignées d'Hermite (exactes quand la loi est un polynôme de degré 3 au plus), recalées sur le
                        # vrai milieu du bord et bornées au croisement des tangentes (pen._handles) : au-delà du bout
                        # d'un trait coupé en biais, la loi n'est plus un seul polynôme
                        u0, u3 = unit(D0), unit(D3); M = bord(sd, (p0_+p1_)/2)[0]
                        ha_, hb_ = _handles(P0, P3, u0, u3, M, norm(D0)*L_/3, norm(D3)*L_/3)
                        rail = ('C', P0, add(P0, mul(u0, ha_)), sub(P3, mul(u3, hb_)), P3)
                        spec = (lambda t, sd=sd, p0_=p0_, L_=L_, bord=bord: bord(sd, p0_+t*L_)[0])
                    morceau[sd] = (rail, spec)
                ax0 = coupes[j] if j else (lo['R']+lo['L'])/2
                ax1 = coupes[j+1] if j < len(coupes)-2 else (hi['R']+hi['L'])/2
                A_, B_ = add(a, mul(d, ax0)), add(a, mul(d, ax1))
                const_ = lois['R'][0] and lois['L'][0]
                axe = ('L', A_, B_) if const_ else ('C', A_, add(A_, mul(sub(B_, A_), 1/3)), add(A_, mul(sub(B_, A_), 2/3)), B_)
                loi = (lambda t, x0=ax0, x1=ax1, h=h_droite: {sd: h(sd, x0+t*(x1-x0))[0] for sd in 'RL'})
                pieces.append((axe, morceau, loi))
        else:
            P = s_[1:]
            if (endA is not None and cut0) or (endB is not None and cut1):
                raise ValueError('coupe sur repère : le trait doit finir par un segment droit (sinon coupe perpendiculaire)')
            # un bout de courbe s'évase (bout libre, ou côté d'un coin) ou NAÎT d'un autre trait (bout tenu) : il part
            # alors de la taille d'un fût (w_m) et rejoint le trait — l'arche du n sort du fût par sa taille, sans
            # déborder de son bord creusé
            fl0 = endA is not None and (evase('R', 0) or evase('L', 0))
            fl1 = endB is not None and (evase('R', 1) or evase('L', 1))
            sp0 = 'evase' if fl0 else 'nait' if (endA is not None or creuse[i-1]) else None
            sp1 = 'evase' if fl1 else 'nait' if (endB is not None or (i < n-1 and creuse[i+1])) else None
            tour = _tournant(P, 0.0, 1.0)
            # l'évasement couvre "evase_angle" degrés du tournant ; une naissance, deux fois plus (sur le bord intérieur
            # d'un crochet serré, passer de la taille au trait sur un angle court fait un coude : j, t, f)
            cap_ = (0.45 if sp0 and sp1 else 0.7)*tour
            phis = {sp: min(prof.phi*(2.0 if sp == 'nait' else 1.0), cap_) for sp in (sp0, sp1) if sp}
            ts = [0.0]
            if sp0: ts.append(_t_tournant(P, phis[sp0], False) if tour > 2 else 0.3)
            tb = (_t_tournant(P, phis[sp1], True) if tour > 2 else 0.7) if sp1 else None
            m0, m1 = ts[-1], tb if tb is not None else 1.0
            ts.append((m0+m1)/2)                                        # la partie constante, coupée en deux (précision)
            if tb is not None: ts.append(tb)
            ts.append(1.0)
            # le côté creux de la courbe (l'intérieur du virage) s'évase moins ("evase_dedans") : sur un crochet serré,
            # un évasement plein vers l'intérieur fait une petite lèvre au bout du trait
            dedans = 'L' if cross(_tangente(P, 0.0), _tangente(P, 1.0)) > 0 else 'R'
            kbd = {sd: (1.0+(kb-1.0)*prof.dedans if sd == dedans else kb) for sd in 'RL'}
            for j in range(len(ts)-1):
                t0, t1 = ts[j], ts[j+1]; Q = _sous(P, t0, t1); lq = _longueur(Q)
                S0 = debut[i]+_longueur(P, 0.0, t0)
                bout = 0 if (sp0 and j == 0) else 1 if (sp1 and j == len(ts)-2) else None
                sorte = None if bout is None else (sp0 if bout == 0 else sp1)
                ke = {sd: (kbd[sd] if sorte == 'evase' and evase(sd, bout) else kt if sorte == 'nait' and plat != sd else 1.0)
                      for sd in 'RL'}

                def h_courbe(sd, t, Q=Q, lq=lq, S0=S0, bout=bout, ke=ke, sorte=sorte):
                    st = _longueur(Q, 0.0, t) if t > 0 else 0.0
                    nw, dnw = wn(S0+st)
                    if bout is None: return nw/2, dnw/2
                    u = 1.0-st/lq if bout == 0 else st/lq                # 1 au bout, 0 où le trait reprend sa largeur
                    du = -1.0/lq if bout == 0 else 1.0/lq
                    Su, dSu = prof.S(u, sorte == 'evase')
                    f = 1.0+(ke[sd]-1.0)*Su; df = (ke[sd]-1.0)*dSu*du
                    return nw*f/2, (dnw*f+nw*df)/2
                morceau = {}
                for sd in 'RL':
                    sg = -1.0 if sd == 'R' else 1.0
                    if bout is None and not var:
                        rail = offset_seg(('C',)+tuple(Q), sg*w0/2, sg*w0/2)
                    else:
                        ha, sa = h_courbe(sd, 0.0); hb, sb = h_courbe(sd, 1.0); hm, _ = h_courbe(sd, 0.5)
                        rail = offset_var(('C',)+tuple(Q), sg*ha, sg*hb, sg*sa, sg*sb, sg*hm)
                    spec = (lambda t, Q=Q, sd=sd, sg=sg, h=h_courbe: add(bez(Q, t), mul(left(_tangente(Q, t)), sg*h(sd, t)[0])))
                    morceau[sd] = (rail, spec)
                loi = (lambda t, h=h_courbe: {sd: h(sd, t)[0] for sd in 'RL'})
                pieces.append((('C',)+tuple(Q), morceau, loi))

    tr = Trace()
    tr.h_droite = h_seul if n == 1 and segs[0][0] == 'L' else None
    axes = [p_[0] for p_ in pieces]
    for sd in 'RL':
        rail = [p_[1][sd][0] for p_ in pieces]; specs = [p_[1][sd][1] for p_ in pieces]
        rail = repair_rail(rail, axes, specs, False)
        for j in range(1, len(rail)):                                  # les bords se suivent exactement
            a_, b_ = rail[j-1], rail[j]
            dlt = sub(a_[-1], b_[1])
            if b_[0] == 'L': rail[j] = ('L', a_[-1], b_[2])
            else: rail[j] = ('C', a_[-1], add(b_[2], dlt), b_[3], b_[4])
        setattr(tr, sd, rail)
    R, L = tr.R, tr.L
    R0, L0, R1, L1 = R[0][1], L[0][1], R[-1][-1], L[-1][-1]
    kc = prof.creux
    capB = _creux(R1, L1, kc) if lib[1] else ('L', R1, L1)
    capA = _creux(L0, R0, kc) if lib[0] else ('L', L0, R0)
    tr.contours = [_contour(R+[capB]+[_rev(s) for s in reversed(L)]+[capA])]
    tr.ends = [(R0, L0), (R1, L1)]
    tr.w0, tr.w1 = dist(R0, L0), dist(R1, L1)
    tr.axes = axes
    tr.caps = (capA, capB)                                          # les deux coupes (une cubique : en creux)
    tr.effile = var                                                 # la largeur nominale change le long du trait
    tr.largeur = lambda j, t: sum(pieces[j][2](t).values())
    tr.demi = lambda j, t: pieces[j][2](t)
    tr.exact = lambda sd, j, t: pieces[j][1][sd][1](t) if callable(pieces[j][1][sd][1]) else None
    return tr


# ----------------------------------------------------------------------------- les bords d'un trait
def bords_croises(tr, n=24):
    """Règle 37 : les deux bords d'un trait se croisent-ils ? Rend le point de croisement, ou None. On échantillonne
    chaque bord (courbes comprises) et on cherche une intersection entre un pan du bord droit et un pan du bord gauche
    à la MÊME place du trait (même morceau, ou le voisin) : un pincement. Un trait qui fait une boucle (la panse du 9,
    qui repasse sur son départ) se recouvre lui-même, sans que ses bords se croisent en ce sens."""
    def pts(rail):
        out = []
        for i_, s_ in enumerate(rail):
            q = [s_[1], s_[2]] if s_[0] == 'L' else [bez(s_[1:], k/n) for k in range(n+1)]
            out += [(i_, p) for p in (q if not out else q[1:])]
        return out
    A, B = pts(tr.R), pts(tr.L)
    bx = lambda P_, Q_: (min(P_[0], Q_[0]), min(P_[1], Q_[1]), max(P_[0], Q_[0]), max(P_[1], Q_[1]))
    BB = [bx(B[j][1], B[j+1][1]) for j in range(len(B)-1)]
    A_, B_ = [p for _, p in A], [p for _, p in B]
    for i in range(len(A)-1):
        a0, a1, a2, a3 = bx(A_[i], A_[i+1])
        for j in range(len(B)-1):
            if abs(A[i+1][0]-B[j+1][0]) > 1: continue
            b0, b1, b2, b3 = BB[j]
            if b0 > a2 or b2 < a0 or b1 > a3 or b3 < a1: continue
            p, r = A_[i], sub(A_[i+1], A_[i]); q, s = B_[j], sub(B_[j+1], B_[j])
            den = cross(r, s)
            if abs(den) < 1e-12: continue
            t = cross(sub(q, p), s)/den; u = cross(sub(q, p), r)/den
            if 1e-6 < t < 1-1e-6 and 1e-6 < u < 1-1e-6: return add(p, mul(r, t))
    return None


# ----------------------------------------------------------------------------- la géométrie d'un trait droit tracé
class Ligne(Line):
    """La géométrie d'un trait droit tracé au profil, pour poser les traits qui le rejoignent : son axe (cline, comme
    Line) et ses VRAIS bords — ses coins (corners : les bouts réels des deux bords, évasés ou non), xat(y, 'w'/'e') (le
    bord creusé à cette hauteur), side(…) (le bord à sa taille : exact pour un côté qui ne s'évase pas). Un trait qui
    part du bord nominal d'un fût creusé sortirait de son encre (le haut du 4, la barre du 4, les panses du D)."""

    def __init__(self, a, b, w, cut0, cut1, tr):
        super().__init__(a, b, w, None, cut0, cut1)
        (R0, L0), (R1, L1) = tr.ends
        self.corners = [R0, R1, L1, L0]
        self.trace, self._h = tr, tr.h_droite

    def _cote(self, which):
        n = self.n
        if which in 'we': return 'L' if (n[0] < 0) == (which == 'w') else 'R'
        return 'L' if (n[1] < 0) == (which == 's') else 'R'

    def xat(self, y, which='c'):
        if which == 'c' or self._h is None: return super().xat(y, which)
        sd = self._cote(which); sg = -1.0 if sd == 'R' else 1.0
        a, d, n = self.a, self.d, self.n
        s = (y-a[1])/d[1]
        for _ in range(6):                                         # le point du bord à la hauteur y (le bord n'est pas droit)
            p = add(add(a, mul(d, s)), mul(n, sg*self._h(sd, s)[0]))
            s -= (p[1]-y)/d[1]
        return p[0]

    def side(self, which):
        if self._h is None: return super().side(which)
        sd = self._cote(which); sg = -1.0 if sd == 'R' else 1.0
        L_ = dist(self.a, self.b)
        h = min(self._h(sd, L_*k/8.0)[0] for k in range(9))        # le bord à sa taille
        return (add(self.a, mul(self.n, sg*h)), self.d)


# ----------------------------------------------------------------------------- l'outil sur une classe de glyphe
_COTES = ('haut', 'bas', 'gauche', 'droite')


def cote_du_trait(nom, d):
    """'haut' / 'bas' / 'gauche' / 'droite' (côté de la lettre) -> 'R' / 'L' (côté du sens du tracé d, espace final)."""
    if nom in (None, 'R', 'L'): return nom
    if nom not in _COTES: raise ValueError(f"côté inconnu : {nom} (haut, bas, gauche, droite, R ou L)")
    n = left(unit(d))
    if nom == 'haut': return 'L' if n[1] > 0 else 'R'
    if nom == 'bas': return 'R' if n[1] > 0 else 'L'
    if nom == 'gauche': return 'L' if n[0] < 0 else 'R'
    return 'R' if n[0] < 0 else 'L'


def outiller(Base):
    """Une classe de glyphe (Base : glyphs.Glyph ou une classe qui a la même interface) dont les traits ouverts sont
    tracés au profil. Le contexte (g.C) porte le profil : C.profil = Profil.du_style(P).

    Chaque méthode de trait reçoit en plus :
      libre : les bouts libres ('0', '1', '01', '') ; par défaut, ceux qui ne sont pas déclarés cachés (hide) ;
      plat  : 'haut', 'bas', 'gauche' ou 'droite' — le bord qui reste droit (une barre posée sur un repère) ;
      cote  : {0: côté, 1: côté} — à ce bout, seul ce côté s'évase (voir trait()).
    Les anneaux (traits fermés) restent à trait constant : une forme fermée n'a pas de bout."""

    class GlypheProfil(Base):
        def _trait(self, segs, w, c0, c1, hide, libre, plat, cote, droit):
            libre = ''.join(k for k in '01' if k not in hide) if libre is None else libre
            d0 = sub(segs[0][2], segs[0][1]) if segs[0][0] == 'L' else sub(segs[0][4], segs[0][1])
            d1 = sub(segs[-1][-1], segs[-1][-2]) if segs[-1][0] == 'C' else sub(segs[-1][2], segs[-1][1])
            cote_ = {int(k): cote_du_trait(v, d0 if int(k) == 0 else d1) for k, v in (cote or {}).items()}
            tr = trait(segs, w, self.C.profil, libre, c0, c1, cote_du_trait(plat, d0), cote_, droit)
            self.curves += tr.contours
            self.parts.append(('curve', tr.contours, [tr.ends[int(k)] for k in hide]))
            self.__dict__.setdefault('traces', []).append(tr)
            return tr

        def seg(self, p0, p1, w, c0='perp', c1='perp', hide='', libre=None, plat=None, cote=None):
            a, b = self.f(p0), self.f(p1)
            cA, cB = self._cut(c0, a), self._cut(c1, b)
            tr = self._trait([('L', a, b)], w, cA, cB, hide, libre, plat, cote, True)
            self.skel.append(('L', a, b))
            return Ligne(a, b, w, cA, cB, tr)                     # la géométrie du trait : son axe, ses vrais bords

        def stem(self, x, y0, y1, w=None, at='c', hide='', **kw):
            w = self.C.w if w is None else w
            off = {'c': 0, 'l': 1, 'r': -1}[at]*(w/2)/self.C.cos
            a, b = self.f((x, y0)), self.f((x, y1))
            return self.seg(F((a[0]+off, a[1])), F((b[0]+off, b[1])), w, 'h', 'h', hide, **kw)

        def bar(self, x0, x1, y, w=None, c0='v', c1='v', hide='', **kw):
            w = self.C.w if w is None else w
            return self.seg((x0, y), (x1, y), w, c0, c1, hide, **kw)

        def diag(self, pb, ab, pt, at, w, cb=None, ct=None, hide='', u=(1.0, 0.0), **kw):
            from glyphs import _diag_geom
            B_, T_ = self.f(pb), self.f(pt)
            cB, cT, _, _ = _diag_geom(B_, ab, T_, at, w, u)
            return self.seg(F(cB), F(cT), w, cb if cb is not None else (B_, u), ct if ct is not None else (T_, u), hide, **kw)

        def zig(self, pts, w, first='l', last='r', u=(1.0, 0.0), libre='01'):
            """Comme Glyph.zig (les diagonales partagent leurs pointes, coupées à plat) ; libre : le début du premier
            trait ('0') et la fin du dernier ('1') ; les pointes partagées sont des bouts tenus."""
            from glyphs import _diag_geom
            P = [self.f(p) for p in pts]; n = len(P)
            Fw = [w*1.1]*n
            for _ in range(10):
                geo = []
                for i in range(n-1):
                    B_ = P[i] if i == 0 else add(P[i], mul(u, Fw[i]/2))
                    T_ = P[i+1] if i == n-2 else sub(P[i+1], mul(u, Fw[i+1]/2))
                    geo.append((B_, first if i == 0 else 'r', T_, last if i == n-2 else 'l'))
                es = [_diag_geom(B_, a0, T_, a1, w, u) for B_, a0, T_, a1 in geo]
                for j in range(1, n-1):
                    Fw[j] = max(es[j-1][3], es[j][2])
            out = []
            for i, (B_, a0, T_, a1) in enumerate(geo):
                lb = ('0' if i == 0 and '0' in libre else '')+('1' if i == len(geo)-1 and '1' in libre else '')
                out.append(self.diag(F(B_), a0, F(T_), a1, w, u=u, libre=lb))
            return out

        def band(self, e0, e1, w, side, c0='perp', c1='perp', hide='', **kw):
            a, b = self.f(e0), self.f(e1)
            nb = mul(left(unit(sub(b, a))), (1 if side == 'L' else -1)*w/2)
            return self.seg(F(add(a, nb)), F(add(b, nb)), w, c0, c1, hide, **kw)

        def stroke(self, sk, w=None, c0=None, c1=None, hide='', libre=None, plat=None, cote=None):
            w = self.C.w if w is None else w
            if sk.closed or getattr(sk, 'ws', None) is not None:
                return Base.stroke(self, sk, w, c0, c1, hide)
            cA = self._cut(c0, sk.segs[0][1]); cB = self._cut(c1, sk.segs[-1][-1])
            tr = self._trait(list(sk.segs), w, cA, cB, hide, libre, plat, cote, False)
            self.skel += list(sk.segs)
            return tr

        def point(self, cx, cy, d):
            """Le point : un bout de trait sans longueur. Un trait droit vertical de largeur d, long de sa largeur
            évasée, libre à ses deux bouts : flancs creusés, coupes en creux — la coupe de tous les bouts de trait
            (règle 42 bis). Avec un évasement nul et sans creux, c'est un carré."""
            L_ = self.C.profil.bout(d)
            a, b = self.f((cx, cy-L_/2)), self.f((cx, cy+L_/2))
            self._trait([('L', a, b)], d, (a, (1.0, 0.0)), (b, (1.0, 0.0)), '', '01', None, None, True)
            self.skel.append(('L', a, b))
            return L_

    GlypheProfil.__name__ = 'Profil' + Base.__name__
    return GlypheProfil
