"""Z294 (data/z294_key.json): Linear B gate, equal or proportional amounts on parallel documents. PYTHONHASHSEED=0."""
import os, re, json, random, collections, itertools, aegean
from fractions import Fraction
ROOT = os.environ["ATLAS_ROOT"]
okw = lambda t: t.kind.value == "word" and len(t.text.split("-")) >= 2 and not re.search(r"[\[\]?⌜⌝⌟]", t.text)
def num(s):
    try: return Fraction(s)
    except Exception: return None
def amounts(tokens):
    toks = [t for t in tokens if t.kind.value != "separator"]; cnt = collections.Counter(t.text for t in toks if t.kind.value == "word"); A = {}; words = set()
    for i, t in enumerate(toks):
        if not okw(t): continue
        words.add(t.text)
        if cnt[t.text] != 1: continue
        sig = []
        for u in toks[i + 1:]:
            if u.kind.value == "word": break
            if u.kind.value == "numeral": sig.append(u.text)
        if sig and num(sig[0]): A[t.text] = tuple(sig)
    return words, A
def parallels(D):
    inv = collections.defaultdict(list)
    for k, (w, a) in D.items():
        for x in w: inv[x].append(k)
    sh = collections.Counter()
    for x, ks in inv.items():
        if len(ks) > 60: continue          # words on very many documents cannot define a parallel; counted below through the others
        for p in itertools.combinations(sorted(ks), 2): sh[p] += 1
    out = {}
    for (a, b), _ in sh.items():
        if len(D[a][0] & D[b][0]) < 3: continue
        ws = sorted(set(D[a][1]) & set(D[b][1]))
        if len(ws) >= 2: out[(a, b)] = ws
    return out
def modal(xs, ys):
    r = collections.Counter(num(x[0]) / num(y[0]) for x, y in zip(xs, ys)); return r.most_common(1)[0]
def run(D, seed, NP=int(os.environ.get("NPERM", 10000)), keep=None):
    P = parallels(D)
    if keep: P = {p: w for p, w in P.items() if keep(p)}
    if not P: return dict(parallels=0)
    data = [([D[a][1][w] for w in ws], [D[b][1][w] for w in ws]) for (a, b), ws in P.items()]; n = sum(len(x) for x, _ in data)
    obs = sum(modal(x, y)[1] for x, y in data); eq = sum(sum(u == v for u, v in zip(x, y)) for x, y in data); rng = random.Random(seed); null = []; neq = []
    for _ in range(NP):
        s = e = 0
        for x, y in data:
            z = y[:]; rng.shuffle(z); s += modal(x, z)[1]; e += sum(u == v for u, v in zip(x, z))
        null.append(s); neq.append(e)
    return dict(parallels=len(P), shared_amounts=n, at_modal_ratio=obs, share=round(obs / n, 3), null_mean=round(sum(null) / NP / n, 3), p=round((sum(v >= obs for v in null) + 1) / (NP + 1), 4),
                identical=eq, identical_share=round(eq / n, 3), identical_null_mean=round(sum(neq) / NP / n, 3), p_identical=round((sum(v >= eq for v in neq) + 1) / (NP + 1), 4),
                examples=[dict(pair=list(p), words=ws[:6], a=[" ".join(D[p[0]][1][w]) for w in ws[:6]], b=[" ".join(D[p[1]][1][w]) for w in ws[:6]]) for p, ws in sorted(P.items(), key=lambda kv: -len(kv[1]))[:6]])
res = {}
for site in ("KN", "PY"):
    D = {d.id: amounts(d.tokens) for d in aegean.load("damos") if d.id[:2] == site}; res[site] = run(D, 294)
    if site == "PY":
        ser = lambda k: k.split()[1]; res["PY_En_Eo_Eb_Ep"] = run(D, 295, keep=lambda p: {ser(p[0]), ser(p[1])} in ({"En", "Eo"}, {"Eb", "Ep"}))
res["P1"] = dict(holds=res["PY"].get("p", 1) < 0.01); r = res["PY_En_Eo_Eb_Ep"]; res["P2"] = dict(holds=r.get("identical_share", 0) >= 0.5); res["P3"] = dict(holds=res["KN"].get("p", 1) < 0.05)
_p = os.environ.get("OUT") or ROOT + "/data/z294_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
