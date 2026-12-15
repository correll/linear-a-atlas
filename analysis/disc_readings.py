"""The owner's proposal (8 Dec): generate many hypothetical readings of the Phaistos Disc that obey its exact
structure (61 words, the same word lengths, every one of its 45 signs always the same syllable, distinct signs
distinct syllables) from vocabularies attested at the time, and see how many there are.
Vocabularies: (1) every word form of the Linear B tablets (Mycenaean Greek, syllabic, all sites); (2) every word
form of Linear A (Minoan, read with Linear B values).
A reading = a one-to-one assignment of syllables to Disc signs. Its score = the number of distinct Disc words
(3+ signs) that become attested words, plus 0.25 for each 2-sign word. Simulated annealing from many starts; every
distinct set of matched words found at or near the best score is kept as a hypothesis.
'Making sense': the share of neighbouring matched words that also stand on one Linear B tablet together.
Controls: the same search, with the same effort, on scrambled Discs (signs shuffled over the text, word lengths
kept), and on a positive control: a Disc-shaped text made of real Linear B words (signs relabelled), whose true
reading is in the vocabulary. Writes data/disc_readings.json and data/disc_readings_list.tsv."""
import json, random, collections, math, sys, os, re
import aegean
ROOT = os.environ.get("ATLAS_ROOT", "/home/claude/linear-a-atlas")
DISC = json.load(open(os.environ.get("DISC_TEXT", ROOT + "/data/disc_text.json")))
DW = [tuple(s.zfill(2) for s in g if s not in ("46", "??")) for side in ("side_a", "side_b") for g in DISC[side]]
DW = [w for w in DW if w]
LBTAB = collections.defaultdict(set); LBC = collections.Counter()
for d in aegean.load("damos"):
    for t in d.tokens:
        if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?⌞⌟̣*]", t.text):
            w = tuple(t.text.split("-")); LBC[w] += 1; LBTAB[w].add(d.id.split(" ")[0] + re.sub(r"[a-e]$", "", d.id.split("+")[0]))
LAC = collections.Counter()
for d in aegean.load("lineara"):
    for w in d.words:
        s = tuple(x.lower() for x in w.signs)
        if len(s) >= 2 and not any(x.startswith("*") for x in s): LAC[s] += 1
def lexicon(C):
    L = set(C); syl = sorted({s for w in L for s in w}, key=lambda s: (-sum(C[w] for w in L if s in w), s)); return L, syl  # ties by name: set order differs between runs
def score(types, m, L):
    sc = 0.0
    for w in types:
        if tuple(m[s] for s in w) in L: sc += 1 if len(w) >= 3 else 0.25
    return sc
def anneal(text, L, syl, seed, steps=30000, keep_from=None):
    types = sorted(set(text)); signs = sorted({s for w in text for s in w}); rng = random.Random(seed)
    pool = syl[:max(len(signs) + 10, 70)]; vals = rng.sample(pool, len(signs)); m = dict(zip(signs, vals)); unused = [v for v in pool if v not in vals]
    cur = score(types, m, L); best = (cur, dict(m)); kept = {}
    for t in range(steps):
        T = 1.5 * (1 - t / steps) + 0.02; s = rng.choice(signs)
        if rng.random() < 0.6 and unused:
            k = rng.randrange(len(unused)); old = m[s]; m[s] = unused[k]; new = score(types, m, L)
            if new >= cur or rng.random() < math.exp((new - cur) / T): unused[k] = old; cur = new
            else: m[s] = old
        else:
            s2 = rng.choice(signs); m[s], m[s2] = m[s2], m[s]; new = score(types, m, L)
            if new >= cur or rng.random() < math.exp((new - cur) / T): cur = new
            else: m[s], m[s2] = m[s2], m[s]
        if cur > best[0]: best = (cur, dict(m))
        if keep_from is not None and cur >= keep_from and t > steps // 2:
            key = tuple(sorted("-".join(m[x] for x in w) for w in types if tuple(m[x] for x in w) in L and len(w) >= 3))
            if key not in kept: kept[key] = (cur, dict(m))
    return best, kept
def sense(text, m, L):
    """share of neighbouring matched word pairs (3+ signs) that share a Linear B tablet"""
    ws = [tuple(m[s] for s in w) for w in text]; ok = n = 0
    for a, b in zip(ws, ws[1:]):
        if a in L and b in L and len(a) >= 3 and len(b) >= 3: n += 1; ok += bool(LBTAB.get(a, set()) & LBTAB.get(b, set()))
    return ok, n
def render(text, m): return " | ".join("-".join(m[s] for s in w) for w in text)
def scramble(text, seed):
    rng = random.Random(seed); f = [s for w in text for s in w]; rng.shuffle(f); it = iter(f); return [tuple(next(it) for _ in w) for w in text]
if __name__ == "__main__":
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 100; NC = int(sys.argv[2]) if len(sys.argv) > 2 else 30; E = 8
    out = {"disc": dict(words=len(DW), types=len(set(DW)), signs=len({s for w in DW for s in w}), max_score=sum(1 if len(w) >= 3 else .25 for w in set(DW)))}
    rows = []
    for name, C in (("Linear B (Mycenaean Greek)", LBC), ("Linear A", LAC)):
        L, syl = lexicon(C); res = {"vocabulary_types": len(L)}
        # equal-effort comparison: E restarts each
        real = [anneal(DW, L, syl, 1000 + i)[0][0] for i in range(E)]
        scr = []
        for j in range(NC):
            S = scramble(DW, 7000 + j); scr.append(max(anneal(S, L, syl, 9000 + 100 * j + i)[0][0] for i in range(E)))
        res["equal_effort"] = dict(restarts=E, real_best=max(real), scrambled_best_mean=round(sum(scr) / len(scr), 2), scrambled_best_max=max(scr),
                                   scrambled_at_least_real=sum(x >= max(real) for x in scr), scrambled_runs=NC)
        # hypothesis generation on the real Disc
        allkept = {}; bests = []
        for i in range(R):
            (b, m), kept = anneal(DW, L, syl, 20000 + i, keep_from=max(real) - 2); bests.append(b); allkept.update(kept)
        top = max(bests); res["generation"] = dict(starts=R, best_score=top, distinct_readings_within_2_of_best=len(allkept))
        for key, (sc, m) in sorted(allkept.items(), key=lambda x: -x[1][0])[:5000]:
            ok, n = sense(DW, m, L) if name.startswith("Linear B") else (0, 0)
            rows.append((name, sc, ok, n, len(key), render(DW, m)))
        out[name] = res; print(name, json.dumps(res), flush=True)
    # positive control: a Disc-shaped text of real Linear B words (same lengths, same repeat pattern), signs relabelled
    rng = random.Random(5); L, syl = lexicon(LBC); by = collections.defaultdict(list)
    for w in sorted(L):  # sorted: set order differs between runs
        if len(w) <= 7: by[len(w)].append(w)
    pc = []
    for j in range(10):
        types = sorted(set(DW)); pick = {}; used = set()
        for w in types:
            c = rng.choice(by[len(w)]); pick[w] = c
        text = [pick[w] for w in DW]; signs = sorted({s for w in text for s in w}); ids = {s: f"x{i}" for i, s in enumerate(signs)}
        T = [tuple(ids[s] for s in w) for w in text]; truth = score(sorted(set(T)), {ids[s]: s for s in signs}, L)
        found = max(anneal(T, L, syl, 30000 + 100 * j + i)[0][0] for i in range(E)); pc.append((truth, found))
    out["positive_control"] = dict(texts=10, note="Disc-shaped texts of real Linear B words (random words of the right lengths; each syllable is one sign, so the true reading obeys the one-to-one rule; it uses more distinct signs than the Disc)", true_score_mean=round(sum(a for a, b in pc) / 10, 2), found_mean=round(sum(b for a, b in pc) / 10, 2))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    json.dump(out, open(os.environ.get("OUT", ROOT + "/data/disc_readings.json"), "w"), indent=1, ensure_ascii=False)
    with open(os.environ.get("OUT_TSV", ROOT + "/data/disc_readings_list.tsv"), "w") as f:
        f.write("vocabulary\tscore\tneighbour_pairs_sharing_a_tablet\tneighbour_pairs\tmatched_words_3plus\treading\n")
        for r in rows: f.write("\t".join(map(str, r)) + "\n")
