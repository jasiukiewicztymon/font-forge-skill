# Planche des trois directions pour Maison Vérel : appelle nuancier.planche (sans le modifier)
# pour que chaque direction sur mesure porte sa ligne « à dessiner ensuite ».
# À lancer depuis forge/ : python3 out_cadrage/essais/directions_verel.py
import os, sys
sys.path.insert(0, os.getcwd())
import nuancier
ds = [
    ('didone-parisienne', "Paris, les Didot : contraste extrême, axe vertical, hauteur d'x basse", 'serif',
     {'hair0': 8, 'hair_k': 0.0, 'stress': 0.0, 'xh': 440, 'ball0': 16, 'ball_k': 0.55},
     "gouttes en larme (a c f g j r s y, C G J S, 2 3 5 6 9) ; points et accents en larme (l'É du logo) ; capitales amples"),
    ('lineale-couture', "linéale légère, ronds parfaits, espacement généreux", 'sans',
     {'squareness': 0.5523, 'xh': 440, 'default_wght': 250, 'spacing': 1.12},
     "capitales aux proportions romaines (O C D G Q pleins, E F L S étroits) ; pointes aiguës (A M N V W) ; contraste léger"),
    ('art-deco-1925', "l'âge d'or des flacons : pleins verticaux, déliés horizontaux, hauteur d'x très basse", 'calame',
     {'nib_angle': 10, 'nib_flat': 0.15, 'xh': 420},
     "barres hautes (A E F H B P R) ; O et ronds parfaits ; fins coupées à l'horizontale ; capitales étroites contre rondes pleines"),
]
nuancier.planche('out_cadrage/directions.png', 'MAISON VÉREL  Maison Vérel · Eau de Parfum', ds)
