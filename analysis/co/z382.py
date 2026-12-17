"""Z382 (key data/z382_key.json): how many labels of the Linear A ledger depend on its form? The ledger multiplies hit rates over a flat prior. Here
every measured clue (usage, list, unit list, people count, entry slot) enters instead as P(observation | class), the form of Z367, with the tables
measured on all key words of the 200 Linear B cuts; clues of fixed rate keep their rate, which over a flat prior is the same in both forms.
Arms: ledger form with the rates of the same cuts (the step of the rates alone); likelihoods with a flat prior, an absent clue counting as an
observation (the primary arm, as tested on Linear B); the same with absent clues left out; the primary arm with Linear B's class frequencies as prior.
Writes data/z382_result.json. 'dry': sizes and the check that the ledger's own code gives the stored ledger."""
import os, sys, json, math, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv[1:]; s = open(ROOT + "/analysis/co/z367.py").read(); a = "if DRY: print("; assert s.count(a) == 1; b = 'DRY = "dry" in sys.argv[1:]'; assert s.count(b) == 1
sys.argv = ["z367"]; Z = {"__name__": "x"}; exec(compile(s[:s.index(a)], "z367", "exec"), Z)
G, table, UR, KW, K5, FACT = (Z[k] for k in ("G", "table", "UR", "KW", "K5", "FACT")); ledger, measure = G["G"]["ledger"], G["measure"]
E = json.load(open(ROOT + "/data/evidence.json")); ROWS = [r for r in E["rows"] if r["hit_rate"] is not None]; L0 = E["ledger"]; by = collections.defaultdict(list); [by[r["word"]].append(r) for r in ROWS]; N = collections.Counter({w: x["uses"] for w, x in L0.items()})
def key(r, unit):
    """the observation of a measured clue on Linear A, in the terms of the Linear B tables"""
    f, v = r["factor"], str(r["value"])
    if f == "usage": return (r["kind"], UR.range_of(float(v)))
    if f == "list": return (r["kind"], v.replace(" (second round)", "") + (" | in" if unit else " | out"))
    if f == "entry slot": return "6+" if "6 or more" in v else "5"
    return "yes"
def split(w): return [r for r in by[w] if r["factor"] in FACT], [r for r in by[w] if r["factor"] not in FACT]
def obs(M):
    F = {r["factor"] for r in M}; o = {f: "none" for f in FACT}
    if F & {"list", "unit list"}: del o["entry slot"]
    for r in M: o[r["factor"]] = key(r, "unit list" in F)
    return o
base = {w: dict(label=x["label"], p=x["label_p"]) for w, x in L0.items()}; chk, _ = ledger([dict(r) for r in ROWS], N); same = sum(chk[w]["label"] == L0[w]["label"] and abs(chk[w]["label_p"] - L0[w]["label_p"]) < .0015 for w in L0)
T, pr = table(set(KW)); unseen = collections.Counter(f"{f}: {o}" for w in by for M, _F in [split(w)] if M for f, o in obs(M).items() if (f, o) not in T)
print("words", len(by), "with a measured clue", sum(bool(split(w)[0]) for w in by), "ledger reproduced for", same, "of", len(L0), "observations without a Linear B table", dict(unseen)); assert same == len(L0)
if DRY: sys.exit()
def label(p5, name):
    k = int(np.argmax(p5)); return dict(label=K5[k], p=float(p5[k])) if p5[k] >= .8 or not (name >= .5 and name >= p5[k]) else dict(label="name", p=float(name))
def like(prior, absent):
    out = {}
    for w in by:
        M, F = split(w); L = np.array(prior if M else np.full(5, math.log(.2)), float)
        for r in F: h = min(max(r["hit_rate"], .01), .99); L += np.array([math.log(h if k == r["kind"] else (1 - h) / 4) for k in K5])
        if M: L += sum(T.get((f, o), T[f, None]) for f, o in obs(M).items() if absent or o != "none")
        p = np.exp(L - L.max()); p /= p.sum(); out[w] = label(p, p[0] + p[1])
    return out
def ownform():
    q = measure(set(KW)); R = []
    for w in by:
        U = any(r["factor"] == "unit list" for r in by[w]); V = any(r["factor"] == "list" for r in by[w])
        for r in by[w]:
            x = dict(r); f = r["factor"]
            if f in FACT:
                y = float(r["value"]) if f == "usage" else key(r, U)[1] if f == "list" else ("with list" if V else "alone") if f == "unit list" else "" if f == "people count" else key(r, U)
                if f == "list": x["value"] = y
                x["hit_rate"] = round(q[(f, y)], 3)
            R.append(x)
    const = dict(SE=dict(coarse_rates=dict(list={k[1]: v for k, v in q.items() if k[0] == "class list"}, unit_list=q.get(("class unit list", "with list"), .5))), SL={}, _XO={}, _XE={"unit list, no list vote | person, title or place": dict(share=q.get(("class unit list", "alone"), .5))}, _XC={"unit only": 1}, _PCRATE=round(q.get(("people count", ""), .5), 3))
    L, _ = ledger(R, N, **const); return {w: dict(label=x["label"], p=x["label_p"]) for w, x in L.items()}
F5 = np.full(5, math.log(.2)); ARMS = {"ledger form, rates of the cuts": ownform(), "likelihoods, flat prior": like(F5, True), "likelihoods, flat prior, absent clues left out": like(F5, False), "likelihoods, Linear B class frequencies": like(pr, True)}
at = {w for w in base if base[w]["p"] >= .8}; NM = {"person", "place", "name"}; compatible = lambda a, b: a == b or (a in NM and b in NM and "name" in (a, b)); fixed = {w for w in at if not split(w)[0]}
out = dict(test="Z382", words_at_80=len(at), on_fixed_rates_alone=len(fixed), linear_b_class_frequencies={k: round(float(math.exp(v)), 3) for k, v in zip(K5, pr)}, unseen=dict(unseen), arms={})
for a, L in ARMS.items():
    new = {w for w in L if L[w]["p"] >= .8}; keep = {w for w in at if w in new and compatible(base[w]["label"], L[w]["label"])}; m = at - fixed
    out["arms"][a] = dict(words_at_80=len(new), by_label=dict(collections.Counter(L[w]["label"] for w in new).most_common()), kept=len(keep), kept_share=round(len(keep) / len(at), 3), kept_with_the_same_label=sum(L[w]["label"] == base[w]["label"] for w in keep), measured=len(m), measured_kept=len(keep & m), measured_kept_share=round(len(keep & m) / len(m), 3), below_80=len(at - new), lowest=sorted((round(L[w]["p"], 2), w) for w in at - new)[:8],
        other_class_at_80=sorted((w, base[w]["label"], L[w]["label"], round(L[w]["p"], 2)) for w in at & new - keep), new_at_80=len(new - at), new_words=sorted((w, L[w]["label"], round(L[w]["p"], 2), base[w]["label"], base[w]["p"]) for w in new - at), kept_words=sorted(keep))
P = out["arms"]["likelihoods, flat prior"]; s_ = P["measured_kept_share"]; out["verdict"] = "ROBUST" if s_ >= .9 else "PARTLY DEPENDENT ON THE FORM" if s_ >= .7 else "DEPENDENT ON THE FORM"
out["in_all_arms"] = sorted(set.intersection(*(set(v["kept_words"]) for v in out["arms"].values()))); out["n_in_all_arms"] = len(out["in_all_arms"])
out["predictions"] = dict(P1=out["verdict"] == "PARTLY DEPENDENT ON THE FORM", P2=not P["other_class_at_80"], P3=P["words_at_80"] > len(at)); json.dump(out, open(ROOT + "/data/z382_result.json", "w"), indent=1, ensure_ascii=False)
for v in out["arms"].values(): v.pop("kept_words")
print(json.dumps(out, indent=1, ensure_ascii=False)[:9000])
