"""Z328 (key data/z328_key.json): the flat prior of the ledger against a prior equal to the class mix in which the rates
were measured; and the assumed rates. Argument 'A' (Linear B) or 'B' (Linear A, needs A). Reads the repository
(ATLAS_ROOT); writes only data/z328_result.json (A) and data/z328b_result.json (B)."""
import os, sys, json, io, math, collections, contextlib
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; J = lambda n: json.load(open(f"{ROOT}/data/{n}.json")); PART = sys.argv[1]
K5 = ["person", "place", "transaction", "religious", "other"]; C4 = ["name", "transaction", "religious", "other"]
def post(rows, pi, KS):
    """rows = (class, rate); pi None = flat form, else the mix form"""
    ll = {k: 0.0 if pi is None else math.log(pi[k]) for k in KS}
    for c, h in rows:
        h = min(max(h, .01), .99)
        for k in KS: ll[k] += math.log(h if k == c else (1 - h) / (len(KS) - 1)) if pi is None else math.log((h if k == c else (1 - h) * pi[k] / (1 - pi[c])) / pi[k])
    m = max(ll.values()); z = sum(math.exp(v - m) for v in ll.values()); return {k: math.exp(v - m) / z for k, v in ll.items()}
if PART == "A":
    s = open(ROOT + "/analysis/co/z325.py").read(); CAP = []; EXTRA = []; ENV = {}
    def sub(a, b):
        global s; assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
    sub('if sys.argv[1] == "A":', 'if False:')
    sub("    KC.loo_ensemble = loo; exec(compile(s,", '''    sub("b, p = store(rows); rec =", "CAP.append((s, w, rows, (v and st) or None, ul, LAB[w])); b, p = store(rows); rec =")
    sub('    print("draw", s,', """    for w in sorted(near):
        if w in known or w in use or w not in il or w not in GM: continue
        lk, st = strength(near[w]); EXTRA.append((s, w, [(CLS(lk), LC[st]["accuracy"]), ("person", H_UNIT)], st, True, CLS("transaction" if GM[w] == "function" else GM[w])))
    print("draw", s,""")
    s = s[:s.index("out = {}; words = sorted(LAB)")] + "ENV.update(mix=dict(mix), NADD=NADD, X=[LAB[w] for w in X])\\n"
    KC.loo_ensemble = loo; exec(compile(s,''')
    sub('"VOTES": votes}', '"VOTES": votes, "CAP": CAP, "EXTRA": EXTRA, "ENV": ENV}')
    exec(compile(s, "z325cap", "exec"), {"__name__": "x", "CAP": CAP, "EXTRA": EXTRA, "ENV": ENV})
    add = collections.Counter(ENV["X"]); tot = sum(add.values()); cnt = {k: ENV["mix"].get(k, 0) + ENV["NADD"] * add.get(k, 0) / tot for k in K5}; pi = {k: cnt[k] / sum(cnt.values()) for k in K5}
    assert len(CAP) == 505 and len({c[1] for c in CAP}) == 90, (len(CAP), "the cases must be those of Z325 B")
    cl = lambda k: "name" if k in ("person", "place") else k; pc = {c: sum(pi[k] for k in K5 if cl(k) == c) for c in C4}; SE = J("second_evidence_handkey_certain")["coarse_rates"]; XO = J("x2c_list_outside_certain")
    def crow(rows, st, ul):
        out = []
        for i, (k, h) in enumerate(rows):
            c = cl(k)
            if c == "name" and ul and k == "person" and i == len(rows) - 1: h = SE["unit_list"]
            elif c == "name" and st and i == len(rows) - (2 if ul else 1): h = SE["list"].get(st, h) if ul else min(SE["list"].get(st, h), XO.get("outside | " + st, {}).get("name_class_share", 1))
            out.append((c, h))
        return out
    norm = lambda k: k if k in K5 else "person" if k == "title" else "other"
    def score(cases, lev):
        KS, p0 = (K5, pi) if lev == "fine" else (C4, pc); rec = []
        for s_, w, rows, st, ul, t in cases:
            rows = [(norm(k), h) for k, h in rows]; t = norm(t)
            if lev == "class": rows, t = crow(rows, st, ul), cl(t)
            f, m = post(rows, None, KS), post(rows, p0, KS); rec.append((w, f, m, t))
        W = sorted({r[0] for r in rec}); L = {n: np.array([-math.log(r[i][r[3]]) for r in rec]) for n, i in (("flat", 1), ("mix", 2))}; wi = np.array([W.index(r[0]) for r in rec]); D = np.bincount(wi, L["mix"] - L["flat"], len(W)); N = np.bincount(wi, minlength=len(W)); g = np.random.default_rng(328)
        bs = [(lambda j: D[j].sum() / N[j].sum())(g.integers(0, len(W), len(W))) for _ in range(5000)]; o = dict(cases=len(rec), words=len(W), log_loss={n: round(float(v.mean()), 4) for n, v in L.items()}, mix_minus_flat=round(float((L["mix"] - L["flat"]).mean()), 4), ci95=[round(float(np.quantile(bs, q)), 4) for q in (.025, .975)])
        for n, i in (("flat", 1), ("mix", 2)):
            b = [(max(r[i], key=r[i].get), r) for r in rec]; hi = [(k, r) for k, r in b if r[i][k] >= .8]
            o[n] = dict(stated=round(float(np.mean([r[i][k] for k, r in b])), 3), right=round(float(np.mean([k == r[3] for k, r in b])), 3), cases_80=len(hi), words_80=len({r[0] for _, r in hi}), stated_80=round(float(np.mean([r[i][k] for k, r in hi])), 3) if hi else None, right_80=round(float(np.mean([k == r[3] for k, r in hi])), 3) if hi else None)
        return o
    ALL = CAP + EXTRA; out = dict(test="Z328 A", class_mix={k: round(v, 3) for k, v in pi.items()}, class_mix_pooled={k: round(v, 3) for k, v in pc.items()}, primary=score(ALL, "fine"), secondary_class=score(ALL, "class"), by_arm={n: score(c, "fine") for n, c in (("usage with others (Z325 B)", CAP), ("list and unit list without usage", EXTRA)) if c})
    P = out["primary"]; out["verdict"] = "FAILS" if P["ci95"][1] < 0 else "CONFIRMED" if P["ci95"][0] > 0 else "UNDECIDED"
    json.dump(out, open(ROOT + "/data/z328_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
else:
    A = J("z328_result"); SRC = open(ROOT + "/analysis/co/z327.py").read(); sys.argv = ["z327"]
    Z = SRC[:SRC.index("# distinct words behind each rate")]; G7 = {"__name__": "x"}; exec(compile(Z, "z327", "exec"), G7); G, S, RW = G7["G"], G7["S"], G7["RW"]
    def edit(pairs):
        t = S
        for a, b in pairs: assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
        return compile(t, "ledger", "exec")
    G["PI"], G["PC"] = A["class_mix"], A["class_mix_pooled"]; FLAT = edit([])
    MIX = edit([("ll = {k: math.log2(pr[k]) for k in KINDS}", "ll = {k: math.log2(PI[k]) for k in KINDS}"), ('ll[k] += math.log2(h if k == r["kind"] else (1 - h) / K1)', 'll[k] += math.log2((h if k == r["kind"] else (1 - h) * PI[k] / (1 - PI[r["kind"]])) / PI[k])'),
                ('cl = {c: math.log2(.25) for c in', 'cl = {c: math.log2(PC[c]) for c in'), ("cl[c2] += math.log2(h if c2 == c else (1 - h) / 3)", "cl[c2] += math.log2((h if c2 == c else (1 - h) * PC[c2] / (1 - PC[c])) / PC[c2])")])
    def led(code, pert=lambda w, r, h, l: h): G["PERT"] = pert; exec(code, G); return json.loads(json.dumps(G["led"]))
    L0 = led(FLAT); assert L0 == J("evidence")["ledger"]; a0 = {w: x["label"] for w, x in L0.items() if x["label_p"] >= .8}
    def rep(L):
        a = {w: x["label"] for w, x in L.items() if x["label_p"] >= .8}
        return dict(at_80=len(a), by_label=dict(collections.Counter(a.values())), lost=sorted(set(a0) - set(a)), gained=sorted(set(a) - set(a0)), relabelled=dict(collections.Counter(f"{a0[w]} -> {a[w]}" for w in a if w in a0 and a[w] != a0[w])), largest_shift_of_the_shown_probability=round(max(abs(L[w]["label_p"] - L0[w]["label_p"]) for w in L), 3))
    anc = lambda v: (lambda w, r, h, l: v if r["factor"] == "anchor" else h)
    out = dict(test="Z328 B", stored=rep(L0), mix_form=rep(led(MIX)), anchor={f"{v:.2f}": rep(led(FLAT, anc(v))) for v in (.80, .85, .95)}, assumed_minus_010=rep(led(FLAT, lambda w, r, h, l: h - .1 if r["assumed"] else h)))
    json.dump(out, open(ROOT + "/data/z328b_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False)[:6000])
# The rates read here are those measured with certain known words (data/*_certain.json), because this test draws certain known words (Z352).
