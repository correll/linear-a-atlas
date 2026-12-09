"""Step 44: inside the class 'name', person or place? Three features that do not depend on quantities (which differ
between the scripts, step 17): the word stands in the heading (before the first number of a document); it occurs on
several tablets; it occurs at more than one site. Linear B (Knossos + Pylos key: persons and titles against places):
the share of places among words with each feature. Gate G5: the same on Linear A's own anchors (persons against
places); a feature is admitted only if it beats 'always person' there. Writes data/person_or_place.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, re, sys
import aegean
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD; from anchors import anchors
def feats(corpus, keep, site_of):
    F = collections.defaultdict(lambda: dict(n=0, head=0, tabs=set(), sites=set()))
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]; first = next((i for i, t in enumerate(T) if t.kind.value == "numeral"), len(T))
        for i, t in enumerate(T):
            if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text):
                x = F[t.text]; x["n"] += 1; x["head"] += i < first and first < len(T); x["tabs"].add(re.sub(r"[a-e]$", "", d.id.split("+")[0])); x["sites"].add(site_of(d))
    return F
def table(F, K, place="place", person=("person", "title")):
    W = [w for w in F if K.get(w) == place or K.get(w) in person]; base = sum(K[w] == place for w in W) / len(W); out = dict(words=len(W), places=round(base, 3))
    for name, test in (("in a heading at least once", lambda x: x["head"] > 0), ("always in a heading", lambda x: x["head"] == x["n"]), ("never in a heading", lambda x: x["head"] == 0),
                       ("on 3+ tablets", lambda x: len(x["tabs"]) >= 3), ("on 1 tablet", lambda x: len(x["tabs"]) == 1), ("at 2+ sites", lambda x: len(x["sites"]) >= 2),
                       ("heading and 2+ tablets", lambda x: x["head"] > 0 and len(x["tabs"]) >= 2)):
        S = [w for w in W if test(F[w])]; out[name] = dict(words=len(S), places=round(sum(K[w] == place for w in S) / len(S), 3) if S else None)
    return out
if __name__ == "__main__":
    K = {**SERIES_GOLD, **GOLD}; FB = feats("damos", lambda i: i[:2] in ("KN", "PY"), lambda d: d.id[:2])
    out = {"Linear B (persons and titles against places)": table(FB, K)}
    FA = feats("lineara", lambda i: True, lambda d: d.meta.site); AN = {w: k for w, (k, s) in anchors().items()}
    out["Linear A anchors (persons against places)"] = table(FA, AN, person=("person",))
    led = json.load(open(ROOT + "/data/evidence.json"))["ledger"]; NM = [w for w, x in led.items() if x.get("label") == "name" and x["label_p"] >= .8]
    out["Linear A words with the class 'name' at 80%+"] = dict(words=len(NM), in_a_heading=sorted(w for w in NM if FA[w]["head"] > 0), on_3plus_tablets=sorted(w for w in NM if len(FA[w]["tabs"]) >= 3), at_2plus_sites=sorted(w for w in NM if len(FA[w]["sites"]) >= 2))
    json.dump(out, open(ROOT + "/data/person_or_place.json", "w"), indent=1, ensure_ascii=False)
    for k, v in out.items(): print(k, json.dumps(v, ensure_ascii=False)[:1100])
