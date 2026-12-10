"""Plan P25 U5 (pre-registered 07:46Z): R13 'varies' words (2+ distinct numbers after them) as weak NON-person anchors,
alongside person anchors, in a two-class naive-Bayes slot model (next / previous token, first word; NO length; add-one;
mean evidence per use). Linear B gate, per site, 20 draws: 27 random wide-key persons as person anchors + every
non-anchor 'varies' word as non-person anchor; AUC of held-out wide-key persons vs non-persons (excluding all anchors)
>= 0.80 at both sites. Linear A (only if the gate passes): 27 crib persons + non-crib 'varies' words; leave-one-crib-out
share ranking above the median of non-anchor words. Writes data/u5_weak_nonperson.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from corpus_corrections import load_lineara
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = GOLD if _os.environ.get("HANDONLY") else {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}   # P27 W3: HANDONLY=1 uses the hand key alone
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def kind(t): return "num" if t.kind.value == "numeral" else "logo" if t.kind.value == "logogram" else "word" if t.kind.value == "word" else "other"
def scan(docs):
    O = collections.defaultdict(list); V = collections.defaultdict(set)
    for d in docs:
        T = [x for x in d.tokens if x.kind.value != "separator"]; first = True
        for i, x in enumerate(T):
            if x.kind.value != "word": continue
            if clean(x.text):
                O[x.text].append(("n:" + (kind(T[i + 1]) if i + 1 < len(T) else "end"), "p:" + (kind(T[i - 1]) if i else "start"), "f:" + str(first)))
                a = T[i + 1] if i + 1 < len(T) else None; b = T[i + 2] if i + 2 < len(T) else None
                v = a.text if a is not None and a.kind.value == "numeral" else b.text if (a is not None and a.kind.value == "logogram" and b is not None and b.kind.value == "numeral") else None
                if v is not None: V[x.text].add(v)
            first = False
    return O, V
def model(O, P, N):
    cnt = {c: collections.Counter() for c in ("p", "n")}
    for c, ws in (("p", P), ("n", N)):
        for w in ws:
            for fs in O[w]:
                for f in fs: cnt[c][f] += 1
    Vn = len(set(cnt["p"]) | set(cnt["n"])) + 1; tp, tn = sum(cnt["p"].values()), sum(cnt["n"].values())
    return lambda w: sum(math.log((cnt["p"][f] + 1) / (tp + Vn)) - math.log((cnt["n"][f] + 1) / (tn + Vn)) for fs in O[w] for f in fs) / len(O[w])
def auc(pos, neg): return sum(1 if a > b else 0.5 if a == b else 0 for a in pos for b in neg) / (len(pos) * len(neg))
out = {"gate": {}}
LB = list(aegean.load("damos"))
if _os.environ.get("HTLIKE"):   # P25 U7: keep only Linear B documents laid out like Haghia Triada lists - 3+ words, and at least
    def _htlike(d):               # half of the word uses followed directly by a bare number
        T = [x for x in d.tokens if x.kind.value != "separator"]; wi = [i for i, x in enumerate(T) if x.kind.value == "word"]
        return len(wi) >= 3 and sum(1 for i in wi if i + 1 < len(T) and T[i + 1].kind.value == "numeral") >= len(wi) / 2
    LB = [d for d in LB if _htlike(d)]; out["htlike_documents"] = {s: sum(d.id[:2] == s for d in LB) for s in ("KN", "PY")}
for site in ("KN", "PY"):
    O, V = scan([d for d in LB if d.id[:2] == site]); P = [w for w in O if GOLD.get(w) == "person"]; rng = random.Random(5); A = []; nn = []
    NA = min(27, max(3, len(P) // 2)); out.setdefault("person_anchors", {})[site] = NA; out.setdefault("persons_available", {})[site] = len(P)   # U7: fewer persons in HT-like documents
    for _ in range(20):
        pa = set(rng.sample(P, NA)); na = {w for w in O if len(V[w]) > 1 and w not in pa}; sc = model(O, pa, na); nn.append(len(na))
        pos = [sc(w) for w in O if GOLD.get(w) == "person" and w not in pa | na]; neg = [sc(w) for w in O if w in GOLD and GOLD[w] != "person" and w not in pa | na]
        A.append(auc(pos, neg))
    # the Linear A statistic computed on Linear B (5 draws): leave-one-person-anchor-out share above the median of non-anchor words
    lo = []
    for _ in range(5):
        pa = rng.sample(P, NA); na = {w for w in O if len(V[w]) > 1 and w not in pa}; pool = [w for w in O if w not in pa and w not in na]; h = []
        for w in pa:
            sc = model(O, [x for x in pa if x != w], na); v = sc(w); h.append(sum(sc(x) < v for x in pool) / len(pool) > 0.5)
        lo.append(sum(h) / len(h))
    out["gate"][site] = dict(mean_auc=round(sum(A) / len(A), 3), min_auc=round(min(A), 3), nonperson_anchors=nn[0], loo_above_median=round(sum(lo) / len(lo), 3)); print(site, out["gate"][site], flush=True)
out["gate_passes"] = all(r["mean_auc"] >= 0.80 for r in out["gate"].values()); print("gate", out["gate_passes"])
if out["gate_passes"]:
    O, V = scan([d for d in load_lineara() if not _os.environ.get("LASITES") or d.id.startswith(tuple(_os.environ["LASITES"].split(",")))])   # U27: LASITES=KH,PH
    cribs = [w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person" and w in O]
    na = {w for w in O if len(V[w]) > 1 and w not in cribs}; pool = [w for w in O if w not in cribs and w not in na]; hits = []
    for w in cribs:
        sc = model(O, [x for x in cribs if x != w], na); v = sc(w); hits.append(sum(sc(x) < v for x in pool) / len(pool))
    out["linear_a"] = dict(cribs=len(cribs), nonperson_anchors=len(na), loo_above_median=round(sum(h > 0.5 for h in hits) / len(hits), 3),
                           loo_by_crib=dict(sorted(zip(cribs, [round(h, 3) for h in hits]), key=lambda kv: kv[1])))
    print(out["linear_a"]["loo_above_median"], out["linear_a"]["nonperson_anchors"])
json.dump(out, open(ROOT + "/data/" + _os.environ.get("OUTF", "u5_weak_nonperson") + ".json", "w"), indent=1, ensure_ascii=False)
