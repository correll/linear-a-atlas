"""Plan P24 S18b (S18 replaced before running: 'next token is a logogram' is one of the model's own slot features, so S18
was circular). Independent signal: the numbers. In Linear B, non-persons carry larger and more varied numbers than persons
(R1, R13). For the S12 model (data/fg_anchor_la_s12.json words), uses followed by a number (directly or after one
logogram): share of numbered uses with a value of 10 or more, non-person (transaction + place) vs person predictions,
within length strata (2 / 3 / 4+), 10,000 shuffles of the predicted class within strata over words with 1+ numbered uses.
Passes if p < 0.05 (non-persons larger). Writes data/s12_numbers_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
W = json.load(open(ROOT + "/data/" + _os.environ.get("MODEL", "fg_anchor_la_s12") + ".json"))["words"]   # S19: MODEL picks another run
V = collections.defaultdict(list)
for d in load_lineara():
    T = [x for x in d.tokens if x.kind.value != "separator"]
    for i, x in enumerate(T):
        if x.kind.value != "word" or x.text not in W: continue
        a = T[i + 1] if i + 1 < len(T) else None; b = T[i + 2] if i + 2 < len(T) else None
        v = a.text if a is not None and a.kind.value == "numeral" else b.text if (a is not None and a.kind.value == "logogram" and b is not None and b.kind.value == "numeral") else None
        if v is not None:
            try: V[x.text].append(int(v) >= 10)
            except ValueError: V[x.text].append(False)
words = [w for w in V]; lab = ["np" if W[w]["cls"] != "person" else "p" for w in words]; L = [min(len(w.split("-")), 4) for w in words]
def stat(lab):
    a = [x for w, l in zip(words, lab) if l == "np" for x in V[w]]; b = [x for w, l in zip(words, lab) if l == "p" for x in V[w]]
    return sum(a) / len(a) - sum(b) / len(b)
obs = stat(lab); st = collections.defaultdict(list)
for i, l in enumerate(L): st[l].append(i)
rng = random.Random(18); ge = 0
for _ in range(10000):
    s = lab[:]
    for idx in st.values():
        x = [s[i] for i in idx]; rng.shuffle(x)
        for i, y in zip(idx, x): s[i] = y
    ge += stat(s) >= obs
out = dict(words_with_numbers=len(words), non_person_words=lab.count("np"), person_words=lab.count("p"),
           share_10plus_nonperson=round(sum(x for w, l in zip(words, lab) if l == "np" for x in V[w]) / max(1, sum(len(V[w]) for w, l in zip(words, lab) if l == "np")), 3),
           share_10plus_person=round(sum(x for w, l in zip(words, lab) if l == "p" for x in V[w]) / max(1, sum(len(V[w]) for w, l in zip(words, lab) if l == "p")), 3),
           difference=round(obs, 3), p=round((ge + 1) / 10001, 4))
out["passes"] = out["p"] < 0.05; print(out); json.dump(out, open(ROOT + "/data/" + _os.environ.get("OUTF", "s12_numbers_la") + ".json", "w"), indent=1)
