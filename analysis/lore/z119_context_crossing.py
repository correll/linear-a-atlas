"""Z119 (pre-registered 21:0xZ): do recurring words bind to their documents' descriptive context (independent terms only)?
Label = dominant independent term among a document's literature mentions (data/lore_mentions.json; sides a/b merged).
Statistic: mean concentration of each recurring word's documents on one label; null: labels shuffled within site (10,000)."""
import os as _os, re, json, random, collections
import numpy as np, aegean
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
IND = ["storage", "workshop", "cult", "burial", "sealing", "metal", "textile"]
M = json.load(open(ROOT + "/data/lore_mentions.json"))["index"]
base = lambda k: re.sub(r"(?<=\d)[ab]$", "", k)
lab = {}
for k, v in M.items():
    c = collections.Counter({t: v["terms"].get(t, 0) for t in IND})
    if sum(c.values()): lab.setdefault(base(k), collections.Counter()).update(c)
lab = {k: c.most_common(1)[0][0] for k, c in lab.items()}
W = collections.defaultdict(set); site = {}
clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
for d in aegean.load("lineara"):
    k = base(d.id)
    if k not in lab: continue
    site[k] = d.meta.site; W[k] |= {t.text for t in d.tokens if t.kind.value == "word" and clean(t.text)}
nd = collections.Counter(w for ws in W.values() for w in ws)
inc = {w: [k for k in W if w in W[k]] for w, n in nd.items() if n >= 2}
def stat(L): return float(np.mean([collections.Counter(L[k] for k in v).most_common(1)[0][1] / len(v) for v in inc.values()]))
L0 = {k: lab[k] for k in W}; obs = stat(L0); bysite = collections.defaultdict(list)
for k in W: bysite[site[k]].append(k)
rng = random.Random(119); null = []
for _ in range(10000):
    L = {}
    for s_, ks in bysite.items():
        v = [L0[k] for k in ks]; rng.shuffle(v); L.update(zip(ks, v))
    null.append(stat(L))
p = (1 + sum(x >= obs for x in null)) / 10001
out = dict(documents=len(W), labels=dict(collections.Counter(L0.values())), words=len(inc), mean_concentration=round(obs, 3),
           null_mean=round(float(np.mean(null)), 3), null_95=round(float(np.percentile(null, 95)), 3), p=round(p, 4))
json.dump(out, open(ROOT + "/data/z119_context_crossing.json", "w"), indent=1); print(out)
