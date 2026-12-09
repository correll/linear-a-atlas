"""Plan P4: every published proposal set beside what our evidence store prefers. For each proposal row
(data/proposals.json) whose category maps to a kind (person, recipient -> person; place:* -> place; total,
transaction, heading -> transaction; formula -> religious; goods:* -> other), the store's kind for the word
(data/evidence.json, label at 50%+; 'name' agrees with person or place). Agreement per source and per category, the
words where the store disagrees and on which evidence, and a null: proposal kinds shuffled among the rows (10,000).
Writes data/proposals_vs_store.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
P = J("proposals"); L = J("evidence")["ledger"]
def pk(cat):
    c = cat.split(":")[0]
    return {"person": "person", "recipient": "person", "place": "place", "total": "transaction", "transaction": "transaction", "heading": "transaction", "formula": "religious", "goods": "other"}.get(c)
def agree(prop, e):
    lab = e["label"]
    return lab == prop or (lab == "name" and prop in ("person", "place"))
rows = []
for p in P:
    k = pk(p["cat"]); e = L.get(p["word"])
    if not k or not e or float(e["label_p"]) < .5: continue
    rows.append(dict(word=p["word"], proposed=k, store=e["label"], p=round(float(e["label_p"]), 2), source=p["source"].split(",")[0].split(";")[0], basis=p["basis"], factors=e["factors"], ok=agree(k, e)))
obs = sum(r["ok"] for r in rows) / len(rows)
rng = random.Random(1); ks = [r["proposed"] for r in rows]; null = []
for _ in range(10000):
    rng.shuffle(ks); null.append(sum(agree(k, L[r["word"]]) for k, r in zip(ks, rows)) / len(rows))
by_src = collections.defaultdict(lambda: [0, 0]); by_cat = collections.defaultdict(lambda: [0, 0])
for r in rows:
    by_src[r["source"]][0] += r["ok"]; by_src[r["source"]][1] += 1; by_cat[r["proposed"]][0] += r["ok"]; by_cat[r["proposed"]][1] += 1
out = dict(rows_compared=len(rows), agreement=round(obs, 3), shuffled=round(sum(null) / len(null), 3), p=round(sum(x >= obs for x in null) / len(null), 4),
           by_source={k: f"{a} of {n}" for k, (a, n) in sorted(by_src.items(), key=lambda x: -x[1][1])}, by_kind={k: f"{a} of {n}" for k, (a, n) in by_cat.items()},
           disagreements=[r for r in rows if not r["ok"]])
json.dump(out, open(ROOT + "/data/proposals_vs_store.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in out.items() if k != "disagreements"})
for r in out["disagreements"]: print(" ", r["word"], r["proposed"], "->", r["store"], r["p"], r["source"], r["factors"])
