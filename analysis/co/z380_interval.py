"""Interval for one figure of Z380 (no test of its own: a descriptive interval, not registered): position tables with document kinds carried between
the palaces on the hand-made and the wide key, against the commonest class of the test words; same words, 10,000 resamplings of words.
Own code on the records reader of co/z370.py (kinds told by the commodity signs, no ties). Writes data/z380_interval.json."""
import os, sys, json, collections, numpy as np
R = os.environ["ATLAS_ROOT"]; src = open(R + "/analysis/co/z370.py").read(); sys.argv = ["x"]; exec(src[:src.index("def prepare(")])
ref = {"hand-made key": "z380_hand", "wide key": "z380_wide"}; out = {}; rng = np.random.default_rng(380)
for kn, G in (("hand-made key", H), ("wide key", W)):
    cl = sorted(set(G.values()))
    for a, b, nm in (("KN", "PY", "KN -> PY"), ("PY", "KN", "PY -> KN")):
        at = {z: {u[0] for x in D if x[0] == z for u in x[3] if u[0] in G} for z in (a, b)}; test = sorted(at[b] - at[a]); sl = collections.defaultdict(collections.Counter); kc = collections.defaultdict(collections.Counter); pr = collections.Counter(); uses = collections.defaultdict(list)
        for di, x in enumerate(D):
            for u in x[3]:
                if u[0] not in G: continue
                if x[0] == a: c = G[u[0]]; pr[c] += 1; kc[c][kind[di]] += 1; sl[c].update(u[1:])
                elif u[0] not in at[a]: uses[u[0]].append((u[1:], kind[di]))
        V = {f for c in sl for f in sl[c]}; n = sum(pr.values())
        def score(w, c): return np.log((pr[c] + 1) / (n + len(cl))) + sum(sum(np.log((sl[c][f] + 1) / (sum(sl[c].values()) + len(V))) for f in fs if f in V) + np.log((kc[c][k] + 1) / (sum(kc[c].values()) + ng)) for fs, k in uses[w])
        hit = np.array([max(cl, key=lambda c: score(w, c)) == G[w] for w in test], float); top = collections.Counter(G[w] for w in test).most_common(1)[0][0]; base = np.array([G[w] == top for w in test], float); J = rng.integers(0, len(test), (10000, len(test))); d = (hit - base)[J].mean(1)
        out[f"{kn} | {nm}"] = dict(words=len(test), right=round(float(hit.mean()), 4), stored=json.load(open(f"{R}/data/{ref[kn]}.json"))[nm]["transfer_slot_genre"], commonest=top, commonest_share=round(float(base.mean()), 4), difference=round(float((hit - base).mean()), 4), ci95=[round(float(q), 4) for q in np.quantile(d, [.025, .975])])
json.dump(out, open(R + "/data/z380_interval.json", "w"), indent=1); print(json.dumps(out, indent=1))
