// Le site de font-forge-skill : le menu, le mot sous le curseur, l'établi de la lettre, la démarche au fil du défilement,
// la copie des commandes.
(() => {
  const calme = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const lisse = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const $ = id => document.getElementById(id);

  // Calque : la largeur du fût (en unités) à chaque graisse nommée (calque.json) ; la graisse d'une largeur donnée.
  const FUTS = [[300, 52], [400, 80], [500, 95], [600, 110], [700, 124]];
  const graisseDe = w => {
    for (let i = 1; i < FUTS.length; i++) {
      const [g0, f0] = FUTS[i - 1], [g1, f1] = FUTS[i];
      if (w <= f1) return Math.round(g0 + (g1 - g0) * clamp((w - f0) / (f1 - f0), 0, 1));
    }
    return 700;
  };

  // Un seul gestionnaire de défilement, appelé une fois par image.
  const auDefilement = [];
  let attente = false;
  const defile = () => {
    if (attente) return;
    attente = true;
    requestAnimationFrame(() => { attente = false; auDefilement.forEach(f => f()); });
  };
  addEventListener('scroll', defile, { passive: true });
  addEventListener('resize', defile);

  /* ——— le menu : une pilule flottante ; la section courante y a son fond ——— */
  const barre = $('barre'), menu = $('menu'), bouton = $('menu-bouton');
  if (barre && menu) {
    const liens = [...menu.querySelectorAll('a')];
    const cibles = liens.map(a => document.querySelector(a.getAttribute('href')));
    const trait = menu.querySelector('.menu-trait');
    let actif = null;
    const souligner = () => {
      if (!trait) return;
      if (!actif) { trait.style.opacity = '0'; return; }
      trait.style.opacity = '1';
      trait.style.width = actif.offsetWidth + 'px';
      trait.style.transform = `translateX(${actif.offsetLeft}px)`;
    };
    const maj = () => {
      let n = null;
      cibles.forEach((c, i) => { if (c && c.getBoundingClientRect().top < innerHeight * 0.4) n = liens[i]; });
      if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) n = liens[liens.length - 1];
      if (n !== actif) {
        liens.forEach(a => { a.classList.toggle('actif', a === n); a.toggleAttribute('aria-current', a === n); });
        actif = n; souligner();
      }
    };
    auDefilement.push(maj); maj();
    addEventListener('resize', souligner);
    document.fonts && document.fonts.ready.then(souligner);

    const fermer = () => { barre.classList.remove('ouvert'); bouton && bouton.setAttribute('aria-expanded', 'false'); };
    if (bouton) {
      bouton.addEventListener('click', () => {
        const ouvert = barre.classList.toggle('ouvert');
        bouton.setAttribute('aria-expanded', String(ouvert));
        bouton.textContent = ouvert ? 'Fermer' : 'Menu';
      });
      const fermerTout = () => { fermer(); bouton.textContent = 'Menu'; };
      liens.forEach(a => a.addEventListener('click', fermerTout));
      addEventListener('keydown', e => { if (e.key === 'Escape' && barre.classList.contains('ouvert')) { fermerTout(); bouton.focus(); } });
      document.addEventListener('click', e => { if (!barre.contains(e.target)) fermerTout(); });
      matchMedia('(min-width: 56.01rem)').addEventListener('change', fermerTout);
    }
  }

  /* ——— le mot sous le curseur : la lettre la plus proche prend de la graisse, et penche d'autant plus que le
     curseur descend. Au repos, tout le mot est en Light, droit. Sur un écran tactile : le doigt, posé ou glissé. ——— */
  const mot = $('mot-forge'), motSvg = $('mot-svg');
  if (mot && motSvg) {
    const lettres = [...mot.querySelectorAll('tspan')];
    const cotes = $('mot-cotes');
    const NS = 'http://www.w3.org/2000/svg';
    const etiquettes = lettres.map(() => {
      const t = document.createElementNS(NS, 'text');
      t.setAttribute('y', '1215'); t.setAttribute('font-size', '50'); t.setAttribute('text-anchor', 'middle');
      cotes.appendChild(t); return t;
    });
    const REPOS = 300, PLEIN = 700, PENTE = 10;   // wght au repos et sous le curseur ; pente maximale (degrés)
    const HAUT = 140, BAS = 1110;                 // la pente va de 0 au repère d'ascendante à −10° à la descendante
    const PORTEE = 300;                           // en unités du dessin : la graisse gagne aussi un peu les voisines
    const L = lettres.map(() => ({ g: REPOS, p: 0, proche: 0 }));
    let vise = null, prec = performance.now(), boucle = 0;

    const pos = e => {
      const m = motSvg.getScreenCTM();
      if (!m) return null;
      const q = new DOMPoint(e.clientX, e.clientY).matrixTransform(m.inverse());
      return { x: q.x, y: q.y };
    };
    motSvg.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' || e.buttons) { vise = pos(e); lancer(); } });
    motSvg.addEventListener('pointerdown', e => { vise = pos(e); lancer(); });
    motSvg.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') { vise = null; lancer(); } });
    document.addEventListener('pointerdown', e => { if (vise && !motSvg.contains(e.target)) { vise = null; lancer(); } });

    const image = now => {
      boucle = 0;
      const dt = Math.min(0.1, (now - prec) / 1000); prec = now;
      const k = calme.matches ? 1 : 1 - Math.exp(-dt * 9);
      const penche = vise ? PENTE * lisse(HAUT, BAS, vise.y) : 0;
      let bouge = false;
      lettres.forEach((sp, i) => {
        const l = L[i], b = mot.getExtentOfChar(i), c = b.x + b.width / 2;
        const proche = vise ? Math.exp(-(((vise.x - c) / PORTEE) ** 2)) : 0;
        const g = REPOS + (PLEIN - REPOS) * proche, p = -penche * proche;
        l.g += (g - l.g) * k; l.p += (p - l.p) * k; l.proche = proche;
        if (Math.abs(g - l.g) > 0.3 || Math.abs(p - l.p) > 0.02) bouge = true;
        sp.style.fontVariationSettings = `"wght" ${l.g.toFixed(1)}, "slnt" ${l.p.toFixed(2)}`;
      });
      lettres.forEach((sp, i) => {
        const e = mot.getExtentOfChar(i), pente = Math.round(-L[i].p);
        etiquettes[i].setAttribute('x', (e.x + e.width / 2).toFixed(1));
        etiquettes[i].textContent = `wght ${Math.round(L[i].g)}` + (pente ? ` · −${pente}°` : '');
        etiquettes[i].classList.toggle('vise', L[i].proche > 0.5);
      });
      if (bouge) lancer();
    };
    const lancer = () => { if (!boucle) { prec = performance.now(); boucle = requestAnimationFrame(image); } };
    if (document.fonts) document.fonts.ready.then(lancer);
    lancer();
  }

  /* ——— l'établi : le mot « trait » dessiné dans la page, trait par trait, avec les squelettes de Calque ——— */
  const D = window.LETTRE, lsvg = $('lettre-svg'), etabli = $('etabli');
  if (D && lsvg && etabli) {
    const NS = 'http://www.w3.org/2000/svg';
    const el = (nom, attrs, parent) => {
      const e = document.createElementNS(NS, nom);
      for (const k in attrs) e.setAttribute(k, attrs[k]);
      if (parent) parent.appendChild(e);
      return e;
    };
    const M = D.masters, CHASSE = Math.max(...M.map(m => m.chasse));
    const MARGE = 60, HAUT = D.asc + 80, BAS = 70;
    // Les repères, puis les calques : l'encre, le trait survolé, les squelettes, les pointes, la plume. Sur un écran
    // étroit, les cotes des repères disparaissent et le mot prend toute la largeur.
    const reperes = el('g', { 'aria-hidden': 'true' }, lsvg);
    const lignes = [[D.asc, 'asc', true], [D.xh, 'x', false], [0, 'base', false]].map(([y, nom, pt]) => {
      el('text', { class: 'cote', x: CHASSE + 70, y: -y - 18, 'font-size': 46 }, reperes).textContent = `${nom} ${y}`;
      return el('line', { class: 'ligne' + (pt ? ' pointillee' : ''), x1: -MARGE, y1: -y, y2: -y }, reperes);
    });
    const etroit = matchMedia('(max-width: 40rem)');
    const cadrer = () => {
      const cotes = etroit.matches ? MARGE : 300;
      lsvg.setAttribute('viewBox', `${-MARGE} ${-HAUT} ${CHASSE + MARGE + cotes} ${HAUT + BAS}`);
      lignes.forEach(l => l.setAttribute('x2', CHASSE + cotes));
    };
    cadrer(); etroit.addEventListener('change', cadrer);
    const groupe = cls => el('g', { class: cls, transform: 'scale(1,-1)' }, lsvg);
    const gEncre = groupe('l-encre'), gDessus = groupe('l-dessus'), gSq = groupe('l-squelette');
    const gPointes = groupe('l-pointes'), gPlume = groupe('l-plume');
    gDessus.style.pointerEvents = 'none';
    const plume = el('g', {}, gPlume);
    const disque = el('circle', { class: 'disque', r: 62 }, plume), centre = el('circle', { class: 'centre', r: 7 }, plume);
    gPlume.style.opacity = '0';

    // Un objet par trait : ses éléments dans chaque calque, sa lettre et son rang.
    const traits = [];
    M[0].lettres.forEach((l, li) => l.traits.forEach((t, ti) => {
      const g = el('g', { class: 'l-trait' }, gEncre);
      const o = { li, ti, c: l.c, n: l.traits.length, g, point: !!t.point, rond: t.rond || '' };
      if (o.point) o.disc = el('circle', {}, g);
      else {
        o.corps = el('path', {}, g);
        o.bouts = [...o.rond].map(k => ({ k, c: el('circle', {}, g), p: el('circle', {}, gPointes) }));
        o.halo = el('path', { class: 'halo' }, gSq); o.coeur = el('path', { class: 'coeur' }, gSq);
        o.noeuds = t.d.map(() => el('circle', { class: 'noeud', r: 8 }, gSq));
        o.noeud0 = el('circle', { class: 'noeud', r: 8 }, gSq);
      }
      if (o.point) o.pointe = el('circle', {}, gPointes);
      g.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') activer(o); });
      g.addEventListener('click', e => { e.stopPropagation(); activer(o); });
      traits.push(o);
    }));

    // La géométrie à une largeur d'outil w : interpolée entre les deux graisses de Calque qui l'encadrent.
    const f = v => v.toFixed(1);
    let w = 124;
    const dessiner = () => {
      let a = 0;
      while (a < M.length - 2 && w > M[a + 1].w) a++;
      const A = M[a], B = M[a + 1], t = clamp((w - A.w) / (B.w - A.w), 0, 1);
      const dx = (CHASSE - lerp(A.chasse, B.chasse, t)) / 2;
      const P = (p, q) => [lerp(p[0], q[0], t) + dx, lerp(p[1], q[1], t)];
      traits.forEach(o => {
        const ta = A.lettres[o.li].traits[o.ti], tb = B.lettres[o.li].traits[o.ti];
        if (o.point) {
          const c = P(ta.point, tb.point), r = lerp(ta.r, tb.r, t);
          o.geo = { c, r };
          for (const e of [o.disc, o.pointe]) { e.setAttribute('cx', f(c[0])); e.setAttribute('cy', f(c[1])); e.setAttribute('r', f(r)); }
          return;
        }
        const segs = ta.d.map((s, i) => s.slice(1).map((p, j) => P(p, tb.d[i][j + 1])));
        const ww = lerp(ta.w, tb.w, t);
        let d = `M${f(segs[0][0][0])} ${f(segs[0][0][1])}`;
        segs.forEach((s, i) => {
          d += ta.d[i][0] === 'L' ? `L${f(s[1][0])} ${f(s[1][1])}` : `C${s.slice(1).map(p => f(p[0]) + ' ' + f(p[1])).join(' ')}`;
        });
        o.corps.setAttribute('d', d); o.corps.setAttribute('stroke-width', f(ww));
        o.halo.setAttribute('d', d); o.coeur.setAttribute('d', d);
        const debut = segs[0][0], fin = segs[segs.length - 1].slice(-1)[0];
        o.bouts.forEach(b => {
          const p = b.k === '0' ? debut : fin;
          for (const e of [b.c, b.p]) { e.setAttribute('cx', f(p[0])); e.setAttribute('cy', f(p[1])); e.setAttribute('r', f(ww / 2)); }
        });
        o.noeud0.setAttribute('cx', f(debut[0])); o.noeud0.setAttribute('cy', f(debut[1]));
        segs.forEach((s, i) => { const p = s[s.length - 1]; o.noeuds[i].setAttribute('cx', f(p[0])); o.noeuds[i].setAttribute('cy', f(p[1])); });
        o.geo = { w: ww };
      });
      disque.setAttribute('r', f(w / 2));
      if (courant) dessus(courant);
    };

    // Le trait survolé passe devant les autres, en bleu : on voit le bout qu'il cache dans l'encre d'un autre.
    const info = $('lettre-info'), infoDefaut = info ? info.innerHTML : '';
    const NOMS = {
      t: [['le fût et son crochet', 'Un seul geste, du haut du fût au bout du crochet.'], ['la barre', 'Posée en travers du fût.']],
      r: [['le fût', 'En bas, le demi-cercle touche la ligne de base : le centre de la pointe recule d\'un demi-trait.'],
          ['l\'arche', 'Elle part de l\'axe du fût, en biais, sans congé : le second passage.']],
      a: [['la panse', 'Elle part du fût et y revient.'], ['le fût et l\'épaule', 'Un seul geste, du pied jusqu\'au bout de l\'épaule.']],
      i: [['le fût', 'Ils touchent la ligne de base et la hauteur d\'x.'], ['le point', '']],
    };
    const bouts = o => o.point ? 'L\'empreinte de la pointe : un disque de la largeur de l\'outil, ni plus ni moins.'
      : o.rond === '01' ? 'Deux bouts libres : deux demi-cercles, la forme de la pointe.'
      : o.rond === '' ? 'Ses deux bouts sont cachés dans l\'encre du fût : rien ne dépasse.'
      : 'Un bout caché dans l\'encre du fût ; l\'autre, libre, est un demi-cercle.';
    let courant = null;
    const dessus = o => { gDessus.replaceChildren(o.g.cloneNode(true)); };
    const activer = o => {
      if (etabli.classList.contains('trace')) return;
      courant = o; dessus(o); etabli.classList.add('survol');
      traits.forEach(x => x.g.classList.toggle('vise', x === o));
      if (info) {
        const [nom, plus] = (NOMS[o.c] || [])[o.ti] || ['', ''];
        info.innerHTML = '';
        const e = document.createElement('span'); e.className = 'etiquette';
        e.textContent = `${o.c} · trait ${o.ti + 1} sur ${o.n}` + (nom ? ` · ${nom}` : '');
        const p = document.createElement('span'); p.textContent = [bouts(o), plus].filter(Boolean).join(' ');
        info.append(e, p);
      }
    };
    const desactiver = () => {
      courant = null; gDessus.replaceChildren(); etabli.classList.remove('survol');
      if (info) info.innerHTML = infoDefaut;
    };
    lsvg.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') desactiver(); });
    document.addEventListener('click', e => { if (courant && !lsvg.contains(e.target)) desactiver(); });
    lsvg.addEventListener('click', desactiver);

    // La vue : l'encre seule, les traits en transparence, ou le squelette.
    etabli.dataset.vue = 'traits';
    etabli.querySelectorAll('.bascule button').forEach(b => b.addEventListener('click', () => {
      etabli.dataset.vue = b.dataset.vue;
      etabli.querySelectorAll('.bascule button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    }));

    // La largeur de l'outil.
    const curseur = $('lettre-w'), sortie = $('lettre-w-v');
    const largeur = () => {
      w = +curseur.value; sortie.textContent = `${w} u · wght ${graisseDe(w)}`;
      if (trace) finir();
      dessiner();
    };
    if (curseur) curseur.addEventListener('input', largeur);

    // Tracer : la pointe suit chaque squelette, dans l'ordre de la recette, et l'encre la suit.
    let trace = null;
    const VITESSE = 1900, PAUSE = 0.12, TAMPON = 0.28;
    const etat = (o, p) => {
      if (o.point) { o.disc.setAttribute('r', f(o.geo.r * clamp(p * 1.15, 0, 1))); return; }
      const L = o.longueur;
      o.corps.style.strokeDasharray = `${L} ${L + 1}`;
      o.corps.style.strokeDashoffset = String(L * (1 - p));
      o.bouts.forEach(b => { b.c.style.opacity = (b.k === '0' ? p > 0 : p >= 1) ? '1' : '0'; });
    };
    const finir = () => {
      if (trace) cancelAnimationFrame(trace.raf);
      trace = null; etabli.classList.remove('trace'); gPlume.style.opacity = '0';
      traits.forEach(o => {
        if (o.point) o.disc.setAttribute('r', f(o.geo.r));
        else { o.corps.style.strokeDasharray = ''; o.corps.style.strokeDashoffset = ''; o.bouts.forEach(b => { b.c.style.opacity = ''; }); }
      });
    };
    const preparer = () => {
      desactiver(); etabli.classList.add('trace');
      let t = 0.15;
      traits.forEach(o => {
        if (!o.point) o.longueur = o.corps.getTotalLength();
        o.t0 = t; o.duree = o.point ? TAMPON : o.longueur / VITESSE; t += o.duree + PAUSE;
        etat(o, 0);
      });
      return t;
    };
    const tracer = () => {
      if (calme.matches) { finir(); return; }
      finir();
      const total = preparer(), debut = performance.now();
      trace = { raf: 0 };
      const image = now => {
        const s = (now - debut) / 1000;
        let ici = null;
        traits.forEach(o => {
          const p = clamp((s - o.t0) / o.duree, 0, 1);
          etat(o, o.point ? p : 1 - (1 - p) ** 1.6);
          if (s >= o.t0 && s <= o.t0 + o.duree) ici = o;
        });
        if (ici && !ici.point) {
          const p = clamp((s - ici.t0) / ici.duree, 0, 1);
          const q = ici.corps.getPointAtLength(ici.longueur * (1 - (1 - p) ** 1.6));
          plume.setAttribute('transform', `translate(${f(q.x)} ${f(q.y)})`);
          disque.setAttribute('r', f(ici.geo.w / 2));
          gPlume.style.opacity = '1';
        } else if (ici && ici.point) {
          plume.setAttribute('transform', `translate(${f(ici.geo.c[0])} ${f(ici.geo.c[1])})`);
          disque.setAttribute('r', f(ici.geo.r)); gPlume.style.opacity = '1';
        } else gPlume.style.opacity = '0';
        if (s < total) trace.raf = requestAnimationFrame(image);
        else finir();
      };
      trace.raf = requestAnimationFrame(image);
    };
    const rejouer = $('lettre-tracer');
    if (rejouer) rejouer.addEventListener('click', tracer);

    dessiner();
    if (!calme.matches && 'IntersectionObserver' in window) {
      preparer();
      const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { io.disconnect(); tracer(); } }, { threshold: 0.45 });
      io.observe(lsvg);
    }
  }

  /* ——— la démarche : chaque étape arrive avec le défilement ; le grand chiffre prend de la graisse ——— */
  const ol = $('etapes');
  if (ol) {
    const etapes = [...ol.children];
    const chiffre = $('etape-chiffre'), nom = $('etape-nom'), rang = $('etape-rang');
    let avant = -1;
    const maj = () => {
      const vh = innerHeight, mi = vh * 0.5;
      let courante = 0;
      const hauts = etapes.map(li => li.getBoundingClientRect().top);
      etapes.forEach((li, i) => {
        const p = calme.matches ? 1 : clamp((vh * 0.9 - hauts[i]) / (vh * 0.3), 0, 1);
        li.style.setProperty('--p', p.toFixed(3));
        li.classList.toggle('atteinte', hauts[i] < mi);
        if (hauts[i] < mi) courante = i;
      });
      etapes.forEach((li, i) => li.classList.toggle('courante', i === courante));
      const suite = courante + 1 < etapes.length ? hauts[courante + 1] : hauts[courante] + etapes[courante].offsetHeight;
      const q = clamp((mi - hauts[courante]) / Math.max(1, suite - hauts[courante]), 0, 1);
      if (chiffre) {
        if (courante !== avant) {
          chiffre.textContent = String(courante + 1);
          if (nom) nom.textContent = etapes[courante].querySelector('h3').textContent;
          if (rang) rang.textContent = String(courante + 1);
          avant = courante;
        }
        chiffre.style.fontVariationSettings = `"wght" ${calme.matches ? 400 : Math.round(300 + 400 * q)}`;
      }
      const r = ol.getBoundingClientRect();
      ol.style.setProperty('--avance', clamp((mi - r.top) / r.height, 0, 1).toFixed(4));
    };
    auDefilement.push(maj); maj();
  }

  /* ——— copier les commandes ——— */
  const b = $('copier'), pre = $('commandes');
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
  // Les bases : une phrase d'exemple modifiable, la même dans toutes les cases (chacune dans sa police). Elle est
  // retenue dans ce navigateur seulement ; vide, elle redevient la phrase d'origine.
  {
    const cases = [...document.querySelectorAll('.base .echantillon')];
    const ORIGINE = cases.length ? cases[0].textContent : '';
    const CLE = 'font-forge-phrase';
    const garder = t => { try { if (t === ORIGINE) localStorage.removeItem(CLE); else localStorage.setItem(CLE, t); } catch (e) {} };
    const poser = (t, sauf) => cases.forEach(c => { if (c !== sauf && c.textContent !== t) c.textContent = t; });
    let memo = null;
    try { memo = localStorage.getItem(CLE); } catch (e) {}
    if (memo) poser(memo);
    cases.forEach(c => {
      try { c.contentEditable = 'plaintext-only'; } catch (e) { c.contentEditable = 'true'; }
      if (c.contentEditable !== 'plaintext-only') c.contentEditable = 'true';
      c.spellcheck = false;
      c.setAttribute('role', 'textbox');
      c.setAttribute('aria-label', "Phrase d'exemple, modifiable : elle s'applique à toutes les bases");
      c.addEventListener('input', () => {
        const t = c.textContent.replace(/\s*\n\s*/g, ' ');
        poser(t, c); garder(t);
      });
      c.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); c.blur(); } });
      c.addEventListener('paste', e => {
        e.preventDefault();
        const t = ((e.clipboardData || window.clipboardData).getData('text') || '').replace(/\s+/g, ' ');
        document.execCommand('insertText', false, t);
      });
      c.addEventListener('blur', () => { if (!c.textContent.trim()) { poser(ORIGINE); garder(ORIGINE); } });
    });
    const origine = $('phrase-origine');
    if (origine) origine.addEventListener('click', () => { poser(ORIGINE); garder(ORIGINE); });
  }
})();
