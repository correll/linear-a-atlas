"""The Linear A results of the paper that are not word classes, counted from the corpus as it stands: do hands keep to their goods
(Haghia Triada), do findspots (Haghia Triada), does a seal go with one hand (Haghia Triada, Khania), do the words of the offering formula keep one order. Run by
analysis/add_artifact.py on both sides of a comparison (writes data/_questions.json of the scratch copy; --print shows the figures instead), so that a new artifact shows at once whether it
changes them. With --jackknife every document that bears on a result is left out in turn (data/questions_jackknife.json).
The statistics are those of net/goods_by_hand.py (one class per tablet, the exact mean over the picks), net/scribe_seal*.py
and co/z235.py P1; the Linear B figures they are compared with are read as stored, since a Linear A document does not move them."""
import os, sys, json, re, collections, itertools
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
import aegean
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
SP, SS, FP = J("goods_by_hand")["archives"], J("scribe_seal"), J("z349_result")["archives"]["KN"]["sets"]
s = open(ROOT + "/analysis/net/specialisation.py").read(); ns = dict(re=re); exec(s[s.index("COARSE = ["):s.index("def tab_kind")], ns); coarse, is_good = ns["coarse"], ns["is_good"]
def role(w):
    if "*301" in w and ("TA-I" in w or w.startswith("TA-NA-I") or w.startswith("A-NA-TI")): return 0
    if re.search(r"SA-SA-RA|SA-SA-\*802", w) or w in ("JA-SA-SA", "JA-SA-SA-RA", "A-SA-SA-RA"): return 2
    if re.search(r"U-NA-.*KA", w) or w.startswith("U-NA-KA"): return 3
    if w.startswith("I-PI-NA-M") or w == "I-PI": return 4
    if w.startswith("SI-RU"): return 5
def kap(P):
    """chance-corrected agreement of pairs (actor, target)"""
    c2 = lambda C: sum(v * (v - 1) / 2 for v in C.values()); n = len(P); a, t, at = (collections.Counter(x) for x in ([p[0] for p in P], [p[1] for p in P], P)); same = c2(a); tot = n * (n - 1) / 2
    if not same or same == tot: return None
    ps = c2(at) / same; pd = (c2(t) - c2(at)) / (tot - same); return None if pd >= 1 else (ps - pd) / (1 - pd)
def goods_items(docs):
    T = collections.defaultdict(lambda: [None, set()])
    for d in docs:
        if re.match(r"^HT\d", d.id) and d.meta.scribe: t = T[re.sub(r"[a-e]$", "", d.id.split("+")[0].strip())]; t[0] = d.meta.scribe; t[1] |= {coarse(x.text) for x in d.tokens if is_good(x)} - {None}
    return {k: (h, g) for k, (h, g) in T.items() if g}
def place_items(docs):   # tablets with goods from findspots with two or more of them, as in co/z349.py
    T = collections.defaultdict(lambda: [None, set()])
    for d in docs:
        p = (d.meta.findspot or "").strip()
        if re.match(r"^HT\d", d.id) and p: t = T[re.sub(r"[a-e]$", "", d.id.split("+")[0].strip())]; t[0] = p; t[1] |= {coarse(x.text) for x in d.tokens if is_good(x)} - {None}
    T = {k: (p, g) for k, (p, g) in T.items() if g}; c = collections.Counter(p for p, _g in T.values()); return {k: v for k, v in T.items() if c[v[0]] >= 2}
def places(T):   # equal lists of goods count as fully alike
    same, diff = [], []
    for (h, a), (k, b) in itertools.combinations(T.values(), 2): (same if h == k else diff).append(len(a & b) / (len(a) * len(b)) ** .5)
    s_, d_ = np.mean(same), np.mean(diff); return float((s_ - d_) / (1 - d_))
def goods(T):
    same, diff = [], []
    for (h, a), (k, b) in itertools.combinations(T.values(), 2): (same if h == k else diff).append(len(a & b) / len(a) / len(b))
    s_, d_ = np.mean(same), np.mean(diff); return float((s_ - d_) / (1 - d_))
def seal_items(objs):
    S = J("khania_seals")["objects"]; hand = lambda s: re.sub(r"^H Wc", "KH Wc", s).replace("KH Wa Scribe", "KH Scribe").replace("KH Wc Scribe", "KH Scribe"); out = dict(HT={}, KH={})
    for o in objs:
        if not o.get("scribe"): continue
        if o["site"] == "Haghia Triada" and o["object"] == "Nodule" and o.get("seal"): out["HT"][o["id"]] = (o["seal"], o["scribe"])
        seal = (S.get(o["id"]) or {}).get("seal") or (o.get("seal") if o.get("new") else None)
        if o["site"] == "Khania" and seal: out["KH"][o["id"]] = (seal, hand(o["scribe"]))
    return out
def order_items(objs, words):
    out = {}; F = {r["id"] for r in J("formula")}
    for o in objs:
        if o["id"] not in F and not (o.get("group") or "").startswith("Religious"): continue
        ws = words.get(o["id"], []); r = [role(w) for w in ws]; seq = [x for x in r if x is not None]   # families told by their signs only (Z373); the word after the opening word is no role, since its place defines it
        if len(set(seq)) >= 2: out[o["id"]] = seq
    return out
inv = lambda q: sum(q[i] > q[j] for i in range(len(q)) for j in range(i + 1, len(q)))
def load():
    docs = list(aegean.load("lineara")); objs = J("objects"); words = {o["id"]: (o.get("words") or "").split() for o in objs}; return goods_items(docs), seal_items(objs), order_items(objs, words), docs
def report(G, S, Q, P):
    k = goods(G); f = places(P); h, c = kap(list(S["HT"].values())), kap(list(S["KH"].values())); lo = min(SP["KN"]["p5"], SP["PY"]["p5"]); r3 = lambda x: None if x is None else round(x, 3)
    return {"hands keep to their goods, Haghia Triada": dict(value=r3(k), n=len(G), unit="tablets with a hand and goods", compared_with=f"Knossos {SP['KN']['mean']:.2f}, Pylos {SP['PY']['mean']:.2f}; lowest 5% of samples {lo:.2f}", result="no departments, if the attributed hands are right" if k < lo else "not decided", numbers=dict(k=r3(k), limit=lo)),
            "findspots keep to their goods, Haghia Triada": dict(value=r3(f), n=len(P), unit="tablets with goods and a findspot", compared_with=f"Knossos {FP['mean']:.2f}; lowest 5% of samples {FP['p5']:.2f}", result="goods not kept apart by place, unlike Knossos" if f < FP["p5"] else "not decided"),
            "a seal goes with one hand, Haghia Triada": dict(value=r3(h), n=len(S["HT"]), unit="nodules with a seal and a hand", compared_with="1 = one hand per seal", result="several hands per seal" if h < 1 else "one hand per seal"),
            "a seal goes with one hand, Khania": dict(value=r3(c), n=len(S["KH"]), unit="sealed objects with a hand", compared_with=f"Haghia Triada at Khania's profile {SS['Khania']['HT at Khania profile']['p5']:.2f} to {SS['Khania']['HT at Khania profile']['p95']:.2f}", result="as at Haghia Triada" if SS["Khania"]["HT at Khania profile"]["p5"] <= c <= SS["Khania"]["HT at Khania profile"]["p95"] else "differs from Haghia Triada"),
            "order of the offering formula": dict(value=sum(map(inv, Q.values())), n=len(Q), unit="texts with two or more of its words", compared_with="0 = one order", result="one order" if not any(map(inv, Q.values())) else "order broken in " + ", ".join(d for d in Q if inv(Q[d])))}
if __name__ == "__main__":
    G, S, Q, docs = load(); R = report(G, S, Q, place_items(docs))
    if "--jackknife" in sys.argv:
        out = {}
        for name, items, f in (("hands keep to their goods, Haghia Triada", G, goods), ("a seal goes with one hand, Haghia Triada", S["HT"], lambda d: kap(list(d.values()))), ("a seal goes with one hand, Khania", S["KH"], lambda d: kap(list(d.values())))):
            v = {k: f({a: b for a, b in items.items() if a != k}) for k in items}; m, M = min(v, key=v.get), max(v, key=v.get); base = f(items); big = max(v, key=lambda k: abs(v[k] - base))
            out[name] = dict(all=round(base, 4), documents=len(items), lowest=[m, round(v[m], 4)], highest=[M, round(v[M], 4)], largest_change=[big, round(v[big] - base, 4)], median_change=round(float(np.median([abs(x - base) for x in v.values()])), 4))
        g = np.random.default_rng(339); C = [x for _k, (h, a) in sorted(G.items()) for x in sorted(a)]; need = []   # how many further tablets, all by new hands that keep to one class each (three tablets a hand), lift the value to the limit
        for _ in range(500):
            T = dict(G); m = 0
            while goods(T) < min(SP["KN"]["p5"], SP["PY"]["p5"]):
                c = C[g.integers(len(C))]
                for j in range(3): T[f"new{m}"] = (f"new hand {m // 3}", {c}); m += 1
            need.append(m)
        json.dump(dict(tablets_needed=dict(median=int(np.median(need)), p5=int(np.quantile(need, .05)), p95=int(np.quantile(need, .95)), draws=500, rule="new hands, three tablets each, one class per hand drawn from the present mix"), departments=dict(tablets=len(G), hands=len({h for h, _g in G.values()}), one_hand_left_out=(lambda v: dict(lowest=list(min(v, key=lambda x: x[1])), highest=list(max(v, key=lambda x: x[1]))))([(h, round(float(goods({d: x for d, x in G.items() if x[0] != h})), 4)) for h in sorted({x[0] for x in G.values()})])), note="each document that bears on a result left out in turn; description, no test", limit_departments=min(SP["KN"]["p5"], SP["PY"]["p5"]), results=out, present=R), open(ROOT + "/data/questions_jackknife.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1))
    elif "--print" in sys.argv: print(json.dumps(R, indent=1, ensure_ascii=False))
    else: json.dump(R, open(ROOT + "/data/_questions.json", "w"), indent=1, ensure_ascii=False)
