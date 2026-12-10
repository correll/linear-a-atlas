"""Plan P23 R22: does the commodity an entry is written before tell its word type the same way at Knossos and Pylos?
Entries: clean words followed directly by a logogram (and then a number) with a wide-key class. Logograms grouped into
families (people, livestock, grain, oil, wine, cloth/wool, metal, other). Per site and family: share of persons.
Gate: Spearman rho of the person shares across families with 5+ classed entries at both sites > 0.5, and permutation
p < 0.05 (family labels shuffled among entries within each site, 10,000). Writes data/commodity_class_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); import aegean
from scipy.stats import spearmanr
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}
FAM = [("people", r"^(VIR|MUL)"), ("livestock", r"^(OVIS|CAP|SUS|BOS|EQU)"), ("grain", r"^(GRA|HORD|FAR)"), ("oil", r"^OLE"),
       ("wine", r"^VIN"), ("cloth", r"^(TELA|LANA|TUN)"), ("metal", r"^(AES|AUR)"), ("figs/olives", r"^(NI|OLIV)")]
def fam(t):
    for f, r in FAM:
        if re.match(r, t): return f
    return "other"
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
E = {"KN": [], "PY": []}
for d in aegean.load("damos"):
    s = d.id[:2]
    if s not in E: continue
    T = [x for x in d.tokens if x.kind.value != "separator"]
    for i, x in enumerate(T[:-2]):
        if x.kind.value == "word" and clean(x.text) and x.text in GOLD and T[i + 1].kind.value == "logogram" and T[i + 2].kind.value == "numeral":
            E[s].append((fam(T[i + 1].text), GOLD[x.text] == "person"))
def shares(e):
    c = collections.defaultdict(lambda: [0, 0])
    for f, p in e: c[f][0] += 1; c[f][1] += p
    return c
def rho(EK, EP):
    a, b = shares(EK), shares(EP); fs = [f for f in a if f in b and a[f][0] >= 5 and b[f][0] >= 5]
    if len(fs) < 4: return None, fs
    return spearmanr([a[f][1] / a[f][0] for f in fs], [b[f][1] / b[f][0] for f in fs]).correlation, fs
obs, fs = rho(E["KN"], E["PY"]); rng = random.Random(22); ge = 0; n = 0
for _ in range(10000):
    P = {}
    for s in E:
        labs = [f for f, _ in E[s]]; rng.shuffle(labs); P[s] = [(f, p) for f, (_, p) in zip(labs, E[s])]
    r, _ = rho(P["KN"], P["PY"])
    if r is not None and obs is not None: n += 1; ge += r >= obs
out = dict(families_compared=fs, rho=None if obs is None else round(obs, 3), p=round((ge + 1) / (n + 1), 4) if n else None,
           per_site={s: {f: dict(entries=v[0], person_share=round(v[1] / v[0], 3)) for f, v in shares(E[s]).items()} for s in E})
out["passes"] = bool(obs is not None and obs > 0.5 and out["p"] < 0.05)
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/commodity_class_lb.json", "w"), indent=1)
