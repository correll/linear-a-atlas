"""Which stored results were computed on the Linear A ledger, and do they still hold on the ledger as it is now?
Reruns each of them in a fresh scratch copy and compares the file it writes with the stored one. Nothing in the repository
is changed except, with --stamp, data/ledger_stamp.json: a fingerprint of the ledger for which all of them were reproduced.
paper/check_paper.py compares that fingerprint with the present ledger, so a result left behind by a later ledger fails
the build. Usage, from the repository root (about 20 minutes with the two slow ones; run in the background):
  ATLAS_ROOT=$PWD ~/venv/bin/python -I analysis/ledger_dependents.py <new scratch directory> [--fast] [--stamp]
A file that differs is left in the scratch copy; read the difference before copying it. --fast leaves the slow ones out
and cannot be combined with --stamp. Results of tests on Linear B that use the ledger's rates (RATES below) are not rerun:
the fingerprint of the rates is stored beside that of the ledger, and a change of rates names them as due."""
import os, sys, json, hashlib, subprocess, time
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAST = [("co/strongest_clue.py", [], ["strongest_clue"]), ("co/clue_mix.py", [], ["clue_mix"]), ("co/voi_anchors.py", [], ["voi_anchors"]), ("co/language_test.py", [], ["language_test"]), ("co/z355.py", [], ["z355_result"]), ("co/z356.py", ["run"], ["z356_result"]), ("co/z328.py", ["A"], ["z328_result"]), ("co/z328.py", ["B"], ["z328b_result"]),
        ("co/z332_la.py", [], ["z332_la"]), ("co/ledger_sensitivity.py", [], ["layout_clue_sensitivity", "unit_rate_sensitivity", "z314_result"]), ("co/z336_la.py", ["{work}_block"], ["z336_la"]), ("co/lexicon_matches.py", [], ["lexicon_matches"]), ("co/z365.py", [], ["z365_result"]), ("co/z365_ledger.py", [], ["z365_ledger"]), ("co/z366_ledger.py", [], ["z366_ledger"]), ("co/z382.py", [], ["z382_result"]), ("co/forms_all.py", [], ["forms_all"]),
        ("net/specialisation.py", [], ["specialisation"])]   # its comparison of names and terms takes the labels of the ledger
SETTINGS = {"net/specialisation.py": {"DRAWS": "1000"}}
SLOW = [("co/z327.py", [], ["z327_result"]), ("co/z324.py", ["many"], ["z324_result"])]   # z324 last: it leaves the scratch ledger changed
RATES = ["z331_result", "z332_result", "z333_result", "z334_result", "z381_result", "z335_result", "z336_result", "z337_result"]
def digest(x): return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
def fingerprint(root=ROOT):
    e = json.load(open(root + "/data/evidence.json"))
    return dict(ledger=digest({w: [x["label"], x["label_p"]] for w, x in e["ledger"].items()}), rows=digest(sorted([r["word"], r["factor"], r["kind"], str(r["value"]), r["hit_rate"]] for r in e["rows"])),
                rates=digest(sorted({(r["factor"], str(r["value"]), r["hit_rate"]) for r in e["rows"]})))
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; fast, stamp = "--fast" in sys.argv, "--stamp" in sys.argv
    assert len(a) == 1 and not os.path.exists(a[0] + "/data"), "give one new scratch directory"; assert not (fast and stamp), "--stamp needs the slow ones too"
    work = os.path.abspath(a[0]); sys.path.insert(0, ROOT + "/analysis"); import add_artifact as AA
    AA.make_work(work); before = fingerprint(); bad = []; done = []
    for script, args, files in FAST + ([] if fast else SLOW):
        t = time.time(); r = subprocess.run([sys.executable, "-I", f"{work}/analysis/{script}"] + [x.format(work=work) for x in args], env=dict(os.environ, ATLAS_ROOT=work, PYTHONHASHSEED="0", **SETTINGS.get(script, {})), stdin=subprocess.DEVNULL, capture_output=True, text=True, cwd=work)
        for f in files:
            p = f"{work}/data/{f}.json"
            if r.returncode: s = "FAILED: " + (r.stderr.strip().split("\n") or [""])[-1][:200]
            elif os.path.getmtime(p) < t - 1: s = "NOT WRITTEN"
            else: s = "same" if json.load(open(p)) == json.load(open(f"{ROOT}/data/{f}.json")) else "DIFFERS"
            done.append(f); bad += [f] if s != "same" else []; print(f"{s:8s} {f}  ({time.time() - t:.0f} s)", flush=True)
    print(f"{len(done) - len(bad)} of {len(done)} reproduced on the present ledger" + (": see " + ", ".join(bad) if bad else ""))
    if stamp and not bad:
        assert fingerprint() == before, "the ledger changed during the run"
        json.dump(dict(note="fingerprint of the ledger on which every result below was reproduced (analysis/ledger_dependents.py)", **before, reproduced=done, linear_b_tests_with_these_rates=RATES), open(ROOT + "/data/ledger_stamp.json", "w"), indent=1); print("stamp written")
    sys.exit(bool(bad))
