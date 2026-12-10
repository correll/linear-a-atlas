"""Plan P14 I9: raw copper on display vs the talent sign on tablets. Sites where copper oxhide ingots were found
(data/artifacts.json theme 'metal-trade': Haghia Triada, Zakros) are predicted to have more administrative documents
with the talent sign *118 (or a word containing it) than other sites. Statistic: share of documents with *118 at the
ingot sites minus the share elsewhere, among sites with MIND+ administrative documents; null: every choice of the same
number of sites as 'ingot sites' (exact enumeration). Writes data/ingots_talent.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, itertools, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
MIND = int(_os.environ.get("MIND", 10))
G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]
ING = {a["site"] for a in json.load(open(ROOT + "/data/artifacts.json"))["items"] if "metal-trade" in a["themes"]}
n = collections.Counter(); k = collections.Counter()
for d in load_lineara():
    if d.id not in G: continue
    s = G[d.id]["site"]; n[s] += 1
    k[s] += any("*118" in t.text for t in d.tokens if t.kind.value in ("logogram", "word"))
sites = [s for s in n if n[s] >= MIND]
def diff(A):
    a = sum(k[s] for s in A) / sum(n[s] for s in A); B = [s for s in sites if s not in A]; b = sum(k[s] for s in B) / sum(n[s] for s in B); return a - b
obs = diff([s for s in sites if s in ING]); combos = list(itertools.combinations(sites, sum(s in ING for s in sites)))
null = [diff(c) for c in combos]; p = sum(x >= obs - 1e-12 for x in null) / len(null)
out = dict(ingot_sites=sorted(ING), sites=sites, per_site={s: dict(documents=n[s], with_118=k[s]) for s in sites}, observed_diff=round(obs, 3), combinations=len(combos), p=round(p, 3))
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/ingots_talent.json", "w"), indent=1)
