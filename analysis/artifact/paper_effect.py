"""What does a changed corpus change in the paper? Called by analysis/add_artifact.py --paper, after the ledger has been
replayed in the scratch copy. Recounts there every stored Linear A result that paper/paper.tex prints, then lets
paper/make_numbers.py compare all numbers of the paper with the printed ones. Nothing in the repository is written.
A sentence whose claim no longer fits is found in two ways: make_numbers.py asserts what the sentences claim, so a failed
assertion is reported as a claim to rewrite, and the remaining numbers are still formed and compared."""
import os, re, sys, json, subprocess, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ledger_dependents import FAST, SLOW, SETTINGS
# (script under analysis/, arguments, settings the stored file was made with, files written)
FIRST = ("net/goods_by_hand.py", [], {}, ["goods_by_hand"])   # artifact/questions.py reads it
CORPUS = [("net/specialisation.py", [], SETTINGS["net/specialisation.py"], ["specialisation"]), ("net/scribe_seal_khania.py", [], {}, ["scribe_seal"]), ("net/channel_ablation.py", [], {}, ["channel_ablation"]), ("net/z345.py", [], {}, ["z345_result"]), ("co/z355.py", [], {}, ["z355_result"]), ("co/z346.py", [], {}, ["z346_result"]), ("co/z347.py", [], {}, ["z347_result"]), ("co/z349.py", [], {}, ["z349_result"]), ("co/z350.py", [], {}, ["z350_result"]), ("co/z344.py", [], {"NORELIG": "1"}, ["z344_result"]),
          ("co/factor_graph_la.py", [], {"GOLDSET": "wide", "LGFROM": "inferred", "ROUNDS": "0", "NORELIG": "1", "NOTIES": "1"}, ["factor_graph_la"]), ("co/pu_persons.py", [], {}, ["pu_persons"]),
          ("co/u5_weak_nonperson.py", [], {}, ["u5_weak_nonperson"]), ("artifact/questions.py", ["--jackknife"], {}, ["questions_jackknife"]), ("co/z255.py", [], {}, ["z255_result"]),
          ("co/fg_anchor_la.py", [], {"NOLEN": "1", "OUTF": "fg_anchor_la_nolen"}, ["fg_anchor_la_nolen"]), ("scribe_commodity_faces.py", [], {}, ["scribe_commodity_faces"]), ("co/z373.py", [], {}, ["z373_result"]), ("co/z255_ties.py", [], {}, ["z255_ties"])]
NESTED = {"co/z356.py"}   # a replay itself: run inside another replay it would not see the object left out there
RENAME = {"factor_graph_la": "z380_la"}   # the paper reads the run without the answer key's religious words and without the ties (Z380)
NOT = {"z309": "the replay of 40 sampled tablets", "z309_parts": "the replay of 40 sampled tablets", "z356": "the documents outside GORILA and their control", "z357": "the documents outside GORILA and their control", "z358": "the ledger with known words left out", "z358_parts": "the ledger with known words left out", "artifact_updates/": "the worked examples of Section 5",
       "z331": "tests on Linear B cut to the size of Linear A", "z332": "", "z337": "", "answerability": "", "z324": "the ten-seed check (--full)", "z348": "the check of the attributions from drawings", "z351": "the rate of a name match with Knossos, measured once on the closed corpus", "z352": "", "z353": "", "z354": "", "z364": "", "z366_result": "", "z366_shifts": "", "z367": "", "z368": "", "z369": "", "z370": "", "few_anchors_lb": "", "section32_check": "", "z371": "", "replay_time": "", "z374": "", "z375": "", "z376": "", "z377": "", "z378": "", "z379": "", "z380": "", "z380_wide": "", "z380_hand": "", "z380_interval": "", "z381": "", "z372": "the size of Linear A only, as in the questions about whole archives"}

def recount(work, env, full=False):
    """Run the producers in the scratch copy; returns {file: 'ok' or the reason it could not be recounted}."""
    out = {}
    def one(x):
        script, args, extra, files = x; t = time.time()
        r = subprocess.run([sys.executable, f"{work}/analysis/{script}"] + [a.format(work=work) for a in args], cwd=work, env=dict(env, **extra), stdin=subprocess.DEVNULL, capture_output=True, text=True)
        why = (r.stderr.strip().split("\n") or [""])[-1][:200] if r.returncode else ""
        return {f: "ok" if not r.returncode and os.path.getmtime(f"{work}/data/{f}.json") > t - 1 else "failed: " + why for f in files}
    out.update(one(FIRST))
    with ThreadPoolExecutor(4) as ex:
        for d in ex.map(one, CORPUS): out.update(d)
    for a, b in RENAME.items():
        if out.get(a) == "ok": os.replace(f"{work}/data/{a}.json", f"{work}/data/{b}.json")
    for script, args, files in [x for x in FAST if x[0] not in SETTINGS and x[0] not in NESTED] + (SLOW if full else SLOW[:1]):   # one after the other: they share the scratch ledger
        args = [a.replace("{work}_block", "{work}_block_" + str(time.time_ns())) for a in args]; out.update(one((script, args, {}, files)))
    return out

RUNNER = """import ast, sys, json, os
p = sys.argv[1]; sys.argv = [p, '--check']; src = open(p).read(); tree = ast.parse(src); BAD = []
def wrap(body):
    out = []
    for x in body:
        if isinstance(x, (ast.If, ast.For, ast.With)):
            x.body = wrap(x.body); x.orelse = wrap(x.orelse) if getattr(x, 'orelse', None) else []
        if isinstance(x, (ast.Import, ast.ImportFrom, ast.FunctionDef)): out.append(x); continue
        h = ast.parse('try: pass\\nexcept Exception as _e: _BAD.append([%d, %r, type(_e).__name__, str(_e)[:80]])' % (x.lineno, (ast.get_source_segment(src, x) or '')[:110])).body[0]
        h.body = [x]; out.append(h)
    return out
tree.body = wrap(tree.body); ast.fix_missing_locations(tree); g = dict(__name__='x', __file__=p, _BAD=BAD)
import io, contextlib; buf = io.StringIO()
with contextlib.redirect_stdout(buf): exec(compile(tree, p, 'exec'), g)
import re; old = re.findall(r'newcommand\\{\\\\(\\w+)\\}', open(os.environ['ATLAS_ROOT'] + '/paper/numbers.tex').read())
print(json.dumps(dict(n=len(old), names=old, bad=BAD, out=buf.getvalue(), gone=[k for k in old if k not in g['M']])))
"""
def numbers(work, env):
    """Runs paper/make_numbers.py --check statement by statement, so that one failure does not hide the rest. Returns (numbers
    that differ from the printed ones, claims that no longer hold, numbers that cannot be formed, count of all numbers)."""
    r = subprocess.run([sys.executable, "-c", RUNNER, f"{work}/paper/make_numbers.py"], cwd=work, env=env, capture_output=True, text=True)
    if r.returncode: raise SystemExit("the numbers of the paper could not be formed: " + r.stderr[-800:])
    d = json.loads(r.stdout.strip().split("\n")[-1]); mv = [list(m) for m in re.findall(r"^  (\w+): (.*?) -> (.*?)   \((.*?)\)$", d["out"], re.M)]
    return mv, [f"{src} (paper/make_numbers.py:{ln})" for ln, src, kind, msg in d["bad"] if kind == "AssertionError"], d["gone"], d["names"], [b for b in d["bad"] if b[2] != "AssertionError"]

def effect(work, env, full=False):
    keep = {f: open(f"{work}/data/{f}.json", "rb").read() for f in {f for x in [FIRST] + CORPUS + FAST + SLOW for f in x[3 if len(x) == 4 else 2]} | set(RENAME.values()) | {"evidence"}}
    st = recount(work, env, full); mv, claims, gone, names, err = numbers(work, env)
    for f, b in keep.items(): open(f"{work}/data/{f}.json", "wb").write(b)   # the next replay must not compare with this corpus
    return dict(errors=err, numbers_in_paper=len(names), names=sorted(names), moved=[dict(name=a, printed=b, now=c, source=s) for a, b, c, s in mv], claims_to_rewrite=claims, cannot_be_formed=gone, not_recounted_because_failed={k: v for k, v in st.items() if v != "ok"},
                left_as_printed=sorted({v for k, v in NOT.items() if v and not (full and k == "z324")}))

def show(p, what):
    tex = open(os.environ.get("ATLAS_ROOT", ".") + "/paper/paper.tex").read(); sec = [(m.start(), m.group(1)) for m in re.finditer(r"\\(?:sub)?section\*?\{([^}]*)\}", tex)]
    def where(name):
        s = []
        for m in re.finditer(r"\\" + name + r"(?![A-Za-z])", tex):
            h = [t for i, t in sec if i < m.start()]; s.append(h[-1] if h else "Abstract")
        return "; ".join(dict.fromkeys(s)) or "table, figure or check only"
    print(f"   the paper {what}: {len(p['moved'])} of {p['numbers_in_paper']} printed numbers move")
    for m in p["moved"]: print(f"      {m['name']:<18} {m['printed']} -> {m['now']}   [{where(m['name'])[:90]}]")
    for c in p["claims_to_rewrite"]: print("      CLAIM TO REWRITE:", c)
    for m in p["cannot_be_formed"]: print(f"      CANNOT BE FORMED: {m}   [{where(m)[:90]}]")
    for k, v in p["not_recounted_because_failed"].items(): print(f"      NOT RECOUNTED {k}: {v}")
    print("      left as printed: " + "; ".join(p["left_as_printed"]))
