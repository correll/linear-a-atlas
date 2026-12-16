"""Z350 (key data/z350_key.json): does one Mycenaean scribe or one class of goods carry the contrast in hand and goods? Run in a
scratch copy. Writes data/z350_result.json."""
import os, sys, json, random, collections, io, contextlib
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/net"); sys.path.insert(0, ROOT + "/analysis/co"); sys.argv = ["z350", "dry"]
with contextlib.redirect_stdout(io.StringIO()): import goods_by_hand as G, z347 as F
g = G.g; N = 10000; r3 = lambda x: round(float(x), 4); HT, LB = F.HT, F.LB; pairs = F.pairs; out = dict(test="Z350", samples=N, scribes={}, goods={}, verdict={}); bad = collections.defaultdict(list)
def run(name, T, H, f, k):
    prof = g["profile"](H); g["rng"] = random.Random("Z350 " + name); c = [g["matched"](T, prof) for _ in range(N)]
    if any(x is None for x in c): return None
    v = np.array([f(x) for x in c]); return dict(mean=r3(v.mean()), p5=r3(np.percentile(v, 5)), at_or_below_haghia_triada=int((v <= k).sum()), holds=bool(k < np.percentile(v, 5)))
K = dict(one_class=G.agree(HT), sets=F.agree(HT))
for s, T in LB.items():
    out["scribes"][s] = {}
    for h, n in sorted(collections.Counter(t[0] for t in T).items(), key=lambda x: (-x[1], x[0]))[:10]:
        e = {m: run(f"{s} {h} {m}", [t for t in T if t[0] != h], HT, f, K[m]) for m, f in (("one_class", G.agree), ("sets", F.agree))}; out["scribes"][s][h] = dict(tablets=n, **e); bad[s] += [h for x in e.values() if not (x and x["holds"])]
for c in sorted({c for t in HT for c in t[2]}):
    if sum(c in t[2] for t in HT) < 5: continue
    H = [t for t in HT if c not in t[2]]; k = F.agree(H); out["goods"][c] = dict(haghia_triada=dict(tablets=len(H), same_hand_pairs=pairs(H), agreement=r3(k)))
    for s, T in LB.items(): e = run(f"{s} {c}", [t for t in T if c not in t[2]], H, F.agree, k); out["goods"][c][s] = e; bad[s] += [] if e and e["holds"] else [c]
for s in LB: out["verdict"][s] = "HOLDS" if not bad[s] else "HANGS ON ONE"; out.setdefault("fails_without", {})[s] = sorted(set(bad[s]))
json.dump(out, open(ROOT + "/data/z350_result.json", "w"), indent=1); print(json.dumps(out))
