"""P30 Z9 (pre-registered 10 Dec 2026 12:53Z): brute-force subset sums. For every use of a recurring word followed by
a number, is that number the sum of some contiguous run of 2+ earlier entries in the same document? Targets: the 6
stable 'transaction' words from Z5-Z7 (KA-PA, KU-NI-SU, SA-RO, DA-ME, PA3-NI-NA, I-KA); reference: KU-RO and PO-TO-KU-RO.
Null: each use's outcome is compared with uses of other recurring words that have the same number of earlier entries
(strata 2-3, 4-6, 7-10, 11+), by drawing one such use per target use (10,000 draws). Linear B evidence: to-so the same way.
Writes data/z9_subset_sums.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, random
import aegean
FR = {"¹⁄₂": .5, "¹⁄₄": .25, "¹⁄₈": .125, "¹⁄₃": 1/3, "²⁄₃": 2/3, "³⁄₄": .75, "¹⁄₅": .2, "¹⁄₆": 1/6, "⅝": .625, "¹⁄₁₀": .1, "¹⁄₁₆": 1/16, "³⁄₈": .375, "¹⁄₃₂": 1/32}
def val(tx):
    tx = tx.replace("≈", "").strip()
    if re.fullmatch(r"\d+", tx): return float(tx)
    return FR.get(tx)
def uses(corpus, keep, clean):
    U = []
    for d in aegean.load(corpus):
        if not keep(d): continue
        T = list(d.tokens); entries = []; i = 0
        while i < len(T):
            t = T[i]
            if t.kind.value == "word":
                j = i + 1; v = 0.0; got = False
                while j < len(T) and T[j].kind.value in ("numeral", "logogram", "separator", "unknown"):
                    if T[j].kind.value == "numeral":
                        x = val(T[j].text)
                        if x is None: got = None; break
                        v += x; got = got is not None
                    elif T[j].kind.value == "logogram" and got: break
                    j += 1
                if got and clean(t.text):
                    prev = [e for e in entries]
                    hit = any(abs(sum(prev[a:b]) - v) < 1e-6 for a in range(len(prev)) for b in range(a + 2, len(prev) + 1))
                    U.append(dict(word=t.text, doc=d.id, n_prev=len(prev), hit=hit, value=v))
                if got: entries.append(v)
                i = j if j > i else i + 1
            else: i += 1
    return U
clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
def stratum(n): return None if n < 2 else 0 if n <= 3 else 1 if n <= 6 else 2 if n <= 10 else 3
def test(U, targets, rng, ndocs):
    rec = {w for w in ndocs if len(ndocs[w]) >= 2}
    T = [u for u in U if u["word"] in targets and stratum(u["n_prev"]) is not None]
    pool = collections.defaultdict(list)
    for u in U:
        if u["word"] not in targets and u["word"] in rec and stratum(u["n_prev"]) is not None: pool[stratum(u["n_prev"])].append(u["hit"])
    T = [u for u in T if pool[stratum(u["n_prev"])]]
    obs = sum(u["hit"] for u in T)
    null = [sum(rng.choice(pool[stratum(u["n_prev"])]) for u in T) for _ in range(10000)]
    return dict(uses=len(T), hits=obs, null_mean=round(sum(null) / len(null), 2), p=round((1 + sum(x >= obs for x in null)) / 10001, 4),
                by_word={w: [int(u["hit"]) for u in T if u["word"] == w] for w in sorted({u["word"] for u in T})},
                hits_list=[(u["word"], u["doc"], u["value"]) for u in T if u["hit"]])
rng = random.Random(9); out = {}
UA = uses("lineara", lambda d: True, clean); nd = collections.defaultdict(set)
for u in UA: nd[u["word"]].add(u["doc"])
for d in aegean.load("lineara"):
    for t in d.tokens:
        if t.kind.value == "word": nd[t.text].add(d.id)
TG = {"KA-PA", "KU-NI-SU", "SA-RO", "DA-ME", "PA₃-NI-NA", "I-KA"}
out["Linear A targets"] = test(UA, TG, rng, nd); out["Linear A KU-RO, PO-TO-KU-RO"] = test(UA, {"KU-RO", "PO-TO-KU-RO"}, rng, nd)
for site in ("Knossos", "Pylos"):
    UB = uses("damos", lambda d, s=site: d.meta.site == s, clean); nb = collections.defaultdict(set)
    for u in UB: nb[u["word"]].add(u["doc"])
    for k in ("to-so", "to-so-de"): nb[k] |= {"x", "y"}
    out[f"Linear B {site} to-so"] = test(UB, {"to-so", "to-so-de", "to-sa"}, rng, nb)
json.dump(out, open(ROOT + "/data/z9_subset_sums.json", "w"), indent=1, ensure_ascii=False)
for k, v in out.items(): print(k, {x: v[x] for x in ("uses", "hits", "null_mean", "p")}, v["by_word"] if "targets" in k else "", v["hits_list"][:8] if "targets" in k else "")
