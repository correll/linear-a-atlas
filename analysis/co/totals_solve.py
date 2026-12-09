"""Plan P4: the KU-RO totals as a constraint problem. For every KU-RO followed by a number, candidate rules say
which entries above it the total covers (scope) and which numbers count (filter). We ask how many totals one
consistent rule satisfies, how many any rule satisfies (oracle), and whether that beats chance: the totals are
permuted among the tablets 10,000 times (shuffling quantities inside a tablet would leave every sum unchanged).
Then each fraction sign met in a checked sum is given other values to see whether the totals prefer the values in
the transliteration. Prior work: the fraction values were worked out from the whole corpus by Corazza, Ferrara,
Montecchi, Tamburini and Valerio (2021, J. Archaeol. Sci. 125); Bennett (1950) and Younger's online commentary list
the tablets whose totals fail. This script only measures how much the totals alone constrain.
Writes data/totals_solve.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, random, itertools
import aegean
FR = {"¹⁄₂": .5, "1/2": .5, "¹⁄₄": .25, "≈ ¹⁄₄": .25, "¹⁄₃": 1 / 3, "¹⁄₈": .125, "³⁄₄": .75, "¹⁄₁₆": 1 / 16, "¹⁄₅": .2, "²⁄₃": 2 / 3, "¹⁄₆": 1 / 6, "≈ ¹⁄₆": 1 / 6, "³⁄₈": .375, "⅝": .625, "13/20": .65}
SCOPES = ["since last word without a quantity", "since previous KU-RO on this face", "since previous KU-RO, earlier faces included", "everything above", "since KI-RO if present"]
FILTERS = ["all numbers", "not second quantities (sign after a number)", "only numbers straight after a word", "same goods sign as the total"]
def val(x, fr): return float(x) if x.isdigit() else fr.get(x, 0.0)
def parse(docs, fr=FR):
    """entries: dict(v, face, prev kind/text, logo, sec, sect, kuro, kiro, fracs); totals: dict(v, logo, at, face)"""
    E = []; TT = []; sect = kuro = kuro_face = kiro = 0
    for f, d in enumerate(docs):
        T = [t for t in d.tokens if t.kind.value != "separator"]; i = 0; kuro_face += 1; kiro_here = None; skip = False
        while i < len(T):
            t = T[i]; k = t.kind.value
            if k == "word" and t.text == "KU-RO":
                j = i + 1; lg = None
                if j < len(T) and T[j].kind.value == "logogram": lg = T[j].text; j += 1
                v = 0; n = 0; fs = []
                while j < len(T) and T[j].kind.value == "numeral": v += val(T[j].text, fr); fs += [T[j].text] * (not T[j].text.isdigit()); n += 1; j += 1
                dmg = any(x.kind.value == "unknown" for x in T[:j]) or any(x.kind.value == "unknown" for dd in docs[:f] for x in dd.tokens)
                if n: TT.append(dict(v=v, logo=lg, at=len(E), face=f, kf=kuro_face, k=kuro, kiro=kiro_here, fr=fs, doc=d.id, dmg=dmg))
                kuro += 1; kuro_face += 1; sect += 1; kiro_here = None; i = j; skip = True; continue
            if k == "word" and "-" in t.text:
                nk = T[i + 1].kind.value if i + 1 < len(T) else "end"; skip = False
                if t.text == "KI-RO": kiro += 1; kiro_here = kiro
                elif not (nk == "numeral" or (nk == "logogram" and i + 2 < len(T) and T[i + 2].kind.value == "numeral")): sect += 1
            if k == "numeral":
                j = i; v = 0; fs = []
                while j < len(T) and T[j].kind.value == "numeral": v += val(T[j].text, fr); fs += [T[j].text] * (not T[j].text.isdigit()); j += 1
                p = T[i - 1] if i else None; pp = T[i - 2] if i > 1 else None
                lg = p.text if p is not None and p.kind.value == "logogram" else None
                sec = lg is not None and pp is not None and pp.kind.value == "numeral"
                if not skip and not (p is not None and p.text == "KI-RO"):
                    E.append(dict(v=v, face=f, word=p is not None and p.kind.value == "word", logo=lg, sec=sec, sect=sect, kf=kuro_face, k=kuro, kiro=kiro_here, fr=fs))
                i = j; continue
            i += 1
    return E, TT
def cover(E, t, s, fl):
    X = E[:t["at"]]
    if s == 0: X = [e for e in X if e["sect"] == (X[-1]["sect"] if X else -1)]
    elif s == 1: X = [e for e in X if e["kf"] == t["kf"]]
    elif s == 2: X = [e for e in X if e["k"] == t["k"]]
    elif s == 4: X = [e for e in X if (e["kiro"] == t["kiro"] if t["kiro"] else e["kf"] == t["kf"])]
    if fl == 1: X = [e for e in X if not e["sec"]]
    elif fl == 2: X = [e for e in X if e["word"]]
    elif fl == 3: X = [e for e in X if e["logo"] == t["logo"]] if t["logo"] else [e for e in X if not e["sec"]]
    return X
RULES = list(itertools.product(range(5), range(4)))
def table(A, fr=FR):
    """per total: value and the sum under each rule (None when fewer than 2 entries)"""
    rows = []
    for a, docs in A.items():
        E, TT = parse(docs, fr)
        for t in TT:
            S = []; F = set(t["fr"])
            for s, fl in RULES:
                X = cover(E, t, s, fl); S.append(sum(e["v"] for e in X) if len(X) >= 2 else None); F |= {g for e in X for g in e["fr"]}
            rows.append(dict(artifact=a, doc=t["doc"], damaged=t["dmg"], total=t["v"], logo=t["logo"], sums=S, fr=sorted(F)))
    return rows
ok = lambda s, v: s is not None and abs(s - v) < .02
near = lambda s, v: s is not None and abs(s - v) <= max(1, .01 * v)
def score(rows, tot=None, f=ok):
    tot = tot or [r["total"] for r in rows]
    per = [sum(f(r["sums"][i], v) for r, v in zip(rows, tot)) for i in range(len(RULES))]
    return max(per), per.index(max(per)), sum(any(f(s, v) for s in r["sums"]) for r, v in zip(rows, tot))
if __name__ == "__main__":
    A = collections.defaultdict(list)
    from corpus_corrections import load_lineara
    for d in load_lineara(): A[re.sub(r"[a-e]$", "", d.id.split("+")[0])].append(d)
    rows = [r for r in table(A) if any(s is not None for s in r["sums"])]
    best, bi, orc = score(rows); nbest, nbi, norc = score(rows, f=near); N = len(rows)
    rng = random.Random(1); tot = [r["total"] for r in rows]; nb = no = 0; mb = mo = 0; P = 10000
    for _ in range(P):
        rng.shuffle(tot); b, _i, o = score(rows, tot); nb += b >= best; no += o >= orc; mb += b; mo += o
    per = [dict(scope=SCOPES[s], filter=FILTERS[fl], exact=sum(ok(r["sums"][i], r["total"]) for r in rows), near=sum(near(r["sums"][i], r["total"]) for r in rows), checked=sum(r["sums"][i] is not None for r in rows)) for i, (s, fl) in enumerate(RULES)]
    # fraction values: one sign at a time, other values kept
    CAND = [1/2, 1/3, 1/4, 1/5, 1/6, 1/8, 1/10, 1/12, 1/16, 1/20, 1/24, 2/3, 3/4, 3/8]
    used = collections.Counter(g for r in rows for g in r["fr"]); frac = {}
    for g in used:
        res = []
        for c in CAND:
            fr = dict(FR); fr[g] = c; R = [r for r in table(A, fr) if any(s is not None for s in r["sums"])]
            res.append((round(c, 4), sum(ok(r["sums"][bi], r["total"]) for r in R), score(R)[2]))
        top = max(x[1] for x in res)
        frac[g] = dict(transliterated=round(FR[g], 4), totals_touching=used[g], by_value=[dict(value=c, best_rule=b, any_rule=o) for c, b, o in res],
                       best_values=[c for c, b, o in res if b == top], transliterated_is_best=any(abs(c - FR[g]) < 1e-3 for c, b, o in res if b == top), decides=len({b for c, b, o in res}) > 1)
    det = [dict(artifact=r["artifact"], doc=r["doc"], damaged=r["damaged"], total=r["total"], goods=r["logo"], best_rule_sum=None if r["sums"][bi] is None else round(r["sums"][bi], 3),
                best_rule=("agrees" if ok(r["sums"][bi], r["total"]) else "near" if near(r["sums"][bi], r["total"]) else "no"),
                any_rule=[f"{SCOPES[s]} / {FILTERS[fl]}" for i, (s, fl) in enumerate(RULES) if ok(r["sums"][i], r["total"])][:3],
                difference=None if r["sums"][bi] is None else round(r["sums"][bi] - r["total"], 3)) for r in rows]
    I = [r for r in rows if not r["damaged"]]; ib, ibi, io = score(I); inb, _x, ino = score(I, f=near)
    out = dict(summary=dict(totals_checked=N, undamaged=dict(totals=len(I), best_rule_exact=sum(ok(r["sums"][bi], r["total"]) for r in I), best_rule_near=sum(near(r["sums"][bi], r["total"]) for r in I), any_rule_exact=io, any_rule_near=ino), best_single_rule=dict(scope=SCOPES[RULES[bi][0]], filter=FILTERS[RULES[bi][1]], exact=best, near=nbest),
                            any_rule_exact=orc, any_rule_near=norc, permutations=P,
                            null_best_rule_mean=round(mb / P, 2), p_best_rule=(nb + 1) / (P + 1), null_any_rule_mean=round(mo / P, 2), p_any_rule=(no + 1) / (P + 1)),
               rules=per, fractions=frac, totals=det)
    json.dump(out, open(ROOT + "/data/totals_solve.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out["summary"], indent=1, ensure_ascii=False))
    for p in sorted(per, key=lambda x: -x["exact"])[:8]: print(p)
    for g, x in frac.items(): print(g, x["totals_touching"], x["transliterated"], x["best_values"], x["decides"])
    for x in det: print(x["doc"], "D" if x["damaged"] else " ", x["total"], x["best_rule_sum"], x["best_rule"], x["difference"], len(x["any_rule"]))
