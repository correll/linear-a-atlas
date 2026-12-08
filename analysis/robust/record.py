"""Record one robustness check for a finding in data/robustness.json.
verdict: holds | weakens | fails | n/a ; detail: one plain sentence with the numbers."""
import json, os, datetime
P = "/home/claude/linear-a-atlas/data/robustness.json"
def record(fid, check, verdict, detail, script=""):
    R = json.load(open(P)) if os.path.exists(P) else {}
    L = R.setdefault(fid, [])
    L[:] = [x for x in L if x["check"] != check]
    L.append(dict(check=check, verdict=verdict, detail=detail, script=script, date=str(datetime.date(2026, 12, 7))))
    json.dump(R, open(P, "w"), indent=1, ensure_ascii=False)
    print(f"[{fid}] {check}: {verdict} — {detail}")
