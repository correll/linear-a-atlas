"""Handwriting test that does not rely on the published hands (scribeseal, Khania). Khania roundels and nodules mostly
carry one sign; SigLA (Salgarella and Castellan) gives a drawing of each. For every pair of Khania objects that write
the same sign (exact SigLA label), the distance between their drawings (24x24 ink images as in sigla_hands.py) is
compared for pairs with the same published hand (GORILA, data/objects.json) and pairs with the same seal
(data/khania_seals.json, from SigLA). If the sealer wrote, same-seal pairs should be drawn as alike as same-hand pairs.
Statistic: mean distance of different-label pairs minus same-label pairs, within sign; NPERM shuffles of the label
among objects writing the same sign. Writes data/khania_drawings.json."""
import os, re, json, glob, collections, sys
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
SG = os.environ.get("SIGLA") or os.path.join(os.path.dirname(ROOT), "linear-a-papers", "sigla", "sigla")
NPERM = int(os.environ.get("NPERM", 10000)); rng = np.random.default_rng(71)
src = open(ROOT + "/analysis/net/sigla_hands.py").read()
import textwrap
from PIL import Image
exec(textwrap.dedent(src[src.index("    def lab(s)"):src.index("    D = collections.defaultdict")]))
S = 24
M = []
for f in sorted(glob.glob(SG + "/manifest_part*.json")): M += json.load(open(f))
seen = set(); occ = []
for m in M:
    if "occ" in m and m["doc"].startswith("KH W") and (m["doc"], m["occ"]) not in seen and "fraction" not in m["cls"]:
        seen.add((m["doc"], m["occ"])); occ.append(m)
def oid(k): o = re.sub(r"[α-ω]$", "", k.replace(" ", "")); return re.sub(r"(\d)a$", r"\1", o)
SE = json.load(open(ROOT + "/data/khania_seals.json"))["objects"]
H = {o["id"]: re.sub(r"KH W[ac] Scribe", "KH Scribe", re.sub(r"^H Wc", "KH Wc", o["scribe"])) for o in json.load(open(ROOT + "/data/objects.json")) if o.get("site") == "Khania" and o.get("scribe")}
R = []   # (object, sign, vector)
for m in occ:
    l = lab(m["label"])
    if not l or l.startswith("[") or l in ("?",): continue
    v = vec(m["doc"], m["occ"])
    if v is not None: R.append((oid(m["doc"]), l, v))
by = collections.defaultdict(list)
for o, l, v in R: by[l].append((o, v))
pairs = []   # (sign index, object i, object j, distance)
objs = sorted({o for o, _, _ in R}); oi = {o: i for i, o in enumerate(objs)}; signs = sorted(by)
for si, l in enumerate(signs):
    L = by[l]
    for a in range(len(L)):
        for b in range(a + 1, len(L)):
            if L[a][0] != L[b][0]: pairs.append((si, oi[L[a][0]], oi[L[b][0]], float(np.linalg.norm(L[a][1] - L[b][1]))))
P = np.array(pairs); si_, i_, j_, d_ = P[:, 0].astype(int), P[:, 1].astype(int), P[:, 2].astype(int), P[:, 3]
def test(label, name):
    lab_ = np.array([label.get(o, "") for o in objs], dtype=object)
    ok = (lab_[i_] != "") & (lab_[j_] != "")
    def stat(L):
        same = (L[i_] == L[j_]) & ok; diff = (L[i_] != L[j_]) & ok
        return d_[diff].mean() - d_[same].mean() if same.any() and diff.any() else np.nan
    obs = stat(lab_)
    # shuffle labels among objects that write the same first sign (keeps the sign mix of each label)
    first = {}
    for o, l, _ in R: first.setdefault(o, l)
    groups = collections.defaultdict(list)
    for o in objs:
        if lab_[oi[o]]: groups[first[o]].append(oi[o])
    ge = 0
    for _ in range(NPERM):
        L = lab_.copy()
        for g in groups.values():
            idx = np.array(g); L[idx] = L[rng.permutation(idx)]
        if stat(L) >= obs: ge += 1
    same = ((lab_[i_] == lab_[j_]) & ok).sum(); diff = ((lab_[i_] != lab_[j_]) & ok).sum()
    return dict(label=name, same_pairs=int(same), different_pairs=int(diff), different_minus_same=round(float(obs), 4), p=round((1 + ge) / (1 + NPERM), 4))
seal = {k: v["seal"] for k, v in SE.items() if v.get("seal")}
res = dict(drawings=len(R), objects=len(objs), signs_with_pairs=len({signs[s] for s in si_}), pairs=len(pairs),
           hand=test(H, "same published hand"), seal=test(seal, "same seal"))
both = {o for o in objs if o in H and o in seal}
res["objects_with_hand_and_seal"] = len(both)
res["seal_among_objects_with_a_hand"] = test({o: seal[o] for o in both}, "same seal, objects with a hand")
res["hand_among_objects_with_a_seal"] = test({o: H[o] for o in both}, "same hand, objects with a seal")
print(json.dumps(res, indent=0))
json.dump(res, open(ROOT + "/data/khania_drawings.json", "w"), indent=1)
