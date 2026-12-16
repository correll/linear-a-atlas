"""(A file *_documents.json is the list of items a test runs on, fixed with its key: part of the design, not a result.)
For every registered test whose results the paper reads: was its key committed before its first result, and was anything in the
key edited afterwards? Reads the git history; writes data/key_order.json. Usage: python analysis/key_order.py"""
import re, os, json, subprocess
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
sh = lambda *a: subprocess.run(a, capture_output=True, text=True).stdout
src = "".join(open(f"paper/{f}.py").read() for f in ("make_numbers", "check_paper", "table_factors", "section_replay"))
names = sorted(set(re.findall(r'J\(f?"([\w/{}\-]+)"\)', src)) | set(re.findall(r'data/([\w\-]+)\.json', src)) | set(re.findall(r'"(z\d+\w*)"', src))); names = [n for n in names if not n.endswith(("_key", "_power", "_documents")) and n != "key_order" and os.path.exists(f"data/{n}.json")]
fam = lambda n: (re.match(r"(z\d+|x2)", n) or [None])[0]
H = sh("git", "log", "--reverse", "--format=%H").split(); at = {h: i for i, h in enumerate(H)}; first = {}; cur = None
for l in sh("git", "log", "--reverse", "--name-status", "--format=@%H").split("\n"):
    if l.startswith("@"): cur = at[l[1:]]
    elif "\t" in l: first.setdefault(l.split("\t")[-1], cur)
tests, late, edited, nokey = {}, [], {}, []
for n in names:
    f = fam(n)
    if not f: nokey.append(n); continue
    keys = [k for k in first if re.fullmatch(rf"data/{f}[a-z]?_key\.json", k)] if f != "x2" else [k for k in first if re.fullmatch(r"data/x2[a-z]?_key\.json", k)]
    if f == "x2": own = f"data/{(re.match(r'x2[a-z]?', n))[0]}_key.json"; keys = [own] if own in first else keys
    r = first.get(f"data/{n}.json") if f == "x2" else min((c for g, c in first.items() if re.fullmatch(rf"data/{f}[a-z]?(_.*)?\.json", g) and "key" not in g and "power" not in g and not g.endswith("_documents.json")), default=None)   # first result of the whole family
    if r is None: continue   # not committed yet
    before = [k for k in keys if first[k] < r]
    if not before: late.append(n)
    t = tests.setdefault(f if f != "x2" else own[5:-9], dict(keys=sorted(keys), key_commit=H[min(first[k] for k in keys)][:7] if keys else None, first_result=r)); t["first_result"] = min(t["first_result"], r)
for f, t in tests.items():
    for k in t["keys"]:
        if first[k] >= t["first_result"]: continue   # a key of a later part of the same family
        a, c = json.loads(sh("git", "show", f"{H[t['first_result']]}:{k}")), json.load(open(k)); ch = {x: "added" if x not in a else "changed" for x in sorted(set(a) | set(c)) if a.get(x) != c.get(x)}
        if ch: edited[k] = ch
    t["first_result"] = H[t["first_result"]][:7]
out = dict(note="made by analysis/key_order.py from the git history", tests=len(tests), key_before_result=len(tests) - len({fam(n) for n in late}), results_before_their_key=late, keys_edited_after_the_first_result=edited, results_without_a_key_file=nokey, rows=tests)
json.dump(out, open("data/key_order.json", "w"), indent=1); print({k: v for k, v in out.items() if k != "rows"})
