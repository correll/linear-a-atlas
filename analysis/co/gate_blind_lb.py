"""Gate G2 for the evidence store: the same combination, blind, on Linear B. 55 random words of the key play the
anchors (as Linear A has 55); every other key word gets its evidence from the factors the store uses that can be
computed on Linear B the same way — list neighbours (hit rate by number of votes, table from list_calibration),
unit lists (72% person), frequency (6+ tablets: 14% person) — combined with the store's formula on a flat prior.
'Person' counts as right for a personal name or a title/occupation (the store's 'person' includes designations).
Checked: accuracy of the winning kind by probability bin (is 80%+ right four times in five?), over 30 draws.
The usage ensemble is not included (its calibration is step 14). Writes data/gate_blind_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random, re, sys, math
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
import unit_lists as UL
KINDS = ["person", "place", "transaction", "religious", "other"]
def k5(k): return "person" if k in ("person", "title") else k if k in ("place", "transaction", "religious") else "other"
if __name__ == "__main__":
    SITES = tuple(_os.environ.get("G2_SITES", "KN,PY").split(","))   # G2_SITES=KN: the name-heavy Knossos-only variant
    keep = lambda i: i[:2] in SITES; K = {w: k5(k) for w, k in {**SERIES_GOLD, **GOLD}.items()}
    docs = []; tabs = collections.defaultdict(set)
    for d in aegean.load("damos"):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]; E = []
        for i, t in enumerate(T[:-1]):
            if t.kind.value == "word" and "-" in t.text:
                tabs[t.text].add(re.sub(r"[a-e]$", "", d.id.split("+")[0]))
                a = T[i + 1]; b = T[i + 2] if i + 2 < len(T) else None
                if a.kind.value == "numeral" or (a.kind.value == "logogram" and b is not None and b.kind.value == "numeral"): E.append(t.text)
        if len(E) >= 2: docs.append(E)
    il, _ = UL.scan("damos", keep); LC = json.load(open(ROOT + "/data/list_calibration_certain.json"))["Linear B, 42 known neighbours (30 draws)"]
    def strength(c):
        top, v = c.most_common(1)[0]; tot = sum(c.values())
        return top, ("1 vote" if v == 1 else "2 votes" if v == 2 else "3+ votes") + (", unanimous" if v == tot else ", mixed")
    rows = []; gold = sorted(K)
    for s in range(30):
        anc = {w: K[w] for w in random.Random(s).sample(gold, 55)}; near = collections.defaultdict(collections.Counter)
        for E in docs:
            for w in E:
                for v in E:
                    if v != w and v in anc and anc[v] != "transaction": near[w][anc[v]] += 1
        for w in gold:
            if w in anc: continue
            ev = []
            if near.get(w):
                top, st = strength(near[w]); h = LC.get(st, {}).get("accuracy")
                if h: ev.append((top, h))
            if w in il: ev.append(("person", 0.72))
            if len(tabs[w]) >= 6: ev.append(("person", 0.14))
            if not ev: continue
            ll = {k: 0.0 for k in KINDS}
            for kk, h in ev:
                h = min(max(h, .01), .99)
                for k in KINDS: ll[k] += math.log2(h if k == kk else (1 - h) / 4)
            m = max(ll.values()); p = {k: 2 ** (v - m) for k, v in ll.items()}; z = sum(p.values()); best = max(p, key=p.get)
            rows.append((p[best] / z, best == K[w], len(ev)))
    R = np.array(rows, float); out = {"words_judged_per_draw": round(len(R) / 30, 1), "accuracy": round(float(R[:, 1].mean()), 3), "bins": {}}
    for lo, hi in ((0, .5), (.5, .7), (.7, .8), (.8, .9), (.9, 1.01)):
        m = (R[:, 0] >= lo) & (R[:, 0] < hi)
        if m.any(): out["bins"][f"{lo}-{min(hi, 1)}"] = dict(share=round(float(m.mean()), 3), mean_probability=round(float(R[m, 0].mean()), 3), accuracy=round(float(R[m, 1].mean()), 3))
    print(out)
    json.dump(out, open(ROOT + "/data/gate_blind_lb" + ("" if SITES == ("KN", "PY") else "_" + "_".join(SITES).lower()) + ".json", "w"), indent=1)
# The rates read here are those measured with certain known words (data/*_certain.json), because this test draws certain known words (Z352).
