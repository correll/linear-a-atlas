"""Z306 (data/z306_key.json): SA-RA2 / TE exclusion within hands. PYTHONHASHSEED=0. Run with analysis/ on sys.path."""
import os, re, json, random, collections, aegean
ROOT = os.environ["ATLAS_ROOT"]; rng = random.Random(306); N = 10000; base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0].strip())
T = collections.defaultdict(lambda: dict(n=0, sa=False, te=False, hand=None, fs=None))
for d in aegean.load("lineara"):
    if not (d.id.startswith("HT") and re.match(r"^[A-Z]+\d", d.id)): continue
    t = T[base(d.id)]; toks = [x for x in d.tokens if x.kind.value != "separator"]; t["n"] += len(toks); t["hand"] = d.meta.scribe or t["hand"]; t["fs"] = (d.meta.findspot or t["fs"])
    t["sa"] |= any(x.text == "SA-RA₂" for x in toks); t["te"] |= any(x.text == "TE" and x.kind.value in ("logogram", "word") for x in toks)
T = {k: v for k, v in T.items() if v["n"]}
def wsample(keys, k):
    keys = list(keys); out = set()
    while len(out) < k and len(out) < len(keys):
        c = [x for x in keys if x not in out]; out.add(rng.choices(c, weights=[T[x]["n"] for x in c])[0])
    return out
def test(keys, group):
    keys = list(keys); G = collections.defaultdict(list)
    for k in keys: G[group(k)].append(k)
    sa = {g: sum(T[k]["sa"] for k in v) for g, v in G.items()}; te = {g: sum(T[k]["te"] for k in v) for g, v in G.items()}
    obs = sum(T[k]["sa"] and T[k]["te"] for k in keys); z = 0; tot = 0
    for _ in range(N):
        o = 0
        for g, v in G.items():
            if sa[g] and te[g]: o += len(wsample(v, sa[g]) & wsample(v, te[g]))
        z += o <= obs; tot += o
    return dict(tablets=len(keys), sa_ra2=sum(sa.values()), te=sum(te.values()), shared=obs, groups_with_both=sum(1 for g in G if sa[g] and te[g]), expected_shared=round(tot / N, 2), p_no_more_shared=round((z + 1) / (N + 1), 4))
H = [k for k, v in T.items() if v["hand"]]; HF = [k for k in H if T[k]["fs"]]
res = dict(all_tablets=test(T, lambda k: 0), with_hand_unconstrained=test(H, lambda k: 0), within_hand=test(H, lambda k: T[k]["hand"]), within_hand_and_deposit=test(HF, lambda k: (T[k]["hand"], T[k]["fs"])))
res["by_hand"] = {h: dict(tablets=sum(1 for k in H if T[k]["hand"] == h), sa_ra2=sum(T[k]["sa"] for k in H if T[k]["hand"] == h), te=sum(T[k]["te"] for k in H if T[k]["hand"] == h)) for h in sorted({T[k]["hand"] for k in H}) if any((T[k]["sa"] or T[k]["te"]) for k in H if T[k]["hand"] == h)}
ok = res["within_hand"]["sa_ra2"] >= 8 and res["within_hand"]["te"] >= 8
res["P1"] = dict(holds=res["all_tablets"]["p_no_more_shared"] < 0.05); res["P2"] = dict(testable=ok, holds=ok and res["within_hand"]["p_no_more_shared"] < 0.05)
_p = os.environ.get("OUT") or ROOT + "/data/z306_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
