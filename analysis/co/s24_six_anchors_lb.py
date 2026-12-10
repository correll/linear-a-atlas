"""Plan P24 S24 (pre-registered 07:31Z): are 6 person anchors enough for the numbers check? Linear B, per site: anchors
6 person + 2 place + 3 transaction (wide key), no length (NOLEN); anchors-only model of co/fg_anchor_em_lb.py is
replaced here by the same naive-Bayes slot model used for Linear A (next / previous token, first word; add-one),
trained on the anchors; the 30% of word types with the lowest P(person) are called non-person; S18b analogue: share
of numbered uses with value 10+ after non-persons minus after persons. Also the true-class version (wide key) as a
reference. 20 draws per site. Passes (six is enough) if the difference is positive in 18+ of 20 draws at both sites.
Writes data/s24_six_anchors_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); import aegean
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = GOLD if _os.environ.get('HANDONLY') else {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}   # P27 W8
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def kind(t): return "num" if t.kind.value == "numeral" else "logo" if t.kind.value == "logogram" else "word" if t.kind.value == "word" else "other"
NPER = int(_os.environ.get("NPER", 6)); out = {"n_person_anchors": NPER}
for site in ("KN", "PY"):
    O = collections.defaultdict(list); BIG = collections.defaultdict(list)
    for d in aegean.load("damos"):
        if d.id[:2] != site: continue
        T = [x for x in d.tokens if x.kind.value != "separator"]; first = True
        for i, x in enumerate(T):
            if x.kind.value != "word": continue
            if clean(x.text):
                O[x.text].append(("n:" + (kind(T[i + 1]) if i + 1 < len(T) else "end"), "p:" + (kind(T[i - 1]) if i else "start"), "f:" + str(first)))
                a = T[i + 1] if i + 1 < len(T) else None; b = T[i + 2] if i + 2 < len(T) else None
                v = a.text if a is not None and a.kind.value == "numeral" else b.text if (a is not None and a.kind.value == "logogram" and b is not None and b.kind.value == "numeral") else None
                if v is not None:
                    try: BIG[x.text].append(int(v) >= 10)
                    except ValueError: BIG[x.text].append(False)
            first = False
    pool = {c: [w for w in O if GOLD.get(w) == c] for c in ("person", "place", "transaction")}
    def diff(np_set):
        a = [x for w in BIG if w in np_set for x in BIG[w]]; b = [x for w in BIG if w not in np_set for x in BIG[w]]
        return None if not a or not b else sum(a) / len(a) - sum(b) / len(b)   # None: one side has no numbered uses
    true_np = {w for w in O if w in GOLD and GOLD[w] != "person"}
    rng = random.Random(24); D = []
    for _ in range(20):
        anc = {w: "person" for w in rng.sample(pool["person"], NPER)}
        anc.update({w: "place" for w in rng.sample(pool["place"], 2)}); anc.update({w: "transaction" for w in rng.sample(pool["transaction"], 3)})
        cnt = collections.defaultdict(collections.Counter); pri = collections.Counter(anc.values())
        for w, c in anc.items():
            for fs in O[w]:
                for f in fs: cnt[c][f] += 1
        V = len({f for c in cnt for f in cnt[c]}) + 1
        def pp(w):
            sc = {c: math.log(pri[c]) + sum(math.log((cnt[c][f] + 1) / (sum(cnt[c].values()) + V)) for fs in O[w] for f in fs) / len(O[w]) for c in pri}
            z = max(sc.values()); e = {c: math.exp(v - z) for c, v in sc.items()}; return e["person"] / sum(e.values())
        ws = sorted(O, key=pp); np_set = set(ws[:int(0.3 * len(ws))]); D.append(diff(np_set))
    Dv = [x for x in D if x is not None]
    out[site] = dict(positive=sum(x > 0 for x in Dv), undefined=len(D) - len(Dv), draws=len(D), mean=round(sum(Dv) / len(Dv), 3) if Dv else None, min=round(min(Dv), 3) if Dv else None, max=round(max(Dv), 3) if Dv else None, true_class_difference=round(diff(true_np), 3))
    print(site, out[site], flush=True)
out["passes"] = all(out[s]["positive"] >= 18 for s in ("KN", "PY")); print("passes", out["passes"])
json.dump(out, open(ROOT + "/data/" + ("s24_six_anchors_lb" if NPER == 6 else "s24_anchors_%d_lb" % NPER) + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1)
