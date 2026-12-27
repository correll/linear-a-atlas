"""Division of labour among scribes (key data/scribe_labour_key.json). Writes data/scribe_labour.json, with the tablets for the
figures. Tablets, classes and samples as in net/goods_by_hand.py. Run: ATLAS_ROOT=<repo> python analysis/net/scribe_labour.py"""
import os, sys, re, json, random, collections, contextlib, io
import numpy as np
from multiprocessing import Pool
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/net"); os.environ["NORELIG"] = "1"
import goods_by_hand as GB
g = GB.g; W = 10
def arr(T):
    C = sorted({c for t in T for c in t[2]}); P = np.array([[(c in t[2]) / len(t[2]) for c in C] for t in T]); return P, np.unique([t[0] for t in T], return_inverse=True)[1]
def H(p): p = p[p > 0]; return -(p * np.log(p)).sum()
def info(P, hh):   # hh: (k, tablets) scribe labels, returns I/H(goods) per row
    n = len(P); k = hh.max() + 1; O = np.eye(k)[hh]; Q = np.einsum("bth,tc->bhc", O, P) / n; b = P.sum(0) / n; a = Q.sum(2, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"): x = np.where(Q > 0, Q * np.log(Q / (a * b)), 0)
    return x.sum((1, 2)) / H(b)
def index(T, rng, k):
    P, h = arr(T); o = info(P, h[None])[0]; z = np.concatenate([info(P, np.array([rng.permutation(h) for _ in range(min(k, 2000))])) for _ in range(max(1, k // 2000))]); return o, z
def share(T): M, h, iu = GB.prep(T); q = h[iu[0]] == h[iu[1]]; return float(M[q].mean()), float(M[~q].mean())
def relabel(T, f, r):
    i = [j for j in range(len(T)) if r.random() < f]; h = [T[j][0] for j in i]; r.shuffle(h); T = list(T)
    for j, x in zip(i, h): T[j] = (x,) + tuple(T[j][1:])
    return T
def job(a):
    kind, name, f, n, prof = a; s = f"scribe_labour {kind} {name} {f} {n}"; g["rng"] = random.Random(s); r = random.Random(s + "r"); rng = np.random.default_rng(abs(int.from_bytes(s.encode()[-7:], "big")))
    T = [t for t in g["LB"][name] if t[2]]; m = g["matched_relaxed" if " " in name else "matched"]; out = []
    for _ in range(1000 if kind == "main" else 200):
        X = m(T, prof)
        if f: X = relabel(X, f, r)
        if kind == "main": o, z = index(X, rng, 50); out.append(((o - z.mean()) / (1 - z.mean()), GB.agree(X), *share(X)))
        else: out.append((GB.agree(X),))
    return (kind, name, f), out
def with_ids(corpus, keep, hand, want):   # the same tablets with their names, checked against the lists of specialisation.py
    T = collections.defaultdict(lambda: [None, set(), collections.OrderedDict()])
    for d in g["aegean"].load(corpus):
        h = hand(d) if keep(d) else None
        if not h: continue
        t = T[re.sub(r"[a-e]$", "", d.id.split("+")[0].strip())]; t[0] = h; t[1] |= {x.text for x in d.tokens if x.kind.value == "word" and g["clean"](x.text)}
        for x in d.tokens:
            if g["is_good"](x) and g["coarse"](x.text): t[2].setdefault(g["coarse"](x.text), x.text)
    R = [(k, v[0], list(v[2])) for k, v in T.items() if v[2]]; f = lambda q: sorted((a, sorted(b)) for a, b in q)
    assert f([(a, b) for _, a, b in R]) == f([(t[0], t[2]) for t in want if t[2]]); return R
def contrary():
    s = open(ROOT + "/analysis/co/story_genres_lb.py").read(); i = s.rindex("; json.dump(out"); L = {"__name__": "x", "__file__": ROOT + "/analysis/co/story_genres_lb.py"}; sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis")
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(s[:i], "story_genres_lb", "exec"), L)
    r = random.Random(67); J = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; O = {x["id"]: x for x in json.load(open(ROOT + "/data/objects.json"))}; lb = {k: collections.defaultdict(list) for k in ("KN", "PY")}; out = {}
    def spec(G):
        D = [x for v in G for x in v]; base = collections.Counter(D).most_common(1)[0][1] / len(D); return sum(collections.Counter(v[:i] + v[i+1:]).most_common(1)[0][0] == x for v in G for i, x in enumerate(v)) / len(D) - base
    for d in g["aegean"].load("damos"):
        if d.id[:2] in lb and getattr(d.meta, "scribe", None): lb[d.id[:2]][str(d.meta.scribe)].append(L["guess"](d))
    for tag, ok in (("all", lambda x: True), ("without_other", lambda x: x != "other")):
        G = collections.defaultdict(list)
        for k, v in sorted(J.items()):
            if v["site"] == "Haghia Triada" and O.get(k, {}).get("scribe") and ok(v["guessed"]): G[O[k]["scribe"]].append(v["guessed"])
        G = [v for v in G.values() if len(v) > 1]; sz = sorted(map(len, G)); h = spec(G); out[tag] = dict(documents=sum(sz), scribes=len(sz), haghia_triada=round(h, 3))
        for k in lb:
            B = [x for x in ([y for y in v if ok(y)] for _, v in sorted(lb[k].items())) if len(x) > 1]; v = np.array([spec([r.sample(x, max(2, min(n, len(x)))) for x, n in zip(r.sample(B, len(sz)), sz)]) for _ in range(2000)])
            out[tag][k] = dict(mean=round(float(v.mean()), 3), p5=round(float(np.percentile(v, 5)), 3), p95=round(float(np.percentile(v, 95)), 3), share_as_low=round(float((v <= h).mean()), 4))
    return out
if __name__ == "__main__":
    q = lambda v: dict(mean=round(float(v.mean()), 4), p5=round(float(np.percentile(v, 5)), 4), p95=round(float(np.percentile(v, 95)), 4), lowest=round(float(v.min()), 4)); names = ("KN", "PY", "PY Room 8", "KN I3")
    T = sorted((t for t in g["LA"]["HT"] if t[2]), key=GB.key); prof = g["profile"](T); rng = np.random.default_rng(1227); o, z = index(T, rng, 100000); D = (o - z.mean()) / (1 - z.mean()); K = GB.agree(T); s = share(T)
    out = dict(haghia_triada=dict(tablets=len(T), scribes=len(prof), profile=prof, index_raw=round(float(o), 4), index=round(float(D), 4), p=round(float((1 + (z >= o).sum()) / (1 + len(z))), 4), agreement=round(K, 4), same=round(s[0], 4), different=round(s[1], 4)), archives={}, noise={}, left_out={})
    jobs = [("main", n, 0, i, prof) for n in names for i in range(10)] + [("noise", n, f, i, prof) for n in ("KN", "PY") for f in (0, .25, .5, .75, 1) for i in range(10)]; R = collections.defaultdict(list)
    with Pool(W) as p:
        for k, v in p.imap_unordered(job, jobs): R[k] += v
    for n in names:
        v = np.array(R["main", n, 0]); out["archives"][n] = dict(samples=len(v), index=q(v[:, 0]), index_as_low=int((v[:, 0] <= D).sum()), agreement=q(v[:, 1]), agreement_as_low=int((v[:, 1] <= K).sum()), same=q(v[:, 2]), different=q(v[:, 3]), histogram=np.histogram(v[:, 0], bins=np.linspace(-.2, 1, 61))[0].tolist())
    for (k, n, f), v in sorted(R.items()):
        if k == "noise": out["noise"].setdefault(n, {})[str(f)] = q(np.array(v)[:, 0])
    for h in sorted({t[0] for t in T if sum(u[0] == t[0] for u in T) > 2}):
        X = [t for t in T if t[0] != h]; a, b = index(X, rng, 2000); out["left_out"][h] = dict(index=round(float((a - b.mean()) / (1 - b.mean())), 4), agreement=round(GB.agree(X), 4))
    A = out["archives"]; out["contrast_holds"] = all(D < A[n]["index"]["p5"] for n in names); out["preference_shown"] = out["haghia_triada"]["p"] < .05
    ids = dict(HT=with_ids("lineara", lambda d: d.id.startswith("HT") and g["tab_kind"](d), lambda d: d.meta.scribe, g["LA"]["HT"])); sc = lambda d: d.meta.scribe.replace("?", "").strip() or None
    for n in ("KN", "PY"):   # the sample nearest the mean agreement among 1,000, for the figure
        B = with_ids("damos", lambda d, n=n: d.id.startswith(n), sc, g["LB"][n]); Q = [(h, i, c) for i, h, c in B]; g["rng"] = random.Random("figure " + n); S = [g["matched"](Q, prof) for _ in range(1000)]; ids[n + "_sample"] = [(i, h, c) for h, i, c in min(S, key=lambda X: abs(GB.agree([(h, (), set(c)) for h, i, c in X]) - A[n]["agreement"]["mean"]))]
    out["tablets"] = ids; out["contrary_test"] = contrary(); json.dump(out, open(ROOT + "/data/" + os.environ.get("OUTF", "scribe_labour") + ".json", "w"), indent=1, ensure_ascii=False); print(json.dumps({k: v for k, v in out.items() if k != "tablets"}, indent=0)[:6000])
