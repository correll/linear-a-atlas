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
  const STATUS = { holds: 'Holds', against: 'Against', open: 'Open', correction: 'Correction' };
  const natural = (a, b) => a.localeCompare(b, 'en', { numeric: true });

  let OBJ = [], OBJMAP = new Map();
  const objects = async () => { if (!OBJ.length) { OBJ = await load('objects'); OBJMAP = new Map(OBJ.map((o) => [o.id, o])); } return OBJ; };

  /* ---------- router ---------- */
  const pages = ['home', 'atlas', 'meaning', 'words', 'seals', 'findings', 'data'];
  const rendered = {};
  function route() {
    const h = location.hash.replace(/^#\/?/, '');
    const [p, id] = h.split('/');
    const page = pages.includes(p) ? p : 'home';
    pages.forEach((x) => $('#page-' + x).classList.toggle('on', x === page));
    $$('[data-nav]').forEach((a) => a.classList.toggle('on', a.dataset.nav === page));
    if (!rendered[page]) { rendered[page] = true; ({ home: renderMap, atlas: renderAtlas, meaning: renderMeaning, words: renderWords, seals: renderSeals, findings: renderFindings, data: renderData })[page](); }
    if (page === 'atlas' && id) openObject(decodeURIComponent(id));
    else if (page === 'words' && id) showWord(decodeURIComponent(id));
    else { closePanel(true); window.scrollTo({ top: 0 }); }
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
  async function openObject(id) {
    await objects();
    const o = OBJMAP.get(id);
    if (!o) return;
    hideHover();
    const P = $('#panel');
    const head = el('div', { class: 'phead' },
      el('div', {}, el('h2', { text: o.id }), el('div', { class: 'sub', text: [o.object, o.site, o.period].filter(Boolean).join(' · ') })),
      el('button', { class: 'x', type: 'button', 'aria-label': 'Close', text: '×', onclick: () => closePanel() }));
    const body = el('div', { class: 'pbody' });
    const imgs = el('div', { class: 'imgs' });
    [['drawing', 'Drawing'], ['photo', 'Photo']].forEach(([k, lab]) => {
      if (!o[k]) return;
      imgs.append(el('figure', {}, el('a', { href: o[k], target: '_blank', rel: 'noopener' }, el('img', { src: o[k], alt: `${lab} of ${o.id}`, loading: 'lazy' })), el('figcaption', { text: `${lab}${o.image_credit ? ' · ' + o.image_credit : ''}` })));
    });
    if (imgs.childElementCount) body.append(imgs);
    if (o.glyphs) body.append(el('div', { class: 'glyphs', 'aria-label': 'Text in Linear A signs', text: o.glyphs }));
    const dl = el('dl', { class: 'kv' });
    const row = (k, v, cls) => { if (v == null || v === '' || (Array.isArray(v) && !v.length)) return; dl.append(el('dt', { text: k }), el('dd', { class: cls || null }, v)); };
    row('Reading', o.reading, 'mono');
    if (o.sigla_reading) row('SigLA reads', o.reading_differs ? [el('span', { class: 'mono', text: o.sigla_reading }), el('span', { class: 'flag', text: '  differs' })] : el('span', { class: 'mono', text: o.sigla_reading }));
    const wl = (o.words || '').split(' ').filter((w) => w.includes('-'));
    if (wl.length) row('Words', wl.map((w, i) => [i ? ', ' : '', el('button', { class: 'wordlink', type: 'button', text: w, onclick: () => { location.hash = '#/words/' + encodeURIComponent(w); } })]).flat());
    row('Findspot', [o.site, o.findspot].filter(Boolean).join(' · '));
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
    if (o.mark) row('Mark group', o.mark);
    if (o.cluster != null) row('Meaning-map cluster', String(o.cluster + 1));
    body.append(dl);
    const links = el('p', {});
    [['GORILA page', o.edition_link], ['Publication (PDF)', o.publication], ['lineara.xyz record & commentary', 'https://lineara.xyz/items/' + encodeURIComponent(o.id) + '.html']].forEach(([t, u]) => {
      if (safeUrl(u)) links.append(el('a', { class: 'btn ghost', href: u, target: '_blank', rel: 'noopener', text: t }), ' ');
    });
    body.append(links);
    const rel = el('div', {}, el('p', { class: 'loading', text: 'Loading connected objects…' }));
    body.append(rel);
    P.replaceChildren(head, body);
    P.classList.add('on'); P.setAttribute('aria-hidden', 'false'); $('#panel-bg').classList.add('on');
    P.scrollTop = 0;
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
      list.slice(0, 48).forEach((r) => box.append(el('button', { type: 'button', text: r.id + (kind === 'shared rare word' ? ' · ' + r.via : ''), onclick: () => openObject(r.id) })));
      if (list.length > 48) box.append(el('span', { class: 'small muted', text: `+${list.length - 48} more` }));
      rel.append(box);
    });
  }
  function closePanel(silent) {
    const P = $('#panel');
    if (!P.classList.contains('on')) return;
    P.classList.remove('on'); P.setAttribute('aria-hidden', 'true'); $('#panel-bg').classList.remove('on');
    if (!silent && /^#\/atlas\//.test(location.hash)) history.replaceState(null, '', '#/atlas');
  }
  $('#panel-bg').addEventListener('click', () => closePanel());
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') closePanel(); });

  /* ---------- MAP (home) ---------- */
  const M = { q: '', layers: { words: true, seals: true }, hidden: new Set(), k: 1, mode: 'group' };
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
    const gWords = root.append('g'), gSeals = root.append('g'), gLead = root.append('g'), gSites = root.append('g'), gObj = root.append('g'), gLab = root.append('g').style('pointer-events', 'none');
    gWords.selectAll('line').data(L.filter((e) => by.has(e.a) && by.has(e.b))).join('line')
      .attr('x1', (e) => by.get(e.a).x).attr('y1', (e) => by.get(e.a).y).attr('x2', (e) => by.get(e.b).x).attr('y2', (e) => by.get(e.b).y)
      .attr('stroke', '#7d7060').attr('stroke-opacity', 0.3).attr('stroke-width', (e) => 0.6 + Math.sqrt(e.shared) * 0.8).attr('vector-effect', 'non-scaling-stroke')
      .on('pointermove', (ev, e) => tip.show(ev, `${e.a} – ${e.b}`, [`${e.shared} shared word${e.shared > 1 ? 's' : ''}`, String(e.words).split(' ').slice(0, 6).join(', ')])).on('pointerleave', () => tip.hide());
    gSeals.selectAll('line').data(SL).join('line')
      .attr('x1', (e) => proj([e.a_lon, e.a_lat])[0]).attr('y1', (e) => proj([e.a_lon, e.a_lat])[1]).attr('x2', (e) => proj([e.b_lon, e.b_lat])[0]).attr('y2', (e) => proj([e.b_lon, e.b_lat])[1])
      .attr('stroke', '#a33a2b').attr('stroke-width', 2).attr('stroke-dasharray', '5 3').attr('vector-effect', 'non-scaling-stroke')
      .on('pointermove', (ev, e) => tip.show(ev, `${e.a} – ${e.b}`, [`Same seal: ${e.seal}`, e.motif, `${e.km} km apart`])).on('pointerleave', () => tip.hide());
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
    const labels = gLab.selectAll('text').data(sites).join('text').text((s) => s.site).attr('text-anchor', 'middle')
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
    $('#stats').replaceChildren(...[[fmt(OBJ.length), 'inscribed objects'], [sites.length, 'findspots on the map'], [fmt(imgs), 'with drawing or photo'], [fmt(sealed), 'with an identified seal'], [F.length, 'tested findings']].map(([v, l]) => el('div', { class: 'stat' }, el('b', { text: v }), el('span', { text: l }))));
  }
  async function siteInfo(s) {
    const P = await load('papers');
    const box = $('#siteinfo');
    const papers = P.filter((p) => p.site === s.site);
    box.replaceChildren(
      el('h3', { text: s.site }),
      el('p', {}, el('b', { text: (s.site_type || '').replace(/^./, (c) => c.toUpperCase()) }), s.profile ? ' — ' + s.profile : '', ' ', safeUrl(s.profile_source) ? el('a', { href: s.profile_source, target: '_blank', rel: 'noopener', text: 'source' }) : ''),
      el('p', {}, `${s.n} inscribed objects: `, d3.rollups(s.objs, (v) => v.length, (o) => o.object).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}`).join(', '), '. ',
        el('a', { href: '#/atlas', onclick: () => { atlasPreset = { site: s.site }; }, text: 'List them' })),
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
    [['#f-seal', 'seal'], ['#f-lb', 'lb'], ['#f-diff', 'diff'], ['#f-photo', 'photo']].forEach(([s, k]) => $(s).addEventListener('change', (e) => { A[k] = e.target.checked; A.limit = 120; drawTiles(); }));
    $('#f-clear').addEventListener('click', () => { setAtlas({}); });
    $('#a-more').addEventListener('click', () => { A.limit += 240; drawTiles(); });
    window.addEventListener('hashchange', () => { if (atlasPreset && location.hash.startsWith('#/atlas')) { setAtlas(atlasPreset); atlasPreset = null; } });
    if (atlasPreset) { setAtlas(atlasPreset); atlasPreset = null; } else drawTiles();
  }
  function setAtlas(p) {
    Object.assign(A, { q: '', site: '', group: '', period: '', cluster: '', seal: false, lb: false, diff: false, photo: false, limit: 120 }, p);
    $('#f-q').value = A.q; $('#f-site').value = A.site; $('#f-group').value = A.group; $('#f-period').value = A.period; $('#f-cluster').value = A.cluster;
    $('#f-seal').checked = A.seal; $('#f-lb').checked = A.lb; $('#f-diff').checked = A.diff; $('#f-photo').checked = A.photo;
    drawTiles();
  }
  function match(o) {
    if (A.site && o.site !== A.site) return false;
    if (A.group && o.group !== A.group) return false;
    if (A.period && o.period !== A.period) return false;
    if (A.cluster !== '' && String(o.cluster) !== A.cluster) return false;
    if (A.seal && !o.seal) return false;
    if (A.lb && !o.in_linear_b) return false;
    if (A.diff && !o.reading_differs) return false;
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
      return el('button', { class: 'tile', type: 'button', title: `${o.id} · ${o.object} · ${o.site}`, onclick: () => { location.hash = '#/atlas/' + encodeURIComponent(o.id); } },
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
  let WORDS = null, WSTATE = { tab: 'index', q: '' };
  async function renderWords() {
    WORDS = await load('words');
    const tabs = [['index', 'Index'], ['contexts', 'Contexts'], ['linearb', 'In Linear B'], ['morph', 'Prefixes & suffixes'], ['formula', 'Libation formula']];
    const drawTabs = () => $('#wtabs').replaceChildren(...tabs.map(([k, t]) => el('button', { class: 'chip', type: 'button', 'aria-pressed': String(WSTATE.tab === k), text: t, onclick: () => { WSTATE.tab = k; drawTabs(); drawTab(); } })));
    $('#w-q').addEventListener('input', debounce((e) => { WSTATE.q = e.target.value.trim().toUpperCase(); drawTab(); }, 200));
    drawTabs(); drawTab();
  }
  const wbtn = (w) => el('button', { class: 'wordlink', type: 'button', text: w, onclick: () => { location.hash = '#/words/' + encodeURIComponent(w); } });
  const qmatch = (w) => !WSTATE.q || w.toUpperCase().includes(WSTATE.q);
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
      box.replaceChildren(el('p', { class: 'muted small', text: 'Every occurrence of a libation-formula word, with how far its spelling is from the standard form. East Crete (Palaikastro) departs from the standard far more often (Fisher p = 0.0024).' }), el('div', { class: 'tablewrap' }, T));
    }
  }
  async function showWord(w) {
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
    table('#sealsites', [['Seal', 'seal'], ['Motif', 'motif'], ['CMS', 'cms'], ['Sites (nodules)', 'sites'], ['Inscribed documents', (r) => el('span', { class: 'mono', text: r.inscribed })], ['Signs', 'signs'], ['Source', (r) => (safeUrl(r.source_url) ? el('a', { href: r.source_url, target: '_blank', rel: 'noopener', text: (r.source || 'source').split(',')[0] }) : r.source)]], SS);
  }

  /* ---------- FINDINGS ---------- */
  async function renderFindings() {
    const F = await load('findings');
    const areas = ['All', ...new Set(F.map((f) => f.area))];
    let cur = 'All';
    const draw = () => {
      $('#find-filters').replaceChildren(...areas.map((a) => el('button', { class: 'chip', type: 'button', 'aria-pressed': String(a === cur), text: a, onclick: () => { cur = a; draw(); } })));
      $('#findings').replaceChildren(...F.filter((f) => cur === 'All' || f.area === cur).map(findingCard));
    };
    draw();
    const R = await load('linb_control');
    $('#linbtable').replaceChildren(el('thead', {}, el('tr', {}, ...['Script', 'Level', 'Scope', 'Tablets', 'Repeated words', 'In one place %', 'If random %'].map((h, i) => el('th', { class: i > 2 ? 'n' : null, text: h })))),
      el('tbody', {}, ...R.map((r) => el('tr', {}, el('td', { text: r.script }), el('td', { text: r.level }), el('td', { text: r.scope }), el('td', { class: 'n', text: fmt(r.docs) }), el('td', { class: 'n', text: fmt(r.repeated) }), el('td', { class: 'n', text: r.observed_pct }), el('td', { class: 'n', text: r.random_pct })))));
    const LO = await load('locality');
    $('#localitytable').replaceChildren(el('thead', {}, el('tr', {}, ...['Objects', 'With words', 'Repeated words', 'At one site %', 'If random %'].map((h, i) => el('th', { class: i ? 'n' : null, text: h })))),
      el('tbody', {}, ...LO.map((r) => el('tr', {}, el('td', { text: r.group }), el('td', { class: 'n', text: r.docs_with_words }), el('td', { class: 'n', text: r.repeated_words }), el('td', { class: 'n', text: Math.round(r.observed_single_site * 100) }), el('td', { class: 'n', text: Math.round(r.expected_if_random * 100) })))));
  }
  function findingCard(f) {
    return el('article', { class: 'finding ' + f.status, id: 'f-' + f.id },
      el('div', { class: 'head' }, el('span', { class: 'pill ' + f.status, text: STATUS[f.status] }), el('span', { class: 'area', text: f.area })),
      el('h3', { text: f.title }), el('p', { text: f.claim }),
      f.numbers && f.numbers.length ? el('div', { class: 'nums' }, ...f.numbers.map((n) => el('div', { class: 'num' }, el('div', { class: 'v' + (String(n.observed).length > 16 ? ' long' : ''), text: typeof n.observed === 'number' ? fmt(n.observed) : n.observed }), el('div', { class: 'l', text: n.label }), n.control ? el('div', { class: 'c', text: 'Control: ' + n.control }) : ''))) : '',
      f.detail ? el('p', { text: f.detail }) : '',
      f.caveat ? el('p', { class: 'cav', text: f.caveat }) : '',
      f.data && f.data.length ? el('div', { class: 'files' }, 'Data: ', ...f.data.map((d) => el('a', { href: DATA + d + '.json', text: d + '.json' }))) : '');
  }

  /* ---------- DATA ---------- */
  const FILES = {
    objects: 'One record per inscribed object: text, glyphs, findspot, scribe, museum number, size, seal, SigLA reading, meaning-map position, image links.',
    object_links: 'Pairs of objects sharing a scribe, a seal, a rare word, or cited together in Younger\'s commentary.',
    findings: 'The findings on this site, with numbers and controls.',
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
    papers: 'Papers linked to sites.', audit: 'Corpus audit: unbalanced totals, labels, rare signs.', reading_diffs: 'Where SigLA and the GORILA-based reading differ.', coastline: 'Natural Earth coastline, clipped.',
  };
  async function renderData() {
    $('#files').replaceChildren(el('thead', {}, el('tr', {}, el('th', { text: 'File' }), el('th', { text: 'What it holds' }))),
      el('tbody', {}, ...Object.entries(FILES).map(([f, d]) => el('tr', {}, el('td', {}, el('a', { class: 'mono', href: DATA + f + '.json', text: f + '.json' })), el('td', { text: d })))));
    const AU = await load('audit');
    $('#audit').replaceChildren(el('thead', {}, el('tr', {}, el('th', { text: 'Problem' }), el('th', { text: 'Object' }), el('th', { text: 'Detail' }))),
      el('tbody', {}, ...AU.map((r) => el('tr', {}, el('td', { text: r.kind }), el('td', {}, el('button', { class: 'wordlink', type: 'button', text: r.id, onclick: () => openObject(r.id) })), el('td', { class: 'mono', text: r.detail })))));
  }

  route();
})();
