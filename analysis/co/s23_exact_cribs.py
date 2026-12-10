"""Plan P24 S23 (pre-registered 07:25Z): anchors = only crib persons with an EXACT Linear B spelling match
(data/name_cribs.json sections '| exact'); the 21 found by looser rules are dropped. NOLEN, CANDPLACES, STRATLEN, POOLNP,
TOPNP 229; S16 (cross-site) and S18b (numbers of 10+). Passes if both p < 0.05. Writes data/s23_exact_cribs.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, subprocess, sys
d = json.load(open(ROOT + "/data/name_cribs.json"))
anc = [w for w, c in json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"].items() if c == "person"]
rule = collections.defaultdict(set)
for k, v in d.items():
    if isinstance(v, dict):
        for p in v.get("pairs", []): rule[p[0]].add(k.split("| ")[1])
exact = [w for w in anc if "exact" in rule[w]]; loose = [w for w in anc if "exact" not in rule[w]]
env = dict(_os.environ, NOLEN="1", CANDPLACES="1", STRATLEN="1", POOLNP="1", TOPNP=_os.environ.get("TOPNP", "229"), ANCHOR_DROP=",".join(loose), OUTF="_scratch/_s23")
subprocess.run([sys.executable, ROOT + "/analysis/co/fg_anchor_la.py"], env=env, stdout=subprocess.DEVNULL, check=True)
m = json.load(open(ROOT + "/data/_scratch/_s23.json"))
subprocess.run([sys.executable, ROOT + "/analysis/co/s12_numbers_la.py"], env=dict(_os.environ, MODEL="_scratch/_s23", OUTF="_scratch/_s23n"), stdout=subprocess.DEVNULL, check=True)
n = json.load(open(ROOT + "/data/_scratch/_s23n.json"))
out = dict(exact_anchors=exact, dropped=loose, loo=m["loo"], crosssite=m["crosssite_check"]["stratified_test"],
           numbers=dict(difference=n["difference"], p=n["p"], share_10plus_nonperson=n["share_10plus_nonperson"], share_10plus_person=n["share_10plus_person"]))
out["passes"] = bool(out["crosssite"]["p"] < 0.05 and out["numbers"]["p"] < 0.05)
print(json.dumps(out, indent=1, ensure_ascii=False)); json.dump(out, open(ROOT + "/data/s23_exact_cribs.json", "w"), indent=1, ensure_ascii=False)
