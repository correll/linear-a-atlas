"""Kober-style test of Linear B sound values on Linear A.

Words that share a stem and differ only in their last sign ("alternations") are found.
If inflection or derivation changes the vowel of the last syllable (as in Greek, which Kober
exploited for Linear B), alternating signs share a consonant. If Linear B values were wrong
for Linear A, same-consonant alternations would be at chance level.
Null: last signs are shuffled among the alternating words (same sign frequencies).
"""
import json, re, random, collections, statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORDS = json.load(open(HERE / "out" / "words.json"))
VOW = "AEIOU"


def cv(sign):
    """Split a Linear B value into (consonant, vowel); None for special or unknown signs."""
    if not re.fullmatch(r"[A-Z]+", sign):
        return None
    if sign in VOW:
        return ("", sign)
    if sign in ("AU", "AI", "TWE", "TWO", "DWE", "DWO", "NWA", "SWA", "SWI", "PTE", "PTO", "ZE"):
        return None if sign != "ZE" else ("Z", "E")
    m = re.fullmatch(r"([^AEIOU]+)([AEIOU])", sign)
    return (m.group(1), m.group(2)) if m else None


def alternations(position="final", min_stem=2):
    """Pairs of distinct signs that alternate in the same slot of otherwise identical words."""
    groups = collections.defaultdict(set)
    for w in WORDS:
        s = w["word"].split("-")
        if len(s) < min_stem + 1 or any(cv(x) is None for x in s):
            continue
        if position == "final":
            groups[tuple(s[:-1])].add(s[-1])
        else:
            groups[tuple(s[1:])].add(s[0])
    pairs = []
    for stem, ends in groups.items():
        ends = sorted(ends)
        for i in range(len(ends)):
            for j in range(i + 1, len(ends)):
                pairs.append((stem, ends[i], ends[j]))
    return pairs, groups


def shares(pairs):
    c = sum(cv(a)[0] == cv(b)[0] for _, a, b in pairs)
    v = sum(cv(a)[1] == cv(b)[1] for _, a, b in pairs)
    return c, v


def null(pairs, groups, trials=20000, seed=7):
    """Shuffle slot signs across all stems that alternate, keep group sizes."""
    rnd = random.Random(seed)
    alt = [(st, sorted(e)) for st, e in groups.items() if len(e) > 1]
    pool = [x for _, e in alt for x in e]
    cs, vs = [], []
    for _ in range(trials):
        rnd.shuffle(pool)
        k, c, v = 0, 0, 0
        for _, e in alt:
            g = pool[k:k + len(e)]; k += len(e)
            for i in range(len(g)):
                for j in range(i + 1, len(g)):
                    if g[i] == g[j]:
                        continue
                    c += cv(g[i])[0] == cv(g[j])[0]; v += cv(g[i])[1] == cv(g[j])[1]
        cs.append(c); vs.append(v)
    return cs, vs


if __name__ == "__main__":
    out = {}
    for pos in ("final", "initial"):
        pairs, groups = alternations(pos)
        c, v = shares(pairs)
        cs, vs = null(pairs, groups)
        pc = (sum(x >= c for x in cs) + 1) / (len(cs) + 1)
        pv = (sum(x >= v for x in vs) + 1) / (len(vs) + 1)
        print(f"{pos}: {len(pairs)} alternating pairs | same consonant {c} (random {statistics.mean(cs):.1f}, p={pc:.4f}) "
              f"| same vowel {v} (random {statistics.mean(vs):.1f}, p={pv:.4f})")
        cnt = collections.Counter(tuple(sorted((a, b))) for _, a, b in pairs)
        print("  most frequent alternations:", cnt.most_common(15))
        out[pos] = dict(pairs=len(pairs), same_consonant=c, random_consonant=round(statistics.mean(cs), 1), p_consonant=round(pc, 5),
                        same_vowel=v, random_vowel=round(statistics.mean(vs), 1), p_vowel=round(pv, 5),
                        top=[[a, b, n] for (a, b), n in cnt.most_common(25)])
    json.dump(out, open(HERE / "out" / "kober.json", "w"), ensure_ascii=False, indent=1)
