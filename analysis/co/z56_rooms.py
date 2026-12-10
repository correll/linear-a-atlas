"""P31 Z56 (pre-registered 15:2xZ): findspot rooms as crossings. Tablets with a recorded findspot (sides a/b merged).
For each recurring word on 2+ such tablets, concentration = share of its tablets in its commonest findspot. Statistic:
mean concentration; null: findspots shuffled among the tablets (within site, so the site mix is kept; 10,000). Also
the same with scribes (tablets with a named scribe). Writes data/z56_rooms.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections, random
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); from support import support
clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
T = {}
for d in aegean.load("lineara"):
    if support(d) != "Tablet": continue
    k = re.sub(r"(?<=\d)[ab]$", "", d.id); W = {t.text for t in d.tokens if t.kind.value == "word" and clean(t.text)}
    w0, m = T.get(k, (set(), dict(site=d.meta.site, room=(d.meta.findspot or "").strip() or None, scribe=(d.meta.scribe or "").strip() or None)))
    T[k] = (w0 | W, m)
nd = collections.Counter(w for W, _ in T.values() for w in W); rec = {w for w, n in nd.items() if n >= 2}
rng = random.Random(56); out = {}
_TYP = {}
if _os.environ.get("Z110") or _os.environ.get("Z111"):   # Z110/Z111 (pre-registered 20:0xZ): scribe labels shuffled only within Schoep tablet type
    for d_, x in json.load(open(ROOT + "/data/annotations.json")).items():
        m_ = re.search(r"Schoep 2002 type ([IV]+[ab]?)", json.dumps(x, ensure_ascii=False))
        if m_: _TYP[re.sub(r"(?<=\d)[ab]$", "", d_)] = m_.group(1)
if _os.environ.get("Z111"):   # Z111 (pre-registered 20:1xZ): Schoep type as the label, shuffled only within scribe
    for k, (W, m) in T.items(): m["type"] = _TYP.get(k)
for layer in (("scribe",) if _os.environ.get("Z110") else ("type",) if _os.environ.get("Z111") else ("room", "scribe")):
    ids = [k for k, (W, m) in T.items() if m[layer] and "?" not in m[layer] and (not _os.environ.get("Z110") or k in _TYP) and (not _os.environ.get("Z111") or (m["scribe"] and "?" not in m["scribe"]))]
    lab = {k: T[k][1][layer] for k in ids}; site = {k: (_TYP[k] if _os.environ.get("Z110") else T[k][1]["scribe"] if _os.environ.get("Z111") else T[k][1]["site"]) for k in ids}
    inc = {w: [k for k in ids if w in T[k][0]] for w in rec}; inc = {w: v for w, v in inc.items() if len(v) >= 2}
    def stat(L): return float(np.mean([collections.Counter(L[k] for k in v).most_common(1)[0][1] / len(v) for v in inc.values()]))
    obs = stat(lab); bysite = collections.defaultdict(list)
    for k in ids: bysite[site[k]].append(k)
    null = []
    for _ in range(10000):
        L = {}
        for s, ks in bysite.items():
            v = [lab[k] for k in ks]; rng.shuffle(v); L.update(zip(ks, v))
        null.append(stat(L))
    out[layer] = dict(tablets=len(ids), values=len(set(lab.values())), words=len(inc), mean_concentration=round(obs, 3), null_mean=round(float(np.mean(null)), 3),
                      null_95=round(float(np.percentile(null, 95)), 3), p=round((1 + sum(x >= obs for x in null)) / 10001, 4),
                      bound_targets=sorted(w for w, v in inc.items() if len({lab[k] for k in v}) == 1 and w in set(json.load(open(ROOT + "/data/recurring_unknown_targets.json")))))
    print(layer, {k: v for k, v in out[layer].items() if k != "bound_targets"}, "| bound targets:", len(out[layer]["bound_targets"]), flush=True)
json.dump(out, open(ROOT + ("/data/z110_scribe_within_type.json" if _os.environ.get("Z110") else "/data/z111_type_within_scribe.json" if _os.environ.get("Z111") else "/data/z56_rooms.json"), "w"), indent=1, ensure_ascii=False)
