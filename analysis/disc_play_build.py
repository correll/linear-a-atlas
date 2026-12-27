"""Data for the interactive page disc.html, from the corpus and data/disc_examples.json. Writes data/disc_play.json."""
import collections, json, disc_davis49 as D
E = json.load(open(D.ROOT + "/data/disc_examples.json")); G = E["glyphs"]; H = E["hidden"][0]; back = str.maketrans("₂₃", "23")
src = collections.defaultdict(lambda: collections.defaultdict(list)); refs = {tuple(p) for p in E["hidden_reference_pairs"]}
for d in D.aegean.load("lineara"):
    for w in d.words:
        for p in set(zip(w.signs, w.signs[1:])):
            if p[0] in D.VI and p[1] in D.VI: src[p]["-".join(w.signs)].append(d.id)
def pairs(keep):                                  # "A KA": [commonest word with the pair, a document, number of documents]
    out = {}
    for p, W in sorted(src.items()):
        if keep(p): w = max(sorted(W), key=lambda w: len(W[w])); out[" ".join(p)] = [w, sorted(set(W[w]))[0], len({i for v in W.values() for i in v})]
    return out
sides = [["-".join(w) for w in ([s.zfill(2) for s in g if s not in ("46", "??")] for g in D.DISC[k])] for k in ("side_a", "side_b")]
used = sorted({s for w in H["words"] for s in w.split("-")})
out = dict(values=D.VALUES, disc=dict(sides=sides, glyphs={s: chr(0x101D0 + int(s) - 1) for s in D.DAVIS49}, davis=D.DAVIS49, shape=D.SHAPE15, pairs=pairs(lambda p: True)),
           la=dict(sides=[H["words"][:31], H["words"][31:]], glyphs={s: G.get(s) or G.get(s.translate(back)) or "" for s in used}, fixed=H["fixed"], hidden_pairs=[" ".join(p) for p in sorted(refs)]),
           correct=[round(100 * min(E["truth_shares"])), round(100 * max(E["truth_shares"]))])
json.dump(out, open(D.ROOT + "/data/disc_play.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(out["disc"]["pairs"]), len(refs), [s for s, g in out["la"]["glyphs"].items() if not g], out["correct"], [len(x) for x in sides], len(refs - set(src)))
