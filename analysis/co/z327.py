"""Z327 (key data/z327_key.json): the sampling error of the measured rates carried through the ledger.
Reads the repository (ATLAS_ROOT), writes only data/z327_result.json."""
import os, sys, json, io, contextlib, collections
import numpy as np
from scipy.stats import beta
ROOT = os.environ["ATLAS_ROOT"]; J = lambda n: json.load(open(f"{ROOT}/data/{n}.json")); N = 20000   # registered with 2,000; raised on 15 Dec because 27 words sit within one point of the 0.95 line in the second variant
SRC = open(ROOT + "/analysis/co/evidence.py").read(); a, b = SRC.index("led = {}\n"), SRC.index("FINE = {w: x for w, x in led.items()")
G = {"__name__": "x", "__file__": ROOT + "/analysis/co/evidence.py"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(SRC[:a], "evidence", "exec"), G)
S = SRC[a:b]
def sub(x, y, c=1):
    global S; assert S.count(x) == c, (S.count(x), x); S = S.replace(x, y)
sub("for w in n:", "for w in RW:"); S = S.replace(" in rows", " in RW[w]")
sub('h = min(max(h, .01), .99); used[r["kind"]]', 'h = PERT(w, r, h, "fine"); h = min(max(h, .01), .99); used[r["kind"]]')
sub('        h = min(max(h, .01), .99)\n        for c2 in cl', '        h = PERT(w, r, h, "class"); h = min(max(h, .01), .99)\n        for c2 in cl')
CODE = compile(S, "ledger", "exec")
RW = collections.defaultdict(list); [RW[r["word"]].append(r) for r in G["rows"]]; G["RW"] = RW = dict(RW)
# distinct words behind each rate
xe, xc, es = J("x2e_fine_outside"), J("x2c_list_outside"), J("entry_slot"); L = collections.Counter()
for k, v in xe.items():
    if " | round 1 " in k: s, t = k.split(" | round 1 "); L[(s, t)] = v["words"]
G3 = {"__name__": "x"}; sys.argv = ["z326", "none"]; Z6 = open(ROOT + "/analysis/co/z326.py").read()
with contextlib.redirect_stdout(io.StringIO()): exec(compile(Z6[:Z6.index('\nif sys.argv[1] == "A":') + 1], "z326", "exec"), G3); _R = G3["cases"]()
UW = collections.defaultdict(set); [UW[G3["rng_of"](r[1])].add(r[0]) for r in _R]; BINS = G3["KC"].BINS
EN = {"unit list": 41, "findspot": len(G["rl"]), "people count": J("people_counts_handkey")["Linear B, word + man/woman sign + number"]["counted 2 or more"]["key_words"], "derivation": J("derivation_pairs")["Linear B"]["gold_bases"],
      "frequency": J("frequency_prior")["Linear B"]["6-9"]["words"] - J("frequency_prior")["Linear B"]["6-9"]["unlabelled"]}
assert J("unit_lists_step25_handkey")["Linear B"]["in_unit_lists"]["words"] == 41
_nm = J("z351_result"); NMQ = {round(g["rate"], 3): q for q, g in _nm["groups"].items() if "rate" in g}   # a name match: size of the Beta distribution whose spread is that of the measured 95% interval (Z351)
NMN = {q: max(2, round(g["rate"] * (1 - g["rate"]) / ((g["rate_95"][1] - g["rate_95"][0]) / 3.92) ** 2 - 1)) for q, g in _nm["groups"].items() if q in _nm["anchors"]}
def cell(w, r):
    f = r["factor"]; fs = {x["factor"] for x in RW[w]}
    if r["assumed"]: return None
    if f == "name match": q = NMQ[r["hit_rate"]]; return (f, q), NMN[q]
    if f == "list": t = r["value"]; i = "unit list" in fs; return (f, t, "in unit list" if i else "outside"), (L[("outside", t)] + (L[("inside", t)] if i else 0))
    if f == "usage": i = G3["rng_of"](r["value"]); return (f, i), len(UW[i])
    if f == "unit list": return (f, "with list" if "list" in fs else "alone"), EN[f]
    if f == "entry slot": i = "6 or more" in r["value"]; return (f, i), J("x2d_entry_outside")["no list vote, no unit list"]["words"] if i else es["Linear B by longest list"]["5"]["key_words"]
    return (f,), EN[f]
CL = {}
for w in RW:
    for r in RW[w]:
        if r["hit_rate"] is not None:
            c = cell(w, r)
            if c: CL[c[0]] = c[1]
            r["_c"] = c[0] if c else None
assert all(v > 1 for v in CL.values()), CL
def run(): exec(CODE, G); return G["led"]
SEEN = collections.defaultdict(set)
def base(w, r, h, lev):
    if r["_c"]: SEEN[(r["_c"], lev)].add(round(min(max(h, .01), .99), 4))
    return h
G["PERT"] = base; led0 = json.loads(json.dumps(run())); ST = J("evidence")["ledger"]; assert led0 == ST, "the pass without draws must reproduce the ledger"
at = {w: x["label"] for w, x in led0.items() if x["label_p"] >= .8}; meas = {w for w in at if any(r.get("_c") for r in RW[w] if r["hit_rate"] is not None)}
cells = sorted(CL, key=str); out = dict(test="Z327", draws=N, reproduces_ledger=True, at80=len(at), with_a_measured_rate=len(meas), cells=[dict(cell=" | ".join(map(str, c)), words_behind=CL[c], rates={l: sorted(SEEN[(c, l)]) for l in ("fine", "class") if SEEN[(c, l)]}, used_by=sum(any(r.get("_c") == c for r in RW[w]) for w in RW)) for c in cells])
def sim(div):
    g = np.random.default_rng(327); cnt = []; hit = collections.Counter(); anyh = collections.Counter(); sm = collections.Counter()
    for _ in range(N):
        U = dict(zip(cells, g.random(len(cells)))); memo = {}
        def pert(w, r, h, lev):
            c = r["_c"]
            if not c: return h
            k = (c, h)
            if k not in memo: m = min(max(h, .01), .99); q = CL[c] / div; memo[k] = float(beta.ppf(U[c], m * q, (1 - m) * q))
            return memo[k]
        G["PERT"] = pert; led = run(); k = 0
        for w, x in led.items():
            sm[w] += x["label_p"]
            if x["label_p"] >= .8: k += 1; anyh[w] += 1; hit[w] += x["label"] == at.get(w)
        cnt.append(k)
    sh = {w: hit[w] / N for w in at}; firm = [w for w in at if sh[w] >= .95]; q = np.quantile(cnt, [.025, .25, .5, .75, .975])
    return dict(count=dict(zip(("q025", "q25", "median", "q75", "q975"), map(float, q))), firm=len(firm), firm_with_a_measured_rate=len(set(firm) & meas), at_least_half=sum(v >= .5 for v in sh.values()), at_least_090=sum(v >= .9 for v in sh.values()), firm_by_label=dict(collections.Counter(at[w] for w in firm)),
                outside_in_half_of_draws=sorted(w for w in anyh if w not in at and anyh[w] >= N / 2), share_of_draws={w: round(v, 3) for w, v in sorted(sh.items(), key=lambda t: -t[1])})
out["main"] = sim(1); out["half_the_words"] = sim(2); json.dump(out, open(ROOT + "/data/z327_result.json", "w"), indent=1, ensure_ascii=False)
for k in ("main", "half_the_words"): print(k, {a: b for a, b in out[k].items() if a != "share_of_draws"})
print(out["at80"], out["with_a_measured_rate"]); [print(c) for c in out["cells"]]
