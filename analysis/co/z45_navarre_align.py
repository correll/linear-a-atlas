"""Ingest check (owner 09:38 local: 'ingest Navarre-AI/linear-a'): how the Navarre corpus lines up with ours.
Writes data/navarre_alignment.json (counts and our own ids only)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections
import aegean
sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis")
from navarre import records, contested
from support import support
N = records(); OURS = {d.id: d for d in aegean.load("lineara")}
out = {"navarre_records": len(N), "ours": len(OURS)}
m = [k for k in N if k in OURS]; out["matched_by_lineara_id"] = len(m); out["navarre_only"] = len([k for k in N if k not in OURS]); out["ours_only"] = len([k for k in OURS if k not in N])
sc = collections.Counter()
for k in m:
    a = (OURS[k].meta.scribe or "").strip(); b = (N[k].get("scribe") or "").strip()
    sc["both" if a and b and a == b else "differ" if a and b else "only ours" if a else "only navarre" if b else "neither"] += 1
out["scribe"] = dict(sc)
fs = collections.Counter()
for k in m:
    a = (OURS[k].meta.findspot or "").strip(); b = (N[k].get("findspot") or "").strip()
    fs["same" if a and b and a == b else "differ" if a and b else "only ours" if a else "only navarre" if b else "neither"] += 1
out["findspot"] = dict(fs)
# faces of one object vs our a/b regex merge
par = collections.defaultdict(list)
for k in m:
    if N[k].get("parent_object"): par[N[k]["parent_object"]].append(k)
multi = {p: v for p, v in par.items() if len(v) > 1}
rx = lambda k: re.sub(r"(?<=\d)[ab]$", "", k)
agree = sum(len({rx(x) for x in v}) == 1 for v in multi.values())
out["multi_face_objects"] = len(multi); out["our_ab_merge_agrees"] = agree
out["objects_our_merge_misses"] = sorted([sorted(v) for v in multi.values() if len({rx(x) for x in v}) > 1])[:30]
# word divisions: SigLA words vs ours, recurring words only (counts)
clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
ours_w = {k: {t.text for t in OURS[k].tokens if t.kind.value == "word" and clean(t.text)} for k in OURS}
nd = collections.Counter(w for ws in ours_w.values() for w in ws); rec = {w for w, n in nd.items() if n >= 2}
def norm(w): return w.upper().replace("2", "₂").replace("3", "₃")
diff = collections.Counter(); new_in_sigla = collections.Counter()
for k in m:
    if N[k].get("word_source") != "sigla" or not N[k].get("words"): continue
    sw = {norm(w) for w in N[k]["words"] if clean(w)}
    ow = ours_w[k]
    diff["same set" if sw == ow else "differs"] += 1
    for w in sw - ow: new_in_sigla[w] += 1
nd2 = collections.Counter(nd); 
for w, c in new_in_sigla.items(): nd2[w] += c
out["sigla_word_sets_vs_ours"] = dict(diff)
out["words_only_in_sigla_division"] = sum(new_in_sigla.values())
out["would_become_recurring"] = sorted(w for w in new_in_sigla if nd[w] < 2 and nd2[w] >= 2)
out["recurring_gained_uses"] = sorted(w for w in new_in_sigla if nd[w] >= 2)
# contested positions
C = contested(); kinds = collections.Counter(e.get("kind") for e in C)
TG = set(json.load(open(ROOT + "/data/recurring_unknown_targets.json")))
docs_with_targets = {k for k in OURS if ours_w[k] & TG}
def ourid(e): return (e.get("doc") or "").replace(" ", "")
out["contested_entries"] = len(C); out["contested_kinds"] = dict(kinds)
out["contested_on_target_documents"] = sum(ourid(e) in docs_with_targets for e in C)
out["contested_dividers_on_target_documents"] = sorted({ourid(e) for e in C if e.get("kind") == "divider" and ourid(e) in docs_with_targets})
json.dump(out, open(ROOT + "/data/navarre_alignment.json", "w"), indent=1, ensure_ascii=False)
for k, v in out.items(): print(k, v if not isinstance(v, list) or len(v) < 30 else f"{len(v)} items: {v[:12]}")
