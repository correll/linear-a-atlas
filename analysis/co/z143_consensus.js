// Z143 (pre-registered in CLAUDE.md before this code): corpus-wide consensus from 100 generator draws per tablet.
// usage: node z143_consensus.js <generator data json> <out json> [draws=100] [iters=3]
const L = require('../../assets/js/generator.js'); const fs = require('fs');
const [, , inF, outF, nd, ni] = process.argv; const G = JSON.parse(fs.readFileSync(inF)); const D = +(nd || 100), NI = +(ni || 3);
const KINDS = ['person', 'place', 'transaction', 'religious', 'other'];
const score = G.score || {};
function runAll(Gx, seed0) {
  const occ = {};   // word -> list of {kind: count}
  let seed = seed0;
  for (const id of Object.keys(Gx.texts)) {
    const P = L.problem(Gx, id); if (!P || !P.slots.length) continue;
    const cnt = P.slots.map(() => ({}));
    for (let d = 0; d < D; d++) {
      const rnd = L.mulberry(seed++); const S = L.randomState(P, rnd);
      for (let k = 0; k < 45; k++) L.sweep(P, S, 1 * (1 + 6 * (1 - k / 45)), rnd);
      P.slots.forEach((s, i) => { const k = s.C[S[i]].k; cnt[i][k] = (cnt[i][k] || 0) + 1; });
    }
    P.slots.forEach((s, i) => { if (s.C[0].k === 'known') return; (occ[s.word] = occ[s.word] || []).push(cnt[i]); });
  }
  return occ;
}
function consensus(list) {
  const lp = Object.fromEntries(KINDS.map((k) => [k, 0]));
  list.forEach((c) => KINDS.forEach((k) => { lp[k] += Math.log(((c[k] || 0) + 1) / (D + KINDS.length)); }));
  const m = Math.max(...Object.values(lp)); const z = KINDS.reduce((a, k) => a + Math.exp(lp[k] - m), 0);
  return Object.fromEntries(KINDS.map((k) => [k, Math.exp(lp[k] - m) / z]));
}
const argmax = (o) => Object.entries(o).sort((a, b) => b[1] - a[1])[0][0];
const majorityOfModals = (list) => { const v = {}; list.forEach((c) => { const k = argmax(c); v[k] = (v[k] || 0) + 1; }); return argmax(v); };
const res = { A: {}, B: {}, C: {}, D: {} };
// D: prior alone
for (const w of Object.keys(score)) { const c = G.words[w]; if (c && c[0].k !== 'known') { const o = {}; c.forEach((x) => { o[x.k] = (o[x.k] || 0) + x.p; }); res.D[w] = argmax(o); } }
let occ = runAll(G, 1), Gx = JSON.parse(JSON.stringify(G));
for (const w of Object.keys(occ)) { res.A[w] = majorityOfModals(occ[w]); res.B[w] = argmax(consensus(occ[w])); }
let cons = {};
for (let it = 1; it <= NI; it++) {
  cons = Object.fromEntries(Object.entries(occ).map(([w, l]) => [w, consensus(l)]));
  Object.entries(cons).forEach(([w, q]) => { Gx.words[w] = KINDS.map((k) => ({ g: k, k, p: .65 * q[k] + .35 / KINDS.length })); });
  occ = runAll(Gx, 1 + it * 10000000);
}
cons = Object.fromEntries(Object.entries(occ).map(([w, l]) => [w, consensus(l)]));
for (const w of Object.keys(cons)) res.C[w] = argmax(cons[w]);
const acc = (R) => { const ws = Object.keys(score).filter((w) => R[w] && res.A[w]); return { n: ws.length, accuracy: ws.length ? ws.filter((w) => R[w] === score[w]).length / ws.length : null }; };
const out = { A: acc(res.A), B: acc(res.B), C: acc(res.C), D: acc(res.D), consensus: cons };
fs.writeFileSync(outF, JSON.stringify(out));
console.log(inF.split('/').pop(), JSON.stringify({ A: out.A, B: out.B, C: out.C, D: out.D }));
