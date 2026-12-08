"""A stronger Disc reading generator: place whole vocabulary words into the Disc's word types (beam search).
Word types are taken longest and most-constrained first; for each, every vocabulary word of the same length and the
same repeat pattern that agrees with the syllables already fixed (and uses no syllable already given to another
sign) is a candidate, and leaving the type unread is always allowed. The beam keeps the best partial readings.
Score as in disc_readings.py (1 per matched type of 3+ signs, 0.25 per 2-sign type).
Validated first on a positive control (Disc-shaped texts of real Linear B words, signs relabelled); then the real
Disc and scrambled Discs at equal effort. Writes data/disc_solver.json and data/disc_solver_readings.tsv."""
import json, random, collections, os, re, sys, time
import disc_readings as D
ROOT = D.ROOT
def pattern(w):
    seen = {}; return tuple(seen.setdefault(s, len(seen)) for s in w)
def build_index(L):
    I = collections.defaultdict(list)
    for w in L: I[(len(w), pattern(w))].append(w)
    return I
def order_types(text):
    types = sorted(set(text), key=lambda w: (-len(w), w)); done = []; placed = set(); rest = types[:]
    while rest:
        w = max(rest, key=lambda w: (len(set(w) & placed), len(w))); rest.remove(w); done.append(w); placed |= set(w)
    return done
def solve(text, I, beam=300, seed=0, keep=50):
    rng = random.Random(seed); types = order_types(text)
    states = [(0.0, rng.random(), {}, frozenset(), ())]   # score, tiebreak, mapping, used syllables, matched types
    for w in types:
        cand = I.get((len(w), pattern(w)), []); val = 1.0 if len(w) >= 3 else 0.25; new = []
        for sc, tb, m, used, mt in states:
            new.append((sc, rng.random(), m, used, mt))                       # leave unread
            fixed = [(i, m[s]) for i, s in enumerate(w) if s in m]
            free = [s for s in dict.fromkeys(w) if s not in m]
            for c in cand:
                if any(c[i] != x for i, x in fixed): continue
                add = {}
                ok = True
                for i, s in enumerate(w):
                    if s in m: continue
                    if s in add: continue
                    if c[i] in used: ok = False; break
                    add[s] = c[i]
                if not ok or len(set(add.values())) < len(add): continue
                m2 = dict(m); m2.update(add); new.append((sc + val, rng.random(), m2, used | frozenset(add.values()), mt + (w,)))
        new.sort(key=lambda x: (-x[0], x[1])); states = []
        seen = set()
        for st in new:
            k = (round(st[0], 2), tuple(sorted(st[2].items())))
            if k in seen: continue
            seen.add(k); states.append(st)
            if len(states) >= beam: break
    return [(sc, m) for sc, tb, m, used, mt in states[:keep]]
def positive_texts(L, n, seed, frac=1.0):
    """Disc-shaped texts of real vocabulary words: each Disc word type replaced by a random word of the same length and
    repeat pattern; returned with signs relabelled. The true reading scores the maximum unless two types share a word."""
    rng = random.Random(seed); I = build_index(L); byL = collections.defaultdict(list); out = []
    for w in L: byL[len(w)].append(w)
    for j in range(n):
        types = sorted(set(D.DW)); pick = {w: rng.choice(I.get((len(w), pattern(w))) or byL[len(w)]) for w in types}
        SYL = sorted({s for x in L for s in x})
        for w in types:
            if rng.random() > frac:                       # an unknown word (a name not in the vocabulary): random syllables
                while True:
                    x = tuple(rng.choice(SYL) for _ in w)
                    if x not in L: break
                pick[w] = x
        text = [pick[w] for w in D.DW]; syl = sorted({s for w in text for s in w}); ids = {s: f"x{i}" for i, s in enumerate(syl)}
        T = [tuple(ids[s] for s in w) for w in text]; truth = {ids[s]: s for s in syl}
        out.append((T, truth))
    return out
if __name__ == "__main__":
    B = int(sys.argv[1]) if len(sys.argv) > 1 else 300; NS = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    out = {}; rows = []
    for vocab, label, C in (("LB", "Linear B (Mycenaean Greek)", D.LBC), ("LA", "Linear A", D.LAC)):
        L, _ = D.lexicon(C); I = build_index(L); res = {"vocabulary_types": len(L), "beam": B}
        if vocab == "LB":
            pc = []
            for T, truth in positive_texts(L, 5, 11) + positive_texts(L, 5, 12, frac=0.5) + positive_texts(L, 5, 13, frac=0.25):
                t0 = time.time(); best = solve(T, I, B)[0]; ts = D.score(sorted(set(T)), truth, L)
                agree = sum(best[1].get(k) == v for k, v in truth.items()) / len(truth)
                pc.append(dict(true_score=ts, found=best[0], syllables_right=round(agree, 3), seconds=round(time.time() - t0, 1))); print("positive", pc[-1], flush=True)
            res["positive_control"] = pc
        t0 = time.time(); real = solve(D.DW, I, B); res["real_best"] = real[0][0]; res["seconds"] = round(time.time() - t0, 1)
        for sc, m in real[:50]:
            full = {s: m.get(s, "?") for w in D.DW for s in w}; rows.append((label, sc, D.render(D.DW, full)))
        scr = []
        for j in range(NS):
            S = D.scramble(D.DW, 70000 + j); scr.append(solve(S, I, B)[0][0])
        res["scrambled"] = dict(runs=NS, best_mean=round(sum(scr) / NS, 2), best_max=max(scr), at_least_real=sum(x >= res["real_best"] for x in scr))
        out[label] = res; print(label, json.dumps(res), flush=True)
    json.dump(out, open(os.environ.get("OUT", ROOT + "/data/disc_solver.json"), "w"), indent=1, ensure_ascii=False)
    with open(os.environ.get("OUT_TSV", ROOT + "/data/disc_solver_readings.tsv"), "w") as f:
        f.write("vocabulary\tscore\treading (? = sign left unread)\n")
        for r in rows: f.write("\t".join(map(str, r)) + "\n")
