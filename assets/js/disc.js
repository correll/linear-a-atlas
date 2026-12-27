/* Interactive page disc.html: read the Phaistos Disc, or a Linear A text with a known reading, with any sound values. */
(async () => {
  const $ = id => document.getElementById(id), P = await (await fetch('data/disc_play.json')).json(), V = P.values, nv = V.length, vi = new Map(V.map((v, i) => [v, i]));
  const el = (t, a = {}, ...k) => { const e = document.createElement(t); for (const x in a) x === 'on' ? e.addEventListener('click', a[x]) : a[x] === true ? e.setAttribute(x, '') : a[x] != null && a[x] !== false && e.setAttribute(x, a[x]); e.append(...k); return e; };
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  function text(src, keys, label) {
    const words = src.sides.flat().map(w => w.split('-')), S = [...new Set(words.flat())].sort(), ix = new Map(S.map((s, i) => [s, i])), q = new Map(), ok = new Uint8Array(nv * nv);
    for (const w of words) for (let i = 1; i < w.length; i++) q.set(w[i - 1] + ' ' + w[i], [ix.get(w[i - 1]), ix.get(w[i])]);
    for (const k of keys) { const [a, b] = k.split(' '); ok[vi.get(a) * nv + vi.get(b)] = 1; }
    return { S, ix, ok, pairs: [...q.values()], sides: src.sides.map(x => x.map(w => w.split('-').map(s => ix.get(s)))), glyph: S.map(s => src.glyphs[s] || '□'), label, val: S.map(() => -1), lock: S.map(() => false), sel: 0, log: [], shown: false, from: '' };
  }
  const T = { disc: text(P.disc, Object.keys(P.disc.pairs), ['Side A', 'Side B']), la: text(P.la, P.la.hidden_pairs, ['First half', 'Second half']) };
  const truth = T.la.S.map(s => vi.get(s) ?? -1), davis = T.disc.S.map(s => vi.get(P.disc.davis[s])), shape = T.disc.S.map(s => P.disc.shape[s] ? vi.get(P.disc.shape[s]) : -1);
  const right15 = T.la.S.map((s, i) => P.la.fixed.includes(s) ? truth[i] : -1);
  let D = T.disc, job = 0, msg = '';
  const good = (a, b, m = D.val) => m[a] < 0 || m[b] < 0 ? null : !!D.ok[m[a] * nv + m[b]];
  const score = (m = D.val) => D.pairs.filter(([a, b]) => good(a, b, m)).length, pct = n => Math.round(100 * n / D.pairs.length);
  const NS = 'http://www.w3.org/2000/svg', sv = (t, a, x) => { const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); if (x) e.textContent = x; return e; };

  function drawFaces() {
    D.nodes = []; D.links = [];
    $('faces').replaceChildren(...D.sides.map((words, f) => {
      const s = sv('svg', { viewBox: '0 0 440 440', role: 'img', 'aria-label': D.label[f] + ', ' + words.length + ' words along a spiral' });
      s.innerHTML = '<defs><radialGradient id="cl' + f + '" cx=".36" cy=".3" r=".8"><stop offset="0" stop-color="#dcae7c"/><stop offset="1" stop-color="#b87d4b"/></radialGradient></defs><ellipse cx="224" cy="229" rx="211" ry="208" fill="#8d5a34"/><circle cx="220" cy="220" r="211" fill="url(#cl' + f + ')"/>';
      const R = 187, r0 = 24, pitch = 37, total = 2 * Math.PI * (R - r0) / pitch, len = (R * R - r0 * r0) * Math.PI / pitch, slots = words.reduce((n, w) => n + w.length + .55, 0);
      const at = u => { const L = u / slots * len, r = Math.sqrt(R * R - L * pitch / Math.PI), a = (R - r) / (R - r0) * total - Math.PI / 2; return [220 + r * Math.cos(a), 220 + r * Math.sin(a), a, r]; };
      let line = ''; for (let i = 0; i <= 400; i++) { const [, , a, r] = at(slots * i / 400); line += (i ? 'L' : 'M') + (220 + (r - 18.5) * Math.cos(a)).toFixed(1) + ' ' + (220 + (r - 18.5) * Math.sin(a)).toFixed(1); }
      s.append(sv('path', { d: line, fill: 'none', stroke: '#7d4f2c', 'stroke-width': 1.3, opacity: .75 }));
      let u = .5; const top = [];
      for (const w of words) {
        w.forEach((g, i) => {
          const [x, y, a] = at(u), rot = 'translate(' + x + ' ' + y + ') rotate(' + (a * 180 / Math.PI + 90) + ')';
          if (i) { const p = at(u - .72), q = at(u - .28), c = ([, , b, r]) => (220 + (r - 13) * Math.cos(b)).toFixed(1) + ' ' + (220 + (r - 13) * Math.sin(b)).toFixed(1), l = sv('path', { d: 'M' + c(p) + 'L' + c(q), class: 'link' }); D.links.push([l, w[i - 1], g]); s.append(l); }
          const h = sv('circle', { cx: x, cy: y, r: 13, class: 'halo', visibility: 'hidden' }), t = sv('text', { transform: rot, 'font-size': 23, class: 'g' }, D.glyph[g]);
          t.addEventListener('click', () => { D.sel = g; paint(); }); D.nodes.push([t, h, g]); top.push(h, t); u += 1;
        });
        const [, , a, r] = at(u - .22), e = d => (220 + (r + d) * Math.cos(a)).toFixed(1) + ' ' + (220 + (r + d) * Math.sin(a)).toFixed(1);
        s.append(sv('path', { d: 'M' + e(-17) + 'L' + e(17), stroke: '#7d4f2c', 'stroke-width': 1.3, opacity: .75 })); u += .55;
      }
      s.append(...top); return el('figure', {}, s, el('figcaption', { class: 'small muted' }, D.label[f]));
    }));
    $('cap').textContent = D === T.disc ? 'A simplified drawing: words run from the rim to the centre and signs are set upright for reading from left to right. On the clay they run from right to left and lie less evenly.' : 'The Linear A words are set on a disc only so that the two texts can be compared; they come from many different documents.';
  }
  function paintFaces() {
    for (const [t, h, g] of D.nodes) { t.classList.toggle('sel', g === D.sel); h.setAttribute('visibility', g === D.sel ? 'visible' : 'hidden'); }
    for (const [l, a, b] of D.links) { const k = good(a, b); l.setAttribute('class', 'link' + (k == null ? '' : k ? ' y' : ' n')); }
  }
  function paintScore() {
    const n = score(), p = pct(n), [lo, hi] = P.correct, disc = D === T.disc, m = $('meter'); $('n').textContent = n; $('of').textContent = 'of ' + D.pairs.length + ' pairs found';
    const bar = el('i', { style: 'width:' + p + '%' }), kids = [bar], show = disc || D.shown, t = pct(score(truth));
    const a = disc ? lo : t - .6, b = disc ? hi : t + .6;
    if (show) kids.push(el('div', { class: 'band', style: 'left:' + a + '%;width:' + (b - a) + '%' }), el('span', { class: 'bl', style: 'left:' + Math.min((a + b) / 2, 66) + '%' }, disc ? 'Real Linear A, read correctly' : 'The correct reading'));
    kids.push(el('span', { class: 'lo' }, '0%'), el('span', { class: 'hi' }, '100%')); m.replaceChildren(...kids);
    m.setAttribute('aria-label', p + '% of pairs found' + (show ? disc ? '; correctly read Linear A texts of this size: ' + lo + ' to ' + hi + '%' : '; the correct reading: ' + t + '%' : ''));
    return [n, p];
  }
  function paint() {
    const [n, p] = paintScore(), disc = D === T.disc, set = D.val.filter(v => v >= 0).length; paintFaces();
    $('say').textContent = msg || (!set ? 'Every sign is still blank. Tap one to give it a sound, or press “Fit the rest”.' : set < D.S.length ? set + ' of ' + D.S.length + ' signs have a sound.' : disc ? p + '% of the pairs are found. ' + 'Real Linear A texts of this size, read correctly, reach ' + P.correct[0] + ' to ' + P.correct[1] + '%.' : p + '% of the pairs are found.');
    $('pg').textContent = D.glyph[D.sel]; $('pt').textContent = 'Sound of this sign' + (disc ? ' (no. ' + D.S[D.sel] + ')' : '');
    $('val').value = D.lock[D.sel] ? D.val[D.sel] : -1; $('val').options[0].textContent = D.val[D.sel] >= 0 && !D.lock[D.sel] ? 'free (now ' + V[D.val[D.sel]] + ')' : 'free: let the search choose';
    $('signs').replaceChildren(...D.S.map((s, i) => el('button', { type: 'button', class: 'sg' + (D.lock[i] ? ' lock' : '') + (i === D.sel ? ' sel' : ''), 'aria-label': 'Sign ' + (disc ? s : i + 1) + ', ' + (D.val[i] < 0 ? 'no sound' : V[D.val[i]]) + (D.lock[i] ? ', kept' : ''), on: () => { D.sel = i; paint(); $('val').focus({ preventScroll: true }); } }, el('span', { class: 'g' }, D.glyph[i]), D.val[i] < 0 ? '–' : V[D.val[i]])));
    $('words').replaceChildren(...D.sides.flat().map(w => el('div', { class: 'w' }, ...w.flatMap((g, i) => {
      const k = i ? good(w[i - 1], g) : null, b = el('button', { type: 'button', class: 's' + (g === D.sel ? ' sel' : ''), on: () => { D.sel = g; paint(); } }, el('span', { class: 'g' }, D.glyph[g]), D.val[g] < 0 ? '–' : V[D.val[g]]);
      if (D.shown) b.append(el('em', { class: truth[g] === D.val[g] ? 'r' : null }, D.S[g]));
      return i ? [el('button', { type: 'button', class: 'lk' + (k ? ' y' : ''), disabled: k == null, 'aria-label': k == null ? 'not yet read' : k ? 'found in Linear A' : 'not found', on: () => proof(w[i - 1], g) }, k === false ? '×' : ''), b] : [b];
    }))));
    $('logsec').hidden = !D.log.length;
    $('log').replaceChildren(...D.log.map(r => el('tr', {}, el('td', {}, r[0]), el('td', {}, r[1]), el('td', {}, r[2] + ' of ' + D.pairs.length))));
  }
  function proof(a, b) {
    const x = V[D.val[a]], y = V[D.val[b]], s = P.disc.pairs[x + ' ' + y], box = $('proof'); box.hidden = false;
    if (good(a, b)) box.replaceChildren(x + '-' + y + ' stands in the Linear A word ' + s[0] + ', for example on ', el('a', { href: 'index.html#/texts/' + encodeURIComponent(s[1]) }, s[1]), s[2] > 1 ? '. The pair occurs in ' + s[2] + ' documents.' : '. The pair occurs in no other document.');
    else box.replaceChildren(x + '-' + y + ' does not occur in ' + (D === T.disc ? 'any Linear A word we have.' : 'the documents this text is checked against.'));
    box.scrollIntoView({ block: 'nearest' });
  }
  function put(vals, lock, from) { job++; D.val = vals.slice(); D.lock = lock ? vals.map(v => v >= 0) : vals.map(() => false); D.from = from; D.shown = false; msg = ''; $('proof').hidden = true; }
  const reading = () => D.sides[0].slice(0, 4).map(w => w.map(g => V[D.val[g]]).join('-')).join(' · ');
  const record = () => { D.log.unshift([D.from, reading(), score()]); D.log.length = Math.min(D.log.length, 8); };
  function fit(from) {
    const me = ++job, on = D, fixed = D.val.map((v, i) => D.lock[i] ? v : -1), F = new DiscFit(D.S.length, nv, D.pairs, D.ok, fixed, 60000, 2), kept = fixed.filter(v => v >= 0).length;
    D.from = from || (kept ? kept + (kept > 1 ? ' sounds kept' : ' sound kept') : 'Nothing fixed'); D.shown = false; $('proof').hidden = true;
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches; $('say').textContent = 'Searching…';
    const step = () => {
      if (me !== job || D !== on) return; F.run(still ? 1e9 : 3000);
      if (!F.done) { D.val = F.current(); paintScore(); paintFaces(); return setTimeout(step, 30); }
      D.val = F.map.slice(); record();
      msg = on === T.disc ? '' : 'The search found ' + F.best + ' of ' + D.pairs.length + ' pairs. This time the correct reading is known. Is this it?'; paint();
    }; step();
  }
  const free = () => D.S.map(() => -1);
  const ACT = {
    disc: [['Fit the rest', () => { fit(); }, 1], ['Davis’s reading', () => { put(davis, false, 'Davis (2026)'); record(); paint(); }], ['Fit from Davis’s 15 look-alikes', () => { put(shape, true, ''); fit('Davis’s 15 look-alikes'); }],
      ['Put those 15 on random signs', () => { const m = free(), o = shuffle([...m.keys()]); shape.filter(v => v >= 0).forEach((v, i) => { m[o[i]] = v; }); put(m, true, ''); fit('The 15 on random signs'); }], ['Clear', () => { put(free(), false, ''); paint(); }]],
    la: [['Fit the rest', () => { fit(); }, 1], ['Keep 15 correct sounds and fit', () => { put(right15, true, ''); fit('15 correct sounds'); }], ['Show the correct reading', () => {
      if (D.val.some(v => v < 0)) { msg = 'Fit a reading first, then compare it.'; return paint(); } job++; D.shown = true; const f = D.S.map((_, i) => i).filter(i => !D.lock[i]), r = f.filter(i => D.val[i] === truth[i]).length, n = score(), t = score(truth);
      msg = 'The correct reading finds ' + t + ' pairs, this one ' + n + '. The search got ' + r + ' of its ' + f.length + ' signs right. Correct sounds now stand under each word.'; paint(); }], ['Clear', () => { put(free(), false, ''); paint(); }]]
  };
  function open(k) {
    job++; D = T[k]; msg = ''; $('proof').hidden = true; for (const x of ['disc', 'la']) $('t-' + x).setAttribute('aria-pressed', x === k);
    if (D.val.some(v => v < 0) && D.val.some((v, i) => v >= 0 && !D.lock[i])) D.val = D.val.map((v, i) => D.lock[i] ? v : -1);
    $('acts').replaceChildren(...ACT[k].map(([t, f, main]) => el('button', { type: 'button', class: main ? 'btn' : 'chip', on: f }, t))); drawFaces(); paint();
  }
  $('val').append(el('option', { value: -1 }), ...V.map((v, i) => [v, i]).sort((a, b) => a[0].localeCompare(b[0])).map(([v, i]) => el('option', { value: i }, v)));
  $('val').addEventListener('change', e => {
    job++; const v = +e.target.value, i = D.sel, j = v < 0 ? -1 : D.val.indexOf(v); if (j >= 0 && j !== i) { D.val[j] = D.lock[i] || D.val[i] < 0 ? -1 : D.val[i]; D.lock[j] = false; }
    D.lock[i] = v >= 0; if (v >= 0) D.val[i] = v; D.from = ''; D.shown = false; msg = ''; $('proof').hidden = true; paint();
  });
  $('t-disc').addEventListener('click', () => open('disc')); $('t-la').addEventListener('click', () => open('la'));
  put(davis, false, 'Davis (2026)'); record(); open('disc');
})();
