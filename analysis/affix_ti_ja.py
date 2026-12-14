"""Test two affixes from the literature (Valério 2007; Younger; Salgarella 2024): suffix -TI (variant -TE) 'from, of'
and prefix JA- 'to, at' (also A- and I-). (1) Pairing: how many words B occur together with B+affix in the corpus,
compared with every other syllable used the same way (each syllable as a suffix or a prefix gives its own count;
rank of -TI / JA- among syllables of similar frequency, and a shuffle control: syllables of the corpus words permuted
within word length, 10,000 times). (2) Position: are -TI words more often the first word of their document (a heading)
than other words? Linear B control for (1): the same counts on Knossos words.
Writes data/affix_ti_ja.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, random, sys
sys.path.insert(0, ROOT + "/analysis"); import aegean
def vocab_la():
    O = json.load(open(ROOT + "/data/objects.json")); seqs = []
    for o in O:
        ws = [w.replace("₂", "2").replace("₃", "3") for w in (o.get("words") or "").split() if "-" in w and "[" not in w and "?" not in w and "+" not in w]
        if ws: seqs.append(ws)
    return seqs
def vocab_lb():
    seqs = []
    for d in aegean.load("damos"):
        if not d.id.startswith("KN"): continue
        ws = [t.text.upper() for t in d.tokens if t.kind.value == "word" and "-" in t.text and "[" not in t.text]
        if ws: seqs.append(ws)
    return seqs
def pairs(V, aff, where):
    n = 0; ex = []
    for w in V:
        s = w.split("-")
        if len(s) < 2: continue
        if where == "suffix" and s[-1] == aff:
            b = "-".join(s[:-1])
            if b in V: n += 1; ex.append((b, w))
        if where == "prefix" and s[0] == aff:
            b = "-".join(s[1:])
            if b in V: n += 1; ex.append((b, w))
    return n, sorted(ex)                     # sorted: the examples must not depend on set (hash) order
def table(V):
    syl = collections.Counter(x for w in V for x in w.split("-"))
    res = {}
    for where in ("suffix", "prefix"):
        res[where] = {a: pairs(V, a, where)[0] for a in syl if syl[a] >= 5}
    return res, syl
def shuffle_null(V, aff, where, N=10000, seed=11):
    rng = random.Random(seed); bylen = collections.defaultdict(list)
    Vs = sorted(V)
    for w in Vs: bylen[len(w.split("-"))].append(w.split("-"))
    pool = [x for w in Vs for x in w.split("-")]; obs = pairs(V, aff, where)[0]; ge = 0; tot = 0
    for _ in range(N):
        rng.shuffle(pool); i = 0; V2 = set()
        for w in Vs:
            k = len(w.split("-")); V2.add("-".join(pool[i:i + k])); i += k
        c = pairs(V2, aff, where)[0]; tot += c; ge += c >= obs
    return obs, round(tot / N, 2), round((ge + 1) / (N + 1), 4)
if __name__ == "__main__":
    out = {}
    for name, seqs in (("Linear A", vocab_la()), ("Linear B Knossos", vocab_lb())):
        V = {w for s in seqs for w in s}; T, syl = table(V); r = {}
        for where, affs in (("suffix", ["TI", "TE", "JA", "NA", "RE"]), ("prefix", ["JA", "A", "I", "U", "DA"])):
            ranked = sorted(T[where].items(), key=lambda x: (-x[1], x[0]))   # ties by sign name, not by hash order
            for a in affs:
                if a not in syl: continue
                obs, exp, p = shuffle_null(V, a, where, N=2000 if name != "Linear A" else 10000)
                r[f"{where} {a}"] = dict(pairs=obs, expected=exp, p=p, rank=[k for k, _ in ranked].index(a) + 1 if a in T[where] else None,
                                         of=len(ranked), examples=pairs(V, a, where)[1][:12])
        out[name] = dict(n_words=len(V), tests=r)
        print("==", name, len(V), "distinct words")
        for k, v in r.items(): print(f"   {k:10s} pairs {v['pairs']:3d} vs {v['expected']:5.2f}  p={v['p']}  rank {v['rank']}/{v['of']}  e.g. {v['examples'][:5]}")
    # position: -TI words as first word of a document (heading) in Linear A
    seqs = vocab_la(); first = collections.Counter(); allc = collections.Counter()
    for s in seqs:
        for i, w in enumerate(s):
            k = "ends -TI/-TE" if w.split("-")[-1] in ("TI", "TE") else "other"
            allc[k] += 1; first[k] += i == 0
    pos = {k: dict(first=first[k], all=allc[k], share_first=round(first[k] / allc[k], 3)) for k in allc}
    # permutation of the -TI label among words of the same documents
    lab = [(i == 0, w.split("-")[-1] in ("TI", "TE")) for s in seqs for i, w in enumerate(s)]
    obs = sum(1 for f, t in lab if f and t); rng = random.Random(4); tl = [t for f, t in lab]; ge = 0
    for _ in range(10000):
        rng.shuffle(tl); ge += sum(1 for (f, _), t in zip(lab, tl) if f and t) >= obs
    pos["p_more_often_first"] = round((ge + 1) / 10001, 4); out["position"] = pos; print("position:", pos)
    json.dump(out, open(ROOT + "/data/affix_ti_ja.json", "w"), indent=1, ensure_ascii=False)
