"""Z140 (pre-registered in CLAUDE.md before running): does the 'cow' sign KI lean to livestock tablets inside words (owner's pictographic reading)?"""
import os as _os, re, json, collections, aegean
from scipy.stats import fisher_exact
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
LIV = re.compile(r"^\*?(21|22|23|85)[FM]?\b|^\*(21|22|23|85)|^CAP"); COM = re.compile(r"^(GRA|VIN|OLE|OLIV|NI|CYP|AROM)")
MET = re.compile(r"^(AES|AUR|\*?AUR)")
grp = {"liv": collections.Counter(), "com": collections.Counter()}; ntok = collections.Counter(); metal_docs = 0
for d in aegean.load("lineara"):
    if (d.meta.support or "").lower() != "tablet": continue
    lg = [t.text for t in d.tokens if t.kind.value == "logogram"]
    metal_docs += any(MET.match(x) for x in lg)
    g = "liv" if any(LIV.match(x) for x in lg) else "com" if any(COM.match(x) for x in lg) else None
    if not g: continue
    for t in d.tokens:
        if t.kind.value == "word" and "-" in t.text:
            ntok[g] += 1
            for s in set(t.text.split("-")): grp[g][s] += 1
signs = [s for s in set(grp["liv"]) | set(grp["com"]) if grp["liv"][s] + grp["com"][s] >= 20 and not s.startswith("*")]
diff = {s: grp["liv"][s] / ntok["liv"] - grp["com"][s] / ntok["com"] for s in signs}
rank = sorted(signs, key=lambda s: -diff[s])
T = [[grp["liv"]["KI"], ntok["liv"] - grp["liv"]["KI"]], [grp["com"]["KI"], ntok["com"] - grp["com"]["KI"]]]
_, pf = fisher_exact(T, alternative="greater")
out = dict(tokens=dict(ntok), signs_tested=len(signs), KI=dict(livestock=grp["liv"]["KI"], goods=grp["com"]["KI"], diff=round(diff.get("KI", 0), 4),
           rank=rank.index("KI") + 1 if "KI" in rank else None), p_rank=(rank.index("KI") + 1) / (len(signs) + 1) if "KI" in rank else None,
           p_fisher_KI=pf, top5=[(s, round(diff[s], 4)) for s in rank[:5]], metal_tablets=metal_docs,
           axe_test="untestable (fewer than 5 metal tablets)" if metal_docs < 5 else "see A",
           A=dict(diff=round(diff.get("A", 0), 4), rank=rank.index("A") + 1 if "A" in rank else None))
json.dump(out, open(ROOT + "/data/z140_pictographic_residue.json", "w"), indent=1); print(json.dumps(out, indent=1))
