"""Pre-registered test (lead of 7 Dec, notes/2026-12-07-offline-tests.md): Linear A words ending in an S-series sign
(and, second, a T-series sign) are place names. The lead rested on 8 labelled/usage-classified words (5 places).
Test on words that got a kind later and independently of the ending: the combined kind model and list spreading
(meaningsearch steps 5-6, 15), leaving out the outside-labelled words and the 5 words of the lead. Fisher test of
S-final (T-final) share among words called places vs the rest. Power: if true places ended in S as often as a
cautious 30% (the lead had 62%) and the model's place calls were right 60% of the time (steps 14-15), the expected
S share among place calls is 0.6*0.3 + 0.4*(base rate); binomial chance of seeing as few as observed.
Writes data/splaces_test.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections
from scipy.stats import fisher_exact, binom
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
ck = J("combined_kinds")["lexicon"]; lc = J("list_calibration")["Linear A words given a kind by their list"]["words"]; lab = J("roles3")["labelled"]
LEAD = {"TU-RU-SA", "A-SE", "DU-RE-ZA-SE", "U-*34-SI", "KU-NI-SU"}
src = {w: k for w, k in ck.items() if k != "unknown"}
for w, x in lc.items(): src.setdefault(w, x["kind"])
words = {w: k for w, k in src.items() if w not in lab and w not in LEAD and "-" in w}
def cons(w):
    s = w.split("-")[-1].rstrip("₂₃"); return s[:-1] if len(s) > 1 and s[-1] in "AEIOU" else ""
out = dict(words=len(words), kinds=dict(collections.Counter(words.values())))
for C in ("S", "T"):
    P = [w for w, k in words.items() if k == "place"]; O = [w for w, k in words.items() if k != "place"]
    a = sum(cons(w) == C for w in P); b = sum(cons(w) == C for w in O); base = b / len(O)
    p = fisher_exact([[a, len(P) - a], [b, len(O) - b]], alternative="greater")[1]
    exp = 0.6 * 0.3 + 0.4 * base
    out[C + "-final"] = dict(places=len(P), places_hit=a, others=len(O), others_hit=b, share_places=round(a / len(P), 3), share_others=round(base, 3),
                             p_enriched=round(float(p), 4), expected_share_if_lead_true=round(exp, 3), chance_of_so_few_if_lead_true=round(float(binom.cdf(a, len(P), exp)), 4),
                             examples=[w for w in P if cons(w) == C])
    print(C, out[C + "-final"])
json.dump(out, open(ROOT + "/data/splaces_test.json", "w"), indent=1, ensure_ascii=False)
