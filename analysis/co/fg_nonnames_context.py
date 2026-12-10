"""Plan P15 G22/G23: where the 13 robust Linear A non-names (data/fg_stability_la.json) are found, against words the
model calls names, matched on number of documents. Per word: documents, sites, scribes, Haghia Triada rooms, signature
genres, share of its documents that also carry KU-RO or PO-TO-KU-RO (accounts with totals), share of its occurrences
directly before a number or logogram. Tests (10,000 draws of frequency-matched name sets): the non-names stand on
documents with totals more often, and on signature people lists less often, than names. Literature: the published
category of each word (proposals_verdicts.json), so prior proposals are credited. Writes data/fg_nonnames_context.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
NN = json.load(open(ROOT + "/data/fg_stability_la.json"))["robust"]
W = json.load(open(ROOT + "/data/fg_anchor_la.json"))["words"]
GLA = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
PUB = collections.defaultdict(set)
for r in json.load(open(ROOT + "/data/proposals_verdicts.json"))["rows"]: PUB[r["word"]].add(f'{r["cat"]} ({r["source"].split(",")[0]})')
docs_of = collections.defaultdict(set); before = collections.Counter(); occ = collections.Counter(); total_docs = set()
for d in load_lineara():
    if d.id not in GLA: continue
    T = [x for x in d.tokens if x.kind.value != "separator"]
    if any(x.text in ("KU-RO", "PO-TO-KU-RO") for x in T): total_docs.add(d.id)
    for i, x in enumerate(T):
        if x.kind.value == "word":
            docs_of[x.text].add(d.id); occ[x.text] += 1
            if i + 1 < len(T) and T[i + 1].kind.value in ("numeral", "logogram"): before[x.text] += 1
def prof(w):
    D = docs_of[w]
    return dict(documents=len(D), sites=sorted({GLA[d]["site"] for d in D}), scribes=dict(collections.Counter(O.get(d, {}).get("scribe") or "?" for d in D)),
                rooms=dict(collections.Counter(O.get(d, {}).get("findspot") or "-" for d in D if GLA[d]["site"] == "Haghia Triada")),
                genres=dict(collections.Counter(GLA[d]["guessed"] for d in D)), with_total=round(sum(d in total_docs for d in D) / len(D), 3),
                before_number_or_logogram=round(before[w] / occ[w], 3), published=sorted(PUB.get(w, [])))
P = {w: prof(w) for w in NN}
names = [w for w, r in W.items() if r["cls"] == "person" and r["documents"] >= 2]
strata = collections.defaultdict(list)
for w in names: strata[min(len(docs_of[w]), 6)].append(w)
def stat(ws, key):
    if key == "total": return sum(sum(d in total_docs for d in docs_of[w]) / len(docs_of[w]) for w in ws) / len(ws)
    return sum(sum(GLA[d]["guessed"] == "people" for d in docs_of[w]) / len(docs_of[w]) for w in ws) / len(ws)
rng = random.Random(13); res = {}
for key in ("total", "people"):
    obs = stat(NN, key); null = []
    for _ in range(10000):
        pick = [rng.choice(strata.get(min(len(docs_of[w]), 6)) or strata[2]) for w in NN]; null.append(stat(pick, key))
    m = sum(null) / len(null)
    res[key] = dict(non_names=round(obs, 3), matched_names_mean=round(m, 3), p_higher=round((sum(x >= obs for x in null) + 1) / 10001, 4), p_lower=round((sum(x <= obs for x in null) + 1) / 10001, 4))
single_scribe = [w for w in NN if len([s for s in P[w]["scribes"] if s != "?"]) <= 1 and P[w]["documents"] >= 3]
out = dict(non_names=NN, tests=res, single_scribe_words=single_scribe, profiles=P)
print(json.dumps({k: v for k, v in out.items() if k != "profiles"}, indent=1, ensure_ascii=False))
for w in NN: print(w, P[w]["documents"], P[w]["sites"], P[w]["genres"], P[w]["with_total"], P[w]["before_number_or_logogram"], P[w]["published"])
json.dump(out, open(ROOT + "/data/fg_nonnames_context.json", "w"), indent=1, ensure_ascii=False)
