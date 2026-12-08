"""Rank the generated Disc readings (disc_readings.py) with what the project has found, and check the ranking
against readings of scrambled Discs ranked the same way. Components (each turned into a percentile among all
readings, then averaged):
  vocab      matched attested words (the search score)
  sense      neighbouring matched words that share a Linear B tablet (Linear B vocabulary only)
  shape      how many of Davis's 14 shape matches the reading keeps (sign looks like a Linear A sign -> same value)
  pairs      share of the Disc's distinct sign pairs whose syllables also follow each other inside Linear A words
             (Linear A syllabotactics; cf. Davis's test)
  vowels     closeness to Linear A's vowel profile (findings 'vowelposition'): o rare; e and o more often at the end
  place      matched words attested near Phaistos (Linear A: Phaistos or Haghia Triada; Linear B: Knossos rather than
             Pylos), since names and words stay at their site (findings 'locality', 'knossosnames')
Writes data/disc_ranked.json and data/disc_ranked_top.tsv."""
import json, random, collections, os, re, sys
import aegean
import disc_readings as D
ROOT = D.ROOT
SHAPE = {"19": "da", "31": "ku", "34": "pi", "12": "qe", "45": "ra2", "22": "sa", "35": "te", "25": "*86",
         "08": "i", "16": "ki", "29": "ma", "23": "na", "36": "ni", "07": "ti"}
LAP = set(); LASITE = collections.defaultdict(set); vstart = collections.Counter(); vend = collections.Counter(); vall = collections.Counter()
for d in aegean.load("lineara"):
    for w in d.words:
        s = [x.lower() for x in w.signs]
        LAP.update(zip(s, s[1:])); LASITE[tuple(s)].add(d.meta.site)
        if len(s) >= 3:
            v = [x[-1] for x in s if x[-1] in "aeiou"]
            if v: vstart[s[0][-1]] += 1; vend[s[-1][-1]] += 1
        vall.update(x[-1] for x in s if x[-1] in "aeiou")
tot = sum(vall.values()); LA_O = vall["o"] / tot
LBSITE = collections.defaultdict(set)
for d in aegean.load("damos"):
    for t in d.tokens:
        if t.kind.value == "word" and "-" in t.text: LBSITE[tuple(t.text.split("-"))].add(d.id[:2])
def components(text, m, L, vocab):
    types = sorted(set(text)); ws = [tuple(m[s] for s in w) for w in text]
    vocab_sc = D.score(types, m, L); ok, n = D.sense(text, m, L) if vocab == "LB" else (0, 0)
    shape = sum(m.get(k) == v for k, v in SHAPE.items())
    P = {(a, b) for w in text for a, b in zip(w, w[1:])}; pairs = sum((m[a], m[b]) in LAP for a, b in P) / len(P)
    sy = [x for w in ws for x in w]; o = sum(x.endswith("o") for x in sy) / max(len(sy), 1)
    endv = [w[-1][-1:] for w in ws if len(w) >= 3]; e_end = sum(v in "eo" for v in endv) / max(len(endv), 1)
    vowels = -abs(o - LA_O) + 0.5 * e_end
    matched = [w for w in set(ws) if w in L and len(w) >= 3]
    if vocab == "LA": place = sum(bool(LASITE[w] & {"Phaistos", "Haghia Triada"}) for w in matched)
    else: place = sum(("KN" in LBSITE[w]) - ("PY" in LBSITE[w] and "KN" not in LBSITE[w]) for w in matched)
    return dict(vocab=vocab_sc, sense=(ok / n if n else 0.0), shape=shape, pairs=round(pairs, 3), vowels=round(vowels, 3), place=place)
def parse(text, reading):
    m = {}
    for w, r in zip(text, reading.split(" | ")):
        for s, x in zip(w, r.split("-")): m[s] = x
    return m
def pct(vals):
    srt = sorted(vals); return [sum(v2 <= v for v2 in srt) / len(srt) for v in vals]
if __name__ == "__main__":
    NS = int(sys.argv[1]) if len(sys.argv) > 1 else 10; ST = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    rows = [l.rstrip("\n").split("\t") for l in open(os.environ.get("IN_TSV", ROOT + "/data/disc_readings_list.tsv"))][1:]
    out = {}
    for vocab, label, C in (("LB", "Linear B (Mycenaean Greek)", D.LBC), ("LA", "Linear A", D.LAC)):
        L, syl = D.lexicon(C)
        R = [(r[5], components(D.DW, parse(D.DW, r[5]), L, vocab), "real") for r in rows if r[0] == label]
        # scrambled Discs: best-of-search readings, ranked in the same pool
        for j in range(NS):
            S = D.scramble(D.DW, 70000 + j); kept = {}
            for i in range(ST):
                (b, m), k = D.anneal(S, L, syl, 80000 + 100 * j + i, keep_from=0); kept.update({key: v for key, v in k.items() if v[0] >= b - 2})
            for key, (sc, m) in list(kept.items())[:200]: R.append((D.render(S, m), components(S, m, L, vocab), "scrambled"))
        keys = ["vocab", "sense", "shape", "pairs", "vowels", "place"] if vocab == "LB" else ["vocab", "shape", "pairs", "vowels", "place"]
        P = {k: pct([c[k] for _, c, _ in R]) for k in keys}
        comp = [sum(P[k][i] for k in keys) / len(keys) for i in range(len(R))]
        order = sorted(range(len(R)), key=lambda i: -comp[i])
        top = order[:100]; real_top = sum(R[i][2] == "real" for i in top); real_share = sum(r[2] == "real" for r in R) / len(R)
        out[label] = dict(readings_real=sum(r[2] == "real" for r in R), readings_scrambled=sum(r[2] == "scrambled" for r in R),
                          real_share_of_pool=round(real_share, 3), real_share_of_top100=real_top / 100,
                          best=[dict(rank=n + 1, origin=R[i][2], composite=round(comp[i], 3), **R[i][1], reading=R[i][0]) for n, i in enumerate(order[:20])])
        print(label, {k: v for k, v in out[label].items() if k != "best"}, flush=True)
        with open(os.environ.get("OUT_TSV", ROOT + "/data/disc_ranked_top.tsv"), "a") as f:
            for n, i in enumerate(order[:200]):
                c = R[i][1]; f.write("\t".join(map(str, [label, n + 1, R[i][2], round(comp[i], 3)] + [c[k] for k in ("vocab", "sense", "shape", "pairs", "vowels", "place")] + [R[i][0]])) + "\n")
    json.dump(out, open(os.environ.get("OUT", ROOT + "/data/disc_ranked.json"), "w"), indent=1, ensure_ascii=False)
