"""Z60: how much of the recurring-word evidence, and of the disputed (branch-point) uses,
sits on objects that INSCRIBE (ERC, Bologna; https://www.inscribercproject.com/Linear_A.php)
already shows as 3D models. The list of sigla is read from data/_scratch/inscribe_la_sigla.txt
(gitignored; copied by hand from the public page). Descriptive: which objects to look at next."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections
sys.path.insert(0, ROOT + "/analysis/co")
src = open(ROOT + "/analysis/co/z46_sigla_map.py").read().split('out = {"sign_names_mapped"')[0]; g = {"__name__": "z60"}; exec(compile(src, "z46", "exec"), g)
O, ours = g["O"], g["ours"]
ins = set(open(ROOT + "/data/_scratch/inscribe_la_sigla.txt").read().split())
base = lambda k: re.sub(r"[a-z]+$", "", k)            # HT123a -> HT123
inI = lambda k: base(k) in ins or k in ins
TG = json.load(open(ROOT + "/data/recurring_unknown_targets.json"))
Z47 = json.load(open(ROOT + "/data/z47_branch_points.json"))["words"]
site = lambda k: re.match(r"[A-Z]+", k).group(0)
docs_t = sorted({k for k in O for w in TG if w in ours[k]})
uses = [(w, k) for w in TG for k in O if w in ours[k]]
br = sorted({b["doc"] for w, v in Z47.items() if w in TG for b in v["branches"]})
cov_t = collections.Counter(w for w, k in uses if inI(k))
tot_t = collections.Counter(w for w, k in uses)
out = dict(inscribe_objects=len(ins), corpus_docs=len(O), corpus_docs_in_inscribe=sum(inI(k) for k in O),
           target_docs=len(docs_t), target_docs_in_inscribe=sum(inI(k) for k in docs_t),
           target_uses=len(uses), target_uses_in_inscribe=sum(inI(k) for w, k in uses),
           targets_with_any_3d_use=sum(1 for w in TG if cov_t[w]), of_targets=len(TG),
           branch_docs=len(br), branch_docs_in_inscribe=[k for k in br if inI(k)],
           branch_docs_by_site=dict(collections.Counter(site(k) for k in br).most_common()),
           target_docs_by_site=dict(collections.Counter(site(k) for k in docs_t).most_common(8)),
           top_branch_docs_without_3d=[k for k, n in collections.Counter(b["doc"] for w, v in Z47.items() if w in TG for b in v["branches"]).most_common() if not inI(k)][:15])
json.dump(out, open(ROOT + "/data/z60_inscribe_coverage.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1))
