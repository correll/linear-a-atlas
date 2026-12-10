"""Plan P24 S1 (drafted 06:50Z). 'Unit list' = a document with 4+ entries (clean word followed by a number, directly or
after one logogram) where every entry's number is exactly 1. Linear B, per site: share of wide-key persons among classed
entries on unit lists minus on other documents with entries, averaged over length strata (2 / 3 / 4+ signs) weighted by
entries; null: the unit-list flag shuffled among the site's documents with classed entries (10,000). Passes if p < 0.01
at both sites with a positive difference. Writes data/unit_lists_s1.json (renamed 10 Dec 11:50Z: this S1 script had overwritten the step-25 co/unit_lists.py and data/unit_lists.json used by co/evidence.py; both restored) (S2/S3 appended when run)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = GOLD if _os.environ.get('HANDONLY') else {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}   # P27 W8
NPERM = int(_os.environ.get("NPERM", 10000))
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def entries(T):
    E = []
    for i, x in enumerate(T[:-1]):
        if x.kind.value != "word" or not clean(x.text): continue
        a = T[i + 1]; b = T[i + 2] if i + 2 < len(T) else None
        if a.kind.value == "numeral": E.append((x.text, a.text))
        elif a.kind.value == "logogram" and b is not None and b.kind.value == "numeral": E.append((x.text, b.text))
    return E
def unit(E): return len(E) >= 4 and all(v == "1" for _, v in E)
out = dict(nperm=NPERM, S1={})
for s in ("KN", "PY"):
    docs = []
    for d in aegean.load("damos"):
        if d.id[:2] != s: continue
        E = entries([x for x in d.tokens if x.kind.value != "separator"])
        C = [(GOLD[w] == "person", min(len(w.split("-")), 4)) for w, _ in E if w in GOLD]
        if C: docs.append((unit(E), C))
    def stat(F):
        num = tot = 0.0
        for L in (2, 3, 4):
            a = [p for f, (_, C) in zip(F, docs) for p, l in C if l == L and f]; b = [p for f, (_, C) in zip(F, docs) for p, l in C if l == L and not f]
            if a and b: n = len(a) + len(b); num += n * (sum(a) / len(a) - sum(b) / len(b)); tot += n
        return num / tot if tot else 0.0
    F = [f for f, _ in docs]; obs = stat(F); rng = random.Random(24); ge = 0
    for _ in range(NPERM):
        G = F[:]; rng.shuffle(G); ge += stat(G) >= obs
    u = [p for f, C in docs if f for p, _ in C]; o = [p for f, C in docs if not f for p, _ in C]
    out["S1"][s] = dict(unit_lists=sum(F), documents=len(docs), person_share_unit=round(sum(u) / max(1, len(u)), 3), entries_unit=len(u),
                        person_share_other=round(sum(o) / max(1, len(o)), 3), stratified_difference=round(obs, 3), p=round((ge + 1) / (NPERM + 1), 4))
    print(s, out["S1"][s], flush=True)
out["S1_passes"] = all(r["p"] < 0.01 and r["stratified_difference"] > 0 for r in out["S1"].values())
print("S1 passes:", out["S1_passes"])
json.dump(out, open(ROOT + "/data/unit_lists_s1" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1)
