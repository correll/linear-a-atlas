"""Plan P0: a larger Linear B answer key from tablet format, for rare words (most Linear A words occur once, and the
hand-made key in lb_gold.py covers frequent words only). Knossos sheep tablets (series Da-Dg, Dv) follow one format,
known since Ventris & Chadwick and Olivier's work on the D series: SHEPHERD / PLACE (collector) OVIS number. So the
word before the divider '/' is a person and the first word after it a place. Undamaged words only. The key is checked
against lb_gold.py where they overlap. SERIES_GOLD = {word: kind}.
Added 9 Dec: Pylos Jn (bronzesmiths: the word before AES is a person) and Knossos As (NAME / PLACE VIR 1)."""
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
        # (D series handled above)
    ok = lambda w: "-" in w and not re.search(r"[\[\]?⟦⟧•̣]", w)
    for d in aegean.load("damos"):
        T = [t for t in d.tokens if t.kind.value != "unknown"]
        if re.match(r"PY Jn ", d.id):   # bronzesmiths: NAME AES weight (Jn series; Smith 1992-93; Del Freo)
            for i, t in enumerate(T[:-1]):
                if t.kind.value == "word" and ok(t.text) and t.text not in ("ka-ko", "to-so", "to-so-de") and T[i + 1].kind.value == "logogram" and T[i + 1].text == "AES": votes[t.text]["person"] += 1
        if re.match(r"KN As ", d.id):   # personnel: NAME , / PLACE VIR 1 (As series)
            for i, t in enumerate(T):
                if t.kind.value == "separator" and t.text == "/":
                    j = i - 1
                    while j >= 0 and T[j].kind.value == "separator": j -= 1
                    k = i + 1
                    if j >= 0 and T[j].kind.value == "word" and ok(T[j].text) and k + 1 < len(T) and T[k].kind.value == "word" and T[k + 1].kind.value == "logogram" and T[k + 1].text == "VIR":
                        votes[T[j].text]["person"] += 1
                        if ok(T[k].text): votes[T[k].text]["place"] += 1
    return {w: c.most_common(1)[0][0] for w, c in votes.items() if len(c) == 1}
SERIES_GOLD = build()
# Rare non-name words (added 9 Dec after the lexicon review): descriptive entries of the Linear B inventories of
# vessels and furniture (PY Ta), chariots and wheels (KN Sd, Sf, So; PY Sa), armour (PY Sh) and swords (KN Ra):
# every word standing in an entry slot (before a number or a logogram and number) describes the object (material,
# handles, decoration, size), as Ventris and Chadwick and the later commentaries read these series. Two personal
# names in the PY Ta headings and one fragment are left out. The 5 words that are also in the hand key are all
# non-names there (qualifier, goods, function). Kind 'qualifier' (k5 -> other).
def _rare_other():
    import list_rules as LR
    SER = re.compile(r"(PY Ta|KN S[dfo]|PY S[ah]|KN Ra) ")
    out = {}
    for E in LR.lists("damos", lambda i: bool(SER.match(i))):
        for w in E:
            if w not in ("*34-ke-u", "o-pi-ke-wi-ri-je-u") and not w.startswith("-"): out[w] = "qualifier"
    return out
try:
    import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "co"))
    RARE_OTHER = _rare_other()
except Exception as _e:
    RARE_OTHER = {}
if __name__ == "__main__":
    import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lb_gold import GOLD
    c = collections.Counter(SERIES_GOLD.values()); both = [w for w in SERIES_GOLD if w in GOLD]
    agree = sum(SERIES_GOLD[w] == GOLD[w] for w in both)
    print(len(SERIES_GOLD), dict(c), "overlap with hand key", len(both), "agree", agree, [(w, SERIES_GOLD[w], GOLD[w]) for w in both if SERIES_GOLD[w] != GOLD[w]])
