"""Checks of update.py without network, and without the pipeline unless --full is given: what is taken in, what is held back, what counts as news.
  python analysis/monthly/test_update.py [--full]      --full runs the real pipeline on the made-up tablet (some minutes)
Works in a temporary copy; the repository is not written."""
import json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
if "ATLAS_TEST" not in os.environ:
    t = tempfile.mkdtemp(prefix="monthly_test_")
    for d in ("analysis", "data", "paper", "notes"):   # a clone on a Mac, which takes no time; a plain copy elsewhere
        if sys.platform != "darwin" or subprocess.run(["cp", "-cR", f"{ROOT}/{d}", f"{t}/{d}"], capture_output=True).returncode: shutil.copytree(f"{ROOT}/{d}", f"{t}/{d}", dirs_exist_ok=True)
    r = subprocess.run([sys.executable, f"{t}/analysis/monthly/test_update.py", *sys.argv[1:]], env=dict(os.environ, ATLAS_TEST="1", PYTHONHASHSEED="0")); shutil.rmtree(t); sys.exit(r.returncode)
sys.path.insert(0, HERE); import update as U; AA = U.AA
TITLE = "Made-up tablets from a test"; TEXT = "KU-RU-ME-NI 1 / A-MI-NI-SO 5 / KU-RO 6"
CROSSREF = {"10.1234/good": dict(title=[TITLE], type="journal-article", issued={"date-parts": [[2027]]}, author=[dict(family="Tester")]), "10.1234/other": dict(title=["Quite another subject"], type="journal-article"), "10.1234/pre": dict(title=[TITLE], type="posted-content")}
U.get = lambda url: {"message": CROSSREF[d]} if "crossref" in url and (d := url.split("works/")[1]) in CROSSREF else None
def src(doi="10.1234/good", **k): return dict(dict(title=TITLE, authors="Tester", year=2027, doi=doi, url="https://example.org/x", where="p. 1", reviewed=True), **k)
def find(id="XX1", second=TEXT, doi="10.1234/good", text=TEXT, site="Haghia Triada", fixes=False, **k): return dict(id=id, site=site, support="Tablet", text=text, corrects_known=fixes, source=src(doi, **k), note="", second=dict(found=second is not None, text=second or ""))
def word(w="KU-PA", c="place", second="place", doi="10.1234/good"): return {"word": w, "class": c, "source": src(doi), "note": "", "second": {"found": True, "class": second}}
START = {"news": [], "new_finds": [], "watch": dict(checked="2026-12-09", seen=[], tried=[], held=[])}
def run(finds=(), words=(), papers=(), keep=False):
    if not keep: [json.dump(v, open(f"{ROOT}/data/{f}.json", "w")) for f, v in START.items()]
    h = ROOT + "/held.md"; os.path.exists(h) and os.remove(h); json.dump(dict(date="2027-01-03", finds=list(finds), identifications=list(words), papers=[dict(source=s, note="") for s in papers]), open(ROOT + "/scan.json", "w"))
    sys.argv = ["update.py", ROOT + "/scan.json", h]; U.main()
    return [json.load(open(f"{ROOT}/data/{f}.json")) for f in START] + [open(h).read() if os.path.exists(h) else ""]
real, FULL = AA.replay, "--full" in sys.argv
R = json.load(open(ROOT + "/data/artifact_updates/example_new_words.json"))
AA.make_work = AA.make_work if FULL else lambda w: w
if not FULL: AA.replay = lambda *a, **k: None; AA.compare = lambda *a: R
n = 0
def ok(what, c):
    global n; n += 1; print(("ok    " if c else "FAIL  ") + what)
    if not c: sys.exit(1)
N, F, W, H = run([find()], papers=[src()])
print(json.dumps(N, ensure_ascii=False)[:900])
ok("a good text is taken in and is news", len(F) == 1 and len(N) == 1 and not H and any(w["word"] == "A-MI-NI-SO" for w in N[0]["words"]))
ok("its source is listed once, with the registered title", [s["title"] for s in W["seen"]] == [TITLE] and W["checked"] == "2027-01-03")
N, F, W, H = run([find()], keep=True); ok("the same text next month changes nothing", len(F) == 1 and len(N) == 1 and not H)
if FULL: print(n, "checks passed, with the real pipeline"); sys.exit()
for what, x, why in [("the second reading differs", find(second=TEXT.replace("5", "4")), "readings differ"), ("the second reading found nothing", find(second=None), "could not open"), ("a DOI of another work", find(doi="10.1234/other"), "another title"),
                     ("a DOI that does not exist", find(doi="10.1234/none"), "not registered"), ("no DOI", find(doi=""), "no DOI"), ("a preprint", find(doi="10.1234/pre"), "preprint"), ("a misspelled site", find(site="Hagia Triadha X"), "new site"),
                     ("a paper that the search calls unreviewed", find(reviewed=False), "not peer-reviewed"), ("an address that only looks like SigLA", find(doi="", url="https://sigla.phis.me.example.org/x"), "no DOI")]:
    N, F, W, H = run([x]); ok("held back: " + what, not N and not F and why in H)
N, F, W, H = run([x], keep=True); ok("reported to a person only once", not H)
N, F, W, H = run([find(doi="", url="https://sigla.phis.me/document/XX1/")]); ok("a digital edition without a DOI is accepted", len(F) == 1 and not H)
N, F, W, H = run([find(id="HT 88")]); ok("an object that the atlas has is left alone", not F and not N and not H)
N, F, W, H = run([find(id="HT 88", fixes=True)]); ok("a corrected reading is taken in", F and F[0]["corrects"])
N, F, W, H = run(words=[word()]); ok("an identification is tried and marked as such", N and N[0]["kind"] == "identification" and W["tried"] == [["KU-PA", "place"]] and not F)
N, F, W, H = run(words=[word(second="person")]); ok("held back: the second reading gives another class", not N and "does not confirm" in H)
N, F, W, H = run(words=[word(w="ZZ-ZZ")]); ok("held back: a word that the corpus does not have", not N and "not a word of the corpus" in H)
N, F, W, H = run([find(second="@someone ``` x")]); ok("web text in the report notifies nobody and stays in its fence", "@someone" not in H and H.count("```") == 2)
quiet = dict(R, moved=[dict(word="A", why="usage vote only", before=dict(label="name", p=.79), after=dict(label="name", p=.81)), dict(word="B", why="clue: anchor", before=dict(label="name", p=.60), after=dict(label="name", p=.64))], questions={}, totals_changed={})
ok("small shifts and usage votes are no news", not any(U.moves(quiet).values()))
ok("one more sum that matches is no news alone", (m := U.moves(dict(quiet, totals_changed=R["totals_changed"])))["sums"] and not m["words"] and not m["results"])
quiet["moved"][1]["after"]["p"] = .65; ok("a shift of 0.05 through a clue is", len(U.moves(quiet)["words"]) == 1)
print(n, "checks passed")
