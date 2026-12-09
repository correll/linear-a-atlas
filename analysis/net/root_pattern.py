"""Does Linear A show Semitic-style root-and-pattern morphology? A direct test of Davis's (2026, ch. 2) diagnostic: an
Afroasiatic language inflects verbs by changing stem-internal vowels as well as by affixes (ablaut/concatenative
fusion); Indo-European and the agglutinative languages of the region mostly do not. Written in a CV syllabary, internal
vowel change shows up as word types with the same consonants and the same final sign that differ only in the vowels
of earlier syllables (Hebrew respelled: KA-TA-PA / KO-TE-PA style pairs).
Measure, on m word types (the Linear A vocabulary size) drawn without replacement, NRES draws:
  internal-vowel partner share = share of word types (3+ signs) that have such a partner
  ratio = that share over its mean in NP vowel-shuffled copies of the same draw (each syllable keeps its consonant,
          vowels are permuted among the syllables of that word-length class, so the baseline keeps the vowel and
          consonant frequencies but loses any pairing of words by vowel pattern)
Final-syllable changes are excluded on purpose: they are ordinary suffix alternation, which Greek, Linear B and
Linear A all show. Corpora from analysis/net/candidate_corpora.py. Writes data/root_pattern.json."""
import os, sys, json, random, re, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
sys.path.insert(0, ROOT + "/analysis/net")
from candidate_corpora import C, KIND
NRES = int(os.environ.get("NRES", 10000)); NP = int(os.environ.get("NP", 3)); STREAM = os.environ.get("STREAM", "")
M = len(C["Linear A"])
def cv(s):
    m = re.match(r"^(.*?)([AEIOU])(\d?)$", s)
    return (m.group(1) + m.group(3), m.group(2)) if m else (s, "")
def share(V):
    g = collections.defaultdict(set); n = 0
    for w in V:
        if len(w) < 3: continue
        p = [cv(x) for x in w[:-1]]; g[(len(w), tuple(c for c, _ in p), w[-1])].add(tuple(v for _, v in p)); n += 1
    return sum(len(s) for s in g.values() if len(s) >= 2) / n if n else float("nan")
def shuffled(V, r):
    by = collections.defaultdict(list)
    for w in V: by[len(w)].append(w)
    out = []
    for L, ws in by.items():
        vow = [cv(x)[1] for w in ws for x in w[:-1]]; r.shuffle(vow); i = 0
        for w in ws:
            new = []
            for x in w[:-1]:
                c, v = cv(x); new.append(c + vow[i] if v else x); i += 1
            out.append(tuple(new) + (w[-1],))
    return out
def summ(v):
    v = np.array([x for x in v if x == x]); return dict(mean=round(float(v.mean()), 4), p5=round(float(np.percentile(v, 5)), 4), p95=round(float(np.percentile(v, 95)), 4))
res = {"m_word_types": M, "draws": NRES, "shuffles_per_draw": NP, "corpora": {}}
for k, V in C.items():
    if len(V) < M: continue
    rng = random.Random(f"{k}:rootpattern" + STREAM); obs, base, rat = [], [], []
    for _ in range(NRES if len(V) > M else 1):
        S = rng.sample(V, M) if len(V) > M else V; o = share(S); b = np.mean([share(shuffled(S, rng)) for _ in range(NP)])
        obs.append(o); base.append(b); rat.append(o / b if b else float("nan"))
    res["corpora"][k] = dict(kind=KIND[k], word_types=len(V), partner_share=summ(obs), shuffled_share=summ(base), ratio=summ(rat))
    print(k, res["corpora"][k]["partner_share"]["mean"], res["corpora"][k]["shuffled_share"]["mean"], res["corpora"][k]["ratio"], flush=True)
LA = np.array(res["corpora"]["Linear A"]["ratio"]["mean"])
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/root_pattern.json", "w"), indent=1)
