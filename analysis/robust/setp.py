"""Change text in one 'numbers' row of a finding (data/findings.json and its source file in analysis/findings/),
and log the p-value change in data/perm10k.json. Usage: setp(fid, label_prefix, old_text, new_text, old_p, new_p, nperm, script)"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, glob, sys
sys.path.insert(0, ROOT + "/analysis/robust"); from perm10k import log
ROOT = ROOT + "/"
def _apply(F, fid, lab, old, new):
    n_hit = 0
    for f in F:
        if f["id"] != fid: continue
        for n in f.get("numbers", []):
            if n["label"].startswith(lab):
                for k in ("observed", "control"):
                    if old in str(n.get(k, "")): n[k] = n[k].replace(old, new); n_hit += 1
    return n_hit
def setp(fid, lab, old, new, old_p=None, new_p=None, nperm=10000, script=""):
    F = json.load(open(ROOT + "data/findings.json")); h = _apply(F, fid, lab, old, new)
    if not h: raise SystemExit(f"no match: {fid} / {lab} / {old}")
    json.dump(F, open(ROOT + "data/findings.json", "w"), indent=1, ensure_ascii=False)
    for fn in glob.glob(ROOT + "analysis/findings/*.json"):
        L = json.load(open(fn))
        if isinstance(L, list) and any(x.get("id") == fid for x in L):
            _apply(L, fid, lab, old, new); json.dump(L, open(fn, "w"), indent=1, ensure_ascii=False)
    if new_p is not None: log(fid, lab, old_p, new_p, nperm, script)
