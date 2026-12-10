"""The ~30 recurring Linear A words with no kind at 50%+ in the evidence store (owner, 9 Dec: the non-name vocabulary
is about 70 words, half typed). Profile of each: documents, sites, object groups, slots (heading = opens a document
with entries after it; entry = followed by a number or logogram + number; before a logogram; last word), the
logograms that follow it, and neighbouring words. Writes data/untyped_recurring.json and notes/untyped-recurring.md."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]; O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
N = {"name", "person", "place"}
ok = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
docs = collections.defaultdict(set); P = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
D = load_lineara()
for d in D:
    T = [t for t in d.tokens if t.kind.value != "separator"]
    W = [i for i, t in enumerate(T) if t.kind.value == "word"]
    for i, t in enumerate(T):
        if t.kind.value != "word" or not ok(t.text): continue
        w = t.text; docs[w].add(d.id); p = P[w]
        o = O.get(d.id, {}); p["site"][o.get("site", "?")] += 1; p["group"][o.get("group", "?")] += 1
        nx = T[i + 1] if i + 1 < len(T) else None; nx2 = T[i + 2] if i + 2 < len(T) else None
        num = nx is not None and (nx.kind.value == "numeral" or (nx.kind.value == "logogram" and nx2 is not None and nx2.kind.value == "numeral"))
        after = sum(1 for j in W if j > i and j + 1 < len(T) and T[j + 1].kind.value in ("numeral", "logogram"))
        slot = "heading" if W and i == W[0] and not num and after >= 2 else "entry" if num else "before logogram" if nx is not None and nx.kind.value == "logogram" else "last word" if W and i == W[-1] else "other"
        p["slot"][slot] += 1
        if nx is not None and nx.kind.value == "logogram": p["logogram after"][nx.text.split("+")[0]] += 1
        for j in W:
            if j != i and abs(j - i) <= 3 and ok(T[j].text): p["neighbours"][T[j].text] += 1
rows = []
for w, S in docs.items():
    e = L.get(w, {})
    if len(S) < 2 or (e.get("label_p", 0) >= .5): continue
    p = P[w]; rows.append(dict(word=w, documents=len(S), sites=dict(p["site"]), groups=dict(p["group"]), slots=dict(p["slot"]),
                               logograms_after=dict(p["logogram after"].most_common(4)), neighbours=[x for x, _ in p["neighbours"].most_common(5)],
                               store=(e.get("label"), e.get("label_p")), examples=sorted(S)[:6]))
rows.sort(key=lambda r: -r["documents"])
json.dump(rows, open(ROOT + "/data/untyped_recurring.json", "w"), indent=1, ensure_ascii=False)
md = ["# Recurring Linear A words with no kind (9 Dec 2026)", "",
      "Words on 2+ documents whose kind the evidence store does not give at 50%+ (`analysis/co/untyped_recurring.py`). These are the",
      "recurring vocabulary that is neither a name nor a known term: the best targets for new evidence.", "",
      "| Word | Docs | Sites | Slots | Logogram after | Neighbours | Store |", "|---|---|---|---|---|---|---|"]
for r in rows:
    md.append(f"| {r['word']} | {r['documents']} | {', '.join(f'{k} {v}' for k, v in r['sites'].items())} | {', '.join(f'{k} {v}' for k, v in r['slots'].items())} | "
              f"{', '.join(r['logograms_after']) or '—'} | {', '.join(r['neighbours'][:4])} | {r['store'][0] or '—'} {'' if r['store'][1] is None else round(r['store'][1], 2)} |")
open(ROOT + "/notes/untyped-recurring.md", "w").write("\n".join(md) + "\n")
print(len(rows)); [print(r["word"], r["documents"], r["slots"], r["logograms_after"], r["sites"]) for r in rows]
