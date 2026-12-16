"""Plan P15 G11: does the word-class layer carry from one archive to another? Inside Linear B: slot tables, class prior
and P(genre | class) are learned from the gold words of one site (counting only that site's occurrences) and tested on
gold words found ONLY at the other site (so no word is seen in training). Genres at both sites are the G1 inferred
genres (signature calibrated on the other site, shared-word and room ties). Wide key (hand key + series persons and
places + rare descriptive words). Compared with: commonest class at the test site, and 5-fold cross-validation inside
the test site on the same test words (the within-archive rate). Writes data/fg_transfer_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, math, random, collections, sys, io, contextlib
_os.environ["GOLDSET"] = "hand" if _os.environ.get("HANDONLY") else "wide"; _os.environ["KEEP"] = "1"   # P27 W4: HANDONLY=1 uses the hand key
sys.path.insert(0, ROOT + "/analysis/co")
# reuse data building and genre inference from the word-class script without running its evaluation
src = open(ROOT + "/analysis/co/factor_graph_words_lb.py").read().split("folds = [gold_types")[0]
ns = {"__name__": "fgw", "__file__": ROOT + "/analysis/co/factor_graph_words_lb.py"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "fgw", "exec"), ns)
if _os.environ.get("NOTIES"): ns["C_W"] = ns["E_R"] = 0.0   # Z354: document kinds from the signs alone, without the ties by shared words and rooms (check run only)
D, GOLD, CLS, GEN, clean = ns["D"], ns["GOLD"], ns["CLS"], ns["GEN"], ns["clean"]
by_site = collections.defaultdict(list)
for i, x in enumerate(D): by_site[x["site"]].append(i)
G0 = [None] * len(D)
for s, idx in by_site.items():
    for i, k in zip(idx, ns["infer_genres"]([D[i] for i in idx])): G0[i] = k
def tables(types, idx):
    slot = collections.defaultdict(collections.Counter); gen = collections.defaultdict(collections.Counter); pri = collections.Counter(); tt = set(types)
    for i in idx:
        for w, fs in D[i]["occ"]:
            if w in tt:
                c = GOLD[w]; pri[c] += 1; gen[c][G0[i]] += 1
                for f in fs: slot[c][f] += 1
    V = {f for c in slot for f in slot[c]}
    LS = {c: {f: math.log((slot[c][f] + 1) / (sum(slot[c].values()) + len(V))) for f in V} for c in CLS}
    LG = {c: {g: math.log((gen[c][g] + 1) / (sum(gen[c].values()) + len(GEN))) for g in GEN} for c in CLS}
    LP = {c: math.log((pri[c] + 1) / (sum(pri.values()) + len(CLS))) for c in CLS}
    return LS, LG, LP
def classify(types, idx, LS, LG, LP, lam):
    occ = collections.defaultdict(list); tt = set(types)
    for i in idx:
        for w, fs in D[i]["occ"]:
            if w in tt: occ[w].append((i, fs))
    return {w: max(CLS, key=lambda c: LP[c] + sum(sum(LS[c].get(f, 0) for f in fs) + lam * LG[c][G0[i]] for i, fs in occ[w])) for w in types}
acc = lambda p: round(sum(p[w] == GOLD[w] for w in p) / max(1, len(p)), 3)
words_at = {s: {w for i in idx for w in D[i]["words"] if w in GOLD} for s, idx in by_site.items()}
out = {}
for tr, te in (("KN", "PY"), ("PY", "KN")):
    test = sorted(words_at[te] - words_at[tr]); train = sorted(words_at[tr])
    LS, LG, LP = tables(train, by_site[tr])
    xs, xg = classify(test, by_site[te], LS, LG, LP, 0), classify(test, by_site[te], LS, LG, LP, 1)
    # within-archive 5-fold on the same test words (training words: other gold words of the test site)
    ws, wg = {}, {}
    folds = [test[k::5] for k in range(5)]
    for f in folds:
        trw = [w for w in words_at[te] if w not in set(f)]; L1, L2, L3 = tables(trw, by_site[te])
        ws.update(classify(f, by_site[te], L1, L2, L3, 0)); wg.update(classify(f, by_site[te], L1, L2, L3, 1))
    base = collections.Counter(GOLD[w] for w in test).most_common(1)[0]
    out[f"{tr} -> {te}"] = dict(train_words=len(train), test_words=len(test), test_class_mix=dict(collections.Counter(GOLD[w] for w in test).most_common()),
        commonest=[base[0], round(base[1] / len(test), 3)], transfer_slot=acc(xs), transfer_slot_genre=acc(xg), within_slot=acc(ws), within_slot_genre=acc(wg))
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/" + _os.environ.get("OUTF", "fg_transfer_lb") + ".json", "w"), indent=1)
