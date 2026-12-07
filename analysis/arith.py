"""KU-RO / PO-TO-KU-RO arithmetic check on the Linear A corpus.

For each total word (KU-RO, PO-TO-KU-RO) followed by a numeral, ask whether some run of
2+ numerals ending just before it adds up to the total. Compare the hit rate with a null
in which totals are shuffled among the same total positions.
"""
import random, re
from fractions import Fraction as Fr

FRAC = {"¹⁄₂": Fr(1, 2), "1/2": Fr(1, 2), "¹⁄₄": Fr(1, 4), "³⁄₄": Fr(3, 4), "¹⁄₈": Fr(1, 8), "³⁄₈": Fr(3, 8),
        "⅝": Fr(5, 8), "¹⁄₃": Fr(1, 3), "¹⁄₅": Fr(1, 5), "¹⁄₁₆": Fr(1, 16), "≈ ¹⁄₆": Fr(1, 6), "≈ ¹⁄₄": Fr(1, 4),
        "13/20": Fr(13, 20)}


def value(text):
    t = text.strip().strip("[]?")
    if t.isdigit():
        return Fr(int(t))
    return FRAC.get(t)


def entries(tokens):
    """Collapse a token stream into (kind, text, value) with whole+fraction numerals merged."""
    out = []
    for kind, text in tokens:
        if kind == "numeral":
            v = value(text)
            if v is None:
                out.append(("bad", text, None)); continue
            if out and out[-1][0] == "num" and v < 1 and out[-1][2] >= 1 and out[-1][2].denominator == 1:
                out[-1] = ("num", out[-1][1] + " " + text, out[-1][2] + v)  # 45 ¹⁄₂ -> 45.5
            elif out and out[-1][0] == "num" and v < 1 and out[-1][2] < 1:
                out[-1] = ("num", out[-1][1] + " " + text, out[-1][2] + v)  # J E -> 3/4
            else:
                out.append(("num", text, v))
        else:
            out.append((kind, text, None))
    return out


def totals(tokens, words=("KU-RO", "PO-TO-KU-RO")):
    """Yield (total_word, total_value, [preceding numeral values]) for each total."""
    ent = entries(tokens)
    for i, (k, t, _) in enumerate(ent):
        if k == "word" and t in words and i + 1 < len(ent) and ent[i + 1][0] == "num":
            prev = [e[2] for e in ent[:i] if e[0] == "num"]
            # stop at the previous total, so sections are not double counted
            for j in range(i - 1, -1, -1):
                if ent[j][0] == "word" and ent[j][1] in words:
                    prev = [e[2] for e in ent[j + 2:i] if e[0] == "num"]
                    break
            yield t, ent[i + 1][2], prev


def suffix_match(total, prev):
    s = Fr(0)
    for n, v in enumerate(reversed(prev), 1):
        s += v
        if n >= 2 and s == total:
            return n
        if s > total:
            return 0
    return 0


def run(docs, trials=5000, seed=7):
    cases = []
    for d in docs:
        toks = [(t.kind.value, t.text) for t in d.tokens]
        for w, tot, prev in totals(toks):
            if len(prev) >= 2:
                cases.append(dict(doc=d.id, word=w, total=tot, prev=prev, match=suffix_match(tot, prev)))
    obs = sum(1 for c in cases if c["match"])
    rnd = random.Random(seed)
    tots = [c["total"] for c in cases]
    null = []
    for _ in range(trials):
        sh = tots[:]; rnd.shuffle(sh)
        null.append(sum(1 for c, t in zip(cases, sh) if suffix_match(t, c["prev"])))
    return cases, obs, null


if __name__ == "__main__":
    import aegean, statistics
    docs = list(aegean.load("lineara"))
    cases, obs, null = run(docs)
    print(f"{len(cases)} totals with 2+ preceding numerals; {obs} add up exactly")
    print(f"shuffled totals: mean {statistics.mean(null):.2f}, max {max(null)}")
    for c in cases:
        print(c["doc"], c["word"], c["total"], "match" if c["match"] else "-", [str(v) for v in c["prev"]][-8:])
