"""Step 41: second, independent evidence for the 128 Linear A words whose kind stands at 50-80% on one factor.
Three candidates, each calibrated on Linear B (Knossos + Pylos, 55 random anchors, 200 draws) before use:
  A  coarser label: 'name (person or place)'. When list neighbours or a unit list say person or place, how often is
     the word a person, a title or a place? (The fine kind may be uncertain while the class is not.)
  B  second round of list votes: words settled at 80%+ in round 1 vote in round 2. Accuracy of words that get
     their first or stronger vote in round 2, by strength.
  C  spelling relatives: a word that differs from a known word only in its last sign. Same kind how often?
Then gate G5 on Linear A's own anchors (leave-one-out) for B and C. Writes data/second_evidence.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, random, sys, itertools
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD, TOTAL_WORDS; from lb_gold_series import SERIES_GOLD
import list_rules as LR, unit_lists as UL
from anchors import anchors
NAME = {"person", "place"}
def strength(L):
    c = collections.Counter(L); top, v = c.most_common(1)[0]
    return top, ("1 vote" if v == 1 else "2 votes" if v == 2 else "3+ votes") + (", unanimous" if v == len(L) else ", mixed")
def two_rounds(D, anc, H):
    N1 = LR.neigh(D, anc); r1 = {}; skip = getattr(anc, "drawn", None) or anc
    for w, L in N1.items():
        if w in skip: continue
        top, st = strength(L); r1[w] = (top, st, H.get(st, .5))
    voters = dict(anc); voters.update({w: t for w, (t, st, h) in r1.items() if h >= .8 and w not in anc})
    N2 = LR.neigh(D, voters); r2 = {}
    for w, L in N2.items():
        if w in skip: continue
        top, st = strength(L); r2[w] = (top, st)
    return r1, r2
def variants(words):
    by = collections.defaultdict(list)
    for w in words:
        s = w.split("-")
        if len(s) >= 3: by[tuple(s[:-1])].append(w)
    return [(a, b) for v in by.values() for a, b in itertools.combinations(sorted(v), 2)]
if __name__ == "__main__":
    K = {w: LR.k5(k) for w, k in {**({} if _os.environ.get('HANDONLY') else SERIES_GOLD), **GOLD}.items()}; KF = {**({} if _os.environ.get('HANDONLY') else SERIES_GOLD), **GOLD}   # evidence update 10 Dec: HANDONLY=1 hand key
    import known_noise as KN_; NOISY = not _os.environ.get("CLEANKNOWN")   # Z352: known words as uncertain as Linear A's
    D = LR.lists("damos", lambda i: i[:2] in ("KN", "PY")); present = sorted({w for E in D for w in E if w in K})
    H = {k: v["accuracy"] for k, v in json.load(open(ROOT + "/data/list_calibration.json"))["Linear B, 42 known neighbours (30 draws)"].items()}
    A = collections.defaultdict(lambda: [0, 0, 0]); B = collections.defaultdict(lambda: [0, 0]); B1 = collections.defaultdict(lambda: [0, 0])
    for s in range(200):
        anc = {w: K[w] for w in random.Random(s).sample(present, 55)}; anc = KN_.noisy(anc, {w: K[w] for w in present}, s, also_person=()) if NOISY else anc; r1, r2 = two_rounds(D, anc, H)
        for w, (top, st, h) in r1.items():
            if w not in K or w in TOTAL_WORDS: continue   # Z320
            B1[st][0] += top == K[w]; B1[st][1] += 1
            if top in NAME: A[st][0] += top == K[w]; A[st][1] += K[w] in NAME; A[st][2] += 1
        for w, (top, st) in r2.items():
            if w not in K or w in TOTAL_WORDS: continue   # Z320
            old = r1.get(w)
            if old and old[1] == st and old[0] == top: continue          # nothing new in round 2
            key = ("new: " if not old else "raised: ") + st; B[key][0] += top == K[w]; B[key][1] += 1
    out = {"A coarse label, Linear B": {st: dict(cases=n, fine_kind_right=round(a / n, 3), name_class_right=round(b / n, 3)) for st, (a, b, n) in sorted(A.items())},
           "round 1, Linear B": {st: dict(cases=n, right=round(a / n, 3)) for st, (a, n) in sorted(B1.items())},
           "B round 2, Linear B": {st: dict(cases=n, right=round(a / n, 3)) for st, (a, n) in sorted(B.items())}}
    il, _ = UL.scan("damos", lambda i: i[:2] in ("KN", "PY")); W = [w for w in il if w in KF]
    out["A unit lists, Linear B"] = dict(words=len(W), person_or_title=round(sum(KF[w] in ("person", "title") for w in W) / len(W), 3), person_title_or_place=round(sum(KF[w] in ("person", "title", "place") for w in W) / len(W), 3))
    P = variants(K); same = sum(K[a] == K[b] for a, b in P); rng = random.Random(1); ks = sorted(K); base = sum(K[a] == K[b] for a, b in (rng.sample(ks, 2) for _ in range(20000))) / 20000
    out["C spelling relatives, Linear B"] = dict(pairs=len(P), same_kind=round(same / max(len(P), 1), 3), random_pairs_same_kind=round(base, 3))
    # Linear A: G5 on anchors, leave-one-out
    LA = LR.lists("lineara", lambda i: True); AN = {w: k for w, (k, s) in anchors().items()}; g = collections.defaultdict(lambda: [0, 0])
    for w in AN:
        if AN[w] == "transaction": continue
        kn = {v: k for v, k in AN.items() if v != w}; r1, r2 = two_rounds(LA, kn, H)
        if w in r2 and (w not in r1 or r1[w][:2] != r2[w]): g["round 2 new or raised"][0] += r2[w][0] == AN[w]; g["round 2 new or raised"][1] += 1
        if w in r1: g["round 1"][0] += r1[w][0] == AN[w]; g["round 1"][1] += 1
    out["G5 Linear A anchors"] = {k: dict(right=a, cases=n) for k, (a, n) in g.items()}
    PA = variants(AN); out["C spelling relatives, Linear A anchors"] = dict(pairs=len(PA), same_kind=sum(AN[a] == AN[b] for a, b in PA), examples=PA[:10])
    led = json.load(open(ROOT + "/data/evidence.json"))["ledger"]; S = {w: x["kind"] for w, x in led.items() if x["posterior"] >= .8}
    allw = set(led) | {w for E in LA for w in E}
    import aegean
    for d in aegean.load("lineara"):
        for t in d.tokens:
            if t.kind.value == "word" and "-" in t.text: allw.add(t.text)
    rel = [(a, b) for a, b in variants(allw) if (a in S) != (b in S)]
    out["Linear A words with a settled spelling relative"] = dict(count=len(rel), examples=rel[:30])
    r1, r2 = two_rounds(LA, AN, H); newv = {w: r2[w] for w in r2 if w not in AN and (w not in r1 or r1[w][:2] != r2[w])}
    out["Linear A words with new or stronger votes in round 2"] = dict(count=len(newv), by_strength=dict(collections.Counter(v[1] for v in newv.values())))
    R2 = out["B round 2, Linear B"]   # admitted: words that already had a round-1 vote and are raised to a unanimous 2 or 3+
    out["linear_a_round2"] = {w: dict(kind=t, evidence=st, linear_b_hit_rate=R2["raised: " + st]["right"]) for w, (t, st) in r2.items()
                              if w not in AN and w in r1 and r1[w][:2] != (t, st) and st in ("2 votes, unanimous", "3+ votes, unanimous")}
    out["coarse_rates"] = dict(list={st: v["name_class_right"] for st, v in out["A coarse label, Linear B"].items()}, unit_list=out["A unit lists, Linear B"]["person_title_or_place"])
    json.dump(out, open(ROOT + "/data/second_evidence" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1, ensure_ascii=False)
    for k, v in out.items(): print(k, json.dumps(v, ensure_ascii=False)[:900])
