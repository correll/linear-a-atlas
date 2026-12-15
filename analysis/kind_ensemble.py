"""Meaning search, step 4: a kind for every frequent Linear A word, with its uncertainty. The word-kind model
(roles3 features, outside labels) is re-fit many times (2,000; 100,000 with NOLEN=1) on bootstrap resamples of the labelled words and random
subsets of the features; each unlabelled word (3+ uses) gets the share of fits that give each kind. Control: the
same on a scrambled corpus (word tokens shuffled among word slots across all documents), where stable kinds should
not appear. Writes data/kind_ensemble.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections
import numpy as np
src = open(ROOT + "/analysis/roles3.py").read(); pre = src[:src.index("acc = loo(Y)")]
def run(scramble=False, seed=1, B=2000):
    g = {"__name__": "x"}
    code = pre
    def SCR(docs):
        if not scramble: return docs
        r = random.Random(seed); ws = [t.text for d in docs for t in d.tokens if t.kind.value == "word"]; r.shuffle(ws); it = iter(ws)
        for d in docs:
            for t in d.tokens:
                if t.kind.value == "word": object.__setattr__(t, "text", next(it))
        return docs
    g["SCR"] = SCR
    code = code.replace('docs = list(aegean.load("lineara"));', 'docs = SCR(list(aegean.load("lineara")));')
    exec(code, g)
    st, feat, lab = g["st"], g["feat"], g["lab"]
    Xw = [(w, k) for w, k in lab.items() if st[w]["n"] >= 1]
    Wl = [w for w, _ in Xw]; Yl = [k for _, k in Xw]
    Fl = np.array([feat(w) for w in Wl])
    U = [w for w, s in st.items() if w not in lab and s["n"] >= 3 and "-" in w]
    Fu = np.array([feat(w) for w in U]); mu, sd = Fl.mean(0), Fl.std(0) + 1e-9
    Zl, Zu = (Fl - mu) / sd, (Fu - mu) / sd
    rng = np.random.default_rng(seed); votes = np.zeros((len(U), 4)); K = ["person", "place", "transaction", "religious"]
    for _ in range(B):
        idx = rng.integers(0, len(Wl), len(Wl)); cols = rng.random(Zl.shape[1]) < 0.7
        if cols.sum() < 3: cols[:3] = True
        C = {}
        for j, k in enumerate(K):
            r = [i for i in idx if Yl[i] == k]
            if r: C[j] = Zl[r][:, cols].mean(0)
        D = np.stack([np.linalg.norm(Zu[:, cols] - C[j], axis=1) if j in C else np.full(len(U), np.inf) for j in range(4)], 1)
        votes[np.arange(len(U)), D.argmin(1)] += 1
    share = votes / B
    return U, K, share
_NL = bool(_os.environ.get("NOLEN"))   # the ledger's ensemble (no word length): 100,000 fits (Z324). One word, *21F-*118, has a share of 0.70, on a boundary of the rate table, and its rate still depends on the seed
U, K, S = run(False, seed=int(_os.environ.get("ENSSEED", 324 if _NL else 1)), B=int(_os.environ.get("ENSFITS", 100000 if _NL else 2000))); best = S.max(1)
Us, _, Ss = run(True, seed=7); bs = Ss.max(1)
out = dict(words=len(U), stable_90=int((best >= 0.9).sum()), stable_70=int((best >= 0.7).sum()), median_top_share=round(float(np.median(best)), 3),
           scrambled=dict(words=len(Us), stable_90=int((bs >= 0.9).sum()), stable_70=int((bs >= 0.7).sum()), median_top_share=round(float(np.median(bs)), 3)),
           lexicon={w: dict(kind=K[int(S[i].argmax())], share=round(float(best[i]), 3), shares={K[j]: round(float(S[i, j]), 3) for j in range(4)}) for i, w in enumerate(U)})
print({k: v for k, v in out.items() if k != "lexicon"})
top = sorted(out["lexicon"].items(), key=lambda x: -x[1]["share"])
print([ (w, x["kind"], x["share"]) for w, x in top[:30]])
json.dump(out, open(ROOT + "/data/kind_ensemble" + ("_nolen" if _os.environ.get("NOLEN") else "") + ".json", "w"), indent=1, ensure_ascii=False)   # evidence update 10 Dec: NOLEN=1 drops word length (roles3)
