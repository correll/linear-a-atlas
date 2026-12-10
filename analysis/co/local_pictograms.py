"""Plan P14 I12: are pictographic logograms more frequent where the depicted thing is prominent in the finds
(data/artifacts.json)? Pre-registered pairs: goat logogram (*22, CAP family) with the sites whose artifacts carry the
'goats' theme (Zakros peak-sanctuary rhyton, Haghia Triada bronze goat); vessel logograms (*4xx VAS) with the sites whose
artifacts carry 'vessels' or 'libation' themes. Statistic: share of administrative documents (co/story_genres_la.py set)
carrying the logogram at the themed sites minus elsewhere; exact null over every choice of the same number of sites
among sites with 10+ documents. Writes data/local_pictograms.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, itertools, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; ART = json.load(open(ROOT + "/data/artifacts.json"))["items"]
fam = lambda t: re.split(r"[+:;]", t)[0]
TESTS = {"goat logogram": (lambda L: any(re.match(r"^\*22[FM]?$|^CAP$", l) for l in L), {"goats"}),
         "vessel logograms": (lambda L: any(re.match(r"^\*4\d\d", l) for l in L), {"vessels", "libation"})}
n = collections.Counter(); hit = collections.defaultdict(collections.Counter)
for d in load_lineara():
    if d.id not in G: continue
    s = G[d.id]["site"]; n[s] += 1; L = {fam(t.text) for t in d.tokens if t.kind.value == "logogram"}
    for k, (f, _) in TESTS.items(): hit[k][s] += f(L)
sites = [s for s in n if n[s] >= 10]; out = {}
for k, (f, themes) in TESTS.items():
    TS = sorted({a["site"] for a in ART if set(a["themes"]) & themes} & set(sites))
    def diff(A):
        B = [s for s in sites if s not in A]
        return sum(hit[k][s] for s in A) / sum(n[s] for s in A) - sum(hit[k][s] for s in B) / sum(n[s] for s in B)
    obs = diff(TS); null = [diff(c) for c in itertools.combinations(sites, len(TS))]
    out[k] = dict(themed_sites=TS, per_site={s: f"{hit[k][s]}/{n[s]}" for s in sites}, observed_diff=round(obs, 3), combinations=len(null), p=round(sum(x >= obs - 1e-12 for x in null) / len(null), 3))
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/local_pictograms.json", "w"), indent=1)
