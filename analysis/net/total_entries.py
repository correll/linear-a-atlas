"""Arithmetic anchors (opportunity item 6): on Linear A documents whose KU-RO total checks (data/totals_solve.json,
'agrees'), the words that carry the summed numbers are entries of one list, so the arithmetic fixes their role. What
kind of word is such an entry? Linear B answer key: on Knossos and Pylos documents with a total word (to-so, to-sa,
to-so-de, to-sa-de), words followed straight by a number before the total, scored with the gold kinds of
analysis/lb_gold.py (persons, places, goods...). Linear A: the same entry words before checked totals, with the kind
the evidence ledger (data/evidence.json) already gives them, to count how many are new anchors and whether the ledger
agrees with what the Linear B key predicts. Writes data/total_entries.json."""
import os, sys, re, json, collections
import aegean
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
from corpus_corrections import load_lineara
KB = {**SERIES_GOLD, **GOLD}
def entries_before_total(tokens, is_total):
    T = [t for t in tokens if t.kind.value != "separator"]; out = []; run = []
    for i, t in enumerate(T):
        if t.kind.value == "word" and is_total(t.text):
            out.append(list(run)); run = []
        elif t.kind.value == "word" and i + 1 < len(T) and T[i + 1].kind.value == "numeral":
            run.append(t.text)
    return out
# Linear B key
LBT = {"to-so", "to-sa", "to-so-de", "to-sa-de"}
kinds = collections.Counter(); seen = 0
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    for run in entries_before_total(d.tokens, lambda w: w in LBT):
        for w in run:
            seen += 1
            if w in KB: kinds[KB[w]] += 1
kn = sum(kinds.values())
lb = dict(entry_tokens=seen, with_gold_kind=kn, kinds={k: round(v / kn, 3) for k, v in kinds.most_common()}, name_share=round((kinds["person"] + kinds["place"]) / kn, 3) if kn else None)
# Linear A: documents whose total agrees
TS = json.load(open(ROOT + "/data/totals_solve.json"))["totals"]
ok_docs = {t["doc"] for t in TS if t["best_rule"] == "agrees" or t["any_rule"]}
L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
words = collections.Counter(); docs_used = set()
for d in load_lineara():
    if d.id not in ok_docs: continue
    for run in entries_before_total(d.tokens, lambda w: w.upper() in ("KU-RO", "PO-TO-KU-RO")):
        for w in run:
            w = w.upper()
            if w in ("KU-RO", "PO-TO-KU-RO", "KI-RO") or "[" in w: continue
            words[w] += 1; docs_used.add(d.id)
lk = collections.Counter(); new = []
for w in words:
    k = (L.get(w) or {}).get("kind"); p = (L.get(w) or {}).get("label_p")
    lk[k or "none"] += 1
    if not k or (p is not None and p < 0.8): new.append(w)
la = dict(documents_checked=sorted(docs_used), entry_types=len(words), ledger_kinds=dict(lk.most_common()),
          not_yet_anchored_at_80=len(new), not_yet_anchored=sorted(new))
res = dict(linear_b_key=lb, linear_a=la)
print(json.dumps(res, indent=0, ensure_ascii=False)[:3000])
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/total_entries.json", "w"), indent=1, ensure_ascii=False)
