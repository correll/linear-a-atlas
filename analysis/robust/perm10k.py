"""Ledger of permutation tests re-run at 10,000 (or more) permutations: data/perm10k.json.
log(finding, label, old_p, new_p, nperm, script, note='')"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, os, datetime
P = ROOT + "/data/perm10k.json"
def log(finding, label, old_p, new_p, nperm, script, note=""):
    L = json.load(open(P)) if os.path.exists(P) else []
    L = [x for x in L if not (x["finding"] == finding and x["label"] == label)]
    L.append(dict(finding=finding, label=label, old_p=old_p, new_p=new_p, nperm=nperm, script=script, note=note,
                  date=datetime.date.today().isoformat()))
    json.dump(L, open(P, "w"), indent=1, ensure_ascii=False)
    print(f"[{finding}] {label}: p {old_p} -> {new_p} ({nperm})")
