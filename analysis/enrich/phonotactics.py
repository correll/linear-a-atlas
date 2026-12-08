"""Is Linear A vocabulary closer to the Linear B vocabulary of Knossos (Crete, many non-Greek names) than to Pylos (mainland)?
Compare sign-unigram and sign-bigram distributions of word types (2+ signs), Jensen-Shannon distance, with bootstrap."""
import aegean, json, collections, random, re, math
random.seed(9)
SUB = str.maketrans("₂₃", "23")
def bw(site):
    s = set()
    for d in aegean.load("damos"):
        if d.meta.site != site: continue
        for t in d.tokens:
            if t.kind.value == "word" and not re.search(r"[\[\]?<>{}*]", t.text) and len(t.text.split("-")) >= 2: s.add(t.text.lower())
    return sorted(s)
KN, PY = bw("Knossos"), bw("Pylos")
O = json.load(open("out/objects.json"))
LA = sorted({w.translate(SUB).lower() for o in O for w in (o["words"] or "").split() if len(w.split("-")) >= 2 and "*" not in w and "+" not in w})
print(len(LA), len(KN), len(PY))
def dist(words, k):
    c = collections.Counter()
    for w in words:
        s = ["#"] + w.split("-") + ["$"]
        if k == 1: c.update(s[1:-1])
        else: c.update(zip(s, s[1:]))
    return c
def js(p, q):
    keys = set(p) | set(q); P = sum(p.values()); Q = sum(q.values()); d = 0
    for k in keys:
        a = p[k] / P; b = q[k] / Q; m = (a + b) / 2
        if a: d += a / 2 * math.log2(a / m)
        if b: d += b / 2 * math.log2(b / m)
    return math.sqrt(d)
res = []
for k, name in [(1, "signs"), (2, "sign pairs")]:
    n = min(len(LA), len(KN), len(PY))
    vals = collections.defaultdict(list)
    for _ in range(10000):
        la, kn, py = random.sample(LA, n), random.sample(KN, n), random.sample(PY, n)
        A, K, P = dist(la, k), dist(kn, k), dist(py, k)
        vals["A-KN"].append(js(A, K)); vals["A-PY"].append(js(A, P)); vals["KN-PY"].append(js(K, P))
    r = {"feature": name, "words_each": n}
    for key, v in vals.items(): r[key] = round(sum(v) / len(v), 3)
    diffs = [a - b for a, b in zip(vals["A-KN"], vals["A-PY"])]
    r["A_closer_to_KN_pct"] = round(100 * sum(d < 0 for d in diffs) / len(diffs)); res.append(r); print(r)
# a-initial words
for nm, ws in [("Linear A", LA), ("Knossos", KN), ("Pylos", PY)]:
    print(nm, "a- initial %", round(100 * sum(w.startswith("a-") for w in ws) / len(ws), 1), "ending -ja %", round(100 * sum(w.endswith("-ja") for w in ws) / len(ws), 1), "contains o %", round(100 * sum(any(s.endswith("o") for s in w.split("-")) for w in ws) / len(ws), 1))
json.dump(res, open("out/phonotactics.json", "w"), indent=0)
