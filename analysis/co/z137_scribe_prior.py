"""Z137 (pre-registered in CLAUDE.md before running): does the scribe's goods profile predict a document's goods family beyond its words?"""
import os as _os, re, json, math, collections, aegean
from scipy.stats import binomtest
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
FAM = [("grain", r"^(GRA|HORD|FAR)"), ("wine", r"^VIN"), ("oil", r"^(OLE|OLIV)"), ("figs", r"^NI$"), ("aromatics", r"^(AROM|CYP|CROC)"),
       ("cloth", r"^(TELA|LANA|TUN)"), ("livestock", r"^(OVIS|CAP|BOS|SUS|EQU)|^\*?(21|22|23|85)([FM]|$|\b)"), ("people", r"^(VIR|MUL)"), ("metal", r"^(AES|AUR)")]
FN = [f for f, _ in FAM]
def fam(t):
    b = re.split(r"[+:;\[\]]", t)[0].strip()
    for f, rx in FAM:
        if re.search(rx, b): return f
    return None
def rows(corpus, keep):
    R = []
    for d in aegean.load(corpus):
        if not keep(d) or not (d.meta.scribe or "").strip(): continue
        F = [fam(t.text) for t in d.tokens if t.kind.value == "logogram"]; F = [f for f in F if f]
        if not F: continue
        f, n = collections.Counter(F).most_common(1)[0]
        if n / len(F) < .5: continue
        W = {t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text}
        R.append((d.id, d.meta.scribe.strip(), f, W))
    return R
def run(R):
    wc = collections.defaultdict(collections.Counter); sc = collections.defaultdict(collections.Counter); tot = collections.Counter()
    for _, s, f, W in R:
        sc[s][f] += 1; tot[f] += 1
        for w in W: wc[w][f] += 1
    maj = tot.most_common(1)[0][0]; res = collections.Counter(); b = c = 0; noev = collections.Counter()
    for _, s, f, W in R:
        def lp(cnt, g, own): n = sum(cnt.values()) - own; return math.log((cnt[g] - (own if g == f else 0) + 1) / (n + len(FN)))
        prior = {g: math.log((tot[g] - (g == f) + 1) / (sum(tot.values()) - 1 + len(FN))) for g in FN}
        ev = [w for w in W if sum(wc[w].values()) > 1]
        Wsc = {g: prior[g] + sum(lp(wc[w], g, 1) - math.log((tot[g] + 1)) * 0 for w in ev) for g in FN}
        Ssc = {g: lp(sc[s], g, 1) for g in FN}
        SW = {g: Wsc[g] + Ssc[g] - prior[g] for g in FN}
        pw, ps, psw = max(Wsc, key=Wsc.get), max(Ssc, key=Ssc.get), max(SW, key=SW.get)
        res["W"] += pw == f; res["S"] += ps == f; res["SW"] += psw == f; res["maj"] += maj == f
        if (psw == f) and (pw != f): b += 1
        if (psw != f) and (pw == f): c += 1
        key = "no_word_evidence" if not ev else "word_evidence"
        noev[key + "_n"] += 1; noev[key + "_W"] += pw == f; noev[key + "_SW"] += psw == f
    n = len(R)
    return dict(documents=n, scribes=len(sc), acc={k: round(v / n, 3) for k, v in res.items()}, SW_only_right=b, W_only_right=c,
                p_mcnemar=binomtest(b, b + c, .5, alternative="greater").pvalue if b + c else 1.0, split=dict(noev), majority=maj)
out = dict(linear_b=run(rows("damos", lambda d: d.id[:2] in ("KN", "PY") and (d.meta.support or "") == "tablet")))
print(json.dumps(out, indent=1))
if out["linear_b"]["p_mcnemar"] < .05:
    out["linear_a"] = run(rows("lineara", lambda d: (d.meta.support or "").lower() == "tablet")); print(json.dumps(out["linear_a"], indent=1))
json.dump(out, open(ROOT + "/data/z137_scribe_prior.json", "w"), indent=1)
