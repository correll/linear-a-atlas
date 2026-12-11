/* Linear A Atlas — hypothesis generator (owner, 11 Dec 2026). Press a button, watch an annealing, get a reading:
   row 1 the Linear A words, row 2 the candidate reading of each word (with how often the model lands on that kind),
   row 3 the reading turned into plain English by a small rule-based expert system. A rating scores how well the English
   hangs together; "Maximise the rating" anneals again with the rating added to the model's score.
   Data: data/generator.json (analysis/generator_build.py). Hypotheses, not translations. */
(() => {
  // short candidate readings by kind (r = role used by the English rules)
  const SUB = {
    person: [['person', 'person'], ['official', 'official'], ['workers', 'workers']],
    place: [['place', 'place'], ['townsfolk', 'townsfolk']],
    transaction: [['received', 'received'], ['delivered', 'delivered'], ['allotted', 'allotted'], ['owed', 'owedv'], ['of which', 'ofwhich'], ['contributed', 'contributed']],
    other: { food: [['food', 'food']], livestock: [['animal', 'animal']], commodities: [['goods', 'goods']], none: [['goods', 'goods']] },
    religious: [['deity', 'deity'], ['offering', 'offering'], ['sacred title', 'epithet']],
  };
  const RELIG = [['deity', 'deity'], ['act', 'act'], ['offering', 'offering'], ['epithet', 'epithet'], ['offerer', 'offerer']];
  const ORIGIN = [['origin', 'origin', .55], ['offerer', 'offerer', .25], ['deity', 'deity', .2]];
  const FSHORT = { "an act of giving or pouring": 'act', "a deity's name": 'deity', 'the offering': 'offering', 'an epithet': 'epithet', 'the offerer': 'offerer' };
  const FORMULA = /A-TA-I-\*301|SA-SA-RA|U-NA-KA-NA|U-NA-RU-KA-NA|I-PI-NA-M|^SI-RU/;
  const PARTY = new Set(['person', 'official', 'workers', 'place', 'townsfolk', 'knownplace', 'deity', 'epithet']);
  const GOODSR = new Set(['food', 'animal', 'goods', 'offering', 'vessel', 'signgoods']);
  const VESSEL = { 400: ['cup', 'cups'], 401: ['two-handled cup', 'two-handled cups'], 402: ['cup', 'cups'], 403: ['chalice', 'chalices'], 404: ['one-handled cup', 'one-handled cups'],
    405: ['bucket', 'buckets'], 406: ['lidded bucket', 'lidded buckets'], 407: ['basin', 'basins'], 408: ['tripod cauldron', 'tripod cauldrons'], 409: ['tripod cauldron', 'tripod cauldrons'],
    410: ['tripod cauldron', 'tripod cauldrons'], 411: ['tripod cauldron', 'tripod cauldrons'], 412: ['ewer', 'ewers'], 413: ['jug', 'jugs'], 414: ['squat jug', 'squat jugs'],
    415: ['jar', 'jars'], 416: ['pithos', 'pithoi'], 417: ['basket', 'baskets'], 418: ['bull-head rhyton', 'bull-head rhyta'], 815: ['cup', 'cups'] };
  const vesselOf = (num, n) => { const v = VESSEL[+num]; return v ? (n === 1 ? v[0] : v[1]) : 'vessels (*' + num + ')'; };
  const VERB = new Set(['received', 'delivered', 'allotted', 'owedv', 'ofwhich', 'contributed']);
  const knownRole = (g) => (/grand total/i.test(g) ? 'grandtotal' : /total/i.test(g) ? 'total' : /owed|deficit/i.test(g) ? 'owed' : 'knownplace');
  const shortKnown = (g) => g.split(/[,(]/)[0].trim().replace(/^(a|an|the) /i, '');

  function problem(G, id) {
    const T = G.texts[id]; if (!T) return null;
    const slots = []; let firstWord = true; let ord = 0;
    T.lines.forEach((line, li) => line.forEach((tok, ti) => {
      tok.ord = ord++;
      if (tok.t !== 'w') return;
      const next = line[ti + 1]; const numAfter = !!next && (next.t === 'n' || (next.t === 'l' && line[ti + 2] && line[ti + 2].t === 'n'));
      const prevWord = slots.length ? slots[slots.length - 1] : null;
      let C = [];
      const known = G.words[tok.s];
      const vm = tok.s.match(/^\*(\d{3})-?VS(?:-(.+))?$|^\*(\d{3})VS(?:-(.+))?$|^\*(815|4[01]\d)-(.+)$/), gm = tok.s.match(/^\*([5-9]\d\d)[A-Z]?-(.+)$/);
      if (vm) { const num = vm[1] || vm[3] || vm[5]; C = [{ g: vesselOf(num, 2), k: 'known', r: 'vessel', p: 1, sign: num, name: vm[2] || vm[4] || vm[6] || '' }]; }
      else if (gm) C = [{ g: 'goods', k: 'known', r: 'signgoods', p: 1, sign: gm[1], name: gm[2] }];
      else if (known && known[0].k === 'known') C = [{ g: shortKnown(known[0].g), k: 'known', r: knownRole(known[0].g), p: 1, full: known[0].g }];
      else if (T.reg === 'religious' && prevWord && /A-TA-I-\*301/.test(prevWord.word) && !FORMULA.test(tok.s)) C = ORIGIN.map(([g, r, p]) => ({ g, k: r, r, p }));
      else if (known && known[0].k === 'formula') C = known.map((c) => { const r = FSHORT[c.g] || 'epithet'; return { g: r, k: r, r, p: c.p }; });
      else if (T.reg === 'religious') C = RELIG.map(([g, r]) => ({ g, k: r, r, p: 1 / RELIG.length }));
      else {
        let base;
        if (known) base = Object.fromEntries(known.map((c) => [c.k, c.p]));
        else if (numAfter) base = { person: .45, place: .25, other: .15, transaction: .15 };
        else if (firstWord) base = { place: .3, transaction: .3, person: .2, other: .2 };
        else base = { person: .25, place: .25, other: .25, transaction: .25 };
        Object.entries(base).forEach(([k, p]) => {
          const subs = k === 'other' ? SUB.other[T.fam || 'none'] : SUB[k];
          if (!subs) return;
          subs.forEach(([g, r]) => C.push({ g, k, r, p: p / subs.length }));
        });
      }
      slots.push({ word: tok.s, ord: tok.ord, line: li, entry: numAfter, heading: firstWord && !numAfter, C, lp: C.map((c) => Math.log(Math.max(c.p, 1e-6))) });
      firstWord = false;
    }));
    const pairs = [];
    slots.forEach((a, i) => slots.forEach((b, j) => {
      if (j <= i) return;
      if (a.word === b.word) pairs.push([i, j, 'same', 3]);
      else if (a.entry && b.entry && j === i + 1) pairs.push([i, j, 'kind', .8]);
      else if (a.heading && b.entry && j === i + 1) pairs.push([i, j, 'differ', .6]);
    }));
    const flat = T.lines.flatMap((line, li) => line.map((tok) => ({ ...tok, li })));
    return { id, T, slots, pairs, flat, slotAt: new Map(slots.map((s, i) => [s.ord, i])) };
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

  // ---- the expert system: a reading -> plain English
  const nice = (w) => { const s = w.split('-').join('').toLowerCase(); return s.charAt(0).toUpperCase() + s.slice(1); };
  const lower = (w) => w.split('-').join('').toLowerCase();
  const FR = { '¹⁄₂': '½', '¹⁄₄': '¼', '³⁄₄': '¾', '¹⁄₃': '⅓', '²⁄₃': '⅔', '¹⁄₅': '⅕', '¹⁄₆': '⅙', '¹⁄₈': '⅛', '¹⁄₁₀': '⅒' };
  const joinNums = (ns) => {
    let whole = 0, hasWhole = false; const fr = [];
    ns.forEach((x) => { if (/^\d+$/.test(x)) { whole += +x; hasWhole = true; } else { const k = x.replace(/^≈ ?/, ''); fr.push((/^≈/.test(x) ? '~' : '') + (FR[k] || k)); } });
    return (hasWhole ? String(whole) : '') + fr.join('');
  };
  const unitTxt = (g) => g.replace(' (unidentified)', '');
  function subject(word, c) {
    const n = nice(word);
    switch (c.r) {
      case 'person': return n;
      case 'official': return 'the official ' + n;
      case 'workers': return 'the ' + n + ' workers';
      case 'place': return n;
      case 'townsfolk': return 'the people of ' + n;
      case 'food': return lower(word) + ' (a food)';
      case 'animal': return lower(word) + ' (animals)';
      case 'goods': return lower(word) + ' (goods)';
      case 'knownplace': return c.g;
      case 'owed': return 'owed';
      case 'total': return 'total';
      case 'grandtotal': return 'grand total';
      case 'vessel': return (c.name ? lower(c.name) + ' ' : '') + vesselOf(c.sign, 2);
      case 'signgoods': return lower(c.name) + ' (*' + c.sign + ')';
      case 'deity': return 'the deity ' + n;
      case 'offering': return lower(word) + ' (an offering)';
      case 'epithet': return 'the sacred ' + n;
      default: return n;
    }
  }
  const VERBTXT = { received: 'received', delivered: 'delivered', allotted: 'allotted', owedv: 'owed', ofwhich: 'of which', contributed: 'contributed' };
  function englishAdmin(P, S) {
    const items = []; let head = [], unit = null, started = false;
    const F = P.flat; let i = 0;
    const numsFrom = (j) => { const ns = []; const li = F[j] ? F[j].li : -1; while (F[j] && F[j].t === 'n' && F[j].li === li) ns.push(F[j++].s); return [ns, j]; };
    const goodsLike = (c) => GOODSR.has(c.r);
    while (i < F.length) {
      const tok = F[i];
      if (tok.t === 'l' && !started) { if (tok.g !== tok.s) unit = unit || unitTxt(tok.g); i++; continue; }
      if (tok.t === 'w') {
        const si = P.slotAt.get(tok.ord), c = P.slots[si].C[S[si]];
        let j = i + 1, lg = null;
        if (F[j] && F[j].t === 'l' && F[j].li === tok.li) { lg = F[j].g !== F[j].s ? unitTxt(F[j].g) : '*' + F[j].s.replace(/^\*/, ''); j++; }
        let [nums, j2] = F[j] && F[j].li === tok.li ? numsFrom(j) : [[], j]; j = j2;
        if (!nums.length && F[j] && F[j].t === 'n' && F[j].li === tok.li + 1) { [nums, j2] = numsFrom(j); j = j2; }   // amount written on the next line
        if (!nums.length) {
          if (!started) { head.push(c); if (lg) unit = unit || lg; }
          else items.push({ sub: true, text: (VERB.has(c.r) ? VERBTXT[c.r] : subject(tok.s, c)) + ':' });
          i = j; continue;
        }
        started = true;
        const amt = joinNums(nums);
        if (c.r === 'total' || c.r === 'grandtotal') items.push({ total: true, text: (c.r === 'grandtotal' ? 'Grand total ' : 'Total ') + amt + (lg ? ' ' + lg : '') });
        else if (c.r === 'owed') items.push({ text: 'still owed ' + amt + (lg ? ' ' + lg : '') });
        else if (VERB.has(c.r)) items.push({ text: VERBTXT[c.r] + ' ' + amt + (lg ? ' ' + lg : '') });
        else if (goodsLike(c)) items.push({ text: amt + ' ' + (c.r === 'vessel' && amt === '1' ? (c.name ? lower(c.name) + ' ' : '') + vesselOf(c.sign, 1) : subject(tok.s, c)) + (lg ? ' (' + lg + ')' : '') });
        else items.push({ text: subject(tok.s, c) + ' ' + amt + (lg ? ' ' + lg : '') });
        i = j; continue;
      }
      if (tok.t === 'n') { const [ns, j] = numsFrom(i); const prev = items[items.length - 1]; const txt = joinNums(ns); if (prev && !prev.total && !prev.sub) prev.text += ' + ' + txt; else items.push({ text: txt }); started = true; i = j; continue; }
      if (tok.t === 'l') {
        const vn = tok.s.match(/^\*(815|4[01]\d)(?:VAS|-?VS)?(?:\+.*)?$/); const [ns, j] = F[i + 1] && F[i + 1].li === tok.li ? numsFrom(i + 1) : [[], i + 1];
        const u = vn ? vesselOf(vn[1], ns.length && joinNums(ns) === '1' ? 1 : 2) : tok.g !== tok.s ? unitTxt(tok.g) : '*' + tok.s.replace(/^\*/, '');
        const txt = ns.length ? joinNums(ns) + ' ' + u : u; const prev = items[items.length - 1];
        if (prev && !prev.total && !prev.sub) prev.text += ', ' + txt; else items.push({ text: txt });
        started = true; i = j; continue;
      }
      i++;
    }
    const wordOf = (c) => P.slots.find((s) => s.C.includes(c)).word;
    let h = '';
    if (head.length) {
      const parts = head.map((c) => {
        const w = wordOf(c);
        if (VERB.has(c.r)) return VERBTXT[c.r];
        if (c.r === 'place') return 'from ' + nice(w);
        if (c.r === 'knownplace') return 'from ' + c.g;
        if (c.r === 'townsfolk') return 'from the people of ' + nice(w);
        if (c.r === 'official') return 'for the official ' + nice(w);
        if (c.r === 'person') return 'for ' + nice(w);
        if (c.r === 'workers') return 'for the ' + nice(w) + ' workers';
        if (c.r === 'deity') return 'for the deity ' + nice(w);
        if (c.r === 'epithet') return 'for the sacred ' + nice(w);
        if (c.r === 'owed') return 'owed';
        return subject(w, c);
      });
      h = parts.join(', ');
    }
    if (unit) h = unit.charAt(0).toUpperCase() + unit.slice(1) + (h ? ', ' + h : '');
    const body = items.filter((x) => !x.total).reduce((a, x, k, arr) => a + x.text + (k === arr.length - 1 ? '' : x.sub ? ' ' : '; '), '');
    const tot = items.filter((x) => x.total).map((x) => x.text).join('. ');
    let out = (h ? h.charAt(0).toUpperCase() + h.slice(1) + (body || tot ? ': ' : '') : '') + body + (tot ? (body ? '. ' : '') + tot : '');
    out = out.trim(); if (out) out = out.charAt(0).toUpperCase() + out.slice(1) + (/[.]$/.test(out) ? '' : '.');
    return out;
  }
  function englishRelig(P, S) {
    const R = {}; P.slots.forEach((s, i) => { const c = s.C[S[i]]; (R[c.r] = R[c.r] || []).push(s.word); });
    const nm = (k) => (R[k] || []).map(nice);
    const offerer = nm('offerer'), origin = nm('origin'), deity = nm('deity'), act = R.act || [], offering = (R.offering || []).map(lower), epi = (R.epithet || []).map(lower);
    let s = (offerer.length ? offerer.join(' and ') : 'Someone') + (origin.length ? ' from ' + origin.join(' and ') : '');
    s += act.length ? ' offers' : ' brings';
    s += offering.length ? ' ' + offering.map((o) => 'the ' + o).join(' and ') + ' offering' : ' an offering';
    s += deity.length ? ' to ' + deity.join(' and ') : '';
    if (epi.length) s += ', ' + epi.map((e) => 'the ' + e + ' one').join(', ');
    if (act.length > 1) s += ' (and again: ' + act.slice(1).map(lower).join(', ') + ')';
    return s + '.';
  }
  const english = (P, S) => (P.T.reg === 'religious' ? englishRelig(P, S) : englishAdmin(P, S));

  // ---- rating: how well the English hangs together (0-100), with reasons
  function rating(P, S) {
    const why = []; let got = 0, max = 0;
    const rule = (ok, w, txt) => { max += w; if (ok) got += w; why.push((ok ? '✓ ' : '✗ ') + txt); };
    const C = P.slots.map((s, i) => s.C[S[i]]);
    if (P.T.reg === 'religious') {
      const n = (r) => C.filter((c) => c.r === r).length;
      rule(n('act') === 1, 2, 'exactly one act (offers / pours)');
      rule(n('deity') === 1, 2, 'exactly one deity');
      rule(n('offering') >= 1 && n('offering') <= 2, 1, 'an offering is named');
      rule(n('offerer') + n('origin') >= 1, 1, 'someone or somewhere makes the offering');
      rule(n('offerer') <= 1, 1, 'at most one offerer');
      const ia = C.findIndex((c) => c.r === 'act'), io = C.findIndex((c) => c.r === 'offering');
      rule(ia >= 0 && io >= 0 && ia < io, 1, 'the act comes before the offering');
    } else {
      const heads = P.slots.map((s, i) => [s, C[i]]).filter(([s]) => s.heading);
      const ents = P.slots.map((s, i) => [s, C[i]]).filter(([s, c]) => s.entry && c.k !== 'known');
      if (heads.length) rule(heads.every(([, c]) => !['person', 'workers'].includes(c.r)), 1, 'the heading names a place, an office, goods or a transaction');
      if (ents.length) {
        const recv = ents.filter(([, c]) => PARTY.has(c.r) || GOODSR.has(c.r)).length;
        rule(recv / ents.length >= .7, 2, 'list entries are people, places or goods (' + recv + ' of ' + ents.length + ')');
        const kinds = new Set(ents.map(([, c]) => (PARTY.has(c.r) ? 'party' : GOODSR.has(c.r) ? 'goods' : 'verb')));
        rule(kinds.size === 1, 2, 'the list is all of one kind');
        rule(ents.filter(([, c]) => VERB.has(c.r)).length <= 1, 1, 'at most one transaction word inside the list');
      }
      rule(C.filter((c) => c.r === 'total').length <= 1 + P.slots.filter((s) => s.word === 'KU-RO').length, 1, 'no extra totals');
    }
    return { score: max ? Math.round(100 * got / max) : 100, why };
  }

  function sweep(P, S, T, rnd, w = 0) {
    const f = (X) => energy(P, X) + (w ? w * rating(P, X).score / 100 : 0);
    for (let i = 0; i < P.slots.length; i++) {
      const n = P.slots[i].C.length; if (n < 2) continue;
      const old = S[i], e0 = f(S); S[i] = Math.floor(rnd() * n); if (S[i] === old) continue;
      const e1 = f(S);
      if (e1 < e0 && rnd() >= Math.exp((e1 - e0) / T)) S[i] = old;
    }
  }
  function mulberry(seed) { return () => { seed |= 0; seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function randomState(P, rnd) { return P.slots.map((s) => Math.floor(rnd() * s.C.length)); }
  function marginals(P, T, runs = 300, sweeps = 25, seed = 1) {
    const rnd = mulberry(seed); const M = P.slots.map((s) => new Array(s.C.length).fill(0));
    for (let r = 0; r < runs; r++) {
      const S = randomState(P, rnd);
      for (let k = 0; k < sweeps; k++) sweep(P, S, Math.max(T, 0.05) * (1 + 4 * Math.max(0, 1 - k / (sweeps * .7))), rnd);
      S.forEach((c, i) => { M[i][c] += 1 / runs; });
    }
    return M;
  }
  const kindShare = (P, M, i, c) => P.slots[i].C.reduce((a, x, j) => a + (x.k === P.slots[i].C[c].k ? M[i][j] : 0), 0);
  const api = { problem, energy, sweep, marginals, randomState, mulberry, english, rating, kindShare };
  if (typeof module !== 'undefined') module.exports = api;
  if (typeof window === 'undefined') return;

  // ---- UI
  let GEN = null;
  const getGen = () => (GEN = GEN || fetch('data/generator.json').then((r) => r.json()));
  const mk = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); Object.entries(attrs).forEach(([k, v]) => { if (k === 'class') e.className = v; else if (k === 'text') e.textContent = v; else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v); }); kids.flat().forEach((k) => k != null && e.append(k.nodeType ? k : document.createTextNode(String(k)))); return e; };
  function card(id) {
    const box = mk('div', { class: 'card gen' });
    getGen().then((G) => {
      const P = problem(G, id);
      if (!P || !P.slots.length) { box.remove(); return; }
      const grid = mk('div', { class: 'gen-grid', 'aria-live': 'polite' });
      const eng = mk('p', { class: 'gen-eng' });
      const temp = mk('input', { type: 'range', min: '0.2', max: '3', step: '0.1', value: '1', 'aria-label': 'Randomness (temperature)' });
      const tval = mk('span', { class: 'mono small', text: '1.0' });
      temp.addEventListener('input', () => { tval.textContent = (+temp.value).toFixed(1); });
      const go = mk('button', { class: 'btn', type: 'button', text: 'Generate a reading' });
      const best = mk('button', { class: 'btn ghost', type: 'button', text: 'Maximise the rating', disabled: 'disabled' });
      const meta = mk('p', { class: 'small muted' });
      const rate = mk('details', { class: 'gen-rate small' });
      const log = mk('ol', { class: 'gen-log small' }); const logSum = mk('summary', { class: 'small', text: 'Hypotheses generated so far (0)' });
      const copy = mk('button', { class: 'chip', type: 'button', text: 'Copy all' });
      copy.addEventListener('click', () => { const t = [...log.children].map((li, i) => (i + 1) + '. ' + li.textContent).join('\n'); if (navigator.clipboard) navigator.clipboard.writeText(id + '\n' + t); copy.textContent = 'Copied'; setTimeout(() => { copy.textContent = 'Copy all'; }, 1500); });
      const logBox = mk('details', { class: 'gen-logbox' }, logSum, log, copy);
      let S = null, seed = 1;
      function render(S, M) {
        const cols = [];
        P.flat.forEach((tok, n) => {
          if (n && tok.li !== P.flat[n - 1].li) cols.push(mk('div', { class: 'gen-col gen-sep', 'aria-hidden': 'true' }, mk('span', { text: '|' }), mk('span', { text: '' })));
          if (tok.t === 'w') {
            const si = P.slotAt.get(tok.ord), c = P.slots[si].C[S[si]], pct = M ? Math.round(100 * kindShare(P, M, si, S[si])) : null;
            cols.push(mk('div', { class: 'gen-col' }, mk('span', { class: 'gen-la mono', text: tok.s }), mk('span', { class: 'gen-c k-' + c.r }, c.g, pct != null ? mk('sup', { class: 'gen-pct', text: pct + '%' }) : '')));
          } else if (tok.t === 'l') { const vn = tok.s.match(/^\*(815|4[01]\d)/); cols.push(mk('div', { class: 'gen-col' }, mk('span', { class: 'gen-la mono', text: tok.s }), mk('span', { class: 'gen-l', text: vn ? vesselOf(vn[1], 2) : tok.g !== tok.s ? tok.g : 'sign' }))); }
          else cols.push(mk('div', { class: 'gen-col' }, mk('span', { class: 'gen-la mono', text: tok.s }), mk('span', { class: 'gen-n mono', text: tok.s })));
        });
        grid.replaceChildren(mk('div', { class: 'gen-lab small muted' }, mk('span', { text: 'Linear A' }), mk('span', { text: 'Reading' })), ...cols);
        eng.textContent = english(P, S);
      }
      function finish(T, label) {
        const M = marginals(P, T, 300, 25, seed); render(S, M);
        const per = S.map((c, i) => kindShare(P, M, i, c)); const avg = per.reduce((a, b) => a + b, 0) / per.length;
        const R = rating(P, S);
        meta.textContent = `Model support ${Math.round(100 * avg)}% (how often 300 runs at randomness ${T.toFixed(1)} land on the same kind of reading, averaged over the words). English rating ${R.score}/100.`;
        rate.replaceChildren(mk('summary', { text: 'Why this rating' }), mk('ul', {}, ...R.why.map((w) => mk('li', { text: w }))));
        log.append(mk('li', { text: `${english(P, S)} [support ${Math.round(100 * avg)}%, rating ${R.score}${label ? ', ' + label : ''}, randomness ${T.toFixed(1)}]` }));
        logSum.textContent = `Hypotheses generated so far (${log.children.length})`;
        go.disabled = false; best.disabled = false;
      }
      function animate(w, label) {
        go.disabled = true; best.disabled = true; const T = +temp.value; const rnd = mulberry((Date.now() & 0xffffff) + seed); seed++;
        if (!S || !w) S = randomState(P, rnd);
        let k = 0; const frames = 45; meta.textContent = w ? 'Annealing towards a higher rating…' : 'Annealing…';
        (function step() {
          const t = (w ? Math.min(T, .6) : T) * (1 + (w ? 2 : 6) * (1 - k / frames));
          sweep(P, S, t, rnd, w); render(S, null); k++;
          if (k < frames) { requestAnimationFrame(step); return; }
          finish(T, label);
        })();
      }
      go.addEventListener('click', () => animate(0, ''));
      best.addEventListener('click', () => animate(6, 'rating maximised'));
      box.append(mk('h3', { text: 'Hypothesis generator' }),
        mk('p', { class: 'small muted', text: 'Each press draws a reading for every word at once and anneals it against the tablet rules (the same word reads the same, list entries tend to share a kind, a heading differs from its entries); settled words stay fixed. A small rule-based expert system turns the reading into English, and rates how well it hangs together. These are hypotheses, not translations. Tested on Linear B, a kind that comes up in half the runs or more was right about four times in five; below half, about half the time.' }),
        mk('p', { class: 'small' }, mk('a', { class: 'gen-how', href: '#/evidence/generator', text: 'How the generator works, and how far to trust it →' })),
        mk('div', { class: 'gen-ctl' }, go, best, mk('label', { class: 'small', title: 'Low: the model sticks to its favourite readings. High: it explores unlikely ones.' }, 'Randomness ', temp, ' ', tval)),
        mk('div', { class: 'gen-scroll' }, grid), mk('div', { class: 'gen-englab small muted', text: 'In English' }), eng, meta, rate, logBox);
    }).catch(() => box.remove());
    return box;
  }
  window.LAGen = { card, ...api };
})();
