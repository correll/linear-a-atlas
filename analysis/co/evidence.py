"""Constraint optimisation, phase P0: the evidence store. One row per (word, factor): what the factor says about the
word's kind, how often evidence of that strength was right on Linear B (hit rate), and the log-likelihood ratio in
bits. Per word the factors are combined as likelihoods (evidence 'kind k' with hit rate h counts h for k and (1-h)/4 for each other kind) on top of the prior; the ledger's bits are the gain in log-odds of the winning kind over its prior.
Factors so far (all from existing, controlled outputs):
  usage      kind_ensemble share, hit rate a smooth function of the share (co/usage_rate.py, Linear B at Linear A's size)
  list       kind of labelled list neighbours, hit rate by number of votes from list_calibration
  anchor     outside label (place match or place on the map, published accepted reading); hit rate assumed 0.90 (flagged)
  name match spelled like, or close to, a word at Knossos: person, at the rate measured against chance matches (co/z351.py)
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
# Evidence update, 10 Dec 2026 (owner's request after the overnight audit, CLAUDE.md W2-W17, S8-S13): by default the
# store now reads calibrations rebuilt on the HAND key only (lb_gold.py; the series key's persons are defined by tablet
# format, which made position-based rates circular), the usage model without word length (G14 / S12), and co/factors.py
# also without offering-object inscriptions (W11). LEGACY=1 rebuilds the store exactly as before from the old inputs.
LEGACY = bool(_os.environ.get("LEGACY"))
# X2 (owner, 12 Dec: "Yes, rebuild"): by default the store uses clue rates measured on the words each clue is given to
# (X2c list votes outside unit lists, X2d entry slot without other clues, X2e fine list votes and unit list without a
# list vote). X2OLD=1 (or LEGACY=1) rebuilds the store with the pooled rates of 10 Dec.
_X2ON = lambda k: (not LEGACY and not _os.environ.get("X2OLD")) or bool(_os.environ.get(k))
_NL = "" if LEGACY else "_nolen"; _HK = "" if LEGACY else "_handkey"
if LEGACY: _PCRATE = .81
else:
    _pc = J("people_counts_handkey")["Linear B, word + man/woman sign + number"]["counted 2 or more"]["kinds"]
    _PCRATE = round(sum(_pc.get(k, 0) for k in ("person", "title", "place")) / max(sum(_pc.values()), 1), 3)   # person, title or place among words counted with 2+ people
KINDS = ["person", "place", "transaction", "religious", "other"]
PRI_ACC = dict(person=.2, place=.2, transaction=.2, religious=.2, other=.2)
PRI_VOT = PRI_ACC
O = {o["id"]: o for o in J("objects")}
n = collections.Counter(); vot = collections.Counter()
import sys as _s; _s.path.insert(0, ROOT + "/analysis/co")
for d in __import__("corpus_corrections").load_lineara():   # corrected corpus (HT 17 RA-*164-TI)
    for t in d.tokens:
        if t.kind.value == "word" and "-" in t.text:
            n[t.text] += 1; vot[t.text] += O.get(d.id, {}).get("group") == "Religious / votive"
def prior(w): return PRI_VOT if n[w] and vot[w] == n[w] else PRI_ACC
def bits(hit, pr): hit = min(max(hit, .01), .99); return math.log2(hit / (1 - hit)) - math.log2(pr / (1 - pr))
rows = []
def add(w, factor, kind, hit, value, note="", assumed=False):
    if w not in n: return
    if factor in (_os.environ.get("DROPFACTORS") or "").split(","): return   # sensitivity run only (15 Dec, data/layout_clue_sensitivity.json); never set in the pipeline
    rows.append(dict(word=w, factor=factor, kind=kind, value=value, hit_rate=round(hit, 3) if hit is not None else None,
                     bits=round(bits(hit, prior(w)[kind]), 2) if hit is not None else None, assumed=assumed, note=note))
cal = J("kind_calibration" + _NL)["results"]["Linear B, subsets of Linear A's size and mix"]["bins"]
import sys as _sys; _sys.path.insert(0, ROOT + "/analysis/co")
from usage_rate import rate as calp   # usage rate: smooth in the share of votes (Z353), every class among the targets (Z321), known words as uncertain as Linear A's (Z352)
lab = J("roles3")["labelled"]
import sys; sys.path.insert(0, ROOT + "/analysis/co"); from anchors import anchors
# 15 Dec (Z351): a person anchor is a match in spelling with a name at Knossos; how often such a match is more than chance is measured, so
# it is a clue of its own at the measured rate. Places, accounting terms and formula words stay assumed at 0.90.
NMR = {} if LEGACY else {w: J("z351_result")["groups"][q]["rate"] for q, ws in J("z351_result")["anchors"].items() for w in ws}
for w, (k, s) in anchors().items():
    if w in NMR: add(w, "name match", k, NMR[w], "spelled like a word at Knossos" if w in J("z351_result")["anchors"]["exact"] else "close in spelling to a word at Knossos", "rate against chance matches (co/z351.py)")
    else: add(w, "anchor", k, .90, s, "Linear B match, place on the map or accepted reading", True)
if not LEGACY:   # 15 Dec: every other word of the corpus, a new document's words included, is compared with Knossos by the same rules
    from name_match import matches as _nm; _g = J("z351_result")["groups"]; _known = set(anchors())
    for w, (q, m) in _nm(n).items():
        if w in _known: continue
        if q == "exact place": add(w, "anchor", "place", .90, "spelled like the place " + m + " at Knossos", "Linear B match with a place", True)
        else: add(w, "name match", "person", _g[q]["rate"], "spelled like a word at Knossos" if q == "exact" else "close in spelling to a word at Knossos", "rate against chance matches (co/z351.py)")
for w, x in J("kind_ensemble" + _NL)["lexicon"].items(): add(w, "usage", x["kind"], calp(x["share"]), x["share"], "share of 100,000 fits; hit rate from Linear B")
SE = J("second_evidence" + _HK)   # step 41: second round of list votes, and coarse rates for the class 'name (person or place)'
if _os.environ.get("ULCOARSE"): SE["coarse_rates"]["unit_list"] = float(_os.environ["ULCOARSE"])   # sensitivity run only (15 Dec, data/unit_rate_sensitivity.json); never set in the pipeline
for w, x in J("list_calibration")["Linear A words given a kind by their list"]["words"].items():
    if w in SE["linear_a_round2"]: r2 = SE["linear_a_round2"][w]; add(w, "list", r2["kind"], r2["linear_b_hit_rate"], r2["evidence"] + " (second round)", "labelled neighbours plus neighbours settled in the first round (step 41)")
    elif x["linear_b_hit_rate"] is not None: add(w, "list", x["kind"], x["linear_b_hit_rate"], x["evidence"], "labelled neighbours in the same lists")
for x in J("total_words")["words"]:
    if x["p"] < 0.01: add(x["word"], "arithmetic", "transaction", .95, f"{x['matches']} of {x['checkable']} sums", "equals the sum of the entries above", True)
D = J("derivation_pairs"); lb = D["Linear B"]
for p in D["Linear A"]: add(p["base"], "derivation", "place", lb["places_among_bases"] / lb["gold_bases"], p["derived"], "base of an X / X-JA pair")
rl = [w for w, k in lab.items() if n[w] and vot[w] == n[w]]; rate = sum(lab[w] == "religious" for w in rl) / max(len(rl), 1)   # 15 Dec: the labelled words set this rate, so they do not receive the clue
for w in n:
    if vot[w] == n[w] and n[w] >= 2 and (LEGACY or w not in lab): add(w, "findspot", "religious", rate, f"{n[w]} uses, all on offering objects", f"rate among labelled offering-only words ({len(rl)})")
for x in J("formula_slots"):   # spelling variants of a formula word, found in the same slot on offering objects (co/formula_slots)
    for v in x.get("variants", {}):
        if v != x["word"] and v in n and vot[v] == n[v] and not any(r["word"] == v and r["factor"] == "findspot" for r in rows) and (LEGACY or v not in lab): add(v, "findspot", "religious", rate, f"spelling variant of the formula word {x['word']}, on an offering object", "formula slot and findspot (co/formula_slots)")
UL = J("unit_lists" + ("" if LEGACY else "_step25_handkey"))   # step 25: the 'quantity 1' signal lives in unit lists (runs of 3+ entries with 1 each): Linear B words there are
# persons 49% and persons or titles 72% (our 'person' includes designations); quantity 1 elsewhere: persons 10% -> not used
_ul = UL["Linear B"]["in_unit_lists"]; _rate = (_ul["kinds"].get("person", 0) + _ul["kinds"].get("title", 0)) / _ul["words"]
if _os.environ.get("ULRATE"): _rate = float(_os.environ["ULRATE"])   # sensitivity run only (15 Dec, data/unit_rate_sensitivity.json); never set in the pipeline
for w in UL["Linear A words in unit lists"]:
    add(w, "unit list", "person", _rate, "in a run of 3+ entries with 1 each", "Linear B: person or title this often; Linear A anchors in such lists: 10 of 11 persons")
if _os.environ.get("CTXVOTE"):   # Z314 (14 Dec): word-level votes from the scribal hand and the findspot; OFF by default (see data/z314_key.json)
    for x in J("z314_votes"):
        if x["word"] in n and (_os.environ["CTXVOTE"] in ("1", x["context"])): add(x["word"], x["context"] + " vote", x["kind"], x["rate"], x["strength"], "known words on the other documents of the same " + x["context"] + "; rate: lower of Knossos and Pylos (Z323)")
from tokens import sign_class   # goods and vessel signs tokenised as words (co/tokens.py)
import re as _re
for w in n:
    sc = sign_class(w)
    if sc == "sign": add(w, "logogram", "other", .95, "goods or vessel sign", "not a word: a logogram or ligature", True)
    elif sc == "sign with name" and _re.match(r"^\*[48]\d\d[A-Z]*-", w): add(w, "vessel name", "other", .90, "vessel sign with its name written out", "read as vessel names since Gordon 1957", True)
# Z330 (15 Dec): the frequency clue LEFT the ledger. With titles of office counted as persons, as the class is defined, its rate is 0.28, and on Linear B the
# product is no better with it. FREQCLUE=1 (sensitivity runs only) enters the former rows.
FP = J("frequency_prior")   # words on 6+ tablets are seldom personal names (co/frequency_prior.py): Linear B 8-14% of labelled words, Linear A anchors 1 of 8
for w, x in FP["Linear A words on 4+ tablets"].items():
    if x["tablets"] >= 6 and _os.environ.get("FREQCLUE"): add(w, "frequency", "person", FP["Linear B"]["6-9"]["person_share_of_labelled"], f"on {x['tablets']} tablets", "a low rate counts against 'person'")
for r in J("proposals_verdicts")["rows"]:
    if r["verdict"] in ("fits", "fits better than 95% of similar words", "does not fit"):
        add(r["word"], "bench", {"total": "transaction", "heading": "transaction", "formula": "religious", "recipient": "other"}.get(r["cat"].split(":")[0], r["cat"].split(":")[0] if r["cat"].split(":")[0] in KINDS else "other"),
            None, r["verdict"], f"{r['gloss']} ({r['source']})")
# step 42: counts of people. A word counted with 2+ people is a group, not one person's name (Linear B: 88% not personal names;
# person, title or place 81%)
PC = J("people_counts")["Linear A"]["list"]; ENTRY = {}
for w, x in PC.items():
    ENTRY[w] = "group" if x["entry"].startswith("group") else "individual"
    if ENTRY[w] == "group" and "people count" not in (_os.environ.get("DROPFACTORS") or "").split(","): rows.append(dict(word=w, factor="people count", kind="name", value=f"counted with {max(x['counts'])} people", hit_rate=_PCRATE, bits=None, assumed=False, coarse_only=True, note="a group: a designation, a class of people or the men of a place (co/people_counts.py)"))
# step 43: entry in a list of 5+ entries: person, title or place 78% on Linear B. Used only for words with no list, unit-list or
# anchor row (those rates were measured on entry words and already contain this)
ES = J("entry_slot"); _has = {r["word"] for r in rows if r["factor"] in ("list", "unit list", "anchor", "name match")}
for w in ES["linear_a_words"]:
    if w in n and w not in _has and "entry slot" not in (_os.environ.get("DROPFACTORS") or "").split(","): rows.append(dict(word=w, factor="entry slot", kind="name", value="entry in a list of " + ("6 or more" if ES["linear_a_longest_list"][w] >= 6 else "5"), hit_rate=(min(ES["rates"]["6+"], J("x2d_entry_outside")["no list vote, no unit list"]["name_class_share"]) if _X2ON("ENTRYOUT") else ES["rates"]["6+"]) if ES["linear_a_longest_list"][w] >= 6 else ES["rates"]["5"], bits=None, assumed=False, coarse_only=True, note="weak: the only evidence at sites without anchors (co/entry_slot.py)"))
# step 48 (9 Dec, plan P0): the factor interface (co/factors.py): six usage factors with Linear B likelihoods shrunk
# toward Linear A's own anchors (m = 10, fixed in advance); passes G5 (leave-one-out 78% vs 56% commonest kind; 76% vs
# 62% without the religious anchors; shuffled kinds 47%). Used only for words with no usage, list, unit-list or anchor
# row, so the same usage is not counted twice; hit rate = leave-one-out accuracy of its 80%+ bin.
try: SL = J("single_list_votes" + _HK)["p_name_given_vote"]
except Exception: SL = {}
FX = J("factors" + ("" if LEGACY else "_handkey_nooffer_nolength")); _has2 = {r["word"] for r in rows if r["factor"] in ("usage", "list", "unit list", "anchor", "name match", "findspot")}
# Corrected store: the co/factors.py usage model is left out. Without word length and offering objects its gate G5 gains 2
# points over the commonest kind (0.689 vs 0.667), and its 0.8+ calls are all 'person' on single-use words, i.e. the person
# base rate (S10b-S12). Fed in with its bin hit rate (0.84) on top of a flat prior it would add ~250 'persons at 80%+'
# that no test supports (first corrected run, 10 Dec 12:10Z). LEGACY=1 keeps it.
for w, x in (FX["lexicon"].items() if LEGACY else []):
    if w in n and w not in _has2 and not x["anchor"] and x["p"] >= .8 and x["kind"] in KINDS:
        add(w, "usage (Linear A-shrunk)", x["kind"], FX["G5"]["hit_rate_80plus"], f"naive Bayes {x['p']:.2f} on six usage factors", "co/factors.py; Linear B likelihoods shrunk toward Linear A anchors")
_dup = [k for k, c in collections.Counter((r["word"], r["factor"]) for r in rows if r["factor"] != "bench").items() if c > 1]; assert not _dup, _dup   # each clue enters once per word (15 Dec: I-PI-NA-MI-NA had the offering-object clue twice)
_XO = J("x2c_list_outside") if _X2ON("LISTOUT") else {}
_XE = J("x2e_fine_outside") if _X2ON("FINEOUT") else {}
_XC = J("x2_combination")["person_or_title_share_post_hoc"]
_ULW = {r["word"] for r in rows if r["factor"] == "unit list"}
_fac = collections.defaultdict(set)
for r in rows:
    if r["hit_rate"] is not None: _fac[r["word"]].add(r["factor"])
_PCL = {w: None for w, f in _fac.items() if {"people count", "list"} <= f and "unit list" not in f}
led = {}
K1 = len(KINDS) - 1
for w in n:
    pr = prior(w); ll = {k: math.log2(pr[k]) for k in KINDS}; used = collections.defaultdict(list)
    for r in rows:   # evidence 'kind = k' with hit rate h: likelihood h if the word is a k, (1 - h) spread over the other kinds
        if r["word"] != w or r["hit_rate"] is None or r.get("coarse_only"): continue
        h = r["hit_rate"]
        if _X2ON("FINEOUT") and r["factor"] == "list" and w not in _ULW:   # X2e (12 Dec): fine list rates outside unit lists
            _b = r["value"].replace(" (second round)", ""); _k = ("outside | round 2 raised: " if "second round" in r["value"] else "outside | round 1 ") + _b
            h = min(h, _XE.get(_k, {}).get("share", h))
        if r["factor"] == "unit list" and not _os.environ.get("ULRATE") and not any(x["word"] == w and x["factor"] == "list" for x in rows): h = min(h, _XC["unit only"])   # 15 Dec: person or title in a unit list without a list vote (rule: rates on the items that receive the clue and no stronger one)
        h = min(max(h, .01), .99); used[r["kind"]].append(r["factor"])
        r["rate_used"] = round(h, 6); r["bits"] = round(bits(h, pr[r["kind"]]), 2)   # 16 Dec: the rate that enters the product (hit_rate is the one measured over all words that carry the clue)
        for k in KINDS: ll[k] += math.log2(h if k == r["kind"] else (1 - h) / K1)
    crows = [r for r in rows if r["word"] == w and r.get("coarse_only")]
    if not used and not crows: continue
    m = max(ll.values()); p = {k: 2 ** (v - m) for k, v in ll.items()}; z = sum(p.values()); p = {k: v / z for k, v in p.items()}
    best = max(p, key=p.get)
    # coarse class 'name (person or place)': list and unit-list rows vote for the class with their Linear B class rates (step 41)
    cl = {c: math.log2(.25) for c in ("name", "transaction", "religious", "other")}
    for r in rows:
        if r["word"] != w or r["hit_rate"] is None: continue
        c = "name" if r["kind"] in ("person", "place") else r["kind"]; h = r["hit_rate"]
        if c == "name" and r["factor"] == "list": h = SE["coarse_rates"]["list"].get(r["value"].replace(" (second round)", ""), h)
        if c == "name" and r["factor"] == "list" and n[w] <= 2 and SL:   # seen once or twice: one-list calibration (co/single_list_votes.py, 9 Dec)
            h = SL.get(r["value"].replace(" (second round)", ""), h)
        if c == "name" and r["factor"] == "list" and _X2ON("LISTOUT") and not any(x["word"] == w and x["factor"] == "unit list" for x in rows):   # X2c (12 Dec): class rate outside unit lists
            h = min(h, _XO.get("outside | " + r["value"].replace(" (second round)", ""), {}).get("name_class_share", h))
        if c == "name" and r["factor"] == "unit list" and _X2ON("FINEOUT") and not any(x["word"] == w and x["factor"] == "list" for x in rows):   # X2e (B)
            h = min(SE["coarse_rates"]["unit_list"], _XE["unit list, no list vote | person, title or place"]["share"])
        elif c == "name" and r["factor"] == "unit list": h = SE["coarse_rates"]["unit_list"] if not _os.environ.get("ULSTRICT") else round(sum(UL["Linear B"]["in_unit_lists"]["kinds"].get(k, 0) for k in ("person", "place")) / UL["Linear B"]["in_unit_lists"]["words"], 3)   # X2b (12 Dec): person or place only, as the class is defined
        if r["factor"] == "frequency": continue
        if w in _PCL:   # Z329 (15 Dec): people count and list vote together are overstated on Linear B (0.97 stated, 0.74 right), so the word gets the stronger of the two only (list rows come before people-count rows)
            if r["factor"] == "list":
                _PCL[w] = h
                if h <= _PCRATE: continue
            elif r["factor"] == "people count" and _PCL[w] > _PCRATE: continue
        h = min(max(h, .01), .99); r["name_rate_used"] = round(h, 6)   # the same for the pooled classes; a row without it does not enter (the weaker of a people count and a list vote)
        for c2 in cl: cl[c2] += math.log2(h if c2 == c else (1 - h) / 3)
    mm = max(cl.values()); cp = {c: 2 ** (v - mm) for c, v in cl.items()}; name_p = cp["name"] / sum(cp.values())
    if not used:   # only class evidence: no fine kind
        led[w] = dict(uses=n[w], kind="name", name_class=round(name_p, 3), posterior=round(name_p, 3), bits=round(math.log2(name_p / (1 - name_p + 1e-9)) - math.log2(1 / 3), 2),
                      factors=sorted({r["factor"] for r in crows}), conflicts=[], entry=ENTRY.get(w)); continue
    led[w] = dict(uses=n[w], kind=best, name_class=round(name_p, 3), entry=ENTRY.get(w), posterior=round(p[best], 3), bits=round(math.log2(p[best] / (1 - p[best] + 1e-9)) - math.log2(pr[best] / (1 - pr[best])), 2),
                  factors=sorted(set(used.get(best, []))), conflicts=sorted(k for k in used if k != best))
for w, x in led.items():   # what the dictionary shows: the fine kind when it stands at 80%+, else the class 'name' when that is the stronger statement
    if x["kind"] != "name" and x["posterior"] >= .8: x["label"], x["label_p"] = x["kind"], x["posterior"]
    elif x["name_class"] >= .5 and x["name_class"] >= x["posterior"]: x["label"], x["label_p"] = "name", x["name_class"]
    else: x["label"], x["label_p"] = x["kind"], x["posterior"]
FINE = {w: x for w, x in led.items() if x["kind"] != "name"}
summ = dict(word_types=len(n), with_evidence=len(led), with_fine_evidence=len(FINE), rows=len(rows), by_factor=dict(collections.Counter(r["factor"] for r in rows)),
            posterior_80=sum(x["posterior"] >= .8 for x in FINE.values()), posterior_90=sum(x["posterior"] >= .9 for x in FINE.values()),
            two_or_more_factors=sum(len(x["factors"]) >= 2 for x in led.values()), conflicts=sum(bool(x["conflicts"]) for x in led.values()),
            kinds_at_80=dict(collections.Counter(x["kind"] for x in FINE.values() if x["posterior"] >= .8)),
            name_class_only_80=sum((x["kind"] == "name" or x["posterior"] < .8) and x["name_class"] >= .8 for x in led.values()),
            something_at_80=sum(x["posterior"] >= .8 or x["name_class"] >= .8 for x in led.values()),
            probable_50_80=sum(.5 <= max(x["posterior"], x["name_class"]) < .8 for x in led.values()),
            groups=sum(x.get("entry") == "group" for x in led.values()), individuals=sum(x.get("entry") == "individual" for x in led.values()))
print(summ)
print("conflicts:", [(w, x["kind"], x["conflicts"]) for w, x in led.items() if x["conflicts"]][:15])
json.dump(dict(summary=summ, priors=dict(accounts=PRI_ACC, offering_only=PRI_VOT), ledger=led, rows=rows), open(ROOT + "/data/" + _os.environ.get("OUTF", "evidence") + ".json", "w"), indent=1, ensure_ascii=False)
