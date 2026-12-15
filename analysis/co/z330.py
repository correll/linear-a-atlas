"""Z330 (key data/z330_key.json): the people count alone, the frequency clue with titles counted as persons, and the
people count with the usage clue, on Linear B. Reads the repository (ATLAS_ROOT), writes only data/z330_result.json."""
import os, sys, json, random, math, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; J = lambda n: json.load(open(f"{ROOT}/data/{n}.json"))
# words, votes and rates of Z329
s9 = open(ROOT + "/analysis/co/z329.py").read(); Z9 = {"__name__": "x"}; exec(compile(s9[:s9.index("units = collections.defaultdict(list)")], "z329", "exec"), Z9)
D, K, present, longest, H, il, grp, two_rounds, GOLD, cls, post4, PCR = (Z9[k] for k in ("D", "K", "present", "longest", "H", "il", "grp", "two_rounds", "GOLD", "cls", "post", "PCR"))
al = collections.Counter(); tot = collections.Counter()
for s in range(200):
    anc = {w: K[w] for w in random.Random(s).sample(present, 55)}; r1, _ = two_rounds(D, anc, H)
    for w in sorted(grp):
        if w not in anc and w not in r1 and w not in il and longest[w] < 5: tot[w] += 1; al[w] += cls(GOLD[w]) == "name"
A = dict(words=len(tot), cases=sum(tot.values()), name_share_over_words=round(float(np.mean([cls(GOLD[w]) == "name" for w in tot])), 3) if tot else None, name_share_over_cases=round(sum(al.values()) / max(sum(tot.values()), 1), 3), classes={w: GOLD[w] for w in sorted(tot)}); A["verdict"] = "MEASURED" if A["words"] >= 10 else "UNDERPOWERED"
# frequency
sys.path.insert(0, ROOT + "/analysis/co"); import frequency_prior as FP
TB = FP.tablets("damos", lambda i: i[:2] in ("KN", "PY")); NT = {w: len(x) for w, x in TB.items()}; fr = {}
for a, b in FP.BANDS[2:]:
    W = [w for w in NT if a <= NT[w] <= b and w in GOLD]; c = collections.Counter(GOLD[w] for w in W); fr[FP.band(a)] = dict(key_words=len(W), kinds=dict(c), personal_name=round(c["person"] / len(W), 3), person_or_title=round((c["person"] + c["title"]) / len(W), 3))
OLD = J("frequency_prior")["Linear B"]["6-9"]["person_share_of_labelled"]; assert fr["6-9"]["personal_name"] == OLD; NEW = fr["6-9"]["person_or_title"]
# cases of Z328 A, also those with the usage clue alone
s8 = open(ROOT + "/analysis/co/z328.py").read(); ONE = []
def sub(a, b, n=1):
    global s8; assert s8.count(a) == n, (s8.count(a), a); s8 = s8.replace(a, b)
sub("""'''    sub("b, p = store(rows); rec =",""", """'''    sub("if len(rows) < 2: continue", "if len(rows) < 2:\\\\n            ONE.append((s, w, rows, None, ul, LAB[w])); continue"); sub("b, p = store(rows); rec =",""")
sub('"EXTRA": EXTRA, "ENV": ENV}', '"EXTRA": EXTRA, "ENV": ENV, "ONE": ONE}', 2); sys.argv = ["z328", "A"]; Z8 = {"__name__": "x", "ONE": ONE}; exec(compile(s8[:s8.index("    def score(cases, lev):")], "z328", "exec"), Z8)
norm, post, crow, K5 = Z8["norm"], Z8["post"], Z8["crow"], Z8["K5"]; CASES = Z8["CAP"] + Z8["EXTRA"] + ONE; g = np.random.default_rng(330)
def compare(h):
    rec = []
    for s, w, rows, st, ul, t in CASES:
        if NT.get(w, 0) < 6: continue
        rows = [(norm(k), x) for k, x in rows]; t = norm(t); p0, p1 = post(rows, None, K5), post(rows + [("person", h)], None, K5); rec.append((w, -math.log(p0[t]), -math.log(p1[t]), p1, t))
    W = sorted({r[0] for r in rec}); ix = np.array([W.index(r[0]) for r in rec]); d = np.array([r[2] - r[1] for r in rec]); S, N = np.bincount(ix, d), np.bincount(ix); bs = [(lambda j: S[j].sum() / N[j].sum())(g.integers(0, len(W), len(W))) for _ in range(5000)]; hi = [(max(r[3], key=r[3].get), r) for r in rec if max(r[3].values()) >= .8]
    return dict(rate=h, cases=len(rec), words=len(W), log_loss_without=round(float(np.mean([r[1] for r in rec])), 4), log_loss_with=round(float(np.mean([r[2] for r in rec])), 4), with_minus_without=round(float(d.mean()), 4), ci95=[round(float(np.quantile(bs, q)), 4) for q in (.025, .975)],
                words_80=len({r[0] for _, r in hi}), stated_80=round(float(np.mean([r[3][k] for k, r in hi])), 3) if hi else None, right_80=round(float(np.mean([k == r[4] for k, r in hi])), 3) if hi else None)
B = dict(bands=fr, with_titles=compare(NEW), stored_rate=compare(OLD)); B["verdict"] = "STAYS" if B["with_titles"]["ci95"][1] < 0 else "LEAVES"
# people count with usage
P = []
for s, w, rows, st, ul, t in Z8["CAP"] + ONE:
    if w not in grp: continue
    r = crow([(norm(k), x) for k, x in rows], st, ul); li = len(rows) - (2 if ul else 1) if st else None
    if li is not None and not ul:
        if r[li][1] <= PCR: r = r[:li] + r[li + 1:] + [("name", PCR)]
    else: r = r + [("name", PCR)]
    p = post4(r); b = max(p, key=p.get); P.append((w, float(p[b]), b == cls(GOLD[w] if w in GOLD else t), b))
hi = [x for x in P if x[1] >= .8]; hw = sorted({x[0] for x in hi}); C = dict(cases=len(P), words=len({x[0] for x in P}), words_80=len(hw), cases_80=len(hi))
if hi:
    tg = sorted(set(present) | set(grp)); lab = [cls(GOLD[w]) for w in tg]; o = float(np.mean([x[2] for x in hi])); null = []
    for _ in range(10000): m = dict(zip(tg, g.permutation(lab))); null.append(float(np.mean([x[3] == m.get(x[0]) for x in hi])))
    C.update(stated_80=round(float(np.mean([x[1] for x in hi])), 3), right_80=round(o, 3), shuffled=round(float(np.mean(null)), 3), p=(sum(v >= o for v in null) + 1) / 10001, classes={w: GOLD[w] for w in hw if w in GOLD})
C["verdict"] = "UNDERPOWERED" if C["words_80"] < 10 else "CALIBRATED" if C["right_80"] >= .75 and C["p"] < .05 else "FAILS"
out = dict(test="Z330", people_count_alone=A, frequency=B, people_count_with_usage=C); json.dump(out, open(ROOT + "/data/z330_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
