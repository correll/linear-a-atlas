"""Plan P14 I4: findspot as a prior within a site. Haghia Triada is the only site whose documents carry room-level
findspots in our data (Villa magazines, Portico 11/Room 13, Casa del Lebete, Casa rooms 7 and 9). Test: is the
signature genre of a document (co/story_genres_la.py, 'other' kept) associated with its findspot more than when
findspots are shuffled among the documents (10,000 shuffles; statistic: chi-square of the findspot x genre table)?
If yes, the findspot is a usable prior for word meanings on those documents. Only findspots with MINF (20) or more documents are compared. Writes data/findspot_genres.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections
N = int(_os.environ.get("NPERM", 10000)); rng = random.Random(5)
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]
def place(f):
    if not f: return None
    return "Villa magazines" if f.startswith("Villa") else "Casa" if f.startswith("Casa") else f
rows0 = [(place(O[d].get("findspot")), v["guessed"]) for d, v in G.items() if v["site"] == "Haghia Triada" and d in O and place(O[d].get("findspot"))]
MIN = int(_os.environ.get("MINF", 20)); big = {f for f, n in collections.Counter(r[0] for r in rows0).items() if n >= MIN}
rows = [r for r in rows0 if r[0] in big]  # small findspots (a handful of documents) make the chi-square unstable
def chi2(rs):
    t = collections.Counter(rs); a = collections.Counter(r[0] for r in rs); b = collections.Counter(r[1] for r in rs); n = len(rs)
    return sum((t[(x, y)] - a[x] * b[y] / n) ** 2 / (a[x] * b[y] / n) for x in a for y in b)
obs = chi2(rows); F = [r[0] for r in rows]; Gs = [r[1] for r in rows]; ge = 0
for _ in range(N):
    rng.shuffle(F); ge += chi2(list(zip(F, Gs))) >= obs - 1e-9
tab = collections.defaultdict(collections.Counter)
for f, g in rows: tab[f][g] += 1
out = dict(documents=len(rows), chi2=round(obs, 1), p=round((ge + 1) / (N + 1), 4), table={f: dict(c.most_common()) for f, c in tab.items()})
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/findspot_genres.json", "w"), indent=1)
