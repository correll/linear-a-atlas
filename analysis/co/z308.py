"""Z308 (data/z308_key.json): ligature types shared by pairs of sites against shuffled site labels. PYTHONHASHSEED=0. Run with analysis/ on sys.path."""
import os, re, json, random, collections, itertools, aegean
ROOT = os.environ["ATLAS_ROOT"]; base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0].strip()); bad = lambda s: re.search(r"[\[\]?]", s) or "̣" in s; N = 5000
def run(corpus, keep, site_of, seed):
    rng = random.Random(seed); D = collections.defaultdict(set); S = {}
    for d in aegean.load(corpus):
        if not keep(d): continue
        k = base(d.id) if corpus == "lineara" else d.id; L = {t.text for t in d.tokens if t.kind.value == "logogram" and "+" in t.text and not bad(t.text)}
        if L: D[k] |= L; S[k] = site_of(d)
    cnt = collections.Counter(S.values()); sites = sorted(s for s, c in cnt.items() if c >= 3 and s); docs = sorted(k for k in D if S[k] in sites)
    if len(sites) < 3: return dict(sites=sites, testable=False)
    def shared(lab):
        by = collections.defaultdict(set)
        for k, s in zip(docs, lab): by[s] |= D[k]
        return {p: len(by[p[0]] & by[p[1]]) for p in itertools.combinations(sites, 2)}
    lab = [S[k] for k in docs]; obs = shared(lab); sims = []
    for _ in range(N):
        l2 = lab[:]; rng.shuffle(l2); sims.append(shared(l2))
    out = {}; mz = []
    stat = {}
    for p in obs:
        v = [s[p] for s in sims]; m = sum(v) / N; sd = (sum((x - m) ** 2 for x in v) / N) ** .5 or 1.0; stat[p] = (m, sd)
        out[" / ".join(p)] = dict(shared=obs[p], expected=round(m, 2), z=round((obs[p] - m) / sd, 2), p=round((sum(x >= obs[p] for x in v) + 1) / (N + 1), 4))
    zmax = max(v["z"] for v in out.values()); fam = sum(max((s[p] - stat[p][0]) / stat[p][1] for p in obs) >= zmax for s in sims)
    return dict(testable=True, sites={s: cnt[s] for s in sites}, documents=len(docs), pairs=out, best=max(out, key=lambda k: out[k]["z"]), best_z=zmax, family_p=round((fam + 1) / (N + 1), 4))
res = dict(linear_a=run("lineara", lambda d: not re.search(r"Z[a-z]", d.id), lambda d: d.meta.site, 308),
           linear_b=run("damos", lambda d: d.id[:2] in ("KN", "PY", "TH", "MY", "TI", "KH"), lambda d: d.id[:2], 309))
a = res["linear_a"]; res["P1"] = dict(holds=a.get("family_p", 1) < 0.05); res["P2"] = dict(holds=res["P1"]["holds"] and "Haghia Triada" in a["best"] and ("Khania" in a["best"] or "Tylissos" in a["best"]))
_p = os.environ.get("OUT") or ROOT + "/data/z308_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
