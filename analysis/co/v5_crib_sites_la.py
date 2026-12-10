"""Plan P26 V5 (pre-registered 09:05Z): are crib persons under- or over-represented among Linear A words found at 3+ sites?
Words: clean Linear A word types on 2+ documents; site = letter prefix of the document id. Statistic: number of the
crib persons (data/fg_anchor_la_r7.json) at 3+ sites. Null: as many words drawn from the same document-count bins
(2 / 3-4 / 5+), 10,000 draws; two-sided p. Prediction (Linear B, U2): no difference. Writes data/v5_crib_sites_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
D = collections.defaultdict(set); S = collections.defaultdict(set)
for d in load_lineara():
    site = re.match(r"[A-Z]+", d.id).group(0)
    for t in d.tokens:
        if t.kind.value == "word" and clean(t.text): D[t.text].add(d.id); S[t.text].add(site)
W = [w for w in D if len(D[w]) >= 2]
cribs = [w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person" and w in W]
binof = lambda w: 2 if len(D[w]) == 2 else 3 if len(D[w]) <= 4 else 5
pool = collections.defaultdict(list)
for w in W:
    if w not in cribs: pool[binof(w)].append(w)
need = collections.Counter(binof(w) for w in cribs); multi = lambda w: len(S[w]) >= 3
obs = sum(map(multi, cribs)); rng = random.Random(5); sims = []
for _ in range(10000): sims.append(sum(multi(x) for b, n in need.items() for x in rng.sample(pool[b], min(n, len(pool[b])))))
m = sum(sims) / len(sims); p = (sum(abs(x - m) >= abs(obs - m) for x in sims) + 1) / 10001
out = dict(words_2plus_docs=len(W), cribs_2plus_docs=len(cribs), cribs_at_3plus_sites=obs, null_mean=round(m, 2), p_two_sided=round(p, 4),
           crib_sites={w: sorted(S[w]) for w in cribs}, all_3plus_site_words=sorted([w for w in W if multi(w)], key=lambda w: -len(S[w]))[:40])
print(json.dumps({k: v for k, v in out.items() if k not in ("crib_sites", "all_3plus_site_words")})); print(out["all_3plus_site_words"][:25])
json.dump(out, open(ROOT + "/data/v5_crib_sites_la.json", "w"), indent=1, ensure_ascii=False)
