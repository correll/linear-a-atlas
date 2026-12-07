/* Linear A Atlas — plain JS + d3 v7 */
(() => {
  const DATA = 'data/';
  const cache = {};
  const load = (f) => (cache[f] = cache[f] || fetch(DATA + f + '.json').then((r) => { if (!r.ok) throw new Error(f); return r.json(); }));
  const $ = (s, el = document) => el.querySelector(s);
  const el = (tag, attrs = {}, ...kids) => {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === 'class') e.className = v; else if (k === 'text') e.textContent = v; else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v);
    }
    kids.flat().forEach((k) => k != null && e.append(k.nodeType ? k : document.createTextNode(String(k))));
    return e;
  };
  const safeUrl = (u) => (/^https?:\/\//.test(u || '') ? u : null);
  const fmt = d3.format(',');
  const GROUPS = ['Administrative clay', 'Sealing devices', 'Religious / votive', 'Pottery & graffiti', 'Other'];
  const GCOL = { 'Administrative clay': '#a33a2b', 'Sealing devices': '#2a5b8a', 'Religious / votive': '#c8892f', 'Pottery & graffiti': '#6b7738', Other: '#8b7f6e' };
  const gcol = (g) => GCOL[g] || GCOL.Other;
  const STATUS = { holds: 'Holds', against: 'Against', open: 'Open', correction: 'Correction' };

  /* ---------- router ---------- */
  const pages = ['home', 'atlas', 'map', 'findings', 'data'];
  const rendered = {};
  function route() {
    const h = location.hash.replace(/^#\/?/, '');
    const [p, id] = h.split('/');
    const page = pages.includes(p) ? p : 'home';
    pages.forEach((x) => $('#page-' + x).classList.toggle('on', x === page));
    document.querySelectorAll('[data-nav]').forEach((a) => a.classList.toggle('on', a.dataset.nav === page));
    if (!rendered[page]) { rendered[page] = true; ({ home: renderHome, atlas: renderAtlas, map: renderMap, findings: renderFindings, data: renderData })[page](); }
    if (page === 'atlas' && id) openObject(decodeURIComponent(id)); else closePanel(true);
    if (!id) window.scrollTo({ top: 0 });
  }
  window.addEventListener('hashchange', route);

  /* ---------- tooltip ---------- */
  function tipFor(box) {
    const t = el('div', { class: 'tip', hidden: true }); box.append(t);
    return {
      show(ev, title, lines) {
        t.replaceChildren(el('b', { text: title }), ...lines.map((l) => el('div', { text: l })));
        t.hidden = false;
        const [x, y] = d3.pointer(ev, box), w = box.clientWidth;
        t.style.left = Math.max(4, Math.min(w - t.offsetWidth - 4, x + 12)) + 'px';
        t.style.top = Math.max(4, y - t.offsetHeight - 10) + 'px';
      },
      hide() { t.hidden = true; },
    };
  }

  /* ---------- home ---------- */
  async function renderHome() {
    const [O, F, S] = await Promise.all([load('objects'), load('findings'), load('sites')]);
    const sites = S.filter((s) => s.on_map).length;
    const imgs = O.filter((o) => o.drawing || o.photo).length;
    const sealed = O.filter((o) => o.seal).length;
    const stats = [[fmt(O.length), 'inscribed objects'], [sites, 'mapped findspots'], [fmt(imgs), 'with drawing or photo'], [fmt(sealed), 'with an identified seal'], [F.length, 'tested findings']];
    $('#stats').replaceChildren(...stats.map(([v, l]) => el('div', { class: 'stat' }, el('b', { text: v }), el('span', { text: l }))));
    const pick = ['values', 'locality', 'sealmarks', 'sealpractice', 'formula', 'tabletsize'].map((id) => F.find((f) => f.id === id)).filter(Boolean);
    $('#home-findings').replaceChildren(...pick.map((f) => el('a', { class: 'card accent', href: '#/findings', style: 'text-decoration:none;color:inherit' },
      el('div', { style: 'margin-bottom:6px' }, el('span', { class: 'pill ' + f.status, text: STATUS[f.status] })),
      el('h3', { text: f.title }), el('p', { class: 'muted', style: 'margin:0', text: f.claim }))));
  }

  /* ---------- atlas ---------- */
  const A = { q: '', site: '', group: '', period: '', seal: false, lb: false, diff: false, photo: false, limit: 120 };
  let OBJ = [], OBJMAP = new Map();
  async function renderAtlas() {
    if (window.matchMedia('(max-width: 820px)').matches) $('#f-more').open = false;
    OBJ = await load('objects');
    OBJMAP = new Map(OBJ.map((o) => [o.id, o]));
    const opts = (sel, vals) => vals.forEach((v) => sel.append(el('option', { value: v, text: v })));
    const bySite = d3.rollups(OBJ, (v) => v.length, (o) => o.site).sort((a, b) => b[1] - a[1]);
    opts($('#f-site'), bySite.map((d) => d[0]));
    opts($('#f-group'), GROUPS.filter((g) => OBJ.some((o) => o.group === g)));
    opts($('#f-period'), [...new Set(OBJ.map((o) => o.period).filter(Boolean))].sort());
    [...$('#f-site').options].forEach((o) => { const c = bySite.find((d) => d[0] === o.value); if (c) o.textContent = `${c[0]} (${c[1]})`; });
    let t;
    $('#f-q').addEventListener('input', (e) => { clearTimeout(t); t = setTimeout(() => { A.q = e.target.value.trim().toUpperCase(); A.limit = 120; drawTiles(); }, 180); });
    [['#f-site', 'site'], ['#f-group', 'group'], ['#f-period', 'period']].forEach(([s, k]) => $(s).addEventListener('change', (e) => { A[k] = e.target.value; A.limit = 120; drawTiles(); }));
    [['#f-seal', 'seal'], ['#f-lb', 'lb'], ['#f-diff', 'diff'], ['#f-photo', 'photo']].forEach(([s, k]) => $(s).addEventListener('change', (e) => { A[k] = e.target.checked; A.limit = 120; drawTiles(); }));
    $('#f-clear').addEventListener('click', () => {
      Object.assign(A, { q: '', site: '', group: '', period: '', seal: false, lb: false, diff: false, photo: false, limit: 120 });
      ['#f-q', '#f-site', '#f-group', '#f-period'].forEach((s) => { $(s).value = ''; });
      ['#f-seal', '#f-lb', '#f-diff', '#f-photo'].forEach((s) => { $(s).checked = false; });
      drawTiles();
    });
    $('#a-more').addEventListener('click', () => { A.limit += 240; drawTiles(); });
    drawTiles();
  }
  function match(o) {
    if (A.site && o.site !== A.site) return false;
    if (A.group && o.group !== A.group) return false;
    if (A.period && o.period !== A.period) return false;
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
    const list = OBJ.filter(match).sort((a, b) => d3.ascending(a.site, b.site) || a.id.localeCompare(b.id, 'en', { numeric: true }));
    $('#a-count').textContent = `${fmt(list.length)} of ${fmt(OBJ.length)} objects` + (list.length > A.limit ? ` · showing ${fmt(A.limit)}` : '');
    $('#a-more').hidden = list.length <= A.limit;
    $('#tiles').replaceChildren(...list.slice(0, A.limit).map((o) => {
      const src = A.photo ? (o.photo || o.drawing) : (o.drawing || o.photo);
      const im = el('div', { class: 'im' }, src ? el('img', { src, alt: o.id, loading: 'lazy', decoding: 'async', onerror: (e) => { e.target.replaceWith(el('span', { class: 'noimg', text: '𐘀' })); } }) : el('span', { class: 'noimg', text: '𐘀' }));
      return el('button', { class: 'tile', type: 'button', title: `${o.id} · ${o.object} · ${o.site}`, onclick: () => { location.hash = '#/atlas/' + encodeURIComponent(o.id); } },
        im, el('span', { class: 'id', text: o.id }), el('span', { class: 's', text: `${o.object} · ${o.site}` }));
    }));
  }

  /* ---------- object panel ---------- */
  let LINKS = null;
  async function openObject(id) {
    if (!OBJ.length) { OBJ = await load('objects'); OBJMAP = new Map(OBJ.map((o) => [o.id, o])); }
    const o = OBJMAP.get(id);
    if (!o) return;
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
    const row = (k, v, cls) => { if (v == null || v === '') return; dl.append(el('dt', { text: k }), el('dd', { class: cls || null }, v)); };
    row('Reading', o.reading, 'mono');
    if (o.sigla_reading) row(o.reading_differs ? 'SigLA reads' : 'SigLA reads', o.reading_differs ? [el('span', { class: 'mono', text: o.sigla_reading }), el('span', { class: 'flag', text: '  differs' })] : o.sigla_reading, o.reading_differs ? null : 'mono');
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
    body.append(dl);
    const links = el('p', {});
    [['GORILA page', o.edition_link], ['lineara.xyz record & commentary', 'https://lineara.xyz/items/' + encodeURIComponent(o.id) + '.html']].forEach(([t, u]) => {
      if (safeUrl(u)) links.append(el('a', { class: 'btn ghost', href: u, target: '_blank', rel: 'noopener', text: t }), ' ');
    });
    body.append(links);
    const rel = el('div', {}, el('p', { class: 'loading', text: 'Loading related objects…' }));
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
      list.slice(0, 48).forEach((r) => box.append(el('button', { type: 'button', text: r.id + (kind === 'shared rare word' ? ' · ' + r.via : ''), onclick: () => { location.hash = '#/atlas/' + encodeURIComponent(r.id); } })));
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

  /* ---------- map ---------- */
  let MAPVIEW = 'crete', SITESEL = '';
  async function renderMap() {
    document.querySelectorAll('[data-view]').forEach((b) => b.addEventListener('click', () => {
      MAPVIEW = b.dataset.view; document.querySelectorAll('[data-view]').forEach((x) => x.setAttribute('aria-pressed', String(x === b))); drawMap();
    }));
    $('#map-legend').replaceChildren(...GROUPS.map((g) => el('span', {}, el('i', { style: `background:${gcol(g)}` }), g)));
    await drawMap();
    window.addEventListener('resize', debounce(() => { if ($('#page-map').classList.contains('on')) drawMap(); }, 200));
  }
  function landOf(c) {
    let g = Array.isArray(c) ? c[0] : c;
    if (g && g.data && !g.geometry && !g.coordinates) g = g.data;
    if (g && typeof g.geometry === 'string') { try { g = { type: 'Feature', geometry: JSON.parse(g.geometry) }; } catch (e) { g = null; } }
    if (g && g.type && g.coordinates) g = { type: 'Feature', geometry: g };
    return g && g.geometry ? g : null;
  }
  async function drawMap() {
    const [S, L, C, O, SL] = await Promise.all([load('sites'), load('links'), load('coastline'), load('objects'), load('seal_links')]);
    const box = $('#map'); box.replaceChildren();
    const crete = MAPVIEW === 'crete';
    const bb = crete ? [[23.45, 34.8], [26.4, 35.72]] : [[21.4, 34.7], [28.5, 40.9]];
    const w = box.clientWidth || 900;
    const proj = d3.geoMercator().fitExtent([[8, 8], [w - 8, 10000]], { type: 'MultiPoint', coordinates: bb });
    const h = Math.ceil(proj(bb[0])[1] - proj(bb[1])[1]) + 16;
    proj.fitExtent([[8, 8], [w - 8, h - 8]], { type: 'MultiPoint', coordinates: bb });
    const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${w} ${h}`).attr('role', 'img').attr('aria-label', 'Map of Linear A findspots');
    const land = landOf(C);
    if (land) svg.append('path').attr('d', d3.geoPath(proj)(land)).attr('fill', '#efe4cc').attr('stroke', '#b9a47c').attr('stroke-width', 0.8);
    const counts = d3.rollup(O, (v) => ({ n: v.length, dom: d3.greatest(d3.rollups(v, (x) => x.length, (x) => x.group), (d) => d[1])[0] }), (o) => o.site);
    const inb = (lon, lat) => lon >= bb[0][0] - 0.05 && lon <= bb[1][0] + 0.05 && lat >= bb[0][1] - 0.05 && lat <= bb[1][1] + 0.05;
    const sites = S.filter((s) => s.on_map && inb(s.lon, s.lat)).map((s) => ({ ...s, ...(counts.get(s.site) || { n: 0 }) }));
    const by = new Map(sites.map((s) => [s.site, s]));
    const r = d3.scaleSqrt([0, d3.max(sites, (s) => s.n) || 1], [3, crete ? Math.max(14, w / 30) : Math.max(12, w / 36)]);
    const tip = tipFor(box);
    svg.append('g').selectAll('line').data(L.filter((e) => by.has(e.a) && by.has(e.b))).join('line')
      .attr('x1', (e) => proj([by.get(e.a).lon, by.get(e.a).lat])[0]).attr('y1', (e) => proj([by.get(e.a).lon, by.get(e.a).lat])[1])
      .attr('x2', (e) => proj([by.get(e.b).lon, by.get(e.b).lat])[0]).attr('y2', (e) => proj([by.get(e.b).lon, by.get(e.b).lat])[1])
      .attr('stroke', '#7d7060').attr('stroke-opacity', 0.45).attr('stroke-width', (e) => 0.7 + Math.sqrt(e.shared))
      .on('pointermove', (ev, e) => tip.show(ev, `${e.a} – ${e.b}`, [`${e.shared} shared word${e.shared > 1 ? 's' : ''}`, String(e.words).split(' ').slice(0, 6).join(', ')]))
      .on('pointerleave', () => tip.hide());
    svg.append('g').selectAll('line').data(SL.filter((e) => inb(e.a_lon, e.a_lat) && inb(e.b_lon, e.b_lat))).join('line')
      .attr('x1', (e) => proj([e.a_lon, e.a_lat])[0]).attr('y1', (e) => proj([e.a_lon, e.a_lat])[1])
      .attr('x2', (e) => proj([e.b_lon, e.b_lat])[0]).attr('y2', (e) => proj([e.b_lon, e.b_lat])[1])
      .attr('stroke', '#a33a2b').attr('stroke-width', 2).attr('stroke-dasharray', '5 3')
      .on('pointermove', (ev, e) => tip.show(ev, `${e.a} – ${e.b}`, [`Same seal: ${e.seal}`, e.motif || '', `${e.km} km apart`]))
      .on('pointerleave', () => tip.hide());
    const g = svg.append('g').selectAll('g').data(sites.sort((a, b) => b.n - a.n)).join('g')
      .attr('transform', (s) => `translate(${proj([s.lon, s.lat])})`).style('cursor', 'pointer');
    g.append('circle').attr('r', (s) => (s.n ? r(s.n) : 3)).attr('fill', (s) => (s.n ? gcol(s.dom) : 'transparent')).attr('fill-opacity', 0.82)
      .attr('stroke', (s) => (s.site === SITESEL ? '#2a231c' : '#fbf6ea')).attr('stroke-width', (s) => (s.site === SITESEL ? 2.5 : 1.2))
      .attr('stroke-dasharray', (s) => (s.precision === 'approx' ? '2 2' : null));
    g.on('pointermove', (ev, s) => tip.show(ev, s.site, [`${s.n} inscription${s.n === 1 ? '' : 's'}`, s.site_type && s.site_type !== 'unknown' ? s.site_type : '', s.precision === 'approx' ? 'position approximate' : ''].filter(Boolean)))
      .on('pointerleave', () => tip.hide())
      .on('click', (ev, s) => { SITESEL = s.site; tip.hide(); drawMap(); siteInfo(s); });
    // labels for bigger sites
    const placed = [];
    sites.filter((s) => s.n >= (crete ? 8 : 15) || s.site === SITESEL).forEach((s) => {
      const [x, y] = proj([s.lon, s.lat]); const rr = r(s.n) + 3; const tw = s.site.length * 6.4;
      const cand = [[x + rr, y, 'start'], [x - rr, y, 'end'], [x, y + rr + 9, 'middle'], [x, y - rr - 5, 'middle']];
      for (const [cx, cy, an] of cand) {
        const x0 = an === 'start' ? cx : an === 'end' ? cx - tw : cx - tw / 2, b = { x0, x1: x0 + tw, y0: cy - 7, y1: cy + 7 };
        if (b.x0 < 2 || b.x1 > w - 2 || b.y0 < 2 || b.y1 > h - 2 || placed.some((p) => p.x0 < b.x1 && b.x0 < p.x1 && p.y0 < b.y1 && b.y0 < p.y1)) continue;
        placed.push(b);
        svg.append('text').text(s.site).attr('x', cx).attr('y', cy).attr('dy', '0.35em').attr('text-anchor', an)
          .attr('font-size', 11.5).attr('font-weight', 600).attr('fill', '#2a231c').attr('paint-order', 'stroke').attr('stroke', '#efe4cc').attr('stroke-width', 3).style('pointer-events', 'none');
        break;
      }
    });
  }
  async function siteInfo(s) {
    const [P, O] = await Promise.all([load('papers'), load('objects')]);
    const objs = O.filter((o) => o.site === s.site);
    const box = $('#siteinfo');
    const papers = P.filter((p) => p.site === s.site);
    box.replaceChildren(
      el('h3', { text: s.site }),
      el('p', {}, el('b', { text: (s.site_type || '').replace(/^./, (c) => c.toUpperCase()) }), s.profile ? ' — ' + s.profile : '', ' ', safeUrl(s.profile_source) ? el('a', { href: s.profile_source, target: '_blank', rel: 'noopener', text: 'source' }) : ''),
      el('p', {}, `${objs.length} inscribed objects: `, d3.rollups(objs, (v) => v.length, (o) => o.object).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}`).join(', '), '. ',
        el('a', { href: '#/atlas', onclick: () => { A.site = s.site; setTimeout(() => { const sel = $('#f-site'); if (sel) { sel.value = s.site; sel.dispatchEvent(new Event('change')); } }, 50); }, text: 'Show them' })),
      papers.length ? el('div', {}, el('p', { class: 'small muted', style: 'margin:0 0 4px;font-weight:700', text: 'Papers on this site' }), el('ul', {}, ...papers.map((p) => el('li', {}, safeUrl(p.url) ? el('a', { href: p.url, target: '_blank', rel: 'noopener', text: p.paper }) : p.paper, p.topic ? ` (${p.topic})` : '')))) : '');
  }

  /* ---------- findings ---------- */
  async function renderFindings() {
    const F = await load('findings');
    const areas = ['All', ...new Set(F.map((f) => f.area))];
    let cur = 'All';
    const filt = $('#find-filters');
    const draw = () => {
      filt.replaceChildren(...areas.map((a) => el('button', { class: 'chip', type: 'button', 'aria-pressed': String(a === cur), text: a, onclick: () => { cur = a; draw(); } })));
      $('#findings').replaceChildren(...F.filter((f) => cur === 'All' || f.area === cur).map(findingCard));
    };
    draw();
    drawSealChart();
    drawLinB();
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
  async function drawSealChart() {
    const R = await load('seal_marks');
    const box = $('#sealchart'); box.replaceChildren();
    const w = box.clientWidth || 800, bh = 18, gap = 6, left = Math.min(260, w * 0.45), h = R.length * (bh + gap) + 10;
    const x = d3.scaleLinear([0, d3.max(R, (r) => r.nodules)], [0, w - left - 30]);
    const svg = d3.select(box).append('svg').attr('viewBox', `0 0 ${w} ${h}`).attr('role', 'img').attr('aria-label', 'Nodules per seal split by mark group');
    const tip = tipFor(box);
    R.forEach((r, i) => {
      const y = i * (bh + gap) + 4;
      svg.append('text').text(`${r.motif.slice(0, 32)} (${r.seal.replace('CMS II.6 ', '')})`).attr('x', left - 8).attr('y', y + bh / 2).attr('dy', '0.35em').attr('text-anchor', 'end').attr('font-size', 12).attr('fill', '#6e6253');
      const seg = [[0, r.marks_301_ze, '#2a5b8a', '*301 / ZE'], [r.marks_301_ze, r.marks_ka_ku_si_ro_te, '#a33a2b', 'KA / KU / SI / RO / TE']];
      seg.forEach(([x0, v, c, lab]) => svg.append('rect').attr('x', left + x(x0)).attr('y', y).attr('width', x(v)).attr('height', bh).attr('fill', c).attr('rx', 2)
        .on('pointermove', (ev) => tip.show(ev, r.seal, [r.motif, `${lab}: ${v}`, `All marks: ${r.top_marks}`])).on('pointerleave', () => tip.hide()));
    });
  }
  async function drawLinB() {
    const R = await load('linb_control');
    const t = $('#linbtable');
    t.replaceChildren(el('thead', {}, el('tr', {}, ...['Script', 'Level', 'Scope', 'Tablets', 'Repeated words', 'In one place %', 'If random %'].map((h, i) => el('th', { class: i > 2 ? 'n' : null, text: h })))),
      el('tbody', {}, ...R.map((r) => el('tr', {}, el('td', { text: r.script }), el('td', { text: r.level }), el('td', { text: r.scope }), el('td', { class: 'n', text: fmt(r.docs) }), el('td', { class: 'n', text: fmt(r.repeated) }), el('td', { class: 'n', text: r.observed_pct }), el('td', { class: 'n', text: r.random_pct })))));
  }

  /* ---------- data ---------- */
  const FILES = {
    objects: 'One record per inscribed object: text, glyphs, findspot, scribe, museum number, size, seal, SigLA reading, image links.',
    object_links: 'Pairs of objects sharing a scribe, a seal, a rare word, or cited together in Younger\'s commentary.',
    findings: 'The findings on this site, with numbers and controls.',
    sites: 'Findspots with coordinates, counts and a short archaeological profile.',
    words: 'Every word of two or more signs, with its sites and inscriptions.',
    links: 'Pairs of sites that share words.', seal_links: 'Pairs of sites where the same seal stamped clay.', seals: 'Seals shared between sites (Montecchi; Hallager).',
    word_context: 'Words and the commodity signs, site types and object types they go with beyond chance.',
    toponym_summary: 'Place-name test against random sound values.', toponym_hits: 'The place-name matches.',
    ab_matches: 'Linear A words found in Linear B, and how Linear B uses them.', ab_summary: 'Linear A-B match count against shuffled values.',
    phonotactics: 'Distance between Linear A and Linear B (Knossos, Pylos) sign patterns.',
    locality: 'Locality of vocabulary by object type.', linb_control: 'The locality test on Linear A and Linear B, site and deposit level.', deposit_tests: 'Locality within Haghia Triada deposits.',
    size_tests: 'Tablet size by scribe and site.',
    seal_marks: 'Seals and their written marks at Haghia Triada.', seal_tests: 'Seal-mark and seal-hand association tests.', seal_practice: 'Share of each seal\'s nodules that carry writing.', seal_practice_test: 'Test that writing is per-seal.', ht_roundels: 'Haghia Triada roundels with seal, reading, hand.',
    formula: 'Libation-formula word forms by inscription.', morph: 'Prefix and suffix pairs.', kober3: 'Kober-style alternation test.', roles: 'Word-role classifier.', keftiu: 'Keftiu spell test.', genre: 'Recipient recurrence vs Linear B offering tablets.',
    clusters: 'Clusters of similar inscriptions.', papers: 'Papers linked to sites.', audit: 'Corpus audit: unbalanced totals, labels, rare signs.', reading_diffs: 'Where SigLA and the GORILA-based reading differ.', coastline: 'Natural Earth coastline, clipped.',
  };
  function renderData() {
    $('#files').replaceChildren(el('thead', {}, el('tr', {}, el('th', { text: 'File' }), el('th', { text: 'What it holds' }))),
      el('tbody', {}, ...Object.entries(FILES).map(([f, d]) => el('tr', {}, el('td', {}, el('a', { class: 'mono', href: DATA + f + '.json', text: f + '.json' })), el('td', { text: d })))));
  }

  function debounce(fn, ms) { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; }
  route();
})();
