"""Gate G3, as far as the data allow. A second test bed outside Knossos and Pylos is not available: Thebes, Mycenae,
Tiryns and Khania share only 24 words with the key, and the Cypriot corpus has no lists with numbers. Instead the
two archives are held apart: do the rates the evidence store borrows from Linear B hold in each archive on its own?
  unit lists: share of persons-or-titles among key words in runs of 3+ entries with 1 each;
  list neighbours: a word takes the commonest kind of the key words in its lists (leave-one-out);
  frequency: persons among key words on 6+ tablets.
Writes data/gate_cross_archive.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re, sys
import aegean
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
import unit_lists as UL
def k5(k): return "person" if k in ("person", "title") else k if k in ("place", "transaction", "religious") else "other"
if __name__ == "__main__":
    K = {w: k5(k) for w, k in {**SERIES_GOLD, **GOLD}.items()}; out = {}
    for site in ("KN", "PY"):
        keep = lambda i, s=site: i[:2] == s
        il, _ = UL.scan("damos", keep); W = [w for w in il if w in K]; u = sum(K[w] == "person" for w in W)
        docs = []; tabs = collections.defaultdict(set)
        for d in aegean.load("damos"):
            if not keep(d.id): continue
            T = [t for t in d.tokens if t.kind.value != "separator"]; E = []
            for i, t in enumerate(T[:-1]):
                if t.kind.value == "word" and "-" in t.text:
                    tabs[t.text].add(re.sub(r"[a-e]$", "", d.id.split("+")[0])); a = T[i + 1]; b = T[i + 2] if i + 2 < len(T) else None
                    if a.kind.value == "numeral" or (a.kind.value == "logogram" and b is not None and b.kind.value == "numeral"): E.append(t.text)
            if len(E) >= 2: docs.append(E)
        near = collections.defaultdict(collections.Counter)
        for E in docs:
            for w in E:
                for v in E:
                    if v != w and v in K and K[v] != "transaction": near[w][K[v]] += 1
        S = [w for w in K if near.get(w) and K[w] != "transaction"]; ok = sum(near[w].most_common(1)[0][0] == K[w] for w in S)
        S2 = [w for w in S if near[w].most_common(1)[0][1] >= 2]; ok2 = sum(near[w].most_common(1)[0][0] == K[w] for w in S2)
        F = [w for w in K if len(tabs[w]) >= 6]; fp = sum(GOLD.get(w) == "person" for w in F)
        out[site] = dict(unit_lists=f"{u} of {len(W)}", unit_list_rate=round(u / max(len(W), 1), 3), list_neighbours=f"{ok} of {len(S)}", list_rate=round(ok / max(len(S), 1), 3),
                         list_2plus_votes=f"{ok2} of {len(S2)}", list_2plus_rate=round(ok2 / max(len(S2), 1), 3), frequent_persons=f"{fp} of {len(F)}", frequent_person_rate=round(fp / max(len(F), 1), 3))
        print(site, out[site])
    out["note"] = "Thebes, Mycenae, Tiryns, Khania: 24 key words in all; Cypriot corpus: one numeral. No independent test bed yet."
    json.dump(out, open(ROOT + "/data/gate_cross_archive.json", "w"), indent=1)
