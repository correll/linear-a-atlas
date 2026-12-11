"""Z146 (pre-registered in CLAUDE.md before running): arithmetic signatures of recurring transaction-read words.
SUM-AFTER-ENTRIES: amount (2+) = sum of the 2+ entries right before; SUM-OF-FOLLOWING: = sum of the 2+ entries right after.
Null: amounts shuffled within each document over its entry positions (10,000 draws)."""
import os, re, json, random, collections, aegean
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
TW = json.load(open(ROOT + "/data/_scratch/z146_targets.json")); CTRL = ["KU-RO", "PO-TO-KU-RO"]
docs = []
for d in aegean.load("lineara"):
    T = [t for t in d.tokens if t.kind.value in ("word", "numeral", "logogram")]
    E = []; i = 0
    while i < len(T):
        t = T[i]
        if t.kind.value in ("word", "logogram"):
            j = i + 1
            if t.kind.value == "word" and j < len(T) and T[j].kind.value == "logogram": j += 1
            v = None
            while j < len(T) and T[j].kind.value == "numeral":
                m = re.fullmatch(r"\d+", T[j].text)
                if m: v = (v or 0) + int(T[j].text)
                j += 1
            if v is not None: E.append((t.text if t.kind.value == "word" else None, v)); i = j; continue
        i += 1
    if len(E) >= 3: docs.append((d.id, E))
def sig(E, words):
    """per word: (after, following) counts"""
    out = collections.defaultdict(lambda: [0, 0]); A = [v for _, v in E]
    for t, (w, v) in enumerate(E):
        if w not in words or v < 2: continue
        s = 0; hit = False
        for k in range(t - 1, -1, -1):
            s += A[k]
            if t - k >= 2 and s == v: hit = True; break
            if s > v: break
        out[w][0] += hit
        s = 0; hit = False
        for k in range(t + 1, len(A)):
            s += A[k]
            if k - t >= 2 and s == v: hit = True; break
            if s > v: break
        out[w][1] += hit
    return out
W = set(TW) | set(CTRL)
obs = collections.defaultdict(lambda: [0, 0]); uses = collections.Counter()
for _, E in docs:
    for w, c in sig(E, W).items(): obs[w][0] += c[0]; obs[w][1] += c[1]
    for w, v in E:
        if w in W: uses[w] += 1
rng = random.Random(146); ge = collections.defaultdict(lambda: [0, 0]); ND = 10000
for _ in range(ND):
    nul = collections.defaultdict(lambda: [0, 0])
    for _, E in docs:
        vals = [v for _, v in E]; rng.shuffle(vals); E2 = [(w, v) for (w, _), v in zip(E, vals)]
        for w, c in sig(E2, W).items(): nul[w][0] += c[0]; nul[w][1] += c[1]
    for w in W:
        for s in (0, 1): ge[w][s] += nul[w][s] >= obs[w][s]
P = {w: [(ge[w][s] + 1) / (ND + 1) for s in (0, 1)] for w in W}
fam = [(w, s) for w in TW for s in (0, 1)]; ps = np.array([P[w][s] for w, s in fam]); o = np.argsort(ps); m = len(ps)
q = np.empty(m); prev = 1.0
for r in range(m - 1, -1, -1): prev = min(prev, ps[o[r]] * m / (r + 1)); q[o[r]] = prev
Q = {fam[i]: float(q[i]) for i in range(m)}
rows = [dict(word=w, numbered_uses=uses[w], sum_after=obs[w][0], p_after=P[w][0], q_after=Q[(w, 0)], sum_of_following=obs[w][1], p_following=P[w][1], q_following=Q[(w, 1)]) for w in TW]
ctrl = [dict(word=w, numbered_uses=uses[w], sum_after=obs[w][0], p_after=P[w][0], sum_of_following=obs[w][1], p_following=P[w][1]) for w in CTRL]
out = dict(documents=len(docs), controls=ctrl, controls_ok=all(c["p_after"] < .05 for c in ctrl), words=sorted(rows, key=lambda r: min(r["q_after"], r["q_following"])))
out["PASS"] = out["controls_ok"] and any(min(r["q_after"], r["q_following"]) < .1 for r in rows)
json.dump(out, open(ROOT + "/data/z146_arithmetic.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "words"}, indent=1))
for r in out["words"][:10]: print(r)
