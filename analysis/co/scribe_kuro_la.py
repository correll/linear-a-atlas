"""Plan P17 K3: do the Haghia Triada hands that write people lists (2+ signature people lists) also write the documents
with KU-RO / PO-TO-KU-RO more than other hands? People lists themselves are left out (they often carry totals).
Null: scribes shuffled among documents within findspot, 10,000 times. Writes data/scribe_kuro_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
rows = []
for d in load_lineara():
    o = O.get(d.id, {})
    if d.id not in G or o.get("site") != "Haghia Triada" or not o.get("scribe"): continue
    rows.append((d.id, str(o["scribe"]), G[d.id]["guessed"], any(t.text in ("KU-RO", "PO-TO-KU-RO") for t in d.tokens), o.get("findspot") or "?"))
ppl = collections.Counter(s for _, s, g, _, _ in rows if g == "people"); hands = {s for s, n in ppl.items() if n >= 2}
nonppl = [r for r in rows if r[2] != "people"]
def stat(lab):
    a = [r[3] for r, l in zip(nonppl, lab) if l]; b = [r[3] for r, l in zip(nonppl, lab) if not l]
    return (sum(a) / len(a) if a else 0) - (sum(b) / len(b) if b else 0)
obs = stat([r[1] in hands for r in nonppl]); st = collections.defaultdict(list)
for i, r in enumerate(nonppl): st[r[4]].append(i)
rng = random.Random(47); ge = 0; N = 10000
for _ in range(N):
    S = [r[1] for r in nonppl]
    for idx in st.values():
        L = [S[i] for i in idx]; rng.shuffle(L)
        for i, l in zip(idx, L): S[i] = l
    ge += stat([s in hands for s in S]) >= obs - 1e-12
a = [r for r in nonppl if r[1] in hands]; b = [r for r in nonppl if r[1] not in hands]
out = dict(people_hands=sorted(hands), non_people_documents=len(nonppl), kuro_share_people_hands=f"{sum(r[3] for r in a)}/{len(a)}",
           kuro_share_other_hands=f"{sum(r[3] for r in b)}/{len(b)}", difference=round(obs, 3), p=round((ge + 1) / (N + 1), 4))
print(out); json.dump(out, open(ROOT + "/data/scribe_kuro_la.json", "w"), indent=1)
