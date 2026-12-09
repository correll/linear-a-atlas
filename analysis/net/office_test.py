"""Can Khania or Zakros be told apart from a single Mycenaean office (Pylos Archives Room 8, Knossos I3)? The
single-office null at Khania's hand profile is met because Pylos Hand 1, a chief scribe who records many goods,
takes the largest slot. A single office predicts that its *other* hands still keep to their goods. Test: kappa with
each archive's largest hand removed, Minoan against the same office with its largest hand removed and sampled to the
Minoan minor-hand profile (DRAWS draws), and against whole Mycenaean archives. Also each Minoan archive's single-hand
diversity of goods for the largest hand. Hand labels shuffled among the minor-hand tablets (NPERM) give kappa_minor's p. Literature-free: hands and goods only. Writes data/office_test.json."""
import os, re, json, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
src = open(ROOT + "/analysis/net/specialisation.py").read(); exec(src[:src.index("res = {}")])
DRAWS = int(os.environ.get("DRAWS", 2000)); REPS = int(os.environ.get("REPS", 100))
def drop_largest(T):
    c = collections.Counter(t[0] for t in T); big = c.most_common(1)[0][0]; return [t for t in T if t[0] != big], big
res = {}
for la in ("KH", "ZA", "HT"):
    TG = [t for t in LA[la] if t[2]]; minor, big = drop_largest(TG); prof = profile(minor); k = kappa_goods(minor, REPS)
    row = dict(largest_hand=big, largest_tablets=len(TG) - len(minor), minor_profile=prof, kappa_minor=round(float(k), 3))
    if la in ("KH", "ZA"):   # hand labels shuffled among the minor-hand tablets
        hs = [t[0] for t in minor]; ge = 0; NP = int(os.environ.get("NPERM", 10000))
        for _ in range(NP):
            rng.shuffle(hs)
            if kappa_goods([(h, t[1], t[2]) for h, t in zip(hs, minor)], 10) >= k: ge += 1
        row["kappa_minor_perm_p"] = round((1 + ge) / (1 + NP), 4)
    for lb in ("PY Room 8", "KN I3", "KN", "PY"):
        TB = [t for t in LB[lb] if t[2]]; TBm, bigb = drop_largest(TB) if lb in ("PY Room 8", "KN I3") else (TB, None)
        vals = []
        for _ in range(DRAWS):
            M = (matched_relaxed if lb in ("PY Room 8", "KN I3") else matched)(TBm, prof)
            if M:
                v = kappa_goods(M, 10)
                if v == v: vals.append(v)
        if vals:
            v = np.array(vals); row[lb] = dict(dropped=bigb, draws=len(v), mean=round(float(v.mean()), 3), p5=round(float(np.percentile(v, 5)), 3),
                                              p95=round(float(np.percentile(v, 95)), 3), share_at_or_below_minoan=round(float(np.mean(v <= k)), 4))
    res[la] = row; print(la, row, flush=True)
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/office_test.json", "w"), indent=1)
