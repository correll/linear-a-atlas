"""Constraint optimisation, plan P0/P1: a joint solve for kinds. Words are not judged one by one: every entry word
(followed by a quantity) has a belief over {person, place, other}, built from
  - its own evidence: the likelihood of its quantity class given the kind (measured on Linear B), anchors fixed;
  - its lists: on each document, the average belief of the other entries, mixed with a flat distribution by a
    coupling a (0 = no propagation), one message per document so long lists do not shout;
and beliefs are updated in rounds until they settle (mean-field message passing on the list graph).
Gate on Linear B (Knossos + Pylos; hand key + format key; 42 random anchors, 30 draws): accuracy and calibration of
the final beliefs for the non-anchor words, per coupling. The coupling with the best log score that keeps the 80%+
bin honest is used for Linear A, with Linear A's outside labels as anchors; a leave-one-out check on those labels.
Writes data/solve_kinds.json."""
# P27 W7: HANDONLY=1 drops lb_gold_series (format-defined persons) and writes *_handkey.json
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random, sys, statistics, math
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
KS = ["person", "place", "other"]; QC = ["one", "2-9", "10-99", "100+"]
def k3(k): return k if k in ("person", "place") else "other"
def load(corpus, keep):
    docs = []; Q = collections.defaultdict(list)
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]; E = []
        for i, t in enumerate(T):
            if t.kind.value != "word" or "-" not in t.text or any(c in t.text for c in "[]?"): continue
            j = i + 1
            if j < len(T) and T[j].kind.value == "logogram": j += 1
            if j < len(T) and T[j].kind.value == "numeral" and T[j].text.isdigit(): E.append(t.text); Q[t.text].append(int(T[j].text))
        if E: docs.append(sorted(set(E)))
    def cls(v):
        m = statistics.median(v); return 0 if m <= 1 else 1 if m < 10 else 2 if m < 100 else 3
    return docs, {w: cls(v) for w, v in Q.items()}
def solve(docs, qc, L, prior, anchors, a, rounds=8):
    W = sorted(qc); ix = {w: i for i, w in enumerate(W)}
    U = np.array([prior * L[:, qc[w]] for w in W]); U /= U.sum(1, keepdims=True)
    fixed = np.zeros(len(W), bool)
    for w, k in anchors.items():
        if w in ix: U[ix[w]] = np.eye(3)[KS.index(k)] * .98 + .01; fixed[ix[w]] = True
    B = U.copy(); D = [[ix[w] for w in d] for d in docs if len(d) >= 2]
    for _ in range(rounds if a > 0 else 0):
        M = np.zeros_like(B)   # summed log messages
        for d in D:
            S = B[d].sum(0)
            for i in d:
                m = (S - B[i]) / (len(d) - 1); M[i] += np.log(a * m + (1 - a) / 3)
        N = U * np.exp(M); N /= N.sum(1, keepdims=True); N[fixed] = U[fixed]; B = N
    return W, B, fixed
def likelihoods(qc, K):
    C = np.ones((3, 4)) * .5
    for w, c in qc.items():
        if w in K: C[KS.index(k3(K[w])), c] += 1
    prior = C.sum(1) / C.sum(); return C / C.sum(1, keepdims=True), prior
if __name__ == "__main__":
    out = {}; K = dict({} if _os.environ.get('HANDONLY') else SERIES_GOLD); K.update(GOLD)
    docsB, qcB = load("damos", lambda i: i[:2] in ("KN", "PY")); L, prior = likelihoods(qcB, K)
    gold = sorted(w for w in qcB if w in K)
    out["Linear B"] = dict(entry_words_with_key=len(gold), prior=dict(zip(KS, map(float, prior.round(3)))), likelihood_quantity_given_kind={k: dict(zip(QC, map(float, L[i].round(3)))) for i, k in enumerate(KS)})
    res = {}
    for a, rounds in ((0, 0), (.1, 1), (.2, 1), (.3, 1), (.5, 1), (.1, 8), (.2, 8), (.3, 8), (.5, 8), (.9, 8)):
        rows = []
        for s in range(30):
            anc = {w: k3(K[w]) for w in random.Random(s).sample(gold, 42)}
            W, B, fx = solve(docsB, qcB, L, prior, anc, a, rounds)
            for i, w in enumerate(W):
                if w in K and not fx[i]: rows.append((B[i].max(), KS[B[i].argmax()] == k3(K[w]), B[i][KS.index(k3(K[w]))]))
        R = np.array(rows, float); hi = R[:, 0] >= .8; mid = (R[:, 0] >= .6) & (R[:, 0] < .8)
        res[f"{a}/{rounds}"] = dict(accuracy=round(float(R[:, 1].mean()), 3), log_score=round(float(np.log2(np.clip(R[:, 2], 1e-3, 1)).mean()), 3),
                           share_80plus=round(float(hi.mean()), 3), accuracy_80plus=round(float(R[hi, 1].mean()), 3) if hi.any() else None,
                           accuracy_60_80=round(float(R[mid, 1].mean()), 3) if mid.any() else None)
        print("LB coupling", a, "rounds", rounds, res[f"{a}/{rounds}"])
    out["Linear B"]["by_coupling"] = res
    ok = [a for a, r in res.items() if r["accuracy_80plus"] is not None and r["accuracy_80plus"] >= .78 and r["share_80plus"] >= .02]
    out["gate"] = "passed" if ok else "failed: no coupling keeps beliefs of 80%+ right at least 78% of the time on Linear B; joint propagation is not admitted, the per-word evidence store stands"
    print(out["gate"])
    if not ok:
        json.dump(out, open(ROOT + "/data/solve_kinds" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1, ensure_ascii=False); sys.exit()
    best = max(ok, key=lambda a: res[a]["log_score"]); out["coupling_used"] = best; print("coupling used", best)
    best, brounds = float(best.split("/")[0]), int(best.split("/")[1])
    docsA, qcA = load("lineara", lambda i: True); sys.path.insert(0, ROOT + "/analysis/co"); from anchors import anchors
    lab = {w: k3(k) for w, (k, s) in anchors().items()}
    def loo(own):
        lo = []
        for w in [w for w in lab if w in qcA]:
            anc = {x: k for x, k in lab.items() if x != w}
            Lx, px = likelihoods(qcA, anc) if own else (L, prior)
            W, B, fx = solve(docsA, qcA, Lx, px, anc, best, brounds); i = W.index(w)
            lo.append((w, lab[w], KS[B[i].argmax()], round(float(B[i].max()), 2)))
        return dict(words=len(lo), accuracy=round(sum(a == b for _, a, b, _ in lo) / len(lo), 3), majority=round(max(collections.Counter(a for _, a, _, _ in lo).values()) / len(lo), 3),
                    accuracy_80plus=[sum(a == b for _, a, b, p in lo if p >= .8), sum(p >= .8 for *_, p in lo)], rows=lo)
    out["Linear A leave-one-out, Linear B likelihoods"] = loo(False); out["Linear A leave-one-out, Linear A's own likelihoods"] = loo(True)
    for k in ("Linear A leave-one-out, Linear B likelihoods", "Linear A leave-one-out, Linear A's own likelihoods"): print(k, {a: b for a, b in out[k].items() if a != "rows"})
    out["transfer"] = "Linear B's quantity likelihoods and kind mix do not carry over to Linear A's labelled words"
    W, B, fx = solve(docsA, qcA, L, prior, lab, best, brounds)
    lex = {w: dict(kind=KS[B[i].argmax()], belief=round(float(B[i].max()), 3), anchor=bool(fx[i])) for i, w in enumerate(W)}
    out["Linear A"] = dict(entry_words=len(W), at_80=sum(x["belief"] >= .8 and not x["anchor"] for x in lex.values()), at_90=sum(x["belief"] >= .9 and not x["anchor"] for x in lex.values()),
                           kinds_at_80=dict(collections.Counter(x["kind"] for x in lex.values() if x["belief"] >= .8 and not x["anchor"])), lexicon=lex)
    print({k: v for k, v in out["Linear A"].items() if k != "lexicon"})
    json.dump(out, open(ROOT + "/data/solve_kinds" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1, ensure_ascii=False)
