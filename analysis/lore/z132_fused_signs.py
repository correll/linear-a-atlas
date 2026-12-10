"""Z132 (pre-registered in CLAUDE.md before running): goods signs fused into words on inscribed objects.
Do fused words sit in the offering slot (U-NA-KA-NA-SI, slot 3) or the origin slot (after A-TA-I-*301) more than elsewhere?"""
import os as _os, re, json, random, aegean
from scipy.stats import fisher_exact
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
ZID = re.compile(r"Z[a-g]")
FUSED = re.compile(r"(^|[-+])(OLE|VIN|OLIV|GRA|CYP|\*303|AROM)([-+]|$)|\+NI([-+]|$)|(^|[-+])NI\+")
SLOT3 = re.compile(r"U-NA-KA-NA|U-NA-RU-KA-NA")
ATAI = re.compile(r"A-TA-I-\*301")
rows = []
for d in aegean.load("lineara"):
    if not ZID.search(d.id): continue
    W = [t.text for t in d.tokens if t.kind.value == "word"]
    for k, w in enumerate(W):
        slot = "slot3" if SLOT3.search(w) else ("origin" if k > 0 and ATAI.search(W[k - 1]) else "other")
        rows.append(dict(doc=d.id, site=d.meta.site, word=w, slot=slot, fused=bool(FUSED.search(w))))
def table(R):
    a = sum(r["fused"] and r["slot"] != "other" for r in R); b = sum(r["fused"] and r["slot"] == "other" for r in R)
    c = sum((not r["fused"]) and r["slot"] != "other" for r in R); d = sum((not r["fused"]) and r["slot"] == "other" for r in R)
    return [[a, b], [c, d]]
def test(R, seed):
    T = table(R); odds, p_fisher = fisher_exact(T, alternative="greater")
    rng = random.Random(seed); lab = [r["fused"] for r in R]; obs = T[0][0]; ge = 0
    for _ in range(10000):
        rng.shuffle(lab)
        ge += sum(l and r["slot"] != "other" for l, r in zip(lab, R)) >= obs
    return dict(table=T, p_fisher=p_fisher, p_perm=(ge + 1) / 10001)
out = dict(n_tokens=len(rows), fused=[r for r in rows if r["fused"]],
           target_words=[r for r in rows if r["slot"] != "other"],
           a_all=test(rows, 132), b_without_SYZa2=test([r for r in rows if r["doc"] != "SYZa2"], 1320))
json.dump(out, open(ROOT + "/data/z132_fused_signs.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: out[k] for k in ("n_tokens", "a_all", "b_without_SYZa2")}, indent=1))
for r in out["fused"]: print("FUSED", r["doc"], r["site"], r["word"], r["slot"])
for r in out["target_words"]: print("TARGET", r["doc"], r["word"], r["slot"], r["fused"])
