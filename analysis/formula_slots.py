"""Libation-formula slots (finding 'formulaslots'): for each formula word, how many spellings it has, the share of
non-standard spellings, and whether spelling goes with region (mutual information form x region, against regions
shuffled among occurrences, 5,000 draws). Rebuilt on 7 Dec 2026 from data/formula.json; the earlier code was not
saved. Writes data/formula_slots.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, math, random, collections
rng = random.Random(1)
R = json.load(open(ROOT + "/data/formula.json"))
def mi(pairs):
    n = len(pairs); a = collections.Counter(x for x, _ in pairs); b = collections.Counter(y for _, y in pairs); j = collections.Counter(pairs)
    return sum(c / n * math.log(c * n / (a[x] * b[y])) for (x, y), c in j.items())
out = []
for w in dict.fromkeys(r["canon"] for r in R):
    rows = [r for r in R if r["canon"] == w]
    if len(rows) < 5: continue
    forms = collections.Counter(r["form"] for r in rows)
    P = [(r["form"], r["region"]) for r in rows]; o = mi(P); regs = [y for _, y in P]; null = []
    for _ in range(10000):
        rng.shuffle(regs); null.append(mi([(x, y) for (x, _), y in zip(P, regs)]))
    out.append(dict(word=w, n=len(rows), forms=len(forms), variant_share=round(1 - forms[w] / len(rows), 2), mi_form_region=round(o, 3),
                    null_mean=round(sum(null) / len(null), 3), p=round((sum(x >= o for x in null) + 1) / 10001, 4), variants=dict(forms.most_common(6))))
    print(out[-1])
json.dump(out, open(ROOT + "/data/formula_slots.json", "w"), indent=1, ensure_ascii=False)
