"""Les images des options de hauteur pour Calque (skill font-forge-signs) : hauteurs.py --viser sur la police livrée."""
import os, subprocess, sys
from PIL import Image
FORGE = '/home/user/font-forge-skill/forge'
TTF = FORGE + '/polices/v0.3-alpha/la-forge/claude-opus-5-5/Calque[slnt,wght].ttf'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'calque-q')
MATH = '+−=×÷±<>≤≥≈≠~'

def img(nom, lignes, viser=None, corps=84):
    p = os.path.join(OUT, nom + '.png')
    cmd = [sys.executable, 'hauteurs.py', TTF, f'--png={p}', f'--corps={corps}', '--lignes=' + '|'.join(lignes)]
    if viser: cmd.append(f'--viser={viser}')
    subprocess.run(cmd, cwd=FORGE, check=True, capture_output=True)
    return p

def pile(nom, parts):
    ims = [Image.open(p) for p in parts]; W = max(i.width for i in ims)
    out = Image.new('RGB', (W, sum(i.height for i in ims)), 'white'); y = 0
    for i in ims: out.paste(i, (0, y)); y += i.height
    p = os.path.join(OUT, nom + '.png'); out.save(p); return p

# Q1 — l'axe des signes mathématiques
L1 = ['2+2=4  x+y=z  a<b', 'A+B  1≤2  ±5  2×3']
img('q1-a', L1)                                        # actuel : 350, l'axe des chiffres
img('q1-c', L1, f'{MATH}@292')                         # près des minuscules : 55 % de x
pile('q1-d', [img('_q1-d1', ['x+y=z  a<b  a≈b'], f'{MATH}@292'), img('_q1-d2', ['2+2=4  A+B  1≤2'])])
# Q2 — les tirets
img('q2-a', ['a-b  a–b  a—b', '300–700  A-B  1-2'], '–—@x/2')
img('q2-b', ['a-b  a–b  a—b', '300–700  A-B  1-2'])  # actuel
pile('q2-c', [img('_q2-c1', ['a-b  a–b  a—b'], '–—@x/2'), img('_q2-c2', ['300–700  A-B  1-2'], '-–—@cap/2')])
# Q3 — le point médian
L3 = ['wght 300–700 · 7/7 tests · 0 alerte', 'Œuvre · Île   a·b']
img('q3-a', L3)                                        # actuel : 265, avec le trait d'union
img('q3-b', L3, '·@cap/2')                             # 350, vers 2/3 de x
# Q4 — les flèches
L4 = ['Paris → Lyon   a→b', 'A→B  1→2  ↑ ↓']
img('q4-a', L4)                                        # actuel : sur l'axe des signes
img('q4-b', L4, '←→↑↓@x/2')                            # à la hauteur du trait d'union
# Q5 — les parenthèses
L5 = ['(abc) [xy] {a}', '(ABC) [123] {A}']
img('q5-a', L5)
pile('q5-b', [img('_q5-b1', ['(abc) [xy] {a}']), img('_q5-b2', ['(ABC) [123] {A}'], '()[]{}@390')])
# Q6 — guillemets anglais et astérisque
img('q6-a', ['“abc” ‘a’ l’outil', '"A" *.json  note*'])   # actuel : haut sur la capitale ; * appel de note
img('q6-b', ['“abc” ‘a’ l’outil', '"A"'], '“”‘’’"\'^750')  # haut sur l'ascendante
img('q6-c', ['*.json  a*b  2*3'], '*@cap/2')              # astérisque centré comme un opérateur
for f in os.listdir(OUT):
    if f.startswith('_'): os.remove(os.path.join(OUT, f))
print(sorted(os.listdir(OUT)))
