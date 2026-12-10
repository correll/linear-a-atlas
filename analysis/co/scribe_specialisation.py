"""Plan P21 O1: were Minoan scribes as specialised as Mycenaean ones? Specialisation = leave-one-out accuracy of
predicting a document's SIGNATURE genre (the same measure in both scripts, no answer key) as the commonest signature
genre of the same hand's other documents, minus the accuracy of predicting the site's commonest signature genre.
Haghia Triada (LASITE to change): documents of the genre set with a recorded scribe (hands with 2+ documents). Linear B: Pylos and
Knossos subsamples matched to Haghia Triada in number of hands and documents per hand (1,000 draws each).
Writes data/scribe_specialisation.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis/co")
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as SLB
import aegean
from corpus_corrections import load_lineara
rng = random.Random(67)
def spec(groups):
    docs = [(h, g) for h, gs in groups.items() for g in gs]; base = collections.Counter(g for _, g in docs).most_common(1)[0][1] / len(docs); hit = 0
    for h, gs in groups.items():
        for i, g in enumerate(gs):
            c = collections.Counter(gs[:i] + gs[i + 1:]); hit += bool(c) and c.most_common(1)[0][0] == g
    return hit / len(docs) - base
G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
ht = collections.defaultdict(list)
for k, v in G.items():
    o = O.get(k, {})
    if v["site"] == _os.environ.get("LASITE", "Haghia Triada") and o.get("scribe"): ht[str(o["scribe"])].append(v["guessed"])
ht = {h: g for h, g in ht.items() if len(g) >= 2}; sizes = sorted(len(g) for g in ht.values())
obs = spec(ht); out = dict(haghia_triada=dict(hands=len(ht), documents=sum(sizes), specialisation=round(obs, 3)))
for site in ("PY", "KN"):
    lb = collections.defaultdict(list)
    for d in aegean.load("damos"):
        if d.id.startswith(site + " ") and getattr(d.meta, "scribe", None): lb[str(d.meta.scribe)].append(SLB.guess(d))
    hands = [h for h, g in lb.items() if len(g) >= 2]; vals = []
    for _ in range(1000):
        pick = rng.sample(hands, min(len(sizes), len(hands))); grp = {}
        for h, n in zip(pick, sizes):
            gs = lb[h][:]; rng.shuffle(gs); grp[h] = gs[:max(2, min(n, len(gs)))]
        vals.append(spec(grp))
    vals.sort(); out[site] = dict(matched_mean=round(sum(vals) / len(vals), 3), interval_95=[round(vals[25], 3), round(vals[974], 3)], share_below_HT=round(sum(v < obs for v in vals) / len(vals), 3))
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/" + _os.environ.get("OUTF", "scribe_specialisation") + ".json", "w"), indent=1)
