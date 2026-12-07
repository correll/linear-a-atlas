"""How much Linear A-likeness can fitting sound values to the disc buy, on the real text vs scrambled texts?

Fit = choose a Linear A syllable for each of the 45 disc signs to maximise the share of distinct
word-internal pairs (WIPs) on the disc that are attested as WIPs in Linear A words. Hill climbing
with restarts. Then do the same for texts made by shuffling the disc's sign tokens among its words
(same word lengths, same sign frequencies). If scrambled texts also fit at ~94%, a high fit is not
evidence of a shared language.
"""
import json, random, collections, statistics, sys
from pathlib import Path
from disc import disc_words

HERE = Path(__file__).resolve().parent
la = [w["word"] for w in json.load(open(HERE / "out" / "words.json"))]
SYL = sorted({s for w in la for s in w.split("-") if not s.startswith("*") and "+" not in s and "[" not in s})
PAIRS = {(a, b) for w in la for a, b in zip(w.split("-"), w.split("-")[1:])}


def wips(words):
    return {(a, b) for _, w in words for a, b in zip(w, w[1:])}


def fit(words, rnd, restarts=8, iters=6000):
    W = list(wips(words))
    signs = sorted({s for _, w in words for s in w})
    best_score, best_map = -1, None
    for _ in range(restarts):
        m = {s: rnd.choice(SYL) for s in signs}
        sc = sum((m[a], m[b]) in PAIRS for a, b in W)
        for _ in range(iters):
            s = rnd.choice(signs); old = m[s]; m[s] = rnd.choice(SYL)
            new = sum((m[a], m[b]) in PAIRS for a, b in W)
            if new >= sc:
                sc = new
            else:
                m[s] = old
        if sc > best_score:
            best_score, best_map = sc, dict(m)
    return best_score, len(W), best_map


def scramble(words, rnd):
    toks = [s for _, w in words for s in w]
    rnd.shuffle(toks)
    out, i = [], 0
    for wid, w in words:
        out.append((wid, toks[i:i + len(w)])); i += len(w)
    return out


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    rnd = random.Random(7)
    words = disc_words()
    real, tot, m = fit(words, rnd)
    print(f"Linear A: {len(SYL)} syllables, {len(PAIRS)} distinct attested pairs ({len(PAIRS)/len(SYL)**2:.0%} of all possible)")
    print(f"real disc: best fit {real}/{tot} distinct WIPs attested ({real/tot:.0%})")
    sh = []
    for _ in range(n):
        s, t, _ = fit(scramble(words, rnd), rnd)
        sh.append(s / t)
    print(f"scrambled discs (n={n}): mean {statistics.mean(sh):.0%}, min {min(sh):.0%}, max {max(sh):.0%}")
    print("share of scrambled texts fitting at least as well:", sum(x >= real / tot for x in sh) / n)
    json.dump(dict(real=real, total=tot, scrambled=sh, mapping=m), open(HERE / "out" / "disc_fit.json", "w"))


DAVIS15 = ["DA", "I", "KA", "KI", "KU", "MA", "NA", "NI", "PI", "QE", "SA", "TA", "TE", "TI", "RA₂"]


def fit_fixed(words, rnd, fixed, restarts=6, iters=5000):
    W = list(wips(words))
    signs = sorted({s for _, w in words for s in w})
    free = [s for s in signs if s not in fixed]
    best = -1
    for _ in range(restarts):
        m = {**{s: rnd.choice(SYL) for s in free}, **fixed}
        sc = sum((m[a], m[b]) in PAIRS for a, b in W)
        for _ in range(iters):
            s = rnd.choice(free); old = m[s]; m[s] = rnd.choice(SYL)
            new = sum((m[a], m[b]) in PAIRS for a, b in W)
            if new >= sc: sc = new
            else: m[s] = old
        best = max(best, sc)
    return best / len(W)


def constrained(n=30, seed=11):
    """15 signs get Davis's 15 homomorph values (which disc signs is unknown here, so drawn at random);
    the other 30 are fitted. Real disc vs scrambled discs."""
    rnd = random.Random(seed)
    words = disc_words()
    signs = sorted({s for _, w in words for s in w})
    real, scr = [], []
    for _ in range(n):
        fixed = dict(zip(rnd.sample(signs, 15), DAVIS15))
        real.append(fit_fixed(words, rnd, fixed))
        scr.append(fit_fixed(scramble(words, rnd), rnd, fixed))
    return real, scr
