"""Constraint optimisation, phase P0: the evidence store. One row per (word, factor): what the factor says about the
word's kind, how often evidence of that strength was right on Linear B (hit rate), and the log-likelihood ratio in
bits. Per word the factors are combined as likelihoods (evidence 'kind k' with hit rate h counts h for k and (1-h)/4 for each other kind) on top of the prior; the ledger's bits are the gain in log-odds of the winning kind over its prior.
Factors so far (all from existing, controlled outputs):
  usage      kind_ensemble share, hit rate per share bin from kind_calibration (Linear B at Linear A's size)
  list       kind of labelled list neighbours, hit rate by number of votes from list_calibration
  anchor     outside label (Linear B name or place match, published accepted reading); hit rate assumed 0.90 (flagged)
  arithmetic followed by the sum of the entries above it (total_words; KU-RO only), hit rate assumed 0.95 (flagged)
  derivation base of an X / X-JA pair: place 20 of 31 on Linear B
  findspot   every use on an offering object: religious/formula word (rate from Linear A's own labelled words)
  unit list  the word stands in a run of 3+ entries with 1 each: person or title 72% on Linear B (co/unit_lists.py);
             replaces the cruder 'median quantity 1' factor of step 16
  logogram / vessel name  sign groups that are goods or vessel signs, alone or with their name (co/tokens.py); kind 'other'
  frequency  on 6+ tablets: a person only 14% of the time on Linear B (counts against 'person')
  bench      a published meaning that fits / does not fit its prediction: recorded, no bits yet (needs calibration)
Prior: flat over the five kinds. The hit rates are accuracies measured under Linear B's own mix of kinds, so they
already contain a prior; with a flat prior a word with one factor gets exactly that factor's hit rate (a first run
with a 55% person prior counted the prior twice: 149 words at 80%+ instead of 61). Phase P2 replaces this with
measured likelihood ratios and a measured prior.
Factors are summed per (word, kind) as if independent; usage and anchor share features, so the total is an upper
bound. Writes data/evidence.json with the rows and a ledger per word (best kind, bits, posterior)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, math, collections
import aegean
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
KINDS = ["person", "place", "transaction", "religious", "other"]
PRI_ACC = dict(person=.2, place=.2, transaction=.2, religious=.2, other=.2)
PRI_VOT = PRI_ACC
O = {o["id"]: o for o in J("objects")}
n = collections.Counter(); vot = collections.Counter()
for d in aegean.load("lineara"):
    for t in d.tokens:
        if t.kind.value == "word" and "-" in t.text:
            n[t.text] += 1; vot[t.text] += O.get(d.id, {}).get("group") == "Religious / votive"
def prior(w): return PRI_VOT if n[w] and vot[w] == n[w] else PRI_ACC
def bits(hit, pr): hit = min(max(hit, .01), .99); return math.log2(hit / (1 - hit)) - math.log2(pr / (1 - pr))
rows = []
def add(w, factor, kind, hit, value, note="", assumed=False):
    if w not in n: return
    rows.append(dict(word=w, factor=factor, kind=kind, value=value, hit_rate=round(hit, 3) if hit is not None else None,
                     bits=round(bits(hit, prior(w)[kind]), 2) if hit is not None else None, assumed=assumed, note=note))
cal = J("kind_calibration")["results"]["Linear B, subsets of Linear A's size and mix"]["bins"]
def calp(s):
    for b, x in cal.items():
        lo, hi = map(float, b.split("-"))
        if lo <= s < hi or (hi == 1.0 and s >= lo): return x["accuracy"]
lab = J("roles3")["labelled"]
import sys; sys.path.insert(0, ROOT + "/analysis/co"); from anchors import anchors
for w, (k, s) in anchors().items(): add(w, "anchor", k, .90, s, "Linear B match, place on the map or accepted reading", True)
for w, x in J("kind_ensemble")["lexicon"].items(): add(w, "usage", x["kind"], calp(x["share"]), x["share"], "share of 2,000 fits; hit rate from Linear B")
for w, x in J("list_calibration")["Linear A words given a kind by their list"]["words"].items():
    if x["linear_b_hit_rate"] is not None: add(w, "list", x["kind"], x["linear_b_hit_rate"], x["evidence"], "labelled neighbours in the same lists")
for x in J("total_words")["words"]:
    if x["p"] < 0.01: add(x["word"], "arithmetic", "transaction", .95, f"{x['matches']} of {x['checkable']} sums", "equals the sum of the entries above", True)
D = J("derivation_pairs"); lb = D["Linear B"]
for p in D["Linear A"]: add(p["base"], "derivation", "place", lb["places_among_bases"] / lb["gold_bases"], p["derived"], "base of an X / X-JA pair")
rl = [w for w, k in lab.items() if n[w] and vot[w] == n[w]]; rate = sum(lab[w] == "religious" for w in rl) / max(len(rl), 1)
for w in n:
    if vot[w] == n[w] and n[w] >= 2: add(w, "findspot", "religious", rate, f"{n[w]} uses, all on offering objects", f"rate among labelled offering-only words ({len(rl)})")
UL = J("unit_lists")   # step 25: the 'quantity 1' signal lives in unit lists (runs of 3+ entries with 1 each): Linear B words there are
# persons 49% and persons or titles 72% (our 'person' includes designations); quantity 1 elsewhere: persons 10% -> not used
_ul = UL["Linear B"]["in_unit_lists"]; _rate = (_ul["kinds"].get("person", 0) + _ul["kinds"].get("title", 0)) / _ul["words"]
for w in UL["Linear A words in unit lists"]:
    add(w, "unit list", "person", _rate, "in a run of 3+ entries with 1 each", "Linear B: person or title this often; Linear A anchors in such lists: 10 of 11 persons")
from tokens import sign_class   # goods and vessel signs tokenised as words (co/tokens.py)
import re as _re
for w in n:
    sc = sign_class(w)
    if sc == "sign": add(w, "logogram", "other", .95, "goods or vessel sign", "not a word: a logogram or ligature", True)
    elif sc == "sign with name" and _re.match(r"^\*[48]\d\d[A-Z]*-", w): add(w, "vessel name", "other", .90, "vessel sign with its name written out", "read as vessel names since Gordon 1957", True)
FP = J("frequency_prior")   # words on 6+ tablets are seldom personal names (co/frequency_prior.py): Linear B 8-14% of labelled words, Linear A anchors 1 of 8
for w, x in FP["Linear A words on 4+ tablets"].items():
    if x["tablets"] >= 6: add(w, "frequency", "person", FP["Linear B"]["6-9"]["person_share_of_labelled"], f"on {x['tablets']} tablets", "a low rate counts against 'person'")
for r in J("proposals_verdicts")["rows"]:
    if r["verdict"] in ("fits", "fits better than 95% of similar words", "does not fit"):
        add(r["word"], "bench", {"total": "transaction", "heading": "transaction", "formula": "religious", "recipient": "other"}.get(r["cat"].split(":")[0], r["cat"].split(":")[0] if r["cat"].split(":")[0] in KINDS else "other"),
            None, r["verdict"], f"{r['gloss']} ({r['source']})")
led = {}
K1 = len(KINDS) - 1
for w in n:
    pr = prior(w); ll = {k: math.log2(pr[k]) for k in KINDS}; used = collections.defaultdict(list)
    for r in rows:   # evidence 'kind = k' with hit rate h: likelihood h if the word is a k, (1 - h) spread over the other kinds
        if r["word"] != w or r["hit_rate"] is None: continue
        h = min(max(r["hit_rate"], .01), .99); used[r["kind"]].append(r["factor"])
        for k in KINDS: ll[k] += math.log2(h if k == r["kind"] else (1 - h) / K1)
    if not used: continue
    m = max(ll.values()); p = {k: 2 ** (v - m) for k, v in ll.items()}; z = sum(p.values()); p = {k: v / z for k, v in p.items()}
    best = max(p, key=p.get)
    led[w] = dict(uses=n[w], kind=best, posterior=round(p[best], 3), bits=round(math.log2(p[best] / (1 - p[best] + 1e-9)) - math.log2(pr[best] / (1 - pr[best])), 2),
                  factors=sorted(set(used.get(best, []))), conflicts=sorted(k for k in used if k != best))
summ = dict(word_types=len(n), with_evidence=len(led), rows=len(rows), by_factor=dict(collections.Counter(r["factor"] for r in rows)),
            posterior_80=sum(x["posterior"] >= .8 for x in led.values()), posterior_90=sum(x["posterior"] >= .9 for x in led.values()),
            two_or_more_factors=sum(len(x["factors"]) >= 2 for x in led.values()), conflicts=sum(bool(x["conflicts"]) for x in led.values()),
            kinds_at_80=dict(collections.Counter(x["kind"] for x in led.values() if x["posterior"] >= .8)))
print(summ)
print("conflicts:", [(w, x["kind"], x["conflicts"]) for w, x in led.items() if x["conflicts"]][:15])
json.dump(dict(summary=summ, priors=dict(accounts=PRI_ACC, offering_only=PRI_VOT), ledger=led, rows=rows), open(ROOT + "/data/evidence.json", "w"), indent=1, ensure_ascii=False)
