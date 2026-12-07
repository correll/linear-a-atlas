"""Rebuild Linear A accounts from the original Unicode glyphs and test fraction value systems.

Each document's glyph stream is parsed into: syllabic signs, number groups (Aegean numerals summed,
with any following fraction letters attached), and dividers. A total is KU-RO or PO-TO-KU-RO followed
by a number group; its entries are the number groups since the previous total. A total balances if
some run of 2+ entries ending just before it sums exactly to it.
"""
import unicodedata, re, itertools, collections, json
from fractions import Fraction as Fr
import aegean

NUMWORD = {"ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "FIVE": 5, "SIX": 6, "SEVEN": 7, "EIGHT": 8, "NINE": 9}
MULT = {"TEN": 10, "TWENTY": 20, "THIRTY": 30, "FORTY": 40, "FIFTY": 50, "SIXTY": 60, "SEVENTY": 70, "EIGHTY": 80, "NINETY": 90,
        "ONE HUNDRED": 100, "TWO HUNDRED": 200, "THREE HUNDRED": 300, "FOUR HUNDRED": 400, "FIVE HUNDRED": 500,
        "SIX HUNDRED": 600, "SEVEN HUNDRED": 700, "EIGHT HUNDRED": 800, "NINE HUNDRED": 900,
        "ONE THOUSAND": 1000, "TWO THOUSAND": 2000, "THREE THOUSAND": 3000, "FOUR THOUSAND": 4000, "FIVE THOUSAND": 5000,
        "SIX THOUSAND": 6000, "SEVEN THOUSAND": 7000, "EIGHT THOUSAND": 8000, "NINE THOUSAND": 9000, "TEN THOUSAND": 10000}
TOTALS = {("AB081", "AB002"): "KU-RO", ("AB011", "AB005", "AB081", "AB002"): "PO-TO-KU-RO"}
KIRO = ("AB067", "AB002")


def aegean_value(name):
    n = name.replace("AEGEAN NUMBER ", "")
    if n in NUMWORD: return NUMWORD[n]
    if n in MULT: return MULT[n]
    return None


def parse(transcription):
    """-> list of ('sign', code) | ('num', int, [fraction letters]) | ('frac', [letters]) | ('sep',)."""
    out = []
    for ch in transcription:
        name = unicodedata.name(ch, "")
        if name.startswith("AEGEAN NUMBER"):
            v = aegean_value(name)
            if v is None: continue
            if out and out[-1][0] == "num" and not out[-1][2]:
                out[-1] = ("num", out[-1][1] + v, [])
            else:
                out.append(("num", v, []))
        elif name.startswith("LINEAR A SIGN A7"):
            letter = name.split()[-1]
            if out and out[-1][0] in ("num", "frac"):
                kind = out[-1][0]
                lst = out[-1][2] if kind == "num" else out[-1][1]
                lst.append(letter)
            else:
                out.append(("frac", [letter]))
        elif name.startswith("LINEAR A SIGN"):
            out.append(("sign", name.split()[3]))
        elif "SEPARATOR" in name or ch == "\n":
            out.append(("sep",))
    return out


def number_value(tok, system):
    """Value of a number group under a fraction system; None if any letter is unknown in it."""
    if tok[0] == "num":
        v, letters = Fr(tok[1]), tok[2]
    else:
        v, letters = Fr(0), tok[1]
    for L in letters:
        if L not in system: return None
        v += system[L]
    return v


def totals(stream):
    """Yield (word, total_tok, [entry toks]) for every total in a stream."""
    signs_idx = [i for i, t in enumerate(stream)]
    last = 0
    i = 0
    while i < len(stream):
        for seq, word in TOTALS.items():
            L = len(seq)
            codes = tuple(t[1] for t in stream[i:i + L] if t[0] == "sign")
            if len(codes) == L and all(t[0] == "sign" for t in stream[i:i + L]) and codes == seq:
                # the KU-RO match must not be the tail of PO-TO-KU-RO
                if word == "KU-RO" and i >= 2 and tuple(t[1] if t[0] == "sign" else None for t in stream[i - 2:i]) == ("AB011", "AB005"):
                    continue
                j = i + L
                while j < len(stream) and stream[j][0] == "sep": j += 1
                if j < len(stream) and stream[j][0] in ("num", "frac"):
                    entries = [t for t in stream[last:i] if t[0] in ("num", "frac")]
                    yield word, stream[j], entries
                    last = j + 1
                    i = j
                break
        i += 1


def balances(total, entries, system):
    tv = number_value(total, system)
    if tv is None: return None
    s = Fr(0)
    for n, e in enumerate(reversed(entries), 1):
        ev = number_value(e, system)
        if ev is None: return None
        s += ev
        if n >= 2 and s == tv: return True
        if s > tv: return False
    return False


def uses(total, entries, letters):
    return any(L in letters for t in [total] + entries for L in (t[2] if t[0] == "num" else t[1]))


SYSTEMS = {
    "older (Bennett; as in the corpus)": dict(J=Fr(1, 2), E=Fr(1, 4), F=Fr(1, 8), JE=Fr(3, 4), B=Fr(1, 3), D=Fr(1, 5), H=Fr(1, 6), K=Fr(1, 16)),
    "Corazza et al. 2021": dict(J=Fr(1, 2), E=Fr(1, 4), F=Fr(1, 8), JE=Fr(3, 4), B=Fr(1, 5), D=Fr(1, 6), K=Fr(1, 10), H=Fr(1, 16),
                               A=Fr(1, 24), L2=Fr(1, 20), L3=Fr(1, 30), L4=Fr(1, 40), L6=Fr(1, 60), DD=Fr(1, 3), BB=Fr(2, 5)),
}

if __name__ == "__main__":
    docs = list(aegean.load("lineara"))
    cases = []
    for d in docs:
        st = parse(d.transcription or "")
        for w, tot, ent in totals(st):
            if len(ent) >= 2:
                cases.append(dict(doc=d.id, word=w, total=tot, entries=ent))
    print(len(cases), "totals with 2+ entries rebuilt from glyphs")
    frac_cases = [c for c in cases if uses(c["total"], c["entries"], {"A", "B", "D", "H", "K", "L", "L2", "L3", "L4", "L6", "DD", "BB", "W", "X", "Y"})]
    print(len(frac_cases), "of them involve uncertain fraction signs:", [c["doc"] for c in frac_cases])
    for name, S in SYSTEMS.items():
        res = [balances(c["total"], c["entries"], S) for c in cases]
        print(f"{name}: balanced {sum(r is True for r in res)}, unbalanced {sum(r is False for r in res)}, undecidable {sum(r is None for r in res)}")
    for c in frac_cases:
        fmt = lambda t: (str(t[1]) + "".join(" " + L for L in t[2])) if t[0] == "num" else " ".join(t[1])
        print(c["doc"], c["word"], fmt(c["total"]), "<-", [fmt(e) for e in c["entries"]][-8:],
              {n: balances(c["total"], c["entries"], S) for n, S in SYSTEMS.items()})
    json.dump([dict(doc=c["doc"], word=c["word"], total=str(c["total"]), entries=[str(e) for e in c["entries"]]) for c in cases],
              open("out/glyph_totals.json", "w"), indent=0)
