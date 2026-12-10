"""P29 Y1 (pre-registered 10 Dec 2026, 12:25Z): counted vs measured goods.
Animals, people and vessels are COUNTED (whole numbers only); grain, oil, wine, figs, spices, wool and metal are
MEASURED (they take sub-units). Linear B gate first: for each logogram family, the share of its entries that carry a
sub-unit (a metrogram T V Z S M N P Q after it, before the next word or commodity sign). Rule: share >= 0.10 ->
'measured'. Gate passes if the rule classes the known Linear B families (10+ entries) right at both Knossos and Pylos
with accuracy above the 95th percentile of a null that shuffles the sub-unit flags over entries (10,000 draws).
Then Linear A, where a sub-unit is a fraction numeral after the sign: the known livestock signs (*21, *22, *23, CAP)
should come out 'counted' and GRA / VIN / OLE / OLIV / NI / CYP 'measured'; then the rule is applied to the
undeciphered Linear A signs (*301, *304, *401, KA, KU, SI, RO, TE, ZE, ...). Sign identifications (*21 sheep, *22
goat, *23 cattle) follow GORILA (Godart & Olivier) and Younger's Linear A pages. Writes data/y1_counted_measured.json.
AMENDMENT 12:31Z, before the corrected run: only entries followed by a number count (in both scripts); the first run
counted bare single signs on nodules (KU, KA, SI, *301 are mostly marks on sealings with no number), which makes
'counted' trivially true."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys as _sys; _sys.path.insert(0, ROOT + "/analysis"); from support import support as _support   # Zakros tablets fix (pyaegean calls them stone vessels)
import json, re, collections, random
import numpy as np, aegean
UNITS = {"T", "V", "Z", "S", "M", "N", "P", "Q"}
def fam_b(x):
    m = re.match(r"\*?[A-Z]+|\*\d+", x); return m.group(0) if m else None
def fam_a(x):
    m = re.match(r"\*\d+|[A-Z]+", x.lstrip("*") if not x.startswith("*") else x); return m.group(0) if m else None
TRUTH_B = dict(OVIS="counted", CAP="counted", SUS="counted", BOS="counted", EQU="counted", VIR="counted", MUL="counted",
               TELA="counted", GRA="measured", HORD="measured", OLE="measured", VIN="measured", FAR="measured",
               OLIV="measured", FIC="measured", AROM="measured", CYP="measured", LANA="measured", AES="measured", AUR="measured",
               NI="measured", MEL="measured", SA="measured", KO="measured", PO="measured", ME="measured", CROC="measured")
def entries_b(site):
    E = []
    for d in aegean.load("damos"):
        if d.meta.site != site: continue
        T = list(d.tokens)
        for i, t in enumerate(T):
            if t.kind.value != "logogram" or t.text in UNITS: continue
            f = fam_b(t.text); sub = False; num = False
            for u in T[i + 1:]:
                if u.kind.value == "word" or (u.kind.value == "logogram" and u.text not in UNITS): break
                if u.kind.value == "logogram" and u.text in UNITS: sub = True
                if u.kind.value == "numeral": num = True
            if num: E.append((f, sub))
    return E
def entries_a():
    E = []
    for d in aegean.load("lineara"):
        T = list(d.tokens)
        for i, t in enumerate(T):
            if t.kind.value != "logogram": continue
            f = fam_a(t.text); sub = False; num = False
            for u in T[i + 1:]:
                if u.kind.value in ("word", "logogram"): break
                if u.kind.value == "numeral": num = True
                if u.kind.value == "numeral" and ("⁄" in u.text or "≈" in u.text): sub = True
            if num: E.append((f, sub, d.meta.site, _support(d)))
    return E
def classify(E, minn=10):
    c = collections.defaultdict(lambda: [0, 0])
    for e in E: c[e[0]][0] += 1; c[e[0]][1] += e[1]
    return {f: dict(n=n, with_subunit=k, share=round(k / n, 3), call="measured" if k / n >= .10 else "counted") for f, (n, k) in c.items() if n >= minn}
rng = random.Random(1); out = {"Linear B gate": {}}
for site in ("Knossos", "Pylos"):
    E = [e for e in entries_b(site) if e[0] in TRUTH_B]; C = classify(E); fams = [f for f in C]
    acc = np.mean([C[f]["call"] == TRUTH_B[f] for f in fams]); flags = [e[1] for e in E]; null = []
    for _ in range(10000):
        rng.shuffle(flags); Cn = classify([(e[0], s) for e, s in zip(E, flags)]); null.append(np.mean([Cn[f]["call"] == TRUTH_B[f] for f in fams]))
    out["Linear B gate"][site] = dict(families=len(fams), accuracy=round(float(acc), 3), null_95=round(float(np.percentile(null, 95)), 3),
        p=round((1 + sum(x >= acc for x in null)) / 10001, 4), errors={f: C[f] for f in fams if C[f]["call"] != TRUTH_B[f]},
        table={f: C[f] for f in sorted(fams, key=lambda f: -C[f]["n"])})
EA = entries_a(); CA = classify(EA, minn=5)
LIV = {"*21", "*22", "*23", "*85", "CAP"}; MEAS = {"GRA", "VIN", "OLE", "OLIV", "NI", "CYP"}
out["Linear A known signs"] = {f: CA[f] for f in sorted(CA) if f in LIV | MEAS}
out["Linear A known check"] = dict(livestock_counted=all(CA[f]["call"] == "counted" for f in CA if f in LIV),
                                   commodities_measured=all(CA[f]["call"] == "measured" for f in CA if f in MEAS))
out["Linear A other signs (5+ entries)"] = {f: CA[f] for f in sorted(CA, key=lambda f: -CA[f]["n"]) if f not in LIV | MEAS}
json.dump(out, open(ROOT + "/data/y1_counted_measured.json", "w"), indent=1, ensure_ascii=False)
for s, r in out["Linear B gate"].items(): print(s, {k: r[k] for k in ("families", "accuracy", "null_95", "p")}, "errors", r["errors"])
print("A known", out["Linear A known check"]); print({f: (v["n"], v["share"]) for f, v in out["Linear A known signs"].items()})
print({f: (v["n"], v["share"], v["call"]) for f, v in list(out["Linear A other signs (5+ entries)"].items())[:25]})
