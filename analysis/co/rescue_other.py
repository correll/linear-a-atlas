"""Plan P19 M1: rescuing documents whose signature genre is 'other' (fragments, documents without commodity signs).
Answer-key-free rule: such a document takes the commonest non-'other' signature genre among the OTHER documents by the
same scribe (rule S), or in the same findspot (rule R), when at least MIN such documents exist; else it stays 'other'.
Linear B: accuracy of the rescued genre against the series genre, and against the base rate of that genre among
'other' documents. Linear A: the Haghia Triada documents the rule would rescue. Writes data/rescue_other.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis/co")
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as SLB
import aegean
from corpus_corrections import load_lineara
MIN = 2
def room(f):
    if not f: return None
    m = re.match(r"(PY|KN),?\s*([^—\-]+)", f); return m.group(2).strip().rstrip(",") if m else None
docs = []
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    t = SLB.truth(d.id)
    if not t: continue
    docs.append(dict(site=d.id[:2], truth=t, sig=SLB.guess(d), scribe=str(d.meta.scribe) if getattr(d.meta, "scribe", None) else None, room=room(getattr(d.meta, "findspot", None))))
def rescue(D, key):
    grp = collections.defaultdict(list)
    for i, x in enumerate(D):
        if x[key]: grp[(x.get("site"), x[key])].append(i)
    res = {}
    for i, x in enumerate(D):
        if x["sig"] != "other" or not x[key]: continue
        c = collections.Counter(D[j]["sig"] for j in grp[(x.get("site"), x[key])] if j != i and D[j]["sig"] != "other")
        if sum(c.values()) >= MIN: res[i] = c.most_common(1)[0][0]
    return res
out = {}
for site in ("PY", "KN"):
    D = [x for x in docs if x["site"] == site]; other = [x for x in D if x["sig"] == "other"]
    base = collections.Counter(x["truth"] for x in other)
    r = {}
    for key in ("scribe", "room"):
        res = rescue(D, key); hit = sum(D[i]["truth"] == g for i, g in res.items())
        exp = sum(base[g] / len(other) for g in res.values())   # expected hits if the rescued genre were unrelated to the document
        r[key] = dict(rescued=len(res), of_other=len(other), correct=hit, accuracy=round(hit / max(1, len(res)), 3), chance_accuracy=round(exp / max(1, len(res)), 3),
                      truly_other_share=round(base["other"] / len(other), 3))
    out[site] = r
G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
LA = [dict(id=k, site=v["site"], sig=v["guessed"], scribe=O.get(k, {}).get("scribe"), room=O.get(k, {}).get("findspot")) for k, v in G.items()]
for key in ("scribe", "room"):
    res = rescue(LA, key); out[f"linear_a_by_{key}"] = dict(rescued=len(res), genres=dict(collections.Counter(res.values()).most_common()), documents={LA[i]["id"]: g for i, g in res.items()})
print(json.dumps({k: (v if not k.startswith("linear_a") else {kk: vv for kk, vv in v.items() if kk != "documents"}) for k, v in out.items()}, indent=1))
json.dump(out, open(ROOT + "/data/rescue_other.json", "w"), indent=1)
