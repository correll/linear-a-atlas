"""Z273 (data/z273_key.json): series of Knossos tablets carrying the -ro partners vs other -RO words."""
import os, sys, json, re, collections
from scipy.stats import fisher_exact
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis")
import aegean
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
K = {**SERIES_GOLD, **GOLD}
SY = re.compile(r"^[A-Z]*[AEIOU]$"); PART = {"A-RA-NA-RO", "A-TI-RO", "DI-DE-RO", "KA-SA-RO", "KA-TA-RO", "PA-JA-RO", "QA-QA-RO"}
docs = collections.defaultdict(set)
for d in aegean.load("damos"):
    p = d.id.split()
    if p[0] != "KN" or len(p) < 2: continue
    for w in d.words:
        if re.search(r"[\[\]?]", w.text): continue
        t = w.text.upper().split("-")
        if 3 <= len(t) <= 4 and t[-1] == "RO" and all(SY.match(x) for x in t): docs["-".join(t)].add(d.id)
ser = lambda i: i.split()[1][0]
people = lambda w: any(ser(i) in "ABDV" for i in docs[w])
a = sum(people(w) for w in PART if w in docs); b = sum(1 for w in PART if w in docs) - a
oth = [w for w in docs if w not in PART]; c = sum(people(w) for w in oth); d_ = len(oth) - c
p = fisher_exact([[a, b], [c, d_]], alternative="greater")[1]
res = dict(partners_found=a + b, partners_people=a, others=len(oth), others_people=c, others_share=round(c / len(oth), 3), fisher_p=round(float(p), 4),
           partners={w: dict(tablets=sorted(docs[w])[:8], n=len(docs[w]), key=K.get(w.lower())) for w in sorted(PART)}, P1=dict(holds=bool(p < 0.05)))
json.dump(res, open(ROOT + "/data/z273_result.json", "w"), indent=1, ensure_ascii=False, default=str); print(json.dumps(res, indent=1, ensure_ascii=False, default=str))
