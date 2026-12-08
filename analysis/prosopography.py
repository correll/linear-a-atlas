"""Owner's to-do B (network): the same name on several tablets. Words called persons by outside labels or by their list
neighbours (not by the ending-based models), counted per tablet (faces merged). For each: tablets, sites, the word that
heads each tablet, and what follows the name. Many list-spread 'persons' are in fact recipient groups or grain words
(SA-RA2, KU-NI-SU, DA-ME; finding 'grain-linked words are recipients'), flagged here by a goods sign after them.
Also: names found at two or more sites, against the chance that a name of the same frequency would cross sites when
tablets are shuffled among sites (10,000). Writes data/prosopography.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re, random
import aegean
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
lab = J("roles3")["labelled"]; lc = J("list_calibration")["Linear A words given a kind by their list"]["words"]
K = {w: x["kind"] for w, x in lc.items()}; K.update(lab); P = {w for w, k in K.items() if k == "person"}
tabs = collections.defaultdict(set); site_of = {}; rows = collections.defaultdict(list); vocab_tabs = collections.defaultdict(set)
for d in aegean.load("lineara"):
    tab = re.sub(r"[a-e]$", "", d.id.split("+")[0]); site_of[tab] = d.meta.site
    T = [t for t in d.tokens if t.kind.value != "separator"]; W = [t.text for t in T if t.kind.value == "word"]
    for i, t in enumerate(T):
        if t.kind.value != "word": continue
        vocab_tabs[t.text].add(tab)
        if t.text in P:
            tabs[t.text].add(tab); nx = T[i + 1] if i + 1 < len(T) else None
            rows[t.text].append(dict(tablet=tab, site=d.meta.site, heading=W[0] if W and W[0] != t.text else None,
                                     next=nx.text if nx else None, goods_after=bool(nx and nx.kind.value == "logogram")))
out = {"names": {}}
for w, s in sorted(tabs.items(), key=lambda x: -len(x[1])):
    if len(s) < 2: continue
    r = rows[w]; g = sum(x["goods_after"] for x in r) / len(r)
    out["names"][w] = dict(tablets=sorted(s), sites=sorted({site_of[t] for t in s}), headings=sorted({x["heading"] for x in r if x["heading"]}),
                           share_goods_after=round(g, 2), likely="recipient group or goods word" if g >= 0.5 else "person")
names = [w for w, x in out["names"].items() if x["likely"] == "person"]
cross = [w for w in names if len(out["names"][w]["sites"]) >= 2]
# null: keep each name's tablet count, draw its tablets at random from all tablets holding words, count multi-site names
allt = sorted({t for s in vocab_tabs.values() for t in s}); rng = random.Random(4); nl = []
for _ in range(10000):
    nl.append(sum(len({site_of[t] for t in rng.sample(allt, len(tabs[w]))}) >= 2 for w in names))
obs = len(cross)
out["cross_site"] = dict(names_on_2plus_tablets=len(names), at_2plus_sites=obs, names=cross, expected_if_tablets_random=round(sum(nl) / len(nl), 1),
                         p_fewer=float((sum(x <= obs for x in nl) + 1) / (len(nl) + 1)))
print(out["cross_site"])
json.dump(out, open(ROOT + "/data/prosopography.json", "w"), indent=1, ensure_ascii=False)
