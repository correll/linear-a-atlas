"""P30 Z19 + Z20 (pre-registered 13:33Z). Typed tablets = Schoep 2002 types in our edition notes.
Z20: layout per tablet from our own transcription (numerals: share equal to 1, share with fractions; commodity signs per
entry; number of numerals as list length); type III vs all other typed tablets, permutation of types (10,000).
Z19: class mix of the known words (Lexicon green/lightgreen kinds) on each type's tablets; chi-square statistic on the
type x kind table, permutation of types over tablets (10,000). Writes data/z19_z20_types.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, random
import numpy as np, aegean
A = json.load(open(ROOT + "/data/annotations.json")); TY = {}
for d, x in A.items():
    m = re.search(r"Schoep 2002 type ([IV]+[ab]?)", json.dumps(x, ensure_ascii=False))
    if m: TY[d] = m.group(1)
LEX = {e["word"]: e for e in json.load(open(ROOT + "/data/lexicon.json"))}
K = {w: e["kind"] for w, e in LEX.items() if e["colour"] in ("green", "lightgreen") and e.get("kind")}
rows = {}
for d in aegean.load("lineara"):
    if d.id not in TY: continue
    T = list(d.tokens); nums = [t.text for t in T if t.kind.value == "numeral"]
    whole = [int(re.sub(r"[^0-9]", "", x)) for x in nums if re.sub(r"[^0-9]", "", x) and "⁄" not in x]
    words = [t.text for t in T if t.kind.value == "word"]; logs = [t for t in T if t.kind.value == "logogram"]
    rows[d.id] = dict(type=TY[d.id], ones=(sum(v == 1 for v in whole) / len(whole)) if whole else np.nan,
                      frac=(sum("⁄" in x for x in nums) / len(nums)) if nums else np.nan, comm_per_word=len(logs) / max(len(words), 1),
                      n_numbers=len(nums), kinds=[K[w] for w in words if w in K])
docs = sorted(rows); types = [rows[d]["type"] for d in docs]; rng = random.Random(20); out = {"typed tablets": len(docs), "types": dict(collections.Counter(types))}
feats = ["ones", "frac", "comm_per_word", "n_numbers"]; X = {f: np.array([rows[d][f] for d in docs], float) for f in feats}
def diff(ty, f):
    m = np.array([t == "III" for t in ty]); x = X[f]; a, b = x[m], x[~m]; return np.nanmean(a) - np.nanmean(b)
z20 = {}
for f in feats:
    obs = diff(types, f); null = []
    for _ in range(10000):
        t = types[:]; rng.shuffle(t); null.append(diff(t, f))
    null = np.array(null); z20[f] = dict(type_III=round(float(np.nanmean(X[f][np.array([t == "III" for t in types])])), 3),
        others=round(float(np.nanmean(X[f][np.array([t != "III" for t in types])])), 3), p_two_sided=round(float((1 + np.sum(np.abs(null) >= abs(obs))) / 10001), 4))
out["Z20 type III vs others"] = z20; print("Z20", z20, flush=True)
kinds = sorted({k for d in docs for k in rows[d]["kinds"]}); tl = sorted(set(types))
def chi(ty):
    M = np.zeros((len(tl), len(kinds)))
    for d, t in zip(docs, ty):
        for k in rows[d]["kinds"]: M[tl.index(t), kinds.index(k)] += 1
    E = M.sum(1, keepdims=True) * M.sum(0, keepdims=True) / M.sum(); m = E > 0
    return float((((M - E) ** 2)[m] / E[m]).sum()), M
obs, M = chi(types); null = []
for _ in range(10000):
    t = types[:]; rng.shuffle(t); null.append(chi(t)[0])
out["Z19 class mix"] = dict(kinds=kinds, types=tl, table=M.astype(int).tolist(), chi2=round(obs, 1), null_95=round(float(np.percentile(null, 95)), 1),
                            p=round((1 + sum(x >= obs for x in null)) / 10001, 4))
print("Z19", out["Z19 class mix"])
json.dump(out, open(ROOT + "/data/z19_z20_types.json", "w"), indent=1, ensure_ascii=False)
