"""Plan P25 U4 (pre-registered 07:44Z): R13 quantity spread as the referee (it passes on true Linear B classes at both
sites). Unpruned Linear A model (all 27 crib persons; NOLEN, CANDPLACES, TOPNP 229 = the 229 least person-like words
called non-person); non-anchor words only; 'varies' = 2+ distinct numbers after the word (directly or after one
logogram). Share of 'varies' among predicted non-persons minus persons, within length strata (2 / 3 / 4+), 10,000
shuffles of the predicted label within strata. Passes if the difference is positive with p < 0.05.
Writes data/u4_qspread_referee.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, subprocess, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
env = dict(_os.environ, NOLEN="1", CANDPLACES="1", TOPNP=_os.environ.get("TOPNP", "229"), FAST="1", OUTF="_scratch/_u4"); env.pop("ANCHOR_DROP", None)
subprocess.run([sys.executable, ROOT + "/analysis/co/fg_anchor_la.py"], env=env, stdout=subprocess.DEVNULL, check=True)
W = json.load(open(ROOT + "/data/_scratch/_u4.json"))["words"]   # anchors are not in 'words'
V = collections.defaultdict(set)
for d in load_lineara():
    T = [x for x in d.tokens if x.kind.value != "separator"]
    for i, x in enumerate(T):
        if x.kind.value != "word" or x.text not in W: continue
        a = T[i + 1] if i + 1 < len(T) else None; b = T[i + 2] if i + 2 < len(T) else None
        v = a.text if a is not None and a.kind.value == "numeral" else b.text if (a is not None and a.kind.value == "logogram" and b is not None and b.kind.value == "numeral") else None
        if v is not None: V[x.text].add(v)
words = list(W); lab = [W[w]["cls"] != "person" for w in words]; var = [len(V[w]) > 1 for w in words]; L = [min(len(w.split("-")), 4) for w in words]
def stat(lab):
    a = [v for v, l in zip(var, lab) if l]; b = [v for v, l in zip(var, lab) if not l]; return sum(a) / len(a) - sum(b) / len(b)
obs = stat(lab); st = collections.defaultdict(list)
for i, l in enumerate(L): st[l].append(i)
rng = random.Random(25); ge = 0
for _ in range(10000):
    s = lab[:]
    for idx in st.values():
        x = [s[i] for i in idx]; rng.shuffle(x)
        for i, y in zip(idx, x): s[i] = y
    ge += stat(s) >= obs
out = dict(words=len(words), non_person=sum(lab), varies_nonperson=sum(v for v, l in zip(var, lab) if l), varies_person=sum(v for v, l in zip(var, lab) if not l),
           difference=round(obs, 4), p=round((ge + 1) / 10001, 4))
out["passes"] = bool(obs > 0 and out["p"] < 0.05); print(out); json.dump(out, open(ROOT + "/data/u4_qspread_referee.json", "w"), indent=1)
