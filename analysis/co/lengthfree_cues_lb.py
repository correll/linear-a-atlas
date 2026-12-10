"""Plan P23 R1-R3 (drafted 10 Dec 06:05Z, after the G14 length retraction): which word-type cues carry class
information on Linear B BEYOND word length? For each clean word type at Knossos and Pylos with a wide-key class
(person / place / other), three type features are the majority value over its occurrences:
  R1 quant: the number right after it (directly, or after one logogram): 1 / 2-9 / 10+ / none;
  R2 next:  the next token is a logogram / a number / a word / the end;
  R3 head:  it is ever the first word of its document (yes / no).
Statistic: conditional mutual information I(class; feature | length stratum 2 / 3 / 4+ signs), against class labels
shuffled WITHIN length strata (10,000 permutations per site and feature); and leave-one-out accuracy of a naive Bayes
on length alone vs length + feature. A cue passes at a site if p < 0.01 there; it is carried to Linear A (R5) only if it
passes at BOTH sites with the same direction; added after the first run: R3b transfer, a naive Bayes fitted
on one site and scored on the other (length alone vs length + cue). R13 qspread (numbers vary across uses) and R14
partners (co-entries that recur on 2+ documents) added 06:11Z with the same two gates; R26 sibling (another word\nidentical except the last sign) added 06:29Z. Writes data/lengthfree_cues_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, math, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import numpy as np, aegean
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = GOLD if _os.environ.get("HANDONLY") else {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}   # P27 W3: HANDONLY=1 uses the hand key alone
NPERM = int(_os.environ.get("NPERM", 10000))
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def cls(w): g = GOLD.get(w); return None if g is None else g if g in ("person", "place") else "other"
def qbin(s):
    try: v = int(s)
    except ValueError: return "none"
    return "1" if v == 1 else "2-9" if v < 10 else "10+"
F = {s: collections.defaultdict(lambda: collections.defaultdict(collections.Counter)) for s in ("KN", "PY")}
ENT = {s: collections.defaultdict(list) for s in F}; VAL = {s: collections.defaultdict(set) for s in F}   # R13/R14
for d in aegean.load("damos"):
    s = d.id[:2]
    if s not in F: continue
    T = [x for x in d.tokens if x.kind.value != "separator"]; first = True
    for i, x in enumerate(T):
        if x.kind.value != "word": continue
        if clean(x.text):
            a = T[i + 1] if i + 1 < len(T) else None; b = T[i + 2] if i + 2 < len(T) else None
            q = qbin(a.text) if a is not None and a.kind.value == "numeral" else qbin(b.text) if a is not None and a.kind.value == "logogram" and b is not None and b.kind.value == "numeral" else "none"
            nx = "end" if a is None else {"numeral": "num", "logogram": "logo", "word": "word"}.get(a.kind.value, "other")
            if q != "none": ENT[s][d.id].append(x.text); VAL[s][x.text].add((a.text if a.kind.value == "numeral" else b.text))
            f = F[s][x.text]; f["quant"][q] += 1; f["next"][nx] += 1; f["head"]["first"] += first
        first = False
def cmi(y, x, z):
    n = len(y); tot = 0.0
    for zz in set(z):
        idx = [i for i in range(n) if z[i] == zz]; m = len(idx)
        cxy = collections.Counter((x[i], y[i]) for i in idx); cx = collections.Counter(x[i] for i in idx); cy = collections.Counter(y[i] for i in idx)
        tot += sum(c / n * math.log(c * m / (cx[a] * cy[b])) for (a, b), c in cxy.items())
    return tot
def loo(y, cols):
    ok = 0; n = len(y); K = sorted(set(y))
    joint = [collections.Counter() for _ in cols]; py = collections.Counter(y)
    for j, col in enumerate(cols):
        for i in range(n): joint[j][(col[i], y[i])] += 1
    vals = [len(set(col)) for col in cols]
    for i in range(n):
        best = None
        for k in K:
            ck = py[k] - (y[i] == k); sc = math.log(ck + 1)
            for j, col in enumerate(cols): sc += math.log((joint[j][(col[i], k)] - (y[i] == k) + 1) / (ck + vals[j]))
            if best is None or sc > best[0]: best = (sc, k)
        ok += best[1] == y[i]
    return ok / n
out = dict(nperm=NPERM, sites={})
for s in ("KN", "PY"):
    W = [w for w in F[s] if cls(w)]
    y = [cls(w) for w in W]; L = [str(min(len(w.split("-")), 4)) for w in W]
    feat = {k: [F[s][w][k].most_common(1)[0][0] for w in W] for k in ("quant", "next")}; feat["head"] = ["yes" if F[s][w]["head"]["first"] else "no" for w in W]
    # R13 quantity spread: 0/1 numbered uses -> 'na', one value -> 'fixed', 2+ values -> 'varies'
    feat["qspread"] = ["na" if len(VAL[s][w]) == 0 else "fixed" if len(VAL[s][w]) == 1 else "varies" for w in W]
    # R14 stable partners: share of a word's co-entries that recur with it on 2+ documents
    pc = collections.defaultdict(collections.Counter)
    for E in ENT[s].values():
        for a in set(E):
            for b in set(E) - {a}: pc[a][b] += 1
    def part(w):
        c = pc.get(w)
        if not c: return "na"
        r = sum(1 for v in c.values() if v >= 2) / len(c)
        return "none" if r == 0 else "some" if r < 0.5 else "most"
    feat["partners"] = [part(w) for w in W]
    # R26 final-sign sibling: another attested word at this site identical except the last sign
    stems = collections.Counter(tuple(v.split("-")[:-1]) for v in F[s])
    feat["sibling"] = ["yes" if stems[tuple(w.split("-")[:-1])] > 1 else "no" for w in W]
    r = dict(word_types=len(W), classes=dict(collections.Counter(y)), loo_length_only=round(loo(y, [L]), 3), commonest=round(collections.Counter(y).most_common(1)[0][1] / len(y), 3), cues={})
    rng = random.Random(23)
    strata = collections.defaultdict(list)
    for i, l in enumerate(L): strata[l].append(i)
    for k, x in feat.items():
        obs = cmi(y, x, L); ge = 0
        for _ in range(NPERM):
            yp = list(y)
            for idx in strata.values():
                v = [y[i] for i in idx]; rng.shuffle(v)
                for i, vv in zip(idx, v): yp[i] = vv
            ge += cmi(yp, x, L) >= obs
        tab = {v: dict(collections.Counter(y[i] for i in range(len(y)) if x[i] == v)) for v in sorted(set(x))}
        r["cues"][k] = dict(cmi_nats=round(obs, 4), p=round((ge + 1) / (NPERM + 1), 4), loo_length_plus=round(loo(y, [L, x]), 3), table=tab)
        print(s, k, r["cues"][k]["cmi_nats"], r["cues"][k]["p"], r["loo_length_only"], "->", r["cues"][k]["loo_length_plus"], flush=True)
    out["sites"][s] = r; out.setdefault("_data", {})[s] = (y, L, feat)
def xfer(tr, te, cols):   # naive Bayes fitted on one site, scored on the other
    (y, L, f), (y2, L2, f2) = tr, te; K = sorted(set(y)); py = collections.Counter(y)
    A = ([L] if "nolength" not in cols else []) + [f[c] for c in cols if c != "nolength"]; B = ([L2] if "nolength" not in cols else []) + [f2[c] for c in cols if c != "nolength"]
    J = [collections.Counter(zip(a, y)) for a in A]; V = [len(set(a) | set(b)) for a, b in zip(A, B)]
    ok = 0
    for i in range(len(y2)):
        sc = {k: math.log(py[k] + 1) + sum(math.log((J[j][(B[j][i], k)] + 1) / (py[k] + V[j])) for j in range(len(A))) for k in K}
        ok += max(sc, key=sc.get) == y2[i]
    return round(ok / len(y2), 3)
DT = out.pop("_data"); out["transfer"] = {}
for a, b in (("KN", "PY"), ("PY", "KN")):
    r = {"length_only": xfer(DT[a], DT[b], []), "commonest_on_target": out["sites"][b]["commonest"]}
    for c in ("quant", "next", "head", "qspread", "partners", "sibling"): r["length+" + c] = xfer(DT[a], DT[b], [c])
    r["length+qspread+sibling"] = xfer(DT[a], DT[b], ["qspread", "sibling"])   # R27
    r["qspread+sibling_no_length"] = xfer(DT[a], DT[b], ["nolength", "qspread", "sibling"])   # R29 (post hoc)
    out["transfer"][a + "->" + b] = r; print(a, "->", b, r)
json.dump(out, open(_os.environ.get("OUTF", ROOT + "/data/lengthfree_cues_lb.json"), "w"), indent=1)
