// Z142 (pre-registered in CLAUDE.md): run the site's generator (assets/js/generator.js, unchanged) on prepared data.
// usage: node z142_run.js <generator data json> <out json> [draws=40]
const L = require('../../assets/js/generator.js');
const fs = require('fs');
const [, , inF, outF, nd] = process.argv; const G = JSON.parse(fs.readFileSync(inF)); const D = +(nd || 40);
const score = G.score || null; const out = {};
let seed = +(process.argv[5] || 1);
for (const id of Object.keys(G.texts)) {
  const P = L.problem(G, id); if (!P || !P.slots.length) continue;
  const idx = P.slots.map((s, i) => i).filter((i) => (score ? score[P.slots[i].word] : P.slots[i].C.length > 1 && P.slots[i].C[0].k !== 'known'));
  if (!idx.length) continue;
  const cnt = idx.map(() => ({}));
  for (let d = 0; d < D; d++) {
    const rnd = L.mulberry(seed++); const S = L.randomState(P, rnd);
    for (let k = 0; k < 45; k++) L.sweep(P, S, 1 * (1 + 6 * (1 - k / 45)), rnd);
    idx.forEach((i, j) => { const k = P.slots[i].C[S[i]].k; cnt[j][k] = (cnt[j][k] || 0) + 1; });
  }
  const per = idx.map((i, j) => { const e = Object.entries(cnt[j]).sort((a, b) => b[1] - a[1]); return { word: P.slots[i].word, modal: e[0][0], share: e[0][1] / D, truth: score ? score[P.slots[i].word] : null }; });
  out[id] = { stability: per.reduce((a, x) => a + x.share, 0) / per.length, correctness: score ? per.reduce((a, x) => a + (x.modal === x.truth), 0) / per.length : null, words: per };
}
fs.writeFileSync(outF, JSON.stringify(out));
console.log(inF.split('/').pop(), Object.keys(out).length, 'tablets');
