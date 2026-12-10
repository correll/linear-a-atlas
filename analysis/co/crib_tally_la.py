"""Plan P23 R37 (pre-registered 06:48Z): on the documents where the 7 recurring crib words stand (data/recurring_entries.json
R35), is there a KU-RO / PO-TO-KU-RO whose value equals the sum of the numbers above it in its section (arith.py
conventions: whole + fraction merged, a section ends at the previous total; full sum and best suffix run both
reported)? Passes if 2+ documents balance with one of the 7 among the summed entries. Writes data/crib_tally_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from corpus_corrections import load_lineara
import arith
R35 = json.load(open(ROOT + "/data/recurring_entries.json"))["R35"]
DOCS = {d for w in R35 for d in R35[w]["documents"]}
out = {}
for d in load_lineara():
    if d.id not in DOCS: continue
    toks = [(t.kind.value, t.text) for t in d.tokens if t.kind.value != "separator"]
    words7 = [w for w in R35 if d.id in R35[w]["documents"]]
    tl = list(arith.totals(toks))
    ent = arith.entries(toks); inspan = []   # is one of the 7 inside the section a total sums (after the previous total, before this one)?
    for i, (k, t, _) in enumerate(ent):
        if k == "word" and t in ("KU-RO", "PO-TO-KU-RO") and i + 1 < len(ent) and ent[i + 1][0] == "num":
            j = max([q for q in range(i) if ent[q][0] == "word" and ent[q][1] in ("KU-RO", "PO-TO-KU-RO")], default=-1)
            inspan.append(any(ent[q][0] == "word" and ent[q][1] in words7 for q in range(j + 1, i)))
    out[d.id] = dict(words=words7, totals=[dict(word=w, value=str(v), section_sum=str(sum(p)) if p else None, balances=bool(p) and sum(p) == v,
                                                suffix_run=arith.suffix_match(v, p), crib_word_in_section=inspan[n]) for n, (w, v, p) in enumerate(tl)] or "no total")
    print(d.id, out[d.id])
bal = [k for k, v in out.items() if isinstance(v["totals"], list) and any(t["balances"] and t["crib_word_in_section"] for t in v["totals"])]
bal_suffix = [k for k, v in out.items() if isinstance(v["totals"], list) and any(t["suffix_run"] and t["crib_word_in_section"] for t in v["totals"])]
res = dict(documents=out, balancing_with_crib_word=bal, suffix_run_with_crib_word=bal_suffix, passes=len(set(bal) | set(bal_suffix)) >= 2)
print("balancing:", bal, "suffix:", bal_suffix, "passes:", res["passes"]); json.dump(res, open(ROOT + "/data/crib_tally_la.json", "w"), indent=1, ensure_ascii=False)
