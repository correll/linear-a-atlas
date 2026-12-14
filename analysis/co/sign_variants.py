"""Plan P5 follow-up: can spelling variants fix the value of an undeciphered sign? For each of the commonest
undeciphered signs, every word containing it is compared with all other words of the same length that differ only at
that position; the signs standing there are candidate equivalents or near-equivalents. Calibration on signs whose
value is known: the same procedure for every known syllabogram with 15+ word types — how often does the commonest
substitute share its consonant or its vowel (against the chance rate from sign frequencies)? Writes
data/sign_variants.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re
import aegean
def cv(s):
    m = re.match(r"^([A-Z]*?)([AEIOU])[₂₃]?$", s); return (m.group(1), m.group(2)) if m else None
if __name__ == "__main__":
    V = set()
    for d in aegean.load("lineara"):
        for t in d.tokens:
            if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?+]|VS", t.text): V.add(tuple(t.text.split("-")))
    by = collections.defaultdict(set)
    for w in V:
        for i in range(len(w)): by[(len(w), i, w[:i] + w[i + 1:])].add(w[i])
    sub = collections.defaultdict(collections.Counter); types = collections.Counter()
    for w in V:
        for i, s in enumerate(w):
            types[s] += 1
            for o in by[(len(w), i, w[:i] + w[i + 1:])]:
                if o != s and len(w) >= 3: sub[s][o] += 1
    freq = collections.Counter(s for w in V for s in w); known = [s for s in types if cv(s) and types[s] >= 15]
    tot = sum(freq[s] for s in freq if cv(s))
    hitc = hitv = n = 0; expc = expv = 0.0
    for s in known:
        c = collections.Counter({o: k for o, k in sub[s].items() if cv(o)})
        if not c: continue
        o = min(c.items(), key=lambda x: (-x[1], x[0]))[0];   # ties by sign name, not by hash order
        n += 1; hitc += cv(o)[0] == cv(s)[0]; hitv += cv(o)[1] == cv(s)[1]
        expc += sum(freq[x] for x in freq if cv(x) and x != s and cv(x)[0] == cv(s)[0]) / tot; expv += sum(freq[x] for x in freq if cv(x) and x != s and cv(x)[1] == cv(s)[1]) / tot
    out = {"calibration on known signs": dict(signs=n, top_substitute_same_consonant=f"{hitc} of {n}", expected_by_frequency=round(expc, 1), top_substitute_same_vowel=f"{hitv} of {n}", expected_vowel=round(expv, 1))}
    print(out["calibration on known signs"])
    for s in ["*301", "*118", "*21F", "*306", "*305", "*47", "*310", "*188", "*86", "*34"]:
        pairs = []
        for w in V:
            for i, x in enumerate(w):
                if x == s and len(w) >= 3:
                    for o in by[(len(w), i, w[:i] + w[i + 1:])]:
                        if o != s: pairs.append(("-".join(w), "-".join(w[:i] + (o,) + w[i + 1:])))
        out[s] = dict(word_types=types[s], substitutes=dict(sub[s]), pairs=pairs); print(s, types[s], dict(sub[s]), pairs[:4])
    json.dump(out, open(ROOT + "/data/sign_variants.json", "w"), indent=1, ensure_ascii=False)
