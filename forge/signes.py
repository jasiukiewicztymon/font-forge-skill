"""signes.py — la géométrie commune des signes & et @ : les angles où des droites sont tangentes à des ovales.

Une esperluette en un seul geste : la JAMBE part du pied (en bas à droite), monte vers la gauche et entre, tangente,
dans la BOUCLE du haut qu'elle parcourt dans le sens horaire ; elle en sort par la TRAVERSE, qui descend vers la gauche
(elle croise la jambe) et entre, tangente, dans la PANSE du bas, parcourue dans le sens anti-horaire jusqu'au BRAS.
Ces points de tangence ne se posent pas à l'œil : une droite presque tangente fait un coude, visible en gras. Ils se
cherchent sur le tracé même des ovales (`pen.super_arc`), par dichotomie : le même point exact à toutes les graisses.

    t1, t2, b1 = signes.esperluette(pied, boucle, panse, k)     # boucle et panse : (cx, cy, rx, ry) ; angles en degrés
    sk.move(*pied).arc(*boucle, t1, t2, k).arc(*panse, b1, fin, k).line(*bras)     # les droites se posent toutes seules
"""
from pen import super_arc, sub, unit, cross


def sur_ovale(o, k, a, sens):
    """Le point d'un ovale o = (cx, cy, rx, ry) à l'angle a (degrés), et la direction du tracé en ce point ;
    sens = +1 : anti-horaire, -1 : horaire."""
    Q = super_arc(o[0], o[1], o[2], o[3], k, a, a+sens*20.0)[0]
    return Q[0], unit(sub(Q[1], Q[0]))


def zero(f, lo, hi, n=50):
    """L'angle de [lo, hi] où f change de signe."""
    flo = f(lo) > 0
    if (f(hi) > 0) == flo: raise ValueError('signes.zero : pas de tangente dans cet intervalle (géométrie impossible)')
    for _ in range(n):
        m = 0.5*(lo+hi)
        if (f(m) > 0) == flo: lo = m
        else: hi = m
    return 0.5*(lo+hi)


def sur_rayon(o, k, d):
    """Le point de l'ovale o = (cx, cy, rx, ry) sur la demi-droite qui part de son centre dans la direction d (vers le
    haut à droite). Sert à poser le bout d'une barre SUR l'axe d'un anneau, dans la diagonale de son œil : un rond
    carré passe plus près ou plus loin de son centre qu'une ellipse, la formule de l'ellipse ne suffit pas."""
    c = (o[0], o[1])
    a = zero(lambda a_: cross(d, sub(sur_ovale(o, k, a_, 1)[0], c)), 0.5, 89.5)
    return sur_ovale(o, k, a, 1)[0]


def tangente_depuis(p, o, k, sens, lo, hi):
    """L'angle de l'ovale o, entre lo et hi, où la droite venue du point p arrive tangente (tracé dans le sens `sens`)."""
    def f(a):
        q, t = sur_ovale(o, k, a, sens)
        return cross(t, sub(q, p))
    return zero(f, lo, hi)


def tangente_commune(o1, s1, r1, o2, s2, r2, k, tours=24):
    """Les angles (a1 sur o1, a2 sur o2) de la droite tangente aux deux ovales : elle quitte o1 (parcouru dans le sens
    s1) dans l'intervalle r1 = (lo, hi) et entre dans o2 (sens s2) dans l'intervalle r2."""
    a2 = 0.5*(r2[0]+r2[1])
    for _ in range(tours):
        p2 = sur_ovale(o2, k, a2, s2)[0]
        a1 = tangente_depuis(p2, o1, k, s1, *r1)
        p1 = sur_ovale(o1, k, a1, s1)[0]
        a2 = tangente_depuis(p1, o2, k, s2, *r2)
    return a1, a2


def esperluette(pied, boucle, panse, k):
    """Les trois angles de l'esperluette en un geste : entrée dans la boucle (jambe tangente), sortie de la boucle et
    entrée dans la panse (traverse tangente aux deux). La boucle est parcourue en sens horaire (de t1 vers t2 < t1),
    la panse en sens anti-horaire (à partir de b1)."""
    t1 = tangente_depuis(pied, boucle, k, -1, 180.0, 270.0)
    t2, b1 = tangente_commune(boucle, -1, (-90.0, 0.0), panse, 1, (90.0, 180.0), k)
    return t1, t2, b1
