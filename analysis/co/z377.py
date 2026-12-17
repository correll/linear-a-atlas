"""Z377 (key data/z377_key.json): where does the gain from tying tablets that share words or a room come from, and does it hold when whole hands are
resampled? Own code for the inference (repeated best choice from the kinds told by the signs, 20 random orders, no annealing); documents, kinds told by
the signs and rooms as in co/factor_graph_lb.py, weights fixed at its Knossos values (word 2, room 0.5). Pylos, with the table from signs to kinds
learned at Knossos. Writes data/z377_result.json. 'dry': numbers of words and tablets only."""
import os, sys, re, json, math, random, collections, io, contextlib
import numpy as np, aegean
os.environ["NORELIG"] = "1"   # as everywhere in the paper since Z338: no word of the answer key enters the kinds told by the signs (missing in the first run)
ROOT = os.environ["ATLAS_ROOT"]; sys.path[:0] = [ROOT + "/analysis", ROOT + "/analysis/co"]; ONLY_SIZES = "dry" in sys.argv[1:]; ORDERS = 20; C, RM = 2.0, 0.5
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as G
def room(f): m = re.match(r"(PY|KN),?\s*([^—\-]+)", f or ""); return m and m.group(1) + " " + m.group(2).strip().rstrip(",")
D = {"KN": [], "PY": []}
for d in aegean.load("damos"):
    s = d.id[:2]; t = G.truth(d.id) if s in D else None
    if t and any(x.kind.value in ("logogram", "word") for x in d.tokens): D[s].append(dict(id=d.id, kind=t, sign=G.guess(d), room=room(getattr(d.meta, "findspot", None)), hand=getattr(d.meta, "scribe", None), words=sorted({x.text for x in d.tokens if x.kind.value == "word" and "-" in x.text and not re.search(r"[\[\]̣?]", x.text)})))
KINDS = sorted({x["kind"] for v in D.values() for x in v}); ct = collections.Counter((x["sign"], x["kind"]) for x in D["KN"]); n = collections.Counter(x["sign"] for x in D["KN"]); P = D["PY"]
LOG = np.array([[math.log((ct[(x["sign"], k)] + 1) / (n[x["sign"]] + len(KINDS))) for k in KINDS] for x in P]); Y = np.array([KINDS.index(x["kind"]) for x in P])
on = collections.defaultdict(list); [on[w].append(i) for i, x in enumerate(P) for w in x["words"]]; on = {w: v for w, v in on.items() if len(v) > 1}; top = {w: max(collections.Counter(Y[v]).values()) / len(v) for w, v in on.items()}
SETS = {"all words": on, "words on 20 tablets or fewer": {w for w in on if len(on[w]) <= 20}, "words on more than 20": {w for w in on if len(on[w]) > 20}, "more than 20, at least 70% of one kind": {w for w in on if len(on[w]) > 20 and top[w] >= .7}, "more than 20, less than 70% of one kind": {w for w in on if len(on[w]) > 20 and top[w] < .7}}
if ONLY_SIZES: print("tablets", len(P), "with a hand", sum(bool(x["hand"]) for x in P), "hands", len({x["hand"] for x in P if x["hand"]}), {k: len(v) for k, v in SETS.items()}); sys.exit()
rooms = collections.defaultdict(list); [rooms[x["room"]].append(i) for i, x in enumerate(P) if x["room"]]
def solve(words, seed):
    g = LOG.argmax(1); use = [[w for w in x["words"] if w in words] for x in P]; R = random.Random(f"377/{seed}"); order = list(range(len(P)))
    cw = {w: np.bincount(g[on[w]], minlength=len(KINDS)) for w in words}; cr = {r: np.bincount(g[v], minlength=len(KINDS)) for r, v in rooms.items()}
    for _ in range(50):
        R.shuffle(order); moved = 0
        for i in order:
            s = LOG[i].copy()
            for w in use[i]: s[cw[w].argmax()] += C
            r = P[i]["room"]
            if r: s[cr[r].argmax()] += RM
            k = int(s.argmax())
            if k != g[i]:
                moved += 1
                for w in use[i]: cw[w][g[i]] -= 1; cw[w][k] += 1
                if r: cr[r][g[i]] -= 1; cr[r][k] += 1
                g[i] = k
        if not moved: break
    return g == Y
base = (LOG.argmax(1) == Y).astype(float); U = collections.defaultdict(list); [U["hand " + str(x["hand"]) if x["hand"] else x["id"]].append(i) for i, x in enumerate(P)]; U = {k: np.array(v) for k, v in U.items()}; key = sorted(U); rng = np.random.default_rng(377)
out = dict(test="Z377", tablets=len(P), from_signs=round(float(base.mean()), 4), units_resampled=len(key), cells={})
for name, ws in SETS.items():
    H = np.array([solve(ws, s) for s in range(ORDERS)]).astype(float); d = H.mean(0) - base; su = np.array([d[U[k]].sum() for k in key]); nu = np.array([len(U[k]) for k in key]); J = rng.integers(0, len(key), (10000, len(key))); b = su[J].sum(1) / nu[J].sum(1); o = np.argsort(-su)
    out["cells"][name] = dict(words=len(ws), right=round(float(H.mean()), 4), over_orders=[round(float(H.mean(1).min()), 4), round(float(H.mean(1).max()), 4)], gain=round(float(d.mean()), 4), ci95=[round(float(q), 4) for q in np.quantile(b, [.025, .975])], net_tablets=round(float(d.sum()), 1), largest_hands={key[i]: round(float(su[i]), 1) for i in o[:3]}, gain_without_largest=round(float((d.sum() - su[o[0]]) / (len(P) - nu[o[0]])), 4))
out["frequent_words"] = {w: [len(on[w]), KINDS[int(np.bincount(Y[on[w]]).argmax())], round(top[w], 2)] for w in sorted(SETS["words on more than 20"], key=lambda w: -len(on[w]))}
LA = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; lw = collections.defaultdict(list); [lw[w].append(LA[o["id"]]["guessed"]) for o in json.load(open(ROOT + "/data/objects.json")) if o["id"] in LA for w in set((o.get("words") or "").split()) if "-" in w]
out["linear_a_words_on_ten_or_more"] = {w: dict(tablets=len(v), kinds=dict(collections.Counter(v).most_common())) for w, v in sorted(lw.items(), key=lambda x: -len(x[1])) if len(v) >= 10}
c = out["cells"]; a = c["all words"]; out["verdict"] = "HOLDS" if a["ci95"][0] > 0 else "NOT SHOWN"; out["predictions"] = dict(P1=a["ci95"][0] <= 0, P2=c["words on more than 20"]["gain"] >= .8 * a["gain"], P3=c["more than 20, at least 70% of one kind"]["gain"] > c["more than 20, less than 70% of one kind"]["gain"])
json.dump(out, open(ROOT + "/data/z377_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
