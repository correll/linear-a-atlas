"""Refresh the generated part of notes/big-picture.md (between the AUTO markers): finding counts, p-value ledger,
and every hypothesis with its weighted support and undermining links from data/hypotheses.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re, datetime
R = ROOT + "/"
F = json.load(open(R + "data/findings.json")); P = json.load(open(R + "data/pvalues.json")); H = json.load(open(R + "data/hypotheses.json"))
T = {x["id"]: x["title"] for x in H["nodes"]}; s = collections.defaultdict(lambda: [0, 0])
for l in H["links"]:
    if l["rel"] == "supports": s[l["target"]][0] += l.get("w", 1)
    if l["rel"] in ("undermines", "contradicts"): s[l["target"]][1] += l.get("w", 1)
st = collections.Counter(f["status"] for f in F)
rows = sorted((h for h in T if h.startswith("H")), key=lambda h: -(s[h][0] - s[h][1]))
lines = [f"Generated from the data files: {len(F)} findings ({st['holds']} hold, {st['open']} open, {st['against']} against, {st['correction']} corrections); "
         f"{P['n']} p-values in the ledger, {P['survive']} survive Benjamini–Hochberg at 5%.", "",
         "| Hypothesis | Support : against (weighted links) |", "|---|---|"]
lines += [f"| {h} {T[h]} | {s[h][0]} : {s[h][1]} |" for h in rows]
txt = open(R + "notes/big-picture.md").read()
block = "<!-- AUTO -->\n" + "\n".join(lines) + "\n<!-- /AUTO -->"
txt = re.sub(r"<!-- AUTO -->.*?<!-- /AUTO -->", block, txt, flags=re.S) if "<!-- AUTO -->" in txt else txt.replace("## 2.", "### All hypotheses\n\n" + block + "\n\n## 2.", 1)
open(R + "notes/big-picture.md", "w").write(txt); print("\n".join(lines[:3]))
