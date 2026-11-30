"""trame.py — les recettes de TRAME, la base « modulaire » : chaque lettre est un dessin en cases sur une grille.

Une recette est un dessin, une ligne par rang de la grille, du haut vers le bas : « # » une case pleine (elle reçoit
un module), « . » une case vide. `bas` est le rang de la dernière ligne (0 : posée sur la ligne de base ; -2 : au fond
des descendantes ; 6 et 8 : les accents). Le moteur (modulaire.py) pose les modules, règle la chasse et le crénage en
cases entières, et refait sur la grille les contrôles qui supposent un trait.

LA GRILLE DE TRAME, et pourquoi
  hauteur d'x    5 rangs   le moins qu'il faut pour trois horizontales séparées par deux blancs d'une case (a e s g) ;
                           pair, la barre du e ne serait plus au milieu.
  capitales      7 rangs   trois horizontales et deux blancs de deux cases (B E S 3 8) ; la barre du H, du B et du E est
                           au milieu exact ; 7/5 = 1,4 : la proportion d'une linéale (hauteur d'x à 71 % de la capitale).
  ascendantes    8 rangs   un rang de plus que les capitales : b d h k l dépassent les capitales (l ≠ I), et les accents
                           des minuscules (rangs 6 et 7) finissent sur la ligne des ascendantes.
  descendantes   2 rangs   un crochet (g j y) : une case de descente, une case de retour.
  accents        un rang vide au-dessus de la lettre, puis l'accent sur deux rangs (rangs 6-7 en minuscule, 8-9 en capitale) :
                 un aigu, un grave, un circonflexe à deux rangs se lisent ; collés à la lettre, ils se souderaient en gras.
  Avec une cellule de 90 u : x 450, capitales 630, ascendantes 720, descendantes -180, accents des capitales jusqu'à 900.

LA CHARTE (règles 42 et 42 bis) : une décision, toutes les lettres, signes compris.
  1. Un seul module, partout : lettres, chiffres, ponctuation, accents, signes. Le point EST un module, le trait du +
     et le fût du H sont faits du même module (contrôle GRILLE).
  2. Les ronds : un anneau dont on retire le module de chaque coin — un biseau d'une case (o O 0 b d p q a e g s C G S
     2 3 5 6 8 9 @ & et les parenthèses). Le côté qui touche un fût reste carré (b d p q n h m u).
  3. Les diagonales : un escalier à 45°, une case par rang, toujours. Ce qui doit être plus raide se fait droit puis à
     45° (v w y V W A X Y 7, la pointe de l'accent circonflexe) : jamais de marches de longueurs différentes.
  4. Les courbes ouvertes finissent à plat, au bout du plat de l'anneau, juste avant le biseau (c e s a g j C G J S 2 3
     5 6 9 €) : un retour d'une case fermerait les minuscules, qui n'ont que cinq rangs.
  5. Les crochets (f t j l à pied) : le biseau, puis une case à plat.
  6. Les accents ont deux cases (aigu, grave), trois (circonflexe), deux séparées (tréma) ; la cédille est une virgule
     accrochée sous la lettre. Le point du i, du j et du tréma sont sur le même rang.
  7. Les signes des chiffres sont centrés sur le rang du milieu des capitales (+ − = × / – — - #) ; le trait d'union
     collé à une minuscule descend au milieu des minuscules (hyphen.bdc, APRES).
  8. Le zéro a une colonne de moins que le O (4 contre 5) : sur un panneau ou un écran, 0 et O ne se confondent pas.
"""
import variantes
from glyphs import COMPOSITES  # noqa (build.py lit la liste ici)
from modulaire import Ctx, approche, crenage, controles, REMPLACES  # noqa (build.py et check.py les trouvent ici)

# Le trait d'union se règle sur ce qu'il suit (build.APRES) : après une minuscule, au milieu des minuscules.
APRES = [('hyphen', 'a b c d e f g h i j k l m n o p q r s t u v w x y z oe', 'hyphen.bdc')]

# Variantes de lettres (python3 aide.py variantes <style>.json) : la PREMIÈRE forme est celle par défaut.
VARIANTES = {
    'a': {'deux-etages': "une tête à plat, une petite panse en bas (le haut de l'anneau du o, puis la panse)",
          'un-etage': "l'anneau et le fût du q, arrêtés à la hauteur d'x"},
    'g': {'simple': "l'anneau et le fût du q, qui finit sous la ligne par le bas de l'anneau",
          'deux-etages': "un œil à oreille plate sur la hauteur d'x, un lien à gauche, une boucle fermée sous la ligne"},
    'y': {'queue-droite': "le v, dont la branche droite continue à 45° sous la ligne",
          'queue-courbe': "le u, dont le fût finit sous la ligne par le bas de l'anneau (le crochet du g)"},
    'l': {'droit': "un fût nu", 'pied': "le fût finit par le crochet du t : un biseau, une case à plat"},
    'I': {'baton': "un fût nu", 'empattements': "le fût entre deux barres de trois cases"},
    '0': {'plein': "l'anneau du O", 'barre': "l'anneau traversé à 45°, de coin à coin de l'œil",
          'pointe': "l'anneau avec un module au centre"},
    '7': {'simple': "une barre, un biseau à 45°, puis un fût droit", 'barre': "le fût porte une barre de trois cases au milieu"},
    't': {'crochet': "le fût finit par un biseau et une case à plat", 'droit': "un fût droit jusqu'à la ligne : une croix"},
    'R': {'jambe-droite': "la jambe part de la panse à 45°", 'jambe-courbe': "la panse se referme, la jambe descend droit"},
    '4': {'ferme': "la diagonale rejoint le haut du fût", 'ouvert': "la diagonale descend seule ; le fût, plus court, ne la touche pas"},
    '1': {'drapeau': "un fût et un drapeau à 45°", 'pied': "le fût et le drapeau, posés sur une barre"},
}


def build_glyphs(C):
    G = C.glyph
    var = variantes.acces(C.P, VARIANTES, __name__)          # var('a') -> la forme choisie par le style

    # ======================================================================== BAS DE CASSE (x : rangs 0 à 4)
    if var('a') == 'un-etage':
        G('a', 0x61, """
            .####
            #...#
            #...#
            #...#
            .####""")
    else:
        G('a', 0x61, """
            .###.
            ....#
            .####
            #...#
            .####""")
    G('b', 0x62, """
        #....
        #....
        #....
        ####.
        #...#
        #...#
        #...#
        ####.""")
    G('c', 0x63, """
        .###
        #...
        #...
        #...
        .###""")
    G('d', 0x64, """
        ....#
        ....#
        ....#
        .####
        #...#
        #...#
        #...#
        .####""")
    G('e', 0x65, """
        .###.
        #...#
        #####
        #....
        .###.""")
    G('f', 0x66, """
        ..##
        .#..
        .#..
        ####
        .#..
        .#..
        .#..
        .#..""", ancre=1)
    if var('g') == 'deux-etages':
        G('g', 0x67, """
            .####
            #..#.
            .##..
            #....
            .####
            #...#
            .###.""", bas=-2)
    else:
        G('g', 0x67, """
            .####
            #...#
            #...#
            #...#
            .####
            ....#
            .###.""", bas=-2)
    G('h', 0x68, """
        #....
        #....
        #....
        ####.
        #...#
        #...#
        #...#
        #...#""")
    G('i', 0x69, """
        #
        .
        #
        #
        #
        #
        #""")
    G('dotlessi', 0x131, """
        #
        #
        #
        #
        #""")
    G('j', 0x6A, """
        ..#
        ...
        ..#
        ..#
        ..#
        ..#
        ..#
        ..#
        ##.""", bas=-2, ancre=2, debord=2)          # le crochet passe sous la lettre d'avant
    G('k', 0x6B, """
        #...
        #...
        #...
        #..#
        #.#.
        ##..
        #.#.
        #..#""")
    if var('l') == 'pied':
        G('l', 0x6C, """
            #..
            #..
            #..
            #..
            #..
            #..
            #..
            .##""", ancre=0)
    else:
        G('l', 0x6C, """
            #
            #
            #
            #
            #
            #
            #
            #""")
    G('m', 0x6D, """
        ######.
        #..#..#
        #..#..#
        #..#..#
        #..#..#""")
    G('n', 0x6E, """
        ####.
        #...#
        #...#
        #...#
        #...#""")
    G('o', 0x6F, """
        .###.
        #...#
        #...#
        #...#
        .###.""")
    G('p', 0x70, """
        ####.
        #...#
        #...#
        #...#
        ####.
        #....
        #....""", bas=-2)
    G('q', 0x71, """
        .####
        #...#
        #...#
        #...#
        .####
        ....#
        ....#""", bas=-2)
    G('r', 0x72, """
        ####
        #...
        #...
        #...
        #...""")
    G('s', 0x73, """
        .###.
        #....
        .###.
        ....#
        .###.""")
    if var('t') == 'droit':
        G('t', 0x74, """
            .#.
            .#.
            ###
            .#.
            .#.
            .#.
            .#.""")
    else:
        G('t', 0x74, """
            .#..
            .#..
            ####
            .#..
            .#..
            .#..
            ..##""", ancre=1)
    G('u', 0x75, """
        #...#
        #...#
        #...#
        #...#
        .####""")
    G('v', 0x76, """
        #...#
        #...#
        #...#
        .#.#.
        ..#..""")
    G('w', 0x77, """
        #.....#
        #.....#
        #..#..#
        #.#.#.#
        .#...#.""")
    G('x', 0x78, """
        #...#
        .#.#.
        ..#..
        .#.#.
        #...#""")
    if var('y') == 'queue-courbe':
        G('y', 0x79, """
            #...#
            #...#
            #...#
            #...#
            .####
            ....#
            .###.""", bas=-2)
    else:
        G('y', 0x79, """
            #...#
            #...#
            #...#
            .#.#.
            ..#..
            .#...
            #....""", bas=-2)
    G('z', 0x7A, """
        #####
        ...#.
        ..#..
        .#...
        #####""")
    G('oe', 0x153, """
        .###.###.
        #...#...#
        #...#####
        #...#....
        .###.###.""")

    # ======================================================================== CAPITALES (rangs 0 à 6)
    G('A', 0x41, """
        ..#..
        .#.#.
        #...#
        #...#
        #####
        #...#
        #...#""")
    G('B', 0x42, """
        ####.
        #...#
        #...#
        ####.
        #...#
        #...#
        ####.""")
    G('C', 0x43, """
        .###
        #...
        #...
        #...
        #...
        #...
        .###""")
    G('D', 0x44, """
        ####.
        #...#
        #...#
        #...#
        #...#
        #...#
        ####.""")
    G('E', 0x45, """
        #####
        #....
        #....
        ####.
        #....
        #....
        #####""")
    G('F', 0x46, """
        #####
        #....
        #....
        ####.
        #....
        #....
        #....""")
    G('G', 0x47, """
        .###.
        #....
        #....
        #.###
        #...#
        #...#
        .###.""")
    G('H', 0x48, """
        #...#
        #...#
        #...#
        #####
        #...#
        #...#
        #...#""")
    if var('I') == 'empattements':
        G('I', 0x49, """
            ###
            .#.
            .#.
            .#.
            .#.
            .#.
            ###""")
    else:
        G('I', 0x49, """
            #
            #
            #
            #
            #
            #
            #""")
    G('J', 0x4A, """
        ....#
        ....#
        ....#
        ....#
        ....#
        ....#
        .###.""")
    G('K', 0x4B, """
        #...#
        #..#.
        #.#..
        ##...
        #.#..
        #..#.
        #...#""")
    G('L', 0x4C, """
        #...
        #...
        #...
        #...
        #...
        #...
        ####""")
    G('M', 0x4D, """
        #.....#
        ##...##
        #.#.#.#
        #..#..#
        #.....#
        #.....#
        #.....#""")
    G('N', 0x4E, """
        #...#
        #...#
        ##..#
        #.#.#
        #..##
        #...#
        #...#""")
    G('O', 0x4F, """
        .###.
        #...#
        #...#
        #...#
        #...#
        #...#
        .###.""")
    G('P', 0x50, """
        ####.
        #...#
        #...#
        ####.
        #....
        #....
        #....""")
    G('Q', 0x51, """
        .###.
        #...#
        #...#
        #...#
        #.#.#
        #..#.
        .##.#""")
    if var('R') == 'jambe-courbe':
        G('R', 0x52, """
            ####.
            #...#
            #...#
            ####.
            #...#
            #...#
            #...#""")
    else:
        G('R', 0x52, """
            ####.
            #...#
            #...#
            ####.
            #.#..
            #..#.
            #...#""")
    G('S', 0x53, """
        .###.
        #....
        #....
        .###.
        ....#
        ....#
        .###.""")
    G('T', 0x54, """
        #####
        ..#..
        ..#..
        ..#..
        ..#..
        ..#..
        ..#..""")
    G('U', 0x55, """
        #...#
        #...#
        #...#
        #...#
        #...#
        #...#
        .###.""")
    G('V', 0x56, """
        #...#
        #...#
        #...#
        #...#
        #...#
        .#.#.
        ..#..""")
    G('W', 0x57, """
        #.....#
        #.....#
        #.....#
        #..#..#
        #..#..#
        #.#.#.#
        .#...#.""")
    G('X', 0x58, """
        #...#
        #...#
        .#.#.
        ..#..
        .#.#.
        #...#
        #...#""")
    G('Y', 0x59, """
        #...#
        #...#
        .#.#.
        ..#..
        ..#..
        ..#..
        ..#..""")
    G('Z', 0x5A, """
        #####
        ....#
        ...#.
        ..#..
        .#...
        #....
        #####""")
    G('OE', 0x152, """
        .#######
        #...#...
        #...#...
        #...###.
        #...#...
        #...#...
        .#######""")

    # ======================================================================== CHIFFRES (rangs 0 à 6)
    if var('0') == 'barre':
        G('zero', 0x30, """
            .###.
            #...#
            #..##
            #.#.#
            ##..#
            #...#
            .###.""")
    elif var('0') == 'pointe':
        G('zero', 0x30, """
            .###.
            #...#
            #...#
            #.#.#
            #...#
            #...#
            .###.""")
    else:
        # le zéro plein a une colonne de moins que le O : 0 et O ne se confondent pas dans un horaire ou un code
        G('zero', 0x30, """
            .##.
            #..#
            #..#
            #..#
            #..#
            #..#
            .##.""")
    if var('1') == 'pied':
        G('one', 0x31, """
            ..#..
            .##..
            #.#..
            ..#..
            ..#..
            ..#..
            #####""")
    else:
        G('one', 0x31, """
            ..#
            .##
            #.#
            ..#
            ..#
            ..#
            ..#""")
    G('two', 0x32, """
        .###.
        ....#
        ....#
        ...#.
        ..#..
        .#...
        #####""")
    G('three', 0x33, """
        .###.
        ....#
        ....#
        ..##.
        ....#
        ....#
        .###.""")
    if var('4') == 'ouvert':
        G('four', 0x34, """
            ..#..
            .#...
            #..#.
            #..#.
            #####
            ...#.
            ...#.""")
    else:
        G('four', 0x34, """
            ...#.
            ..##.
            .#.#.
            #..#.
            #####
            ...#.
            ...#.""")
    G('five', 0x35, """
        #####
        #....
        #....
        ####.
        ....#
        ....#
        .###.""")
    G('six', 0x36, """
        .###.
        #....
        #....
        ####.
        #...#
        #...#
        .###.""")
    if var('7') == 'barre':
        G('seven', 0x37, """
            #####
            ....#
            ...#.
            .###.
            ..#..
            ..#..
            ..#..""")
    else:
        G('seven', 0x37, """
            #####
            ....#
            ...#.
            ..#..
            ..#..
            ..#..
            ..#..""")
    G('eight', 0x38, """
        .###.
        #...#
        #...#
        .###.
        #...#
        #...#
        .###.""")
    G('nine', 0x39, """
        .###.
        #...#
        #...#
        .####
        ....#
        ....#
        .###.""")
    G('Euro', 0x20AC, """
        ..###
        .#...
        ####.
        .#...
        ####.
        .#...
        ..###""", casse='fig')                                   # un signe des prix, rangé avec les chiffres (comme dans les autres bases)

    # ======================================================================== PONCTUATION ET SIGNES
    # Le point est UN module ; la virgule est ce point et une case à 45° vers le bas (les guillemets la reprennent).
    G('period', 0x2E, "#")
    G('comma', 0x2C, """
        .#
        #.""", bas=-1)
    G('colon', 0x3A, """
        #
        .
        .
        .
        #""")
    G('semicolon', 0x3B, """
        .#
        ..
        ..
        ..
        .#
        #.""", bas=-1)
    G('exclam', 0x21, """
        #
        #
        #
        #
        #
        .
        #""")
    G('question', 0x3F, """
        .###.
        ....#
        ....#
        ...#.
        ..#..
        .....
        ..#..""")
    G('quotesingle', 0x27, """
        #
        #""", bas=5)
    G('quotedbl', 0x22, """
        #.#
        #.#""", bas=5)
    G('quoteright', 0x2019, """
        .#
        #.""", bas=5)
    G('quoteleft', 0x2018, """
        #.
        .#""", bas=5)
    G('quotedblright', 0x201D, """
        .#..#
        #..#.""", bas=5)
    G('quotedblleft', 0x201C, """
        #..#.
        .#..#""", bas=5)
    G('guillemotleft', 0xAB, """
        .#..#
        #..#.
        .#..#""", bas=1)
    G('guillemotright', 0xBB, """
        #..#.
        .#..#
        #..#.""", bas=1)
    G('periodcentered', 0xB7, "#", bas=2)
    G('degree', 0xB0, """
        .#.
        #.#
        .#.""", bas=4)
    # Les signes des chiffres : centrés sur le rang 3, le milieu des capitales (règle 27).
    G('hyphen', 0x2D, "###", bas=3)
    G('hyphen.bdc', None, "###", bas=2)
    G('endash', 0x2013, "#####", bas=3)
    G('emdash', 0x2014, "##########", bas=3)
    G('minus', 0x2212, "#####", bas=3)
    G('plus', 0x2B, """
        ..#..
        ..#..
        #####
        ..#..
        ..#..""", bas=1)
    G('equal', 0x3D, """
        #####
        .....
        #####""", bas=2)
    G('multiply', 0xD7, """
        #...#
        .#.#.
        ..#..
        .#.#.
        #...#""", bas=1)
    G('slash', 0x2F, """
        ....#
        ...#.
        ..#..
        .#...
        #....""", bas=1)
    G('parenleft', 0x28, """
        .#
        #.
        #.
        #.
        #.
        #.
        #.
        #.
        .#""", bas=-1)
    G('parenright', 0x29, """
        #.
        .#
        .#
        .#
        .#
        .#
        .#
        .#
        #.""", bas=-1)
    G('numbersign', 0x23, """
        .#.#.
        .#.#.
        #####
        .#.#.
        #####
        .#.#.
        .#.#.""")
    # % : deux petits zéros (l'anneau du o, réduit à un losange de trois cases) et la barre oblique à 45°, qui passe
    # entre eux sans les toucher (une case vide partout, coins compris).
    G('percent', 0x25, """
        .#....#
        #.#..#.
        .#..#..
        ...#...
        ..#..#.
        .#..#.#
        #....#.""")
    G('at', 0x40, """
        .###.
        #...#
        #.###
        #.#.#
        #.###
        #....
        .####""")
    G('ampersand', 0x26, """
        .##..
        #..#.
        #.#..
        .#...
        #.#.#
        #..#.
        .##.#""")

    # ======================================================================== ACCENTS
    # Minuscules : un rang vide au-dessus de la hauteur d'x, l'accent aux rangs 6 et 7. Capitales : rangs 8 et 9.
    # L'ancre est la colonne de l'accent qui se pose sur la colonne du milieu de la lettre.
    for sfx, b, code in (('', 6, True), ('.case', 8, False)):
        G('acute'+sfx, 0xB4 if code else None, """
            .#
            #.""", bas=b, casse='mark', ancre=0)
        G('grave'+sfx, 0x60 if code else None, """
            #.
            .#""", bas=b, casse='mark', ancre=1)
        G('circumflex'+sfx, 0x2C6 if code else None, """
            .#.
            #.#""", bas=b, casse='mark', ancre=1)
        G('dieresis'+sfx, 0xA8 if code else None, "#.#", bas=b, casse='mark', ancre=1)
    G('cedilla', 0xB8, """
        .#
        #.""", bas=-2, casse='mark', ancre=1)

    g = G('space', [0x20, 0xA0]); g.width = 3*C.cw           # trois cases : avec les demi-cases des lettres, quatre de blanc
    G('.notdef', None, """
        #####
        #...#
        #...#
        #...#
        #...#
        #...#
        #####""", casse='uc')
    return C.glyphs
