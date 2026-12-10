"""Plan P24 S22 (pre-registered 07:25Z): the unpruned model (all 27 crib persons; NOLEN, CANDPLACES, STRATLEN, POOLNP) with
the TOPNP least person-like words called non-person, at TOPNP 100, 229, 400: S16 cross-site difference and p (10,000
shuffles within length x document-count strata) and S18b share-of-10+ difference and p. Passes if both p < 0.05 at 229
and both differences positive at 100 and 400. Writes data/s22_reference.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, subprocess, sys
out = {}
for k in (100, 229, 400):
    env = dict(_os.environ, NOLEN="1", CANDPLACES="1", STRATLEN="1", POOLNP="1", TOPNP=str(k), OUTF="_scratch/_s22"); env.pop("ANCHOR_DROP", None)
    subprocess.run([sys.executable, ROOT + "/analysis/co/fg_anchor_la.py"], env=env, stdout=subprocess.DEVNULL, check=True)
    m = json.load(open(ROOT + "/data/_scratch/_s22.json"))
    subprocess.run([sys.executable, ROOT + "/analysis/co/s12_numbers_la.py"], env=dict(_os.environ, MODEL="_scratch/_s22", OUTF="_scratch/_s22n"), stdout=subprocess.DEVNULL, check=True)
    n = json.load(open(ROOT + "/data/_scratch/_s22n.json"))
    out[str(k)] = dict(crosssite=m["crosssite_check"]["stratified_test"], crosssite_shares={c: v for c, v in m["crosssite_check"].items() if c != "stratified_test"},
                       numbers=dict(difference=n["difference"], p=n["p"], share_10plus_nonperson=n["share_10plus_nonperson"], share_10plus_person=n["share_10plus_person"]),
                       non_person_examples=[w for w, r in m["words"].items() if r["cls"] == "transaction"][:40])
    print(k, out[str(k)]["crosssite"], out[str(k)]["numbers"], flush=True)
r = out["229"]
out["passes"] = bool(r["crosssite"]["p"] < 0.05 and r["numbers"]["p"] < 0.05 and all(out[k]["crosssite"]["difference"] > 0 and out[k]["numbers"]["difference"] > 0 for k in ("100", "400")))
print("passes", out["passes"]); json.dump(out, open(ROOT + "/data/s22_reference.json", "w"), indent=1, ensure_ascii=False)
