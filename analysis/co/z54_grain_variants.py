"""P31 Z54 (pre-registered 15:1xZ): grain-variant signs as crossings. For every word standing directly before a grain
sign (GRA or a GRA+X ligature) in its phrase, list on all its tablets: which grain sign follows it (if any), and whether
it stands before a number with no grain sign. A grain-variant NAME should take the same ligature each time it carries
one; a recipient should take whatever the list's grain is. Descriptive, recurring words only, plus a count: words
seen with 2+ different GRA ligatures vs always the same. Writes data/z54_grain_variants.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections
import aegean
clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
D = list(aegean.load("lineara")); nd = collections.Counter(w for d in D for w in {t.text for t in d.tokens if t.kind.value == "word" and clean(t.text)})
uses = collections.defaultdict(list)
for d in D:
    T = list(d.tokens)
    for i, t in enumerate(T):
        if t.kind.value != "word" or not clean(t.text) or nd[t.text] < 2: continue
        nxt = None; num = False
        for u in T[i + 1:]:
            if u.kind.value == "word": break
            if u.kind.value == "logogram" and nxt is None: nxt = u.text
            if u.kind.value == "numeral": num = True
        uses[t.text].append((d.id, nxt, num))
G = {w: L for w, L in uses.items() if any(x[1] and x[1].startswith("GRA") for x in L)}
out = {}
for w, L in G.items():
    ligs = collections.Counter(x[1] for x in L if x[1] and x[1].startswith("GRA"))
    out[w] = dict(uses=[f"{a}: {b or '-'}{' n' if c else ''}" for a, b, c in L], grain_signs=dict(ligs), same_each_time=len(ligs) == 1, other_signs=sorted({x[1] for x in L if x[1] and not x[1].startswith("GRA")}))
json.dump(out, open(ROOT + "/data/z54_grain_variants.json", "w"), indent=1, ensure_ascii=False)
for w, v in sorted(out.items(), key=lambda x: -len(x[1]["uses"])): print(w, v["grain_signs"], "| other signs:", v["other_signs"], "|", v["uses"][:6])
