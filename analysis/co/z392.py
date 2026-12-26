"""Z392 (data/z392_key.json): Z387 with a sharper statistic (each shared name counts by how improbable its sound pattern
is), a larger Greek list (Homer and Pausanias, Perseus) and the names of Nuzi (Gelb, Purves and MacRae 1943; mostly
Hurrian). Known answers: Pylos, Late Babylonian Uruk, the Amarna vassals. Writes data/z392_result.json."""
import os, sys, json, re, math, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import z387 as z
from lbspell import lbspell
NN = int(os.environ.get("NN", 1000)); L = z.LEX + "names/"
cln = lambda n: re.sub(r"[\d_(){}\[\]?]", "", n)
N = {k: [cln(x) for x in v] for k, v in z.NAMES.items()}
N["Greek"] = N["Greek"] + json.load(open(L + "greek_names_homer_pausanias.json")); N["Nuzi (mostly Hurrian)"] = json.load(open(L + "nuzi_names.json"))
def seqs(names): s = {z.norm(lbspell(n)) for n in names}; s.discard(None); return sorted(s)
SEQ = {k: seqs(v) for k, v in N.items()}
site = collections.defaultdict(set)
for d in z.damos:
    for t in d.tokens:
        if t.kind.value == "word": site[t.text].add(d.id[:2])
per = [w for w, k in z.key.items() if k == "person"]
PY = z.types([w for w in per if "PY" in site[w]]); KN = z.types([w for w in per if "PY" not in site[w]])
AM = seqs([cln(x) for x in z.orac("aemw-amarna.zip", "aemw/amarna/gloss-qpn.json")])
SETS = {k: {z.whole(t) for t in v} for k, v in SEQ.items()}
REF = {"ref: Knossos persons (Linear B)": {z.whole(t) for t in KN}, "ref: Pylos persons (Linear B)": {z.whole(t) for t in PY}}
class LM:
    def __init__(s, q):
        s.F = collections.Counter(t[0] for t in q); s.n = len(q); s.T = collections.Counter(); s.U = collections.Counter()
        for t in q:
            for a, b in zip(t, t[1:]): s.T[a, b] += 1; s.U[a] += 1
    def w(s, t): return -math.log10(max(s.F[t[0]], .5) / s.n) - sum(math.log10((s.T[a, b] + .1) / (s.U[a] + 5)) for a, b in zip(t, t[1:]))
def test(q, seed, nn=NN, drop=(), ref=False):
    lm = LM(q); rng = random.Random(seed); S = {k: v for k, v in {**SETS, **(REF if ref else {})}.items() if k not in drop}
    def sc(Q):
        o = dict.fromkeys(S, 0.0)
        for t in Q:
            h = z.whole(t); hit = [k for k in S if h in S[k]]
            if hit:
                w = lm.w(t)
                for k in hit: o[k] += w
        return o
    o = sc(q); G = [sc(z.gen(q, rng)) for _ in range(nn)]; r = {}
    for k in S:
        g = np.array([x[k] for x in G]); r[k] = dict(names=sum(z.whole(t) in S[k] for t in q), obs=round(o[k], 1), exp=round(float(g.mean()), 1), z=round(float((o[k] - g.mean()) / (g.std() + 1e-9)), 2), p=round(float((1 + (g >= o[k]).sum()) / (nn + 1)), 4))
    return dict(sorted(r.items(), key=lambda x: -x[1]["z"]))
def show(nm, r): print(nm, {k: (v["names"], v["obs"], v["exp"], v["z"], v["p"]) for k, v in r.items()}, flush=True)
if __name__ == "__main__":
    B = len(SETS); res = {"test": "Z392", "onomastica": {k: len(v) for k, v in SETS.items()}, "known_answers": {}}
    KA = {"Pylos persons (Linear B)": (PY, "Greek", ()), "Late Babylonian Uruk": (SEQ["Late Babylonian"], "Neo-Assyrian archives", ("Late Babylonian",)), "Amarna vassals": (AM, "Ugarit archives (Semitic, Hurrian)", ())}
    for i, (nm, (q, right, drop)) in enumerate(KA.items()):
        r = test(q, i, drop=drop); res["known_answers"][nm] = dict(n=len(q), right=right, top=next(iter(r)), p_right=r[right]["p"], ok=next(iter(r)) == right and r[right]["p"] < .05, table=r); show(nm, r)
    r = test(SEQ["Nuzi (mostly Hurrian)"], 9, 300, drop=("Nuzi (mostly Hurrian)",)); res["extra_nuzi_as_query"] = r; show("Nuzi", r)
    res["gate"] = "PASS" if all(v["ok"] for v in res["known_answers"].values()) else "FAIL"; print("gate", res["gate"], res["onomastica"])
    # power at Linear A's size: known names diluted with pseudo-words of the same sound pattern
    rng = random.Random(5); res["power"] = {}
    for nm, q, right, drop in (("Amarna vassals", AM, "Ugarit archives (Semitic, Hurrian)", ()), ("Late Babylonian Uruk", SEQ["Late Babylonian"], "Neo-Assyrian archives", ("Late Babylonian",))):
        for f in (.2, .3, .4, .6, .8, 1.0):
            m = min(int(f * len(z.LAW)), len(q)); hit = 0; D = 24
            for s in range(D):
                a = rng.sample(q, m); pad = []
                while len(pad) < len(z.LAW) - m: pad += [t for t in z.gen(q, rng) if t not in set(q)]
                hit += test(sorted(set(a + pad[:len(z.LAW) - m])), s, 220, drop=drop)[right]["p"] < .05 / B
            res["power"][f"{nm}, {m} real names of {len(z.LAW)}"] = round(hit / D, 2)
            if m == len(q): break
    print(res["power"], flush=True)
    for nm, q in (("linear_a_account_words", z.LAW), ("linear_a_ledger_names", z.LAN)):
        r = test(q, 77, 2 * NN, ref=True); res[nm] = r; res[nm + "_supported"] = [k for k, v in r.items() if not k.startswith("ref") and v["p"] < .05 / B]; show(nm, r)
    res["verdict"] = "NOT USABLE" if res["gate"] == "FAIL" else ("SUPPORTED: " + ", ".join(res["linear_a_account_words_supported"]) if res["linear_a_account_words_supported"] else "NO PEOPLE SUPPORTED"); print(res["verdict"])
    json.dump(res, open(ROOT + "/data/z392_result.json", "w"), indent=1, ensure_ascii=False)
