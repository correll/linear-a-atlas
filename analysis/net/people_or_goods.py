"""Combined test, next step (owner, 9 Dec): do scribes' repeated words name people (Minoan) or goods and terms
(Mycenaean)? For each archive, the content words a scribe writes on two or more of their own tablets (the archive's
five commonest words and ties excluded) are labelled by the one person-labeller used for both scripts (usage model
trained on one Linear B archive, applied to the other and to Linear A; threshold THR, default 0.3). Statistic: share
of a scribe's repeated words that are persons; also the share among words repeated across different scribes.
Haghia Triada (labelled by the Pylos- and by the Knossos-trained model) against Knossos (Pylos-trained) and Pylos
(Knossos-trained) sampled to Haghia Triada's hand profile (DRAWS draws). Writes data/people_or_goods.json."""
import os, collections, json
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
os.environ.setdefault("THR", "0.3")
src = open(ROOT + "/analysis/net/persons_labeller.py").read(); exec(src[:src.index('res = {"threshold"')])
DRAWS = int(os.environ.get("DRAWS", 2000))
def topk(c, k=5):
    s = sorted(c.items(), key=lambda kv: (-kv[1], kv[0])); return frozenset(w for w, n in s if n >= s[min(k, len(s)) - 1][1]) if s else frozenset()
def repeated(T):
    drop = topk(collections.Counter(w for t in T for w in t[1])); by = collections.defaultdict(collections.Counter); hands = collections.defaultdict(set)
    for h, ws, _ in T:
        for w in ws - drop: by[h][w] += 1; hands[w].add(h)
    own = {w for h, c in by.items() for w, n in c.items() if n >= 2}; across = {w for w, hs in hands.items() if len(hs) >= 2}
    return own, across
def share(words, lab):
    v = [lab[w] for w in words if w in lab]; return (float(np.mean(v)) if v else float("nan")), len(v)
HT = LA["HT"]; prof = profile(HT); res = {"threshold": THR}
for tr in ("PY", "KN"):
    lab = {w: L[tr](FA, w) >= THR for w in FA}; own, acr = repeated(HT)
    so, no = share(own, lab); sa, na = share(acr, lab)
    res[f"HT_labelled_by_{tr}"] = dict(own_repeated_words=no, own_person_share=round(so, 3), across_words=na, across_person_share=round(sa, 3),
                                       own_words={w: bool(lab.get(w)) for w in sorted(own) if w in lab})
for te, tr in (("KN", "PY"), ("PY", "KN")):
    lab = {w: L[tr](FBa[te], w) >= THR for w in FBa[te]}; vo, va, no = [], [], []
    for _ in range(DRAWS):
        M = matched(LB[te], prof)
        if not M: continue
        own, acr = repeated(M); so, n1 = share(own, lab); sa, _ = share(acr, lab)
        if so == so: vo.append(so); no.append(n1)
        if sa == sa: va.append(sa)
    ht = res[f"HT_labelled_by_{tr}"]
    res[f"{te}_labelled_by_{tr}"] = dict(draws=len(vo), own_repeated_words=summarise(no), own_person_share=dict(summarise(vo), share_at_or_above_HT=round(float(np.mean(np.array(vo) >= ht["own_person_share"])), 4)),
                                         across_person_share=dict(summarise(va), share_at_or_above_HT=round(float(np.mean(np.array(va) >= ht["across_person_share"])), 4)))
    print(te, res[f"{te}_labelled_by_{tr}"], "HT", {k: v for k, v in ht.items() if k != "own_words"}, flush=True)
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/people_or_goods.json", "w"), indent=1, ensure_ascii=False, default=float)
