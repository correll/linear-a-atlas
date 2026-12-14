"""Z292 (data/z292_key.json): do Linear A word pairs keep their order across tablets? PYTHONHASHSEED=0."""
import os, re, json, random, collections, itertools, aegean
from scipy.stats import binomtest
ROOT = os.environ["ATLAS_ROOT"]; base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0]); SKIP = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
tk = collections.defaultdict(list); site = {}
for d in sorted(aegean.load("lineara"), key=lambda d: d.id): tk[base(d.id)] += [t for t in d.tokens if t.kind.value != "separator"]; site[base(d.id)] = d.meta.site
hand = {base(o["id"]): o["scribe"] for o in json.load(open(ROOT + "/data/objects.json")) if o.get("scribe")}
okw = lambda t: t.kind.value == "word" and len(t.text.split("-")) >= 2 and t.text not in SKIP and not re.search(r"[\[\]?]", t.text)
def seqs(accounts, entries=False, drop_first=False):
    D = {}
    for k, toks in tk.items():
        if any(t.kind.value == "numeral" for t in toks) != accounts: continue
        L = []; first = True
        for i, t in enumerate(toks):
            if not okw(t): continue
            f = first; first = False
            if t.text in L or (drop_first and f): continue
            if entries and not (i + 1 < len(toks) and toks[i + 1].kind.value in ("numeral", "logogram")): continue
            L.append(t.text)
        if len(L) >= 2: D[k] = L
    return D
def pairs(D):
    pd = collections.defaultdict(list)
    for k, L in D.items():
        for x, y in itertools.combinations(sorted(L), 2): pd[(x, y)].append(k)
    return {p: v for p, v in pd.items() if len(v) >= 2}
def stat(pd, pos, scribe=False, detail=None, freq=None):
    ok = n = 0
    for (x, y), ks in pd.items():
        s = {k: pos[k][x] < pos[k][y] for k in ks}
        for k in ks:
            if scribe:
                if k not in hand: continue
                tr = [s[j] for j in ks if hand.get(j) != hand[k]]
            else: tr = [s[j] for j in ks if j != k]
            a = sum(tr); b = len(tr) - a
            if a == b: continue
            h = (a > b) == s[k]; ok += h; n += 1
            if detail is not None and freq[x] != freq[y]: detail.append((h, (freq[x] > freq[y]) == s[k]))
    return ok, n
def run(D, seed, scribe=False, NP=int(os.environ.get("NPERM", 10000))):
    pd = pairs(D); docs = sorted({k for v in pd.values() for k in v}); pos = {k: {w: i for i, w in enumerate(D[k])} for k in docs}
    ok, n = stat(pd, pos, scribe)
    if not n: return dict(pairs=len(pd), agree="0 of 0", share=None, p=None)
    rng = random.Random(seed); null = []
    for _ in range(NP):
        P = {}
        for k in docs:
            L = D[k][:]; rng.shuffle(L); P[k] = {w: i for i, w in enumerate(L)}
        a, b = stat(pd, P, scribe); null.append(a / b if b else 0.0)
    r = ok / n
    return dict(tablets=len(docs), pairs=len(pd), agree=f"{ok} of {n}", share=round(r, 3), null_mean=round(sum(null) / NP, 3), null_95=round(sorted(null)[int(0.95 * NP)], 3), p=round((sum(x >= r for x in null) + 1) / (NP + 1), 4))
A = seqs(True); res = dict(control_no_numerals=run(seqs(False), 292), accounts_all=run(A, 293), accounts_entries=run(seqs(True, entries=True), 294), accounts_no_first=run(seqs(True, drop_first=True), 295), accounts_scribe=run(A, 296, scribe=True))
pd = pairs(A); pos = {k: {w: i for i, w in enumerate(A[k])} for k in A}; freq = collections.Counter(w for L in A.values() for w in L); det = []; stat(pd, pos, detail=det, freq=freq); dis = [h for h, c in det if h != c]
res["rival"] = dict(cases=len(det), learned_right=sum(h for h, c in det), commoner_first_right=sum(c for h, c in det), disagree=len(dis), learned_right_when_disagree=sum(dis), p=round(float(binomtest(sum(dis), len(dis), 0.5, alternative="greater").pvalue), 4) if dis else None)
res["account_pairs"] = sorted([dict(first=x if sum(pos[k][x] < pos[k][y] for k in ks) * 2 >= len(ks) else y, second=y if sum(pos[k][x] < pos[k][y] for k in ks) * 2 >= len(ks) else x, tablets=ks,
                       kept=max(sum(pos[k][x] < pos[k][y] for k in ks), len(ks) - sum(pos[k][x] < pos[k][y] for k in ks)), hands=sorted({hand[k] for k in ks if k in hand}), sites=sorted({site[k] for k in ks})) for (x, y), ks in pd.items()], key=lambda r: (-len(r["tablets"]), r["first"]))
res["P0"] = dict(holds=(res["control_no_numerals"]["p"] or 1) < 0.01); res["P1"] = dict(holds=(res["accounts_all"]["p"] or 1) < 0.01)
res["P2"] = dict(holds=(res["accounts_entries"]["p"] or 1) < 0.05 and (res["accounts_no_first"]["p"] or 1) < 0.05)
s = res["accounts_scribe"]; n = int(s["agree"].split(" of ")[1]); res["P3"] = dict(holds=(s["share"] >= 0.65 and s["p"] < 0.05) if n >= 10 else None); res["P4"] = dict(holds=bool(dis) and res["rival"]["p"] < 0.05)
_p = os.environ.get("OUT") or ROOT + "/data/z292_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps({k: v for k, v in res.items() if k != "account_pairs"}, ensure_ascii=False)); print(len(res["account_pairs"]))
for r in res["account_pairs"][:40]: print(r["first"], "<", r["second"], r["kept"], "of", len(r["tablets"]), r["tablets"], len(r["hands"]), r["sites"])
