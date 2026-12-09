"""Step 43 (dark sites): what does standing as an entry in a long list say by itself? An entry = a word followed by a
quantity (or a goods sign and a quantity). Linear B calibration (Knossos + Pylos, hand key of frequent words, which
is the conservative choice: it holds many goods words and adjectives that Linear A writes as signs): share of entry
words that are a person, a title or a place, by the length of the list. Linear A check on its own anchors.
The rate for lists of 5+ entries is used as weak evidence for the coarse class 'name (person or place)' — the only
evidence available at sites without anchors (Zakros, Palaikastro, Tylissos). Writes data/entry_slot.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, collections, json, re
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from anchors import anchors
import aegean
NAME = ("person", "title", "place")
def entrywords(corpus, keep, minlen=2):
    E = collections.Counter(); site = collections.defaultdict(set)
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]; ent = []
        for i, t in enumerate(T):
            if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text):
                a = T[i + 1] if i + 1 < len(T) else None; b = T[i + 2] if i + 2 < len(T) else None
                if a is not None and (a.kind.value == "numeral" or (a.kind.value == "logogram" and b is not None and b.kind.value == "numeral")): ent.append(t.text)
        if len(ent) >= minlen:
            for w in ent: E[w] += 1; site[getattr(d.meta, "site", "")].add(w)
    return E, site
if __name__ == "__main__":
    keep = lambda i: i[:2] in ("KN", "PY"); out = {"Linear B (hand key)": {}}
    for m in (2, 3, 4, 5, 6):
        E, _ = entrywords("damos", keep, m); W = [w for w in E if w in GOLD]
        out["Linear B (hand key)"][f"lists of {m}+ entries"] = dict(key_words=len(W), person_title_or_place=round(sum(GOLD[w] in NAME for w in W) / len(W), 3))
    AN = {w: k for w, (k, s) in anchors().items()}; E5, site = entrywords("lineara", lambda i: True, 5); W = [w for w in E5 if w in AN]
    out["Linear A anchors in lists of 5+"] = dict(words=len(W), person_or_place=sum(AN[w] in ("person", "place") for w in W), others=sorted(w for w in W if AN[w] not in ("person", "place")))
    # step 47: by the longest list a word stands in (not 'at least'): exactly 5 is much weaker than 6 and more
    def longest(corpus, keep):
        M = collections.Counter()
        for m in range(2, 40):
            E, _ = entrywords(corpus, keep, m)
            if not E: break
            for w in E: M[w] = m          # lists of m+ entries contain w -> its longest list has at least m entries
        return M
    MB = longest("damos", keep); by = {}
    for name, lo, hi in (("2", 2, 2), ("3-4", 3, 4), ("5", 5, 5), ("6+", 6, 99)):
        W = [w for w in MB if w in GOLD and lo <= MB[w] <= hi]; k = sum(GOLD[w] in NAME for w in W)
        by[name] = dict(key_words=len(W), person_title_or_place=round(k / len(W), 3))
    out["Linear B by longest list"] = by; MA = longest("lineara", lambda i: True)
    out["rates"] = {"5": by["5"]["person_title_or_place"], "6+": by["6+"]["person_title_or_place"]}
    out["linear_a_longest_list"] = {w: MA[w] for w in E5 if AN.get(w) != "transaction"}
    rate = out["Linear B (hand key)"]["lists of 5+ entries"]["person_title_or_place"]
    out["rate_used"] = rate; out["linear_a_words"] = sorted(w for w in E5 if AN.get(w) != "transaction")
    out["by_site"] = {s: len(v) for s, v in sorted(site.items(), key=lambda x: -len(x[1]))}
    json.dump(out, open(ROOT + "/data/entry_slot.json", "w"), indent=1, ensure_ascii=False)
    print({k: v for k, v in out.items() if k != "linear_a_words"}, len(out["linear_a_words"]))
