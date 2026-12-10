"""Plan P25 U14 (pre-registered 08:05Z): Linear B persons (wide key) that appear in amount lists (U10 definition: documents with
3+ entries word + commodity logogram + number, people signs excluded): share recurring on 2+ documents with varying
numbers (over all their numbered uses), per site, against all Linear B persons with a numbered use. Compared with the
Linear A cribs' 7 of 27. Writes data/u14_amount_persons_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
sys.path.insert(0, ROOT + "/analysis"); import aegean
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = GOLD if _os.environ.get('HANDONLY') else {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}   # P27 W8
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
out = {}
for site in ("KN", "PY"):
    V = collections.defaultdict(set); D = collections.defaultdict(set); inamt = set()
    for d in aegean.load("damos"):
        if d.id[:2] != site: continue
        T = [x for x in d.tokens if x.kind.value != "separator"]
        E = [i for i in range(len(T) - 2) if T[i].kind.value == "word" and clean(T[i].text) and T[i + 1].kind.value == "logogram" and not re.match(r"(VIR|MUL)", T[i + 1].text) and T[i + 2].kind.value == "numeral"]
        if len(E) >= 3: inamt |= {T[i].text for i in E}
        for i, x in enumerate(T):
            if x.kind.value != "word" or not clean(x.text): continue
            a = T[i + 1] if i + 1 < len(T) else None; b = T[i + 2] if i + 2 < len(T) else None
            v = a.text if a is not None and a.kind.value == "numeral" else b.text if (a is not None and a.kind.value == "logogram" and b is not None and b.kind.value == "numeral") else None
            if v is not None: V[x.text].add(v); D[x.text].add(d.id)
    rec = lambda w: len(D[w]) >= 2 and len(V[w]) > 1
    amt = [w for w in inamt if GOLD.get(w) == "person"]; allp = [w for w in V if GOLD.get(w) == "person"]
    out[site] = dict(amount_list_persons=len(amt), recurring_varying=sum(map(rec, amt)), share=round(sum(map(rec, amt)) / max(1, len(amt)), 3),
                     all_persons=len(allp), all_share=round(sum(map(rec, allp)) / max(1, len(allp)), 3), examples=[w for w in amt if rec(w)][:10])
    print(site, out[site])
out["linear_a_cribs"] = "7 of 27 (0.26)"; json.dump(out, open(ROOT + "/data/u14_amount_persons_lb" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1)
