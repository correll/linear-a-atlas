"""Z380 (key data/z380_key.json): every figure of the paper that still uses document kinds inferred with the ties by shared words and rooms, rerun
with the kinds told by the commodity signs alone (the ties pass at neither palace, Z379): position tables carried from one archive to the other, on
the wide and the hand-made key (co/fg_transfer_lb.py), and Linear B's tables applied to Linear A (co/factor_graph_la.py). Each run in a scratch copy,
with and without the ties; the run with them must give the stored file. Usage: ATLAS_ROOT=<repository> z380.py <new scratch directory> [dry].
Writes data/z380_result.json and data/z380_{wide,hand,la}.json (without the ties)."""
import os, sys, json, subprocess
from concurrent.futures import ThreadPoolExecutor
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); DRY = "dry" in sys.argv
RUNS = dict(wide=("fg_transfer_lb", {}, "fg_transfer_lb", "z338_fg_transfer_lb"), hand=("fg_transfer_lb", {"HANDONLY": "1", "OUTF": "z380_tmp"}, "z380_tmp", "z338_w4_g11_handkey"), la=("factor_graph_la", {"GOLDSET": "wide", "LGFROM": "inferred", "ROUNDS": "0"}, "factor_graph_la", "z338_factor_graph_la"))
CUT = {"factor_graph_words_lb.py": ("C_W, E_R = 2.0, 0.5", "C_W, E_R = 0.0, 0.0"), "factor_graph_la.py": ("+ 2.0 * sum(h[w] == k for w in x[\"words\"] if w in h) + (0.5 * (rr.get(x[\"room\"]) == k) if x[\"room\"] else 0)", "")}
for f, (a, b) in CUT.items(): assert open(f"{ROOT}/analysis/co/{f}").read().count(a) == 1, f
if DRY: print(len(RUNS), "runs, two arms; every cut found once"); sys.exit()
import add_artifact as AA; W = os.path.abspath(sys.argv[1])
def one(x):
    arm, name = x; script, env, out, stored = RUNS[name]; w = f"{W}/{arm}_{name}"; AA.make_work(w); p = f"{w}/data/{out}.json"
    if os.path.exists(p): os.remove(p)
    if arm == "without":
        for f, (a, b) in CUT.items():
            q = f"{w}/analysis/co/{f}"; s = open(q).read(); assert s.count(a) == 1; os.remove(q); open(q, "w").write(s.replace(a, b))   # a new file: the original stays
    e = {k: v for k, v in os.environ.items() if k not in ("NOTIES", "HANDONLY", "TIEKEY", "MEANEV")}; e.update(env, ATLAS_ROOT=w, PYTHONHASHSEED="0", NORELIG="1")
    r = subprocess.run([sys.executable, "-I", f"{w}/analysis/co/{script}.py"], env=e, cwd=w, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if r.returncode or not os.path.exists(p): raise SystemExit(f"{arm} {name}: {r.stderr[-800:]}")
    return x, json.load(open(p))
with ThreadPoolExecutor(3) as ex: R = dict(ex.map(one, [(a, n) for n in RUNS for a in ("with", "without")]))
same = {n: R[("with", n)] == json.load(open(f"{ROOT}/data/{RUNS[n][3]}.json")) for n in RUNS}
for n in RUNS: json.dump(R[("without", n)], open(f"{ROOT}/data/z380_{n}.json", "w"), indent=1, ensure_ascii=False)
wd, hd, la = (R[("without", n)] for n in ("wide", "hand", "la")); below = lambda T, d: T[d]["transfer_slot_genre"] < T[d]["commonest"][1]; K, P = "KN -> PY", "PY -> KN"; A = la["at_0_8"]["n"]
out = dict(test="Z380", runs_with_ties_give_the_stored_files=same, wide={d: {k: wd[d][k] for k in ("transfer_slot", "transfer_slot_genre", "within_slot", "within_slot_genre", "commonest")} for d in (K, P)}, hand={d: {k: hd[d][k] for k in ("transfer_slot", "transfer_slot_genre", "within_slot", "within_slot_genre", "commonest")} for d in (K, P)},
           linear_a=dict(word_types=la["word_types"], at_0_8=la["at_0_8"], classes=la["classes_all"]), verdicts=dict(wide_key="FAILS BOTH WAYS" if below(wd, K) and below(wd, P) else "NOT BOTH WAYS", hand_key="SPLIT AS BEFORE" if below(hd, K) and not below(hd, P) else "CHANGED", linear_a="TABLES UNUSABLE" if A <= 5 else "CHANGED"))
v = out["verdicts"]; out["predictions"] = dict(P1=v["wide_key"] == "FAILS BOTH WAYS", P2=v["hand_key"] == "SPLIT AS BEFORE", P3=v["linear_a"] == "TABLES UNUSABLE")
json.dump(out, open(ROOT + "/data/z380_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
