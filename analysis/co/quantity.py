"""Plan P1, statistical factor: the size of the quantity after a word. Idea (Linear A scholarship since Bennett: lists of
names with 1 each; large or fractional amounts for goods and places): a word whose quantities are always 1 is a person,
large amounts go with places, groups or goods. Calibrated on Linear B (Knossos + Pylos, hand key + format key): for
words directly followed by a quantity (a number, or a goods sign and a number), classed by their median quantity
(one / 2-9 / 10-99 / 100+), the share of each kind. Then the same classes for Linear A words, with the Linear B share as
the factor's hit rate, and a check on Linear A's own outside labels. Writes data/quantity_factor.json."""
# P27 W7: HANDONLY=1 drops lb_gold_series (format-defined persons) and writes *_handkey.json
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, sys, statistics
import aegean
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
def quantities(corpus, keep):
    Q = collections.defaultdict(list)
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]
        for i, t in enumerate(T):
            if t.kind.value != "word" or "-" not in t.text: continue
            j = i + 1
            if j < len(T) and T[j].kind.value == "logogram": j += 1
            if j < len(T) and T[j].kind.value == "numeral" and T[j].text.isdigit(): Q[t.text].append(int(T[j].text))
    return Q
def cls(v):
    m = statistics.median(v)
    return "one" if m <= 1 else "2-9" if m < 10 else "10-99" if m < 100 else "100+"
C = ["one", "2-9", "10-99", "100+"]
if __name__ == "__main__":
    QB = quantities("damos", lambda i: i[:2] in ("KN", "PY")); K = dict({} if _os.environ.get('HANDONLY') else SERIES_GOLD); K.update(GOLD)
    tab = {c: collections.Counter() for c in C}
    for w, v in QB.items():
        if w in K: tab[cls(v)][K[w]] += 1
    out = {"Linear B": {c: dict(words=sum(tab[c].values()), kinds=dict(tab[c]), person_share=round(tab[c]["person"] / max(sum(tab[c].values()), 1), 3),
                             place_share=round(tab[c]["place"] / max(sum(tab[c].values()), 1), 3)) for c in C}}
    for c in C: print("LB", c, out["Linear B"][c])
    QA = quantities("lineara", lambda i: True); lab = json.load(open(ROOT + "/data/roles3.json"))["labelled"]
    ta = {c: collections.Counter() for c in C}
    for w, v in QA.items():
        if w in lab: ta[cls(v)][lab[w]] += 1
    out["Linear A outside labels"] = {c: dict(ta[c]) for c in C}
    for c in C: print("LA labels", c, dict(ta[c]))
    out["Linear A words"] = {w: dict(quantity_class=cls(v), uses_with_quantity=len(v), median=statistics.median(v)) for w, v in QA.items()}
    print(collections.Counter(x["quantity_class"] for x in out["Linear A words"].values()))
    json.dump(out, open(ROOT + "/data/quantity_factor" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1, ensure_ascii=False)
