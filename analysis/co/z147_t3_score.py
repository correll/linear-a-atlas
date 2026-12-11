"""Z147 T3 scoring: share of recurring words whose optimal concept (pre-registered) and kind (reported) change vs base."""
import sys, json, glob, os
D = sys.argv[1]
def kind(c):
    if c in ("person", "official", "workers", "townsfolk", "offerer"): return "person"
    if c in ("place", "origin:place", "origin:sanctuary"): return "place"
    if c.startswith("food:") or c in ("animal", "cloth/wool", "vessel", "metal", "aromatic"): return "goods"
    if c.startswith("deity:") or c.startswith("offering:") or c == "epithet": return "religious"
    return "transaction"
B = json.load(open(f"{D}/base.json")); assert B["status"] == "OPTIMAL"; base = B["readings"]; N = len(base); out = []
for f in sorted(glob.glob(f"{D}/*.json")):
    n = os.path.basename(f)[:-5]
    if n == "base": continue
    R = json.load(open(f)); r = R["readings"]
    ch = [w for w in base if r[w] != base[w]]; kc = [w for w in base if kind(r[w]) != kind(base[w])]
    out.append(dict(state=n, status=R["status"], concept_changed=len(ch), concept_share=round(len(ch) / N, 3),
                    kind_changed=len(kc), kind_share=round(len(kc) / N, 3), hostage=len(ch) / N > 0.2,
                    examples={w: [base[w], r[w]] for w in (kc or ch)[:8]}))
    print(n.ljust(24), R["status"], len(ch), round(len(ch) / N, 3), "kind", len(kc), round(len(kc) / N, 3), list(out[-1]["examples"].items())[:4])
json.dump(dict(words=N, base_status=B["status"], results=out), open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
