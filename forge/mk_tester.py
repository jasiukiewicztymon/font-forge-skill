"""mk_tester.py — fabrique la page de test d'une famille à partir du gabarit (ici : Faste, un seul axe)."""
import json, base64, re, os, sys
import sheet as SH
P = json.load(open('faste.json'))
names = ['n', 'a', 's', 'S', 'M', 'R', 'two', 'five']
svg_in = SH.sheet(P, names, 400, 800, 0, 0.20, standalone=False, colw=262)
t = open('tester_tpl.html').read()
t = re.sub(r" 'Titre':'[^']*',", " 'Titre':'Haute couture',", t)
rep = [
 ('<title>Arpent — banc d\'essai</title>', '<title>Faste — banc d\'essai</title>'),
 ('font-weight:100 700;font-style:oblique 0deg 12deg;', 'font-weight:300 800;'),
 (',"slnt" var(--sl)', ''), (',"slnt" 0}', '}'),
 ('"Arpent"', '"Faste"'),
 ('<h1>Arpent</h1>', '<h1>Faste</h1>'),
 ("Banc d'essai · linéale géométrique à trait constant · graisse 100–700 · pente 0–12° · 139 glyphes (latin de base + français)",
  "Banc d'essai · sérif à fort contraste sur un squelette de linéale grotesque · graisse 300–800 · 142 glyphes (latin de base + français)"),
 ('<input id="w" type="range" min="100" max="700" step="1" value="400">', '<input id="w" type="range" min="300" max="800" step="1" value="400">'),
 ('  <div class="ctl"><label>Pente <b id="vp">0°</b></label><input id="p" type="range" min="0" max="12" step="0.5" value="0"></div>\n', ''),
 ('<span>Graisses et pentes</span>', '<span>Graisses</span>'), ('<span>graisse et pente courantes</span>', '<span>graisse courante</span>'),
 ("const NAMES={100:'Thin',200:'ExtraLight',300:'Light',400:'Regular',500:'Medium',600:'SemiBold',700:'Bold'};", "const NAMES={300:'Light',400:'Regular',500:'Medium',600:'SemiBold',700:'Bold',800:'ExtraBold'};"),
 ("function setP(v){$('p').value=v;root.style.setProperty('--sl',-v);$('vp').textContent=(+v).toFixed(1).replace('.0','')+'°'}\n$('p').oninput=e=>setP(e.target.value);\n", ''),
 ("const v=Math.round(400+300*Math.sin((now-t0)/1100));setW(v);setP((6+6*Math.sin((now-t0)/1700)).toFixed(1));", "const v=Math.round(550+250*Math.sin((now-t0)/1100));setW(v);"),
 ("[[100,0],[250,0],[400,0],[550,0],[700,0],[100,12],[400,12],[700,12]].forEach(([w,p])=>{const d=document.createElement('div');d.style.fontVariationSettings='\"wght\" '+w+',\"slnt\" '+(-p);",
  "[[300,0],[400,0],[500,0],[600,0],[700,0],[800,0]].forEach(([w,p])=>{const d=document.createElement('div');d.style.fontVariationSettings='\"wght\" '+w;"),
 ("setW(400);setP(0);setS(72);setL(1.15);sync();", "setW(400);setS(96);setL(1.1);sync();"),
 ('<span>repères → squelette → traits → lettre</span>', '<span>repères → squelette → pleins et déliés → lettre</span>'),
 ('--sz:72px;--lh:1.15', '--sz:96px;--lh:1.1'),
 ('value="72"></div>', 'value="96"></div>'), ('<b id="vs">72 px</b>', '<b id="vs">96 px</b>'),
 ('value="1.15"></div>', 'value="1.1"></div>'),
]
for a, b in rep:
    assert a in t, a[:70]
    t = t.replace(a, b)
t = re.sub(r"'Paragraphe':'[^']*'", "'Paragraphe':'Chaque lettre est une suite de traits. La plume a deux largeurs : le plein pour ce qui descend, le délié pour ce qui monte et pour les horizontales. Une panse est un ovale dans un ovale. Les empattements sont des déliés posés sur les repères ; les gouttes avalent le bout des traits. La graisse ne change que le plein : les déliés restent fins, les lettres s’élargissent.'", t)
assert 'slnt' not in t and 'setP(' not in t and 'Arpent' not in t
w2 = base64.b64encode(open('out_faste/Faste[wght].woff2', 'rb').read()).decode()
t = t.replace('__WOFF2__', w2).replace('__PLANCHE__', svg_in)
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tester_faste'); os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w').write(t)
print(len(t))
