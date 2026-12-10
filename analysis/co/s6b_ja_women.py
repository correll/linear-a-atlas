"""Plan S6b (pre-registered 10:37Z): entries ending in -ja before MUL (women) vs before VIR (men), Linear B Knossos and Pylos
(clean word immediately followed by the logogram, any variant). Fisher one-sided per site (more -ja before MUL).
Linear A: words standing directly before logograms whose name starts with VIR or MUL (or the woman sign, if the corpus
names it so); counts of -JA endings, reported only. Writes data/s6b_ja_women.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from corpus_corrections import load_lineara
from scipy.stats import fisher_exact
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def before(docs, pat):
    c = collections.Counter(); ex = collections.defaultdict(list)
    for d in docs:
        T = [x for x in d.tokens if x.kind.value != "separator"]
        for i, x in enumerate(T[:-1]):
            if x.kind.value == "word" and clean(x.text) and T[i + 1].kind.value == "logogram":
                m = re.match(pat, T[i + 1].text)
                if m:
                    k = m.group(1); ja = x.text.lower().endswith("-ja"); c[(k, ja)] += 1
                    if ja and len(ex[k]) < 8: ex[k].append(x.text)
    return c, ex
out = {}
LB = list(aegean.load("damos"))
for s in ("KN", "PY"):
    c, ex = before([d for d in LB if d.id[:2] == s], r"(MUL|VIR)")
    p = fisher_exact([[c[("MUL", True)], c[("MUL", False)]], [c[("VIR", True)], c[("VIR", False)]]], alternative="greater").pvalue
    out[s] = dict(MUL_ja=c[("MUL", True)], MUL_other=c[("MUL", False)], VIR_ja=c[("VIR", True)], VIR_other=c[("VIR", False)], p=round(float(p), 4), examples=dict(ex))
    print(s, {k: v for k, v in out[s].items() if k != "examples"})
LA = list(load_lineara()); lg = collections.Counter(t.text for d in LA for t in d.tokens if t.kind.value == "logogram" and re.match(r"(VIR|MUL|FEM|WOM)", t.text))
c, ex = before(LA, r"(MUL|VIR|FEM|WOM)")
out["linear_a"] = dict(people_logograms=dict(lg), counts={f"{k}|{'ja' if j else 'other'}": v for (k, j), v in c.items()}, examples=dict(ex))
print("LA", out["linear_a"]["people_logograms"], out["linear_a"]["counts"])
json.dump(out, open(ROOT + "/data/s6b_ja_women.json", "w"), indent=1, ensure_ascii=False)
