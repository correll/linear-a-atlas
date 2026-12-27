"""Check a finding before it is handed in. Usage: python analysis/check_contribution.py analysis/findings/<id>.json
Looks at form only: required fields, files that exist, a control beside the numbers, and whether the rule of the test (key) was committed
before the first version of its result. It cannot tell whether a finding is right. Ends with status 1 if something must be fixed."""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEED = ("id", "area", "status", "added", "title", "claim", "numbers", "key", "data", "script", "prior_work", "sources", "caveat", "by")
def commits(path):
    r = subprocess.run(["git", "log", "--reverse", "--topo-order", "--format=%H", "--", path], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.split()
def before(a, b):
    return a != b and subprocess.run(["git", "merge-base", "--is-ancestor", a, b], cwd=ROOT, capture_output=True).returncode == 0
def check(f, known):
    bad, note = [], []
    for k in NEED:
        if not f.get(k): bad.append(f"field '{k}' is missing or empty")
    if bad: return bad, note
    if not re.fullmatch(r"[a-z0-9_]+", f["id"]): bad.append("id: small letters, digits and _ only")
    if f["id"] in known: note.append(f"id '{f['id']}' exists already: this would replace that finding")
    if f["status"] not in ("holds", "against", "open", "correction"): bad.append("status must be holds, against, open or correction")
    if not any(n.get("control") and n.get("observed") not in (None, "") for n in f["numbers"]): bad.append("no number has a control beside it")
    if "linear b" not in json.dumps(f).lower() and "cypriot" not in json.dumps(f).lower(): note.append("no test on a script with a known answer is mentioned")
    result = [d if d.startswith("data/") else f"data/{d}.json" for d in f["data"]]
    for p in [f["key"], f["script"], *result]:
        if not os.path.exists(os.path.join(ROOT, p)): bad.append(f"file not found: {p}")
        elif not commits(p): bad.append(f"not committed yet: {p}")
    if not bad:
        k = commits(f["key"])
        for p in result:
            if p != f["key"] and not before(k[0], commits(p)[0]): bad.append(f"the rule {f['key']} was not committed before the result {p}: call it a lead and say so in the claim")
        if len(k) > 1: note.append(f"the rule was changed {len(k) - 1} time(s) after its first commit: say why")
    return bad, note
if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    known = {x["id"] for x in json.load(open(os.path.join(ROOT, "data/findings.json")))}; fail = False
    for path in sys.argv[1:]:
        fs = json.load(open(path)); fs = fs if isinstance(fs, list) else [fs]
        for f in fs:
            bad, note = check(f, known); fail |= bool(bad)
            print(f"{path} [{f.get('id')}]: " + ("fix these" if bad else "form is complete"))
            for x in bad: print("  FIX  ", x)
            for x in note: print("  note ", x)
    sys.exit(fail)
