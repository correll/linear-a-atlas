"""Plan P14 I11: acrophony. If a commodity sign that is also a syllable (e.g. NI 'figs') took its sound value from the
first syllable of the word for the commodity, documents carrying that sign should also carry words beginning with that
syllable (the commodity named in full, or related words) more often than chance. For each syllabic logogram L used at
least MINL times: documents with L and a word starting L-, against 10,000 shuffles of the logogram sets among documents
of the same size (number of words, bins 1, 2-3, 4-7, 8+); combined statistic = sum over L. Linear B positive control:
monograms known to abbreviate Greek words that are also written on the tablets (SA sa-sa-ma, KO ko-ri-ja-do-no,
RI ri-no, ME me-ri-ta?, KE, TA, PA, NI su-ko? - NI is a Minoan-derived value, kept). Writes data/acrophony.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
import aegean
MINL = int(_os.environ.get("MINL", 10)); N = int(_os.environ.get("NPERM", 10000))
def run(docs, upper):
    D = []
    for did, toks in docs:
        L = {re.split(r"[+:;]", t.text)[0] for t in toks if t.kind.value == "logogram"}
        W = [t.text for t in toks if t.kind.value == "word" and "-" in t.text]
        first = {w.split("-")[0].upper() if upper else w.split("-")[0].upper() for w in W}
        D.append((L, first, len(W)))
    cnt = collections.Counter(l for L, _, _ in D for l in L)
    SYL = {f for _, F, _ in D for f in F}
    logos = sorted(l for l, n in cnt.items() if n >= MINL and l.upper() in SYL)
    def stat(Ls): return {l: sum(1 for L, (_, F, _) in zip(Ls, D) if l in L and l.upper() in F) for l in logos}
    obs = stat([L for L, _, _ in D]); bins = collections.defaultdict(list)
    for i, (_, _, n) in enumerate(D): bins[0 if n == 0 else 1 if n == 1 else 2 if n <= 3 else 3 if n <= 7 else 4].append(i)
    rng = random.Random(21); ge = collections.Counter(); tot = collections.Counter(); ge_sum = 0; so = sum(obs.values())
    for _ in range(N):
        Ls = [L for L, _, _ in D]
        for idx in bins.values():
            sub = [Ls[i] for i in idx]; rng.shuffle(sub)
            for i, l in zip(idx, sub): Ls[i] = l
        s = stat(Ls)
        for l in logos: ge[l] += s[l] >= obs[l]; tot[l] += s[l]
        ge_sum += sum(s.values()) >= so
    return dict(logograms={l: dict(documents_with_sign=cnt[l], with_word_starting=obs[l], null_mean=round(tot[l] / N, 2), p=round((ge[l] + 1) / (N + 1), 4)) for l in logos},
                combined=dict(observed=so, p=round((ge_sum + 1) / (N + 1), 4)))
LA = run([(d.id, d.tokens) for d in load_lineara()], True)
LB = run([(d.id, d.tokens) for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")], False)
out = dict(linear_b_control=LB, linear_a=LA)
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/acrophony.json", "w"), indent=1)
