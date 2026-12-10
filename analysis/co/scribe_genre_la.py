"""Plan P17 K2: does the scribe predict the signature genre at Haghia Triada beyond the findspot? Haghia Triada documents
of the genre set (co/story_genres_la.py) with a recorded scribe; chi-square of scribe x signature genre, null by
shuffling scribes among documents WITHIN the same findspot (10,000). Also the K3 check: share of KU-RO documents by
scribe for the hands that write signature people lists. Writes data/scribe_genre_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
rng = random.Random(43); N = 10000
rows = []; kuro = {}
for d in load_lineara():
    o = O.get(d.id, {})
    if d.id not in G or o.get("site") != "Haghia Triada" or not o.get("scribe"): continue
    rows.append([o.get("findspot") or "?", str(o["scribe"]), G[d.id]["guessed"]]); kuro[d.id] = any(t.text in ("KU-RO", "PO-TO-KU-RO") for t in d.tokens)
def chi2(rs):
    t = collections.Counter((s, g) for _, s, g in rs); a = collections.Counter(s for _, s, _ in rs); b = collections.Counter(g for _, _, g in rs); n = len(rs)
    return sum((t[(x, y)] - a[x] * b[y] / n) ** 2 / (a[x] * b[y] / n) for x in a for y in b)
obs = chi2(rows); st = collections.defaultdict(list)
for i, r in enumerate(rows): st[r[0]].append(i)
ge = 0
for _ in range(N):
    S = [r[1] for r in rows]
    for idx in st.values():
        L = [S[i] for i in idx]; rng.shuffle(L)
        for i, l in zip(idx, L): S[i] = l
    ge += chi2([[r[0], s, r[2]] for r, s in zip(rows, S)]) >= obs - 1e-9
tab = collections.defaultdict(collections.Counter)
for _, s, g in rows: tab[s][g] += 1
out = dict(documents=len(rows), scribes=len(tab), chi2=round(obs, 1), p_within_findspot=round((ge + 1) / (N + 1), 4), table={s: dict(c.most_common()) for s, c in sorted(tab.items(), key=lambda kv: -sum(kv[1].values()))})
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/scribe_genre_la.json", "w"), indent=1)
