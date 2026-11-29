"""mk_duo.py — fabrique la page d'essai commune d'Encre et de Roseau à partir de duo_tpl.html.

    python3 mk_duo.py [dossier_sortie]
"""
import json, base64, os, sys

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tester_duo')
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
t = open('duo_tpl.html', encoding='utf-8').read()
for fam, key in (('encre', 'ENCRE'), ('roseau', 'ROSEAU')):
    P = json.load(open(fam+'.json')); ws = sorted(int(w) for w in P['weights'])
    t = t.replace('__WOFF2_%s__' % key, b64('out_%s/%s[wght].woff2' % (fam, P['family'])))
    t = t.replace('__%s_MIN__' % key, str(ws[0])).replace('__%s_MAX__' % key, str(ws[-1]))
assert '__' not in t.replace('__proto__', ''), 'gabarit : une clé est restée'
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(t)
print(len(t)//1024, 'ko ->', os.path.join(out, 'index.html'))
