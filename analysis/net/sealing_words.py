"""Plan P9 R5: are the words written on sealing devices (roundels, nodules) the same people and places as on the
site's tablets? Linear A: word types (2+ signs) on sealing devices at a site, the share also found on that site's
tablets; null: as many word types drawn from all Linear A word types of the same length (NPERM), share found on the
site's tablets. Known-answer control: Thebes, Odos Oidipodos nodules (TH Wu) against the Thebes tablets (TH, other
series), same statistic. Writes data/sealing_words.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections
import numpy as np, aegean
NPERM = int(_os.environ.get("NPERM", 10000)); rng = random.Random(61)
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
ok = lambda w: "-" in w and not re.search(r"[\[\]?⟦⟧•̣]", w)
def words(d): return {t.text for t in d.tokens if t.kind.value == "word" and ok(t.text)}
def test(seal_words, tablet_words, pool):
    S = sorted(seal_words); obs = sum(w in tablet_words for w in S) / max(1, len(S))
    bylen = collections.defaultdict(list)
    for w in pool: bylen[w.count("-")].append(w)
    null = []
    for _ in range(NPERM):
        R = [rng.choice(bylen[w.count("-")]) for w in S]; null.append(sum(w in tablet_words for w in R) / max(1, len(R)))
    null = np.array(null)
    return dict(seal_words=len(S), on_tablets=sum(w in tablet_words for w in S), share=round(obs, 3), null_mean=round(float(null.mean()), 3),
                p=round(float(((null >= obs).sum() + 1) / (NPERM + 1)), 4), shared=[w for w in S if w in tablet_words])
LA = aegean.load("lineara"); pool = sorted({w for d in LA for w in words(d)})
res = {}
for site in ("Haghia Triada", "Khania", "Zakros"):
    sw, tw = set(), set()
    for d in LA:
        o = O.get(d.id, {})
        if o.get("site") != site: continue
        if o.get("group") == "Sealing devices": sw |= words(d)
        elif o.get("object") in ("Tablet", "Page tablet", "Lames (short thin tablet)") or o.get("group") == "Administrative clay": tw |= words(d)
    if sw: res[site] = test(sw, tw, pool)
LB = [d for d in aegean.load("damos") if d.id.startswith("TH")]; lbpool = sorted({w for d in aegean.load("damos") if d.id[:2] in ("KN", "PY", "TH") for w in words(d)})
sw = set().union(*[words(d) for d in LB if d.id.startswith("TH Wu")]); tw = set().union(*[words(d) for d in LB if not d.id.startswith("TH W")])
res["Thebes (Linear B control)"] = test(sw, tw, lbpool)
print(json.dumps(res, ensure_ascii=False, indent=0))
json.dump(res, open(ROOT + "/data/sealing_words.json", "w"), indent=1, ensure_ascii=False)
