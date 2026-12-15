"""Z338 (key data/z338_key.json): the document-kind rule without the answer key's religious words. Runs the stored tests
unchanged in a scratch copy, each with and without NORELIG=1. Usage: ATLAS_ROOT=<repository> z338.py <new scratch directory>
[dry]. Writes data/z338_result.json and the files of the arm without, data/z338_<name>.json."""
import os, sys, json, subprocess, time
from concurrent.futures import ThreadPoolExecutor
ROOT = os.environ["ATLAS_ROOT"]; W = os.path.abspath(sys.argv[1]); sys.path.insert(0, ROOT + "/analysis"); import add_artifact as AA
THIN = dict(KEEP="0.1")
RUNS = [("findspot_gate_lb", {}, "findspot_gate_lb", "findspot_gate_lb"), ("scribe_prior_lb", {}, "scribe_prior_lb", "scribe_prior_lb"), ("factor_graph_lb", {"RESTARTS": "1", "SWEEPS": "6"}, "factor_graph_lb", "factor_graph_lb"),
        ("fg_degree_lb", {}, "fg_degree_lb", "fg_degree_lb"), ("fg_hub_lb", {}, "fg_hub_lb", "fg_hub_lb"), ("fg_transfer_lb", {}, "fg_transfer_lb", "fg_transfer_lb"), ("fg_transfer_lb", {"HANDONLY": "1", "OUTF": "w4_g11_handkey"}, "w4_g11_handkey", "w4_g11_handkey"),
        ("z310", {}, "z310_result", "z310_result"), ("z311", {}, "z311_result", "z311_result")] + [("factor_graph_words_lb", dict(THIN, SEED=str(s), OUTF=f"thin{s}"), f"thin{s}", None) for s in range(1, 7)]
MORE = [("fg_anchor_em_lb", dict(NOLEN="1", DRAWS="20", SHAPE=json.dumps({"person": n, "place": n}), OUTF=f"anchor{n}{k}", **({"HANDONLY": "1"} if k else {})), f"anchor{n}{k}", None) for n, k in ((3, ""), (15, ""), (3, "hand"))]
MORE += [("prior_perm_lb", dict(PRIOR="scribe", SITE=t, NPERM="2000", SEED=str(i)), f"_scratch/prior_perm_scribe_{t}_{i}", None) for t in ("KN", "PY") for i in range(1, 6)]   # argument 'more': the amendment
def one(x):
    arm, (script, env, out, stored) = x; w = f"{W}/{arm}_{out.split(chr(47))[-1]}"; AA.make_work(w); p = f"{w}/data/{out}.json"
    if os.path.exists(p): os.remove(p)
    e = {k: v for k, v in os.environ.items() if k not in ("NORELIG", "GOLDSET")}; e.update(env, ATLAS_ROOT=w, PYTHONHASHSEED="0"); t = time.time()
    if arm == "without": e["NORELIG"] = "1"
    r = subprocess.run([sys.executable, "-I", f"{w}/analysis/co/{script}.py"], env=e, cwd=w, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if r.returncode or not os.path.exists(p): raise SystemExit(f"{arm} {out}: {r.stderr[-800:]}")
    print(f"{arm} {out} {time.time() - t:.0f} s", flush=True); return (arm, out), json.load(open(p))
if __name__ == "__main__":
    if "dry" in sys.argv: print(len(RUNS), "runs, two arms"); sys.exit()
    if "more" in sys.argv:
        with ThreadPoolExecutor(6) as ex: R = dict(ex.map(one, [("without", r) for r in MORE] + [("with", r) for r in MORE if r[0] == "fg_anchor_em_lb"]))
        z = json.load(open(ROOT + "/data/z338_result.json")); z["anchors"] = {f"{a} {o}": {t: {m: v["results"][t]["anchors only"][m] for m in ("balanced",)} for t in v["results"]} for (a, o), v in R.items() if o.startswith("anchor")}
        z["hands_shuffled"] = {t: dict(draws=sum(v["nperm"] for (a, o), v in R.items() if f"_{t}_" in o), reach=sum(v["ge"] for (a, o), v in R.items() if f"_{t}_" in o), gain=[v["observed_gain"] for (a, o), v in R.items() if f"_{t}_" in o][0]) for t in ("KN", "PY")}
        json.dump(z, open(ROOT + "/data/z338_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps({k: z[k] for k in ("anchors", "hands_shuffled")}, indent=1)); sys.exit()
    with ThreadPoolExecutor(4) as ex: R = dict(ex.map(one, [(a, r) for r in RUNS for a in ("with", "without")]))
    same = {}
    for _, _, out, stored in RUNS:
        if stored: same[out] = R[("with", out)] == json.load(open(f"{ROOT}/data/{stored}.json"))
        json.dump(R[("without", out)], open(f"{ROOT}/data/z338_{out}.json", "w"), indent=1, ensure_ascii=False)
    json.dump(dict(test="Z338", plain_run_reproduces=same, with_=dict((o, v) for (a, o), v in R.items() if a == "with" and o.startswith("thin"))), open(ROOT + "/data/z338_result.json", "w"), indent=1, ensure_ascii=False); print(same)
