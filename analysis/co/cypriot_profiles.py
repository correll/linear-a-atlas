"""G3 step 2: vowel profiles on the Cypriot control pair. For each corpus, the share of the five vowels among all
syllables and among word-final syllables (word types, so frequent formula words do not dominate). Distances
(Jensen-Shannon, bits) between Linear A and the others. Question: does the profile measure behind 'Linear A is not
Greek' (o rare, e at word ends) separate the Greek Cypriot texts from the non-Greek Eteocypriot ones the same way?
Writes data/cypriot_profiles.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, sys, math, random, collections
sys.path.insert(0, ROOT + "/analysis/co")
from cypriot_bed import types
V = "aeiou"
def vowel(s):
    s = s.rstrip("₂₃")
    return s[-1] if s and s[-1] in V else None
def prof(W, final=False):
    c = collections.Counter(vowel(w.split("-")[-1]) if final else vowel(s) for w in W for s in ([None] if final else w.split("-")))
    if final: c = collections.Counter(vowel(w.split("-")[-1]) for w in W)
    n = sum(c[v] for v in V); return [c[v] / n for v in V]
def js(p, q):
    m = [(a + b) / 2 for a, b in zip(p, q)]
    kl = lambda x, y: sum(a * math.log2(a / b) for a, b in zip(x, y) if a > 0)
    return (kl(p, m) + kl(q, m)) / 2
if __name__ == "__main__":
    C = {"Greek Cypriot": types("cypriot", lambda d: d.meta.site in ("Marion", "Kurion")),
         "Eteocypriot": types("cypriot", lambda d: d.meta.site == "Amathus"),
         "Linear B": types("damos", lambda d: d.id[:2] in ("KN", "PY")),
         "Linear A": types("lineara", lambda d: True)}
    out = {"profiles": {}, "distance_to_linear_a": {}, "distance_greek_vs_eteo": {}}
    for k, W in C.items():
        out["profiles"][k] = dict(all=[round(x, 3) for x in prof(W)], final=[round(x, 3) for x in prof(W, True)], word_types=len(W))
        print(f"{k:14s} all {dict(zip(V, [round(x, 2) for x in prof(W)]))}  final {dict(zip(V, [round(x, 2) for x in prof(W, True)]))}")
    for part in ("all", "final"):
        P = {k: out["profiles"][k][part] for k in C}
        out["distance_to_linear_a"][part] = {k: round(js(P["Linear A"], P[k]), 4) for k in C if k != "Linear A"}
        out["distance_greek_vs_eteo"][part] = round(js(P["Greek Cypriot"], P["Eteocypriot"]), 4)
        print(part, "JS to Linear A:", out["distance_to_linear_a"][part], "| Greek Cypriot vs Eteocypriot:", out["distance_greek_vs_eteo"][part])
    rng = random.Random(1); B = 1000; closer = collections.Counter()
    for _ in range(B):
        R = {k: [rng.choice(W) for _ in W] for k, W in C.items()}
        for part in ("all", "final"):
            P = {k: prof(R[k], part == "final") for k in R}
            if js(P["Linear A"], P["Eteocypriot"]) < js(P["Linear A"], P["Greek Cypriot"]): closer[part] += 1
    out["bootstrap_linear_a_closer_to_eteocypriot"] = {k: round(closer[k] / B, 3) for k in ("all", "final")}
    print("bootstrap share LA closer to Eteocypriot than to Greek Cypriot:", out["bootstrap_linear_a_closer_to_eteocypriot"])
    json.dump(out, open(ROOT + "/data/cypriot_profiles.json", "w"), indent=1)
