"""Measured facts for the knowledge graph taken straight from the corpus (used by knowledge_build.py):
quantities after a word, words that share tablets more than chance, words written by one hand only,
and signs a word stands before. The two faces of one tablet count as one tablet throughout."""
import re, collections, math
import aegean
from scipy.stats import hypergeom

base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
FRAC = set("JEFKLDHBWXY")

def run():
    docs = list(aegean.load("lineara"))
    out = []
    def add(s, p, o, note, score=None, literal=True, kind="measured"):
        out.append(dict(s=s, p=p, o=o, note=note, score=score, literal=literal))
    qty = collections.defaultdict(list); frac = collections.Counter(); nextlog = collections.defaultdict(collections.Counter)
    tabwords = collections.defaultdict(set); scribe = {}; occ = collections.Counter()
    for d in docs:
        toks = [t for t in d.tokens if t.kind.value != "separator"]
        k = base(d.id)
        if d.meta.scribe: scribe[k] = d.meta.scribe
        for i, t in enumerate(toks):
            if t.kind.value != "word" or "-" not in t.text: continue
            w = t.text; occ[w] += 1
            tabwords[k].add(w)
            j = i + 1
            if j < len(toks) and toks[j].kind.value == "logogram" and toks[j].text not in FRAC:
                nextlog[w][toks[j].text] += 1; j += 1
            if j < len(toks) and toks[j].kind.value == "numeral" and toks[j].text.isdigit():
                qty[w].append(int(toks[j].text))
                if j + 1 < len(toks) and toks[j + 1].kind.value == "logogram" and toks[j + 1].text in FRAC: frac[w] += 1
    # words listed with one unit each (finding 'nameendings')
    for d in docs:
        toks = [t for t in d.tokens if t.kind.value != "separator"]; seq = []
        for i, t in enumerate(toks[:-1]):
            nx = toks[i + 1]
            if t.kind.value == "word" and "-" in t.text and nx.kind.value == "numeral" and nx.text == "1" \
               and not (i + 2 < len(toks) and toks[i + 2].kind.value == "logogram" and len(toks[i + 2].text) <= 2):
                seq.append(t.text)
        if len(seq) >= 3:
            for w in dict.fromkeys(seq):
                add("w:" + w, "listed_with_one_unit", "probably a person", f"on {d.id}, in a run of {len(seq)} entries of one unit each", score=len(seq))
    # word pairs that recur in the same order (next word, skipping numbers and signs) on 2+ tablets
    order = collections.defaultdict(set)
    for d in docs:
        W = [t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text]
        for a, b in zip(W, W[1:]):
            if a != b: order[(a, b)].add(base(d.id))
    for (a, b), T in order.items():
        if len(T) >= 2:
            add("w:" + a, "next_word_is", "w:" + b, f"in this order on {len(T)} tablets: {', '.join(sorted(T))}", score=len(T), literal=False)
    # quantities
    tq = []
    for w, L in qty.items():
        if len(L) < 3: continue
        L2 = sorted(L); med = L2[len(L2) // 2]; ones = sum(x == 1 for x in L) / len(L)
        kind = "counted in ones (single persons or items?)" if ones >= 0.75 else ("large amounts (10 or more typical)" if med >= 10 else "small amounts")
        note = f"{len(L)} numbers after it: median {med}, range {L2[0]}–{L2[-1]}, {round(ones*100)}% are 1" + (f"; {frac[w]} with fractions" if frac[w] else "")
        add("w:" + w, "quantities", kind, note, score=len(L))
        tq.append(dict(word=w, n=len(L), median=med, min=L2[0], max=L2[-1], ones=round(ones, 2), fractions=frac[w]))
    # signs a word stands before
    for w, C in nextlog.items():
        tot = sum(C.values()); s, n = C.most_common(1)[0]
        if n >= 2 and n / tot >= 0.5:
            add("w:" + w, "stands_before_sign", "c:" + s, f"{n} of {tot} times the next sign is {s}", score=n, literal=False)
    # words written by one hand only
    hands = collections.defaultdict(set); tabs = collections.defaultdict(set)
    for k, W in tabwords.items():
        for w in W:
            tabs[w].add(k)
            if k in scribe: hands[w].add(scribe[k])
    for w, T in tabs.items():
        known = [t for t in T if t in scribe]
        if len(known) >= 3 and len(hands[w]) == 1:
            add("w:" + w, "written_only_by", next(iter(hands[w])), f"all {len(known)} tablets with a known hand", score=len(known))
    # words that share tablets more often than chance (hypergeometric, faces merged)
    N = len(tabwords); cands = [w for w, T in tabs.items() if len(T) >= 2]
    pairs = collections.Counter()
    for k, W in tabwords.items():
        W = sorted(w for w in W if w in set(cands))
        for i in range(len(W)):
            for j in range(i + 1, len(W)): pairs[(W[i], W[j])] += 1
    tests = []
    for (a, b), c in pairs.items():
        if c < 2: continue
        p = float(hypergeom.sf(c - 1, N, len(tabs[a]), len(tabs[b])))
        tests.append((p, a, b, c))
    tests.sort(); m = len(tests); co = []
    for rank, (p, a, b, c) in enumerate(tests, 1):       # Benjamini-Hochberg at 5%
        if p * m / rank > 0.05: continue
        add("w:" + a, "shares_tablets_with", "w:" + b, f"together on {c} tablets; {len(tabs[a])} and {len(tabs[b])} tablets in all; p {p:.1g} (corrected over {m} pairs)", score=p, literal=False)
        co.append(dict(a=a, b=b, together=c, n_a=len(tabs[a]), n_b=len(tabs[b]), p=float(f"{p:.2g}")))
    return out, dict(quantities=sorted(tq, key=lambda r: -r["n"]), cooccurrence=co)
