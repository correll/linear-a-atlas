"""Z128 (pre-registered 21:3xZ): east Cretan spelling tradition. For word types (clean, 2+ signs) found only at east
sites, share that have a near form (one sign substituted, added or dropped) among words found outside the east; null:
the same share with site-to-region labels shuffled at the site level (sites keep their words; 2,000 shuffles,
pseudo-east groups matched on word-type count within 30%). Writes data/z128_east_spellings.json."""
import os as _os, re, json, random, collections, aegean
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
EAST = {"Palaikastro", "Zakros", "Petras", "Sitia", "Mokhlos", "Pseira", "Gournia", "Kato Zakros"}
clean = lambda w: "-" in w and not re.search(r"[\[\]?*]", w)
sites = collections.defaultdict(set)
for d in aegean.load("lineara"):
    for t in d.tokens:
        if t.kind.value == "word" and clean(t.text): sites[d.meta.site].add(t.text)
def near(a, b):
    A, B = a.split("-"), b.split("-")
    if A == B: return False
    if len(A) == len(B): return sum(x != y for x, y in zip(A, B)) == 1
    if abs(len(A) - len(B)) == 1:
        L, S = (A, B) if len(A) > len(B) else (B, A)
        return any(L[:i] + L[i + 1:] == S for i in range(len(L)))
    return False
ALL = sorted(set().union(*sites.values())); NB = collections.defaultdict(set)
bylen = collections.defaultdict(list)
for w in ALL: bylen[len(w.split("-"))].append(w)
for w in ALL:
    k = len(w.split("-"))
    for o in bylen[k - 1] + bylen[k] + bylen[k + 1]:
        if near(w, o): NB[w].add(o)
where = collections.defaultdict(set)
for s_, ws in sites.items():
    for w in ws: where[w].add(s_)
def share(group):
    G = set(group); only = [w for w in ALL if where[w] <= G]
    if not only: return None, 0
    return sum(1 for w in only if any(not (where[o] <= G) for o in NB[w])) / len(only), len(only)
E = [s for s in sites if s in EAST]; obs, n_obs = share(E)
rng = random.Random(128); null = []; S = list(sites)
tries = 0
while len(null) < 2000 and tries < 200000:
    tries += 1; g = rng.sample(S, len(E)); v, n = share(g)
    if v is not None and abs(n - n_obs) <= 0.3 * n_obs: null.append(v)
p = (1 + sum(x >= obs for x in null)) / (1 + len(null))
out = dict(east_sites=E, east_only_types=n_obs, share_with_near_form=round(obs, 3), null_mean=round(sum(null) / len(null), 3), null_n=len(null), p=round(p, 4))
json.dump(out, open(ROOT + "/data/z128_east_spellings.json", "w"), indent=1); print(out)
