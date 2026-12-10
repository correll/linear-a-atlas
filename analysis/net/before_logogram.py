"""Plan P8 Q4 (Hrozný: logograms as anchors). A word standing directly before a commodity sign can name the receiver
or giver (a name, a place, a title) or describe the goods (a qualifier, a kind of the goods). Linear B gives the rule:
for keyed words that stand before logograms 2+ times, how concentrated are they on one logogram (share of their most
frequent logogram family)? Qualifiers and goods words should stick to one commodity; persons and places spread over
several. Gate (Linear B, leave-one-out over words): a threshold on concentration chosen on the other words, accuracy
for 'describes the goods' vs 'names a party'. Then Linear A words before logograms 2+ times are placed by the same
rule. Writes data/before_logogram.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD, RARE_OTHER
K = {**SERIES_GOLD, **RARE_OTHER, **GOLD}
GOODS = {"qualifier", "goods", "function"}; PARTY = {"person", "title", "place"}
ok = lambda w: "-" in w and not re.search(r"[\[\]?⟦⟧•̣]", w)
fam = lambda t: re.split(r"[+:;]", t.upper())[0]
def scan(docs):
    C = collections.defaultdict(collections.Counter)
    for d in docs:
        T = [t for t in d.tokens if t.kind.value not in ("separator", "unknown")]
        for i in range(len(T) - 1):
            if T[i].kind.value == "word" and ok(T[i].text) and T[i + 1].kind.value == "logogram": C[T[i].text][fam(T[i + 1].text)] += 1
    return C
LB = scan([d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")])
rows = [(w, max(c.values()) / sum(c.values()), sum(c.values()), "goods" if K[w] in GOODS else "party") for w, c in LB.items() if sum(c.values()) >= 2 and w in K and (K[w] in GOODS or K[w] in PARTY)]
conc = np.array([r[1] for r in rows]); lab = np.array([r[3] for r in rows])
def best_thr(c, l):
    cand = sorted(set(c)); best = (0, 1.0)
    for t in cand:
        acc = np.mean(np.where(c >= t, "goods", "party") == l)
        if acc > best[0]: best = (acc, t)
    return best[1]
hit = 0
for i in range(len(rows)):
    m = np.arange(len(rows)) != i; t = best_thr(conc[m], lab[m]); hit += ("goods" if conc[i] >= t else "party") == lab[i]
maj = max(np.mean(lab == "goods"), np.mean(lab == "party"))
gate = dict(words=len(rows), goods_words=int((lab == "goods").sum()), party_words=int((lab == "party").sum()), loo_accuracy=round(hit / len(rows), 3), majority=round(float(maj), 3),
            mean_concentration=dict(goods=round(float(conc[lab == "goods"].mean()), 3), party=round(float(conc[lab == "party"].mean()), 3)), threshold_all=best_thr(conc, lab))
print(gate)
LA = scan(aegean.load("lineara")); t = gate["threshold_all"]
la = sorted([dict(word=w, uses=sum(c.values()), concentration=round(max(c.values()) / sum(c.values()), 2), logograms=dict(c.most_common(4)), side="describes the goods" if max(c.values()) / sum(c.values()) >= t else "names a party")
             for w, c in LA.items() if sum(c.values()) >= 2], key=lambda r: -r["uses"])
print(len(la)); [print(r) for r in la[:30]]
json.dump(dict(gate=gate, linear_a=la), open(ROOT + "/data/before_logogram.json", "w"), indent=1, ensure_ascii=False)
