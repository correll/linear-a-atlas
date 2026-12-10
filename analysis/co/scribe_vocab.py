"""Plan P20 N1: do scribes who write the same kind of document share more vocabulary? Linear B (each site): scribes with
5+ documents; each scribe's main genre = commonest true series genre of his documents; vocabulary = set of clean words.
Statistic: mean Jaccard overlap of scribe pairs with the same main genre minus pairs with different main genres; null by
shuffling main genres over scribes (10,000). Linear A: Haghia Triada scribes with 3+ documents, main genre = commonest
signature genre; same statistic, and pairs with the same findspot (N2). Writes data/scribe_vocab.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, itertools, collections, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis/co")
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as SLB
import aegean
from corpus_corrections import load_lineara
clean = lambda w: "-" in w and not re.search(r"[\[\]̣?]", w)
rng = random.Random(61); N = 10000
def test(scr, main, extra=None):
    S = sorted(scr); pairs = list(itertools.combinations(S, 2))
    J = {(a, b): len(scr[a] & scr[b]) / max(1, len(scr[a] | scr[b])) for a, b in pairs}
    def stat(m):
        same = [J[p] for p in pairs if m[p[0]] == m[p[1]]]; diff = [J[p] for p in pairs if m[p[0]] != m[p[1]]]
        return (sum(same) / len(same) if same else 0) - (sum(diff) / len(diff) if diff else 0)
    obs = stat(main); labs = [main[s] for s in S]; ge = 0
    for _ in range(N):
        rng.shuffle(labs); ge += stat(dict(zip(S, labs))) >= obs
    r = dict(scribes=len(S), pairs=len(pairs), difference=round(obs, 4), p=round((ge + 1) / (N + 1), 4))
    if extra:
        same = [J[p] for p in pairs if extra[p[0]] == extra[p[1]]]; diff = [J[p] for p in pairs if extra[p[0]] != extra[p[1]]]
        r["same_room_minus_other"] = round((sum(same) / max(1, len(same))) - (sum(diff) / max(1, len(diff))), 4)
    return r
out = {}
for site in ("PY", "KN"):
    voc = collections.defaultdict(set); gen = collections.defaultdict(collections.Counter); nd = collections.Counter()
    for d in aegean.load("damos"):
        if not d.id.startswith(site + " ") or not getattr(d.meta, "scribe", None): continue
        t = SLB.truth(d.id)
        if not t: continue
        s = str(d.meta.scribe); nd[s] += 1; gen[s][t] += 1; voc[s] |= {x.text for x in d.tokens if x.kind.value == "word" and clean(x.text)}
    scr = {s: voc[s] for s in voc if nd[s] >= 5 and voc[s]}
    out[site] = test(scr, {s: gen[s].most_common(1)[0][0] for s in scr})
G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
voc = collections.defaultdict(set); gen = collections.defaultdict(collections.Counter); rm = collections.defaultdict(collections.Counter); nd = collections.Counter()
for d in load_lineara():
    o = O.get(d.id, {})
    if d.id not in G or o.get("site") != "Haghia Triada" or not o.get("scribe"): continue
    s = str(o["scribe"]); nd[s] += 1; gen[s][G[d.id]["guessed"]] += 1; rm[s][o.get("findspot") or "?"] += 1
    voc[s] |= {x.text for x in d.tokens if x.kind.value == "word" and clean(x.text)}
scr = {s: voc[s] for s in voc if nd[s] >= 3 and voc[s]}
out["HT"] = test(scr, {s: gen[s].most_common(1)[0][0] for s in scr}, {s: rm[s].most_common(1)[0][0] for s in scr})
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/scribe_vocab.json", "w"), indent=1)
