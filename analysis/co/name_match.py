"""Which Linear A words of three or more signs match a word at Knossos, by the rules whose matches were counted against made-up words
in Z351: 'exact' (spelled alike), 'looser' (last vowel changed, -jo or -ja added, initial A- dropped) or 'exact place' (spelled like
a word that the Linear B key calls a place). The ledger calls this for every word of the corpus, so a word that a new document brings
in is compared with Knossos like every other word."""
import re
SY = re.compile(r"^([A-Z]*?)([AEIOU])$")
def forms(t):
    """the same rules as in co/z265.py"""
    j = "-".join(t); c, v = SY.match(t[-1]).groups()
    return {"exact": [j], "last vowel -> o": [] if v == "O" else ["-".join(t[:-1] + (c + "O",))], "last vowel -> other": ["-".join(t[:-1] + (c + u,)) for u in "AEIOU" if u not in (v, "O")],
            "+ -jo / -ja": [j + "-JO", j + "-JA"], "initial A- dropped": ["-".join(t[1:])] if t[0] == "A" and len(t) >= 4 else []}
def matches(words):
    """word -> (group, the Knossos word it matches)"""
    import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import aegean
    from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
    place = {k.upper() for k, v in {**SERIES_GOLD, **GOLD}.items() if v in ("place", "ethnic")}; kn = set(); out = {}
    for d in aegean.load("damos"):
        if d.id.split()[0] == "KN": kn.update(w.text.upper() for w in d.words if not re.search(r"[\[\]?]", w.text))
    for w in sorted(words):
        s = tuple(w.upper().split("-"))
        if len(s) < 3 or not all(SY.match(x) for x in s): continue
        F = forms(s)
        if F["exact"][0] in kn: out[w] = ("exact place" if F["exact"][0] in place else "exact", F["exact"][0]); continue
        m = [f for r in F if r != "exact" for f in F[r] if f in kn and f not in place]
        if m: out[w] = ("looser", m[0])
    return out
