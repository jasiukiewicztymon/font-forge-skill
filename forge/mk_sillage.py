"""mk_sillage.py — fabrique la page de test de Sillage (deux polices : Titre + Texte) à partir de sillage_tpl.html.

    python3 mk_sillage.py [dossier_sortie] [image_comparaison.png]

L'image de comparaison (base en gris, Sillage en noir) vient de :
    python3 analyse.py REF.ttf --cote sillage-texte.json comparaison.png "aegsntRGS256"
Si elle n'existe pas, la page est fabriquée sans ce bloc.
"""
import json, base64, os, re, sys
import sheet as SH

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tester_sillage')
cote = sys.argv[2] if len(sys.argv) > 2 else '/tmp/cote_page_s.png'
P = json.load(open('sillage-titre.json'))
svg = SH.sheet(P, ['n', 'a', 'e', 's', 'R', 'G', 'five', 'six'], 500, 800, 12, 0.19, standalone=False, colw=262)
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
t = open('sillage_tpl.html').read()
if not os.path.exists(cote):
    t = re.sub(r'<!--COTE-->.*?<!--/COTE-->\n', '', t, flags=re.S)
for key, val in (('__WOFF2_TEXTE__', b64('out_sillage/Sillage Texte[wght].woff2')),
                 ('__WOFF2_TITRE__', b64('out_sillage/Sillage Titre[slnt,wght].woff2')),
                 ('__COTE__', b64(cote) if os.path.exists(cote) else ''), ('__PLANCHE__', svg)):
    if key == '__COTE__' and key not in t: continue
    assert key in t, key
    t = t.replace(key, val)
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w').write(t)
print(len(t), 'octets ->', os.path.join(out, 'index.html'))
