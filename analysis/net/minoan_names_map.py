"""Plan P7 / L2: who in Mycenaean Crete bore Minoan names, and where? Knossos D-series sheep records (shepherd,
place, collector, sheep): each name gets a Linear A-likeness score (data/name_lang.json, stem bigrams, cross-validated
AUC 0.89) and a role from the record network: a 'hub' name is tied to 3+ different places (the collectors of the
literature: Olivier 1967, Killen, Bennet, Rougemont 2009), the rest are shepherds. Places with secure locations get a
region (Bennet 1985/2011). Tests (10,000 shuffles): hubs against the rest; regions against the rest. A second channel:
names that also occur in Linear A, exactly or with Greek -o (data/greek_adaptation.json). Writes data/minoan_names_map.json."""
import os, sys, json, random, collections, statistics as st
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import aegean
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
K = dict(SERIES_GOLD); K.update(GOLD)
N = int(os.environ.get("NPERM", 10000)); rng = random.Random(5); HUB = int(os.environ.get("HUB", 3))
S = json.load(open(ROOT + "/data/name_lang.json"))["kn"]
REG = {"pa-i-to": "Mesara", "da-wo": "Mesara", "wi-na-to": "Mesara", "ru-ki-to": "East", "ra-to": "East", "u-ta-no": "East", "se-to-i-ja": "East",
       "tu-ri-so": "North", "su-ri-mo": "North", "ko-no-so": "North", "a-mi-ni-so": "North", "su-ki-ri-ta": "West", "ku-do-ni-ja": "West", "a-pa-ta-wa": "West"}
OTHER = ["e-ko-so", "ku-ta-to", "ri-jo-no", "qa-ra", "e-ra", "da-*22-to", "do-ti-ja", "ra-su-to", "tu-ni-ja", "pu-so", "si-ja-du-we", "ka-ta-ra"]
PL = set(REG) | set(OTHER)
LAset = {t.text.upper().replace("₂", "2").replace("₃", "3") for d in aegean.load("lineara") for t in d.tokens if t.kind.value == "word"}
adapt = {b.upper() for k in ("KN -o",) for a, b in json.load(open(ROOT + "/data/greek_adaptation.json"))[k]["pairs"]}
rows = []; places = collections.defaultdict(set)
for d in aegean.load("damos"):
    if not d.id.startswith("KN D"): continue
    ws = [t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text and not any(c in t.text for c in "[]?")]
    pl = [w for w in ws if w in PL]
    if len(set(pl)) != 1: continue
    for w in ws:
        if w in PL or K.get(w) not in (None, "person") or w.upper() not in S: continue
        rows.append((w, pl[0])); places[w].add(pl[0])
# merge genitives (-jo-jo, -o-jo) into the nominative: one person, one score
def base(w):
    for suf in ("-jo", "-o"):
        if w.endswith(suf) and w[: -len(suf)] in places: return w[: -len(suf)]
    return w
rows = [(base(w), p) for w, p in rows]; pl2 = collections.defaultdict(set)
for w, p in rows: pl2[w].add(p)
places = pl2
names = sorted(places)
score = {w: S[w.upper()] for w in names}
hub = {w for w in names if len(places[w]) >= HUB}
la = {w: (w.upper() in LAset or w.upper() in adapt) for w in names}
def diff(group, pool, vals):
    a = [vals[w] for w in pool if w in group]; b = [vals[w] for w in pool if w not in group]
    return (st.mean(a) - st.mean(b)) if a and b else float("nan")
def perm(group, pool, vals, n=N):
    o = diff(group, pool, vals); pool = list(pool); k = sum(w in group for w in pool); c = 0
    for _ in range(n):
        g = set(rng.sample(pool, k)); c += diff(g, pool, vals) <= o
    return round(o, 3), round((1 + c) / (1 + n), 5)
res = dict(names=len(names), records=len(rows), hub_threshold_places=HUB, hubs=sorted(hub),
           hub_mean=round(st.mean(score[w] for w in hub), 3), other_mean=round(st.mean(score[w] for w in names if w not in hub), 3))
res["hubs_less_minoan"] = dict(zip(("difference", "p_low"), perm(hub, names, score)))
res["hubs_linear_a_matches"] = dict(hubs=f"{sum(la[w] for w in hub)} of {len(hub)}", others=f"{sum(la[w] for w in names if w not in hub)} of {len(names) - len(hub)}")
# regions: name-place pairs of shepherds (hubs excluded) at located places
pairs = sorted({(w, p) for w, p in rows if w not in hub and p in REG})
pv = {i: score[w] for i, (w, p) in enumerate(pairs)}
res["regions"] = {}
for r in ("East", "Mesara", "North", "West"):
    g = {i for i, (w, p) in enumerate(pairs) if REG[p] == r}
    if not g: continue
    o = diff(g, list(pv), pv); idx = list(pv); k = len(g); hi = lo = 0
    for _ in range(N):
        s = set(rng.sample(idx, k)); x = diff(s, idx, pv); hi += x >= o; lo += x <= o
    res["regions"][r] = dict(n=k, mean=round(st.mean(pv[i] for i in g), 3), diff_vs_rest=round(o, 3), p_high=round((1 + hi) / (1 + N), 5), p_low=round((1 + lo) / (1 + N), 5),
                             linear_a_matches=sum(la[pairs[i][0]] for i in g))
res["per_place"] = {p: dict(region=REG.get(p, "unlocated"), n=len({w for w, q in rows if q == p and w not in hub}),
                            mean=round(st.mean([score[w] for w in {w for w, q in rows if q == p and w not in hub}] or [0]), 3)) for p in sorted(PL)}
json.dump(res, open(ROOT + "/data/minoan_names_map.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in res.items() if k != "per_place"}, ensure_ascii=False))
