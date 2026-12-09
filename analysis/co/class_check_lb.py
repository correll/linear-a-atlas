"""Plan P1, gate G1 for the classes as one system: the cascade co/classes.py applies to Linear A (sum match on 2+
documents -> total; counted with 2+ people -> group; counted with 1 person, or an entry of a unit list -> individual),
run unchanged on Linear B (Knossos + Pylos) and scored against the hand key (analysis/lb_gold.py; the format-derived
series key is reported separately, since its labels come from list slots). Truth: total = to-so/to-sa family;
group = not a personal name (title, function, place = the men of a place, ...); individual = personal name.
Null: the same number of words drawn at random from the keyed words that stand before a number (10,000 draws).
Writes data/class_check_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, sys, random, collections
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
import people_counts as PCm, unit_lists as ULm
KEEP = lambda i: i[:2] in ("KN", "PY")
TOT = {"to-so", "to-sa", "to-so-de", "to-sa-de", "to-so-pa", "to-sa-pa"}
def nval(t):
    try: return int(re.sub(r"\D", "", t.text))
    except ValueError: return None
def sums():
    hits = collections.defaultdict(set); before_num = set()
    for d in aegean.load("damos"):
        if not KEEP(d.id): continue
        toks = [t for t in d.tokens if t.kind.value in ("word", "numeral", "logogram")]; seen = []
        for i, t in enumerate(toks):
            if t.kind.value == "numeral":
                n = nval(t); seen.append(n) if n is not None else None; continue
            if t.kind.value != "word": continue
            nxt = next((x for x in toks[i + 1:i + 3] if x.kind.value == "numeral"), None)
            if nxt is None: continue
            before_num.add(t.text)
            n = nval(nxt)
            if n is not None and len(seen) >= 2 and n == sum(seen): hits[t.text].add(d.id)
    return {w for w, D in hits.items() if len(D) >= 2}, before_num
def truth(cls, k, w):
    if cls == "total": return w in TOT
    if cls == "group": return k != "person"
    return k == "person"
if __name__ == "__main__":
    tot, pool = sums(); PC = PCm.direct("damos", KEEP); il, _ = ULm.scan("damos", KEEP)
    C = {}
    for w in tot: C[w] = "total"
    for w, v in PC.items():
        if w not in C: C[w] = "group" if max(q for q, _ in v) >= 2 else "individual"
    for w in il:
        C.setdefault(w, "individual")
    out = {"rule": "cascade of co/classes.py: total (sum match on 2+ documents) > group (counted 2+) > individual (counted 1 or unit list)"}
    rng = random.Random(1)
    for keyname, K in (("hand key (lb_gold)", dict(GOLD)), ("hand key + series key", {**SERIES_GOLD, **GOLD})):
        res = {}; P = [w for w in pool if w in K]
        for cls in ("total", "group", "individual"):
            W = [w for w, c in C.items() if c == cls and w in K]
            if not W: res[cls] = dict(keyed=0); continue
            ok = sum(truth(cls, K[w], w) for w in W); prec = ok / len(W)
            null = [sum(truth(cls, K[w], w) for w in rng.sample(P, len(W))) / len(W) for _ in range(10000)]
            res[cls] = dict(keyed=len(W), right=ok, precision=round(prec, 3), null_mean=round(sum(null) / len(null), 3),
                            p=round(sum(x >= prec - 1e-12 for x in null) / len(null), 4), wrong=sorted((w, K[w]) for w in W if not truth(cls, K[w], w))[:12])
        allW = [w for w in C if w in K]; okall = sum(truth(C[w], K[w], w) for w in allW)
        res["all classes"] = dict(keyed=len(allW), right=okall, accuracy=round(okall / max(len(allW), 1), 3))
        out[keyname] = res
    out["classified_words"] = collections.Counter(C.values())
    json.dump(out, open(ROOT + "/data/class_check_lb.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in out.items()}, indent=1, ensure_ascii=False)[:3500])
