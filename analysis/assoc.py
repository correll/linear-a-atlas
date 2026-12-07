"""Word <-> context associations ('statistical side-by-side').

Known-meaning contexts: commodity logograms on the same document and right after the word,
site type (from the literature profiles), object type. For each word in 3+ documents, a one-sided
hypergeometric test against the base rate; Benjamini-Hochberg false discovery rate over all tests.
"""
import json, math, collections
import aegean

ins = {d["id"]: d for d in json.load(open("out/inscriptions.json"))}
sites = {s["site"]: s for s in json.load(open("out/sites.json"))}
docs = [d for d in aegean.load("lineara") if d.id in ins]
COMM = {"GRA": "grain", "VIN": "wine", "OLE": "oil", "OLIV": "olives", "CYP": "cyperus", "VIR": "men", "CAP": "goats",
        "NI": "figs", "FIC": "figs", "OVIS": "sheep", "*308": "*308 (commodity)", "*304": "*304 (commodity)", "*188": "*188 (commodity)",
        "*306": "*306", "*301": "*301"}


def base(l): return l.split("+")[0].strip("[]")


ctx_doc = {}      # doc -> set of context labels
words_doc = collections.defaultdict(set)
adj = collections.Counter(); adj_word = collections.Counter(); adj_ctx = collections.Counter()
for d in docs:
    c = set()
    for t in d.tokens:
        if t.kind.value == "logogram" and base(t.text) in COMM:
            c.add("commodity: " + COMM[base(t.text)])
    st = sites.get(ins[d.id]["site"], {}).get("site_type", "unknown")
    c.add("site type: " + st)
    c.add("object: " + ins[d.id]["group"])
    ctx_doc[d.id] = c
    toks = d.tokens
    for i, t in enumerate(toks):
        if t.kind.value == "word" and len(t.signs) >= 2:
            words_doc[t.text].add(d.id)
            nxt = toks[i + 1] if i + 1 < len(toks) else None
            lab = "next: " + COMM[base(nxt.text)] if nxt is not None and nxt.kind.value == "logogram" and base(nxt.text) in COMM else None
            adj_word[t.text] += 1
            if lab: adj[(t.text, lab)] += 1; adj_ctx[lab] += 1

N = len(docs)
ctx_count = collections.Counter(c for cs in ctx_doc.values() for c in cs)


def hyper_sf(k, N, K, n):
    """P(X >= k) for hypergeometric(N, K, n)."""
    lo = max(0, n + K - N); hi = min(n, K)
    if k <= lo: return 1.0
    tot = math.comb(N, n)
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(k, hi + 1)) / tot


tests = []
for w, ds in words_doc.items():
    n = len(ds)
    if n < 3: continue
    cnt = collections.Counter(c for d in ds for c in ctx_doc[d])
    for c, k in cnt.items():
        K = ctx_count[c]
        if k < 2 or K == N: continue
        p = hyper_sf(k, N, K, n)
        tests.append(dict(word=w, context=c, k=k, n=n, base=round(K / N, 3), share=round(k / n, 2), p=p, level="document"))
# adjacency: word directly followed by a commodity sign
TW = sum(adj_word.values())
for (w, lab), k in adj.items():
    n = adj_word[w]
    if n < 3 or k < 2: continue
    K = adj_ctx[lab]
    p = hyper_sf(k, TW, K, n)
    tests.append(dict(word=w, context=lab, k=k, n=n, base=round(K / TW, 3), share=round(k / n, 2), p=p, level="next to"))

# Benjamini-Hochberg
tests.sort(key=lambda t: t["p"])
m = len(tests)
for i, t in enumerate(tests, 1):
    t["q"] = min(1.0, t["p"] * m / i)
for i in range(m - 2, -1, -1):
    tests[i]["q"] = min(tests[i]["q"], tests[i + 1]["q"])
sig = [t for t in tests if t["q"] < 0.05]
print(f"{m} word-context tests; {len(sig)} significant at 5% false discovery rate")
for t in sig: print(f"  {t['word']:<22} {t['context']:<32} {t['k']}/{t['n']} vs base {t['base']:.0%}  q={t['q']:.2g}  ({t['level']})")
for t in tests: t["p"] = float(f"{t['p']:.3g}"); t["q"] = float(f"{t['q']:.3g}")
json.dump(tests, open("out/assoc_all.json", "w"), ensure_ascii=False)
json.dump(sig, open("out/assoc.json", "w"), ensure_ascii=False, separators=(",", ":"))
