"""Plan S4 (test fixed 10:36Z): do the Knossos Linear B partners of the Linear A name cribs (data/name_cribs.json 'KN |' sections)
sit with particular scribes? Statistic: entropy (bits) of the distribution of their occurrences over hands (documents with
a recorded scribe). Null: the same number of Knossos words with a scribe, matched on occurrence-count bins (1 / 2-3 / 4+),
10,000 draws; one-sided (lower entropy = concentrated). Also the top hands. Writes data/s4_crib_hands_kn.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); import aegean
H = collections.defaultdict(list)
for d in aegean.load("damos"):
    if d.id[:2] != "KN" or not getattr(d.meta, "scribe", None): continue
    for t in d.tokens:
        if t.kind.value == "word" and not re.search(r"[\[\]̣?]", t.text): H[t.text].append(str(d.meta.scribe))
C = json.load(open(ROOT + "/data/name_cribs.json"))
part = sorted({p[1].lower() for k, v in C.items() if isinstance(v, dict) and k.startswith("KN") for p in v.get("pairs", [])} & set(H))
def ent(ws):
    c = collections.Counter(h for w in ws for h in H[w]); n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())
nb = lambda w: 1 if len(H[w]) == 1 else 2 if len(H[w]) <= 3 else 4
pool = collections.defaultdict(list)
for w in H:
    if w not in part: pool[nb(w)].append(w)
need = collections.Counter(nb(w) for w in part); obs = ent(part); rng = random.Random(4); le = 0; sims = []
for _ in range(10000):
    v = ent([x for b, k in need.items() for x in rng.sample(pool[b], k)]); sims.append(v); le += v <= obs
top = collections.Counter(h for w in part for h in H[w]).most_common(6)
out = dict(partners_with_scribe=len(part), occurrences=sum(len(H[w]) for w in part), entropy_bits=round(obs, 3), null_mean=round(sum(sims) / len(sims), 3),
           p_lower=round((le + 1) / 10001, 4), top_hands=top, partners=part)
print(json.dumps({k: v for k, v in out.items() if k != "partners"})); json.dump(out, open(ROOT + "/data/s4_crib_hands_kn.json", "w"), indent=1)
