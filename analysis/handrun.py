"""The paper's stored results that one script writes under several settings: for each file, the command it was made with.
Reruns them in a fresh scratch copy and compares every stored value; nothing in the repository is written.
Usage, from the repository root (about 5 minutes):  ATLAS_ROOT=$PWD ~/venv/bin/python -I analysis/handrun.py <new scratch directory>"""
import os, sys, json, subprocess, time
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# file -> (script under analysis/, settings); keys of the stored file that the script does not write are listed in EXTRA
RUN = {"pu_persons": ("co/pu_persons.py", {}), "pu_persons_clean": ("co/pu_persons.py", {"CONTAM": "0"}), "pu_persons_curve": ("co/pu_persons.py", {"CURVE": "1"}), "w2_pu_handkey": ("co/pu_persons.py", {"HANDONLY": "1"}),
       "u5_weak_nonperson": ("co/u5_weak_nonperson.py", {}), "w3_u5_handkey": ("co/u5_weak_nonperson.py", {"HANDONLY": "1"}), "u7_htlike_lb": ("co/u5_weak_nonperson.py", {"HTLIKE": "1"}),
       "fg_anchor_la_nolen": ("co/fg_anchor_la.py", {"NOLEN": "1"}), "people_counts_handkey": ("co/people_counts.py", {"HANDONLY": "1"}), "scribe_commodity_faces": ("scribe_commodity_faces.py", {}),
       "z316_all_targets": ("co/z316.py", {"Z316_ALL": "1", "Z316_OUT": "{work}/data/z316_all_targets.json"}), "z341_result": ("co/z341.py", {})}
OUTF = {"pu_persons_clean", "pu_persons_curve", "w2_pu_handkey", "w3_u5_handkey", "u7_htlike_lb", "fg_anchor_la_nolen"}
EXTRA = {"pu_persons_clean": {"note"}}
CONTEXT = {"posterior_now", "kind_now"}   # people_counts: what the ledger said when the file was written; read by nothing
def diff(a, b, p=""):
    """Values of the stored file a that the rerun b does not give (keys only the rerun has are not counted: scripts gained outputs)."""
    if isinstance(a, dict) and isinstance(b, dict): return [x for k in a if k not in CONTEXT for x in (diff(a[k], b[k], p + "/" + k) if k in b else [p + "/" + k + " not written"])]
    return [] if a == b else [f"{p}: {str(a)[:60]} -> {str(b)[:60]}"]
if __name__ == "__main__":
    sys.path.insert(0, ROOT + "/analysis"); import add_artifact as A
    work = sys.argv[1]; A.make_work(work); bad = 0
    for f, (script, env) in RUN.items():
        t = time.time(); e = dict(os.environ, ATLAS_ROOT=work, **{k: v.replace("{work}", work) for k, v in env.items()}, **({"OUTF": f} if f in OUTF else {}))
        r = subprocess.run([sys.executable, "-I", f"{work}/analysis/{script}"], cwd=work, env=e, stdin=subprocess.DEVNULL, capture_output=True, text=True); p = f"{work}/data/{f}.json"
        if r.returncode or os.path.getmtime(p) < t - 1: d = ["the script failed or wrote nothing: " + r.stderr[-200:]]
        else: d = [x for x in diff(json.load(open(f"{ROOT}/data/{f}.json")), json.load(open(p))) if x not in {f"/{k} not written" for k in EXTRA.get(f, ())}]
        bad += bool(d); print(f"{f}: {'every stored value reproduced' if not d else 'DIFFERS ' + '; '.join(d[:6])} ({time.time() - t:.0f} s)", flush=True)
    print(f"{len(RUN) - bad} of {len(RUN)} reproduce"); sys.exit(bool(bad))
