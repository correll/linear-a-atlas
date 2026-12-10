"""Y2 (pre-registered; operationalised in CLAUDE.md before running): livestock share on sealed nodules vs tablets."""
import os as _os, re, json, random, collections, aegean
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
LIVE = {"OVIS", "CAP", "BOS", "SUS", "EQU"}
def base(x): return re.split(r"[:;+\[\]]", x)[0].strip()
def is_com(b): return len(b) >= 3 and b.isalpha() and b.isupper() and b not in ("VIR", "MUL")
def value(d):
    B = [base(t.text) for t in d.tokens if t.kind.value == "logogram"]
    C = [b for b in B if is_com(b)]
    return sum(b in LIVE for b in C) / len(C) if C else None
def run(rows, sites, seed):
    rows = [r for r in rows if r[0] in sites]
    def stat(lab):
        tot = w = 0
        for s in sites:
            nod = [v for (ss, l, v) in zip([r[0] for r in rows], lab, [r[2] for r in rows]) if ss == s and l]
            tab = [v for (ss, l, v) in zip([r[0] for r in rows], lab, [r[2] for r in rows]) if ss == s and not l]
            if nod and tab: tot += len(nod) * (sum(nod) / len(nod) - sum(tab) / len(tab)); w += len(nod)
        return tot / w if w else float("nan")
    lab = [r[1] for r in rows]; obs = stat(lab); rng = random.Random(seed); ge = 0
    idx = collections.defaultdict(list)
    for k, r in enumerate(rows): idx[r[0]].append(k)
    for _ in range(10000):
        L2 = lab[:]
        for s, ks in idx.items():
            vals = [lab[k] for k in ks]; rng.shuffle(vals)
            for k, v in zip(ks, vals): L2[k] = v
        ge += stat(L2) >= obs
    per = {}
    for s in sites:
        nod = [r[2] for r in rows if r[0] == s and r[1]]; tab = [r[2] for r in rows if r[0] == s and not r[1]]
        per[s] = dict(nodules=len(nod), nodule_mean=round(sum(nod) / len(nod), 3) if nod else None, tablets=len(tab), tablet_mean=round(sum(tab) / len(tab), 3) if tab else None)
    return dict(observed=round(obs, 4), p_val=(ge + 1) / 10001, per_site=per)
rowsB = []
for d in aegean.load("damos"):
    sup = d.meta.support or ""; v = value(d)
    if v is None: continue
    if sup in ("nodule, sealed", "irregular nodule, sealed"): rowsB.append((d.meta.site, True, v))
    elif sup == "tablet": rowsB.append((d.meta.site, False, v))
out = dict(primary=run(rowsB, ["Thebes", "Knossos"], 2), thebes=run(rowsB, ["Thebes"], 21), knossos=run(rowsB, ["Knossos"], 22),
           secondary=run(rowsB, ["Pylos", "Mycenae"], 23))
if out["primary"]["p_val"] < 0.05:
    rowsA = []
    for d in aegean.load("lineara"):
        v = value(d)
        if v is None: continue
        if re.search(r"W[abc]", d.id): rowsA.append((d.meta.site, True, v))
        elif (d.meta.support or "").lower() == "tablet": rowsA.append((d.meta.site, False, v))
    sites = sorted({r[0] for r in rowsA if r[1]} & {r[0] for r in rowsA if not r[1]})
    out["linear_a"] = run(rowsA, sites, 24); out["linear_a"]["sites"] = sites
json.dump(out, open(ROOT + "/data/y2_animals_under_seal.json", "w"), indent=1)
print(json.dumps(out, indent=1))
# Correction added after the pre-registered Linear A arm ran: our Linear A corpus writes most livestock signs as numbers
# (*21, *22, *23, *85), which the named-base rule misses. This arm reuses Y3's sign definitions, fixed at 12:xxZ.
LIVA = re.compile(r"^\*?(21|22|23|85)[FM]?\b|^\*(21|22|23|85)|^CAP"); COMA = re.compile(r"^(GRA|VIN|OLE|OLIV|NI|CYP|AROM)")
rowsA2 = []
for d in aegean.load("lineara"):
    lg = [t.text for t in d.tokens if t.kind.value == "logogram"]
    nl = sum(bool(LIVA.match(x)) for x in lg); nc = sum(bool(COMA.match(x)) for x in lg)
    if nl + nc == 0: continue
    v = nl / (nl + nc)
    if re.search(r"W[abc]", d.id): rowsA2.append((d.meta.site, True, v))
    elif (d.meta.support or "").lower() == "tablet": rowsA2.append((d.meta.site, False, v))
sites2 = sorted({r[0] for r in rowsA2 if r[1]} & {r[0] for r in rowsA2 if not r[1]})
out["linear_a_y3_signs"] = run(rowsA2, sites2, 25); out["linear_a_y3_signs"]["sites"] = sites2
json.dump(out, open(ROOT + "/data/y2_animals_under_seal.json", "w"), indent=1)
print(json.dumps(out["linear_a_y3_signs"], indent=1))
