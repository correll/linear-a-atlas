"""P31 Z38 (pre-registered 14:21Z; literature: Corazza, Ferrara, Montecchi, Tamburini and Valério 2021, J. Archaeol. Sci.
125, 105214; credited, not adopted). Every distinct fraction token of our transcription is an unknown sign. All
combinations of values from CAND for the 6 most frequent tokens (12^6 = 2,985,984), the others held at their
transcription values; score = number of KU-RO / PO-TO-KU-RO sections whose entries sum to the total within 1/32.
A section = the numbered entries since the previous heading (unnumbered phrase) or total, up to the total word. Sections
with an unmapped fraction glyph are left out. Known answer: the transcription's values should rank in the top 1%.
Writes data/z38_fraction_values.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, itertools
import numpy as np, aegean
CAND = [1/2, 1/3, 2/3, 1/4, 3/4, 1/5, 1/6, 1/8, 3/8, 5/8, 1/10, 1/16]
TV = {"¹⁄₂": 1/2, "¹⁄₄": 1/4, "≈ ¹⁄₆": 1/6, "³⁄₄": 3/4, "¹⁄₁₆": 1/16, "¹⁄₃": 1/3, "¹⁄₅": 1/5, "¹⁄₈": 1/8, "³⁄₈": 3/8,
      "13/20": 13/20, "⅝": 5/8, "≈ ¹⁄₄": 1/4, "1/2": 1/2}
TOTALS = {"KU-RO", "PO-TO-KU-RO"}
def isglyph(x): return any(0x10740 <= ord(ch) <= 0x10755 for ch in x)
secs = []
for d in aegean.load("lineara"):
    T = list(d.tokens); sec = []; cur = None; bad = False
    i = 0; phrases = []; ph = None
    for t in T:
        k = t.kind.value
        if k == "word":
            if ph is None or ph["nums"] or ph["glyph"]: ph = dict(words=[], nums=[], glyph=False); phrases.append(ph)
            ph["words"].append(t.text)
        elif k == "numeral" and ph is not None: ph["nums"].append(t.text)
        elif k == "unknown" and ph is not None and isglyph(t.text): ph["glyph"] = True
    sec = []
    for p in phrases:
        if not p["nums"] and not p["glyph"]: sec = []; continue
        if p["words"][-1] in TOTALS:
            if len(sec) >= 2 and not p["glyph"] and not any(q["glyph"] for q in sec):
                secs.append(dict(doc=d.id, entries=[q["nums"] for q in sec], total=p["nums"]))
            sec = []; continue
        sec.append(p)
cnt = collections.Counter(x for s in secs for e in s["entries"] + [s["total"]] for x in e if not re.fullmatch(r"\d+", x))
TOP = [x for x, _ in collections.Counter(t.text for d in aegean.load("lineara") for t in d.tokens if t.kind.value == "numeral" and not re.fullmatch(r"\d+", t.text)).most_common(6)]
def split(nums):
    r = 0.0; c = np.zeros(len(TOP))
    for x in nums:
        if re.fullmatch(r"\d+", x): r += int(x)
        elif x in TOP: c[TOP.index(x)] += 1
        elif x in TV: r += TV[x]
        else: return None
    return r, c
R, C, used = [], [], []
for s in secs:
    parts = [split(e) for e in s["entries"]]; tot = split(s["total"])
    if tot is None or any(p is None for p in parts): continue
    R.append(sum(p[0] for p in parts) - tot[0]); C.append(sum(p[1] for p in parts) - tot[1]); used.append(s["doc"])
R = np.array(R); C = np.array(C)
true = np.array([TV[x] for x in TOP]); score_true = int((np.abs(R + C @ true) < 1 / 32).sum())
best = []; hist = collections.Counter(); n = 0
for combo in itertools.product(range(len(CAND)), repeat=len(TOP) - 2):
    # vectorise over the last two tokens
    head = np.array([CAND[i] for i in combo])
    g = np.array(np.meshgrid(CAND, CAND, indexing="ij")).reshape(2, -1).T
    V = np.hstack([np.repeat(head[None, :], len(g), 0), g])
    sc = (np.abs(R[None, :] + V @ C.T) < 1 / 32).sum(1)
    for v in sc: hist[int(v)] += 1
    n += len(sc); m = sc.max()
    for j in np.where(sc >= max(score_true, m))[0][:50]: best.append((int(sc[j]), [round(x, 4) for x in V[j]]))
best.sort(key=lambda x: -x[0])
better = sum(v for k, v in hist.items() if k > score_true); tie = hist[score_true]
out = dict(sections=len(R), docs=sorted(set(used)), tokens=TOP, transcription_values=[round(x, 4) for x in true], score_transcription=score_true,
           assignments=n, better=better, tied=tie, top_share=round((better + tie) / n, 6), score_histogram=dict(sorted(hist.items())),
           top_assignments=best[:30])
json.dump(out, open(ROOT + "/data/z38_fraction_values.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in out.items() if k not in ("docs", "top_assignments", "score_histogram")}); print("hist", out["score_histogram"]); print(best[:12])
