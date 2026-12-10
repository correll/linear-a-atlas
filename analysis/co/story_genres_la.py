"""Plan P12 W4: one genre per Linear A document, with probabilities calibrated on Linear B. Each Linear A document
(clay tablets and other administrative texts; sealing devices and votive objects are genre-defined by object type and
left out) gets ONE signature genre by the same first-fit order as the Linear B gate (co/story_genres_lb.py), with Linear
A sign equivalents (livestock *21-*23, cloth *164, vessels *4xx, metal *118 talent, offerings by libation-formula word).
Its probability of each TRUE genre is then read from the Linear B confusion matrix, P(true | guessed) with add-one
smoothing: a genre signature that was right 87% of the time on Linear B is trusted that much here. This assumes Linear A
scribes mixed genres on a document about as Linear B scribes did (an assumption, stated in the output).
Writes data/story_genres_la.json: per-document probabilities and expected genre counts."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
FORMULA = {"A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE", "I-DA-MA-TE"}
fam = lambda t: re.split(r"[+:;]", t)[0]
LB = json.load(open(ROOT + "/data/story_genres_lb.json"))
GEN = sorted({k.split(" | ")[1] for k in LB["confusion"]})
def guess(d):
    T = [t for t in d.tokens if t.kind.value != "separator"]
    L = {fam(t.text) for t in T if t.kind.value == "logogram"}; W = [t.text for t in T if t.kind.value == "word"]
    run = best = 0
    for i, t in enumerate(T[:-1]):
        run = run + 1 if t.kind.value == "word" and T[i + 1].kind.value == "numeral" and T[i + 1].text == "1" else (0 if t.kind.value == "word" else run); best = max(best, run)
    if set(W) & FORMULA or any("*301-WA" in w for w in W): return "offerings"
    if "*118" in L: return "metal"
    if L & {"*164", "TELA", "HIDE"}: return "cloth"
    if any(re.match(r"^\*4\d\d", l) for l in L): return "vessels"
    if any(re.match(r"^\*2[123][FM]?$", l) for l in L) or L & {"CAP", "OVIS", "BOS", "SUS"}: return "livestock"
    if L & {"CYP", "*304", "*308", "AROM"}: return "aromatics"
    if L & {"OLE", "NI", "VIN", "OLIV"}: return "oil, figs, rations"
    if L & {"GRA", "HORD"}: return "grain and land"
    if L & {"VIR", "MUL"} or best >= 3: return "people"
    return "other"
def post(g):
    row = {t: LB["confusion"].get(f"{g} | {t}", 0) + 1 for t in GEN}; n = sum(row.values())
    return {t: round(v / n, 3) for t, v in row.items()}
docs = {}; exp = collections.Counter(); guessed = collections.Counter()
for d in load_lineara():
    o = O.get(d.id, {})
    if o.get("group") in ("Sealing devices", "Religious / votive"): continue
    if not any(t.kind.value in ("logogram", "word") for t in d.tokens): continue
    g = guess(d); p = post(g); guessed[g] += 1
    for t, v in p.items(): exp[t] += v
    docs[d.id] = dict(guessed=g, site=o.get("site"), p=p)
out = dict(documents=len(docs), assumption="Linear A scribes mixed genres on one document about as Linear B scribes did",
           guessed=dict(guessed.most_common()), expected_true=dict((k, round(v, 1)) for k, v in exp.most_common()),
           trust={g: post(g)[g] for g in GEN}, by_document=docs)
print(json.dumps({k: out[k] for k in ("documents", "guessed", "expected_true", "trust")}, indent=0))
json.dump(out, open(ROOT + "/data/story_genres_la.json", "w"), indent=1, ensure_ascii=False)
