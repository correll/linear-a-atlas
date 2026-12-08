"""Record one robustness check for a finding in data/robustness.json.
verdict: holds | weakens | fails | n/a ; detail: one plain sentence with the numbers."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, os, datetime
P = ROOT + "/data/robustness.json"
def record(fid, check, verdict, detail, script=""):
    R = json.load(open(P)) if os.path.exists(P) else {}
    L = R.setdefault(fid, [])
    L[:] = [x for x in L if x["check"] != check]
    L.append(dict(check=check, verdict=verdict, detail=detail, script=script, date=str(datetime.date.today())))
    json.dump(R, open(P, "w"), indent=1, ensure_ascii=False)
    print(f"[{fid}] {check}: {verdict} — {detail}")
