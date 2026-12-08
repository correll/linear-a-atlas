"""Meaning search, step 12: which candidate language's *sound profile* does Linear A's vocabulary resemble?
Word-by-word matching has no power at Linear A's size (step 11), so this compares whole distributions, which pools
evidence over every word. Each lexicon entry is rendered as the syllabary would write it (cognate_scan.render);
Linear A and Linear B words are read with Linear B values. Profile = five distributions: vowels of all syllables,
consonant class of all syllables (none = pure vowel sign), final vowel, word length in syllables, first syllable
pure vowel or not. Distance = sum of Jensen-Shannon divergences.
Positive control: Linear B words (all sites, and Knossos alone) at Linear A's vocabulary size, 1,000 resamples each:
how often is a Greek list the closest? Two Greek lists: the independent 2,000-word Ancient Greek list, and the
Linear-B-derived list (biased toward the archives' vocabulary). Writes data/profile_match.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, os, random, collections, json
import numpy as np
sys.argv = sys.argv[:1] + sys.argv[1:]
exec(open(os.path.join(os.path.dirname(__file__), "cognate_scan.py")).read().split("if __name__")[0])
VOWELS = "AEIOU"; CONS = [None, "P", "T", "K", "S", "M", "N", "R", "W", "J"]
MERGE_OU = os.environ.get("PROFILE_OU") == "1"        # cuneiform does not separate o from u: merge them everywhere
FEATS = [int(x) for x in os.environ.get("PROFILE_FEATS", "01234")]
def profile(sylseqs):
    if MERGE_OU: sylseqs = [[(c, "U" if v == "O" else v) for c, v in s] for s in sylseqs]
    v = collections.Counter(); c = collections.Counter(); fin = collections.Counter(); L = collections.Counter(); ini = collections.Counter()
    for s in sylseqs:
        s = [x for x in s if x[1]]
        if not s: continue
        for cc, vv in s: v[vv] += 1; c[cc] += 1
        fin[s[-1][1]] += 1; L[min(len(s), 6)] += 1; ini[s[0][0] is None] += 1
    def arr(cnt, keys):
        a = np.array([cnt[k] for k in keys], float) + 0.5; return a / a.sum()
    return [arr(v, VOWELS), arr(c, CONS), arr(fin, VOWELS), arr(L, range(1, 7)), arr(ini, [True, False])]
def jsd(p, q):
    m = (p + q) / 2
    return float(0.5 * (p * np.log2(p / m)).sum() + 0.5 * (q * np.log2(q / m)).sum())
def dist(P, Q): return sum(jsd(P[i], Q[i]) for i in FEATS)
def lexicon_profiles():
    out = {}
    for code, name in LANGS.items():
        if os.path.exists(LEXDIR + code + ".tsv"):
            rows = lex(code)
            if len(rows) >= 150: out[name] = profile([render(s) for _, s, _ in rows])
    out["Greek, independent list"] = profile([render(s) for _, s, _ in greek_ind()])
    out["Greek, Linear-B-derived list"] = profile([render(s) for _, s, _ in greek_lex()])
    return out
def vocab_syl(V): return [[la_syl(x) for x in w] for w in V]
if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    LP = lexicon_profiles(); names = list(LP)
    VA = sorted(la_vocab()); n = len(VA)
    pools = {"Linear A": VA, "Linear B, all sites": sorted(la_vocab("damos")), "Linear B, Knossos": sorted(la_vocab("damos", lambda i: i[:2] == "KN"))}
    rng = random.Random(5); res = {}
    for lab, pool in pools.items():
        full = profile(vocab_syl(pool if lab == "Linear A" else rng.sample(pool, n)))
        d0 = {k: round(dist(full, LP[k]), 4) for k in names}
        firsts = collections.Counter(); ranks = collections.defaultdict(list)
        for _ in range(N):
            S = [pool[i] for i in (np.random.default_rng(rng.randrange(1 << 30)).integers(0, len(pool), n))]
            P = profile(vocab_syl(S)); d = sorted(names, key=lambda k: dist(P, LP[k]))
            firsts[d[0]] += 1
            for r, k in enumerate(d): ranks[k].append(r + 1)
        order = sorted(names, key=lambda k: d0[k])
        res[lab] = dict(words=n, distance=d0, order=order, closest_share={k: round(firsts[k] / N, 3) for k in order},
                        median_rank={k: float(np.median(ranks[k])) for k in order})
        print(f"\n{lab}"); [print(f"  {k:34s} {d0[k]:.4f}  first {firsts[k] / N:.3f}  median rank {np.median(ranks[k]):.0f}") for k in order]
    res["lexicon_vowels"] = {k: [round(x, 3) for x in LP[k][0]] for k in names}
    res["corpus_vowels"] = {lab: [round(x, 3) for x in profile(vocab_syl(pool))[0]] for lab, pool in pools.items()}
    json.dump(dict(draws=N, merge_o_u=MERGE_OU, feature_set=FEATS, features="vowels, consonant class, final vowel, length, vowel-initial", results=res),
              open(ROOT + "/data/profile_match%s.json" % (("_ou" if MERGE_OU else "") + ("" if FEATS == [0, 1, 2, 3, 4] else "_f" + "".join(map(str, FEATS)))), "w"), indent=1, ensure_ascii=False)
