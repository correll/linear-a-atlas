"""Plan P25 U15 (pre-registered 08:05Z): Linear A list-layout documents (3+ words, half or more of word uses followed
directly by a number) that contain a crib-person entry vs those that do not: share carrying a ration commodity logogram
(GRA, VIN, OLE, NI, CYP families, matched on the logogram's first element), Fisher one-sided (crib-bearing more).
Writes data/u15_crib_commodities_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
from scipy.stats import fisher_exact
cribs = {w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person"}
RATION = ("GRA", "VIN", "OLE", "NI", "CYP")
t = {"crib": [0, 0], "other": [0, 0]}; logos = {"crib": collections.Counter(), "other": collections.Counter()}; docs = {"crib": [], "other": []}
for d in load_lineara():
    T = [x for x in d.tokens if x.kind.value != "separator"]; wi = [i for i, x in enumerate(T) if x.kind.value == "word"]
    if not (len(wi) >= 3 and sum(1 for i in wi if i + 1 < len(T) and T[i + 1].kind.value == "numeral") >= len(wi) / 2): continue
    k = "crib" if any(T[i].text in cribs for i in wi) else "other"
    L = {re.split(r"[+:;\[]", x.text)[0] for x in T if x.kind.value == "logogram"}
    r = any(l in RATION for l in L); t[k][0 if r else 1] += 1; logos[k].update(L); docs[k].append(d.id)
p = fisher_exact([t["crib"], t["other"]], alternative="greater").pvalue
out = dict(crib_docs_ration_vs_not=t["crib"], other_docs_ration_vs_not=t["other"], p=round(float(p), 4),
           crib_logograms=dict(logos["crib"].most_common(12)), other_logograms=dict(logos["other"].most_common(12)), crib_docs=docs["crib"])
print(json.dumps(out, ensure_ascii=False)); json.dump(out, open(ROOT + "/data/u15_crib_commodities_la.json", "w"), indent=1, ensure_ascii=False)
