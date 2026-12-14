"""Z284 (data/z284_key.json): SA-RA2 bundles against other words' goods lists. PYTHONHASHSEED=0."""
import os, re, json, collections, itertools, aegean
from scipy.stats import fisher_exact
ROOT = os.environ["ATLAS_ROOT"]
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
fam = lambda t: "GRA" if t.startswith("GRA") else "OLE" if t.startswith("OLE") else "NI" if t == "NI" else "VIN" if t.startswith("VIN") else "CYP" if t.startswith("CYP") else None
SKIP = {"KU-RO", "PO-TO-KU-RO", "KI-RO"}; per = collections.defaultdict(list)
for d in aegean.load("lineara"):
    toks = [t for t in d.tokens if t.kind.value != "separator"]
    for i, t in enumerate(toks):
        if t.kind.value == "word" and len(t.text.split("-")) >= 2 and t.text not in SKIP and not re.search(r"[\[\]?]", t.text):
            L = []
            for u in toks[i + 1:]:
                if u.kind.value == "word": break
                if u.kind.value == "logogram" and fam(u.text) and fam(u.text) not in L: L.append(fam(u.text))
            if L: per[(base(d.id), t.text)].append(L)
units = {k: max(v, key=len) for k, v in per.items()}
S = {k: v for k, v in units.items() if k[1] == "SA-RA₂"}; Oth = {k: v for k, v in units.items() if k[1] != "SA-RA₂"}
c = lambda U: [sum(len(v) >= 2 for v in U.values()), len(U)]
a, b = c(S), c(Oth); res = dict(composition=dict(sara=f"{a[0]} of {a[1]}", other_words=f"{b[0]} of {b[1]}", other_tablets=len({k[0] for k in Oth}),
      p=float(fisher_exact([[a[0], a[1] - a[0]], [b[0], b[1] - b[0]]], alternative="greater").pvalue)))
def bytab(U):
    T = collections.defaultdict(list)
    for (tab, w), L in U.items():
        if len(L) >= 2: T[tab].append(L)
    return T
def learn(lists):
    cnt = collections.Counter()
    for L in lists:
        for x, y in itertools.combinations(L, 2): cnt[(x, y)] += 1
    return cnt
def heldout(T, ref=None):
    ok = tot = 0
    for tab, Ls in T.items():
        cnt = learn([L for t2, v in (ref or T).items() if t2 != tab for L in v])
        for L in Ls:
            for x, y in itertools.combinations(L, 2):
                if cnt[(x, y)] == cnt[(y, x)]: continue
                ok += cnt[(x, y)] > cnt[(y, x)]; tot += 1
    return [ok, tot]
TS, TO = bytab(S), bytab(Oth); hs, ho = heldout(TS), heldout(TO)
res["order"] = dict(sara=f"{hs[0]} of {hs[1]}", sara_tablets=len(TS), other_words=f"{ho[0]} of {ho[1]}", other_tablets=len(TO),
                    p=float(fisher_exact([[hs[0], hs[1] - hs[0]], [ho[0], ho[1] - ho[0]]], alternative="greater").pvalue))
x = heldout(TS, ref=TO); res["P3_sara_order_learned_from_other_words"] = f"{x[0]} of {x[1]}"
res["sara_lists"] = {k[0]: v for k, v in sorted(S.items())}; res["other_lists_2plus"] = {f"{k[0]} {k[1]}": v for k, v in sorted(Oth.items()) if len(v) >= 2}
res["P1"] = dict(holds=res["composition"]["p"] < 0.01); res["P2"] = dict(holds=res["order"]["p"] < 0.05)
_p = ROOT + "/data/z284_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
