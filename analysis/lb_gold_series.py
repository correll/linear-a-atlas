"""Plan P0: a larger Linear B answer key from tablet format, for rare words (most Linear A words occur once, and the
hand-made key in lb_gold.py covers frequent words only). Knossos sheep tablets (series Da-Dg, Dv) follow one format,
known since Ventris & Chadwick and Olivier's work on the D series: SHEPHERD / PLACE (collector) OVIS number. So the
word before the divider '/' is a person and the first word after it a place. Undamaged words only. The key is checked
against lb_gold.py where they overlap. SERIES_GOLD = {word: kind}."""
import re, collections, aegean
def build():
    votes = collections.defaultdict(collections.Counter)
    for d in aegean.load("damos"):
        if not re.match(r"KN D[a-gv] ", d.id): continue
        T = d.tokens; idx = [i for i, t in enumerate(T) if t.kind.value == "separator" and t.text == "/"]
        if len(idx) != 1: continue
        i = idx[0]
        before = [t.text for t in T[:i] if t.kind.value == "word"]; after = [t.text for t in T[i + 1:] if t.kind.value == "word"]
        ok = lambda w: "-" in w and not re.search(r"[\[\]?⟦⟧•̣]", w)
        if len(before) == 1 and ok(before[0]): votes[before[0]]["person"] += 1
        if after and ok(after[0]): votes[after[0]]["place"] += 1
    return {w: c.most_common(1)[0][0] for w, c in votes.items() if len(c) == 1}
SERIES_GOLD = build()
if __name__ == "__main__":
    import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lb_gold import GOLD
    c = collections.Counter(SERIES_GOLD.values()); both = [w for w in SERIES_GOLD if w in GOLD]
    agree = sum(SERIES_GOLD[w] == GOLD[w] for w in both)
    print(len(SERIES_GOLD), dict(c), "overlap with hand key", len(both), "agree", agree, [(w, SERIES_GOLD[w], GOLD[w]) for w in both if SERIES_GOLD[w] != GOLD[w]])
