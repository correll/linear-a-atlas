"""Plan P0: the factor interface. One feature extractor runs on any aegean corpus, so every factor is measured the
same way on Linear B and on Linear A. Each factor maps a word to one categorical value from its usage:
  quantity   the commonest thing after the word: nothing, 1, 2-9, 10-99, 100+, or a commodity sign
  position   share of its occurrences as the first word of a document (never / sometimes / mostly)
  spread     number of documents (1, 2-3, 4-9, 10+)
  sites      one site or several
  length     signs in the word (2, 3, 4+)
  support    found on clay accounts only, or also on non-administrative objects (Linear A: Z- documents)
Likelihoods P(value | kind) come from Linear B gold (hand key + series key; kinds mapped to person / place /
transaction / religious / other) and from Linear A's own anchors, combined with shrinkage:
  P(v | k) = (n_LA(v, k) + m * P_LB(v | k)) / (n_LA(k) + m)
so the Linear B table is a prior that Linear A's labelled words can pull away from. Words are then scored with
naive Bayes (factors assumed independent; a known over-confidence, so probabilities are recalibrated below).
Gate G5 (transfer): leave-one-out on Linear A's anchors must beat the commonest kind. m is fixed in advance at 10;
other values are reported as sensitivity. Writes data/factors.json."""
# P27 W7: HANDONLY=1 drops lb_gold_series (format-defined persons) and writes *_handkey.json
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, sys, collections, math
import aegean
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from tokens import sign_class   # goods and vessel signs written as words are not words (co/tokens.py)
KINDS = ["person", "place", "transaction", "religious", "other"]
MAP_LB = {"person": "person", "title": "person", "function": "person", "place": "place", "transaction": "transaction", "religious": "religious", "qualifier": "other", "goods": "other"}
M_FIXED = 10
def qclass(t):
    if t is None: return "nothing"
    if t.kind.value == "logogram": return "commodity sign"
    if t.kind.value == "numeral":
        try: n = int(re.sub(r"\D", "", t.text) or 0)
        except ValueError: return "nothing"
        return "1" if n == 1 else "2-9" if n < 10 else "10-99" if n < 100 else "100+"
    return "nothing"
def extract(docs, site_of, nonadmin):
    occ = collections.defaultdict(list)
    for d in docs:
        toks = [t for t in d.tokens if t.kind.value in ("word", "logogram", "numeral")]
        first = next((i for i, t in enumerate(toks) if t.kind.value == "word"), None)
        for i, t in enumerate(toks):
            if t.kind.value != "word" or "-" not in t.text or sign_class(t.text): continue
            nxt = toks[i + 1] if i + 1 < len(toks) else None
            occ[t.text].append(dict(doc=d.id, site=site_of(d.id), first=i == first, q=qclass(nxt), z=nonadmin(d.id)))
    F = {}
    for w, oc in occ.items():
        q = collections.Counter(o["q"] for o in oc).most_common(1)[0][0]
        fs = sum(o["first"] for o in oc) / len(oc); nd = len({o["doc"] for o in oc})
        F[w] = dict(quantity=q, position="never" if fs == 0 else "mostly" if fs >= .5 else "sometimes",
                    spread="1" if nd == 1 else "2-3" if nd <= 3 else "4-9" if nd <= 9 else "10+",
                    sites="one" if len({o["site"] for o in oc}) == 1 else "several",
                    length=str(min(len(w.split("-")), 4)).replace("4", "4+"), support="other objects" if any(o["z"] for o in oc) else "accounts only")
    return F
FACTORS = ["quantity", "position", "spread", "sites", "length", "support"]
if _os.environ.get("NOLENGTH"): FACTORS = [f for f in FACTORS if f != "length"]   # S12: drop word length (the G14 artifact)
def table(F, lab):
    T = {f: collections.defaultdict(collections.Counter) for f in FACTORS}; n = collections.Counter()
    for w, k in lab.items():
        if w not in F: continue
        n[k] += 1
        for f in FACTORS: T[f][k][F[w][f]] += 1
    return T, n
def probs(T_lb, n_lb, T_la, n_la, m, values):
    P = {}
    for f in FACTORS:
        P[f] = {}
        for k in KINDS:
            vals = values[f]; lb = {v: (T_lb[f][k][v] + .5) / (n_lb[k] + .5 * len(vals)) for v in vals}
            P[f][k] = {v: (T_la[f][k][v] + m * lb[v]) / (n_la[k] + m) if (n_la[k] + m) > 0 else lb[v] for v in vals}
    return P
def posterior(Fw, P, prior):
    lp = {k: math.log(prior[k]) + sum(math.log(max(P[f][k][Fw[f]], 1e-6)) for f in FACTORS) for k in KINDS}
    mx = max(lp.values()); z = sum(math.exp(v - mx) for v in lp.values())
    return {k: math.exp(v - mx) / z for k, v in lp.items()}
def ablation(FA, FB, gold, anc, values, m=M_FIXED):
    """Leave-one-out accuracy with each factor dropped in turn (the 'support' factor may echo how some anchors were
    labelled: formula words are on offering objects by definition)."""
    global FACTORS
    full = list(FACTORS); out = {}
    for drop in [None] + full:
        FACTORS = [f for f in full if f != drop]
        T_lb, n_lb = table(FB, gold); ok = 0
        for w, k in anc.items():
            rest = {x: y for x, y in anc.items() if x != w}; T_la, n_la = table(FA, rest); P = probs(T_lb, n_lb, T_la, n_la, m, values)
            nn = collections.Counter(rest.values()); prior = {kk: (nn[kk] + 1) / (len(rest) + len(KINDS)) for kk in KINDS}
            po = posterior(FA[w], P, prior); ok += max(po, key=po.get) == k
        out["all factors" if drop is None else "without " + drop] = round(ok / len(anc), 3)
    FACTORS = full
    return out
if __name__ == "__main__":
    from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
    from anchors import anchors
    lb_docs = [d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")]
    FB = extract(lb_docs, lambda i: i[:2], lambda i: " Z" in i)
    gold = {w: MAP_LB[k] for w, k in {**({} if _os.environ.get('HANDONLY') else SERIES_GOLD), **GOLD}.items() if k in MAP_LB}
    la_docs = list(aegean.load("lineara"))
    if _os.environ.get("NOOFFER"):   # P27 W11: drop documents on non-administrative objects (offering words get their own kind elsewhere)
        _OB = {o["id"]: str(o.get("object", "")) for o in json.load(open(ROOT + "/data/objects.json"))}
        la_docs = [d for d in la_docs if _OB.get(d.id, "").startswith(("Tablet", "Nodule", "Roundel", "Sealing", "Lames", "3-sided bar", "4-sided bar", "Label"))]
    O = {o["id"]: o["site"] for o in json.load(open(ROOT + "/data/objects.json"))}
    site = lambda i: O.get(i, re.match(r"[A-Z]+", i).group(0))
    FA = extract(la_docs, site, lambda i: re.search(r"[A-Z]Z[a-g]", i) is not None)
    anc = {w: k for w, (k, s) in anchors().items() if w in FA}
    values = {f: sorted({F[w][f] for F in (FA, FB) for w in F}) for f in FACTORS}
    T_lb, n_lb = table(FB, gold)
    out = {"linear_b_gold_words_with_usage": sum(n_lb.values()), "linear_a_anchors_with_usage": len(anc), "anchor_kinds": dict(collections.Counter(anc.values())),
           "m_fixed": M_FIXED, "likelihoods_linear_b": {f: {k: dict(T_lb[f][k]) for k in KINDS} for f in FACTORS}}
    # G5: leave-one-out on Linear A anchors, for several m (m fixed in advance = 10)
    res = {}
    for m in (0, 2, 5, 10, 20, 50, 1e9):
        rows = []
        for w, k in anc.items():
            rest = {x: y for x, y in anc.items() if x != w}
            T_la, n_la = table(FA, rest)
            P = probs(T_lb, n_lb, T_la, n_la, m, values)
            nn = collections.Counter(rest.values()); prior = {kk: (nn[kk] + 1) / (len(rest) + len(KINDS)) for kk in KINDS}
            po = posterior(FA[w], P, prior); best = max(po, key=po.get); rows.append((w, k, best, po[best]))
        acc = sum(a == b for _, a, b, _ in rows) / len(rows); hi = [r for r in rows if r[3] >= .8]
        res["LB only" if m >= 1e9 else f"m={m:g}"] = dict(accuracy=round(acc, 3), n_80plus=len(hi), accuracy_80plus=round(sum(a == b for _, a, b, _ in hi) / len(hi), 3) if hi else None,
                                                          errors=[(w, a, b, round(p, 2)) for w, a, b, p in rows if a != b][:15])
    maj = max(collections.Counter(anc.values()).values()) / len(anc)
    out["G5"] = dict(majority_baseline=round(maj, 3), by_m=res, passed=res[f"m={M_FIXED}"]["accuracy"] > maj, hit_rate_80plus=res[f"m={M_FIXED}"]["accuracy_80plus"])
    for k, v in res.items(): print(f"{k:8s} LOO accuracy {v['accuracy']:.3f}  80%+: {v['n_80plus']} right {v['accuracy_80plus']}")
    print("majority baseline", round(maj, 3), "-> G5", "PASSED" if out["G5"]["passed"] else "failed")
    # scrambled control (G4): anchors' kinds shuffled among them; LOO accuracy should fall to about the baseline
    import random
    sc = []
    for s in range(20):
        ks = list(anc.values()); random.Random(s).shuffle(ks); sh = dict(zip(anc, ks)); ok = 0
        for w, k in sh.items():
            rest = {x: y for x, y in sh.items() if x != w}; T_la, n_la = table(FA, rest); P = probs(T_lb, n_lb, T_la, n_la, M_FIXED, values)
            nn = collections.Counter(rest.values()); prior = {kk: (nn[kk] + 1) / (len(rest) + len(KINDS)) for kk in KINDS}
            po = posterior(FA[w], P, prior); ok += max(po, key=po.get) == k
        sc.append(ok / len(sh))
    out["G4_shuffled_anchor_kinds_accuracy"] = round(sum(sc) / len(sc), 3); print("shuffled-kind control", out["G4_shuffled_anchor_kinds_accuracy"])
    # scrambled corpus (G4): every word token moved to a random word slot anywhere in Linear A (slot, neighbours and
    # document kept); anchors keep their kinds but their usage is now random
    from types import SimpleNamespace as NS
    slots = [(di, ti) for di, d in enumerate(la_docs) for ti, t in enumerate(d.tokens) if t.kind.value == "word" and "-" in t.text]
    scr = []
    for s_ in range(10):
        texts = [la_docs[di].tokens[ti].text for di, ti in slots]; random.Random(100 + s_).shuffle(texts); fill = dict(zip(slots, texts))
        SD = [NS(id=d.id, tokens=[NS(kind=t.kind, text=fill.get((di, ti), t.text)) for ti, t in enumerate(d.tokens)]) for di, d in enumerate(la_docs)]
        FS = extract(SD, site, lambda i: re.search(r"[A-Z]Z[a-g]", i) is not None); ancS = {w: k for w, k in anc.items() if w in FS}; ok = 0
        for w, k in ancS.items():
            rest = {x: y for x, y in ancS.items() if x != w}; T_la, n_la = table(FS, rest); P = probs(T_lb, n_lb, T_la, n_la, M_FIXED, values)
            nn = collections.Counter(rest.values()); prior = {kk: (nn[kk] + 1) / (len(rest) + len(KINDS)) for kk in KINDS}
            po = posterior(FS[w], P, prior); ok += max(po, key=po.get) == k
        scr.append(ok / len(ancS))
    out["G4_scrambled_corpus_accuracy"] = round(sum(scr) / len(scr), 3); print("scrambled-corpus control", out["G4_scrambled_corpus_accuracy"])
    # all Linear A words with m fixed, using every anchor
    T_la, n_la = table(FA, anc); P = probs(T_lb, n_lb, T_la, n_la, M_FIXED, values)
    nn = collections.Counter(anc.values()); prior = {k: (nn[k] + 1) / (len(anc) + len(KINDS)) for k in KINDS}
    lex = {}
    for w in FA:
        po = posterior(FA[w], P, prior); b = max(po, key=po.get); lex[w] = dict(kind=b, p=round(po[b], 3), features=FA[w], anchor=anc.get(w))
    out["linear_a"] = dict(words=len(lex), at_80=sum(1 for x in lex.values() if x["p"] >= .8 and not x["anchor"]), kinds_at_80=dict(collections.Counter(x["kind"] for x in lex.values() if x["p"] >= .8 and not x["anchor"])))
    out["lexicon"] = lex
    print(out["linear_a"])
    out["ablation"] = ablation(FA, FB, gold, anc, values)
    anc2 = {w: k for w, k in anc.items() if k != "religious"}
    out["ablation_without_religious_anchors"] = dict(ablation(FA, FB, gold, anc2, values), majority=round(max(collections.Counter(anc2.values()).values()) / len(anc2), 3))
    print("ablation", out["ablation"]); print("without religious anchors", out["ablation_without_religious_anchors"])
    json.dump(out, open(ROOT + "/data/factors" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ("_nooffer" if _os.environ.get("NOOFFER") else "") + ("_nolength" if _os.environ.get("NOLENGTH") else "") + ".json", "w"), indent=1, ensure_ascii=False)

