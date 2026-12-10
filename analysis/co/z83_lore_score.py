"""Z83 (pre-registered 16:1xZ): one combined lore score per candidate pair (strands: Bronze Age attestation, borrowed
into Mycenaean, staple or measure domain, exact rather than stem + 1 match; 'travelling culture word' is constant here).
Outcome: context fit (partner on a document with the entry's predicted signs). Statistic: fit share in the top third
minus the bottom third of pairs ranked by score (ties broken at random, averaged over 200 tie-breaks). Null: scores
permuted across pairs (10,000). Writes data/z83_lore_score.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections, re, aegean
L = {e["id"]: e for e in json.load(open(ROOT + "/data/lore_fabric.json"))["entries"]}
ST = {"grain", "wine", "vessel", "measure", "spice", "fig"}
logs = collections.defaultdict(set)
for d in aegean.load("lineara"):
    lg = {t.text for t in d.tokens if t.kind.value == "logogram"}
    lg |= {p for t in d.tokens if t.kind.value == "word" for p in re.split(r"[-+]", t.text) if p in ("VIN", "GRA", "OLE", "OLIV", "TELA", "CYP", "AROM")}
    lg = {re.split(r"[+ ]", x)[0] for x in lg}
    for t in d.tokens:
        if t.kind.value == "word": logs[t.text] |= lg
T = _os.environ.get("TAG", "")   # Z84: TAG=_v1_v2 reads the v1 + v2 lore runs
EX = json.load(open(ROOT + f"/data/z74_lore{T}.json"))["Z74"]["partners"]; PF = json.load(open(ROOT + f"/data/z74_lore_prefix{T}.json"))["Z74"]["partners"]
pairs = []
for i, ws in PF.items():
    e = L[i]
    if not e["la_signs"]: continue
    for w in ws:
        sc = (e["period"] == "bronze") + bool(e["myc"]) + (e["domain"] in ST) - (0 if w in EX.get(i, []) else 0.5)
        pairs.append(dict(entry=i, word=w, score=sc, fit=bool(logs[w] & set(e["la_signs"]))))
rng = random.Random(83)
def stat(S, F):
    out = []
    for _ in range(200):
        idx = sorted(range(len(S)), key=lambda k: (S[k], rng.random()), reverse=True); t = len(S) // 3
        out.append(sum(F[k] for k in idx[:t]) / t - sum(F[k] for k in idx[-t:]) / t)
    return sum(out) / len(out)
S = [p["score"] for p in pairs]; F = [p["fit"] for p in pairs]; obs = stat(S, F); null = []
for _ in range(int(_os.environ.get("NPERM", 2000))):
    S2 = S[:]; rng.shuffle(S2); null.append(stat(S2, F))
p = (1 + sum(x >= obs for x in null)) / (1 + len(null))
out = dict(pairs=sorted(pairs, key=lambda x: -x["score"]), n=len(pairs), stat=round(obs, 3), null_mean=round(sum(null) / len(null), 3), p=round(p, 4), nperm=len(null))
json.dump(out, open(ROOT + f"/data/z83_lore_score{T}.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in out.items() if k != "pairs"}); [print(x) for x in out["pairs"]]
