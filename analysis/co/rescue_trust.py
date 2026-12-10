"""Plan P19 M2: which scribe rescues of 'other' documents can be trusted? For each rescued document (co/rescue_other.py
rule S): dominance = share of the scribe's non-'other' documents in the rescued genre; numerals = the document has a
number; size = words + logograms. Accuracy by dominance bin x numerals, chosen on Knossos; the best cell with >= 20
documents and accuracy >= 0.6 becomes the rule, checked on Pylos (no tuning there), then applied to Haghia Triada.
Writes data/rescue_trust.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis/co")
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as SLB
import aegean
from corpus_corrections import load_lineara
def build_lb(site):
    D = []
    for d in aegean.load("damos"):
        if not d.id.startswith(site + " "): continue
        t = SLB.truth(d.id)
        if not t: continue
        D.append(dict(truth=t, sig=SLB.guess(d), scribe=str(d.meta.scribe) if getattr(d.meta, "scribe", None) else None, num=any(x.kind.value == "numeral" for x in d.tokens)))
    return D
def rescues(D):
    grp = collections.defaultdict(list)
    for i, x in enumerate(D):
        if x["scribe"]: grp[x["scribe"]].append(i)
    out = []
    for i, x in enumerate(D):
        if x["sig"] != "other" or not x["scribe"]: continue
        c = collections.Counter(D[j]["sig"] for j in grp[x["scribe"]] if j != i and D[j]["sig"] != "other")
        if sum(c.values()) >= 2:
            g, n = c.most_common(1)[0]; out.append((i, g, n / sum(c.values()), x["num"]))
    return out
dbin = lambda v: "1.0" if v >= 0.999 else "0.75-1" if v >= 0.75 else "0.5-0.75" if v >= 0.5 else "<0.5"
def table(D, R):
    t = collections.defaultdict(lambda: [0, 0])
    for i, g, dom, num in R:
        k = (dbin(dom), num); t[k][0] += 1; t[k][1] += D[i]["truth"] == g
    return {f"dominance {a}, numerals {b}": dict(n=n, accuracy=round(h / n, 3)) for (a, b), (n, h) in sorted(t.items())}
KN = build_lb("KN"); PY = build_lb("PY"); RK = rescues(KN); RP = rescues(PY)
tk = table(KN, RK); tp = table(PY, RP)
best = max((k for k, v in tk.items() if v["n"] >= 20 and v["accuracy"] >= 0.6), key=lambda k: tk[k]["accuracy"], default=None)
out = dict(knossos=tk, pylos=tp, rule=best, rule_on_pylos=tp.get(best))
if best:
    G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
    LA = []
    for d in load_lineara():
        if d.id in G:
            LA.append(dict(id=d.id, sig=G[d.id]["guessed"], scribe=O.get(d.id, {}).get("scribe"), num=any(x.kind.value == "numeral" for x in d.tokens)))
    RL = rescues(LA); out["linear_a"] = {LA[i]["id"]: g for i, g, dom, num in RL if f"dominance {dbin(dom)}, numerals {num}" == best}
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/rescue_trust.json", "w"), indent=1)
