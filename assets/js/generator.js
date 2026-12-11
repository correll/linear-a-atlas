/* Linear A Atlas — hypothesis generator (owner, 11 Dec 2026: press a button, watch an annealing, get a reading with a
   percentage; a dial for the randomness). Data: data/generator.json (analysis/generator_build.py). A reading is a hypothesis
   the model generates, not a translation; the percentage is how often the model lands on it at the chosen randomness. */
(() => {
  const SUB = {
    person: ['a person', 'an official or a title', 'a group of workers'],
    place: ['a place', 'the people of a place'],
    transaction: ['received', 'delivered', 'allotted', 'owed', 'of which', 'contributed'],
    other: { food: ['a kind of food (a variety of grain, wine or oil)'], livestock: ['a kind of animal'], commodities: ['a kind of goods'], none: ['goods, or a word for goods'] },
  };
  const RELIG = [['a deity\'s name', 'deity'], ['an act of giving or pouring', 'act'], ['the offering', 'offering'], ['an epithet', 'epithet'], ['the offerer', 'offerer']];
  const ORIGIN = [['a place of origin', .55], ['the offerer', .25], ['a deity\'s name', .2]];
  const FORMULA = /A-TA-I-\*301|SA-SA-RA|U-NA-KA-NA|U-NA-RU-KA-NA|I-PI-NA-M|^SI-RU/;

  // ---- build the problem for one text: slots (word occurrences) with candidate readings and prior weights
  function problem(G, id) {
    const T = G.texts[id]; if (!T) return null;
    const slots = []; let firstWord = true, sawNumber = false;
    T.lines.forEach((line, li) => line.forEach((tok, ti) => {
      if (tok.t !== 'w') return;
      const next = line[ti + 1]; const numAfter = !!next && (next.t === 'n' || (next.t === 'l' && line[ti + 2] && line[ti + 2].t === 'n'));
      const prevWord = slots.length ? slots[slots.length - 1] : null;
      let C = [];
      const known = G.words[tok.s];
      if (known && known[0].k === 'known') C = [{ g: known[0].g, k: 'known', p: 1 }];
      else if (T.reg === 'religious' && prevWord && /A-TA-I-\*301/.test(prevWord.word) && !FORMULA.test(tok.s)) C = ORIGIN.map(([g, p]) => ({ g, k: g, p }));
      else if (known && known[0].k === 'formula') C = known.map((c) => ({ g: c.g, k: c.g, p: c.p }));
      else if (T.reg === 'religious') C = RELIG.map(([g, k]) => ({ g, k, p: 1 / RELIG.length }));
      else {
        let base;
        if (known) base = Object.fromEntries(known.map((c) => [c.k, c.p]));
        else if (numAfter) base = { person: .45, place: .25, other: .15, transaction: .15 };
        else if (firstWord) base = { place: .3, transaction: .3, person: .2, other: .2 };
        else base = { person: .25, place: .25, other: .25, transaction: .25 };
        Object.entries(base).forEach(([k, p]) => {
          if (k === 'religious') { C.push({ g: 'a word of the offering formula', k, p }); return; }
          const subs = k === 'other' ? SUB.other[T.fam || 'none'] : SUB[k];
          subs.forEach((g) => C.push({ g, k, p: p / subs.length }));
        });
      }
      slots.push({ word: tok.s, line: li, entry: numAfter, heading: firstWord && !numAfter, C, lp: C.map((c) => Math.log(Math.max(c.p, 1e-6))) });
      firstWord = false; if (numAfter) sawNumber = true;
    }));
    // joint terms: the same word reads the same; neighbouring list entries share a kind; a heading differs from its entries
    const pairs = [];
    slots.forEach((a, i) => slots.forEach((b, j) => {
      if (j <= i) return;
      if (a.word === b.word) pairs.push([i, j, 'same', 3]);
      else if (a.entry && b.entry && j === i + 1) pairs.push([i, j, 'kind', .8]);
      else if (a.heading && b.entry && j === i + 1) pairs.push([i, j, 'differ', .6]);
    }));
    return { id, T, slots, pairs };
  }
  function energy(P, S) {
    let e = 0;
    P.slots.forEach((s, i) => { e += s.lp[S[i]]; });
    P.pairs.forEach(([i, j, kind, w]) => {
      const a = P.slots[i].C[S[i]], b = P.slots[j].C[S[j]];
      if (kind === 'same') e += a.g === b.g ? w : -w;
      else if (kind === 'kind') e += a.k === b.k ? w : 0;
      else if (kind === 'differ') e += a.k !== b.k ? w : 0;
    });
    return e;
  }
  function sweep(P, S, T, rnd) {
    for (let i = 0; i < P.slots.length; i++) {
      const n = P.slots[i].C.length; if (n < 2) continue;
      const old = S[i], e0 = energy(P, S); S[i] = Math.floor(rnd() * n); if (S[i] === old) continue;
      const e1 = energy(P, S);
      if (e1 < e0 && rnd() >= Math.exp((e1 - e0) / T)) S[i] = old;
    }
  }
  function mulberry(seed) { return () => { seed |= 0; seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function randomState(P, rnd) { return P.slots.map((s) => Math.floor(rnd() * s.C.length)); }
  // share of independent runs at temperature T that end on each reading
  function marginals(P, T, runs = 300, sweeps = 25, seed = 1) {
    const rnd = mulberry(seed); const M = P.slots.map((s) => new Array(s.C.length).fill(0));
    for (let r = 0; r < runs; r++) {
      const S = randomState(P, rnd);
      for (let k = 0; k < sweeps; k++) sweep(P, S, Math.max(T, 0.05) * (1 + 4 * Math.max(0, 1 - k / (sweeps * .7))), rnd);
      S.forEach((c, i) => { M[i][c] += 1 / runs; });
    }
    return M;
  }
  const api = { problem, energy, sweep, marginals, randomState, mulberry };
  if (typeof module !== 'undefined') module.exports = api;
  if (typeof window === 'undefined') return;

  // ---- UI card for a text page
  let GEN = null;
  const getGen = () => (GEN = GEN || fetch('data/generator.json').then((r) => r.json()));
  const mk = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); Object.entries(attrs).forEach(([k, v]) => { if (k === 'class') e.className = v; else if (k === 'text') e.textContent = v; else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v); }); kids.flat().forEach((k) => k != null && e.append(k.nodeType ? k : document.createTextNode(String(k)))); return e; };
  function card(id) {
    const box = mk('div', { class: 'card gen' });
    getGen().then((G) => {
      const P = problem(G, id);
      if (!P || !P.slots.length) { box.remove(); return; }
      const out = mk('div', { class: 'gen-out', 'aria-live': 'polite' });
      const temp = mk('input', { type: 'range', min: '0.2', max: '3', step: '0.1', value: '1', 'aria-label': 'Randomness (temperature)' });
      const tval = mk('span', { class: 'mono small', text: '1.0' });
      temp.addEventListener('input', () => { tval.textContent = (+temp.value).toFixed(1); });
      const go = mk('button', { class: 'btn', type: 'button', text: 'Generate a reading' });
      const meta = mk('p', { class: 'small muted' });
      const log = mk('ol', { class: 'gen-log small' }); const logBox = mk('details', { class: 'gen-logbox' }, mk('summary', { class: 'small', text: 'Hypotheses generated so far (0)' }), log);
      const copy = mk('button', { class: 'chip', type: 'button', text: 'Copy all' });
      copy.addEventListener('click', () => { const t = [...log.children].map((li, i) => (i + 1) + '. ' + li.textContent).join('\n'); if (navigator.clipboard) navigator.clipboard.writeText(id + '\n' + t); copy.textContent = 'Copied'; setTimeout(() => { copy.textContent = 'Copy all'; }, 1500); });
      logBox.append(copy);
      let seed = 1;
      function render(S, M) {
        out.replaceChildren(...P.T.lines.map((line, li) => {
          const row = mk('div', { class: 'gen-line' });
          let si = P.slots.findIndex((s) => s.line === li);
          line.forEach((tok) => {
            if (tok.t === 'w') {
              const s = P.slots[si], c = s.C[S[si]], pct = M ? Math.round(100 * s.C.reduce((a, x, j) => a + (x.k === c.k ? M[si][j] : 0), 0)) : null;
              row.append(mk('span', { class: 'gen-w k-' + c.k.replace(/[^a-z]/gi, ''), title: tok.s }, mk('span', { class: 'gen-src mono', text: tok.s }), ' ', c.g, pct != null ? mk('sup', { class: 'gen-pct', text: pct + '%' }) : ''));
              si++;
            } else if (tok.t === 'l') row.append(mk('span', { class: 'gen-l', title: tok.s, text: tok.g === tok.s ? tok.s + ' (sign)' : tok.g }));
            else row.append(mk('span', { class: 'gen-n mono', text: tok.s }));
          });
          return row;
        }));
      }
      go.addEventListener('click', () => {
        go.disabled = true; const T = +temp.value; const rnd = mulberry(Date.now() & 0xffffff); seed++;
        const S = randomState(P, rnd); let k = 0; const frames = 45;
        meta.textContent = 'Annealing…';
        (function step() {
          const t = T * (1 + 6 * (1 - k / frames));
          sweep(P, S, t, rnd); render(S, null); k++;
          if (k < frames) { requestAnimationFrame(step); return; }
          const M = marginals(P, T, 300, 25, seed);
          render(S, M);
          const per = S.map((c, i) => P.slots[i].C.reduce((a, x, j) => a + (x.k === P.slots[i].C[c].k ? M[i][j] : 0), 0)); const avg = per.reduce((a, b) => a + b, 0) / per.length;
          meta.textContent = `Model support for this reading: ${Math.round(100 * avg)}% (average over its ${per.length} word${per.length === 1 ? '' : 's'} of how often 300 runs at randomness ${T.toFixed(1)} land on the same kind of reading; the wording within a kind is a free pick). Press again for another hypothesis.`;
          log.append(mk('li', { text: P.slots.map((s, i) => s.word + ' = ' + s.C[S[i]].g).join('; ') + ` (support ${Math.round(100 * avg)}%, randomness ${T.toFixed(1)})` }));
          logBox.querySelector('summary').textContent = `Hypotheses generated so far (${log.children.length})`;
          go.disabled = false;
        })();
      });
      box.append(mk('h3', { text: 'Hypothesis generator' }),
        mk('p', { class: 'small muted', text: 'Each press draws a reading for every word at once and anneals it against the tablet rules: the same word reads the same, neighbouring list entries tend to share a kind, a heading differs from its entries. Settled words (KU-RO "total", KI-RO "owed", known places) stay fixed. Goods signs are shown in English. This is a hypothesis machine, not a translation: on Linear B, readings this model calls likely were right only about 60% of the time.' }),
        mk('div', { class: 'gen-ctl' }, go, mk('label', { class: 'small', title: 'Low: the model sticks to its favourite readings. High: it explores unlikely ones.' }, 'Randomness ', temp, ' ', tval)), out, meta, logBox);
    }).catch(() => box.remove());
    return box;
  }
  window.LAGen = { card, ...api };
})();
