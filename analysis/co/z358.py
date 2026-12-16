"""Z358: the ledger rebuilt with one known word left out at a time, and with two groups left out (key data/z358_key.json).
  python analysis/co/z358.py WORKDIR FIRST LAST   runs FIRST..LAST-1 (0 = control, 1-55 single words, 56-57 groups), parts to data/z358_parts/
  python analysis/co/z358.py join                 data/z358_result.json"""
import os, sys, json
ROOT = os.environ["ATLAS_ROOT"]; sys.path[:0] = [ROOT + "/analysis", ROOT + "/analysis/co"]
from anchors import anchors
A = {w: k for w, (k, s) in anchors().items()}; W = sorted(A); SRC = {w: s for w, (k, s) in anchors().items()}
PLACES = [w for w in W if A[w] == "place" and w not in ("PA-I-TO", "SU-KI-RI-TA")]; LATER = [w for w in W if SRC[w] != "roles3 label"]
RUNS = [("control", [])] + [(w, [w]) for w in W] + [("PLACES", PLACES), ("LATER", LATER)]
P = ROOT + "/data/z358_parts"; LEVEL = .80
view = lambda L: {w: [x["label"], x["label_p"]] for w, x in L.items()}
def part(i): return f"{P}/{i:02d}.json"
def run(work, a, b):
    import add_artifact as AA
    os.makedirs(P, exist_ok=True); AA.make_work(work)
    for i in range(a, min(b, len(RUNS))):
        if os.path.exists(part(i)): continue
        os.environ["KNOWNDROP"] = " ".join(RUNS[i][1]); R = AA.replay(work); del os.environ["KNOWNDROP"]
        json.dump(dict(run=RUNS[i][0], left_out=RUNS[i][1], rounds=R["rounds"], bits=R["summary"].get("total_bits"), ledger=view(R["ledger"])), open(part(i), "w"), ensure_ascii=False); print(i, RUNS[i][0], flush=True)
def join():
    D = [json.load(open(part(i))) for i in range(len(RUNS))]; base = view(json.load(open(ROOT + "/data/evidence.json"))["ledger"]); out = []
    assert D[0]["ledger"] == base, "the control run is not the stored ledger"
    for d in D[1:]:
        o = set(d["left_out"]); L = d["ledger"]; top = [w for w, (k, p) in base.items() if p >= LEVEL and w not in o]
        same = [w for w in top if w in L and L[w][0] == base[w][0] and L[w][1] >= LEVEL]
        other = [w for w, (k, p) in L.items() if w not in o and p >= LEVEL and w in base and base[w][0] != k]
        new = [w for w, (k, p) in L.items() if w not in o and p >= LEVEL and not (w in base and base[w][1] >= LEVEL)]
        out.append(dict(run=d["run"], at_level=len(top), keep=len(same), share=round(len(same) / len(top), 4), lost={w: [base[w], L.get(w)] for w in top if w not in same},
                        other_class={w: [base[w], L[w]] for w in other}, new={w: [base.get(w), L[w]] for w in new}, left_out={w: [A[w], L.get(w)] for w in sorted(o)}))
    one, grp = out[:len(W)], out[len(W):]; ok = sum(r["share"] >= .95 for r in one); n2 = sum(bool(r["other_class"]) for r in one); own = [(w, *r["left_out"][w]) for r, w in zip(one, W)]
    res = dict(test="Z358", known=len(W), runs_95=ok, runs_other_class=n2, smallest_share=min(r["share"] for r in one), median_share=sorted(r["share"] for r in one)[len(one) // 2],
               own=dict(same_class_at_level=[w for w, k, v in own if v and v[1] >= LEVEL and v[0] == k], other_class_at_level=[w for w, k, v in own if v and v[1] >= LEVEL and v[0] != k], below=[w for w, k, v in own if not v or v[1] < LEVEL]),
               P1="HOLDS" if ok >= 50 else "FAILS", P2="HOLDS" if n2 == 0 else "FAILS", P3="HOLDS" if all(g["share"] >= .90 for g in grp) else "FAILS", single=one, groups=grp)
    json.dump(res, open(ROOT + "/data/z358_result.json", "w"), indent=1, ensure_ascii=False); print({k: v for k, v in res.items() if k not in ("single", "groups")})
if __name__ == "__main__": join() if sys.argv[1] == "join" else run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
