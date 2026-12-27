/* What the page disc.html gives from each of its starting points: 1,000 fits each with the page's own search and settings.
   Run: node analysis/disc_play_check.js   (about a minute, one process per condition). Writes data/disc_play_check.json. */
const fs = require('fs'), path = require('path'), { execFile } = require('child_process'), R = path.join(__dirname, '..'), Fit = require(R + '/assets/js/disc-fit.js');
const P = JSON.parse(fs.readFileSync(R + '/data/disc_play.json')), V = P.values, nv = V.length, vi = new Map(V.map((v, i) => [v, i])), N = 1000;
function prep(sides, keys) {
  const W = sides.flat().map(w => w.split('-')), S = [...new Set(W.flat())].sort(), ix = new Map(S.map((s, i) => [s, i])), q = new Map(), ok = new Uint8Array(nv * nv);
  for (const w of W) for (let i = 1; i < w.length; i++) q.set(w[i - 1] + ' ' + w[i], [ix.get(w[i - 1]), ix.get(w[i])]);
  for (const k of keys) { const [a, b] = k.split(' '); ok[vi.get(a) * nv + vi.get(b)] = 1; } return { S, pairs: [...q.values()], ok };
}
const D = prep(P.disc.sides, Object.keys(P.disc.pairs)), L = prep(P.la.sides, P.la.hidden_pairs), free = d => d.S.map(() => -1);
const shape = D.S.map(s => P.disc.shape[s] ? vi.get(P.disc.shape[s]) : -1), truth = L.S.map(s => vi.get(s) ?? -1);
const C = {
  disc_nothing: [D, () => free(D)], disc_shape15: [D, () => shape], la_nothing: [L, () => free(L)], la_right15: [L, () => L.S.map((s, i) => P.la.fixed.includes(s) ? truth[i] : -1)],
  disc_random15: [D, () => { const m = free(D), o = [...m.keys()]; for (let i = o.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; } shape.filter(v => v >= 0).forEach((v, i) => { m[o[i]] = v; }); return m; }]
};
if (process.argv[2]) {
  const [d, start] = C[process.argv[2]], maps = [], sc = [], right = []; let nfree;
  for (let r = 0; r < N; r++) { const f = start(), F = new Fit(d.S.length, nv, d.pairs, d.ok, f, 60000, 2); F.run(1e9); maps.push(F.map); sc.push(F.best); const u = d.S.map((_, i) => i).filter(i => f[i] < 0); nfree = u.length; right.push(u.filter(i => F.map[i] === truth[i]).length); }
  let same = 0, n = 0; for (let r = 1; r < N; r++) { const f0 = process.argv[2] === 'disc_random15' ? null : start(); maps[r].forEach((v, i) => { if (!f0 || f0[i] < 0) { n++; same += v === maps[r - 1][i]; } }); }
  const s = sc.slice().sort((a, b) => a - b), mean = a => a.reduce((x, y) => x + y) / a.length;
  console.log(JSON.stringify({ pairs: d.pairs.length, mean: mean(sc), lo: s[25], hi: s[974], min: s[0], max: s[N - 1], at_least_davis: d === D ? sc.filter(x => x >= 106).length : null, above_truth: d === L ? sc.filter(x => x > 92).length : null, different_readings: new Set(maps.map(String)).size, same_value_in_two_runs: same / n, free_signs: nfree, free_right: d === L ? mean(right) : null }));
} else Promise.all(Object.keys(C).map(k => new Promise((y, n) => execFile('node', [__filename, k], (e, o) => e ? n(e) : y([k, JSON.parse(o)]))))).then(r => { const o = { fits: N, steps: 60000, restarts: 2, ...Object.fromEntries(r) }; fs.writeFileSync(process.env.OUT || R + '/data/disc_play_check.json', JSON.stringify(o, null, 1)); console.log(o); });
