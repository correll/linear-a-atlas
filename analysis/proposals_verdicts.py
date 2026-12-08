"""Per-proposal verdicts from the test bench (owner's to-do A). For every row of data/proposals.json, the fit of its
prediction on the word's own uses, the mean fit of the 30 words closest in frequency, and the word's rank among them
(rank_p). Verdict: 'fits better than 95% of similar words' (rank_p < 0.05), 'fits' (above the mean), 'does not fit'
(at or below), 'too rare to judge' (one use), 'untestable', 'not in the corpus'. Formula words are judged by findspot,
which is how they were identified, so their fit is not evidence. Writes data/proposals_verdicts.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections
P = json.load(open(ROOT + "/data/proposals.json")); B = json.load(open(ROOT + "/data/vocab_bench.json"))["vocabularies"]
E = {}
for v in B.values():
    for e in v["entries"]: E[(e["word"], e["cat"])] = e
rows = []
for p in P:
    e = E.get((p["word"], p["cat"]))
    if p["cat"] == "untestable": v = "untestable"
    elif e is None: v = "not in the corpus"
    elif e["uses"] < 2: v = "too rare to judge"
    elif e["rank_p"] < 0.05: v = "fits better than 95% of similar words"
    elif e["fit"] > e["bin_mean"]: v = "fits"
    else: v = "does not fit"
    rows.append(dict(p, verdict=v, **({k: e[k] for k in ("fit", "bin_mean", "rank_p", "uses")} if e else {})))
summ = collections.defaultdict(collections.Counter)
for r in rows: summ[r["basis"]][r["verdict"]] += 1
src = collections.defaultdict(collections.Counter)
for r in rows: src[r["source"].split(",")[0].split(";")[0].split(" 19")[0].split(" 20")[0]][r["verdict"]] += 1
out = dict(proposals=len(rows), by_basis={k: dict(v) for k, v in summ.items()}, by_source={k: dict(v) for k, v in src.items()}, rows=rows)
json.dump(out, open(ROOT + "/data/proposals_verdicts.json", "w"), indent=1, ensure_ascii=False)
for k, v in out["by_basis"].items(): print(k, v)
for k, v in out["by_source"].items(): print("  ", k, v)
print("does not fit:", [(r["word"], r["gloss"][:30], r["source"][:20]) for r in rows if r["verdict"] == "does not fit"])
