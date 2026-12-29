/* Linear A Atlas — plain JS + d3 v7 */
(() => {
  const DATA = 'data/';
  const cache = {};
  const load = (f) => (cache[f] = cache[f] || fetch(DATA + f + '.json').then((r) => { if (!r.ok) throw new Error(f); return r.json(); }));
  const $ = (s, root = document) => root.querySelector(s);
  const $$ = (s, root = document) => [...root.querySelectorAll(s)];
  const el = (tag, attrs = {}, ...kids) => {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === 'class') e.className = v; else if (k === 'text') e.textContent = v; else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v);
    }
    kids.flat().forEach((k) => k != null && k !== '' && e.append(k.nodeType ? k : document.createTextNode(String(k))));
    return e;
  };
  const safeUrl = (u) => (/^https?:\/\//.test(u || '') ? u : null);
  const fmt = d3.format(',');
  const debounce = (fn, ms) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; };
  const GROUPS = ['Administrative clay', 'Sealing devices', 'Religious / votive', 'Pottery & graffiti', 'Other'];
  const GCOL = { 'Administrative clay': '#a33a2b', 'Sealing devices': '#2a5b8a', 'Religious / votive': '#c8892f', 'Pottery & graffiti': '#6b7738', Other: '#8b7f6e' };
  const gcol = (g) => GCOL[g] || GCOL.Other;
  const CLUSTER_COL = ['#a33a2b', '#2a5b8a', '#c8892f', '#6b7738', '#7b4a7a', '#1c3b57', '#d06a3a', '#3f8a8a', '#9c7a2e', '#5a6e9c', '#b04b6a', '#4c7a3d', '#8b7f6e', '#2a231c'];
  const STATUS = { holds: 'Holds', against: 'Against', open: 'Open' };
  const natural = (a, b) => a.localeCompare(b, 'en', { numeric: true });

  let OBJ = [], OBJMAP = new Map();
  const objects = async () => { if (!OBJ.length) { OBJ = await load('objects'); OBJMAP = new Map(OBJ.map((o) => [o.id, o])); } return OBJ; };

  /* ---------- router ---------- */
  /* Organising principle: place -> text -> word -> evidence. Four top tabs; every page links to the others. */
  const pages = ['home', 'place', 'atlas', 'text', 'words', 'word', 'key', 'meaning', 'knowledge', 'seals', 'clues', 'stats', 'hypotheses', 'findings', 'literature', 'data', 'generator', 'join', 'news'];
  const TOP = { home: 'places', place: 'places', atlas: 'texts', text: 'texts', words: 'words', word: 'words' };
  const EVID = [['key', 'Key findings'], ['news', 'News'], ['hypotheses', 'Hypotheses'], ['findings', 'Findings'], ['stats', 'Statistics'], ['seals', 'Seals'], ['clues', 'Archaeology clues'], ['meaning', 'Meaning map'], ['knowledge', 'Knowledge graph'], ['literature', 'Literature'], ['generator', 'Hypothesis generator'], ['data', 'Data & methods'], ['join', 'Join in']];
  const ALIAS = { '': 'home', places: 'home', texts: 'atlas', evidence: 'key' };
  const rendered = {};
  function route() {
    const h = location.hash.replace(/^#\/?/, '');
    let [p, ...rest] = h.split('/'); let id = rest.join('/');
    if (p === 'evidence' && id) { p = id.split('/')[0]; id = id.split('/').slice(1).join('/'); }
    p = ALIAS[p] ?? p;
    if (p === 'atlas' && id) p = 'text';
    if (p === 'words' && id) p = 'word';
    const page = pages.includes(p) ? p : 'home';
    pages.forEach((x) => $('#page-' + x).classList.toggle('on', x === page));
    const top = TOP[page] || 'evidence';
    $$('[data-nav]').forEach((a) => a.classList.toggle('on', a.dataset.nav === top));
    const en = $('#evnav'); en.hidden = top !== 'evidence';
    if (top === 'evidence') en.replaceChildren(...EVID.map(([k, t]) => el('a', { href: '#/evidence/' + k, class: k === page ? 'on' : null, text: t })));
    hideHover();
    if (page === 'text') { renderText(decodeURIComponent(id)); window.scrollTo({ top: 0 }); return; }
    if (page === 'word') { renderWordPage(decodeURIComponent(id)); window.scrollTo({ top: 0 }); return; }
    if (page === 'place') { renderPlace(decodeURIComponent(id)); window.scrollTo({ top: 0 }); return; }
    if (page === 'clues') { renderClues(decodeURIComponent(id)); window.scrollTo({ top: 0 }); return; }
    if (!rendered[page]) { rendered[page] = true; ({ home: renderMap, key: renderKey, atlas: renderAtlas, meaning: renderMeaning, words: renderWords, knowledge: renderKnowledge, seals: renderSeals, stats: renderStats, hypotheses: renderHypotheses, findings: renderFindings, literature: renderLiterature, data: renderData, generator: () => {}, join: renderJoin, news: renderNews })[page](); }
    if (page === 'knowledge' && id) { const go = () => showEntity(decodeURIComponent(id)); if (KG) go(); else load('knowledge').then(() => setTimeout(go, 50)); }
    else window.scrollTo({ top: 0 });
  }
  window.addEventListener('hashchange', route);

  /* ---------- tooltips ---------- */
  function tipFor(box) {
    const t = el('div', { class: 'tip', hidden: true }); box.append(t);
    return {
      show(ev, title, lines) {
        t.replaceChildren(el('b', { text: title }), ...lines.filter(Boolean).map((l) => el('div', { text: l })));
        t.hidden = false;
        const [x, y] = d3.pointer(ev, box), w = box.clientWidth;
        t.style.left = Math.max(4, Math.min(w - t.offsetWidth - 4, x + 12)) + 'px';
        t.style.top = Math.max(4, y - t.offsetHeight - 10) + 'px';
      },
      hide() { t.hidden = true; },
    };
  }
  const HC = $('#hovercard');
  function hoverObject(ev, o) {
    const src = o.drawing || o.photo;
    HC.replaceChildren(
      el('div', { class: 'hi' }, src ? el('img', { src, alt: '' }) : el('span', { style: 'font-family:var(--lina);font-size:2rem;color:var(--stone)', text: '𐘀' })),
      el('div', { class: 'hb' }, el('b', { text: o.id }), el('div', { text: [o.object, o.site, o.period].filter(Boolean).join(' · ') }),
        o.findspot ? el('div', { class: 'muted', text: o.findspot }) : '', o.reading ? el('div', { class: 'r', text: o.reading }) : '', o.seal ? el('div', { class: 'muted', text: o.seal }) : '', o.commodities ? el('div', { class: 'muted', text: 'Goods: ' + o.commodities.join(', ') }) : ''));
    HC.hidden = false;
    const W = window.innerWidth, H = window.innerHeight, w = 240, h = HC.offsetHeight || 260;
    let x = ev.clientX + 16, y = ev.clientY + 16;
    if (x + w > W - 8) x = ev.clientX - w - 16;
    if (y + h > H - 8) y = Math.max(8, ev.clientY - h - 16);
    HC.style.left = x + 'px'; HC.style.top = y + 'px';
  }
  const hideHover = () => { HC.hidden = true; };

  /* ---------- object panel ---------- */
  let LINKS = null;
  function openObject(id) { location.hash = '#/text/' + encodeURIComponent(id); }
  const placeLink = (site) => el('a', { href: '#/place/' + encodeURIComponent(site), text: site });
  const wordHref = (w) => '#/word/' + encodeURIComponent(w);
  async function renderText(id) {
    await objects();
    const P = $('#text-page');
    const o = OBJMAP.get(id);
    if (!o) { P.replaceChildren(el('p', { class: 'muted', text: 'No such object: ' + id })); return; }
    const AN = (await load('annotations'))[id];
    const head = el('div', { class: 'texthead' },
      el('div', { class: 'kicker' }, el('a', { href: '#/texts', text: 'Texts' }), ' · ', placeLink(o.site)),
      el('h2', {}, o.id, AN && AN.score != null ? el('span', { class: 'understood b-' + AN.colour, title: 'Share of its words and signs that are understood', text: Math.round(AN.score * 100) + '% understood' }) : ''),
      el('div', { class: 'sub', text: [o.object, o.period, o.scribe, o.findspot].filter(Boolean).join(' · ') }));
    const body = el('div', { class: 'pbody' });
    const imgs = el('div', { class: 'imgs' });
    [['drawing', 'Drawing'], ['photo', 'Photo']].forEach(([k, lab]) => {
      if (!o[k]) return;
      imgs.append(el('figure', {}, el('a', { href: o[k], target: '_blank', rel: 'noopener' }, el('img', { src: o[k], alt: `${lab} of ${o.id}`, loading: 'lazy' })), el('figcaption', { text: `${lab}${o.image_credit ? ' · ' + o.image_credit : ''}` })));
    });
    const top = el('div', { class: 'textgrid' });
    top.append(imgs.childElementCount ? imgs : el('div', { class: 'imgs noimgs muted', text: 'No drawing or photo' }));
    const right = el('div', {});
    if (o.glyphs) right.append(el('h3', { class: 'caps', text: 'The text in Linear A' }), el('div', { class: 'glyphs', 'aria-label': 'Text in Linear A signs', text: o.glyphs }));
    if (AN) right.append(el('h3', { class: 'caps', text: 'Reading, word by word' }), annotatedLine(AN), legendLine());
    top.append(right); body.append(top);
    if (window.LAGen) body.append(window.LAGen.card(id));
    if (AN && AN.notes && AN.notes.length) body.append(el('h3', { text: 'Commentary' }), el('ul', { class: 'notes' }, ...AN.notes.map((n) => el('li', {}, n.text, n.finding ? [' ', el('a', { href: '#/evidence/findings', onclick: () => setTimeout(() => { const e = $('#f-' + n.finding); if (e) e.scrollIntoView({ behavior: 'smooth' }); }, 80), class: 'small', text: '[evidence]' })] : ''))));
    if (AN && AN.hand_checked) body.append(el('p', { class: 'small' }, el('b', { text: 'In the literature: ' }), AN.hand_checked.note));
    body.append(el('h3', { text: 'Record' }));
    const dl = el('dl', { class: 'kv' });
    const row = (k, v, cls) => { if (v == null || v === '' || (Array.isArray(v) && !v.length)) return; dl.append(el('dt', { text: k }), el('dd', { class: cls || null }, v)); };
    if (o.provisional) row('Status', [el('span', { class: 'flag', text: 'From the literature, not in GORILA or SigLA. ' }), o.source || '', ' ', safeUrl(o.source_url) ? el('a', { href: o.source_url, target: '_blank', rel: 'noopener', text: 'source' }) : '']);
    if (o.note) row('Note', o.note);
    if (o.reading) row('Reading', [el('span', { class: 'mono', text: o.reading }), /\b(gives|dedication|divine|favour|requesting|this)\b/.test(o.reading) ? el('div', { class: 'muted small', text: 'From lineara.xyz: logograms are shown in English, and some words carry interpretive glosses (e.g. "gives") that are not readings.' }) : '']);
    if (o.sigla_reading) row('SigLA reads', el('span', { class: 'mono', text: o.sigla_reading }));
    const wl = [...new Set((o.words || '').split(' ').filter((w) => w.includes('-')))];
    if (wl.length) row('Words', wl.map((w, i) => [i ? ', ' : '', el('a', { class: 'mono', href: wordHref(w), text: w })]).flat());
    row('Findspot', [placeLink(o.site), o.findspot ? ' · ' + o.findspot : '']);
    row('Context', o.context_note);
    row('Scribe', o.scribe);
    row('Museum', o.museum);
    row('GORILA', o.gorila);
    row('Object', [o.object, o.shape, o.material].filter(Boolean).join(' · '));
    if (o.h_cm) row('Size', `${o.h_cm} × ${o.w_cm}${o.t_cm ? ' × ' + o.t_cm : ''} cm (height × width × thickness, SigLA)`);
    row('Tablet type', o.schoep_type ? o.schoep_type + ' (Schoep 2002)' : '');
    if (o.seal) row('Seal', `${o.seal}${o.seal_motif ? ': ' + o.seal_motif : ''}${o.seal_source ? ' (' + o.seal_source + ')' : ''}`);
    row('Note', o.seal_note);
    if (o.in_linear_b) row('Also in Linear B', o.in_linear_b.join(', '), 'mono');
    if (o.commodities) row('Goods recorded', o.commodities.join(', '));
    if (o.discussed_by) row('Discussed by', o.discussed_by.join(', ') + ' (named in Younger\'s commentary)');
    const PAR = await load('linear_b_parallels');
    const pw = PAR.filter((p) => wl.includes(p.word));
    if (pw.length) row('Linear B parallels', pw.map((p, i) => [i ? '; ' : '', el('span', { class: 'mono', text: p.word }), ` ${p.kind}: `, el('span', { class: 'mono', text: p.linear_b })]).flat());
    const LO = (await load('lit_objects'))[o.id];
    if (LO && LO.length) {
      const LIT = await litMap();
      const pre = (r) => /preprint|repository/.test(r.kind);
      const LS = LO.filter(([wid]) => LIT.has(wid)).sort((a, b) => pre(LIT.get(a[0])) - pre(LIT.get(b[0])) || b[1] - a[1]);
      row('In the literature', LS.slice(0, 8).map(([wid, n], i) => { const r = LIT.get(wid); return [i ? '; ' : '', litLink(r), n > 1 ? ` (${n}×)` : '', pre(r) ? el('span', { class: 'muted', title: r.kind, text: ' [not peer-reviewed]' }) : '']; }).flat().concat(LS.length > 8 ? [` and ${LS.length - 8} more`] : []));
    }
    if (o.mark) row('Mark group', o.mark);
    if (o.cluster != null) row('Meaning-map cluster', String(o.cluster + 1));
    body.append(dl);
    const links = el('p', {});
    [['GORILA page', o.edition_link], ['Publication (PDF)', o.publication], ['lineara.xyz record & commentary', o.provisional ? null : 'https://lineara.xyz/items/' + encodeURIComponent(o.id) + '.html']].forEach(([t, u]) => {
      if (safeUrl(u)) links.append(el('a', { class: 'btn ghost', href: u, target: '_blank', rel: 'noopener', text: t }), ' ');
    });
    body.append(links);
    const rel = el('div', {}, el('p', { class: 'loading', text: 'Loading connected objects…' }));
    body.append(rel);
    P.replaceChildren(head, body);
    if (!LINKS) {
      const L = await load('object_links');
      LINKS = new Map();
      L.forEach((l) => [[l.a, l.b], [l.b, l.a]].forEach(([x, y]) => { if (!LINKS.has(x)) LINKS.set(x, []); LINKS.get(x).push({ id: y, kind: l.kind, via: l.via }); }));
    }
    const R = LINKS.get(o.id) || [];
    rel.replaceChildren();
    if (!R.length) { rel.append(el('p', { class: 'muted', text: 'No linked objects yet.' })); return; }
    rel.append(el('h3', { text: 'Connected objects' }));
    d3.groups(R, (r) => r.kind).forEach(([kind, list]) => {
      rel.append(el('p', { class: 'small muted', style: 'margin:8px 0 2px;font-weight:700', text: `${kind[0].toUpperCase() + kind.slice(1)} (${list.length})` }));
      const box = el('div', { class: 'rel' });
      list.slice(0, 48).forEach((r) => box.append(el('a', { class: 'chiplink', href: '#/text/' + encodeURIComponent(r.id), text: r.id + (kind === 'shared rare word' ? ' · ' + r.via : '') })));
      if (list.length > 48) box.append(el('span', { class: 'small muted', text: `+${list.length - 48} more` }));
      rel.append(box);
    });
  }
  function closePanel(silent) {
    const P = $('#panel');
    if (!P.classList.contains('on')) return;
    P.classList.remove('on'); P.setAttribute('aria-hidden', 'true'); $('#panel-bg').classList.remove('on');

  }
  $('#panel-bg').addEventListener('click', () => closePanel());
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') closePanel(); });

  /* ---------- MAP (home) ---------- */
  const M = { q: '', layers: { words: true, seals: true, anchors: true, places: false, artifacts: true }, hidden: new Set(), k: 1, mode: 'group' };
  const periodBin = (p) => (!p ? 'Unknown' : /^MMI(A|B)?$|^MMII$/.test(p) ? 'MM I–II' : /^MMIII/.test(p) ? 'MM III' : p === 'LMIA' ? 'LM IA' : p === 'LMIB' ? 'LM IB' : p === 'LMI' ? 'LM I' : 'Later');
  const COMS = ['grain', 'wine', 'oil', 'olives', 'figs', 'cyperus', 'people', 'livestock', 'cloth', 'none'];
  const MODES = {
    group: { cats: GROUPS, cat: (o) => (GROUPS.includes(o.group) ? o.group : 'Other'), col: gcol },
    period: { cats: ['MM I–II', 'MM III', 'LM IA', 'LM I', 'LM IB', 'Later', 'Unknown'], cat: (o) => periodBin(o.period), col: d3.scaleOrdinal(['MM I–II', 'MM III', 'LM IA', 'LM I', 'LM IB', 'Later', 'Unknown'], ['#7b4a7a', '#2a5b8a', '#3f8a8a', '#6b7738', '#a33a2b', '#c8892f', '#b9ad98']) },
    commodity: { cats: COMS, cat: (o) => (o.commodities && o.commodities[0]) || 'none', col: d3.scaleOrdinal(COMS, ['#c8892f', '#7b4a7a', '#6b7738', '#3f8a8a', '#a33a2b', '#2a5b8a', '#1c3b57', '#d06a3a', '#9c7a2e', '#cfc4ae']) },
    mark: { cats: ['*301 / ZE', 'KA / KU / SI / RO / TE / I', 'other mark', 'not a sealing'], cat: (o) => o.mark || 'not a sealing', col: d3.scaleOrdinal(['*301 / ZE', 'KA / KU / SI / RO / TE / I', 'other mark', 'not a sealing'], ['#2a5b8a', '#a33a2b', '#c8892f', '#cfc4ae']) },
    cluster: { cats: d3.range(14).map((c) => 'Cluster ' + (c + 1)).concat(['none']), cat: (o) => (o.cluster != null ? 'Cluster ' + (o.cluster + 1) : 'none'), col: (c) => (c === 'none' ? '#cfc4ae' : CLUSTER_COL[(+c.split(' ')[1] - 1) % 14]) },
  };
  const mcat = (o) => MODES[M.mode].cat(o), mcol = (o) => MODES[M.mode].col(mcat(o));
  function landOf(c) {
    let g = Array.isArray(c) ? c[0] : c;
    if (g && g.data && !g.geometry && !g.coordinates) g = g.data;
    if (g && typeof g.geometry === 'string') { try { g = { type: 'Feature', geometry: JSON.parse(g.geometry) }; } catch (e) { g = null; } }
    if (g && g.type && g.coordinates) g = { type: 'Feature', geometry: g };
    return g && g.geometry ? g : null;
  }
  const omatch = (o, q) => {
    if (!q) return true;
    if (/^CMS /i.test(q)) return (o.seal || '').toUpperCase() === q.toUpperCase();
    const Q = q.toUpperCase();
    const toks = ((o.words || '') + ' ' + (o.logograms || '')).split(' ');
    return o.id.toUpperCase() === Q || toks.some((t) => t === Q || (Q.length >= 3 && t.includes(Q))) || (o.seal || '').toUpperCase() === Q;
  };
  async function renderMap() {
    homeNews().catch(() => {});
    const [S, L, C, SL] = await Promise.all([load('sites'), load('links'), load('coastline'), load('seal_links')]);
    await objects();
    const box = $('#map');
    const W = box.clientWidth || 1000, H = box.clientHeight || 640;
    const AEG = [[21.2, 34.6], [28.6, 41.0]], CRETE = [[23.45, 34.85], [26.35, 35.68]];
    const proj = d3.geoMercator().fitExtent([[10, 10], [W - 10, H - 10]], { type: 'MultiPoint', coordinates: AEG });
    const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${W} ${H}`).attr('preserveAspectRatio', 'xMidYMid meet').attr('role', 'img').attr('aria-label', 'Zoomable map of Linear A findspots and inscriptions');
    const root = svg.append('g');
    const land = landOf(C);
    if (land) root.append('path').attr('d', d3.geoPath(proj)(land)).attr('fill', '#efe4cc').attr('stroke', '#b9a47c').attr('stroke-width', 0.8).attr('vector-effect', 'non-scaling-stroke');
    const counts = d3.group(OBJ, (o) => o.site);
    const sites = S.filter((s) => s.on_map).map((s) => {
      const [x, y] = proj([s.lon, s.lat]);
      const objs = (counts.get(s.site) || []).slice().sort((a, b) => GROUPS.indexOf(a.group) - GROUPS.indexOf(b.group) || natural(a.id, b.id));
      const dom = objs.length ? d3.greatest(d3.rollups(objs, (v) => v.length, (o) => o.group), (d) => d[1])[0] : null;
      return { ...s, x, y, objs, n: objs.length, dom, cx: x, cy: y };
    }).filter((s) => s.n);
    const by = new Map(sites.map((s) => [s.site, s]));
    const tip = tipFor(box.parentElement);
    const gWords = root.append('g'), gSeals = root.append('g'), gLead = root.append('g'), gSites = root.append('g'), gObj = root.append('g'), gLab = root.append('g');
    gWords.selectAll('line').data(L.filter((e) => by.has(e.a) && by.has(e.b))).join('line')
      .attr('x1', (e) => by.get(e.a).x).attr('y1', (e) => by.get(e.a).y).attr('x2', (e) => by.get(e.b).x).attr('y2', (e) => by.get(e.b).y)
      .attr('stroke', '#7d7060').attr('stroke-opacity', 0.3).attr('stroke-width', (e) => 0.6 + Math.sqrt(e.shared) * 0.8).attr('vector-effect', 'non-scaling-stroke')
      .on('pointermove', (ev, e) => tip.show(ev, `${e.a} – ${e.b}`, [`${e.shared} shared word${e.shared > 1 ? 's' : ''}`, String(e.words).split(' ').slice(0, 6).join(', ')])).on('pointerleave', () => tip.hide());
    gSeals.selectAll('line').data(SL).join('line')
      .attr('x1', (e) => proj([e.a_lon, e.a_lat])[0]).attr('y1', (e) => proj([e.a_lon, e.a_lat])[1]).attr('x2', (e) => proj([e.b_lon, e.b_lat])[0]).attr('y2', (e) => proj([e.b_lon, e.b_lat])[1])
      .attr('stroke', '#a33a2b').attr('stroke-width', 2).attr('stroke-dasharray', '5 3').attr('vector-effect', 'non-scaling-stroke')
      .on('pointermove', (ev, e) => tip.show(ev, `${e.a} – ${e.b}`, [`Same seal: ${e.seal}`, e.motif, `${e.km} km apart`])).on('pointerleave', () => tip.hide());
    const AM = await load('anchors_map').catch(() => ({ links: [], places: [] }));
    const gPlaces = root.insert('g', () => gSites.node()), gAnch = root.insert('g', () => gSites.node());
    gPlaces.selectAll('circle').data(AM.places).join('circle').attr('cx', (p) => proj([p.lon, p.lat])[0]).attr('cy', (p) => proj([p.lon, p.lat])[1])
      .attr('fill', '#8b7f6e').attr('fill-opacity', 0.55)
      .on('pointermove', (ev, p) => tip.show(ev, p.name, ['Later (Greek or Roman) place, Pleiades', p.type])).on('pointerleave', () => tip.hide());
    const ACOL = { accepted: '#2a5b8a', candidate: '#c8892f', weak: '#b9a47c', rejected: '#a33a2b' };
    const AL = AM.links.flatMap((l) => l.sites.map((s) => ({ ...l, s })));
    gAnch.selectAll('line').data(AL).join('line')
      .attr('x1', (d) => proj([d.s.lon, d.s.lat])[0]).attr('y1', (d) => proj([d.s.lon, d.s.lat])[1]).attr('x2', (d) => proj([d.lon, d.lat])[0]).attr('y2', (d) => proj([d.lon, d.lat])[1])
      .attr('stroke', (d) => ACOL[d.status]).attr('stroke-width', 2.2).attr('stroke-dasharray', (d) => (d.status === 'accepted' ? null : '2 3')).attr('vector-effect', 'non-scaling-stroke')
      .on('pointermove', (ev, d) => tip.show(ev, `${d.word} → ${d.place}`, [`Found at ${d.s.site}`, d.source, `Status: ${d.status}`])).on('pointerleave', () => tip.hide());
    const PL = d3.groups(AM.links, (l) => l.place).map(([place, ls]) => ({ place, lat: ls[0].lat, lon: ls[0].lon, ls }));
    gAnch.selectAll('path').data(PL).join('path').attr('d', d3.symbol(d3.symbolDiamond, 60)())
      .attr('transform', (p) => `translate(${proj([p.lon, p.lat])})`).attr('fill', (p) => ACOL[p.ls[0].status]).attr('stroke', '#fbf6ea').attr('vector-effect', 'non-scaling-stroke')
      .on('pointermove', (ev, p) => tip.show(ev, p.place, p.ls.map((l) => `${l.word}: ${l.source} (${l.status})`))).on('pointerleave', () => tip.hide());
    // museum artifacts made while Linear A was in use (data/artifacts.json): stars in a small ring around their site
    const ART = await load('artifacts').catch(() => ({ items: [] }));
    const gArt = root.append('g');
    const artBy = d3.group(ART.items, (a) => a.site);
    const ARTS = ART.items.map((a) => { const g = artBy.get(a.site), i = g.indexOf(a), n = g.length, [x, y] = proj([a.lon, a.lat]); return { a, x, y, ang: (2 * Math.PI * i) / n - Math.PI / 2, n }; });
    const artG = gArt.selectAll('path').data(ARTS).join('path').attr('d', d3.symbol(d3.symbolStar, 70)())
      .attr('fill', (d) => (d.a.contemporary_with_linear_a === 'yes' ? '#7a4f9a' : '#b9a0cc')).attr('stroke', '#fbf6ea').attr('stroke-width', 0.8).attr('vector-effect', 'non-scaling-stroke').style('cursor', 'pointer')
      .on('pointermove', (ev, d) => tip.show(ev, d.a.name, [`${d.a.site}${d.a.findspot ? ', ' + d.a.findspot : ''} · ${d.a.date}`, d.a.kind, d.a.description, `Heraklion Museum${d.a.room ? ', room ' + d.a.room : ''} · tap for photo and source`])).on('pointerleave', () => tip.hide())
      .on('click', (ev, d) => { tip.hide(); artInfo(d.a); });
    const rS = d3.scaleSqrt([0, d3.max(sites, (s) => s.n)], [3.5, 26]);
    const siteG = gSites.selectAll('circle').data(sites.slice().sort((a, b) => b.n - a.n)).join('circle')
      .attr('cx', (s) => s.x).attr('cy', (s) => s.y).attr('fill', (s) => gcol(s.dom)).attr('fill-opacity', 0.8).attr('stroke', '#fbf6ea').attr('vector-effect', 'non-scaling-stroke')
      .style('cursor', 'pointer')
      .on('pointermove', (ev, s) => tip.show(ev, s.site, [`${s.n} inscription${s.n === 1 ? '' : 's'}`, s.site_type && s.site_type !== 'unknown' ? s.site_type : '', 'Tap to open its objects'])).on('pointerleave', () => tip.hide())
      .on('click', (ev, s) => { tip.hide(); siteInfo(s); zoomTo(s); });
    // objects
    const ALL = sites.flatMap((s) => s.objs.map((o, i) => ({ o, s, i })));
    const dots = gObj.selectAll('circle').data(ALL).join('circle').attr('stroke', '#fbf6ea').attr('vector-effect', 'non-scaling-stroke').style('cursor', 'pointer')
      .on('pointermove', (ev, d) => hoverObject(ev, d.o)).on('pointerleave', hideHover).on('click', (ev, d) => openObject(d.o.id));
    const leads = gLead.selectAll('line').data(sites).join('line').attr('stroke', '#6e6253').attr('stroke-width', 1).attr('stroke-dasharray', '2 2').attr('vector-effect', 'non-scaling-stroke');
    const labels = gLab.selectAll('text').data(sites).join('text').text((s) => s.site).attr('text-anchor', 'middle').style('cursor', 'pointer')
      .on('click', (ev, s) => { location.hash = '#/place/' + encodeURIComponent(s.site); })
      .attr('font-weight', 700).attr('fill', '#2a231c').attr('paint-order', 'stroke').attr('stroke', '#efe4cc').attr('stroke-width', 3);
    const SPACING = 4.6, DOT = 2.4;
    let SHOWK = 2.6;
    const spread = (k) => Math.min(5, Math.max(1, Math.sqrt(k / SHOWK)));
    function layout(k) {
      // cluster radius in screen px; place cluster centres apart with a small force layout, in screen space
      const sp = SPACING * spread(k);
      const nodes = sites.map((s) => ({ s, x: s.x * k, y: s.y * k, r: sp * Math.sqrt(s.n) + 6 }));
      const sim = d3.forceSimulation(nodes).force('x', d3.forceX((d) => d.s.x * k).strength(0.25)).force('y', d3.forceY((d) => d.s.y * k).strength(0.25))
        .force('c', d3.forceCollide((d) => d.r + 3).iterations(3)).stop();
      for (let i = 0; i < 160; i++) sim.tick();
      nodes.forEach((d) => { d.s.cx = d.x / k; d.s.cy = d.y / k; d.s.R = d.r / k; });
      M.lk = k;
    }
    function paint() {
      const k = M.k, showObj = k >= SHOWK, q = M.q, sp = SPACING * spread(M.lk || k), dt = DOT * Math.min(2.2, Math.pow(spread(k), 0.7));
      const vis = (o) => !M.hidden.has(mcat(o));
      gWords.style('display', M.layers.words ? null : 'none');
      gSeals.style('display', M.layers.seals ? null : 'none');
      gAnch.style('display', M.layers.anchors ? null : 'none');
      gPlaces.style('display', M.layers.places ? null : 'none').selectAll('circle').attr('r', 2.2 / k);
      gArt.style('display', M.layers.artifacts ? null : 'none');
      artG.attr('transform', (d) => { const r = (d.n > 1 ? 14 + 1.6 * d.n : 0) / k; return `translate(${d.x + r * Math.cos(d.ang)},${d.y + r * Math.sin(d.ang)}) scale(${1 / k})`; });
      gAnch.selectAll('path').attr('transform', (p) => `translate(${proj([p.lon, p.lat])}) scale(${1 / k})`);
      siteG.attr('fill', (s) => { const v = s.objs.filter(vis); return v.length ? MODES[M.mode].col(d3.greatest(d3.rollups(v, (x) => x.length, mcat), (d) => d[1])[0]) : 'transparent'; })
        .attr('r', (s) => rS(q ? s.objs.filter((o) => omatch(o, q) && vis(o)).length || 0.0001 : s.objs.filter(vis).length || 0.0001) / k)
        .style('display', showObj ? 'none' : null).attr('stroke-width', 1);
      gObj.style('display', showObj ? null : 'none');
      gLead.style('display', showObj ? null : 'none');
      if (showObj) {
        const kk = M.lk || k;
        dots.attr('fill', (d) => mcol(d.o)).attr('cx', (d) => d.s.cx + (sp * Math.sqrt(d.i + 0.5) * Math.cos(d.i * 2.39996)) / kk)
          .attr('cy', (d) => d.s.cy + (sp * Math.sqrt(d.i + 0.5) * Math.sin(d.i * 2.39996)) / kk)
          .attr('r', (d) => (q && omatch(d.o, q) ? dt * 1.7 : dt) / k)
          .attr('fill-opacity', (d) => (!vis(d.o) ? 0 : q ? (omatch(d.o, q) ? 1 : 0.12) : 0.9))
          .style('pointer-events', (d) => (vis(d.o) ? null : 'none'))
          .attr('stroke-width', (d) => (q && omatch(d.o, q) ? 1.2 : 0.4));
        leads.attr('x1', (s) => s.x).attr('y1', (s) => s.y).attr('x2', (s) => s.cx).attr('y2', (s) => s.cy).style('display', (s) => (Math.hypot(s.cx - s.x, s.cy - s.y) * k > 8 ? null : 'none'));
      }
      const fs = 12 / k;
      labels.attr('font-size', fs).attr('stroke-width', 3 / k)
        .attr('x', (s) => (showObj ? s.cx : s.x)).attr('y', (s) => (showObj ? s.cy - (s.R || 0) - 4 / k : s.y - rS(s.n) / k - 4 / k))
        .style('display', (s) => (showObj ? (s.n >= 3 || k > 8 ? null : 'none') : (s.n >= (k > 1.6 ? 4 : 10) ? null : 'none')));
      const nq = q ? OBJ.filter((o) => omatch(o, q)).length : 0;
      $('#m-count').textContent = q ? `${fmt(nq)} object${nq === 1 ? '' : 's'} match` : '';
      $('#m-hint').textContent = showObj ? 'Each dot is one inscription · point for details, tap to open' : 'Scroll or pinch to zoom in until findspots open into objects';
    }
    const zoom = d3.zoom().scaleExtent([1, 120]).translateExtent([[-200, -200], [W + 200, H + 200]])
      .on('zoom', (ev) => { root.attr('transform', ev.transform); M.k = ev.transform.k; paint(); })
      .on('end', debounce((ev) => { if (M.k >= SHOWK) { layout(M.k); paint(); } }, 60));
    svg.call(zoom).on('dblclick.zoom', null);
    const fitTo = (bb, dur = 600) => {
      const [[x0, y0], [x1, y1]] = [proj(bb[0]), proj(bb[1])].map((p) => p).sort((a, b) => a[0] - b[0]);
      const minx = Math.min(x0, x1), maxx = Math.max(x0, x1), miny = Math.min(y0, y1), maxy = Math.max(y0, y1);
      const k = Math.min(W / (maxx - minx), H / (maxy - miny)) * 0.95;
      const t = d3.zoomIdentity.translate(W / 2, H / 2).scale(k).translate(-(minx + maxx) / 2, -(miny + maxy) / 2);
      svg.transition().duration(dur).call(zoom.transform, t);
    };
    function zoomTo(s) {
      const k = Math.max(M.k, SHOWK * 2.4);
      layout(k);
      svg.transition().duration(700).call(zoom.transform, d3.zoomIdentity.translate(W / 2, H / 2).scale(k).translate(-s.cx, -s.cy));
    }
    $('#z-in').addEventListener('click', () => svg.transition().duration(300).call(zoom.scaleBy, 1.8));
    $('#z-out').addEventListener('click', () => svg.transition().duration(300).call(zoom.scaleBy, 1 / 1.8));
    $$('[data-view]').forEach((b) => b.addEventListener('click', () => fitTo(b.dataset.view === 'crete' ? CRETE : AEG)));
    $$('[data-layer]').forEach((b) => b.addEventListener('click', () => { const k = b.dataset.layer; M.layers[k] = !M.layers[k]; b.setAttribute('aria-pressed', String(M.layers[k])); paint(); }));
    $('#m-q').addEventListener('input', debounce((e) => { M.q = e.target.value.trim(); paint(); }, 200));
    const legend = () => {
      const counts = d3.rollup(OBJ, (v) => v.length, mcat);
      $('#map-legend').replaceChildren(...MODES[M.mode].cats.filter((c) => counts.get(c)).map((c) => el('button', { type: 'button', 'aria-pressed': String(!M.hidden.has(c)), onclick: (e) => { if (M.hidden.has(c)) M.hidden.delete(c); else M.hidden.add(c); e.currentTarget.setAttribute('aria-pressed', String(!M.hidden.has(c))); paint(); } }, el('i', { style: `background:${MODES[M.mode].col(c)}` }), `${c} (${fmt(counts.get(c))})`)));
    };
    const reorder = () => { // group each findspot's dots by the current colour so they form rings
      const cats = MODES[M.mode].cats, idx = new Map();
      sites.forEach((s) => s.objs.slice().sort((a, b) => cats.indexOf(mcat(a)) - cats.indexOf(mcat(b)) || natural(a.id, b.id)).forEach((o, i) => idx.set(o.id, i)));
      ALL.forEach((d) => { d.i = idx.get(d.o.id); });
    };
    $('#m-colour').addEventListener('change', (e) => { M.mode = e.target.value; M.hidden = new Set(); reorder(); legend(); paint(); });
    legend();
    { // zoom level of the Crete view; objects open up a bit beyond it
      const a = proj(CRETE[0]), b = proj(CRETE[1]);
      SHOWK = Math.min(W / Math.abs(b[0] - a[0]), H / Math.abs(b[1] - a[1])) * 0.95 * 2.2;
    }
    layout(1); paint();
    fitTo(CRETE, 0);
    // stats under the map
    const imgs = OBJ.filter((o) => o.drawing || o.photo).length, sealed = OBJ.filter((o) => o.seal).length, F = await load('findings');
    renderPlaceList();
    $('#stats').replaceChildren(...[[fmt(OBJ.length), 'inscribed objects'], [sites.length, 'findspots on the map'], [fmt(imgs), 'with drawing or photo'], [fmt(sealed), 'with an identified seal'], [F.length, 'tested findings']].map(([v, l]) => el('div', { class: 'stat' }, el('b', { text: v }), el('span', { text: l }))));
  }
  async function siteGoods(site) {
    const E = await load('site_economy').catch(() => null);
    const m = E && E.mix[site];
    if (!m) return '';
    const tot = d3.sum(Object.values(m));
    return el('p', { class: 'small' }, el('b', { text: 'Goods in its accounts: ' }), Object.entries(m).map(([k, v]) => `${k} ${Math.round((v / tot) * 100)}%`).join(', '), ` (${tot} entries). `, el('a', { href: '#/findings', text: 'How sites differ' }));
  }
  async function siteContext(name) {
    let C; try { C = await load('site_context'); } catch (e) { return ''; }
    const c = C && C[name]; if (!c) return '';
    const row = (k, v) => (v && (Array.isArray(v) ? v.length : true)) ? el('li', {}, el('b', { text: k + ': ' }), Array.isArray(v) ? v.join('; ') : v) : '';
    return el('div', { class: 'small' }, el('p', { class: 'small muted', style: 'margin:6px 0 4px;font-weight:700', text: 'What else is known about the site' }),
      el('ul', {}, row('Setting', c.setting), row('Periods', c.periods), row('Buildings', c.buildings), row('Finds without writing', c.finds), row('Cult', c.cult), row('Destruction', c.destruction), row('Writing', c.scripts)),
      el('p', { class: 'small muted' }, 'Sources: ', ...(c.sources || []).filter(safeUrl).flatMap((u, i) => [i ? ', ' : '', el('a', { href: u, target: '_blank', rel: 'noopener', text: new URL(u).hostname })])));
  }

  function artInfo(a) {
    const box = $('#siteinfo');
    box.replaceChildren(
      el('h3', {}, a.name, ' ', el('span', { class: 'muted small', text: `${a.site}${a.findspot ? ', ' + a.findspot : ''}` })),
      a.image ? el('figure', { class: 'artfig' }, el('a', { href: a.image_page, target: '_blank', rel: 'noopener' }, el('img', { src: a.image, alt: `Photo of ${a.name}`, loading: 'lazy', style: 'max-width:100%;max-height:360px' })), el('figcaption', { class: 'small muted' }, 'Photo: ', el('a', { href: a.image_page, target: '_blank', rel: 'noopener', text: a.image_credit }))) : el('p', { class: 'muted small', text: 'No openly licensed photo found yet.' }),
      el('p', {}, el('b', { text: a.kind }), ` · ${a.date}${a.contemporary_with_linear_a === 'yes' ? ' · made while Linear A was in use' : ' · partly later than Linear A'}`),
      el('p', { text: a.description }),
      (a.signs || []).length ? el('div', { class: 'small' }, el('b', { text: 'Linear A signs that draw this kind of object: ' }), ...a.signs.map((g) => el('div', {}, el('span', { class: 'lina', style: 'font-size:1.6em;margin-right:.4em', text: g.glyph }), `${g.sign}: ${g.reading}. `, el('span', { class: 'muted', text: g.why })))) : '',
      el('p', { class: 'small' }, `Heraklion Archaeological Museum${a.room ? ', room ' + a.room : ''} · themes: ${a.themes.join(', ')} · `, safeUrl(a.source) ? el('a', { href: a.source, target: '_blank', rel: 'noopener', text: 'source' }) : ''));
    box.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
  async function siteInfo(s) {
    const P = await load('papers');
    const box = $('#siteinfo');
    const papers = P.filter((p) => p.site === s.site);
    box.replaceChildren(
      el('h3', {}, s.site, ' ', el('a', { class: 'btn', href: '#/place/' + encodeURIComponent(s.site), text: 'Open the site page →' })),
      el('p', {}, el('b', { text: (s.site_type || '').replace(/^./, (c) => c.toUpperCase()) }), s.profile ? ' — ' + s.profile : '', ' ', safeUrl(s.profile_source) ? el('a', { href: s.profile_source, target: '_blank', rel: 'noopener', text: 'source' }) : ''),
      el('p', {}, `${s.n} inscribed objects: `, d3.rollups(s.objs, (v) => v.length, (o) => o.object).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}`).join(', '), '. ',
        el('a', { href: '#/place/' + encodeURIComponent(s.site), text: 'See them' })),
      await siteGoods(s.site),
      await siteContext(s.site),
      papers.length ? el('div', {}, el('p', { class: 'small muted', style: 'margin:0 0 4px;font-weight:700', text: 'Papers on this site' }), el('ul', {}, ...papers.map((p) => el('li', {}, safeUrl(p.url) ? el('a', { href: p.url, target: '_blank', rel: 'noopener', text: p.paper }) : p.paper, p.topic ? ` (${p.topic})` : '')))) : '');
  }

  /* ---------- OBJECTS ---------- */
  const A = { q: '', site: '', group: '', period: '', cluster: '', seal: false, lb: false, diff: false, photo: false, limit: 120 };
  let atlasPreset = null;
  async function renderAtlas() {
    await objects();
    if (window.matchMedia('(max-width: 820px)').matches) $('#f-more').open = false;
    const opts = (sel, vals) => vals.forEach(([v, t]) => sel.append(el('option', { value: v, text: t })));
    const bySite = d3.rollups(OBJ, (v) => v.length, (o) => o.site).sort((a, b) => b[1] - a[1]);
    opts($('#f-site'), bySite.map(([s, n]) => [s, `${s} (${n})`]));
    opts($('#f-group'), GROUPS.filter((g) => OBJ.some((o) => o.group === g)).map((g) => [g, g]));
    opts($('#f-period'), [...new Set(OBJ.map((o) => o.period).filter(Boolean))].sort().map((p) => [p, p]));
    opts($('#f-cluster'), d3.range(14).map((c) => [String(c), 'Cluster ' + (c + 1)]));
    let t;
    $('#f-q').addEventListener('input', (e) => { clearTimeout(t); t = setTimeout(() => { A.q = e.target.value.trim().toUpperCase(); A.limit = 120; drawTiles(); }, 180); });
    [['#f-site', 'site'], ['#f-group', 'group'], ['#f-period', 'period'], ['#f-cluster', 'cluster']].forEach(([s, k]) => $(s).addEventListener('change', (e) => { A[k] = e.target.value; A.limit = 120; drawTiles(); }));
    [['#f-seal', 'seal'], ['#f-lb', 'lb'], ['#f-photo', 'photo']].forEach(([s, k]) => $(s).addEventListener('change', (e) => { A[k] = e.target.checked; A.limit = 120; drawTiles(); }));
    $('#f-clear').addEventListener('click', () => { setAtlas({}); });
    $('#a-more').addEventListener('click', () => { A.limit += 240; drawTiles(); });
    window.addEventListener('hashchange', () => { if (atlasPreset && location.hash.startsWith('#/atlas')) { setAtlas(atlasPreset); atlasPreset = null; } });
    if (atlasPreset) { setAtlas(atlasPreset); atlasPreset = null; } else drawTiles();
  }
  function setAtlas(p) {
    Object.assign(A, { q: '', site: '', group: '', period: '', cluster: '', seal: false, lb: false, diff: false, photo: false, limit: 120 }, p);
    $('#f-q').value = A.q; $('#f-site').value = A.site; $('#f-group').value = A.group; $('#f-period').value = A.period; $('#f-cluster').value = A.cluster;
    $('#f-seal').checked = A.seal; $('#f-lb').checked = A.lb; $('#f-photo').checked = A.photo;
    drawTiles();
  }
  function match(o) {
    if (A.site && o.site !== A.site) return false;
    if (A.group && o.group !== A.group) return false;
    if (A.period && o.period !== A.period) return false;
    if (A.cluster !== '' && String(o.cluster) !== A.cluster) return false;
    if (A.seal && !o.seal) return false;
    if (A.lb && !o.in_linear_b) return false;
    if (A.q) {
      if (/^CMS /.test(A.q)) return (o.seal || '').toUpperCase() === A.q;
      const hay = [o.id, o.words, o.logograms, o.museum, o.seal, o.seal_motif, o.scribe, o.findspot, o.site].join(' ').toUpperCase();
      if (!hay.includes(A.q)) return false;
    }
    return true;
  }
  function drawTiles() {
    const list = OBJ.filter(match).sort((a, b) => d3.ascending(a.site, b.site) || natural(a.id, b.id));
    $('#a-count').textContent = `${fmt(list.length)} of ${fmt(OBJ.length)} objects` + (list.length > A.limit ? ` · showing ${fmt(A.limit)}` : '');
    $('#a-more').hidden = list.length <= A.limit;
    $('#tiles').replaceChildren(...list.slice(0, A.limit).map((o) => {
      const src = A.photo ? (o.photo || o.drawing) : (o.drawing || o.photo);
      const im = el('div', { class: 'im' }, src ? el('img', { src, alt: o.id, loading: 'lazy', decoding: 'async', onerror: (e) => { e.target.replaceWith(el('span', { class: 'noimg', text: '𐘀' })); } }) : el('span', { class: 'noimg', text: '𐘀' }));
      return el('button', { class: 'tile', type: 'button', title: `${o.id} · ${o.object} · ${o.site}`, onclick: () => { location.hash = '#/text/' + encodeURIComponent(o.id); } },
        im, el('span', { class: 'id', text: o.id }), el('span', { class: 's', text: `${o.object} · ${o.site}` }));
    }));
  }

  /* ---------- MEANING MAP ---------- */
  const SEM = { colour: 'group', cluster: null };
  async function renderMeaning() {
    await objects();
    const C = await load('clusters');
    const pts = OBJ.filter((o) => o.x != null);
    const box = $('#sem'); const W = box.clientWidth || 1000, H = box.clientHeight || 640;
    const xs = d3.scaleLinear([0, 1], [20, W - 20]), ys = d3.scaleLinear([0, 1], [H - 20, 20]);
    const jit = (s, n) => { let x = n; for (let i = 0; i < s.length; i++) x = (x * 31 + s.charCodeAt(i)) % 9973; return x / 9973 - 0.5; };
    const P = pts.map((o) => ({ o, x: xs(o.x) + jit(o.id, 7) * 5, y: ys(o.y) + jit(o.id, 13) * 5 }));
    const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${W} ${H}`).attr('role', 'img').attr('aria-label', 'Inscriptions placed by similarity of content');
    const root = svg.append('g');
    const regions = [...new Set(OBJ.map((o) => o.region || 'Unknown'))];
    const rcol = d3.scaleOrdinal(regions, ['#2a5b8a', '#a33a2b', '#c8892f', '#6b7738', '#7b4a7a', '#8b7f6e']);
    const colour = (o) => (SEM.colour === 'cluster' ? CLUSTER_COL[o.cluster % CLUSTER_COL.length] : SEM.colour === 'site' ? rcol(o.region || 'Unknown') : gcol(o.group));
    const dots = root.selectAll('circle').data(P).join('circle').attr('cx', (p) => p.x).attr('cy', (p) => p.y).attr('stroke', '#fbf6ea').attr('vector-effect', 'non-scaling-stroke').style('cursor', 'pointer')
      .on('pointermove', (ev, p) => hoverObject(ev, p.o)).on('pointerleave', hideHover).on('click', (ev, p) => openObject(p.o.id));
    let k = 1;
    const paint = () => dots.attr('r', (p) => (SEM.cluster !== null && p.o.cluster === SEM.cluster ? 4 : 3) / Math.sqrt(k)).attr('fill', (p) => colour(p.o))
      .attr('fill-opacity', (p) => (SEM.cluster === null ? 0.75 : p.o.cluster === SEM.cluster ? 0.95 : 0.08)).attr('stroke-width', 0.5);
    const legend = () => {
      const items = SEM.colour === 'cluster' ? d3.range(14).map((c) => [CLUSTER_COL[c], 'Cluster ' + (c + 1)]) : SEM.colour === 'site' ? regions.map((r) => [rcol(r), r]) : GROUPS.map((g) => [gcol(g), g]);
      $('#sem-legend').replaceChildren(...items.map(([c, t]) => el('span', {}, el('i', { style: `background:${c}` }), t)));
    };
    svg.call(d3.zoom().scaleExtent([1, 30]).on('zoom', (ev) => { root.attr('transform', ev.transform); k = ev.transform.k; paint(); })).on('dblclick.zoom', null);
    $$('[data-colour]').forEach((b) => b.addEventListener('click', () => { SEM.colour = b.dataset.colour; $$('[data-colour]').forEach((x) => x.setAttribute('aria-pressed', String(x === b))); legend(); paint(); }));
    const t = $('#clusters');
    const drawTable = () => t.replaceChildren(el('thead', {}, el('tr', {}, ...['#', 'Size', 'Sites', 'Mostly', 'Typical content', 'Main sites'].map((h, i) => el('th', { class: i < 3 ? 'n' : null, text: h })))),
      el('tbody', {}, ...C.slice().sort((a, b) => a.cluster - b.cluster).map((c) => el('tr', { class: 'click', style: SEM.cluster === c.cluster - 1 ? 'font-weight:700' : null, onclick: () => { SEM.cluster = SEM.cluster === c.cluster - 1 ? null : c.cluster - 1; paint(); drawTable(); box.scrollIntoView({ behavior: 'smooth', block: 'center' }); } },
        el('td', { class: 'n' }, el('i', { style: `display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;background:${CLUSTER_COL[(c.cluster - 1) % 14]}` }), String(c.cluster)), el('td', { class: 'n', text: c.size }), el('td', { class: 'n', text: c.n_sites }), el('td', { text: c.main_group }), el('td', { class: 'mono', text: c.top_features }), el('td', { text: c.top_sites })))));
    legend(); paint(); drawTable();
  }

  /* ---------- WORDS ---------- */
  let WORDS = null, WSTATE = { tab: 'contexts', q: '' };
  const RANKC = { green: 4, lightgreen: 3, yellow: 2, orange: 1, red: 0 };
  async function renderWords() {
    WORDS = await load('words');
    const LEX = await load('lexicon');
    const L = { q: '', col: '', sort: 'known', limit: 200, key: null, dir: 1 };
    const LCOLS = [['Linear A', 0, (r) => r.word], ['Word', 0, (r) => r.word], ['What it is', 0, (r) => (r.gloss || '').toLowerCase()], ['Stated', 1, (r) => r.p ?? -1], ['Texts', 1, (r) => r.n_docs], ['Where', 0, (r) => (r.sites || '').toLowerCase()]];
    const drawLex = () => {
      const q = L.q.toLowerCase();
      let R = LEX.filter((r) => (!L.col || r.colour === L.col) && (!q || r.word.toLowerCase().includes(q) || (r.gloss || '').toLowerCase().includes(q) || r.published.some((p) => p.reading.toLowerCase().includes(q))));
      if (L.key != null) { const f = LCOLS[L.key][2]; R = R.slice().sort((a, b) => { const x = f(a), y = f(b); return L.dir * (typeof x === 'number' && typeof y === 'number' ? x - y : natural(String(x), String(y))) || natural(a.word, b.word); }); }
      else R = R.slice().sort(L.sort === 'freq' ? (a, b) => b.n_docs - a.n_docs || natural(a.word, b.word) : L.sort === 'az' ? (a, b) => natural(a.word, b.word) : (a, b) => (RANKC[b.colour] ?? 0) - (RANKC[a.colour] ?? 0) || (b.p || 0) - (a.p || 0) || b.n_docs - a.n_docs);
      $('#w-count').textContent = `${fmt(R.length)} words`;
      $('#w-more').hidden = R.length <= L.limit;
      $('#lex').replaceChildren(el('thead', {}, el('tr', {}, ...LCOLS.map(([h, n], i) => el('th', { class: 'sortable' + (n ? ' n' : ''), 'aria-sort': L.key === i ? (L.dir > 0 ? 'ascending' : 'descending') : 'none', title: 'Sort by ' + h.toLowerCase(), onclick: () => { if (L.key === i) L.dir = -L.dir; else { L.key = i; L.dir = n ? -1 : 1; } drawLex(); } }, h, el('span', { class: 'sortmark', text: L.key === i ? (L.dir > 0 ? ' ▲' : ' ▼') : '' }))))),
        el('tbody', {}, ...R.slice(0, L.limit).map((r) => el('tr', { class: 'click', onclick: () => { location.hash = '#/word/' + encodeURIComponent(r.word); } },
          el('td', { class: 'lina', text: r.glyphs }), el('td', {}, el('a', { class: 'mono', href: '#/word/' + encodeURIComponent(r.word), text: r.word })),
          el('td', {}, el('span', { class: 'tkc ' + r.colour, text: r.published.find((p) => p.strength === 'secure') ? r.published.find((p) => p.strength === 'secure').reading : r.gloss }), r.cls && !(r.gloss || '').includes(r.cls.split(' ')[0]) ? el('span', { class: 'small muted', text: ' · ' + r.cls }) : ''),
          el('td', { class: 'n', text: r.p != null ? sureText(r.p) : '' }), el('td', { class: 'n', text: r.n_docs }), el('td', { class: 'small', text: r.sites.replace(/ \(\d+\)/g, '') })))));
    };
    $('#w-q').addEventListener('input', debounce((e) => { L.q = e.target.value.trim(); L.limit = 200; WSTATE.q = e.target.value.trim().toUpperCase(); drawLex(); drawTab(); }, 200));
    $('#w-col').addEventListener('change', (e) => { L.col = e.target.value; L.limit = 200; drawLex(); });
    $('#w-sort').addEventListener('change', (e) => { L.sort = e.target.value; L.key = null; drawLex(); });
    $('#w-more').addEventListener('click', () => { L.limit += 400; drawLex(); });
    drawLex();
    const tabs = [['contexts', 'What words go with'], ['linearb', 'Also in Linear B'], ['morph', 'Prefixes & suffixes'], ['formula', 'Libation formula']];
    const drawTabs = () => $('#wtabs').replaceChildren(...tabs.map(([k, t]) => el('button', { class: 'chip', type: 'button', 'aria-pressed': String(WSTATE.tab === k), text: t, onclick: () => { WSTATE.tab = k; drawTabs(); drawTab(); } })));
    drawTabs(); drawTab();
  }
  const wbtn = (w) => el('button', { class: 'wordlink', type: 'button', text: w, onclick: () => { location.hash = '#/words/' + encodeURIComponent(w); } });
  const qmatch = (w) => !WSTATE.q || w.toUpperCase().includes(WSTATE.q);
  function sortableTable(T) {
    const ths = [...T.querySelectorAll('thead th')];
    ths.forEach((th, i) => {
      th.classList.add('sortable'); th.title = 'Sort by ' + th.textContent.toLowerCase(); th.setAttribute('aria-sort', 'none');
      th.addEventListener('click', () => {
        const dir = th.getAttribute('aria-sort') === 'ascending' ? -1 : 1;
        ths.forEach((h) => { h.setAttribute('aria-sort', 'none'); const m = h.querySelector('.sortmark'); if (m) m.remove(); });
        th.setAttribute('aria-sort', dir > 0 ? 'ascending' : 'descending'); th.append(el('span', { class: 'sortmark', text: dir > 0 ? ' ▲' : ' ▼' }));
        const tb = T.querySelector('tbody'); if (!tb) return;
        const val = (tr) => { const t = (tr.children[i] ? tr.children[i].textContent : '').trim(); const n = parseFloat(t.replace(/[,%]/g, '')); return /^[-+]?[\d.,]+(e[-+]?\d+)?%?$/i.test(t) && !isNaN(n) ? n : t; };
        [...tb.children].sort((a, b) => { const x = val(a), y = val(b); return dir * (typeof x === 'number' && typeof y === 'number' ? x - y : typeof x === 'number' ? -1 : typeof y === 'number' ? 1 : natural(x, y)); }).forEach((tr) => tb.append(tr));
      });
    });
    return T;
  }
  async function drawTab() {
    const box = $('#wtab'); const T = el('table', { class: 't' });
    const head = (cols) => el('thead', {}, el('tr', {}, ...cols.map(([h, n]) => el('th', { class: n ? 'n' : null, text: h }))));
    if (WSTATE.tab === 'index') {
      const rows = WORDS.filter((w) => qmatch(w.word)).sort((a, b) => b.n_docs - a.n_docs || b.n_sites - a.n_sites || natural(a.word, b.word));
      T.append(head([['Word'], ['Inscriptions', 1], ['Sites', 1], ['Where'], ['Object types']]), el('tbody', {}, ...rows.slice(0, 400).map((w) => el('tr', {}, el('td', {}, wbtn(w.word)), el('td', { class: 'n', text: w.n_docs }), el('td', { class: 'n', text: w.n_sites }), el('td', { text: w.sites }), el('td', { text: w.groups })))));
      box.replaceChildren(el('p', { class: 'muted small', text: `${fmt(rows.length)} words${rows.length > 400 ? ', showing the 400 most frequent' : ''}.` }), el('div', { class: 'tablewrap' }, T));
    } else if (WSTATE.tab === 'contexts') {
      const R = (await load('word_context')).filter((r) => qmatch(r.word));
      T.append(head([['Word'], ['Goes with'], ['With it', 1], ['Inscr.', 1], ['Share %', 1], ['Usual %', 1], ['q', 1]]), el('tbody', {}, ...R.map((r) => el('tr', {}, el('td', {}, wbtn(r.word)), el('td', { text: r.context }), el('td', { class: 'n', text: r.k }), el('td', { class: 'n', text: r.n }), el('td', { class: 'n', text: r.share_pct }), el('td', { class: 'n', text: r.base_pct }), el('td', { class: 'n', text: d3.format('.1e')(r.q) })))));
      box.replaceChildren(el('p', { class: 'muted small', text: 'For every word on three or more inscriptions: the commodity signs, site types and object types it occurs with more often than chance (hypergeometric test, 5% false discovery rate). Trivial links are left out.' }), el('div', { class: 'tablewrap' }, T));
    } else if (WSTATE.tab === 'linearb') {
      const [AB, PAR] = await Promise.all([load('ab_matches'), load('linear_b_parallels')]);
      const T2 = el('table', { class: 't' });
      T.append(head([['Word'], ['In Linear A'], ['In Linear B'], ['What it is in Linear B']]), el('tbody', {}, ...AB.filter((r) => qmatch(r.word)).map((r) => el('tr', {}, el('td', {}, wbtn(r.word)), el('td', { class: 'mono', text: r.linear_a }), el('td', { class: 'mono', text: r.linear_b_series }), el('td', { text: r.linear_b_use })))));
      const P2 = PAR.filter((r) => qmatch(r.word));
      T2.append(head([['Word'], ['Kind'], ['Linear B', 0], ['n', 1]]), el('tbody', {}, ...P2.slice(0, 400).map((r) => el('tr', {}, el('td', {}, wbtn(r.word)), el('td', { text: r.kind }), el('td', { class: 'mono', text: r.linear_b }), el('td', { class: 'n', text: r.n })))));
      box.replaceChildren(el('h3', { text: 'Tested matches (3+ signs)' }), el('p', { class: 'muted small', text: '11 matches against 0.71 expected with shuffled sound values (see Findings).' }), el('div', { class: 'tablewrap' }, T),
        el('h3', { style: 'margin-top:20px', text: 'All parallels listed by lineara.xyz' }), el('p', { class: 'muted small', text: 'Identical words, identical roots and similar words in Linear B, as compiled by lineara.xyz. Untested; many short matches are chance.' }), el('div', { class: 'tablewrap' }, T2));
    } else if (WSTATE.tab === 'morph') {
      const R = await load('morph');
      T.append(head([['Kind'], ['Sign'], ['Pairs', 1], ['Expected', 1], ['Examples']]), el('tbody', {}, ...R.map((r) => el('tr', {}, el('td', { text: r.kind }), el('td', { class: 'mono', text: r.sign }), el('td', { class: 'n', text: r.pairs }), el('td', { class: 'n', text: r.expected }), el('td', { class: 'mono', text: (r.examples || []).join('; ') })))));
      box.replaceChildren(el('p', { class: 'muted small', text: 'Pairs of words that differ only by one sign added at the start (prefix) or end (suffix), against the number expected by chance.' }), el('div', { class: 'tablewrap' }, T));
    } else if (WSTATE.tab === 'formula') {
      const R = await load('formula');
      T.append(head([['Inscription'], ['Site'], ['Region'], ['Standard form'], ['Form here'], ['Signs differing', 1]]), el('tbody', {}, ...R.map((r) => el('tr', {}, el('td', {}, el('button', { class: 'wordlink', type: 'button', text: r.id, onclick: () => openObject(r.id) })), el('td', { text: r.site }), el('td', { text: r.region }), el('td', { class: 'mono', text: r.canon }), el('td', { class: 'mono', text: r.form }), el('td', { class: 'n', text: r.dist })))));
      box.replaceChildren(el('p', { class: 'muted small', text: 'Every occurrence of a libation-formula word, with how far its spelling is from the standard form. Palaikastro departs from the standard more often (word by word p = 0.0075; one inscription at a time p = 0.13).' }), el('div', { class: 'tablewrap' }, T));
    }
    box.querySelectorAll('table.t').forEach(sortableTable);
  }
  async function showWord(w) { location.hash = '#/word/' + encodeURIComponent(w); }
  async function showWordOld(w) {
    if (!WORDS) WORDS = await load('words');
    await objects();
    const [CTX, PAR, AB] = await Promise.all([load('word_context'), load('linear_b_parallels'), load('ab_matches')]);
    const info = WORDS.find((x) => x.word === w);
    const objs = OBJ.filter((o) => (o.words || '').split(' ').includes(w));
    const box = $('#wordinfo');
    box.replaceChildren(el('h3', { class: 'mono', style: 'font-family:var(--mono)', text: w }),
      el('p', {}, info ? `${info.n_docs} inscriptions at ${info.n_sites} site${info.n_sites === 1 ? '' : 's'}: ${info.sites}. ${info.groups}.` : `${objs.length} inscriptions.`),
      ...CTX.filter((c) => c.word === w).map((c) => el('p', { class: 'small' }, `Goes with ${c.context}: ${c.k} of ${c.n} (usual ${c.base_pct}%).`)),
      ...AB.filter((a) => a.word === w).map((a) => el('p', { class: 'small' }, el('b', { text: 'In Linear B: ' }), `${a.linear_b_series} — ${a.linear_b_use}`)),
      ...PAR.filter((a) => a.word === w).map((a) => el('p', { class: 'small' }, el('b', { text: a.kind + ': ' }), el('span', { class: 'mono', text: a.linear_b }))),
      el('div', { class: 'rel' }, ...objs.map((o) => el('button', { type: 'button', text: o.id, onclick: () => openObject(o.id) }))),
      await wordRole(w),
      await wordGloss(w),
      await wordLit(w),
      el('p', { style: 'margin:6px 0 0' }, el('a', { href: '#/', onclick: () => { setTimeout(() => { const i = $('#m-q'); if (i) { i.value = w; i.dispatchEvent(new Event('input')); } }, 60); }, text: 'Show on the map' })));
    box.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  /* ---------- SEALS ---------- */
  async function renderSeals() {
    const [R, PR, RD, SS] = await Promise.all([load('seal_marks'), load('seal_practice'), load('ht_roundels'), load('seals')]);
    const box = $('#sealchart');
    const w = box.clientWidth || 800, bh = 18, gap = 6, left = Math.min(260, w * 0.45), h = R.length * (bh + gap) + 10;
    const x = d3.scaleLinear([0, d3.max(R, (r) => r.nodules)], [0, w - left - 30]);
    const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${w} ${h}`).attr('role', 'img').attr('aria-label', 'Nodules per seal split by mark group');
    const tip = tipFor(box);
    R.forEach((r, i) => {
      const y = i * (bh + gap) + 4;
      svg.append('text').text(`${r.motif.slice(0, 32)} (${r.seal.replace('CMS II.6 ', '')})`).attr('x', left - 8).attr('y', y + bh / 2).attr('dy', '0.35em').attr('text-anchor', 'end').attr('font-size', 12).attr('fill', '#6e6253');
      [[0, r.marks_301_ze, '#2a5b8a', '*301 / ZE'], [r.marks_301_ze, r.marks_ka_ku_si_ro_te, '#a33a2b', 'KA / KU / SI / RO / TE']].forEach(([x0, v, c, lab]) =>
        svg.append('rect').attr('x', left + x(x0)).attr('y', y).attr('width', x(v)).attr('height', bh).attr('fill', c).attr('rx', 2).style('cursor', 'pointer')
          .on('pointermove', (ev) => tip.show(ev, r.seal, [r.motif, `${lab}: ${v}`, `All marks: ${r.top_marks}`, 'Tap to list its nodules'])).on('pointerleave', () => tip.hide())
          .on('click', () => { atlasPreset = { q: r.seal.toUpperCase(), seal: true }; location.hash = '#/atlas'; }));
    });
    const table = (id, cols, rows) => $(id).replaceChildren(el('thead', {}, el('tr', {}, ...cols.map(([h, , n]) => el('th', { class: n ? 'n' : null, text: h })))),
      el('tbody', {}, ...rows.map((r) => el('tr', {}, ...cols.map(([, f, n]) => { const v = typeof f === 'function' ? f(r) : r[f]; return el('td', { class: n ? 'n' : null }, v == null ? '' : v); })))));
    const sealBtn = (s) => el('button', { class: 'wordlink', type: 'button', text: s, onclick: () => { atlasPreset = { q: s.toUpperCase(), seal: true }; location.hash = '#/atlas'; } });
    table('#sealpractice', [['Seal', (r) => sealBtn(r.seal)], ['Motif', 'motif'], ['Seal type', 'seal_kind'], ['Nodules', 'nodules', 1], ['Written', 'inscribed', 1], ['%', 'inscribed_pct', 1], ['Practice', 'practice']], PR);
    table('#roundels', [['Roundel', (r) => el('button', { class: 'wordlink', type: 'button', text: r.id, onclick: () => openObject(r.id) })], ['Seal', 'seal'], ['Motif', 'motif'], ['Reading', (r) => el('span', { class: 'mono', text: r.reading })], ['Hand', 'scribe']], RD);
    const SCS = await load('scribe_seal').catch(() => null), KS = await load('khania_seals').catch(() => null);
    if (SCS) {
      const rowsS = [['Haghia Triada (nodules)', SCS['Haghia Triada']], ['Khania (roundels and nodules)', SCS.Khania], ['Thebes, Odos Oidipodos (Mycenaean)', SCS['Thebes Wu']]].filter(([, r]) => r);
      $('#scribeseal-sum').textContent = 'Kappa: how well the seal on an object predicts the hand that wrote on it (1 = each seal has one writer, 0 = no link). Minoan seals carry several writers; at Thebes the sealer writes.';
      table('#scribeseal-table', [['Deposit', (r) => r[0]], ['Objects', (r) => r[1].objects || r[1].nodules, 1], ['Seals', (r) => r[1].seals, 1], ['Hands', (r) => r[1].hands, 1], ['Kappa', (r) => r[1].kappa, 1], ['Seals (2+ objects) with one hand', (r) => r[1].seals_2plus_one_hand]], rowsS);
    }
    if (KS) {
      const H = new Map((await load('objects')).filter((o) => o.site === 'Khania' && o.scribe).map((o) => [o.id, o.scribe.replace(/^H Wc/, 'KH Wc')]));
      const by = {};
      Object.entries(KS.objects).forEach(([id, r]) => { if (!r.seal) return; const b = (by[r.seal] = by[r.seal] || { seal: r.seal, objects: [], hands: new Set(), marks: new Set() }); b.objects.push(id); if (H.get(id)) b.hands.add(H.get(id)); if (r.mark_family) b.marks.add(r.mark_family); });
      const rowsK = Object.values(by).sort((a, b) => b.hands.size - a.hands.size || b.objects.length - a.objects.length);
      table('#khania-seals', [['Seal', 'seal'], ['Objects', (r) => r.objects.length, 1], ['Hands (GORILA)', (r) => [...r.hands].join(', ')], ['First signs', (r) => el('span', { class: 'mono', text: [...r.marks].join(' ') })]], rowsK);
    }
    table('#sealsites', [['Seal', 'seal'], ['Motif', 'motif'], ['CMS', 'cms'], ['Sites (nodules)', 'sites'], ['Inscribed documents', (r) => el('span', { class: 'mono', text: r.inscribed })], ['Signs', 'signs'], ['Source', (r) => (safeUrl(r.source_url) ? el('a', { href: r.source_url, target: '_blank', rel: 'noopener', text: (r.source || 'source').split(',')[0] }) : r.source)]], SS);
  }

  /* ---------- ARCHAEOLOGY CLUES ---------- */
  let CLUES = null;
  async function renderClues(site) {
    const first = !CLUES; if (first) CLUES = await load('clues');
    const C = CLUES.clues, tagOf = (c) => c.kind === 'finds' ? (c.goods || []) : [c.concept_class].filter(Boolean);
    const fill = (sel, vals) => $(sel).append(...vals.map((v) => el('option', { value: v, text: v })));
    if (first) {
      fill('#c-cat', [...new Set(C.map((c) => c.catalogue))]);
      fill('#c-site', [...new Set(C.map((c) => c.site).filter(Boolean))].sort(natural));
      fill('#c-tag', [...new Set(C.flatMap(tagOf))].sort());
      ['#c-q', '#c-kind', '#c-culture', '#c-cat', '#c-site', '#c-tag'].forEach((x) => $(x).addEventListener('input', draw));
      $('#c-clear').addEventListener('click', () => { ['#c-q', '#c-kind', '#c-culture', '#c-cat', '#c-site', '#c-tag'].forEach((x) => { $(x).value = ''; }); draw(); });
    }
    if (site) $('#c-site').value = site;
    function draw() {
      const q = $('#c-q').value.trim().toLowerCase(), k = $('#c-kind').value, cu = $('#c-culture').value, ca = $('#c-cat').value, si = $('#c-site').value, tg = $('#c-tag').value;
      const R = C.filter((c) => (!k || c.kind === k) && (!cu || c.culture === cu) && (!ca || c.catalogue === ca) && (!si || c.site === si) && (!tg || tagOf(c).includes(tg)) &&
        (!q || [c.statement, c.concept, c.site, c.building, c.room, c.source, (c.goods || []).join(' ')].join(' ').toLowerCase().includes(q)));
      const shown = R.slice(0, 300);
      $('#c-count').textContent = `${R.length} of ${C.length} clues` + (R.length > shown.length ? ` (first ${shown.length} shown; narrow the filters to see the rest)` : '');
      const where = (c) => el('div', {}, el('b', { text: c.site || '' }), c.building ? el('div', { class: 'small', text: c.building }) : '', c.room ? el('div', { class: 'small muted', text: c.room }) : '');
      const what = (c) => el('div', {}, c.concept ? el('b', { text: c.concept + ' ' }) : '', el('span', { text: c.statement || '' }), c.note ? el('div', { class: 'small muted', text: c.note }) : '');
      const tags = (c) => el('div', { class: 'small' }, tagOf(c).join(', '), c.medium ? el('div', { class: 'muted', text: c.medium }) : '', c.evidence_type ? el('div', { class: 'muted', text: c.evidence_type + (c.strength ? ', ' + c.strength : '') }) : '');
      const src = (c) => el('div', { class: 'small' }, safeUrl(c.url) ? el('a', { href: c.url, target: '_blank', rel: 'noopener', text: c.source || 'source' }) : (c.source || ''));
      $('#c-table').replaceChildren(el('thead', {}, el('tr', {}, ...['Place', 'Date', 'What', 'Goods / type', 'Source'].map((h) => el('th', { text: h })))),
        el('tbody', {}, ...shown.map((c) => el('tr', { id: 'clue-' + c.id }, el('td', {}, where(c)), el('td', { class: 'small', text: (c.period || '') + (c.contemporaneous === 'yes' ? ' (tablet level)' : '') }), el('td', {}, what(c)), el('td', {}, tags(c)), el('td', {}, src(c))))));
    }
    draw();
  }

  /* ---------- STATISTICS ---------- */
  async function renderStats() {
    const [AM, SP, NET, Q, G, SC] = await Promise.all([load('assoc_matrix'), load('sign_position'), load('word_network'), load('quantities'), load('commodity_pairs'), load('scribe_commodity')]);
    // matrix
    {
      const box = $('#st-matrix'), V = AM.vars, n = V.length;
      const w = Math.max(560, box.clientWidth || 900), left = 130, top = 120, cs = Math.min(46, (w - left - 10) / n);
      const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${left + cs * n + 70} ${top + cs * n + 10}`).attr('role', 'img').attr('aria-label', 'Association matrix');
      const tip = tipFor(box);
      const col = d3.scaleSequential([0, 1], d3.interpolateRgbBasis(['#f6eedc', '#e3b44c', '#c25b3f', '#7a2a1f']));
      const cell = new Map(AM.cells.map((c) => [c.a + '|' + c.b, c]).concat(AM.cells.map((c) => [c.b + '|' + c.a, c])));
      V.forEach((a, i) => {
        svg.append('text').text(a).attr('x', left - 6).attr('y', top + i * cs + cs / 2).attr('dy', '0.35em').attr('text-anchor', 'end').attr('font-size', 12).attr('fill', '#2a231c');
        svg.append('text').text(a).attr('transform', `translate(${left + i * cs + cs / 2},${top - 6}) rotate(-50)`).attr('font-size', 12).attr('fill', '#2a231c');
        V.forEach((b, j) => {
          if (i === j) return;
          const c = cell.get(a + '|' + b); if (!c) return;
          const sig = c.q < 0.05;
          const g = svg.append('g').attr('transform', `translate(${left + j * cs},${top + i * cs})`);
          g.append('rect').attr('width', cs - 2).attr('height', cs - 2).attr('rx', 3).attr('fill', sig ? col(c.v) : '#efe7d6').attr('stroke', '#fbf6ea');
          if (c.by_construction) g.append('circle').attr('cx', (cs - 2) / 2).attr('cy', (cs - 2) / 2).attr('r', cs * 0.18).attr('fill', 'none').attr('stroke', '#fbf6ea').attr('stroke-width', 1.5);
          if (sig && cs > 30) g.append('text').text(d3.format('.2f')(c.v).replace(/^0/, '')).attr('x', (cs - 2) / 2).attr('y', (cs - 2) / 2).attr('dy', '0.35em').attr('text-anchor', 'middle').attr('font-size', 10.5).attr('fill', c.v > 0.5 ? '#fbf6ea' : '#2a231c').style('pointer-events', 'none');
          g.on('pointermove', (ev) => tip.show(ev, `${c.a} × ${c.b}`, [`Cramér's V ${c.v} (shuffled: ${c.null_max} at most)`, `q = ${c.q}, n = ${fmt(c.n)}`, c.by_construction ? 'Linked by construction' : ''])).on('pointerleave', () => tip.hide());
        });
      });
    }
    // Linear A against Greek
    load('structure_compare').then((SC2) => {
      if (!$('#st-greek')) return;
      $('#st-greek').replaceChildren(el('thead', {}, el('tr', {}, ...['Measure', 'Linear A', 'Greek: Linear B', 'Greek: Cypriot'].map((t, i) => el('th', { class: i ? 'n' : null, text: t })))),
        el('tbody', {}, ...SC2.rows.map((r) => el('tr', { class: 'click', onclick: () => { location.hash = '#/findings'; setTimeout(() => { const e = $('#f-' + r.finding); if (e) e.scrollIntoView({ behavior: 'smooth' }); }, 300); } },
          el('td', {}, el('div', { text: r.measure }), el('div', { class: 'muted small', text: r.unit })), el('td', { class: 'n', text: String(r.linear_a) }), el('td', { class: 'n', text: String(r.linear_b) }), el('td', { class: 'n', text: String(r.cypriot) })))));
    }).catch(() => {});
    load('value_support').then((VS) => {
      const head = (t) => el('thead', {}, el('tr', {}, ...[t, 'Company', 'Start of word', 'Anchor words', 'Score'].map((x, i) => el('th', { class: i ? 'n' : null, text: x }))));
      const body = (rows) => el('tbody', {}, ...rows.map((r) => el('tr', {}, el('td', { class: 'mono', text: r.sign }), el('td', { class: 'n', text: [r.company_main, r.company_sigla].filter((v) => v != null).join(' / ') }), el('td', { class: 'n', text: r.initial_rank_gap ?? '—' }), el('td', { class: 'n', text: r.anchor_words }), el('td', { class: 'n', text: r.combined }))));
      if ($('#st-vbest')) $('#st-vbest').replaceChildren(head('Best supported'), body(VS.rows.slice(0, 10)));
      if ($('#st-vworst')) $('#st-vworst').replaceChildren(head('Least supported'), body(VS.rows.slice(-10).reverse()));
    }).catch(() => {});
    // sign company heatmaps
    load('company_matrix').then((CM) => {
      const keys = Object.keys(CM).filter((k) => CM[k].signs);
      if (CM.series_cohesion && $('#st-cohesion')) $('#st-cohesion').replaceChildren(
        el('caption', { class: 'muted small', style: 'text-align:left;caption-side:top', text: 'How close each consonant series sits together: ' + CM.series_cohesion.note }),
        el('thead', {}, el('tr', {}, el('th', { text: 'Consonant' }), el('th', { class: 'n', text: 'Linear A' }), el('th', { class: 'n', text: 'Linear B' }))),
        el('tbody', {}, ...CM.series_cohesion.rows.map((r) => el('tr', {}, el('td', { text: r.series }), el('td', { class: 'n', text: r.linear_a ?? '—' }), el('td', { class: 'n', text: r.linear_b ?? '—' })))));
      [['#st-compA', keys[0]], ['#st-compB', keys[1]]].forEach(([id, k]) => {
        const box = $(id); if (!box || !CM[k]) return;
        const M = CM[k], n = M.signs.length, lab = 34, cs = Math.max(6, Math.min(11, ((box.clientWidth || 440) - lab - 4) / n));
        const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${lab + cs * n + 4} ${lab + cs * n + 4}`).attr('role', 'img').attr('aria-label', 'Sign similarity heatmap, ' + k);
        const tip = tipFor(box);
        const col = d3.scaleSequential([-1, 2.5], d3.interpolateRgbBasis(['#fbf6ea', '#e3b44c', '#c25b3f', '#5a1d14'])).clamp(true);
        M.signs.forEach((a, i) => {
          svg.append('text').text(a).attr('x', lab - 3).attr('y', lab + i * cs + cs / 2).attr('dy', '0.35em').attr('text-anchor', 'end').attr('font-size', Math.min(8, cs * 0.8)).attr('fill', '#2a231c');
          svg.append('text').text(a).attr('transform', `translate(${lab + i * cs + cs / 2},${lab - 3}) rotate(-90)`).attr('font-size', Math.min(8, cs * 0.8)).attr('fill', '#2a231c');
          M.signs.forEach((b, j) => {
            if (i === j) return;
            const v = M.z[i][j];
            svg.append('rect').attr('x', lab + j * cs).attr('y', lab + i * cs).attr('width', cs - 0.5).attr('height', cs - 0.5).attr('fill', col(v))
              .on('pointermove', (ev) => tip.show(ev, `${a} and ${b}`, [`similarity ${v > 0 ? '+' : ''}${v} s.d. (after removing each sign's general similarity)`, M.series[i] === M.series[j] ? 'same Linear B consonant' : ''])).on('pointerleave', () => tip.hide());
          });
        });
        // series boundaries
        let start = 0;
        for (let i = 1; i <= n; i++) {
          if (i === n || M.series[i] !== M.series[start]) {
            svg.append('rect').attr('x', lab + start * cs).attr('y', lab + start * cs).attr('width', (i - start) * cs).attr('height', (i - start) * cs).attr('fill', 'none').attr('stroke', '#2a231c').attr('stroke-width', 0.8).style('pointer-events', 'none');
            start = i;
          }
        }
      });
    }).catch(() => {});
    // sign position scatters
    const scatter = (id, fa, fb, rho) => {
      const box = $(id), w = box.clientWidth || 460, h = Math.min(380, w * 0.8), m = { l: 44, r: 12, t: 10, b: 38 };
      const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${w} ${h}`).attr('role', 'img');
      const mx = d3.max(SP.rows, (r) => Math.max(r[fa], r[fb])) * 1.05;
      const x = d3.scaleLinear([0, mx], [m.l, w - m.r]), y = d3.scaleLinear([0, mx], [h - m.b, m.t]);
      svg.append('g').attr('transform', `translate(0,${h - m.b})`).call(d3.axisBottom(x).ticks(5, '%')).attr('color', '#6e6253');
      svg.append('g').attr('transform', `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(5, '%')).attr('color', '#6e6253');
      svg.append('line').attr('x1', x(0)).attr('y1', y(0)).attr('x2', x(mx)).attr('y2', y(mx)).attr('stroke', '#cfc4ae').attr('stroke-dasharray', '4 3');
      svg.append('text').text('Linear A').attr('x', w - m.r).attr('y', h - 4).attr('text-anchor', 'end').attr('font-size', 11).attr('fill', '#6e6253');
      svg.append('text').text('Linear B (Knossos)').attr('x', m.l + 4).attr('y', m.t + 10).attr('font-size', 11).attr('fill', '#6e6253');
      const tip = tipFor(box);
      svg.selectAll('g.s').data(SP.rows).join('g').attr('transform', (r) => `translate(${x(r[fa])},${y(r[fb])})`)
        .call((g) => { g.append('circle').attr('r', 4).attr('fill', '#2a5b8a').attr('fill-opacity', 0.75); g.append('text').text((r) => r.sign).attr('x', 5).attr('y', -4).attr('font-size', 9.5).attr('fill', '#6e6253'); })
        .on('pointermove', (ev, r) => tip.show(ev, r.sign, [`Linear A: ${d3.format('.0%')(r[fa])} of ${r.a_n} uses`, `Linear B: ${d3.format('.0%')(r[fb])} of ${r.b_n} uses`])).on('pointerleave', () => tip.hide());
      svg.append('text').text(`ρ = ${rho}`).attr('x', w - m.r - 4).attr('y', m.t + 12).attr('text-anchor', 'end').attr('font-size', 13).attr('font-weight', 700).attr('fill', '#a33a2b');
    };
    scatter('#st-signpos', 'a_initial', 'b_initial', SP.tests.initial.rho);
    scatter('#st-signfin', 'a_final', 'b_final', SP.tests.final.rho);
    // word network
    {
      const box = $('#st-net'), w = box.clientWidth || 900, h = 520;
      const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${w} ${h}`).attr('role', 'img');
      const nodes = NET.nodes.map((n) => ({ ...n })), byW = new Map(nodes.map((n) => [n.word, n]));
      const links = NET.edges.map((e) => ({ source: byW.get(e.a), target: byW.get(e.b), k: e.together }));
      const sites = [...new Set(nodes.map((n) => n.site))]; const sc = d3.scaleOrdinal(sites, ['#a33a2b', '#2a5b8a', '#c8892f', '#6b7738', '#7b4a7a', '#3f8a8a']);
      const sim = d3.forceSimulation(nodes).force('l', d3.forceLink(links).distance(60).strength(0.6)).force('c', d3.forceManyBody().strength(-160)).force('x', d3.forceX(w / 2).strength(0.06)).force('y', d3.forceY(h / 2).strength(0.09)).force('col', d3.forceCollide(26));
      const L = svg.append('g').selectAll('line').data(links).join('line').attr('stroke', '#8b7f6e').attr('stroke-opacity', 0.5).attr('stroke-width', (l) => 0.8 + l.k * 0.8);
      const N = svg.append('g').selectAll('g').data(nodes).join('g').style('cursor', 'pointer')
        .call(d3.drag().on('start', (ev, d) => { if (!ev.active) sim.alphaTarget(0.3).restart(); d.fx = d.x; d.fy = d.y; }).on('drag', (ev, d) => { d.fx = ev.x; d.fy = ev.y; }).on('end', (ev, d) => { if (!ev.active) sim.alphaTarget(0); d.fx = null; d.fy = null; }))
        .on('click', (ev, d) => { location.hash = '#/words/' + encodeURIComponent(d.word); });
      N.append('circle').attr('r', (d) => 4 + Math.sqrt(d.n) * 1.6).attr('fill', (d) => sc(d.site)).attr('stroke', '#fbf6ea');
      N.append('text').text((d) => d.word).attr('x', (d) => 6 + Math.sqrt(d.n) * 1.6).attr('y', 4).attr('font-size', 11).attr('font-family', 'var(--mono)').attr('fill', '#2a231c').attr('paint-order', 'stroke').attr('stroke', '#fbf6ea').attr('stroke-width', 3);
      sim.on('tick', () => {
        nodes.forEach((d) => { d.x = Math.max(20, Math.min(w - 90, d.x)); d.y = Math.max(16, Math.min(h - 16, d.y)); });
        L.attr('x1', (l) => l.source.x).attr('y1', (l) => l.source.y).attr('x2', (l) => l.target.x).attr('y2', (l) => l.target.y);
        N.attr('transform', (d) => `translate(${d.x},${d.y})`);
      });
    }
    // quantities
    {
      const box = $('#st-quant'), rows = Q.rows.filter((r) => r.entries >= 10), w = box.clientWidth || 460, bh = 20, left = 90, h = rows.length * (bh + 6) + 24;
      const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${w} ${h}`).attr('role', 'img').attr('aria-label', 'Share of entries with fractions by commodity');
      const x = d3.scaleLinear([0, 100], [left, w - 40]);
      rows.forEach((r, i) => {
        const y = i * (bh + 6) + 4;
        svg.append('text').text(r.commodity).attr('x', left - 8).attr('y', y + bh / 2).attr('dy', '0.35em').attr('text-anchor', 'end').attr('font-size', 12).attr('fill', '#2a231c');
        svg.append('rect').attr('x', x(0)).attr('y', y).attr('width', x(r.share_with_fractions_pct) - x(0)).attr('height', bh).attr('rx', 2).attr('fill', r.commodity === 'people' ? '#2a5b8a' : '#c8892f');
        svg.append('text').text(r.share_with_fractions_pct + '%').attr('x', x(r.share_with_fractions_pct) + 4).attr('y', y + bh / 2).attr('dy', '0.35em').attr('font-size', 11).attr('fill', '#6e6253');
      });
      svg.append('text').text('entries with a fraction').attr('x', w - 40).attr('y', h - 4).attr('text-anchor', 'end').attr('font-size', 11).attr('fill', '#6e6253');
      $('#st-quant-t').replaceChildren(el('thead', {}, el('tr', {}, ...['Commodity', 'Entries', 'Median', 'Mean', 'Max', 'Round tens %'].map((t, i) => el('th', { class: i ? 'n' : null, text: t })))),
        el('tbody', {}, ...Q.rows.map((r) => el('tr', {}, el('td', { text: r.commodity }), ...['entries', 'median', 'mean', 'max', 'share_round_10_pct'].map((k) => el('td', { class: 'n', text: r[k] }))))));
    }
    $('#st-goods').replaceChildren(el('thead', {}, el('tr', {}, ...['Goods', 'Together', 'Expected', 'Ratio', 'q'].map((t, i) => el('th', { class: i ? 'n' : null, text: t })))),
      el('tbody', {}, ...G.pairs.slice().sort((a, b) => (b.ratio || 0) - (a.ratio || 0)).map((r) => el('tr', { style: r.q_more < 0.05 ? 'font-weight:700' : null }, el('td', { text: `${r.a} + ${r.b}` }), el('td', { class: 'n', text: r.together }), el('td', { class: 'n', text: r.expected }), el('td', { class: 'n', text: r.ratio == null ? '' : r.ratio }), el('td', { class: 'n', text: r.q_more })))));
    $('#st-scribe-note').textContent = `Tablets by scribes with four or more tablets carrying commodity signs, and how often each commodity appears. Scribe and commodity are linked beyond chance even when goods are shuffled only among tablets of the same site (p = ${SC.p_within_site.toFixed(3)}).`;
    const coms = ['grain', 'wine', 'oil', 'olives', 'figs', 'cyperus', 'people', 'livestock', 'cloth'];
    const rows = SC.table.filter((r) => r.tablets >= 4).sort((a, b) => b.tablets - a.tablets);
    const heat = d3.scaleSequential([0, 1], d3.interpolateRgb('#fbf6ea', '#a33a2b'));
    $('#st-scribe').replaceChildren(el('thead', {}, el('tr', {}, el('th', { text: 'Scribe' }), el('th', { class: 'n', text: 'Tablets' }), ...coms.map((c) => el('th', { class: 'n', text: c })))),
      el('tbody', {}, ...rows.map((r) => el('tr', {}, el('td', { text: r.scribe }), el('td', { class: 'n', text: r.tablets }), ...coms.map((c) => el('td', { class: 'n', style: `background:${heat((r[c] || 0) / r.tablets)}`, text: r[c] || '' }))))));
  }

  /* ---------- HYPOTHESES ---------- */
  /* ---------- knowledge graph ---------- */
  let KG = null, KGIDX = null, KGSTATE = { tab: 'lexicon', rule: 'all', lq: '' };
  const KTYPE_COL = { word: '#a33a2b', affix: '#2a5b8a', place: '#6b7738', commodity: '#c8892f', 'Linear B': '#7b4a7a', grammar: '#1c3b57', finding: '#3f8a8a', source: '#5a6e9c', group: '#d06a3a', site: '#9c7a2e', sign: '#b04b6a', series: '#4c7a3d', fraction: '#9c7a2e', document: '#3f8a8a' };
  const KLAY_COL = { literature: '#2a5b8a', measured: '#6b7738', derived: '#c8892f' };
  const KPRED = { fills: 'fills', list_suggests: 'by its list looks like a', usually: 'usually', meaning_check: 'meaning checked:', usage_suggests: 'by its usage looks like a', kind_calibrated: 'is probably a', proposed_as: 'has been proposed to mean', means: 'means', names_place: 'names the place', derived_from: 'is built on', has_prefix: 'has the prefix', has_suffix: 'has the suffix', contains: 'contains',
    parallels: 'matches Linear B', same_as_linear_b: 'is also written in Linear B', root_in_linear_b: 'shares a root with Linear B', role: 'role on the tablets', goes_with: 'goes with',
    found_on: 'is found on', found_at_kind_of_site: 'is found at', followed_by: 'is followed by', variant_of: 'is a variant of', discussed_in: 'is discussed in', only_at: 'is found only at',
    quantities: 'numbers after it', stands_before_sign: 'stands before the sign', written_only_by: 'is written only by', shares_tablets_with: 'shares tablets with', in_group: 'belongs to',
    compound_of: 'may be a compound with', same_stem_as: 'same stem as', same_ending_part_as: 'same ending part as', related_meaning: 'may mean', shares_function_with: 'shares its function with',
    term_for: 'may name a kind of, or recipient of', heading_for: 'heads lists of', receives_or_gives: 'gives or receives', probably: 'is probably a', local_variant_of: 'may be a local form of',
    affix_reading: 'affix reading', conflict: 'disagreement', productive_prefix: 'stands out as a prefix', productive_suffix: 'stands out as a suffix', allomorph_of: 'is a form of',
    alternates_with: 'alternates with', is: 'is', doubt: 'doubted:', in_series: 'belongs to', position: 'position in words', value_support: 'its Linear B value is', company_predicts: 'its company predicts', value_check: 'value check', keeps_company: 'its signs keep company', sound: 'may sound as', explains: 'explains', listed_with_one_unit: 'is listed with one unit:', marks: 'marks', nameendings_roles3: 'Endings of words predicted as persons by the word-kind model trained without the ending feature.', name_endings: 'name endings', also_used_as: 'is also used as', in_linear_b_as: 'in Linear B it is a', stands_for: 'stands for', counted_as: 'is counted as', records: 'records', scale_differs_by_site: 'scale differs by site', allotted_with: 'is allotted with', recorded_with: 'is recorded with', kept_apart_from: 'is kept apart from', kind_of: 'is a kind of', converges_on: 'evidence converges on', value: 'has the value', lead: 'lead', additions: 'additions', measures: 'measures', ration_ratio: 'ration ratio', diphthong_ai: 'diphthong ai', no_eu: 'no -eus', competing_readings: 'competing readings', vowel_position: 'vowel position', vowel_harmony: 'vowel harmony', coronals_at_end: 'n, r, s, t at word ends', final_alternation: 'final-sign alternation', robustness: 'robustness', adapted_in_linear_b_as: 'is written in Linear B, with a Greek ending, as', has_few_parallels: 'parallels', fractions: 'fractions', added_signs: 'added signs', affix_test: 'in the affix test it is', next_word_is: 'is followed, in order, by', linear_b_context: 'in Linear B it appears in', may_be: 'may be', fraction_base: 'fraction base', personnel_lists: 'personnel lists', context: 'context', adjective_order: 'adjective order', alternative_order: 'other word order', word_order: 'word order', used_as: 'is used as', function: 'function', heads: 'heads', opens: 'opens', found_at: 'is found at' };
  const KINV = { derived_from: 'is the base of', has_prefix: 'is the prefix of', has_suffix: 'is the suffix of', contains: 'is contained in', names_place: 'is named by', variant_of: 'has the variant',
    discussed_in: 'discusses', in_series: 'includes', next_word_is: 'comes, in order, after', stands_for: 'is written with', kind_of: 'has the kind', records: 'is recorded at', only_at: 'is the only site of', in_group: 'includes', compound_of: 'is part of the compound', goes_with: 'goes with', stands_before_sign: 'stands after',
    parallels: 'is matched in Linear A by', same_as_linear_b: 'is the Linear A word', root_in_linear_b: 'shares a root with', allomorph_of: 'has the form', alternates_with: 'alternates with',
    shares_tablets_with: 'shares tablets with', same_stem_as: 'same stem as', same_ending_part_as: 'same ending part as', local_variant_of: 'may have the local form', shares_function_with: 'lends its function to' };
  const kpred = (p) => KPRED[p] || p.replace(/_/g, ' ');
  const klabel = (id) => { const e = KG && KG.entities[id]; if (!e) return id.split(':').slice(1).join(':'); return e.type === 'finding' ? e.title : e.label; };
  async function renderKnowledge() {
    KG = await load('knowledge');
    KGIDX = { out: new Map(), in: new Map() };
    for (const f of KG.facts) {
      if (!KGIDX.out.has(f.s)) KGIDX.out.set(f.s, []); KGIDX.out.get(f.s).push(f);
      if (!f.literal) { if (!KGIDX.in.has(f.o)) KGIDX.in.set(f.o, []); KGIDX.in.get(f.o).push(f); }
    }
    const C = KG.counts;
    $('#kg-counts').replaceChildren(...[[C.facts, 'statements'], [C.by_layer.literature, 'from published work'], [C.by_layer.measured, 'measured here'], [C.by_layer.derived, 'derived by rules'], [C.entities, 'things linked']]
      .map(([n, t]) => el('div', { class: 'stat' }, el('b', { text: fmt(n) }), el('span', { text: t }))));
    const ents = Object.values(KG.entities);
    const hits = (q) => {
      q = q.trim().toUpperCase(); if (!q) return [];
      const sc = (e) => { const L = (e.type === 'finding' ? e.title : e.label).toUpperCase(); return L === q ? 0 : L.startsWith(q) ? 1 : L.includes(q) ? 2 : 9; };
      return ents.map((e) => [sc(e), e]).filter(([s]) => s < 9).sort((a, b) => a[0] - b[0] || (b[1].degree || 0) - (a[1].degree || 0)).slice(0, 14).map(([, e]) => e);
    };
    const drawHits = (L) => $('#kg-hits').replaceChildren(...L.map((e) => el('button', { class: 'chip', type: 'button', text: (e.type === 'finding' ? e.title : e.label) + ' · ' + e.type, onclick: () => { location.hash = '#/knowledge/' + encodeURIComponent(e.id); } })));
    $('#kg-q').addEventListener('input', debounce((e) => drawHits(hits(e.target.value)), 150));
    drawHits(['g:Minoan', 'm:I-', 'm:-TI', 'w:KI-RO', 'w:KU-RO', 'w:SA-RA₂', 'ser:D', 'grp:5'].map((i) => KG.entities[i]).filter(Boolean));
    drawKgTabs(); drawKgTab();
  }
  function kgFactLine(f, me) {
    const outgoing = f.s === me;
    const other = outgoing ? f.o : f.s;
    const pred = outgoing ? kpred(f.p) : (KINV[f.p] || '← ' + kpred(f.p));
    const obj = f.literal && outgoing ? el('span', { text: f.o }) : el('a', { href: '#/knowledge/' + encodeURIComponent(other), text: klabel(other) });
    const src = [];
    if (f.refs && f.refs.length) src.push(f.refs.join(', '));
    if (f.status && f.layer === 'literature' && f.status !== 'mention') src.push(f.status);
    if (f.finding) src.push(el('a', { href: '#/findings', onclick: () => setTimeout(() => { const e = $('#f-' + f.finding); if (e) e.scrollIntoView({ behavior: 'smooth' }); }, 60), text: 'finding: ' + f.finding }));
    if (f.rule) src.push('rule ' + f.rule);
    if (f.note) src.push(f.note);
    const srcEl = el('span', { class: 'src' }); src.forEach((s, i) => { if (i) srcEl.append(' · '); srcEl.append(s); });
    return el('li', {}, el('span', { class: 'pill lay-' + f.layer, text: f.layer }), el('span', { class: 'kg-pred', text: pred + ' ' }), obj, srcEl);
  }
  function showEntity(id) {
    if (!KG) return;
    const e = KG.entities[id];
    const card = $('#kg-card');
    if (!e) { card.replaceChildren(el('p', { class: 'muted', text: 'Not in the graph: ' + id })); return; }
    const out = KGIDX.out.get(id) || [], inc = KGIDX.in.get(id) || [];
    const order = { literature: 0, measured: 1, derived: 2 };
    const late = (f) => (f.p === 'discussed_in' ? 2 : ['same_stem_as', 'same_ending_part_as', 'shares_tablets_with', 'in_group'].includes(f.p) ? 1 : 0);
    const all = [...out, ...inc].sort((a, b) => late(a) - late(b) || order[a.layer] - order[b.layer] || a.p.localeCompare(b.p));
    const meta = [];
    if (e.type === 'word') {
      meta.push(`${e.n_docs || 0} inscriptions` + (e.sites ? ': ' + e.sites : ''));
      if (e.groups) meta.push(e.groups);
    }
    if (e.type === 'group') meta.push(`Words: ${e.words.join(', ')}. Most often on ${e.tablets.join(', ')}. Goods on those documents: ${e.goods.join(', ') || 'none'}.`);
    if (e.type === 'source' && e.title) meta.push(e.title);
    const links = [];
    if (e.type === 'word') links.push(el('a', { href: '#/words/' + encodeURIComponent(e.label), text: 'Word page' }));
    if (e.type === 'finding') links.push(el('a', { href: '#/findings', onclick: () => setTimeout(() => { const x = $('#f-' + e.label); if (x) x.scrollIntoView({ behavior: 'smooth' }); }, 60), text: 'Read the finding' }));
    if (e.type === 'sign') meta.push(`${e.uses} uses in words` + (e.examples && e.examples.length ? '; e.g. ' + e.examples.join(', ') : ''));
    card.replaceChildren(...[el('div', { class: 'kicker', text: e.type }), el('h3', { class: e.type === 'word' || e.type === 'affix' ? 'mono' : null, text: klabel(id) }),
      ...meta.map((m) => el('p', { class: 'muted small', text: m })), links.length ? el('p', { class: 'small' }, ...links) : null,
      el('p', { class: 'small muted', text: `${all.length} statements: ${['literature', 'measured', 'derived'].map((l) => all.filter((f) => f.layer === l).length + ' ' + l).join(', ')}.` }),
      el('ul', { class: 'kg-facts' }, ...all.slice(0, 120).map((f) => kgFactLine(f, id))),
      all.length > 120 ? el('p', { class: 'muted small', text: `…and ${all.length - 120} more.` }) : null].filter(Boolean));
    drawKgGraph(id, all);
    if (window.innerWidth < 760) card.scrollIntoView({ behavior: 'smooth' });
  }
  function drawKgGraph(id, facts) {
    const box = $('#kg-graph'); box.replaceChildren();
    const W = 600, H = 420;
    const nodes = new Map([[id, { id, fx: W / 2, fy: H / 2 }]]); const links = [];
    for (const f of facts) {
      if (f.literal) continue;
      const other = f.s === id ? f.o : f.s;
      if (!nodes.has(other)) { if (nodes.size > 40) continue; nodes.set(other, { id: other }); }
      links.push({ source: id, target: other, layer: f.layer, p: f.p });
    }
    const N = [...nodes.values()];
    if (N.length === 1) { box.append(el('p', { class: 'muted small', style: 'padding:20px', text: 'Everything said about ' + klabel(id) + ' is a statement in words (left), with no further links to draw.' })); $('#kg-legend').replaceChildren(); return; }
    const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${W} ${H}`).attr('role', 'img').attr('aria-label', 'What ' + klabel(id) + ' is linked to');
    const L = svg.append('g').selectAll('line').data(links).join('line').attr('stroke', (d) => KLAY_COL[d.layer]).attr('stroke-width', 1.6).attr('opacity', 0.7);
    const G = svg.append('g').selectAll('g').data(N).join('g').attr('class', 'kg-node').on('click', (ev, d) => { if (d.id !== id) location.hash = '#/knowledge/' + encodeURIComponent(d.id); });
    G.append('circle').attr('r', (d) => (d.id === id ? 11 : 7)).attr('fill', (d) => KTYPE_COL[(KG.entities[d.id] || {}).type] || '#8b7f6e').attr('stroke', '#fbf6ea').attr('stroke-width', 2);
    G.append('text').text((d) => { const t = klabel(d.id); return t.length > 22 ? t.slice(0, 21) + '…' : t; }).attr('x', 10).attr('y', 4).attr('font-size', (d) => (d.id === id ? 17 : 13)).attr('font-weight', (d) => (d.id === id ? 700 : 400)).attr('fill', '#2a231c');
    G.append('title').text((d) => klabel(d.id) + ' (' + ((KG.entities[d.id] || {}).type || '') + ')');
    const sim = d3.forceSimulation(N).force('l', d3.forceLink(links).id((d) => d.id).distance((d) => 120 + (links.length > 12 ? 40 : 0)).strength(0.4)).force('c', d3.forceManyBody().strength(-320))
      .force('x', d3.forceX(W / 2).strength(0.05)).force('y', d3.forceY(H / 2).strength(0.08)).force('col', d3.forceCollide(18));
    sim.on('tick', () => {
      N.forEach((d) => { d.x = Math.max(12, Math.min(W - 90, d.x)); d.y = Math.max(12, Math.min(H - 12, d.y)); });
      L.attr('x1', (d) => d.source.x).attr('y1', (d) => d.source.y).attr('x2', (d) => d.target.x).attr('y2', (d) => d.target.y);
      G.attr('transform', (d) => `translate(${d.x},${d.y})`);
    });
    const types = [...new Set(N.map((d) => (KG.entities[d.id] || {}).type).filter(Boolean))];
    $('#kg-legend').replaceChildren('Lines: ', ...['literature', 'measured', 'derived'].flatMap((l) => [el('b', { class: 'kl-' + l, text: l }), ' ']), '· Dots: ',
      ...types.flatMap((t) => [el('span', { style: `color:${KTYPE_COL[t]};font-weight:700`, text: t }), ' ']), N.length > 41 ? '· showing the first 40 links' : '');
  }
  const KTABS = [['lexicon', 'Lexicon'], ['grammar', 'Grammar'], ['derived', 'Derived statements'], ['affixes', 'Affixes'], ['families', 'Word families'], ['groups', 'Word groups'], ['quantities', 'Quantities'], ['convergence', 'Converging evidence'], ['tensions', 'Disagreements']];
  function drawKgTabs() { $('#kg-tabs').replaceChildren(...KTABS.map(([k, t]) => el('button', { class: 'chip', type: 'button', 'aria-pressed': String(KGSTATE.tab === k), text: t, onclick: () => { KGSTATE.tab = k; drawKgTabs(); drawKgTab(); } }))); }
  const kgLink = (id, text) => el('a', { href: '#/knowledge/' + encodeURIComponent(id), class: id.startsWith('w:') || id.startsWith('m:') ? 'mono' : null, text: text || klabel(id) });
  function kgTable(cols, rows) {
    return el('div', { class: 'tablewrap' }, el('table', { class: 't' }, el('thead', {}, el('tr', {}, ...cols.map(([h, n]) => el('th', { class: n ? 'n' : null, text: h })))),
      el('tbody', {}, ...rows.map((r) => el('tr', {}, ...r.map((c, i) => el('td', { class: cols[i][1] ? 'n' : null }, c ?? '')))))));
  }
  function drawKgTab() {
    const box = $('#kg-tab'), T = KG.tables, F = KG.facts;
    const factRow = (f) => [el('span', { class: 'pill lay-' + f.layer, text: f.layer }), kgLink(f.s), kpred(f.p), f.literal ? f.o : kgLink(f.o), [(f.refs || []).join(', '), f.finding ? 'finding ' + f.finding : '', f.rule ? 'rule ' + f.rule : '', f.note || ''].filter(Boolean).join(' · ')];
    if (KGSTATE.tab === 'lexicon') {
      const R = T.lexicon;
      box.replaceChildren(el('p', { class: 'muted small', text: `One line per word with anything known about it (${R.length} words): published readings and whether they fit where the word stands (vocabulary bench), the kind of word the evidence converges on, where it usually stands, candidate meanings made by the rules, affixes, role on the tablets and word group. Words with published readings first, then by weight of evidence.` }),
        kgTable([['Word'], ['Inscr.', 1], ['Published readings'], ['Meaning checked'], ['Kind (lines)'], ['Usually'], ['Candidates (derived)'], ['Affixes'], ['Role'], ['Group']],
          R.slice(0, 400).map((r) => [kgLink('w:' + r.word, r.word), r.docs, r.glosses.join('; '), (r.checks || []).join('; '), r.kind ? `${r.kind} (${r.evidence})` : '', r.usually || '', r.candidates.join('; '), r.affixes.join(' '), r.role, r.group ? kgLink(r.group, r.group.replace('grp:', 'group ')) : ''])),
        R.length > 400 ? el('p', { class: 'muted small', text: 'Showing 400; search above for the rest.' }) : null);
    } else if (KGSTATE.tab === 'grammar') {
      const R = F.filter((f) => (f.s.startsWith('g:') || f.s.startsWith('m:') || f.s.startsWith('frac:') || f.s.startsWith('ser:') || (f.s.startsWith('sg:') && f.p !== 'in_series')) && f.p !== 'discussed_in');
      const order = { literature: 0, measured: 1, derived: 2 };
      R.sort((a, b) => a.s.localeCompare(b.s) || order[a.layer] - order[b.layer]);
      box.replaceChildren(el('p', { class: 'muted small', text: 'Everything said about the language as a whole (sounds, word order, affixation, accounting conventions), about each prefix and suffix, and about the signs and their sound values, published and measured side by side.' }),
        kgTable([['Layer'], ['About'], ['Says'], ['What'], ['Source']], R.map(factRow)));
    } else if (KGSTATE.tab === 'derived') {
      const rules = KG.rules;
      const chips = el('div', { class: 'filters' }, ...[['all', 'All rules'], ...rules.map((r) => [r.id, r.id + ' ' + r.title])].map(([k, t]) => el('button', { class: 'chip', type: 'button', 'aria-pressed': String(KGSTATE.rule === k), text: t, onclick: () => { KGSTATE.rule = k; drawKgTab(); } })));
      const R = F.filter((f) => f.layer === 'derived' && (KGSTATE.rule === 'all' || f.rule === KGSTATE.rule));
      const rd = rules.find((r) => r.id === KGSTATE.rule);
      box.replaceChildren(chips, el('p', { class: 'muted small', text: rd ? rd.text : 'Statements made by rules from the published and measured layers. Each names its rule and what it rests on. Pick a rule to read how it works.' }),
        el('p', { class: 'muted small', text: `${R.length} statements${R.length > 500 ? ', showing 500' : ''}.` }), kgTable([['Layer'], ['About'], ['Says'], ['What'], ['Rests on']], R.slice(0, 500).map(factRow)));
    } else if (KGSTATE.tab === 'affixes') {
      const pr = F.filter((f) => f.p.startsWith('productive_'));
      const affRow = (r) => [kgLink('m:' + (r.affix.startsWith('-') ? r.affix : r.affix), r.affix), r.pairs, r.expected, r.ratio, r.examples.slice(0, 4).join('; ')];
      box.replaceChildren(el('h3', { text: 'Signs that stand out as affixes (tested)' }), el('p', { class: 'muted small', text: 'From the finding "Prefix signs stand out in Linear A as much as suffix signs": pairs against vocabularies reshuffled position by position, with the SigLA transcription as a second reading.' }),
        kgTable([['Affix'], ['Kind'], ['Result']], pr.map((f) => [kgLink(f.s), f.p.replace('productive_', ''), f.o])),
        el('h3', { style: 'margin-top:20px', text: 'Affixes proposed in print, checked by the test (rule R19)' }),
        kgTable([['Affix'], ['Verdict'], ['lineara.xyz'], ['SigLA']], (T.published_affixes || []).map((r) => [kgLink('m:' + r.affix, r.affix), r.verdict, r.main, r.sigla])),
        el('h3', { style: 'margin-top:20px', text: 'Every first sign that strips to a known word (rule R1)' }), el('p', { class: 'muted small', text: 'Expected = words starting with that sign × the overall rate at which a word minus its first sign is itself a word. A rough screen; the tested table above is the one to rely on.' }),
        kgTable([['Prefix'], ['Pairs', 1], ['Expected', 1], ['Ratio', 1], ['Examples (base → word)']], T.prefixes.map(affRow)),
        el('h3', { style: 'margin-top:20px', text: 'Every last sign that strips to a known word (rule R2)' }),
        kgTable([['Suffix'], ['Pairs', 1], ['Expected', 1], ['Ratio', 1], ['Examples (base → word)']], T.suffixes.map(affRow)));
    } else if (KGSTATE.tab === 'families') {
      box.replaceChildren(el('h3', { text: 'Stem families: words that differ only in the last sign' }),
        kgTable([['Stem'], ['Words'], ['Endings'], ['Sites']], T.stem_families.map((r) => [el('span', { class: 'mono', text: r.stem + '-' }), el('span', {}, ...r.words.flatMap((w, i) => [i ? ', ' : '', kgLink('w:' + w, w)])), r.endings.map((x) => '-' + x).join(' '), r.sites.join(', ')])),
        el('h3', { style: 'margin-top:20px', text: 'Which endings swap, and which first signs swap' }),
        el('div', { class: 'grid2' }, kgTable([['Endings'], ['Pairs', 1]], T.ending_pairs.map((r) => [r.pair, r.n])), kgTable([['First signs'], ['Pairs', 1]], T.initial_pairs.map((r) => [r.pair, r.n]))),
        el('h3', { style: 'margin-top:20px', text: 'Same stem at different sites (rule R9)' }), el('p', { class: 'muted small', text: 'Each form is found at one site only. Candidates for local forms of one word.' }),
        kgTable([['Word'], ['Site'], ['Word'], ['Site']], T.local_variants.map((r) => [kgLink('w:' + r.a, r.a), r.site_a, kgLink('w:' + r.b, r.b), r.site_b])));
    } else if (KGSTATE.tab === 'groups') {
      box.replaceChildren(el('p', { class: 'muted small', text: 'Words that share tablets more often than chance (hypergeometric test, two faces of a tablet counted once, corrected for all pairs), split into communities. Group 5 is the libation formula, found without being told; the others are recurring lists.' }),
        kgTable([['Group'], ['Words'], ['Most often on'], ['Goods on those documents'], ['Sites']], T.groups.map((g) => [kgLink(g.id, g.id.replace('grp:', '')), el('span', {}, ...g.words.flatMap((w, i) => [i ? ', ' : '', kgLink('w:' + w, w)])), g.tablets.join(', '), g.goods.join(', '), g.sites.join(', ')])),
        el('h3', { style: 'margin-top:20px', text: 'Pairs behind the groups' }),
        kgTable([['Word'], ['Word'], ['Together', 1], ['Tablets', 1], ['Tablets', 1], ['p', 1]], T.cooccurrence.map((r) => [kgLink('w:' + r.a, r.a), kgLink('w:' + r.b, r.b), r.together, r.n_a, r.n_b, d3.format('.1e')(r.p)])));
    } else if (KGSTATE.tab === 'quantities') {
      box.replaceChildren(el('p', { class: 'muted small', text: 'For every word followed by a number three or more times: the numbers. Words counted almost only in ones are likely persons or single items; large numbers point to goods or totals.' }),
        kgTable([['Word'], ['Numbers', 1], ['Median', 1], ['Min', 1], ['Max', 1], ['Share of 1s', 1], ['With fractions', 1]], T.quantities.map((r) => [kgLink('w:' + r.word, r.word), r.n, r.median, r.min, r.max, Math.round(r.ones * 100) + '%', r.fractions || ''])));
    } else if (KGSTATE.tab === 'convergence') {
      box.replaceChildren(el('p', { class: 'muted small', text: 'Words where separate statements point to the same kind of word: a person, a place, a transaction term, a goods term, or a religious word (rule R17). The more lines and layers, the safer the label; a word that converges on two kinds is ambiguous.' }),
        kgTable([['Word'], ['Kind'], ['Lines', 1], ['Layers'], ['Evidence'], ['Also points to']], T.convergence.map((r) => [kgLink('w:' + r.word, r.word), r.kind, r.lines, r.layers.join(', '), r.evidence.join('; '), r.also.join(', ')])));
    } else if (KGSTATE.tab === 'tensions') {
      const CR = T.competing || [];
      const R = F.filter((f) => f.p === 'conflict' || (f.layer === 'measured' && /tension/.test(f.note || '')) || (f.layer === 'literature' && f.status === 'contested'));
      box.replaceChildren(el('p', { class: 'muted small', text: 'Where published readings and this project\'s counts pull apart, and readings that are argued against in print. These are the places where a new text or a new test would teach the most.' }),
        kgTable([['Layer'], ['About'], ['Says'], ['What'], ['Source']], R.map(factRow)),
        el('h3', { style: 'margin-top:20px', text: 'Competing published readings (rule R18)' }),
        kgTable([['About'], ['Readings (sources)']], CR.map((r) => [kgLink(r.about, r.label), r.readings.map((x) => `${x.reading} (${x.refs.join(', ')})`).join(' | ')])));
    }
  }

  async function renderHypotheses() {
    const [D, F] = await Promise.all([load('hypotheses'), load('findings')]);
    const N = D.nodes.map((n) => ({ ...n })), byId = new Map(N.map((n) => [n.id, n]));
    const LK = D.links.map((l) => ({ ...l, s: byId.get(l.source), t: byId.get(l.target) }));
    const off = new Set();
    const STC = { 'well supported': '#2a5b8a', supported: '#5a86b0', open: '#c8892f', undermined: '#a33a2b', 'at risk': '#7b4a7a', 'switched off': '#8b7f6e' };
    function compute(offSet, extra) {
      const st = new Map();
      N.filter((n) => n.type === 'hypothesis').forEach((h) => {
        if (offSet.has(h.id)) { st.set(h.id, 'switched off'); return; }
        let s = 0;
        LK.filter((l) => l.target === h.id && l.s.type === 'evidence' && !offSet.has(l.source)).forEach((l) => { s += l.rel === 'supports' ? l.w : l.rel === 'undermines' ? -l.w : 0; });
        if (extra && extra.has(h.id)) s += extra.get(h.id);
        h.score = s;
        st.set(h.id, s >= 3 ? 'well supported' : s >= 1 ? 'supported' : s === 0 ? 'open' : 'undermined');
      });
      // propagate risk through 'requires'
      let changed = true;
      while (changed) {
        changed = false;
        LK.filter((l) => l.rel === 'requires').forEach((l) => {
          const dep = st.get(l.target);
          if ((dep === 'undermined' || dep === 'switched off' || dep === 'at risk') && !['switched off', 'at risk', 'undermined'].includes(st.get(l.source))) { st.set(l.source, 'at risk'); changed = true; }
        });
      }
      return st;
    }
    const base = compute(new Set());
    // load: how many hypotheses change status if a node is switched off
    const loadRank = N.filter((n) => n.type !== 'future').map((n) => {
      const s2 = compute(new Set([n.id])); let c = 0;
      s2.forEach((v, k) => { if (k !== n.id && v !== base.get(k)) c += 1; });
      return { n, c };
    }).sort((a, b) => b.c - a.c);
    $('#hy-load').replaceChildren(el('thead', {}, el('tr', {}, el('th', { text: 'If this were false' }), el('th', { class: 'n', text: 'Hypotheses affected' }))),
      el('tbody', {}, ...loadRank.filter((x) => x.c > 0).slice(0, 12).map((x) => el('tr', { class: 'click', onclick: () => select(x.n.id) }, el('td', { text: x.n.title }), el('td', { class: 'n', text: x.c })))));
    // value of a future find: how many hypotheses change status if it comes out for (+2) or against (-2) what it tests
    const futures = N.filter((n) => n.type === 'future').map((n) => {
      const tested = LK.filter((l) => l.source === n.id && l.rel === 'would test').map((l) => l.target);
      const diff = (d) => { const s2 = compute(new Set(), new Map(tested.map((h) => [h, d]))); let c = 0; s2.forEach((v, k) => { if (v !== base.get(k)) c += 1; }); return c; };
      return { n, up: diff(2), down: diff(-2), k: tested.length };
    }).sort((a, b) => (b.up + b.down) - (a.up + a.down));
    if ($('#hy-voi')) $('#hy-voi').replaceChildren(el('thead', {}, el('tr', {}, el('th', { text: 'Future find' }), el('th', { class: 'n', text: 'Changes if it confirms' }), el('th', { class: 'n', text: 'if it refutes' }))),
      el('tbody', {}, ...futures.map((x) => el('tr', { class: 'click', onclick: () => select(x.n.id) }, el('td', { text: x.n.title }), el('td', { class: 'n', text: x.up }), el('td', { class: 'n', text: x.down })))));
    // layout: three columns
    const box = $('#hy-graph'), W = Math.max(980, box.clientWidth || 1200);
    const colW = [W * 0.31, W * 0.31, W * 0.27], gx = [10, W * 0.355, W * 0.715], rowH = 30;
    const ev = N.filter((n) => n.type === 'evidence'), hy = N.filter((n) => n.type === 'hypothesis'), fu = N.filter((n) => n.type === 'future');
    // order evidence by the position of the hypothesis they point to, to reduce crossings
    const hIndex = new Map(hy.map((h, i) => [h.id, i]));
    ev.forEach((e) => { const ts = LK.filter((l) => l.source === e.id).map((l) => hIndex.get(l.target)); e.ord = d3.mean(ts); });
    ev.sort((a, b) => a.ord - b.ord);
    fu.forEach((f) => { const ts = LK.filter((l) => l.source === f.id).map((l) => hIndex.get(l.target)); f.ord = d3.mean(ts); });
    fu.sort((a, b) => a.ord - b.ord);
    const H = Math.max(ev.length, hy.length) * rowH + 60;
    const place = (arr, c) => arr.forEach((n, i) => { n.x = gx[c]; n.w = colW[c]; n.y = 40 + i * (H - 60) / arr.length; n.h = 24; });
    place(ev, 0); place(hy, 1); place(fu, 2);
    const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${W} ${H}`).attr('role', 'img').attr('aria-label', 'Graph of hypotheses and evidence');
    [['Observations', 0], ['Hypotheses', 1], ['Future finds that would decide', 2]].forEach(([t, c]) => svg.append('text').text(t).attr('x', gx[c]).attr('y', 18).attr('font-family', 'var(--serif)').attr('font-size', 17).attr('font-weight', 700).attr('fill', '#2a231c'));
    const RC = { supports: '#2a5b8a', undermines: '#a33a2b', requires: '#6e6253', contradicts: '#7b4a7a', 'would test': '#c8892f' };
    const path = (l) => {
      if (l.s.type === 'hypothesis' && l.t.type === 'hypothesis') { // arc on the right edge of the column
        const x = l.s.x + l.s.w, y1 = l.s.y + 12, y2 = l.t.y + 12, bulge = 14 + Math.abs(y2 - y1) * 0.12;
        return `M${x},${y1} C${x + bulge},${y1} ${x + bulge},${y2} ${x},${y2}`;
      }
      const [a, b] = l.s.type === 'future' ? [l.t, l.s] : [l.s, l.t];
      const x1 = a.x + a.w, y1 = a.y + 12, x2 = b.x, y2 = b.y + 12, mx = (x1 + x2) / 2;
      return `M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2},${y2}`;
    };
    const links = svg.append('g').selectAll('path').data(LK).join('path').attr('class', 'hy-link').attr('d', path).attr('fill', 'none')
      .attr('stroke', (l) => RC[l.rel]).attr('stroke-width', (l) => (l.rel === 'supports' || l.rel === 'undermines' ? 0.8 + l.w * 0.8 : 1.2)).attr('stroke-opacity', 0.55)
      .attr('stroke-dasharray', (l) => (l.rel === 'requires' ? '4 3' : l.rel === 'would test' ? '2 3' : l.rel === 'contradicts' ? '7 3' : null));
    const nodes = svg.append('g').selectAll('g').data(N).join('g').attr('class', 'hy-node').attr('transform', (n) => `translate(${n.x},${n.y})`).on('click', (ev, n) => select(n.id));
    nodes.append('rect').attr('width', (n) => n.w).attr('height', 24).attr('rx', (n) => (n.type === 'hypothesis' ? 12 : 4));
    nodes.append('text').attr('x', 10).attr('y', 16).text((n) => { const t = n.title, max = Math.floor(n.w / 6.3); return t.length > max ? t.slice(0, max - 1) + '…' : t; });
    nodes.append('title').text((n) => n.title);
    const legend = $('#hy-tools');
    legend.replaceChildren(...Object.entries(STC).map(([k, c]) => el('span', { class: 'statepill', style: `background:${c}`, text: k })),
      el('span', { class: 'small muted', style: 'margin-left:8px' }, 'Lines: ', el('b', { style: 'color:#2a5b8a', text: 'supports' }), ' · ', el('b', { style: 'color:#a33a2b', text: 'undermines' }), ' · ', el('b', { style: 'color:#6e6253', text: 'requires' }), ' · ', el('b', { style: 'color:#7b4a7a', text: 'contradicts' }), ' · ', el('b', { style: 'color:#c8892f', text: 'would test' })),
      el('button', { class: 'chip', type: 'button', text: 'Reset', onclick: () => { off.clear(); paint(); select(null); } }));
    let sel = null;
    function paint() {
      const st = compute(off);
      nodes.classed('off', (n) => off.has(n.id));
      nodes.select('rect').attr('fill', (n) => (n.type === 'hypothesis' ? STC[st.get(n.id)] : n.type === 'evidence' ? '#fbf6ea' : '#f6ead0'))
        .attr('stroke', (n) => (n.type === 'hypothesis' ? STC[st.get(n.id)] : n.type === 'evidence' ? '#2a5b8a' : '#c8892f'));
      nodes.select('text').style('fill', (n) => (n.type === 'hypothesis' ? '#fff' : null));
      if (sel) {
        const nb = new Set([sel]); LK.forEach((l) => { if (l.source === sel) nb.add(l.target); if (l.target === sel) nb.add(l.source); });
        nodes.classed('dim', (n) => !nb.has(n.id)); links.classed('dim', (l) => l.source !== sel && l.target !== sel);
      } else { nodes.classed('dim', false); links.classed('dim', false); }
      if (sel) info(sel, st);
    }
    function info(id, st) {
      const n = byId.get(id), box2 = $('#hy-info');
      const inc = LK.filter((l) => l.target === id), out = LK.filter((l) => l.source === id);
      const INV = { requires: 'needed by', 'would test': 'could be decided by', supports: 'supported by', undermines: 'undermined by', contradicts: 'contradicts' };
      const li = (l, other) => el('li', {}, el('span', { style: `color:${RC[l.rel]};font-weight:700`, text: (other === l.s ? INV[l.rel] : l.rel) + ' ' }), el('a', { href: '#/hypotheses', onclick: (e) => { e.preventDefault(); select(other.id); }, text: other.title }));
      const f = n.finding && F.find((x) => x.id === n.finding);
      const changed = []; if (off.size) { const b = compute(new Set()), s = compute(off); s.forEach((v, k) => { if (v !== b.get(k)) changed.push(`${byId.get(k).title}: ${b.get(k)} → ${v}`); }); }
      box2.replaceChildren(
        el('div', { class: 'small muted', style: 'font-weight:700;text-transform:uppercase;letter-spacing:.06em', text: n.type === 'future' ? 'Future find' : n.type }),
        el('h3', { text: n.title }),
        n.type === 'hypothesis' ? el('p', {}, el('span', { class: 'statepill', style: `background:${STC[st.get(id)]}`, text: st.get(id) }), ` score ${n.score ?? 0}`, n.origin ? ` · ${n.origin}` : '') : '',
        n.text ? el('p', { text: n.text }) : '',
        f ? el('p', { class: 'small' }, 'From the finding ', el('a', { href: '#/findings', text: f.title }), '.') : '',
        inc.length ? el('div', {}, el('p', { class: 'small muted', style: 'margin:0', text: 'Pointing here' }), el('ul', {}, ...inc.map((l) => li(l, l.s)))) : '',
        out.length ? el('div', {}, el('p', { class: 'small muted', style: 'margin:0', text: 'Pointing out' }), el('ul', {}, ...out.map((l) => li(l, l.t)))) : '',
        n.type !== 'future' ? el('button', { class: 'btn', type: 'button', text: off.has(id) ? 'Switch it back on' : 'Suppose this is false', onclick: () => { if (off.has(id)) off.delete(id); else off.add(id); paint(); } }) : el('p', { class: 'small muted', text: `One find here would bear on ${out.length} hypotheses at once.` }),
        changed.length ? el('div', { style: 'margin-top:12px' }, el('p', { class: 'small', style: 'font-weight:700;margin:0', text: 'With your switches, these change:' }), el('ul', {}, ...changed.map((c) => el('li', { class: 'small', text: c })))) : '');
    }
    function select(id) { sel = id; paint(); if (!id) $('#hy-info').replaceChildren(el('p', { class: 'muted', style: 'margin:0', text: 'Tap a node to see what it rests on and what rests on it.' })); }
    paint();
  }

  /* ---------- FINDINGS ---------- */
  let ROB = {};
  const HISTORY = /\b(withdrawn|earlier (finding|reading|version|result|run|test|step|claim)s?|previously|was wrong|were wrong|(was|were|been) corrected|downgraded|no longer|first pass|first reading|Steps? \d+[a-z]?|\d{1,2} Dec)\b/i;
  const current = (t) => (t || '').split(/(?<=[.;])\s+(?=[A-Z(])/).filter((x) => !HISTORY.test(x)).join(' ');
  async function renderFindings() {
    const F = (await load('findings')).filter((f) => f.status !== 'correction');
    ROB = await load('robustness').catch(() => ({}));
    PRI = (await load('priors').catch(() => [])).filter((x) => x.status !== 'preprint');
    const priorsOf = (id) => PRI.filter((x) => (x.ours || []).includes(id));
    const novelty = (f) => { const P = priorsOf(f.id); return !P.length ? 'none' : P.some((x) => x.rediscovered) ? 'repeats' : 'tests'; };
    const PV0 = await load('pvalues').catch(() => null);
    const SURV = new Set(PV0 ? PV0.rows.filter((r) => r.survives_bh).map((r) => r.finding) : []);
    const strong = (f) => { const rb = ROB[f.id] || []; return f.status === 'holds' && SURV.has(f.id) && rb.filter((x) => x.verdict === 'holds').length >= 3 && !rb.some((x) => x.verdict === 'weakens'); };
    const NOV = { 'Repeats published work': 'repeats', 'Tests a published claim': 'tests', 'No published counterpart found': 'none' };
    const areas = ['All', ...(F.some(strong) ? ['Strongest'] : []), ...Object.keys(NOV), ...new Set(F.map((f) => f.area))];
    let cur = 'All';
    const draw = () => {
      $('#find-filters').replaceChildren(...areas.map((a) => el('button', { class: 'chip', type: 'button', 'aria-pressed': String(a === cur), text: a, onclick: () => { cur = a; draw(); } })));
      const L = F.filter((f) => cur === 'All' || f.area === cur || (cur === 'Recent' && (f.added || f.updated)) || (cur === 'Strongest' && strong(f)) || (NOV[cur] && novelty(f) === NOV[cur]));
      $('#findings').replaceChildren(...(cur === 'Strongest' ? [el('p', { class: 'muted small', text: 'Findings that hold, have a p-value that survives the correction across all findings, and have passed three or more robustness checks with none weakening them.' })] : []),
        ...(NOV[cur] ? [el('p', { class: 'muted small', text: 'Sorted against ' + PRI.length + ' published claims read so far (data/priors.json; preprints not counted). "No published counterpart found" is not proof of novelty: the library is still being read.' })] : []), ...L.map(findingCard));
    };
    draw();
    const RV = Object.values(ROB).flat(); const rc = (v) => RV.filter((x) => x.verdict === v).length;
    if (RV.length && $('#rob-sum')) $('#rob-sum').textContent = `Robustness: ${RV.length} checks on ${Object.keys(ROB).length} findings (another transcription, tablet-level counts, site splits, split halves, Linear B controls, sensitivity to batches and bias): ${rc('holds')} hold, ${rc('weakens')} weaken a finding, ${rc('n/a')} could not be run on these data. Open 'Robustness checks' under any finding to see them.`;
    const PV = await load('pvalues').catch(() => null);
    if (PV) {
      $('#pv-sum').textContent = `${PV.n} p-values are stated in the findings above; ${PV.survive} stay below the Benjamini–Hochberg threshold for a 5% false-discovery rate across all of them. Tests on the 'against' side are meant to come out large.`;
      $('#pvtable').replaceChildren(el('thead', {}, el('tr', {}, ...['Finding', 'Test', 'p', 'BH threshold', 'Survives'].map((x, i) => el('th', { class: i > 1 ? 'n' : null, text: x })))),
        el('tbody', {}, ...PV.rows.map((r) => el('tr', {}, el('td', {}, el('a', { href: '#/findings', onclick: () => setTimeout(() => { const e = $('#f-' + r.finding); if (e) e.scrollIntoView({ behavior: 'smooth' }); }, 50), text: r.finding })), el('td', { text: r.label }), el('td', { class: 'n', text: r.p < 0.0001 ? '<0.0001' : r.p }), el('td', { class: 'n', text: r.bh_threshold }), el('td', { class: 'n', text: r.survives_bh ? 'yes' : '—' })))));
    }
    const R = await load('linb_control');
    $('#linbtable').replaceChildren(el('thead', {}, el('tr', {}, ...['Script', 'Level', 'Scope', 'Tablets', 'Repeated words', 'In one place %', 'If random %'].map((h, i) => el('th', { class: i > 2 ? 'n' : null, text: h })))),
      el('tbody', {}, ...R.map((r) => el('tr', {}, el('td', { text: r.script }), el('td', { text: r.level }), el('td', { text: r.scope }), el('td', { class: 'n', text: fmt(r.docs) }), el('td', { class: 'n', text: fmt(r.repeated) }), el('td', { class: 'n', text: r.observed_pct }), el('td', { class: 'n', text: r.random_pct })))));
    const LO = await load('locality');
    $('#localitytable').replaceChildren(el('thead', {}, el('tr', {}, ...['Objects', 'With words', 'Repeated words', 'At one site %', 'If random %'].map((h, i) => el('th', { class: i ? 'n' : null, text: h })))),
      el('tbody', {}, ...LO.map((r) => el('tr', {}, el('td', { text: r.group }), el('td', { class: 'n', text: r.docs_with_words }), el('td', { class: 'n', text: r.repeated_words }), el('td', { class: 'n', text: Math.round(r.observed_single_site * 100) }), el('td', { class: 'n', text: Math.round(r.expected_if_random * 100) })))));
  }
  let PRI = [];
  const PSTAT = { accepted: 'accepted', supported: 'argued with evidence', contested: 'contested', open: 'an open question' };
  function priorsBlock(id) {
    const P = PRI.filter((x) => (x.ours || []).includes(id));
    if (!P.length) return '';
    const rep = P.some((x) => x.rediscovered);
    return el('details', { class: 'robust' }, el('summary', { text: (rep ? 'Repeats published work' : 'Tests published claims') + ` (${P.length})` }),
      el('ul', {}, ...P.map((x) => el('li', {}, el('span', { class: 'rv rv-' + (x.rediscovered ? 'weakens' : 'holds'), text: x.rediscovered ? 'repeats' : 'tests' }), ' ' + x.claim + ' ', el('span', { class: 'muted', text: '(' + x.sources.join('; ') + '; ' + (PSTAT[x.status] || x.status) + ')' + (x.note ? ' — ' + x.note : '') })))));
  }
  function robustBlock(id) {
    const L = ROB[id];
    if (!L || !L.length) return '';
    const c = (v) => L.filter((x) => x.verdict === v).length;
    const sum = [['holds', 'holds'], ['weakens', 'weakens'], ['fails', 'fails'], ['n/a', 'not possible']].filter(([v]) => c(v)).map(([v, t]) => `${c(v)} ${t}`).join(', ');
    return el('details', { class: 'robust' }, el('summary', { text: `Robustness checks: ${sum}` }),
      el('ul', {}, ...L.map((x) => el('li', {}, el('span', { class: 'rv rv-' + x.verdict.replace('/', ''), text: x.verdict }), el('b', { text: ' ' + x.check + ': ' }), x.detail))));
  }
  function findingCard(f) {
    return el('article', { class: 'finding ' + f.status, id: 'f-' + f.id },
      el('div', { class: 'head' }, el('span', { class: 'pill ' + f.status, text: STATUS[f.status] }), el('span', { class: 'area', text: f.area }), f.sigla_replication ? el('span', { class: 'area', title: 'Re-run on the independent SigLA transcription', text: f.sigla_replication === 'yes' ? 'replicated on SigLA' : 'partly replicated on SigLA' }) : ''),
      el('h3', { text: f.title }), el('p', { text: current(f.claim) }),
      f.numbers && f.numbers.length ? el('div', { class: 'nums' }, ...f.numbers.map((n) => el('div', { class: 'num' }, el('div', { class: 'v' + (String(n.observed).length > 16 ? ' long' : ''), text: typeof n.observed === 'number' ? fmt(n.observed) : n.observed }), el('div', { class: 'l', text: n.label + (n.kind === 'control' ? ' (comparison run)' : n.kind === 'exploratory' ? ' (lead, found after looking)' : '') }), n.control ? el('div', { class: 'c', text: 'Control: ' + n.control }) : ''))) : '',
      current(f.detail) ? el('p', { text: current(f.detail) }) : '',
      current(f.caveat) ? el('p', { class: 'cav', text: current(f.caveat) }) : '',
      f.publication ? el('p', { class: 'cav' }, el('b', { text: 'In the literature: ' + f.publication.status + '. ' }), f.publication.prior + ' ', el('i', { text: 'Ours: ' + f.publication.ours })) : '',
      priorsBlock(f.id),
      robustBlock(f.id),
      f.data && f.data.length ? el('div', { class: 'files' }, 'Data: ', ...f.data.map((d) => el('a', { href: DATA + d + '.json', text: d + '.json' }))) : '');
  }

  /* ---------- LITERATURE ---------- */
  let LITMAP = null;
  const litMap = async () => { if (!LITMAP) LITMAP = new Map((await load('literature')).map((r) => [r.id, r])); return LITMAP; };
  const shortAuth = (r) => (r.authors && r.authors.length ? r.authors[0].split(' ').slice(-1)[0] + (r.n_authors > 2 ? ' et al.' : r.n_authors === 2 ? ' & ' + r.authors[1].split(' ').slice(-1)[0] : '') : 'Anon.');
  const litLink = (r) => (safeUrl(r.url) ? el('a', { href: r.url, target: '_blank', rel: 'noopener', title: r.title, text: `${shortAuth(r)} ${r.year || ''}` }) : el('span', { title: r.title, text: `${shortAuth(r)} ${r.year || ''}` }));
  async function wordRole(w) {
    const R = (await load('word_roles2')).roles.find((r) => r.word === w);
    if (!R) return '';
    const bits = [`${R.docs} documents at ${R.sites} site${R.sites === 1 ? '' : 's'}`, `followed by a number ${Math.round(R.then_number * 100)}%`, `by a commodity sign ${Math.round(R.then_logogram * 100)}%`, `first word ${Math.round(R.first * 100)}%`];
    if (R.goods) bits.push(`most often with ${R.goods} (${Math.round(R.goods_share * 100)}%)`);
    return el('p', { class: 'small' }, el('b', { text: 'Likely role: ' }), R.role, el('span', { class: 'muted', text: ' — ' + bits.join('; ') + '.' }));
  }
  async function wordGloss(w) {
    const G = (await load('word_glosses'))[w];
    if (!G || !G.length) return '';
    return el('p', { class: 'small' }, el('b', { text: 'Meanings proposed in the literature: ' }), ...G.slice(0, 6).map((g, i) => [i ? '; ' : '', `‘${g.gloss}’ (${g.refs.join(', ')}${g.peer_reviewed ? '' : ', not peer-reviewed'})`]).flat(), el('span', { class: 'muted', text: ' — extracted automatically; proposals, not readings.' }));
  }
  async function wordLit(w) {
    const LW = (await load('lit_words'))[w];
    if (!LW || !LW.length) return '';
    const LIT = await litMap();
    return el('p', { class: 'small' }, el('b', { text: 'In the literature: ' }), ...LW.slice(0, 10).map(([wid, n], i) => { const r = LIT.get(wid); return r ? [i ? '; ' : '', litLink(r), n > 1 ? ` (${n}×)` : '', /preprint/.test(r.kind) ? el('span', { class: 'muted', text: ' [not peer-reviewed]' }) : ''] : ''; }).flat());
  }
  const ACC = { 'full text read': 'read', 'open access (not yet read)': 'oa', paywalled: 'pay', 'behind a bot check': 'bot' };
  async function renderLiterature() {
    const [L, S] = await Promise.all([load('literature'), load('lit_stats')]);
    await objects();
    $('#lit-stats').replaceChildren(...[[S.n_works, 'works catalogued'], [S.fulltext, 'read in full by machine'], [S.access['open access (not yet read)'] || 0, 'open access, queued'], [S.access.paywalled || 0, 'paywalled'], [S.objects_cited, 'inscriptions cited']].map(([v, l]) => el('div', { class: 'stat' }, el('b', { text: fmt(v) }), el('span', { text: l }))));
    $('#lit-objs').replaceChildren(...S.top_objects.slice(0, 30).map(([id, n]) => el('button', { type: 'button', title: `${n} works`, text: `${id} · ${n}`, onclick: () => openObject(id) })));
    if (S.quiet_words && $('#lit-quiet')) $('#lit-quiet').replaceChildren(...S.quiet_words.map(([w, n, k]) => el('button', { type: 'button', class: 'mono', title: `${n} documents, ${k} works`, text: `${w} · ${n} docs · ${k} works`, onclick: () => { location.hash = '#/words/' + encodeURIComponent(w); } })));
    $('#lit-words').replaceChildren(...S.top_words.slice(0, 30).map(([w, n]) => el('button', { type: 'button', class: 'mono', title: `${n} works`, text: `${w} · ${n}`, onclick: () => { location.hash = '#/words/' + encodeURIComponent(w); } })));
    $('#lit-att').replaceChildren(el('thead', {}, el('tr', {}, ...['Site', 'Documents', 'Citations in works', 'Per document'].map((h, i) => el('th', { class: i ? 'n' : null, text: h })))),
      el('tbody', {}, ...S.attention_by_site.map((r) => el('tr', {}, el('td', { text: r.site }), el('td', { class: 'n', text: fmt(r.documents) }), el('td', { class: 'n', text: fmt(r.paper_mentions) }), el('td', { class: 'n', text: r.per_document.toFixed(2) })))));
    const opts = (sel, vals) => { const s = $(sel); vals.forEach((v) => s.append(el('option', { value: v, text: v }))); };
    opts('#lit-access', Object.keys(S.access));
    opts('#lit-kind', Object.keys(S.kind));
    opts('#lit-topic', S.topics.map((t) => t[0]));
    let shown = 60;
    const draw = () => {
      const q = $('#lit-q').value.trim().toLowerCase(), a = $('#lit-access').value, k = $('#lit-kind').value, t = $('#lit-topic').value, so = $('#lit-sort').value;
      let R = L.filter((r) => (!a || r.access === a) && (!k || r.kind === k) && (!t || r.topics.includes(t)) &&
        (!q || [r.title, r.venue, ...(r.authors || []), ...r.inscriptions, ...r.words].join(' ').toLowerCase().includes(q)));
      const key = { read: (r) => [-r.fulltext, -r.cited], cited: (r) => [-r.cited], new: (r) => [-(r.year || 0)], old: (r) => [r.year || 9999], objs: (r) => [-r.n_inscriptions] }[so];
      R = R.slice().sort((x, y) => { const kx = key(x), ky = key(y); for (let i = 0; i < kx.length; i++) if (kx[i] !== ky[i]) return kx[i] - ky[i]; return 0; });
      $('#lit-count').textContent = `${fmt(R.length)} works`;
      $('#lit-list').replaceChildren(...R.slice(0, shown).map(litCard));
      $('#lit-more').hidden = R.length <= shown;
    };
    ['#lit-access', '#lit-kind', '#lit-topic', '#lit-sort'].forEach((s) => $(s).addEventListener('change', () => { shown = 60; draw(); }));
    $('#lit-q').addEventListener('input', debounce(() => { shown = 60; draw(); }, 150));
    $('#lit-more').addEventListener('click', () => { shown += 90; draw(); });
    draw();
  }
  function litCard(r) {
    const title = safeUrl(r.url) ? el('a', { href: r.url, target: '_blank', rel: 'noopener', text: r.title }) : r.title;
    return el('article', { class: 'litrow' },
      el('div', { class: 'head' }, el('span', { class: 'pill acc-' + (ACC[r.access] || 'pay'), text: r.access }), el('span', { class: 'area', text: r.kind }), r.cited ? el('span', { class: 'area', text: `cited ${r.cited}×` }) : ''),
      el('h3', {}, title),
      el('p', { class: 'small muted' }, [(r.authors || []).join(', ') + (r.n_authors > 4 ? ' et al.' : ''), r.year, r.venue].filter(Boolean).join(' · ')),
      el('p', { class: 'small', text: r.profile }),
      r.inscriptions.length ? el('div', { class: 'rel' }, ...r.inscriptions.slice(0, 14).map((id) => el('button', { type: 'button', text: id, onclick: () => openObject(id) }))) : '');
  }

  /* ---------- DATA ---------- */
  const FILES = {
    clues: 'Archaeological clue catalogues: 1,129 cited finds, installations and images from Minoan and Mycenaean sites, in our own words (analysis/co/clues_build.py).',
    generator: 'Hypothesis generator: every text with words, its register and goods family, and candidate readings per word with prior weights (analysis/generator_build.py).',
    objects: 'One record per inscribed object: text, glyphs, findspot, scribe, museum number, size, seal, SigLA reading, meaning-map position, image links.',
    object_links: 'Pairs of objects sharing a scribe, a seal, a rare word, or cited together in Younger\'s commentary.',
    findings: 'The findings on this site, with numbers and controls.',
    new_finds: 'Texts taken in by the monthly search, with their sources. Not yet part of objects.json (analysis/monthly/update.py).',
    news: 'What new texts and identifications changed: words before and after.',
    sites: 'Findspots with coordinates, counts and a short archaeological profile.',
    words: 'Every word of two or more signs, with its sites and inscriptions.',
    word_context: 'Words and the commodity signs, site types and object types they go with beyond chance.',
    linear_b_parallels: 'Linear B parallels compiled by lineara.xyz (identical words, identical roots, similar words).',
    ab_matches: 'Linear A words found in Linear B, and how Linear B uses them.', ab_summary: 'Linear A-B match count against shuffled values.',
    links: 'Pairs of sites that share words.', seal_links: 'Pairs of sites where the same seal stamped clay.', seals: 'Seals shared between sites (Montecchi; Hallager).',
    clusters: 'Clusters of the meaning map.',
    toponym_summary: 'Place-name test against random sound values.', toponym_hits: 'The place-name matches.',
    phonotactics: 'Distance between Linear A and Linear B (Knossos, Pylos) sign patterns.',
    locality: 'Locality of vocabulary by object type.', linb_control: 'The locality test on Linear A and Linear B, site and deposit level.', deposit_tests: 'Locality within Haghia Triada deposits.',
    size_tests: 'Tablet size by scribe and site.',
    seal_marks: 'Seals and their written marks at Haghia Triada.', seal_tests: 'Seal-mark and seal-hand association tests.', seal_practice: 'Share of each seal\'s nodules that carry writing.', seal_practice_test: 'Test that writing is per-seal.', ht_roundels: 'Haghia Triada roundels with seal, reading, hand.',
    formula: 'Libation-formula word forms by inscription.', morph: 'Prefix and suffix pairs.', kober3: 'Kober-style alternation test.', roles: 'Word-role classifier.', keftiu: 'Keftiu spell test.', genre: 'Recipient recurrence vs Linear B offering tablets.',
    assoc_matrix: 'Association (Cramér\'s V) between every pair of object attributes, with permutation and BH-corrected q values.',
    sign_position: 'How often each sign starts or ends a word, in Linear A and in Linear B at Knossos.',
    word_network: 'Pairs of words found on the same documents beyond chance.',
    quantities: 'Recorded quantities by commodity.', commodity_pairs: 'Goods recorded together on tablets, observed vs expected.', scribe_commodity: 'Scribes and the goods they recorded, with a within-site control.',
    hypotheses: 'Hypotheses, observations, future finds, and the links between them.',
    robustness: 'Robustness checks run on each finding (another transcription, tablet-level counts, site splits, batch-size sensitivity, other controls), with a verdict per check.',
    knowledge: 'Knowledge graph of grammar and vocabulary: entities and subject-predicate-object statements from published work (paraphrased, with sources), this project\'s measurements and findings, and rules that derive new statements; plus the tables behind each rule.',
    affix_inventory: 'Every sign tested as a prefix and as a suffix against reshuffled vocabularies, Linear A and Linear B (Knossos, Pylos).', affix_inventory_sigla: 'The affix test on the SigLA transcription.', affix_kn_subsets: 'The affix test on Knossos tablets drawn to Linear A\'s vocabulary size.', coronal_position: 'Share of n/r/s/t syllables by position, and of signs added to whole words, Linear A against Linear B (exploratory).', final_vowel_suffixes: 'Words that are another word plus one final sign, counted by the vowel of the added sign, against pseudo-vocabularies; Linear A, Knossos, Pylos.', vowel_position_eo: 'Last minus first syllable for e and for o separately: Linear A (two transcriptions), Knossos Linear B, Cypriot Greek.', vowel_position: 'Share of e/o-vowel signs by position in the word, Linear A (two transcriptions) and Linear B, with bootstrap intervals.', greek_adaptation: 'Linear A words found in Linear B with the final vowel changed to -o, -a or -e, against shuffled sign values (Knossos, Pylos).', greek_adaptation_3plus: 'The same for words of 3+ signs.', doc_score_min4: 'Per-artifact sense score (slot fit) for artifacts of 4+ words, with the global power-mean score, Linear A and Linear B, against shuffled kinds.', word_network: 'Links between Linear A words from account structure (heading → entry, entry–entry, total → entry) with documents, and the Linear B check of what the links can say.', readings: 'A structured reading of every artifact with 4+ words: each word by kind or position where known, with the check of KU-RO totals.', goods_fields: 'Negative result: words tied to one goods sign are not goods words more often than other words (Linear B calibration), with the tied Linear A words.', voi: 'What one more unit of evidence is worth (ten identified words, fifty tablets, one unit list), measured on Linear B cut to Linear A size.', list_rules: 'Three ways of combining labelled list neighbours, fitted on one Linear B archive and tested on the other; the current rule wins.', publication_status: 'Where each of the strongest findings stands against the literature: published, partly published or unpublished, with the prior work named.', disc_fit_all: 'Phaistos Disc: how many of its 115 sign pairs occur in Linear A when the values of signs without a shape match are chosen by search, against scrambled Discs.', disc_fit_relabel: 'Same search on 1,000 Discs with their signs relabelled, so the shape-matched values sit on other signs.', disc_text: 'The Phaistos Disc text as sign numbers (Evans numbering), by side and word.', disc_heldout: 'Phaistos Disc, held-out test: values fitted on half the words and scored on the other half, with Disc-sized Linear A texts (positive control), Greek texts (negative control) and relabelled Discs.', disc_readings: 'Generated Phaistos Disc readings from Linear B and Linear A vocabularies, with scrambled-Disc controls and a positive control.', disc_ranked: 'Disc readings ranked with the project findings, pooled with readings of scrambled Discs.', disc_solver: 'Phaistos Disc readings from a word-placement solver, with positive controls (Greek texts of Disc shape) and scrambled Discs.', disc_samples: 'Phaistos Disc readings sampled word by word from the Linear B vocabulary (biased by tablet usage) and glossed in English.', second_evidence: 'Calibration of a second round of list votes, the class name (person or place), and spelling relatives, on Linear B and Linear A anchors.', people_counts: 'Words counted with people: groups (2 or more) and individuals, with the Linear B calibration.', entry_slot: 'How often an entry in a long list is a person, title or place (Linear B), and the Linear A words this is the only evidence for.', person_or_place: 'Negative result: heading position and recurrence separate places from persons in Linear B only weakly, and not at all on Linear A anchors.', lore_names: 'Names from Cretan cult and myth (Linear B theonyms, myth names in Linear B spelling) searched among Linear A words, with two controls and the list of matches.', nonadmin_profile: 'Every Linear A text outside the accounts, with its words classed as offering formula, known name, shared with accounts, or other; and the longest texts without the formula.', dictionary: 'The Linear A dictionary: one entry per word with any evidence (kind or class, probability, one or many, sites, goods, amounts, proposals, Linear B counterpart, related spellings).', dark_artifacts: 'The artifacts with no word read and what each lacks; and a structural look at the six texts without the offering formula.', annotations: 'Every object annotated token by token: what each word or sign is, colour from green (meaning known) to red (unknown), evidence with finding links, published readings and their test verdicts, papers citing the object, and what is not known. Shown on every text page.', literature_readings: 'Published readings of Linear A words (secure / perhaps / Linear B name pair / proposed), paraphrased with their sources; used by the annotations.',
  site_context: 'What archaeology has found at each Linear A findspot besides the inscriptions: setting, periods, buildings, uninscribed finds, production and storage, cult, destruction; summarised with sources.',
  e_endings_lb: 'Linear B control for the e-ending lead: which endings lean to the religious tablets (the dative -ne and allative -de do).',
  e_endings: 'Word-final e-syllables (-ME, -TE, -RE, -SE, -NE): share of types found only on offering objects, against shuffled endings; kinds in the store.',
  proposals_vs_store: 'Every published proposal with a testable kind set beside the evidence store: agreement by source and kind, and the conflicts.',
  gate_blind_lb_kn: 'Gate G2 on the Knossos archive alone (name-heavy): calibration of the evidence store by probability bin.',
  derived_place_lb: 'Linear B: whether a word with a partner X-ja, X-jo, X-de, X-te is a place; only the allative -de marks one.',
  lexicon: 'One record per word for the Words tab: the word in Linear A signs, colour and gloss, kind and probability, class, published readings, texts and sites.',
  cypriot_bed: 'G3 scoping: Greek vs Eteocypriot in the Cypriot syllabary; form matching against a Greek lexicon barely separates them.',
  class_check_lb: 'P1 G1: the class cascade (total, group, individual) run on Linear B and scored against the key.',
  site_goods_test: 'P2 test: does excavated production evidence predict which goods a site\'s tablets record? (no: p 0.83 over all 5,040 permutations of 7 sites).',
  site_life: 'Goods recorded in each site\'s documents beside the production evidence found there.',
  totals_solve: 'The KU-RO totals as a constraint problem: which entries each total covers under 20 candidate rules, agreement against totals permuted among tablets, and what the totals say about fraction values.', sign_variants: 'Words that differ only where an undeciphered sign stands, and the calibration of that method on signs of known value.', sealing_words: 'Words on sealings against the seals they go with (one seal, several words), and what Linear B sealings carry.', voi_signs: 'Undeciphered signs ranked by the word types a sound value would unlock, with positions in the word.', transaction_fields: 'Accounting words by position in Linear A accounts: total, in-list amount, heading term, or not on accounts at all.', gate_cross_archive: 'The Linear B rates used by the evidence store, measured separately at Knossos and at Pylos.', ending_classes: 'Do designations end differently from personal names? Linear B titles against names, and Linear A anchored names against other list persons.', gate_blind_lb: 'Blind test of the evidence store on Linear B: accuracy of the winning kind by stated probability.', voi_anchors: 'Where one new anchor would help most: per site, entry words, words with evidence now, and how many words a single identified name would reach.', unit_lists: 'Words in runs of 3+ entries with 1 each: how often they are persons in Linear B, and the Linear A words in such lists.', artifact_coverage: 'Per-artifact score at the level of kinds: share of each artifact\'s words with a kind at 80%+, the harsh global mean, and the darkest artifacts.', language_hyp: 'One run per language hypothesis (Greek, Hebrew, Hittite, Hurrian, Ugaritic and others): Linear B control and Linear A terms, fitting matches against shuffled fields.', language_test: 'Meaning-constrained matching: Linear B terms against later Greek (form and semantic field must both fit), power at smaller sizes, and Linear A against Greek.', offering_classes: 'Words on offering objects by how widely they occur (core formula words, two objects, one object only).', frequency_prior: 'How often a frequent word is a personal name: Linear B by number of tablets, Linear A anchors, and every Linear A word on 4+ tablets with its headings and quantities.', concept_prior: 'What Linear B accounts talk about: semantic fields of the answer key with their share of running words, overall and in farm-goods documents, and the 25 commonest words of each script.', name_vs_group: 'Can a personal name be told from a title or group by slot features? Linear B check (no) and Linear A check.', solve_kinds: 'Joint solve for word kinds (beliefs passed along lists): Linear B gate per coupling strength and the failed transfer check on Linear A.', quantity_factor: 'Size of the quantity after a word and the kind of word, Linear B rates and Linear A classes.', combine_check: 'Linear B check that the quantity and list factors can be combined.', crosssite: 'Are words found at more than one site less often names? Linear B (Knossos and Pylos) by kind, and the Linear A words found at 2+ sites.', evidence: 'Evidence store for the constraint optimisation: one row per word and factor with its Linear B hit rate, and a per-word ledger (kind, probability, bits).', frames: 'What stands before and after Linear A transaction words, against Linear B words of known meaning (the frames do not carry over).', prosopography: 'Names on several tablets: tablets, sites, headings, and how often names cross sites against random tablets.', derivation_pairs: 'X / X-JA derivation pairs: Linear B check (they mark places) and the Linear A pairs.', proposals: 'Published vocabulary proposals collected systematically (word, paraphrased gloss, source, testable prediction).', proposals_verdicts: 'Each published proposal judged by the test bench against words of similar frequency.', nameendings_lists: 'RE/RU endings among words called persons only by their list neighbours, by site group, with 10,000 relabellings.', splaces_test: 'Pre-registered test of S- and T-final place names on words labelled later by the kind models, with a power check.', list_calibration: 'How far a kind spread along a list can be trusted: Linear B hit rate by the number of labelled neighbours, and every list-spread Linear A word with its rate.', kind_calibration: 'Are kind confidences honest? Leave-one-out ensembles on Linear A labels and Linear B gold kinds, accuracy per confidence bin.', name_profiles_pna: 'Linear A and Knossos persons against names of nine languages from the Neo-Assyrian prosopography (one transcription), with a power check.', name_profiles_pna_ou: 'The same with o and u merged.', name_profiles: 'Sound profiles of personal names: Linear A persons, Linear B persons (Pylos, Knossos) and Hittite-archive names, distances with resampling.', profile_match: 'Sound profiles (vowels, consonant classes, final vowel, length) of Linear A and Linear B vocabularies against 15 word lists, with 1,000 resamples.', profile_match_ou: 'The same with o and u merged (cuneiform does not separate them).', cognate_scan: 'Linear A words read with Linear B values matched to 14 candidate-language word lists (consonant skeleton), against shuffled pseudo-vocabularies.', cognate_scan_strict: 'The same with consonants and vowels both matching.', cognate_scan_lb: 'Positive control: Knossos Linear B words against the same lists.', cognate_scan_lb_strict: 'Positive control, strict match, including a Greek list with the sampled words held out.', cognate_scan_lb_strict_all: 'Power check: held-out Greek against Linear B words from all sites at Linear A\'s vocabulary size.', truth_test: 'Acceptance test on Linear B: true kinds against search-found kinds on held-out documents, and recovery with a share of words fixed as anchors.', score_search: 'Local search on the per-artifact score: blind Greek test and Linear A leave-one-out.', score_search_prior: 'The same search anchored by usage fit and the expected kind mix (blind Greek test).', formula_slot2: 'The variable second word of the libation formula at each sanctuary, against the fixed formula words.', combined_kinds: 'Combined score for word kinds (usage fit plus list fit) with local search over the whole vocabulary; leave-one-out and scrambled-corpus controls; a kind or \'unknown\' for every word.', list_homogeneity: 'Are list entries one kind of word? Same-kind share of entry pairs, Linear A and Linear B, and kinds spread to words used once from their list neighbours.', kind_ensemble: 'Kind of every frequent Linear A word with its uncertainty: share of 2,000 bootstrap fits giving each kind, and the same on a scrambled corpus.', total_words: 'Words followed by the sum of the entries before them, per word, against the rate at all numbered positions.', meaning_search_semi: 'Meaning search step 2: Linear A outside labels combined with Linear B prototypes and local search, leave-one-out.', meaning_search: 'Blind test of meaning assignment by search: kind prototypes learned on one Linear B archive, applied to the other and to Linear A, with local search on kind sequences.', doc_frame: 'Document frame: share of heading, entry, total and in-list words without quantity, Linear A vs Linear B, with the commonest in-list words.', role_cv: 'Cross-validated role lexicon: each word\'s place in the document guessed from half the documents and checked on the other half.', lexicon_cv: 'Cross-validated goods lexicon: words\' goods guessed from half the documents and checked on the other half; Linear A vs Linear B at the same size.', vocab_bench_lb: 'The vocabulary bench run on Linear B with known meanings (positive control).', vocab_bench: 'Vocabulary test bench: published word meanings scored by where the words stand on every document, against frequency-matched words (10,000 draws); each entry with its basis.', loan_goods: 'Blind test of shared goods words: Linear B words tied to one kind of goods and their Linear A look-alikes.', perm10k: 'Ledger of tests re-run at 10,000 permutations: old and new p-values.', roles3_robust: 'Robustness runs for the word-kind model.', alternations_freq: 'Consonant alternations against a null that keeps each consonant\'s frequency.', ration_pertablet: 'Ration ratios counted once per tablet (faces merged), two nulls.', roles3_lb: 'Linear B positive control for the word-kind model (Knossos + Pylos, kinds from standard Mycenaean readings).', roles3: 'Word kinds (person, place, transaction, religious) predicted from Linear A usage, checked against outside labels; leave-one-out accuracy and predictions for all frequent words.', structure_ch_disc_10k: 'The Disc and Hieroglyphic word-structure measures against 10,000 random Linear A and Knossos vocabularies of the same size.', structure_ch_disc: 'Value-free word-structure measures (ending concentration, two-sign words, prefix and suffix pairs) for Cretan Hieroglyphic, the Phaistos Disc, Linear A and Greek at equal sizes.', greek_derivation: 'Exploratory: Linear A words found in Linear B with one extra sign at the end, per added sign, against shuffled values (no overall excess; -ro, -to, -no, -ko stand out at Knossos only).', greek_adaptation_sigla: 'The same on the SigLA transcription.', name_endings: 'Endings of persons in single-unit lists against the rest of the vocabulary, Linear A and Knossos Linear B.', vowel_sequences: 'Vowel signs written after another syllable inside words (a-i, a-u, e-u), Linear A against Linear B.',
    word_roles2: 'Each repeated word scored on site, goods, scribe, position and object type, with its likely role.', anchor_tests: 'Minoan words kept by other cultures (Egyptian, Greek place names, pre-Greek words) tested against Linear A.', anchor_knossos: 'Linear A words in Knossos, Pylos, Thebes and Mycenae Linear B against shuffled values.', geo_tests: 'Distance tests: shared vocabulary and sanctuary continuity.',
    power: 'Regional sign-pattern divergence with controls, and corpus-growth projections by find type.',
    disc_play: 'What the page disc.html needs: the Disc and one Linear A text, the sign pairs of Linear A with an example word each (analysis/disc_play_build.py).',
    disc_davis49: 'Phaistos Disc with Davis\'s values for all 45 signs, against the same values on random signs.',
    disc_power: 'How often hidden Linear A and Greek texts of the Disc\'s size pass the shape-match test, by number of correct matches.',
    disc_power_disc: 'The Disc under the settings used for the hidden texts.',
    disc_davis: 'Replication of Davis (2026) Phaistos Disc test with his 14 homomorphs and three controls.',
    ch_davis: 'Replication of Davis (2026) Cretan Hieroglyphic test with three controls.',
    anchors_map: 'Map layer: proposed links between Linear A words and later places (status accepted, candidate, weak, rejected), and ancient Cretan places from Pleiades.',
    missing_docs: 'Linear A documents cited in the literature or listed in Del Freo 2016–2021 but absent from the corpus, and entries without a full reading.',
    word_glosses: 'Meanings proposed for Linear A words in the papers read, with the citing works.',
    loanword_tests: 'Proposed commodity loanwords tested against the goods recorded with them.',
    formula_slots: 'Variation of each libation-formula word and whether it follows region.',
    local_meaning: 'Cross-site commodity profiles of shared words, Linear A and Linear B, against shuffles.',
    ration_ratios: 'Ratios between goods given to the same entry, with shuffled controls.',
    ration_ratios_lb: 'The same ration-ratio test on Linear B (units converted).', disc_words: 'Phaistos Disc words read with Davis values against Linear A words, with controls.',
    site_economy: 'Goods recorded and quantity scale by site.',
    pvalues: 'Every p-value stated in the findings, with Benjamini–Hochberg correction.',
    ration_tablets: 'Pairs of goods given to several recipients on one tablet: how constant is the proportion?',
    spelling_variants: 'Near-identical word pairs (one sign different): do they share a site? Linear A vs Linear B.',
    kuro_damage: 'Every checkable KU-RO total, whether it balances, and whether the text is damaged.',
    endings_roles_lb: 'Linear B control for endings vs role: 200 samples of 116 Knossos and Pylos words.', endings_roles: 'Final sign of a word vs its role on the tablets.',
    sign_neighbors: 'Each sign\'s closest match by the company it keeps inside words; tests whether Linear B consonant and vowel labels group in Linear A.',
    vowel_merge: 'Vowel grouping of sign contexts under merged-vowel schemes (e.g. a three-vowel system), Linear A vs Linear B.',
    roles_lb: 'The Linear A position rules run on Linear B, with the picked words sorted by hand into names and common words.',
    scribe_vocab_lb: 'Same-hand vs different-hand word sharing: Haghia Triada vs Knossos Linear B hands sampled to match.',
    prefix_lb: 'Prefix pairs (w and X-w) against position-shuffled vocabularies, Linear A vs Knossos and Pylos Linear B.',
    company_regions: 'Correlation of sign-company structure between regions (Linear A) and between Knossos and Pylos (Linear B).',
    company_matrix: 'Sign-company similarity matrices (row z-scores) for the Stats page heatmaps.',
    scribe_fractions: 'Entries with and without fractions per Haghia Triada hand.',
    role_shift: 'Does a word sit in a different slot at another site? Linear A vs Linear B.',
    company_cypriot: 'Sign-company test on the Cypriot syllabary (Greek) and on Linear A and B cut to the same size.',
    sign_value_knn: 'Consonant predicted from sign company (leave-one-out accuracy, and predictions for undeciphered signs).',
    ch_company: 'Cretan Hieroglyphic sign groups read with Davis\'s values: sign-company correlation with Linear A, with controls.',
    disc_company: 'Phaistos Disc read with Davis\'s values: sign-company correlation with Linear A, with controls.',
    site_fractions: 'Entries with and without fractions per site.',
    ligatures_sites: 'How many sites use each commodity ligature, compared with words of similar frequency.',
    position_entropy: 'How varied the first, middle and last signs of words are: Linear A, Linear B (Knossos, Pylos), Cypriot.',
    suffix_lb: 'Word + final-sign pairs against position-shuffled vocabularies, Linear A vs Knossos and Pylos Linear B.',
    vowel_harmony: 'Share of neighbouring signs with the same vowel vs reshuffled words: Linear A, Linear B, Cypriot.',
    structure_compare: 'Seven structural measures, Linear A vs Greek in Linear B and the Cypriot syllabary (assembled from the individual tests).',
    scribe_attrib: 'How well a tablet\'s hand can be guessed from its content and size (leave-one-out).',
    scribe_commodity_faces: 'Hand vs goods with and without merging the faces of one tablet.',
    value_support: 'Per-sign support for the Linear B value in Linear A: sign company, word-initial rate and anchor words.',
    votive_initials: 'Word families beginning with I-, JA-, U- or A- on offering objects vs administrative clay.',
    genre_spread: 'Share of repeated word families at 2+ sites, religious vs administrative, against within-genre random draws.',
    dikte: 'Libation-formula texts by site: where does the DI-KI-TE word occur?',
    kiro: 'Entries following KI-RO on Haghia Triada tablets.',
    nodule_marks: 'Incised marks on Haghia Triada nodules vs the seal that impressed them, counted nodule by nodule in the corpus.',
    alternations: 'Consonant alternations between near-identical words, Linear A vs Linear B.',
    papers: 'Papers linked to sites.', literature: 'About 600 works with access status, kind of publication, topics, cited inscriptions and words, and an auto-generated profile.', lit_objects: 'For each inscription, the works that cite it.', lit_words: 'For each Linear A word, the works that discuss it.', lit_stats: 'Counts behind the Literature page.', audit: 'Corpus audit: unbalanced totals, labels, rare signs.', reading_diffs: 'Where SigLA and the GORILA-based reading differ.', coastline: 'Natural Earth coastline, clipped.',
  };
  async function renderData() {
    $('#files').replaceChildren(el('thead', {}, el('tr', {}, el('th', { text: 'File' }), el('th', { text: 'What it holds' }))),
      el('tbody', {}, ...Object.entries(FILES).map(([f, d]) => el('tr', {}, el('td', {}, el('a', { class: 'mono', href: DATA + f + '.json', text: f + '.json' })), el('td', { text: d })))));
    const AU = await load('audit');
    $('#audit').replaceChildren(el('thead', {}, el('tr', {}, el('th', { text: 'Problem' }), el('th', { text: 'Object' }), el('th', { text: 'Detail' }))),
      el('tbody', {}, ...AU.map((r) => el('tr', {}, el('td', { text: r.kind }), el('td', {}, el('button', { class: 'wordlink', type: 'button', text: r.id, onclick: () => openObject(r.id) })), el('td', { class: 'mono', text: r.detail })))));
  }

  /* ---------- news: written once a month by analysis/monthly/update.py ---------- */
  const longDate = (d) => new Date(d + 'T12:00:00Z').toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
  const sourceLine = (s) => el('span', {}, [s.authors, s.year].filter(Boolean).join(' ') + ', ', el('a', { href: safeUrl(s.url), text: s.title }), s.where ? ', ' + s.where : '');
  const oddsText = (v) => (v ? `${v.label} ${Math.round(v.p * 100)}%` : 'not known');
  const CLUE = { anchor: 'known place, term or name', 'name match': 'close to a name in Linear B', list: 'stands in lists', arithmetic: 'its sums match', derivation: 'built on another word', findspot: 'where it was found', 'unit list': 'list entries of one each', logogram: 'goods or vessel sign', 'vessel name': 'written beside a vessel sign', bench: 'a published meaning', 'people count': 'counted with people', 'entry slot': 'entry in a long list' };
  const reasonText = (w) => { const [k, v] = w.split(': '); return v ? (k === 'clue lost' ? 'clue lost: ' : 'new clue: ') + v.split(', ').map((c) => CLUE[c] || c).join('; ') : w; };
  async function renderNews() {
    const [N, F, W] = await Promise.all(['news', 'new_finds', 'watch'].map(load));
    $('#news-checked').textContent = 'Last search: ' + longDate(W.checked) + '.';
    $('#news-items').replaceChildren(...(N.length ? N.map((n) => el('article', { class: 'card', style: 'margin-bottom:14px' },
      el('div', { class: 'kicker', text: longDate(n.date) }), el('h3', { text: n.title }),
      n.kind === 'identification' ? el('p', { text: `A publication argues that ${n.word} is a ${n.class === 'person' || n.class === 'place' ? n.class : n.class + ' term'}. The atlas has not adopted this. The table shows what else would change if it is right.` }) : null,
      n.words.length ? el('div', { class: 'tablewrap' }, el('table', { class: 't' }, el('thead', {}, el('tr', {}, ...['Word', 'Before', 'After', 'Reason'].map((t) => el('th', { text: t })))),
        el('tbody', {}, ...n.words.map((m) => el('tr', {}, el('td', {}, m.before ? el('a', { class: 'mono', href: '#/word/' + encodeURIComponent(m.word), text: m.word }) : el('span', { class: 'mono', text: m.word })), el('td', { text: oddsText(m.before) }), el('td', { text: oddsText(m.after) }), el('td', { text: reasonText(m.why) })))))) : null,
      n.results.length ? el('ul', {}, ...n.results.map((r) => el('li', { text: `${r.name}: ${r.before} → ${r.after}` }))) : null,
      n.sums.length ? el('p', { text: 'Sums that match, of those that can be checked: ' + n.sums.map((t) => `${t.word} ${t.before.join(' of ')} → ${t.after.join(' of ')}`).join('; ') + '.' }) : null,
      el('p', { class: 'small muted' }, 'Source: ', ...n.sources.flatMap((s, i) => [i ? '; ' : '', sourceLine(s)])))) : [el('p', { class: 'muted', text: 'No new text or identification has changed a result since the monthly search began.' })]));
    $('#news-finds').hidden = !F.length;
    $('#news-findlist').replaceChildren(...F.slice().reverse().map((f) => el('tr', {}, el('td', { text: f.id }), el('td', { text: [f.site, f.support].join(', ') }), el('td', { class: 'mono', text: f.text }), el('td', { class: 'small' }, sourceLine(f.source)))));
    const P = W.seen.filter((s) => s.reviewed); $('#news-papers').hidden = !P.length;
    $('#news-paperlist').replaceChildren(...P.slice().reverse().slice(0, 60).map((s) => el('li', {}, sourceLine(s))));
  }
  async function homeNews() {
    const N = await load('news'); if (!N.length) return;
    $('#homenews').append(el('b', { text: N[0].title }), el('span', { text: longDate(N[0].date) + '. Read the news.' })); $('#homenews').hidden = false;
  }
  function renderJoin() {
    const b = $('#join-copy');
    b.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText($('#join-prompt').textContent.trim()); b.textContent = 'Copied'; } catch { b.textContent = 'Please select and copy the text'; }
    });
  }
  async function renderKey() {
    const F = await load('findings'); const T = new Map(F.map((f) => [f.id, f.title]));
    $$('.keylinks').forEach((sp) => sp.replaceChildren(...sp.dataset.f.split(' ').filter((id) => T.has(id)).flatMap((id, i) => [i ? ' · ' : '', el('a', { href: '#/evidence/findings', class: 'small', title: T.get(id), onclick: () => setTimeout(() => { const e = $('#f-' + id); if (e) e.scrollIntoView({ behavior: 'smooth' }); }, 120), text: T.get(id).length > 64 ? T.get(id).slice(0, 62).replace(/\s\S*$/, '') + '…' : T.get(id) })])));
  }
  /* ---------- annotated reading (text pages) ---------- */
  const COLNAME = { green: 'meaning known', lightgreen: 'kind known', yellow: 'a name, or a sealing mark', orange: 'probable only', red: 'unknown', grey: 'damaged' };
  function legendLine() {
    return el('p', { class: 'small muted legendline' }, ...Object.entries(COLNAME).map(([k, v]) => el('span', {}, el('i', { class: 'sw ' + k }), v)));
  }
  // Combined clue probabilities are overconfident (Z331: labels stated at 80% or better are right in 0.77 of the cases on
  // Linear B), so above the line the site shows only that the word is stated to clear it, not a share that is right.
  function sureText(p) { return p >= 0.8 ? '80% or more' : Math.round(p * 100) + '%'; }
  function tokenTip(t) {
    const L = [];
    if (t.p) L.push(`Kind stated at ${sureText(t.p)}`);
    if (t.n && t.g) L.push(t.n);
    if (t.cls) L.push('Class: ' + t.cls);
    if (t.spread) L.push('Where: ' + t.spread);
    if (t.pub) L.push('Published: ' + t.pub.map((l) => `${l.reading} (${l.source}; ${l.strength})`).join('; '));
    if (t.conflict) L.push('Disagreement: ' + t.conflict);
    if (t.ev) L.push('Evidence: ' + t.ev.map((e) => e.f).join('; '));
    return L;
  }
  function annotatedLine(AN) {
    const box = el('div', { class: 'anno' });
    const tip = el('div', { class: 'annotip', hidden: true });
    AN.tokens.forEach((t) => {
      if (t.c === 'num') { box.append(el('span', { class: 'tk num' }, el('span', { class: 'gl' }, ' '), el('span', { class: 'tr', text: t.t }), el('span', { class: 'gs', text: t.t }))); return; }
      const isWord = t.t.includes('-');
      const short = (t.g || '').replace(/^“|”$/g, '').replace(/^a (person|name) \(.*?\)/, '$1').replace(/^undeciphered sign$/, '?').replace(/^unknown word$/, '?').replace(/; a group of people/, ' (group)');
      const node = el(isWord ? 'a' : 'span', { class: 'tk ' + t.c, href: isWord ? wordHref(t.t) : null },
        el('span', { class: 'gl', text: t.gl || ' ' }), el('span', { class: 'tr', text: t.t }), el('span', { class: 'gs', text: short }));
      node.addEventListener('pointerenter', () => { tip.replaceChildren(el('b', { text: `${t.t}: ${t.g || ''}` }), ...tokenTip(t).map((l) => el('div', { text: l }))); tip.hidden = false; });
      node.addEventListener('pointerleave', () => { tip.hidden = true; });
      box.append(node);
    });
    return el('div', { class: 'annowrap' }, box, tip);
  }

  /* ---------- PLACE pages ---------- */
  async function renderPlace(site) {
    await objects();
    const P = $('#place-page');
    const [S, C, LIFE, PAP, LEX] = await Promise.all([load('sites'), load('site_context').catch(() => ({})), load('site_life').catch(() => ({})), load('papers').catch(() => []), load('lexicon')]);
    const s = S.find((x) => x.site === site) || { site };
    const c = C[site] || {}, life = LIFE[site];
    const objs = OBJ.filter((o) => o.site === site).sort((a, b) => GROUPS.indexOf(a.group) - GROUPS.indexOf(b.group) || natural(a.id, b.id));
    const li = (k, v) => (v && (Array.isArray(v) ? v.length : true)) ? el('div', { class: 'fact' }, el('dt', { text: k }), el('dd', { text: Array.isArray(v) ? v.join('; ') : v })) : '';
    const words = LEX.filter((w) => w.docs.some((d) => objs.some((o) => o.id === d))).sort((a, b) => b.n_docs - a.n_docs).slice(0, 40);
    P.replaceChildren(
      el('div', { class: 'kicker' }, el('a', { href: '#/', text: 'Places' }), ' · ', s.site_type && s.site_type !== 'unknown' ? s.site_type : 'findspot'),
      el('h2', { text: site }),
      c.setting ? el('p', { class: 'lede', text: c.setting }) : (s.profile ? el('p', { class: 'lede', text: s.profile }) : ''),
      el('div', { class: 'grid2' },
        el('div', { class: 'card' }, el('h3', { text: 'The place' }), el('dl', { class: 'facts' }, li('Periods', c.periods), li('Buildings', c.buildings), li('Finds without writing', c.finds), li('Production and storage', c.production), li('Cult', c.cult), li('Destruction', c.destruction), li('Writing found here', c.scripts)),
          (c.sources || []).length ? el('p', { class: 'small muted' }, 'Sources: ', ...(c.sources || []).filter(safeUrl).flatMap((u, i) => [i ? ', ' : '', el('a', { href: u, target: '_blank', rel: 'noopener', text: new URL(u).hostname })])) : el('p', { class: 'small muted', text: 'No archaeological summary yet for this findspot.' })),
        el('div', { class: 'card' }, el('h3', { text: 'What its texts record' }),
          life && life.documents_with_goods ? el('p', {}, `${life.documents_with_goods} documents name goods: `, Object.entries(life.goods).map(([k, v]) => `${k} ${v}`).join(', '), '.') : el('p', { class: 'muted', text: 'No goods signs recorded here.' }),
          el('p', {}, `${objs.length} inscribed objects: `, d3.rollups(objs, (v) => v.length, (o) => o.object).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}`).join(', '), '.'),
          words.length ? el('div', {}, el('p', { class: 'small muted', text: 'Its commonest words' }), el('div', { class: 'rel' }, ...words.map((w) => el('a', { class: 'chiplink tkc ' + w.colour, href: wordHref(w.word), title: w.gloss }, el('span', { class: 'lina', text: w.glyphs }), ' ', w.word)))) : '',
          PAP.filter((p) => p.site === site).length ? el('div', {}, el('p', { class: 'small muted', text: 'Papers on this site' }), el('ul', {}, ...PAP.filter((p) => p.site === site).map((p) => el('li', {}, safeUrl(p.url) ? el('a', { href: p.url, target: '_blank', rel: 'noopener', text: p.paper }) : p.paper, p.topic ? ` (${p.topic})` : '')))) : '')),
      el('p', { id: 'place-clues', class: 'small' }),
      el('h3', { style: 'margin-top:22px', text: 'Inscribed objects found here' }),
      el('div', { class: 'tiles' }, ...objs.map(tileFor)));
    placeClues(site);
  }
  async function placeClues(site) {
    const box = $('#place-clues'); if (!box) return;
    const D = await load('clues').catch(() => null); if (!D) return;
    const n = D.clues.filter((c) => c.site === site).length;
    if (n) box.replaceChildren(el('a', { href: '#/evidence/clues/' + encodeURIComponent(site), text: `${n} archaeological clue${n === 1 ? '' : 's'} recorded for ${site}` }), ' (finds, installations and images, with sources).');
  }
  function tileFor(o) {
    const src = o.drawing || o.photo;
    const im = el('div', { class: 'im' }, src ? el('img', { src, alt: o.id, loading: 'lazy', decoding: 'async', onerror: (e) => { e.target.replaceWith(el('span', { class: 'noimg', text: '𐘀' })); } }) : el('span', { class: 'noimg', text: (o.glyphs || '𐘀').slice(0, 6) }));
    return el('a', { class: 'tile', href: '#/text/' + encodeURIComponent(o.id), title: `${o.id} · ${o.object} · ${o.site}` }, im, el('span', { class: 'id', text: o.id }), el('span', { class: 's', text: `${o.object} · ${o.site}` }));
  }
  async function renderPlaceList() {
    const box = $('#placelist'); if (!box) return;
    const [S, C] = await Promise.all([load('sites'), load('site_context').catch(() => ({}))]);
    await objects();
    const n = d3.rollup(OBJ, (v) => v.length, (o) => o.site);
    const L = [...n.keys()].filter((k) => k && k !== 'Unknown').sort((a, b) => n.get(b) - n.get(a));
    box.replaceChildren(...L.map((k) => el('a', { class: 'placecard', href: '#/place/' + encodeURIComponent(k) }, el('b', { text: k }), el('span', { class: 'muted small', text: ` ${n.get(k)} object${n.get(k) === 1 ? '' : 's'}` }), el('span', { class: 'small', text: (C[k] && C[k].setting) || '' }))));
  }

  /* ---------- WORD pages ---------- */
  async function renderWordPage(w) {
    await objects();
    const P = $('#word-page');
    const [LEX, CTX, PAR, AB, ANN] = await Promise.all([load('lexicon'), load('word_context'), load('linear_b_parallels'), load('ab_matches'), load('annotations')]);
    const x = LEX.find((r) => r.word === w);
    const docs = x ? x.docs : OBJ.filter((o) => (o.words || '').split(' ').includes(w)).map((o) => o.id);
    const snippet = (id) => {
      const A = ANN[id]; if (!A) return '';
      const i = A.tokens.findIndex((t) => t.t === w); if (i < 0) return '';
      return el('span', { class: 'snip mono' }, ...A.tokens.slice(Math.max(0, i - 3), i + 4).map((t, j) => el('span', { class: t.t === w ? 'hit' : null, text: t.t + ' ' })));
    };
    const sites = d3.rollups(docs.map((d) => OBJMAP.get(d)).filter(Boolean), (v) => v.length, (o) => o.site).sort((a, b) => b[1] - a[1]);
    P.replaceChildren(
      el('div', { class: 'kicker' }, el('a', { href: '#/words', text: 'Words' })),
      el('div', { class: 'wordhead' }, el('span', { class: 'lina big', text: x ? x.glyphs : '' }), el('h2', { class: 'mono', text: w })),
      x ? el('p', { class: 'lede' }, el('span', { class: 'tkc ' + x.colour, text: x.gloss }), x.p != null ? ` · kind stated at ${sureText(x.p)}` : '', x.cls ? ` · class: ${x.cls}` : '') : '',
      x && x.published.length ? el('div', { class: 'card' }, el('h3', { text: 'Published readings' }), el('ul', {}, ...x.published.map((r) => el('li', {}, el('b', { text: r.reading }), ` (${r.source}; ${r.strength})`)))) : '',
      el('div', { class: 'grid2' },
        el('div', { class: 'card' }, el('h3', { text: `In ${docs.length} text${docs.length === 1 ? '' : 's'}` }), el('ul', { class: 'occ' }, ...docs.map((d) => el('li', {}, el('a', { href: '#/text/' + encodeURIComponent(d), text: d }), ' ', snippet(d))))),
        el('div', { class: 'card' }, el('h3', { text: 'Where' }), el('ul', {}, ...sites.map(([sname, k]) => el('li', {}, placeLink(sname), ` (${k})`))),
          x && x.evidence.length ? el('div', {}, el('h3', { text: 'Evidence for its kind' }), el('p', { class: 'small', text: x.evidence.join('; ') + (x.bits != null ? ` · ${x.bits} bits` : '') })) : '',
          ...CTX.filter((c) => c.word === w).map((c) => el('p', { class: 'small' }, `Goes with ${c.context}: ${c.k} of ${c.n} (usual ${c.base_pct}%).`)),
          ...AB.filter((a) => a.word === w).map((a) => el('p', { class: 'small' }, el('b', { text: 'Also in Linear B: ' }), `${a.linear_b_series} — ${a.linear_b_use}`)),
          ...PAR.filter((a) => a.word === w).slice(0, 8).map((a) => el('p', { class: 'small' }, el('b', { text: a.kind + ' in Linear B: ' }), el('span', { class: 'mono', text: a.linear_b }))),
          await wordRole(w), await wordGloss(w), await wordLit(w))),
      el('div', { class: 'card', style: 'margin-top:16px' }, el('h3', { text: 'Its neighbours in the accounts' }),
        el('p', { class: 'small muted', text: 'Words linked to it by the structure of the documents: a heading and the entries under it, entries of the same list, a total and what it sums. Colour as in the lexicon; tap a word to go to it.' }),
        await wordNet(w, LEX)));
  }
  async function wordNet(w, LEX) {
    const NET = await load('word_network');
    const E = NET.edges.filter((e) => e.a === w || e.b === w);
    if (!E.length) return el('p', { class: 'muted', text: 'Not linked to other words by list structure.' });
    const COL = { green: '#5bbf6a', lightgreen: '#b5e08a', yellow: '#f4e06a', orange: '#f5b066', red: '#ee7f76' };
    const LX = new Map(LEX.map((r) => [r.word, r]));
    const agg = new Map();
    E.forEach((e) => { const o = e.a === w ? e.b : e.a; const rel = e.rel === 'sibling' ? 'same list' : e.a === w ? (e.rel === 'heads' ? 'heads it' : 'totals it') : (e.rel === 'heads' ? 'its heading' : 'its total');
      const k = o + '|' + rel; agg.set(k, { o, rel, n: (agg.get(k)?.n || 0) + e.documents.length }); });
    const L = [...agg.values()].sort((a, b) => b.n - a.n).slice(0, 40);
    const N = [{ id: w, me: true }, ...[...new Set(L.map((l) => l.o))].map((id) => ({ id }))];
    const W = 900, H = 420, box = el('div', { class: 'chart' });
    const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${W} ${H}`).attr('role', 'img').attr('aria-label', 'Neighbouring words');
    const links = L.map((l) => ({ source: w, target: l.o, rel: l.rel, n: l.n }));
    const RC = { 'same list': '#b9a47c', 'heads it': '#2a5b8a', 'its heading': '#2a5b8a', 'totals it': '#a33a2b', 'its total': '#a33a2b' };
    const sim = d3.forceSimulation(N).force('link', d3.forceLink(links).id((d) => d.id).distance(150)).force('charge', d3.forceManyBody().strength(-260)).force('center', d3.forceCenter(W / 2, H / 2)).force('collide', d3.forceCollide(38)).stop();
    for (let i = 0; i < 300; i++) sim.tick();
    N.forEach((d) => { d.x = Math.max(50, Math.min(W - 50, d.x)); d.y = Math.max(20, Math.min(H - 20, d.y)); });
    svg.append('g').selectAll('line').data(links).join('line').attr('x1', (l) => l.source.x).attr('y1', (l) => l.source.y).attr('x2', (l) => l.target.x).attr('y2', (l) => l.target.y)
      .attr('stroke', (l) => RC[l.rel]).attr('stroke-width', (l) => 1 + Math.sqrt(l.n)).attr('stroke-opacity', 0.7).append('title').text((l) => `${l.target.id}: ${l.rel} (${l.n} document${l.n === 1 ? '' : 's'})`);
    const g = svg.append('g').selectAll('g').data(N).join('g').attr('transform', (d) => `translate(${d.x},${d.y})`).style('cursor', (d) => (d.me ? null : 'pointer'))
      .on('click', (ev, d) => { if (!d.me) location.hash = '#/word/' + encodeURIComponent(d.id); });
    g.append('rect').attr('x', -44).attr('y', -13).attr('width', 88).attr('height', 26).attr('rx', 6).attr('fill', (d) => COL[(LX.get(d.id) || {}).colour] || '#ddd').attr('stroke', (d) => (d.me ? '#2a231c' : 'none')).attr('stroke-width', 2);
    g.append('text').attr('text-anchor', 'middle').attr('dy', 4).attr('font-family', 'IBM Plex Mono, monospace').attr('font-size', 10.5).attr('font-weight', 600).text((d) => (d.id.length > 13 ? d.id.slice(0, 12) + '…' : d.id));
    g.append('title').text((d) => `${d.id}: ${(LX.get(d.id) || {}).gloss || ''}`);
    return el('div', {}, box, el('p', { class: 'small muted legendline' }, el('span', {}, el('i', { class: 'sw', style: 'background:#2a5b8a' }), 'heading – entry'), el('span', {}, el('i', { class: 'sw', style: 'background:#a33a2b' }), 'total – entry'), el('span', {}, el('i', { class: 'sw', style: 'background:#b9a47c' }), 'same list')));
  }

  route();
})();
