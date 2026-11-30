// Le site de font-forge-skill : la largeur de l'outil sur le logo, l'essai de Calque, la copie des commandes.
(() => {
  // Calque : la largeur du fût (en unités) pour chaque graisse nommée, interpolée entre elles (calque.json).
  const FUTS = [[300, 52], [400, 80], [500, 95], [600, 110], [700, 124]];
  const fut = w => {
    for (let i = 1; i < FUTS.length; i++) {
      const [w0, f0] = FUTS[i - 1], [w1, f1] = FUTS[i];
      if (w <= w1) return Math.round(f0 + (f1 - f0) * (w - w0) / (w1 - w0));
    }
    return FUTS[FUTS.length - 1][1];
  };

  const mot = document.getElementById('mot-forge');
  const gl = document.getElementById('graisse-logo'), glv = document.getElementById('graisse-logo-v');
  if (mot && gl) {
    const maj = () => {
      const w = +gl.value;
      mot.setAttribute('font-weight', String(w));
      mot.style.fontVariationSettings = `"wght" ${w}`;
      glv.textContent = `${fut(w)} u · wght ${w}`;
    };
    gl.addEventListener('input', maj); maj();
  }

  const t = document.getElementById('essai');
  const w = document.getElementById('essai-wght'), s = document.getElementById('essai-slnt');
  const wv = document.getElementById('essai-wght-v'), sv = document.getElementById('essai-slnt-v');
  if (t && w && s) {
    const maj = () => {
      t.style.fontVariationSettings = `"wght" ${w.value}, "slnt" ${-s.value}`;
      wv.textContent = w.value;
      sv.textContent = (+s.value ? '−' + String(s.value).replace('.', ',') : '0') + '°';
    };
    [w, s].forEach(i => i.addEventListener('input', maj)); maj();
  }

  const b = document.getElementById('copier'), pre = document.getElementById('commandes');
  if (b && pre) {
    b.addEventListener('click', () => {
      const fait = () => { b.textContent = 'Commandes copiées'; setTimeout(() => { b.textContent = 'Copier les commandes'; }, 1800); };
      const repli = () => {
        const r = document.createRange(); r.selectNodeContents(pre);
        const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r);
        b.textContent = 'Sélectionnées : copie avec ton clavier';
      };
      try { navigator.clipboard.writeText(pre.textContent).then(fait, repli); } catch (e) { repli(); }
    });
  }
})();
