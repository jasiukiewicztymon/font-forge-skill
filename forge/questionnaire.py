"""questionnaire.py — un tour de questions dans une PAGE : images, choix cliquables, champ libre (skill generate-font).

    python3 questionnaire.py questions.json sortie.html [--artefact]

--artefact : la page sans son squelette (<html>, <head>, <body>) et sans le bouton de téléchargement, prête à être
publiée comme artefact (le visualiseur ajoute le squelette et bloque les téléchargements).

Répondre à des questions sur des formes est plus simple en cliquant sur une image qu'en recopiant « Q3 : b, f… » :
la page montre chaque question avec son image, ses réponses proposées (avec leur image si elles en ont) et un champ
« ou dis-le avec tes mots », puis rassemble les réponses en un texte à copier (ou à télécharger) et à renvoyer. Elle
est autonome (images incluses, aucun script extérieur) : on l'envoie comme fichier ou on la publie comme page.

Le JSON (les chemins d'images sont relatifs au fichier JSON) :

    {"titre": "Maison Vérel — tour 2", "intro": "Ce que j'ai compris… (facultatif)",
     "questions": [
       {"id": "Q1", "titre": "Les facettes du cristal", "texte": "Tu as dit « quelques facettes discrètes »…",
        "image": "images/t2-q1-facettes.png",
        "choix": [{"id": "0", "label": "sans facette", "detail": "la courbe lisse"},
                  {"id": "2", "label": "franc", "detail": "des pans qu'on compte", "image": "images/q1-2.png"}],
        "plusieurs": false,
        "libre": "Ou décris ce que tu vois"}]}

Une question sans "choix" est une question ouverte (seulement le champ libre) : c'est la forme du tour 1.
Une entrée {"section": "titre", "texte": "…"} pose un intertitre (plusieurs modèles dans une même page).
"""
import base64, html, json, mimetypes, os, sys

MIME = {'.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.svg': 'image/svg+xml'}


def _img(base, chemin):
    if not chemin: return ''
    p = chemin if os.path.isabs(chemin) else os.path.join(base, chemin)
    if not os.path.exists(p): sys.exit(f"image introuvable : {p}")
    m = MIME.get(os.path.splitext(p)[1].lower()) or mimetypes.guess_type(p)[0] or 'application/octet-stream'
    return f"data:{m};base64,{base64.b64encode(open(p, 'rb').read()).decode()}"


def page(Q, base, artefact=False):
    e = lambda s: html.escape(str(s or ''))
    blocs = []
    for i, q in enumerate(Q['questions']):
        if q.get('section'):                                  # un intertitre (plusieurs auteurs dans une page)
            blocs.append(f'<h2 class="section">{e(q["section"])}</h2>'
                         + (f'<p class="texte">{e(q["texte"])}</p>' if q.get('texte') else ''))
            continue
        qid = q.get('id') or f"Q{i+1}"
        typ = 'checkbox' if q.get('plusieurs') else 'radio'
        im = _img(base, q.get('image'))
        choix = ''.join(
            f'<label class="choix"><input type="{typ}" name="{e(qid)}" value="{e(c.get("id", c.get("label")))}" '
            f'data-label="{e(c.get("label", c.get("id")))}">'
            + (f'<img src="{_img(base, c["image"])}" alt="">' if c.get('image') else '')
            + f'<span class="cid">{e(c.get("id", ""))}</span><span class="clab">{e(c.get("label", ""))}</span>'
            + (f'<span class="cdet">{e(c["detail"])}</span>' if c.get('detail') else '') + '</label>'
            for c in q.get('choix', []))
        blocs.append(
            f'<section class="q" data-id="{e(qid)}" data-titre="{e(q.get("titre", ""))}">'
            f'<h2><span class="qid">{e(qid)}</span> {e(q.get("titre", ""))}</h2>'
            + (f'<p class="texte">{e(q["texte"])}</p>' if q.get('texte') else '')
            + (f'<figure><img src="{im}" alt="{e(q.get("titre", ""))}" class="zoom"></figure>' if im else '')
            + (f'<div class="choix-liste">{choix}</div>' if choix else '')
            + f'<textarea name="{e(qid)}-libre" rows="{2 if choix else 4}" placeholder="{e(q.get("libre", "Dis-le avec tes mots"))}"></textarea>'
            '</section>')
    titre = e(Q.get('titre', 'Questions'))
    h = TPL
    if artefact:
        h = h.replace('<button class="second" id="telecharger">Télécharger (.txt)</button>', '')
        h = h.replace(TELE, '')
        h = h.split('<title>', 1)[1]
        h = '<title>' + h.replace('</head>\n<body>', '', 1).replace('</body></html>', '')
        h = h.replace('</title>', '</title>\n<meta name="claude:viewport-fit-sides" content="cover">', 1)
        h = h.replace('<title>__TITRE__</title>', f"<title>{e(Q.get('nom', Q.get('titre', 'Questions')))}</title>", 1)
    return h.replace('__TITRE__', titre).replace('__INTRO__', f'<p class="intro">{e(Q["intro"])}</p>' if Q.get('intro') else '') \
              .replace('__BLOCS__', '\n'.join(blocs)).replace('__CLE__', e(Q.get('titre', 'questions')))


TELE = "document.getElementById('telecharger').onclick = () => {\n  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([texte()], {type:'text/plain;charset=utf-8'})); a.download = 'reponses.txt'; a.click();\n};\n"

TPL = r"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITRE__</title>
<style>
:root{--fond:#f6f4ef;--carte:#fff;--encre:#1b1b1b;--doux:#6b6b6b;--trait:#e2ded6;--accent:#8a5a2b;--choisi:#f3e8dc}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--fond:#151514;--carte:#1e1e1c;--encre:#ecebe7;--doux:#a3a19b;--trait:#34322f;--accent:#d9a46c;--choisi:#2d2620;color-scheme:dark}}
:root[data-theme="dark"]{--fond:#151514;--carte:#1e1e1c;--encre:#ecebe7;--doux:#a3a19b;--trait:#34322f;--accent:#d9a46c;--choisi:#2d2620;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--fond);color:var(--encre);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:980px;margin:0 auto;padding-block:24px 160px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
h1{font-size:26px;margin:8px 0 4px}
.intro{color:var(--doux);white-space:pre-line}
.section{font-size:22px;margin:40px 0 4px;padding-top:18px;border-top:2px solid var(--accent)}
.q{background:var(--carte);border:1px solid var(--trait);border-radius:14px;padding:18px 18px 14px;margin:18px 0}
.q h2{font-size:19px;margin:0 0 6px}
.qid{color:var(--accent);font-weight:700;margin-right:4px}
.texte{margin:0 0 10px;white-space:pre-line}
figure{margin:8px 0 12px}
figure img{width:100%;height:auto;border-radius:8px;border:1px solid var(--trait);background:#fff;cursor:zoom-in}
.choix-liste{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:10px;margin:6px 0 10px}
.choix{display:flex;flex-direction:column;gap:3px;border:1px solid var(--trait);border-radius:10px;padding:10px;cursor:pointer;background:var(--carte)}
.choix:hover{border-color:var(--accent)}
.choix:has(input:checked){border-color:var(--accent);background:var(--choisi);box-shadow:0 0 0 2px var(--accent) inset}
.choix input{position:absolute;opacity:0;pointer-events:none}
.choix img{width:100%;height:auto;border-radius:6px;background:#fff}
.cid{font-weight:700;color:var(--accent)}
.clab{font-weight:600}
.cdet{color:var(--doux);font-size:14px}
textarea{width:100%;border:1px solid var(--trait);border-radius:10px;padding:10px;font:inherit;background:var(--fond);color:var(--encre);resize:vertical}
.barre{position:fixed;left:0;right:0;bottom:0;background:var(--carte);border-top:1px solid var(--trait);padding-block:10px calc(10px + env(safe-area-inset-bottom,0px));padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
.barre div{max-width:980px;margin:0 auto;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
button:focus-visible,.choix:focus-within,textarea:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
button{font:inherit;border:0;border-radius:10px;padding:10px 16px;background:var(--accent);color:#fff;cursor:pointer}
button.second{background:transparent;color:var(--accent);border:1px solid var(--accent)}
#etat{color:var(--doux);font-size:14px}
#apercu{white-space:pre-wrap;background:var(--carte);border:1px dashed var(--trait);border-radius:10px;padding:12px;font-size:14px}
.zoomfond{position:fixed;inset:0;background:rgba(0,0,0,.85);display:none;align-items:center;justify-content:center;padding:16px;z-index:9}
.zoomfond img{max-width:100%;max-height:100%;background:#fff}
</style></head>
<body><main>
<h1>__TITRE__</h1>
__INTRO__
__BLOCS__
<h2 style="font-size:17px;margin-top:28px">Tes réponses, telles qu'elles seront envoyées</h2>
<div id="apercu"></div>
</main>
<div class="barre"><div><button id="copier">Copier mes réponses</button><button class="second" id="telecharger">Télécharger (.txt)</button><span id="etat"></span></div></div>
<div class="zoomfond" id="zoomfond"><img alt=""></div>
<script>
const CLE = 'questionnaire:' + "__CLE__";
const qs = [...document.querySelectorAll('.q')];
function texte(){
  return qs.map(q => {
    const id = q.dataset.id, t = q.dataset.titre;
    const coches = [...q.querySelectorAll('input:checked')].map(i => i.value + (i.dataset.label && i.dataset.label !== i.value ? ' (' + i.dataset.label + ')' : ''));
    const libre = q.querySelector('textarea').value.trim();
    const parts = [];
    if (coches.length) parts.push(coches.join(', '));
    if (libre) parts.push(libre);
    return id + ' — ' + t + ' : ' + (parts.length ? parts.join(' — ') : '(pas de réponse)');
  }).join('\n');
}
function maj(){
  document.getElementById('apercu').textContent = texte();
  try { const s = {}; qs.forEach(q => { s[q.dataset.id] = {c:[...q.querySelectorAll('input:checked')].map(i=>i.value), l:q.querySelector('textarea').value}; }); localStorage.setItem(CLE, JSON.stringify(s)); } catch(e) {}
}
try { const s = JSON.parse(localStorage.getItem(CLE) || '{}'); qs.forEach(q => { const v = s[q.dataset.id]; if (!v) return; q.querySelectorAll('input').forEach(i => { i.checked = v.c.includes(i.value); }); q.querySelector('textarea').value = v.l || ''; }); } catch(e) {}
document.addEventListener('input', maj); document.addEventListener('change', maj); maj();
document.getElementById('copier').onclick = async () => {
  const t = texte(), etat = document.getElementById('etat');
  try { await navigator.clipboard.writeText(t); etat.textContent = 'Copié : colle-le dans la conversation.'; }
  catch(e) { const z = document.createElement('textarea'); z.value = t; document.body.appendChild(z); z.select(); try { document.execCommand('copy'); etat.textContent = 'Copié.'; } catch(_) { etat.textContent = 'Copie impossible : sélectionne le texte ci-dessus.'; } z.remove(); }
};
document.getElementById('telecharger').onclick = () => {
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([texte()], {type:'text/plain;charset=utf-8'})); a.download = 'reponses.txt'; a.click();
};
const zf = document.getElementById('zoomfond');
document.querySelectorAll('img.zoom').forEach(im => im.onclick = () => { zf.querySelector('img').src = im.src; zf.style.display = 'flex'; });
zf.onclick = () => { zf.style.display = 'none'; };
</script>
</body></html>
"""


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--artefact']
    if len(args) != 2: sys.exit(__doc__)
    src, out = args
    Q = json.load(open(src, encoding='utf-8'))
    h = page(Q, os.path.dirname(os.path.abspath(src)), '--artefact' in sys.argv)
    os.makedirs(os.path.dirname(os.path.abspath(out)) or '.', exist_ok=True)
    open(out, 'w', encoding='utf-8').write(h)
    print(f"questionnaire -> {out}  ({sum(1 for q in Q['questions'] if not q.get('section'))} questions, {len(h)//1024} ko)")
