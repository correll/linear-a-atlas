"""Z316 (key data/z316_key.json): do the rates of the list clue and the unit-list clue transfer between Knossos and
Pylos? Writes data/z316_result.json."""
import os, sys, json, random, collections
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean, re
src = open(ROOT + "/analysis/list_calibration.py").read(); g = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + "/analysis/list_calibration.py"}
exec(src[:src.index("out = {")], g); propagate, GM = g["propagate"], g["GM"]; GT = g["GT"] if os.environ.get("Z316_ALL") else GM   # Z316_ALL=1: list targets with transaction words (Z320, 15 Dec)
def strength(c):
    top, v = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0]; tot = sum(c.values())
    return top, ("1 vote" if v == 1 else "2 votes" if v == 2 else "3+ votes") + (", unanimous" if v == tot else ", mixed")
import unit_lists as U
SW = collections.defaultdict(set)
for d in aegean.load("damos"):
    if d.id[:2] in ("KN", "PY"):
        for t in d.tokens:
            if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text): SW[d.id[:2]].add(t.text)
res = {}; votes = {}
for site in ("KN", "PY"):
    W = sorted(w for w in SW[site] if w in GT); bins = collections.defaultdict(lambda: [0, 0]); V = []
    for s in range(30):
        known = dict(random.Random(s).sample(sorted(GM.items()), 42)); near = propagate("damos", lambda i, site=site: i[:2] == site, known)
        for w in W:
            if w in known or not near.get(w): continue
            top, st = strength(near[w]); ok = top == GT[w]; bins[st][0] += ok; bins[st][1] += 1; V.append((st, ok))
    il, _ = U.scan("damos", lambda i, site=site: i[:2] == site); ul = sorted(w for w in W if w in il and w in GM)
    res[site] = dict(key_words=len(W), list_bins={k: dict(words=n, rate=round(r / n, 3)) for k, (r, n) in sorted(bins.items())}, list_voted=len(V), list_share_right=round(sum(o for _, o in V) / max(len(V), 1), 3),
                     unit_list_words=len(ul), unit_person=round(sum(GM[w] == "person" for w in ul) / max(len(ul), 1), 3), unit_person_or_title=round(sum(GM[w] in ("person", "title") for w in ul) / max(len(ul), 1), 3))
    votes[site] = V; print(site, res[site], flush=True)
tr = {}
for a, b in (("KN", "PY"), ("PY", "KN")):
    rate = {k: v["rate"] for k, v in res[a]["list_bins"].items() if v["words"] >= 30}; use = [(rate[st], ok) for st, ok in votes[b] if st in rate]
    stated = sum(r for r, _ in use) / max(len(use), 1); obs = sum(o for _, o in use) / max(len(use), 1)
    tr[a + " -> " + b] = dict(bins_used=sorted(rate), voted=len(use), dropped=len(votes[b]) - len(use), mean_stated=round(stated, 3), observed=round(obs, 3), gap=round(stated - obs, 3))
ug = round(res["KN"]["unit_person_or_title"] - res["PY"]["unit_person_or_title"], 3); gaps = [abs(v["gap"]) for v in tr.values()] + [abs(ug)]
verdict = "TRANSFERS" if max(gaps) <= 0.10 else "FAILS" if max(gaps) > 0.20 else "PARTLY"
out = dict(test="Z316", sites=res, list_transfer=tr, unit_list_gap_person_or_title=ug, verdict=verdict); print(tr, ug, verdict)
json.dump(out, open(os.environ.get("Z316_OUT", ROOT + "/data/z316_result.json"), "w"), indent=1)
