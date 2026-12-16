"""Z324 (key data/z324_key.json): does the ledger depend on the random seed of the usage ensemble? Runs only in a scratch
copy (ATLAS_ROOT must not be the repository: it overwrites the ensemble and the ledger). Arguments: first and last seed, or
'limit' for the run of 100,000 fits. Each run is written to <ATLAS_ROOT>/z324_<seed>.json; 'summary' joins them."""
import os, sys, json, subprocess, glob, collections
ROOT = os.environ["ATLAS_ROOT"]; assert not os.path.exists(ROOT + "/.git"), "scratch copy only"
J = lambda p: json.load(open(p)); PY = [sys.executable] + ([] if os.environ.get("ATLAS_ADD") or os.environ.get("ATLAS_DROP") else ["-I"])   # -I would drop a changed corpus
def run(name, seed, fits):
    E = dict(os.environ, NOLEN="1", ENSSEED=str(seed), ENSFITS=str(fits)); subprocess.run(PY + [ROOT + "/analysis/kind_ensemble.py"], env=E, check=True, capture_output=True)
    E = dict(os.environ); last = None
    for n in range(8):
        for s, x in (("evidence", {}), ("second_evidence", {"HANDONLY": "1"}), ("frequency_prior", {}), ("people_counts", {}), ("evidence", {})): subprocess.run(PY + [f"{ROOT}/analysis/co/{s}.py"], env=dict(E, **x), check=True, capture_output=True)   # add_artifact's loop
        now = open(ROOT + "/data/evidence.json").read()
        if now == last: break
        last = now
    else: raise SystemExit("no fixed point")
    e = J(ROOT + "/data/evidence.json"); L = e["ledger"]
    json.dump(dict(seed=seed, fits=fits, passes=n + 1, at80={w: x["label"] for w, x in L.items() if x["label_p"] >= .8}, p={w: x["label_p"] for w, x in L.items()},
                   shares={r["word"]: [r["kind"], r["value"], r["hit_rate"]] for r in e["rows"] if r["factor"] == "usage"}), open(f"{ROOT}/z324_{name}.json", "w"), ensure_ascii=False)
    print(name, e["summary"]["something_at_80"], flush=True)
a = sys.argv[1:]
if a[0] == "limit": run("limit", 324, 100000)
elif a[0] == "many":   # added after the run: is the ledger free of the seed at 100,000 fits? ten other seeds against the stored ledger
    L0 = J(ROOT + "/data/evidence.json")["ledger"]; mv = []
    for s in range(401, 411):
        run(f"many{s}", s, 100000); x = J(f"{ROOT}/z324_many{s}.json"); mv.append(dict(seed=s, at80=len(x["at80"]), other_probability=sorted(w for w in L0 if x["p"].get(w) != L0[w]["label_p"]), enters_or_leaves=sorted(w for w in L0 if (x["p"].get(w, 0) >= .8) != (L0[w]["label_p"] >= .8)), relabelled=sorted(w for w in x["at80"] if x["at80"][w] != L0[w]["label"]), largest_change=round(max(abs(x["p"].get(w, 0) - L0[w]["label_p"]) for w in L0), 3)))
    z = J(ROOT + "/data/z324_result.json"); z["ten_seeds_at_100000_fits"] = dict(note="added after the registered run, on the ledger with the rates of Z325", runs=mv); json.dump(z, open(ROOT + "/data/z324_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(mv, ensure_ascii=False))
elif a[0] == "summary":
    base = J(ROOT + "/z324_1.json"); S = [J(f"{ROOT}/z324_{s}.json") for s in range(2, 22)]; lim = J(ROOT + "/z324_limit.json"); mv = collections.defaultdict(lambda: [0, 0, 0])
    for x in S:
        for w in set(base["at80"]) - set(x["at80"]): mv[w][0] += 1
        for w in set(x["at80"]) - set(base["at80"]): mv[w][1] += 1
        for w in set(x["at80"]) & set(base["at80"]): mv[w][2] += x["at80"][w] != base["at80"][w]
    mv = {w: dict(leaves=a, enters=b, relabelled=c, share_in_limit=lim["shares"].get(w), p_in_limit=lim["p"].get(w), p_seed1=base["p"].get(w)) for w, (a, b, c) in sorted(mv.items()) if a + b + c}
    n = [len(x["at80"]) for x in S]
    out = dict(test="Z324", seeds=20, at80_seed1=len(base["at80"]), at80_min=min(n), at80_max=max(n), at80=n, words_moving=mv, in_every_seed=len(set(base["at80"]).intersection(*[set(x["at80"]) for x in S])),
               at80_limit=len(lim["at80"]), limit_leaves=sorted(set(base["at80"]) - set(lim["at80"])), limit_enters=sorted(set(lim["at80"]) - set(base["at80"])),
               limit_relabelled=sorted(w for w in set(lim["at80"]) & set(base["at80"]) if lim["at80"][w] != base["at80"][w]), depends_on_seed=bool(mv))
    json.dump(out, open(ROOT + "/data/z324_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, ensure_ascii=False))
else:
    for s in range(int(a[0]), int(a[1]) + 1): run(str(s), s, 2000)
