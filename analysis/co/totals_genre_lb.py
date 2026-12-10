"""Plan P15 G25: in Linear A, documents with KU-RO / PO-TO-KU-RO are mostly lists of names with amounts (G23). Linear B
check: what series genre do tablets with the totalling words to-so / to-sa / to-so-de (and to-so-pa) have, against all
tablets with any number? And Linear A: genre mix of totalled documents vs all documents (signature genres).
Writes data/totals_genre_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis/co")
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as SLB
import aegean
from corpus_corrections import load_lineara
TOT = {"to-so", "to-sa", "to-so-de", "to-so-pa", "to-sa-de"}
allg = collections.Counter(); totg = collections.Counter()
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    t = SLB.truth(d.id)
    if not t or not any(x.kind.value == "numeral" for x in d.tokens): continue
    allg[t] += 1
    if any(x.kind.value == "word" and x.text in TOT for x in d.tokens): totg[t] += 1
G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; la_all = collections.Counter(); la_tot = collections.Counter()
for d in load_lineara():
    if d.id not in G: continue
    la_all[G[d.id]["guessed"]] += 1
    if any(x.text in ("KU-RO", "PO-TO-KU-RO") for x in d.tokens): la_tot[G[d.id]["guessed"]] += 1
sh = lambda c: {k: round(v / sum(c.values()), 3) for k, v in c.most_common()}
out = dict(linear_b=dict(totalled=sum(totg.values()), totalled_share=sh(totg), all_share=sh(allg)), linear_a=dict(totalled=sum(la_tot.values()), totalled_share=sh(la_tot), all_share=sh(la_all)))
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/totals_genre_lb.json", "w"), indent=1)
