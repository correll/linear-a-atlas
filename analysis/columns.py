"""Commodity-aware totals: 'KU-RO OLIV 93 J' is checked against the OLIV amounts only.

Entries are labelled by the nearest preceding logogram after the last word (or by the word itself for
KI / KI-RO). A total followed by a logogram is compared with that logogram's entries; a total followed
directly by a number with all entries. Also checks KI / KI-RO sub-totals. Values use the corpus's
fraction conversion. Null: totals shuffled among the same total slots.
"""
import random, statistics, collections
from fractions import Fraction as Fr
import aegean
from arith import value

TOT = ("KU-RO", "PO-TO-KU-RO")


def entries_of(tokens):
    """Collapse tokens into items: ('total', word, label, value) | ('entry', label, value) | ('word', text)."""
    items, label, last_word = [], None, None
    i = 0
    while i < len(tokens):
        k, t = tokens[i]
        if k == "word":
            if t in TOT:
                lab, j = None, i + 1
                if j < len(tokens) and tokens[j][0] == "logogram": lab, j = tokens[j][1].split("+")[0], j + 1
                v, j2 = num_at(tokens, j)
                if v is not None:
                    items.append(("total", t, lab, v)); i = j2; label = None; continue
            last_word, label = t, (t if t in ("KI-RO", "KI") else None)
            items.append(("word", t))
        elif k == "logogram":
            label = t.split("+")[0] if t not in ("KI",) else "KI"
        elif k == "numeral":
            v, j2 = num_at(tokens, i)
            if v is not None:
                items.append(("entry", label, v)); i = j2; continue
        i += 1
    return items


def num_at(tokens, j):
    v, got = Fr(0), False
    while j < len(tokens) and tokens[j][0] == "numeral":
        x = value(tokens[j][1])
        if x is None: return None, j + 1
        v += x; got = True; j += 1
    return (v if got else None), j


def check(items):
    """-> list of (word, label, total, sum_of_matching_entries, balanced)."""
    out, start = [], 0
    for idx, it in enumerate(items):
        if it[0] != "total": continue
        _, w, lab, tv = it
        sec = [e for e in items[start:idx] if e[0] == "entry"]
        if lab:
            vals = [e[2] for e in sec if e[1] == lab]
        else:
            vals = [e[2] for e in sec]
        ok = False
        s = Fr(0)
        for n, v in enumerate(reversed(vals), 1):
            s += v
            if n >= 2 and s == tv: ok = True; break
        if lab and len(vals) >= 2 and sum(vals) == tv: ok = True
        out.append((w, lab, tv, vals, ok))
        if lab is None: start = idx + 1
    return out


def run(trials=5000):
    docs = list(aegean.load("lineara"))
    rows = []
    for d in docs:
        toks = [(t.kind.value, t.text) for t in d.tokens]
        for w, lab, tv, vals, ok in check(entries_of(toks)):
            if len(vals) >= 2: rows.append(dict(doc=d.id, word=w, label=lab, total=tv, vals=vals, ok=ok))
    obs = sum(r["ok"] for r in rows)
    rnd = random.Random(1); null = []
    tots = [r["total"] for r in rows]
    for _ in range(trials):
        sh = tots[:]; rnd.shuffle(sh); n = 0
        for r, t in zip(rows, sh):
            s = Fr(0)
            for k, v in enumerate(reversed(r["vals"]), 1):
                s += v
                if k >= 2 and s == t: n += 1; break
        null.append(n)
    return rows, obs, null


def ki_subtotals():
    """Lists where amounts marked KI or KI-RO are summed by a later KI / KI-RO amount."""
    out = []
    for d in aegean.load("lineara"):
        toks = [(t.kind.value, t.text) for t in d.tokens]
        kis = []
        for i, (k, t) in enumerate(toks):
            if t in ("KI", "KI-RO"):
                v, _ = num_at(toks, i + 1)
                if v is not None: kis.append((i, v))
        for j in range(2, len(kis)):
            prev = [v for _, v in kis[:j]]
            if len(prev) >= 2 and sum(prev) == kis[j][1]:
                out.append((d.id, [str(x) for x in prev], str(kis[j][1])))
    return out


if __name__ == "__main__":
    rows, obs, null = run()
    print(f"{len(rows)} totals checked per column; {obs} balance (shuffled: mean {statistics.mean(null):.2f}, max {max(null)})")
    for r in rows:
        print(r["doc"], r["word"], r["label"] or "-", str(r["total"]), "OK" if r["ok"] else "-", [str(v) for v in r["vals"]][-8:])
    print("KI / KI-RO sub-totals:", ki_subtotals())
