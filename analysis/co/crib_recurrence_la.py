"""Plan P23 R16 (pre-registered 06:12Z): why do 7 of the 27 name-crib persons recur with varying numbers (R15)?
Words: every clean Linear A word with 2+ numbered uses (followed by a number, directly or after one logogram) on
documents of data/story_genres_la.json. For each word: same-findspot share and same-genre share over pairs of its
documents (findspot: data/objects.json, Villa/Casa merged as in co/fg_anchor_la.py; genre: guessed signature genre),
and whether its documents span 2+ sites. Statistic for the 7 recurring crib persons: mean same-findspot share, mean
same-genre share, share at 2+ sites; null: 7 words drawn at random from the other recurring words (10,000).
Reading: same office (high findspot/genre sharing, few sites) -> repeat listing of real persons; spread across sites
-> term or place. Writes data/crib_recurrence_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, itertools, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
GLA = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
ANC = json.load(open(ROOT + "/data/fg_anchor_la_r7.json"))["anchor_words"]
def place_of(f):
    if not f: return None
    return "Villa magazines" if f.startswith("Villa") else "Casa" if f.startswith("Casa") else f
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
U = collections.defaultdict(list)
for d in load_lineara():
    if d.id not in GLA: continue
    T = [x for x in d.tokens if x.kind.value != "separator"]
    for i, x in enumerate(T[:-1]):
        if x.kind.value != "word" or not clean(x.text): continue
        a = T[i + 1]; b = T[i + 2] if i + 2 < len(T) else None
        v = a.text if a.kind.value == "numeral" else b.text if (a.kind.value == "logogram" and b is not None and b.kind.value == "numeral") else None
        if v: U[x.text].append((d.id, v))
R = {}
for w, us in U.items():
    if len(us) < 2: continue
    docs = sorted({i for i, _ in us})
    pairs = list(itertools.combinations(docs, 2))
    fs = [place_of(O.get(a, {}).get("findspot")) == place_of(O.get(b, {}).get("findspot")) and place_of(O.get(a, {}).get("findspot")) is not None for a, b in pairs]
    gs = [GLA[a]["guessed"] == GLA[b]["guessed"] for a, b in pairs]
    R[w] = dict(uses=len(us), documents=len(docs), varies=len({v for _, v in us}) > 1, same_doc_only=len(docs) == 1,
                same_findspot=(sum(fs) / len(fs)) if pairs else None, same_genre=(sum(gs) / len(gs)) if pairs else None,
                sites=sorted({GLA[i]["site"] for i in docs}), crib_person=ANC.get(w) == "person")
T7 = [w for w, r in R.items() if r["crib_person"] and r["varies"]]; REST = [w for w, r in R.items() if not r["crib_person"]]
def summ(ws):
    m = lambda k: [R[w][k] for w in ws if R[w][k] is not None]
    f, g = m("same_findspot"), m("same_genre")
    return dict(words=len(ws), one_document_only=sum(R[w]["same_doc_only"] for w in ws), same_findspot=round(sum(f) / len(f), 3) if f else None,
                same_genre=round(sum(g) / len(g), 3) if g else None, two_plus_sites=round(sum(len(R[w]["sites"]) > 1 for w in ws) / len(ws), 3))
obs = summ(T7); rng = random.Random(16); N = 10000; cnt = collections.Counter()
for _ in range(N):
    s = summ(rng.sample(REST, len(T7)))
    for k in ("same_findspot", "same_genre", "two_plus_sites", "one_document_only"):
        if s[k] is not None and obs[k] is not None and s[k] >= obs[k]: cnt[k] += 1
out = dict(crib_persons_recurring=obs, other_recurring=summ(REST), p_greater={k: round((cnt[k] + 1) / (N + 1), 4) for k in ("same_findspot", "same_genre", "two_plus_sites", "one_document_only")},
           words={w: R[w] for w in T7})
print(json.dumps({k: v for k, v in out.items() if k != "words"}, indent=1)); print({w: (R[w]["documents"], R[w]["sites"]) for w in T7})
json.dump(out, open(ROOT + "/data/crib_recurrence_la.json", "w"), indent=1, ensure_ascii=False)
