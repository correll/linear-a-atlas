"""Plan P15 G19: stability of the Linear A non-name words. Reruns co/fg_anchor_la.py (FAST mode) with each anchor left
out in turn and with 10% of anchors given a wrong class (10 seeds); for each of the 13 calibrated non-names
(data/fg_calibrated_la.json) counts the runs in which it stays a non-name (transaction or place class). Writes data/fg_stability_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, subprocess, sys, collections
NN = json.load(open(ROOT + "/data/fg_calibrated_la.json"))["non_names_ge_0_8"]
ANC = sorted(json.load(open(ROOT + "/data/fg_anchor_la.json"))["anchor_words"])
runs = [("drop", a) for a in ANC] + [("relabel", str(s)) for s in range(1, 11)]
keep = collections.Counter(); n = 0
for kind, v in runs:
    env = dict(_os.environ, FAST="1", OUTF="_scratch/fga_stab"); env["ANCHOR_DROP" if kind == "drop" else "RELABEL"] = v
    subprocess.run([sys.executable, ROOT + "/analysis/co/fg_anchor_la.py"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    W = json.load(open(ROOT + "/data/_scratch/fga_stab.json"))["words"]; n += 1
    for w in NN:
        if W.get(w, {}).get("cls") in ("transaction", "place"): keep[w] += 1   # non-name kept (a wrongly labelled KU-RO turns the non-name class into "place")
out = dict(runs=n, drop_runs=len(ANC), relabel_runs=10, kept={w: f"{keep[w]}/{n}" for w in NN}, robust=[w for w in NN if keep[w] == n])
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/fg_stability_la.json", "w"), indent=1, ensure_ascii=False)
