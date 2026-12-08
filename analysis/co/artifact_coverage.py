"""Plan P4, the owner's per-artifact metric in its plainest form: how much of each artifact do we understand at the
level of kinds? For every artifact with 4+ words (faces of a tablet merged): the share of its words whose kind the
evidence store gives at 80%+ ('read'), at 50-80% ('guessed'), or not at all. Global score = power mean with exponent
-2 over artifacts of (0.05 + share read), so artifacts that stay dark pull it down hard; also the plain mean, the
number of artifacts fully dark, and the list of the darkest. Writes data/artifact_coverage.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re
import numpy as np, aegean
if __name__ == "__main__":
    led = json.load(open(ROOT + "/data/evidence.json"))["ledger"]; O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
    A = collections.defaultdict(list); meta = {}
    for d in aegean.load("lineara"):
        a = re.sub(r"[a-e]$", "", d.id.split("+")[0]); meta[a] = (d.meta.site, O.get(d.id, {}).get("group"))
        A[a] += [t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text]
    rows = []
    for a, W in A.items():
        if len(W) < 4: continue
        rd = sum(1 for w in W if led.get(w, {}).get("posterior", 0) >= .8); gs = sum(1 for w in W if .5 <= led.get(w, {}).get("posterior", 0) < .8)
        rows.append(dict(artifact=a, site=meta[a][0], group=meta[a][1], words=len(W), read=round(rd / len(W), 3), guessed=round(gs / len(W), 3), dark=round(1 - (rd + gs) / len(W), 3)))
    r = np.array([x["read"] for x in rows]); g = {}
    for grp in sorted({x["group"] or "?" for x in rows}):
        v = np.array([x["read"] for x in rows if (x["group"] or "?") == grp]); g[grp] = dict(artifacts=len(v), mean_read=round(float(v.mean()), 3), none_read=int((v == 0).sum()))
    out = dict(artifacts=len(rows), mean_read=round(float(r.mean()), 3), power_mean_m2=round(float(np.mean((0.05 + r) ** -2) ** -0.5 - 0.05), 3),
               none_read=int((r == 0).sum()), half_or_more_read=int((r >= .5).sum()), by_group=g,
               darkest=[x for x in sorted(rows, key=lambda x: (x["read"], -x["words"]))[:15]], best=[x for x in sorted(rows, key=lambda x: -x["read"])[:10]], rows=rows)
    print({k: v for k, v in out.items() if k not in ("rows", "darkest", "best")})
    print("darkest", [(x["artifact"], x["words"], x["group"]) for x in out["darkest"][:10]]); print("best", [(x["artifact"], x["words"], x["read"]) for x in out["best"][:8]])
    json.dump(out, open(ROOT + "/data/artifact_coverage.json", "w"), indent=1, ensure_ascii=False)
