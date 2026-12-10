"""Plan P8 Q2 ('depth', as in cryptanalysis: many copies of one text): the copies of the libation formula
(data/formula.json: each attested formula word with its canonical form, site, region) are aligned word by word by
their canonical slot. Each variant is classed by where it differs from the canonical form: initial (a sign added,
dropped or changed at the start), final (at the end), internal, or several. Then two tests:
 (1) do variants cluster in inscriptions? (an inscription with one variant word has others) - variant flags
     shuffled among the formula words of the same region (NPERM), statistic = number of inscriptions with 2+ variants;
 (2) do FINAL changes cluster? (ending changes moving together in one inscription would fit grammatical agreement
     or a local inflection; spelling slips would be independent) - same shuffle, on final-change flags.
A Linear B calibration of 'final change = inflection' is not yet available (no lemma key); stated as a limit.
Writes data/formula_depth.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections
NPERM = int(_os.environ.get("NPERM", 10000)); rng = random.Random(41)
R = json.load(open(ROOT + "/data/formula.json"))
def where(form, canon):
    a, b = form.split("-"), canon.split("-")
    if a == b: return "same"
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]: i += 1
    j = 0
    while j < min(len(a), len(b)) - i and a[-1 - j] == b[-1 - j]: j += 1
    start, end = i == 0, j == 0
    return "initial" if start and not end else "final" if end and not start else "internal" if not start and not end else "both ends"
for r in R: r["where"] = where(r["form"], r["canon"])
pos = collections.Counter(r["where"] for r in R if r["where"] != "same")
by = collections.defaultdict(list)
for r in R: by[r["id"]].append(r)
def stat(flag):
    return sum(1 for rows in by.values() if sum(flag[id(x)] for x in rows) >= 2)
def test(pred):
    flag = {id(r): pred(r) for r in R}; obs = stat(flag); ge = 0
    reg = collections.defaultdict(list)
    for r in R: reg[r["region"]].append(r)
    for _ in range(NPERM):
        f = {}
        for rows in reg.values():
            v = [flag[id(x)] for x in rows]; rng.shuffle(v); f.update({id(x): y for x, y in zip(rows, v)})
        ge += stat(f) >= obs
    return dict(observed_inscriptions_with_2plus=obs, flagged_words=sum(flag.values()), p=round((ge + 1) / (NPERM + 1), 4),
                inscriptions=[i for i, rows in by.items() if sum(flag[id(x)] for x in rows) >= 2])
res = dict(formula_words=len(R), inscriptions=len(by), variant_positions=dict(pos),
           any_variant=test(lambda r: r["where"] != "same"), final_change=test(lambda r: r["where"] in ("final", "both ends")),
           examples={r["id"]: [(x["canon"], x["form"], x["where"]) for x in by[r["id"]] if x["where"] != "same"] for r in R if sum(x["where"] != "same" for x in by[r["id"]]) >= 2})
print(json.dumps({k: v for k, v in res.items() if k != "examples"}, ensure_ascii=False)); print(json.dumps(res["examples"], ensure_ascii=False)[:1500])
json.dump(res, open(ROOT + "/data/formula_depth.json", "w"), indent=1, ensure_ascii=False)
