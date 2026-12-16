"""Linear A anchors for the constraint optimisation: words whose kind rests on evidence from outside Linear A usage.
  roles3 'labelled' (42): Linear B name matches tested in this project, places on the map, accepted readings;
  added 8 Dec: names that Younger's lexicon matches to Linear B names (analysis/proposals.py, basis 'external',
  prediction 'person') and that are in the corpus. These were not used to build any factor, so they also serve as
  a blind check of the evidence store (print below)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json
def anchors(extended=True):
    J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
    A = {w: (k, "roles3 label") for w, k in J("roles3")["labelled"].items()}
    if extended:
        for r in J("proposals_verdicts")["rows"]:
            if r["basis"] == "external" and r["cat"] == "person" and r["source"].startswith("Younger") and r["verdict"] != "not in the corpus":
                A.setdefault(r["word"], ("person", "Linear B name match (Younger's lexicon)"))
    for w in (_os.environ.get("KNOWNDROP") or "").split(): A.pop(w, None)   # check runs only (co/z358.py): known words left out; never set in the pipeline
    return A
if __name__ == "__main__":
    A = anchors(); new = {w for w, (k, s) in A.items() if s.startswith("Linear B name match")}
    ev = json.load(open(ROOT + "/data/evidence.json"))
    rows = [r for r in ev["rows"] if r["word"] in new and r["factor"] not in ("anchor", "name match") and r["hit_rate"] is not None]
    by = {}
    for r in rows: by.setdefault(r["word"], []).append((r["factor"], r["kind"]))
    print(len(A), "anchors;", len(new), "new;", len(by), "of the new ones have other evidence:", by)
