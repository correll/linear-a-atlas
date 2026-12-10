"""Plan P15 G27: names and terms that both stand before numbers. Linear B, wide key: word types standing directly before
a number or logogram in at least half of their uses; persons vs non-name classes (goods, qualifier, transaction, title,
function, religious; places left out). Type-level features: documents, distinct following logograms per use, length in
signs, share of uses in the first position, number of series. AUC of each feature (persons vs terms) with 10,000 label
permutations, per site. Then the same features for Linear A: name anchors vs KU-RO-type anchors, and the 13 robust
non-names (where they fall). Writes data/names_vs_terms.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD as G0
import lb_gold_series as S
import aegean
from corpus_corrections import load_lineara
GOLD = {**S.SERIES_GOLD, **S.RARE_OTHER, **G0}
def clean(w): return not re.search(r"[\[\]̣?]", w) and "-" in w
def feats(docs):
    F = collections.defaultdict(lambda: dict(docs=set(), uses=0, before=0, logos=collections.Counter(), first=0, series=set()))
    for did, T in docs:
        T = [x for x in T if x.kind.value != "separator"]; firstw = True
        for i, x in enumerate(T):
            if x.kind.value != "word" or not clean(x.text): continue
            f = F[x.text]; f["docs"].add(did); f["uses"] += 1; f["first"] += firstw; firstw = False
            m = re.match(r"([A-Z]+ ?[A-Za-z]{0,2})", did); f["series"].add(m.group(1) if m else did[:4])
            nx = T[i + 1] if i + 1 < len(T) else None
            if nx is not None and nx.kind.value in ("numeral", "logogram"): f["before"] += 1
            if nx is not None and nx.kind.value == "logogram": f["logos"][re.split(r"[+:;]", nx.text)[0]] += 1
    return {w: dict(documents=len(f["docs"]), logo_types=len(f["logos"]), logo_conc=(max(f["logos"].values()) / sum(f["logos"].values())) if f["logos"] else 0.0,
                    length=len(w.split("-")), first_share=f["first"] / f["uses"], series=len(f["series"]), before_share=f["before"] / f["uses"]) for w, f in F.items()}
def auc(pos, neg):
    if not pos or not neg: return None
    s = 0
    for a in pos:
        for b in neg: s += 1 if a > b else 0.5 if a == b else 0
    return s / (len(pos) * len(neg))
rng = random.Random(17); out = {}
KEYS = ["documents", "logo_types", "logo_conc", "length", "first_share", "series"]
for site in ("PY", "KN"):
    docs = [(d.id, d.tokens) for d in aegean.load("damos") if d.id.startswith(site + " ")]
    F = feats(docs)
    ws = [w for w in F if w in GOLD and F[w]["before_share"] >= 0.5 and GOLD[w] != "place"]
    y = [GOLD[w] == "person" for w in ws]; res = {}
    for k in KEYS:
        v = [F[w][k] for w in ws]; a = auc([x for x, t in zip(v, y) if t], [x for x, t in zip(v, y) if not t]); ge = 0; yy = list(y)
        for _ in range(2000):
            rng.shuffle(yy); b = auc([x for x, t in zip(v, yy) if t], [x for x, t in zip(v, yy) if not t]); ge += abs(b - 0.5) >= abs(a - 0.5)
        res[k] = dict(auc_persons_higher=round(a, 3), p_two_sided=round((ge + 1) / 2001, 4))
    out[site] = dict(persons=sum(y), terms=len(y) - sum(y), features=res)
# Linear A
LA = feats([(d.id, d.tokens) for d in load_lineara()])
A = json.load(open(ROOT + "/data/fg_anchor_la.json"))["anchor_words"]; NN = json.load(open(ROOT + "/data/fg_stability_la.json"))["robust"]
pick = lambda ws: {k: round(sum(LA[w][k] for w in ws if w in LA) / max(1, sum(w in LA for w in ws)), 3) for k in KEYS}
out["LA"] = dict(name_anchors=pick([w for w, c in A.items() if c == "person"]), term_anchors=pick([w for w, c in A.items() if c == "transaction"]),
                 non_names=pick(NN), per_non_name={w: {k: (round(LA[w][k], 3) if isinstance(LA[w][k], float) else LA[w][k]) for k in KEYS} for w in NN if w in LA})
print(json.dumps({k: v for k, v in out.items() if k != "LA"}, indent=1)); print(json.dumps({k: v for k, v in out["LA"].items() if k != "per_non_name"}, indent=1))
json.dump(out, open(ROOT + "/data/names_vs_terms.json", "w"), indent=1, ensure_ascii=False)
