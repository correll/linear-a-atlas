"""Gate G1 for the class 'total' (co/classes.py): does the position test that finds KU-RO in Linear A (a word whose
number equals the sum of the numbers above it on the document) pick out Linear B's total word (to-so, to-sa, to-so-de)
and little else? Same rule as co/total_words.py: a word followed by a number that equals the sum of all numbers
before it on the document (2+ numbers above). Writes data/total_check_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, aegean
def num(t):
    try: return int(re.sub(r"\D", "", t.text))
    except ValueError: return None
if __name__ == "__main__":
    hits = collections.Counter(); checkable = collections.Counter(); base = [0, 0]
    for d in aegean.load("damos"):
        if d.id[:2] not in ("KN", "PY"): continue
        toks = [t for t in d.tokens if t.kind.value in ("word", "numeral", "logogram")]
        seen = []
        for i, t in enumerate(toks):
            if t.kind.value == "numeral":
                n = num(t)
                if n is not None: seen.append(n)
                continue
            if t.kind.value != "word": continue
            nxt = next((x for x in toks[i + 1:i + 3] if x.kind.value == "numeral"), None)
            if nxt is None or len(seen) < 2: continue
            n = num(nxt)
            if n is None: continue
            checkable[t.text] += 1; base[1] += 1
            if n == sum(seen): hits[t.text] += 1; base[0] += 1
    rate = base[0] / base[1]
    top = sorted(((hits[w], checkable[w], w) for w in hits), reverse=True)[:15]
    totw = {"to-so", "to-sa", "to-so-de", "to-sa-de", "to-so-pa", "to-sa-pa"}
    th = sum(hits[w] for w in totw); tc = sum(checkable[w] for w in totw)
    out = dict(base_rate=round(rate, 4), checks=base, total_words=dict(hits=th, checkable=tc), top=[dict(word=w, matches=h, checkable=c) for h, c, w in top],
               share_of_matches_that_are_total_words=round(th / max(base[0], 1), 3))
    json.dump(out, open(ROOT + "/data/total_check_lb.json", "w"), indent=1); print(out)
