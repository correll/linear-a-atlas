"""Per-artifact sense score and a global score that one gibberish artifact pulls down hard (owner's request,
8 Dec). Input: a kind for every word (person, place, title, goods, transaction, religious, function, qualifier,
or unknown). Each artifact with at least MINW words is scored in [0, 1]:

  accounts (2+ entries with a quantity):
    every word gets a consistency value — 1 fits the slot, 0 violates it, 0.5 unknown kind:
      entry with a quantity: person / place / title / goods fit; a transaction word fits only as the first or last
        entry (a heading or a total), and a total fits fully only if the sum checks where it can be checked;
        religious / function / qualifier words do not fit an entry slot (function/qualifier get 0.5 in Greek-style
        phrases, i.e. when followed by another word);
      word without a quantity: heading (first word) — anything but religious fits; inside the list —
        transaction, place, title, function, qualifier fit (sub-headings, debts, phrases); a lone person mid-list
        does not; religious never fits.
    document score = mean consistency x list homogeneity (share of entries of the commonest entry kind, softened
    as 0.5 + 0.5 x share).
  offering texts (on offering objects, not lists): known formula words in their usual order and the other words
    as place / religious / person (the variable slot) fit; an entry-like word (person in a list) does not.

Global score = power mean of the document scores with exponent -2 (a single document near 0 drags it down),
reported with the geometric mean, the minimum and the share of documents below 0.3 ('gibberish').
Controls: kinds shuffled among word types (same kind frequencies), and Linear B with gold kinds vs shuffled."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random, sys, math
import numpy as np, aegean
ROOT = ROOT + "/"
ENTRY_OK = {"person", "place", "title", "goods"}
INSIDE_OK = {"transaction", "place", "title", "function", "qualifier", "goods"}
FORMULA = ["A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE"]
FR = {"¹⁄₂": .5, "¹⁄₄": .25, "¹⁄₃": 1 / 3, "¹⁄₈": .125, "³⁄₄": .75}
def docs(corpus, keep=lambda i: True):
    O = {o["id"]: o for o in json.load(open(ROOT + "data/objects.json"))} if corpus == "lineara" else {}
    out = []
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]
        out.append((d.id, T, O.get(d.id, {}).get("group") == "Religious / votive"))
    return out
def qty(T, i):
    a = T[i + 1] if i + 1 < len(T) else None; b = T[i + 2] if i + 2 < len(T) else None
    if a is not None and a.kind.value == "numeral": return a, i + 1
    if a is not None and a.kind.value == "logogram" and b is not None and b.kind.value == "numeral": return b, i + 2
    return None, None
def value(T, j):
    v, ok = 0.0, False
    while j < len(T) and T[j].kind.value == "numeral":
        x = T[j].text
        if x.isdigit(): v += int(x); ok = True
        elif x in FR: v += FR[x]; ok = True
        else: return None
        j += 1
    return v if ok else None
def doc_score(T, votive, kind):
    W = [i for i, t in enumerate(T) if t.kind.value == "word"]
    E = [i for i in W if qty(T, i)[0] is not None]
    damaged = any(t.kind.value == "unknown" or "[" in t.text or "]" in t.text for t in T)
    vals = []
    if votive and len(E) < 2:                                    # offering text
        pos = [FORMULA.index(T[i].text) for i in W if T[i].text in FORMULA]
        for i in W:
            w = T[i].text; k = kind.get(w, "unknown")
            if w in FORMULA: vals.append(1.0)
            elif k == "unknown": vals.append(0.5)
            else: vals.append(1.0 if k in ("place", "religious", "person") else 0.0)
        order = 1.0 if pos == sorted(pos) else 0.5
        return float(np.mean(vals)) * order if vals else None
    if len(E) < 2: return None
    ek = []
    for j, i in enumerate(W):
        w = T[i].text; k = kind.get(w, "unknown")
        if k == "unknown": vals.append(0.5); continue
        if i in E:
            first, last = i == E[0], i == E[-1]
            if k in ENTRY_OK: vals.append(1.0); ek.append(k)
            elif k == "transaction":
                if last and len(E) >= 3 and not damaged:
                    prev = [value(T, qty(T, e)[1]) for e in E[:-1]]; tot = value(T, qty(T, i)[1])
                    vals.append(1.0 if None not in prev and tot is not None and abs(sum(prev) - tot) <= 0.5 else 0.6)
                else: vals.append(1.0 if (first or last) else 0.2)
            elif k in ("function", "qualifier"): vals.append(0.5 if (i + 1 < len(T) and T[i + 1].kind.value == "word") else 0.3)
            else: vals.append(0.0)
        else:
            if i == W[0]: vals.append(0.0 if k == "religious" else 1.0)
            elif k in INSIDE_OK: vals.append(1.0)
            elif k == "person": vals.append(0.3)
            else: vals.append(0.0)
    hom = (collections.Counter(ek).most_common(1)[0][1] / len(ek)) if ek else 1.0
    return float(np.mean(vals)) * (0.5 + 0.5 * hom)
# ---------------------------------------------------------------- v2: learned slot fit (pointwise information)
def slots(T, votive):
    """slot of every word token: head, entry, close, inside, phrase (followed by another word), offering"""
    W = [i for i, t in enumerate(T) if t.kind.value == "word"]; E = [i for i in W if qty(T, i)[0] is not None]
    out = []
    for i in W:
        if votive and len(E) < 2: s = "offering"
        elif i in E: s = "close" if (i == E[-1] and len(E) >= 3) else "entry"
        elif i == W[0]: s = "head"
        elif i + 1 < len(T) and T[i + 1].kind.value == "word": s = "phrase"
        else: s = "inside"
        out.append((T[i].text, s))
    return out
def learn_slots(D, kind, minw=1):
    c = collections.defaultdict(collections.Counter); tot = collections.Counter()
    for _, T, vot in D:
        for w, s in slots(T, vot):
            if w in kind: c[kind[w]][s] += 1; tot[s] += 1
    n = sum(tot.values()); S = list(tot)
    P = {k: {s: (c[k][s] + 0.5) / (sum(c[k].values()) + 0.5 * len(S)) for s in S} for k in c}
    Ps = {s: tot[s] / n for s in S}
    return P, Ps
def doc_score2(T, vot, kind, P, Ps):
    v = [math.log2(P[kind[w]][s] / Ps[s]) for w, s in slots(T, vot) if w in kind and kind[w] in P and s in Ps]
    if len(v) < 2: return None, 0
    m = float(np.mean(v)); return 2 ** m / (1 + 2 ** m), len(v)
def global_score2(D, kind, P, Ps, minw):
    S = {}
    for i, T, vot in D:
        if sum(t.kind.value == "word" for t in T) < minw: continue
        s, n = doc_score2(T, vot, kind, P, Ps)
        if s is not None: S[i] = s
    v = np.array(list(S.values()))
    return dict(documents=len(v), power_mean_m2=round(float(np.mean(v ** -2) ** -0.5), 3), geometric=round(float(np.exp(np.mean(np.log(v)))), 3),
                minimum=round(float(v.min()), 3), below_chance_share=round(float((v < 0.5).mean()), 3), gibberish_share=round(float((v < 0.35).mean()), 3)), S
def global_score(D, kind, minw):
    S = {}
    for i, T, vot in D:
        if sum(t.kind.value == "word" for t in T) < minw: continue
        s = doc_score(T, vot, kind)
        if s is not None: S[i] = max(s, 0.01)
    v = np.array(list(S.values()))
    if not len(v): return None, S
    return dict(documents=len(v), power_mean_m2=round(float(np.mean(v ** -2) ** -0.5), 3), geometric=round(float(np.exp(np.mean(np.log(v)))), 3),
                minimum=round(float(v.min()), 3), gibberish_share=round(float((v < 0.3).mean()), 3), mean=round(float(v.mean()), 3)), S
def shuffled_kinds(kind, rng):
    ws = list(kind); ks = [kind[w] for w in ws]; rng.shuffle(ks); return dict(zip(ws, ks))
if __name__ == "__main__":
    MINW = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    rng = random.Random(5); out = {"min_words": MINW}
    LAB = json.load(open(ROOT + "data/roles3.json"))["labelled"]
    lex = json.load(open(ROOT + "data/combined_kinds.json"))["lexicon"]
    kindA = {w: k for w, k in lex.items() if k != "unknown"}; kindA.update(LAB)
    for w in json.load(open(ROOT + "data/formula_slot2.json"))["slot2"]: kindA.setdefault(w, "place")
    DA = docs("lineara")
    g, S = global_score(DA, kindA, MINW); out["Linear A, combined kinds"] = g
    nulls = [global_score(DA, shuffled_kinds(kindA, rng), MINW)[0] for _ in range(1000)]
    out["Linear A, kinds shuffled among words (1,000)"] = {k: round(float(np.mean([n[k] for n in nulls])), 3) for k in g}
    out["Linear A, p (power mean, shuffled >= real)"] = float((sum(n["power_mean_m2"] >= g["power_mean_m2"] for n in nulls) + 1) / 1001)
    out["Linear A, worst documents"] = sorted(((round(v, 3), i) for i, v in S.items()))[:15]
    sys.path.insert(0, ROOT + "analysis"); from lb_gold import GOLD
    DB = docs("damos", lambda i: i[:2] in ("KN", "PY"))
    gb, SB = global_score(DB, GOLD, MINW); out["Linear B, gold kinds"] = gb
    nb = [global_score(DB, shuffled_kinds(GOLD, rng), MINW)[0] for _ in range(200)]
    out["Linear B, kinds shuffled (200)"] = {k: round(float(np.mean([n[k] for n in nb])), 3) for k in gb}
    # v2: slot fit learned from the kinds themselves (Linear B from gold, Linear A from the outside labels)
    P, Ps = learn_slots(DA, LAB)
    g2, S2 = global_score2(DA, kindA, P, Ps, MINW); out["v2 Linear A, combined kinds"] = g2
    n2 = [global_score2(DA, shuffled_kinds(kindA, rng), P, Ps, MINW)[0] for _ in range(1000)]
    out["v2 Linear A, kinds shuffled (1,000)"] = {k: round(float(np.mean([n[k] for n in n2])), 3) for k in g2}
    out["v2 Linear A, p (power mean)"] = float((sum(n["power_mean_m2"] >= g2["power_mean_m2"] for n in n2) + 1) / 1001)
    out["v2 Linear A, worst documents"] = sorted(((round(v, 3), i) for i, v in S2.items()))[:12]
    PB, PsB = learn_slots(DB, GOLD)
    gb2, _ = global_score2(DB, GOLD, PB, PsB, MINW); out["v2 Linear B, gold kinds"] = gb2
    nb2 = [global_score2(DB, shuffled_kinds(GOLD, rng), PB, PsB, MINW)[0] for _ in range(200)]
    out["v2 Linear B, kinds shuffled (200)"] = {k: round(float(np.mean([n[k] for n in nb2])), 3) for k in gb2}
    out["v2 Linear B, p (power mean)"] = float((sum(n["power_mean_m2"] >= gb2["power_mean_m2"] for n in nb2) + 1) / 201)
    for k, v in out.items(): print(k, v)
    json.dump(dict(out, linear_a_documents=S, linear_a_documents_v2=S2), open(ROOT + f"data/doc_score_min{MINW}.json", "w"), indent=1, ensure_ascii=False)
