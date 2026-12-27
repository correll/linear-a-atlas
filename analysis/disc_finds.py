"""Which finds would make the Phaistos Disc readable from its sign pairs? Texts whose reading is known stand in for the Disc.
Finds: (a) more text in the same script (61 to 360 words), (b) sound values known from outside, for instance from signs written beside
Linear A signs (15, 25 or 35 signs fixed at their correct values), (c) both, (d) more known text in the language, with the
Disc as it is (Linear B, 995, 2,000 or 3,000 known words; if fewer are available, as many as leave 150 words to draw from).
Search as in disc_length.py at effort 16, 40 texts per condition; 'found': at least half of the free signs right.
Written down before the run: (1) more known text alone never makes a text of the Disc's length readable (found in less than half of the
texts at every size); (2) with 15 signs known, 360 Linear B words are enough (found in at least 80%); (3) with 25 known, 240 words are.
Writes data/disc_finds.json."""
import json, os, subprocess, tempfile
from multiprocessing import Pool
import numpy as np, disc_length as Z, disc_shannon as H
D = Z.D; NT = 40; E = 16
def run(a): return Z.length(a)
if __name__ == "__main__":
    t = tempfile.mkdtemp(); so = []
    for c in ("disc_davis49", "disc_length"): so.append(f"{t}/{c}.so"); subprocess.check_call(["cc", "-O2", "-shared", "-fPIC", "-o", so[-1], f"{Z.HERE}/{c}.c"])
    cond = [("lb", n, k, 995) for n in (61, 120, 180, 240, 360) for k in (15, 25, 35)] + [("la", n, k, 0) for n in (61, 120, 240) for k in (15, 25, 35)] + [("lb", 61, k, q) for k in (0, 15) for q in (995, 2000, 3000) if (k, q) != (15, 995)]
    jobs = sorted(((s, n, i, E, k, q) for s, n, k, q in cond for i in range(NT)), key=lambda a: -a[1])
    with Pool(10, Z.init, so) as p: R = dict(zip(jobs, p.map(run, jobs, 1)))
    out = dict(texts=NT, effort=E, conditions=[])
    for s, n, k, q in cond:
        ns, N, tr, b, br, w, wr, u, c, r, h = np.array([R[s, n, i, E, k, q] for i in range(NT)], float).T; f = H.info(c.mean(), r.mean())
        out["conditions"].append(dict(script=s, words=n, fixed=k, known=q, signs=round(float(ns.mean()), 1), pairs=round(float(N.mean()), 1), correct=round(float(c.mean()), 3), random=round(float(r.mean()), 3), bits_per_pair=round(f, 3), ratio=round(float(u.mean()) * f / float(h.mean()), 3), wrong_wins=round(float(((b > tr) & (br < .5)).mean()), 3), found=round(float((br >= .5).mean()), 3), right=round(float(br.mean()), 3))); print(*out["conditions"][-1].values(), flush=True)
    json.dump(out, open(os.environ.get("OUT", D.ROOT + "/data/disc_finds.json"), "w"), indent=1)
