"""Plan P18 L3: an independent check of the evidence store with the Linear B hand-spread rule (L1: persons are written by
more distinct hands per document than terms, at both Linear B sites). Haghia Triada word types on 3+ documents with a
recorded scribe; evidence-store label (data/evidence.json ledger, label_p >= LP) name/person vs other non-name labels.
The evidence store never used scribes. Statistic: mean hand spread of names minus non-names; labels shuffled within
document-count strata, 10,000 times. Also all labelled words regardless of label_p. Writes data/hand_spread_check_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}; L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
wh = collections.defaultdict(dict)
for d in load_lineara():
    o = O.get(d.id, {})
    if o.get("site") != "Haghia Triada" or not o.get("scribe"): continue
    for t in d.tokens:
        if t.kind.value == "word": wh[t.text][d.id] = str(o["scribe"])
NAME = {"name", "person", "place"}
def run(minp):
    rows = [(len(set(v.values())) / len(v), len(v), L[w]["label"] in NAME) for w, v in wh.items() if len(v) >= 3 and w in L and L[w].get("label") and L[w].get("label_p", 0) >= minp]
    if not rows or all(r[2] for r in rows) or not any(r[2] for r in rows): return dict(words=len(rows))
    def d(lab):
        a = [r[0] for r, l in zip(rows, lab) if l]; b = [r[0] for r, l in zip(rows, lab) if not l]; return sum(a) / len(a) - sum(b) / len(b)
    obs = d([r[2] for r in rows]); st = collections.defaultdict(list)
    for i, r in enumerate(rows): st[min(r[1], 6)].append(i)
    rng = random.Random(59); ge = 0
    for _ in range(10000):
        lab = [r[2] for r in rows]
        for idx in st.values():
            Lb = [lab[i] for i in idx]; rng.shuffle(Lb)
            for i, l in zip(idx, Lb): lab[i] = l
        ge += d(lab) >= obs
    return dict(words=len(rows), names=sum(r[2] for r in rows), non_names=sum(not r[2] for r in rows), mean_spread_names=round(sum(r[0] for r in rows if r[2]) / sum(r[2] for r in rows), 3),
                mean_spread_non_names=round(sum(r[0] for r in rows if not r[2]) / sum(not r[2] for r in rows), 3), difference=round(obs, 3), p_names_more_spread=round((ge + 1) / 10001, 4))
out = {"label_p >= 0.8": run(0.8), "any label": run(0.0)}
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/hand_spread_check_la.json", "w"), indent=1)
