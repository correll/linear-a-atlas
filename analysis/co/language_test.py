"""Plan P3, power first: can a language hypothesis be tested through meaning-constrained matches? Step 11 showed that
matching written forms alone cannot find even Greek. Here a match counts only if the meaning fits as well: a Linear B
term (hand key, with its semantic field from co/concept_prior.py) scores when a Greek word of the same written shape
(consonant skeleton as the syllabary writes it; vowels too for two-consonant words) has a gloss in that field.
Greek lexicon: Dodson's public-domain lexicon of New Testament Greek bundled with pyaegean (5,408 lemmas with English
glosses, CC0) — later Greek, not Mycenaean, so this is a hard, honest version of the test.
Null: the fields are shuffled among the Linear B terms (10,000), keeping every form match. Power: the same at Linear
A's number of usable terms. Writes data/language_test.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, sys, collections, unicodedata, random
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
g = {"__name__": "lib"}; exec(open(ROOT + "/analysis/cognate_scan.py").read().split('if __name__')[0], g)
render, key_list, la_syl, GREEK = g["render"], g["key_list"], g["la_syl"], g["GREEK"]
from concept_prior import FIELD
KEYS = {  # English gloss words that put a Greek lemma in a field
 "total, so much": r"\b(so (much|many|great)|as (much|many|great)|all|whole|total)\b",
 "owed, not delivered": r"\b(owe|debt|due|ought|lack|want(ing)?)\b",
 "delivery, payment, allocation": r"\b(giv(e|ing)|gift|pay|payment|deliver|buy|purchase|price|reward|wages|weigh|bring)\b",
 "land holding": r"\b(land|field|plot|seed|sow|lease|portion|possess|own|benefit|profit|inhabit|found|built?)\b",
 "occupation": r"\b(smith|shepherd|herd|tailor|sew|row|rower|fuller|weaver|worker|maker|craftsman|messenger|keeper|bee|honey)\b",
 "official, rank, community": r"\b(king|lord|ruler|chief|governor|follower|companion|people|elder|council|mayor|commander|royal)\b",
 "age or status group": r"\b(boy|girl|child|son|daughter|youth|maiden|slave|servant|bond)\b",
 "deity, cult": r"\b(god|goddess|divine|priest|priestess|holy|sacred|mistress|lady|zeus|temple|worship)\b",
 "commodity, material": r"\b(cloth|garment|bronze|copper|brass|oil|olive|linen|flax|wool|ivory|coriander|spice|purple|red)\b",
 "equipment, vessel, furniture": r"\b(wheel|chariot|table|footstool|sword|cup|vessel|helmet|rein|bridle|elm)\b",
 "quality, size, age (adjective)": r"\b(new|old|great(er)?|larg(e|er)|less(er)?|small(er)?|young|white|free|better|fitted|painted|yearly)\b",
 "time": r"\b(month|year|moon)\b",
 "function word (from, has, and, not ...)": r"\b(from|beside|by|with|have|has|hold|and|not|nor|upon|on|over|for|because|among|after|them|work|do)\b",
}
def greek_index():
    p = os.path.join(os.path.dirname(aegean.__file__), "data/bundled/greek/dodson.json"); E = json.load(open(p))["entries"]; I = collections.defaultdict(list)
    for e in E.values():
        w = "".join(c for c in unicodedata.normalize("NFD", e["lemma"].lower()) if unicodedata.category(c) != "Mn")
        sca = "".join(GREEK.get(c, "") for c in w)
        for k in key_list(render(sca)): I[k].append((e["lemma"], (e.get("gloss") or "") + "; " + (e.get("definition") or "")))
    return I
import os
def keys_of(word):
    s = [x.upper().replace("2", "₂").replace("3", "₃") for x in word.split("-")]; syl = [la_syl(x) for x in s]
    return key_list(syl) if all(syl) else []
def run(terms, I, n=10000, seed=1):
    """terms: {word: field}. Returns matches with a fitting gloss, against fields shuffled."""
    W = [w for w in terms if any(k in I for k in keys_of(w))]
    if not W: return dict(terms=len(terms), with_a_form_match=0, meaning_fits=0, shuffled_mean=0.0, p=1.0, examples=[])
    cand = {w: [gl for k in keys_of(w) for _, gl in I.get(k, [])] for w in W}
    hit = lambda w, f: any(re.search(KEYS[f], gl, re.I) for gl in cand[w])
    H = np.array([[hit(w, f) for f in KEYS] for w in W]); F = list(KEYS); fi = np.array([F.index(terms[w]) for w in W])
    obs = int(H[np.arange(len(W)), fi].sum()); rng = np.random.default_rng(seed)
    nl = np.array([H[np.arange(len(W)), rng.permutation(fi)].sum() for _ in range(n)])
    return dict(terms=len(terms), with_a_form_match=len(W), meaning_fits=obs, shuffled_mean=round(float(nl.mean()), 2), p=float(((nl >= obs).sum() + 1) / (n + 1)),
                examples=[(w, terms[w], next(l for k in keys_of(w) for l, gl in I.get(k, []) if re.search(KEYS[terms[w]], gl, re.I))) for w in W if hit(w, terms[w])][:25])
if __name__ == "__main__":
    I = greek_index(); T = {w: f for f, s in FIELD.items() for w in s.split()}
    out = {"Linear B terms against later Greek (Dodson)": run(T, I)}
    r = out["Linear B terms against later Greek (Dodson)"]; print({k: v for k, v in r.items() if k != "examples"}); print(r["examples"])
    # power at smaller sizes: random subsets of the terms
    pw = {}
    for m in (20, 40, 80):
        ps = []
        for s in range(200):
            sub = dict(random.Random(s).sample(sorted(T.items()), m)); ps.append(run(sub, I, 1000, s)["p"])
        pw[m] = round(float(np.mean(np.array(ps) < 0.05)), 2); print("power with", m, "terms:", pw[m])
    out["power: share of random subsets reaching p < 0.05"] = pw
    json.dump(out, open(ROOT + "/data/language_test.json", "w"), indent=1, ensure_ascii=False)
    # Linear A against the same Greek lexicon: only coarse fields are known (kind from the evidence store, 80%+)
    KEYS["LA transaction"] = "|".join(KEYS[k] for k in ("total, so much", "owed, not delivered", "delivery, payment, allocation"))
    KEYS["LA religious"] = "|".join(KEYS[k] for k in ("deity, cult", "delivery, payment, allocation"))
    KEYS["LA person"] = r"\b(man|woman|worker|servant|slave|boy|girl)\b"; KEYS["LA place"] = r"\b(city|town|village|mountain|place|land)\b"
    led = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
    TA = {w: "LA " + x["kind"] for w, x in led.items() if x["posterior"] >= .8 and x["kind"] in ("transaction", "religious")}
    for k in list(KEYS):
        if not k.startswith("LA ") : pass
    keep = {k: v for k, v in KEYS.items() if k in ("LA transaction", "LA religious", "LA person", "LA place")}
    KEYS.clear(); KEYS.update(keep)
    out["Linear A terms (transaction, religious at 80%+) against Greek"] = run(TA, I)
    r = out["Linear A terms (transaction, religious at 80%+) against Greek"]; print("Linear A", {k: v for k, v in r.items() if k != "examples"}, r["examples"])
    json.dump(out, open(ROOT + "/data/language_test.json", "w"), indent=1, ensure_ascii=False)
