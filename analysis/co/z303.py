"""Z303 (data/z303_key.json): word order on texts without numerals that are not stone vessels. PYTHONHASHSEED=0. Run with analysis/ on sys.path."""
import os, re, json, collections, itertools
ROOT = os.environ["ATLAS_ROOT"]; os.environ["OUT"] = os.environ.get("Z292_OUT", "/dev/null"); os.environ["NPERM"] = "10"
src = open(ROOT + "/analysis/co/z292.py").read(); g = {"__name__": "z"}; exec(compile(src[:src.index("A = seqs(True)")], "z292", "exec"), g)
seqs, pairs, stat, tk = g["seqs"], g["pairs"], g["stat"], g["tk"]; import random
za = lambda k: re.search(r"Za\s*\d", k) is not None
N = seqs(False); A = seqs(True); other = {k for k in N if not za(k)}
pd = {p: ks for p, ks in pairs(N).items() if any(k in other for k in ks)}
pos = {k: {w: i for i, w in enumerate(N[k])} for k in N}; ok, n = stat(pd, pos)
res = dict(texts_without_numerals=len(N), stone_vessel=len(N) - len(other), other=len(other), other_ids=sorted(other), pairs=len(pd), agree=f"{ok} of {n}",
           pair_list=[dict(words=list(p), texts=ks) for p, ks in sorted(pd.items())])
if n >= 5:
    rng = random.Random(303); ge = 0
    for _ in range(10000):
        P = {}
        for k in N:
            L = N[k][:]; rng.shuffle(L); P[k] = {w: i for i, w in enumerate(L)}
        a, b = stat(pd, P); ge += (a / b if b else 0) >= ok / n
    res["p"] = round((ge + 1) / 10001, 4)
# words (not pairs) shared by 'other' texts with anything else
inv = collections.defaultdict(set)
for k, toks in tk.items():
    for t in toks:
        if g["okw"](t): inv[t.text].add(k)
res["other_shared_words"] = {w: sorted(ks) for w, ks in sorted(inv.items()) if len(ks) >= 2 and ks & other}
mix = {}
for k in other:
    for j, L in A.items():
        sh = [w for w in N[k] if w in L]
        if len(sh) >= 2: mix[f"{k} / {j}"] = sh
res["pairs_with_accounts"] = mix
res["P1"] = dict(holds=n >= 5); res["P2"] = dict(holds=n >= 5 and res.get("p", 1) < 0.05)
_p = os.environ.get("OUT303") or ROOT + "/data/z303_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
