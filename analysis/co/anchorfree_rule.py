"""Plan P23 R20/R21: an anchor-free place/term rule. A word is NOMINATED if its numbers vary across uses (R13: 2+
distinct values after it, directly or after one logogram) AND it keeps recurring partners (R14: at least one other
entry recurs with it on 2+ documents). R20 Linear B gate (Knossos, Pylos, wide key): class mix of nominated words vs
the site's classed words; passes if the place share is above base at both sites and persons are under 10%. R21
Linear A: nominated words with their sites; false-positive check against the 27 name-crib persons and KU-RO/KI-RO.
Writes data/anchorfree_rule.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from corpus_corrections import load_lineara
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def scan(docs):
    VAL = collections.defaultdict(set); ENT = collections.defaultdict(set); SITE = collections.defaultdict(set)
    for d in docs:
        T = [x for x in d.tokens if x.kind.value != "separator"]
        for i, x in enumerate(T[:-1]):
            if x.kind.value != "word" or not clean(x.text): continue
            a = T[i + 1]; b = T[i + 2] if i + 2 < len(T) else None
            v = a.text if a.kind.value == "numeral" else b.text if (a.kind.value == "logogram" and b is not None and b.kind.value == "numeral") else None
            if v: VAL[x.text].add(v); ENT[d.id].add(x.text); SITE[x.text].add(d.id[:2] if d.id[:2] in ("KN", "PY") else re.match(r"[A-Z]+", d.id).group(0))
    pc = collections.defaultdict(collections.Counter)
    for E in ENT.values():
        for a in E:
            for b in E - {a}: pc[a][b] += 1
    nom = sorted(w for w in VAL if len(VAL[w]) > 1 and any(v >= 2 for v in pc[w].values()))
    return VAL, nom, SITE
def cls(w): g = GOLD.get(w); return None if g is None else g if g in ("person", "place") else "other"
out = {"linear_b": {}}
LB = list(aegean.load("damos"))
for s in ("KN", "PY"):
    VAL, nom, _ = scan([d for d in LB if d.id[:2] == s])
    base = collections.Counter(cls(w) for w in VAL if cls(w)); nm = collections.Counter(cls(w) for w in nom if cls(w))
    tb, tn = sum(base.values()), sum(nm.values())
    out["linear_b"][s] = dict(nominated=len(nom), nominated_classed=tn, mix=dict(nm), base_mix_numbered_words=dict(base),
                              place_share=round(nm["place"] / max(1, tn), 3), place_base=round(base["place"] / tb, 3),
                              person_share=round(nm["person"] / max(1, tn), 3), person_base=round(base["person"] / tb, 3))
    print(s, out["linear_b"][s])
ok = all(r["place_share"] > r["place_base"] and r["person_share"] < 0.10 for r in out["linear_b"].values()); out["R20_passes"] = ok
ANC = json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"]
VAL, nom, SITE = scan(load_lineara())
out["linear_a"] = dict(nominated=len(nom), words={w: sorted(SITE[w]) for w in nom}, crib_persons_nominated=[w for w in nom if ANC.get(w) == "person"],
                       ku_ro_ki_ro=[w for w in ("KU-RO", "KI-RO") if w in nom])
print("R20 passes:", ok); print("LA", len(nom), out["linear_a"]["crib_persons_nominated"], out["linear_a"]["ku_ro_ki_ro"]); print(nom)
json.dump(out, open(ROOT + "/data/anchorfree_rule.json", "w"), indent=1, ensure_ascii=False)
