"""Plan P25 U16 (pre-registered 08:11Z): do the 27 crib persons cluster on the same Linear A tablets? Entry tokens = clean
words followed directly by a number on list-layout documents (3+ words, half or more followed directly by a number).
Statistic: number of documents with 2+ distinct crib words among their entries. Null: the crib label moved to a random
set of the same number of entry word types (types matched on how many documents they occur in, bins 1 / 2 / 3+),
10,000 draws. Passes if observed exceeds the null with p < 0.05. Writes data/u16_crib_cluster_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
cribs = {w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person"}
DOCS = []
for d in load_lineara():
    T = [x for x in d.tokens if x.kind.value != "separator"]; wi = [i for i, x in enumerate(T) if x.kind.value == "word"]
    if not (len(wi) >= 3 and sum(1 for i in wi if i + 1 < len(T) and T[i + 1].kind.value == "numeral") >= len(wi) / 2): continue
    E = {T[i].text for i in wi if i + 1 < len(T) and T[i + 1].kind.value == "numeral" and clean(T[i].text)}
    if E: DOCS.append(E)
nd = collections.Counter(w for E in DOCS for w in E); binof = lambda w: min(nd[w], 3)
C = [w for w in cribs if w in nd]
def stat(S): return sum(len(E & S) >= 2 for E in DOCS)
obs = stat(set(C)); pool = collections.defaultdict(list)
for w in nd: pool[binof(w)].append(w)
need = collections.Counter(binof(w) for w in C); rng = random.Random(16); ge = 0; sims = []
for _ in range(10000):
    S = set(x for b, n in need.items() for x in rng.sample(pool[b], n)); v = stat(S); sims.append(v); ge += v >= obs
out = dict(list_documents=len(DOCS), cribs_in_entries=len(C), docs_with_2plus_cribs=obs, null_mean=round(sum(sims) / len(sims), 2), p=round((ge + 1) / 10001, 4),
           docs=[sorted(E & set(C)) for E in DOCS if len(E & set(C)) >= 2])
out["passes"] = out["p"] < 0.05; print(json.dumps(out, ensure_ascii=False)); json.dump(out, open(ROOT + "/data/u16_crib_cluster_la.json", "w"), indent=1, ensure_ascii=False)
