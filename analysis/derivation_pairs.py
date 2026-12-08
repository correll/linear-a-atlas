"""Owner's to-do B (network), derivation layer: pairs of words X / X-JA (with X's last syllable allowed to change its
vowel and an -I- allowed before JA, as in Linear A SU-KI-RI-TA / SU-KI-RI-TE-I-JA and Linear B ko-no-so / ko-no-si-jo).
Bases of 3+ signs only (shorter ones match by chance). Linear B check (Knossos + Pylos): is the base word of such a
pair a place more often than gold-kinded words in general? (Fisher; and how many gold places have such a pair.)
Linear A: the pairs and the kinds of their bases. Writes data/derivation_pairs.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re, sys
import aegean
from scipy.stats import fisher_exact
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
def vocab(c, keep=lambda i: True):
    V = collections.Counter()
    for d in aegean.load(c):
        if not keep(d.id): continue
        for t in d.tokens:
            if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text): V[t.text] += 1
    return V
def cons(s): m = re.match(r"^([A-Za-z]*?)([AEIOUaeiou])", s); return m.group(1).lower() if m else None
def pairs(V, sfx):
    out = []
    for b in V:
        s = b.split("-")
        if s[-1].upper() not in sfx: continue
        stem = s[:-1]
        if stem and stem[-1].upper() == "I": stem = stem[:-1]
        if len(stem) < 3: continue
        for a in V:
            t = a.split("-")
            if a != b and len(t) == len(stem) and [x.upper() for x in t[:-1]] == [x.upper() for x in stem[:-1]] and cons(t[-1]) == cons(stem[-1]) and cons(t[-1]) is not None:
                out.append((a, b))
    return out
out = {}
VB = vocab("damos", lambda i: i[:2] in ("KN", "PY")); PB = pairs(VB, {"JA", "JO"})
G = {w: k for w, k in GOLD.items() if w in VB}
bases = {a for a, _ in PB if a in G}
a = sum(G[w] == "place" for w in bases); b = sum(G[w] == "place" for w in G if w not in bases)
out["Linear B"] = dict(pairs=len(PB), gold_bases=len(bases), places_among_bases=a, places_among_other_gold=b, other_gold=len(G) - len(bases),
                        p=round(float(fisher_exact([[a, len(bases) - a], [b, len(G) - len(bases) - b]], alternative="greater")[1]), 4),
                        gold_places_with_a_pair=sum(1 for w in G if G[w] == "place" and w in bases), gold_places=sum(1 for w in G if G[w] == "place"),
                        examples=[p for p in PB if p[0] in G][:30])
print({k: v for k, v in out["Linear B"].items() if k != "examples"}, out["Linear B"]["examples"][:12])
VA = vocab("lineara"); PA = pairs(VA, {"JA"})
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
lab = J("roles3")["labelled"]; lc = J("list_calibration")["Linear A words given a kind by their list"]["words"]; ke = J("kind_ensemble")["lexicon"]
def kind(w): return lab.get(w) or (lc[w]["kind"] if w in lc else None) or (ke[w]["kind"] + "?" if w in ke else None)
out["Linear A"] = [dict(base=a, derived=b, base_kind=kind(a), derived_kind=kind(b), base_uses=VA[a], derived_uses=VA[b]) for a, b in PA]
print(out["Linear A"])
json.dump(out, open(ROOT + "/data/derivation_pairs.json", "w"), indent=1, ensure_ascii=False)
