"""Z214: do concepts the Mycenaeans demonstrably cared about (images, finds) have Linear B words more often than concepts
attested only in Minoan Crete? Key data/z214_key.json and its amendment. Inputs: data/lore/clues/frozen_words/*.jsonl,
data/z214_marks.json (blind marker). Site names normalised as on the website (clues_build.site_name) before counting
distinct site x medium pairs (written before the marks arrived)."""
import os, sys, json, glob, math, collections
import numpy as np
from scipy.stats import fisher_exact
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import importlib.util
spec = importlib.util.spec_from_file_location("cb", ROOT + "/analysis/co/clues_build.py"); src = open(ROOT + "/analysis/co/clues_build.py").read()
ns = {}; exec(src.split("KEEP = [")[0].replace('ROOT = os.environ.get("ATLAS_ROOT", os.getcwd())', ''), ns); site_name = ns["site_name"]
import re
def norm(x): return re.sub(r"\s+", " ", x.strip().lower())
M = json.load(open(ROOT + "/data/z214_marks.json"))
C = collections.defaultdict(lambda: {"myc": [], "min": []})
for f in glob.glob(ROOT + "/data/lore/clues/frozen_words/*.jsonl"):
    side = "myc" if "mycenaean" in f else "min"
    for l in open(f):
        if l.strip():
            c = json.loads(l); lab = M["names"].get(norm(c["concept"]))
            if lab is None: raise SystemExit("unmarked name: " + c["concept"])
            C[lab][side].append(c)
def has(lab):
    r = M["concepts"].get(lab, {})
    return r.get("has_word") == "yes" and bool(r.get("word")) and bool(r.get("citation")) and r.get("confidence") in ("secure", "probable")
myc = [l for l in C if C[l]["myc"]]; mino = [l for l in C if not C[l]["myc"]]
def tab(a, b):
    t = [[sum(map(has, a)), len(a) - sum(map(has, a))], [sum(map(has, b)), len(b) - sum(map(has, b))]]
    return t, fisher_exact(t, alternative="greater")[1]
t1, p1 = tab(myc, mino)
fnd = [l for l in myc if any(c["medium"] in ("find", "installation") for c in C[l]["myc"])]; img = [l for l in myc if l not in fnd]
t2, p2 = tab(fnd, img)
x = np.array([math.log(1 + len({(site_name(c.get("site") or "?"), c["medium"]) for c in C[l]["myc"]})) for l in myc]); y = np.array([has(l) for l in myc], float)
def logit(x, y):
    X = np.column_stack([np.ones_like(x), x]); w = np.zeros(2)
    for _ in range(50):
        pr = 1 / (1 + np.exp(-X @ w)); H = X.T @ (X * (pr * (1 - pr))[:, None]); w = w + np.linalg.solve(H, X.T @ (y - pr))
    pr = 1 / (1 + np.exp(-X @ w)); H = X.T @ (X * (pr * (1 - pr))[:, None]); return w[1], math.sqrt(np.linalg.inv(H)[1, 1])
b, se = logit(x, y); p3 = float(1 - __import__("scipy").stats.norm.cdf(b / se))
out = {"concepts": len(C), "mycenaean": len(myc), "minoan_only": len(mino),
 "H1": {"mycenaean_with_word": t1[0][0], "mycenaean_n": len(myc), "minoan_only_with_word": t1[1][0], "minoan_only_n": len(mino), "p": p1},
 "H2": {"find_with_word": t2[0][0], "find_n": len(fnd), "image_only_with_word": t2[1][0], "image_only_n": len(img), "p": p2},
 "H3": {"coef": float(b), "se": float(se), "p_one_sided": p3},
 "gate": "PASSES" if p1 < 0.05 else "FAILS"}
minoan_ranked = sorted(mino, key=lambda l: -len({(site_name(c.get("site") or "?"), c["medium"]) for c in C[l]["min"]}))
out["minoan_only_concepts"] = [{"concept": l, "clues": len(C[l]["min"]), "linear_b_word": M["concepts"].get(l, {}).get("word") if has(l) else None} for l in minoan_ranked]
out["shared_concepts"] = [{"concept": l, "minoan_clues": len(C[l]["min"]), "mycenaean_clues": len(C[l]["myc"]), "linear_b_word": M["concepts"].get(l, {}).get("word") if has(l) else None} for l in myc if C[l]["min"]]
json.dump(out, open(ROOT + "/data/z214_result.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if not k.endswith("concepts")}, indent=1))
