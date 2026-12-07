"""Phaistos Disc module.

Score a proposed mapping of disc signs (Evans numbers) to Linear A syllables by how many
word-internal sign pairs on the disc read as pairs that actually occur inside Linear A words.
Compare with random mappings that give the same disc signs random Linear A syllables.
"""
import json, random, collections, statistics, sys
from pathlib import Path

DISC = json.load(open(Path(__file__).resolve().parent / "data" / "disc_text.json"))


def disc_words():
    """Disc words as lists of Evans numbers, dropping the oblique stroke (46) and the damaged sign."""
    out = []
    for side in ("side_a", "side_b"):
        for i, g in enumerate(DISC[side], 1):
            out.append((f"{side[-1].upper()}{i}", [s for s in g if s not in ("46", "??")]))
    return out


def la_pairs(la_words):
    pairs = collections.Counter()
    for w in la_words:
        s = w.split("-")
        for a, b in zip(s, s[1:]):
            pairs[(a, b)] += 1
    return pairs


def score(mapping, la_pair_set, words=None):
    words = words or disc_words()
    hits, tested, found = 0, 0, []
    for wid, w in words:
        for a, b in zip(w, w[1:]):
            if a in mapping and b in mapping:
                tested += 1
                if (mapping[a], mapping[b]) in la_pair_set:
                    hits += 1
                    found.append((wid, f"{a}-{b}", f"{mapping[a]}-{mapping[b]}"))
    return hits, tested, found


def test(mapping, la_words, trials=20000, seed=7):
    pairs = la_pairs(la_words)
    pset = set(pairs)
    syll = sorted({s for w in la_words for s in w.split("-") if not s.startswith("*") and "+" not in s})
    # weight random syllables by how often they occur, so common syllables are not under-drawn
    freq = collections.Counter(s for w in la_words for s in w.split("-") if s in syll)
    pool, weights = zip(*freq.items())
    obs, tested, found = score(mapping, pset)
    rnd = random.Random(seed)
    null = []
    keys = list(mapping)
    for _ in range(trials):
        m = dict(zip(keys, rnd.choices(pool, weights=weights, k=len(keys))))
        null.append(score(m, pset)[0])
    p = (sum(1 for x in null if x >= obs) + 1) / (trials + 1)
    return dict(hits=obs, pairs_tested=tested, found=found, null_mean=round(statistics.mean(null), 3),
                null_p95=sorted(null)[int(0.95 * trials)], p_value=round(p, 5), trials=trials)


# Comparisons judged close by Montecchi, Streccioni & Ferrara 2024 (Pasiphae 18), assuming their
# PD numbers follow Evans. Only signs compared with a Linear A *syllabic* sign are used.
MSF2024 = {"19": "DA", "23": "NA", "12": "QE", "02": "I", "10": "ZU", "34": "PI"}
MSF2024_ALT = {**MSF2024, "16": "KI"}

if __name__ == "__main__":
    la_words = [w["word"] for w in json.load(open(Path(__file__).resolve().parent / "data" / "words.json"))]
    words = disc_words()
    signs = collections.Counter(s for _, w in words for s in w)
    print(len(words), "words,", sum(signs.values()), "legible signs,", len(signs), "sign types")
    for name, m in [("MSF2024", MSF2024), ("MSF2024+16=KI", MSF2024_ALT)]:
        r = test(m, la_words)
        print(name, {k: v for k, v in r.items() if k != "found"})
        print("  hits:", r["found"])
