"""The owner's procedure (8 Dec): read the Phaistos Disc word by word, picking each word at random from the Linear B
vocabulary, biased by what we know of the language, under the Disc's constraint (each of its 45 signs always the
same syllable, different signs different syllables). Then translate and check whether the result makes sense.
Bias for the next word: how common it is on the tablets, and how often it follows the previous word (or a word of
the same kind: name, place, title, goods, transaction ...) on a Linear B tablet. A word may also be left unread
(a name or word not in the vocabulary), with a fixed weight.
Translation: the pyaegean Linear B glossary (149 words with English glosses), plus the project's Linear B key for
names, places, titles and other kinds; anything else is shown as 'unglossed'.
'Makes sense' is scored automatically (share of words read, share translated, how Linear-B-like the word sequence is)
and the same is done for scrambled Discs; the best readings are then read and judged by hand.
Writes data/disc_samples.json and data/disc_samples.tsv."""
import json, random, collections, math, os, re, sys, time
import aegean
import disc_readings as D
sys.path.insert(0, os.path.join(D.ROOT, "analysis")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = D.ROOT
GL = json.load(open(os.path.join(os.path.dirname(aegean.__file__), "data/bundled/linearb/lexicon.json")))
GLOSS = {tuple(k.lower().split("-")): v.get("gloss", "") for k, v in GL.items()}
try:
    from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
    KIND = {tuple(w.split("-")): k for w, k in {**SERIES_GOLD, **GOLD}.items()}
except Exception as e:
    print("kind key not loaded:", e); KIND = {}
try:
    import importlib.util as _u
    _sp = _u.spec_from_file_location("cp", os.path.join(os.path.dirname(os.path.abspath(__file__)), "concept_prior.py")); _cp = _u.module_from_spec(_sp); _sp.loader.exec_module(_cp)
    FIELDOF = {tuple(w.split("-")): f for f, s in _cp.FIELD.items() for w in s.split()}
except Exception as e:
    print("fields not loaded:", e); FIELDOF = {}
# word sequences on Linear B tablets (for the bias)
FREQ = collections.Counter(); BI = collections.Counter(); KB = collections.Counter(); KU = collections.Counter()
for d in aegean.load("damos"):
    prev = None
    for t in d.tokens:
        if t.kind.value != "word" or "-" not in t.text: continue
        w = tuple(t.text.split("-"))
        if not all(re.fullmatch(r"[a-z]+[0-9]?", x) for x in w): prev = None; continue
        FREQ[w] += 1
        if prev: BI[(prev, w)] += 1; KB[(KIND.get(prev, "?"), KIND.get(w, "?"))] += 1
        KU[KIND.get(w, "?")] += 1; prev = w
TOT = sum(FREQ.values())
def weight(prev, w):
    f = FREQ[w] / TOT; b = BI[(prev, w)] / max(FREQ[prev], 1) if prev else 0.0
    k = KB[(KIND.get(prev, "?"), KIND.get(w, "?"))] / max(KU[KIND.get(prev, "?")], 1) if prev else 0.0
    return f * (1 + 50 * b + 2 * k)
def gloss(w):
    if w is None: return "[unread]"
    if w in GLOSS: return GLOSS[w].split(",")[0].strip()
    if w in FIELDOF: return "(" + FIELDOF[w].split(",")[0] + " word)"
    k = KIND.get(w)
    if k: return {"person": "(a man's or woman's name)", "place": "(a place)", "title": "(a title or trade)", "goods": "(a commodity)", "transaction": "(an accounting term)", "religious": "(a deity or cult word)", "qualifier": "(an adjective)", "function": "(a small word)"}.get(k, f"({k})")
    return "(unglossed word)"
def sample(text, L, I, rng, unread=0.3):
    m = {}; used = set(); words = []; prev = None; cache = {}
    for w in text:
        if w in cache: words.append(cache[w]); prev = cache[w] or prev; continue
        cand = []; wts = []
        for c in I.get((len(w), D_pattern(w)), []):
            ok = True; add = {}
            for s, x in zip(w, c):
                if s in m:
                    if m[s] != x: ok = False; break
                elif s in add:
                    if add[s] != x: ok = False; break
                elif x in used: ok = False; break
                else: add[s] = x
            if ok and len(set(add.values())) == len(add): cand.append((c, add)); wts.append(weight(prev, c))
        tot = sum(wts); choice = None
        if cand and rng.random() > unread * (1 if tot > 0 else 1):
            r = rng.random() * tot; acc = 0
            for (c, add), wt in zip(cand, wts):
                acc += wt
                if acc >= r: choice = c; m.update(add); used |= set(add.values()); break
        cache[w] = choice; words.append(choice); prev = choice or prev
    return words, m
def D_pattern(w):
    seen = {}; return tuple(seen.setdefault(s, len(seen)) for s in w)
def sense(words):
    read = [w for w in words if w]; n = len(words)
    tr = [w for w in read if w in GLOSS or w in KIND or w in FIELDOF]
    lp = 0.0; k = 0
    for a, b in zip(words, words[1:]):
        if a and b: lp += math.log((BI[(a, b)] + 0.01) / (FREQ[a] + 1)); k += 1
    return dict(read=round(len(read) / n, 3), translated=round(len(tr) / n, 3), adjacent_pairs_seen_on_tablets=sum(1 for a, b in zip(words, words[1:]) if a and b and BI[(a, b)] > 0), mean_logp=round(lp / k, 2) if k else None)
if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000; NS = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
    L = set(FREQ); I = collections.defaultdict(list)
    for w in L: I[(len(w), D_pattern(w))].append(w)
    rng = random.Random(1); res = {}; rows = []
    for name, maker in (("real Disc", lambda j: D.DW), ("scrambled Discs", lambda j: D.scramble(D.DW, 500000 + j))):
        S = []; t0 = time.time(); n = N if name == "real Disc" else NS
        for j in range(n):
            text = maker(j); words, m = sample(text, L, I, rng); s = sense(words); S.append(s)
            if name == "real Disc": rows.append((s, words))
        agg = {k: round(sum(x[k] for x in S if x[k] is not None) / max(1, sum(x[k] is not None for x in S)), 3) for k in S[0]}
        res[name] = dict(samples=n, mean=agg, seconds=round(time.time() - t0, 1)); print(name, res[name], flush=True)
    # best real-Disc samples by an automatic 'sense' score: words read, translated, and pairs seen on tablets
    key = lambda r: (r[0]["adjacent_pairs_seen_on_tablets"], r[0]["translated"], r[0]["read"])
    rows.sort(key=key, reverse=True)
    res["best_real"] = [dict(**s, reading=" ".join("-".join(w) if w else "_" for w in words), english=" | ".join(gloss(w) for w in words)) for s, words in rows[:25]]
    json.dump(res, open(os.environ.get("OUT", ROOT + "/data/disc_samples.json"), "w"), indent=1, ensure_ascii=False)
    with open(os.environ.get("OUT_TSV", ROOT + "/data/disc_samples.tsv"), "w") as f:
        f.write("read\ttranslated\tpairs_seen_on_tablets\treading\tenglish\n")
        for s, words in rows[:10000]:
            f.write(f"{s['read']}\t{s['translated']}\t{s['adjacent_pairs_seen_on_tablets']}\t" + " ".join("-".join(w) if w else "_" for w in words) + "\t" + " | ".join(gloss(w) for w in words) + "\n")
