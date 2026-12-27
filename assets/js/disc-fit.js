/* Simulated annealing, the same search as analysis/disc_davis49.c with no fixed value given up.
   pairs: [[signA, signB], ...] (indices), ok: Uint8Array(nv*nv), fixed: value index per sign or -1. */
(function (root) {
  function Fit(ns, nv, pairs, ok, fixed, steps, restarts) {
    const adj = Array.from({ length: ns }, () => []); pairs.forEach(([a, b], i) => { adj[a].push(i); if (a !== b) adj[b].push(i); });
    const free = []; for (let i = 0; i < ns; i++) if (fixed[i] < 0) free.push(i);
    const rnd = n => Math.floor(Math.random() * n), hit = i => ok[m[pairs[i][0]] * nv + m[pairs[i][1]]];
    let m, inv, cur, t = 0, r = 0; this.best = -1; this.map = null; this.done = false;
    const start = () => {
      m = fixed.slice(); inv = new Int16Array(nv).fill(-1); m.forEach((v, i) => { if (v >= 0) inv[v] = i; });
      for (const i of free) { let v; do v = rnd(nv); while (inv[v] >= 0); m[i] = v; inv[v] = i; }
      cur = 0; pairs.forEach((_, i) => { cur += hit(i); }); keep(); t = 0;
    };
    const keep = () => { if (cur > this.best) { this.best = cur; this.map = m.slice(); } };
    const around = (a, b) => { let g = 0; for (const i of adj[a]) g += hit(i); if (b >= 0) for (const i of adj[b]) if (pairs[i][0] !== a && pairs[i][1] !== a) g += hit(i); return g; };
    start(); if (!free.length) this.done = true;
    this.current = () => m.slice(); this.score = () => cur;
    this.run = n => {
      while (n-- > 0 && !this.done) {
        if (t >= steps) { if (++r >= restarts) { this.done = true; break; } start(); }
        const T = 2 * (1 - t / steps) + 0.01; t++;
        const a = free[rnd(free.length)], v = rnd(nv), b = inv[v], old = m[a]; if (v === old || (b >= 0 && fixed[b] >= 0)) continue;
        const before = around(a, b); m[a] = v; if (b >= 0) m[b] = old; const g = around(a, b) - before;
        if (g >= 0 || Math.random() < Math.exp(g / T)) { inv[v] = a; inv[old] = b; cur += g; keep(); } else { m[a] = old; if (b >= 0) m[b] = v; }
      }
    };
  }
  if (typeof module !== 'undefined') module.exports = Fit; else root.DiscFit = Fit;
})(this);
