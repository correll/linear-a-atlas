"""Plan P25 U17 (pre-registered 08:11Z): Linear B control for U16. Linear B list-layout documents (U7 definition) per site;
entry word types as in U16; 20 draws of 17 random wide-key persons that stand as entries; per draw the U16 statistic
(documents with 2+ of them) and its p against 2,000 random sets of entry word types matched on document-count bins.
Also: all persons at once against the same null. Writes data/u17_person_cluster_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); import aegean
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = GOLD if _os.environ.get('HANDONLY') else {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}   # P27 W8
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
out = {}
for site in ("KN", "PY"):
    DOCS = []
    for d in aegean.load("damos"):
        if d.id[:2] != site: continue
        T = [x for x in d.tokens if x.kind.value != "separator"]; wi = [i for i, x in enumerate(T) if x.kind.value == "word"]
        if not (len(wi) >= 3 and sum(1 for i in wi if i + 1 < len(T) and T[i + 1].kind.value == "numeral") >= len(wi) / 2): continue
        E = {T[i].text for i in wi if i + 1 < len(T) and T[i + 1].kind.value == "numeral" and clean(T[i].text)}
        if E: DOCS.append(E)
    nd = collections.Counter(w for E in DOCS for w in E); binof = lambda w: min(nd[w], 3)
    pool = collections.defaultdict(list)
    for w in nd: pool[binof(w)].append(w)
    P = [w for w in nd if GOLD.get(w) == "person"]
    def stat(S): return sum(len(E & S) >= 2 for E in DOCS)
    def test(C, rng, n=2000):
        obs = stat(set(C)); need = collections.Counter(binof(w) for w in C); ge = 0
        for _ in range(n): ge += stat(set(x for b, k in need.items() for x in rng.sample(pool[b], min(k, len(pool[b]))))) >= obs
        return obs, (ge + 1) / (n + 1)
    rng = random.Random(17); k = min(17, len(P)); ps = []
    for _ in range(20): ps.append(test(rng.sample(P, k), rng)[1])
    allobs, allp = test(P, rng)
    out[site] = dict(list_documents=len(DOCS), persons_as_entries=len(P), draw_size=k, draws_p_below_05=sum(p < 0.05 for p in ps), median_p=round(sorted(ps)[len(ps) // 2], 3),
                     all_persons_docs_2plus=allobs, all_persons_p=round(allp, 4))
    print(site, out[site], flush=True)
json.dump(out, open(ROOT + "/data/u17_person_cluster_lb" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1)
