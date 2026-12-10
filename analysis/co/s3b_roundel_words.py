"""Plan S3b (pre-registered 10:48Z): words on roundels / nodules (data/objects.json object Roundel, Nodule, Sealing) that never
occur on tablets vs tablet words, matched by length (2 / 3 / 4+ signs). Statistic: chi-square of the final-sign distribution
(6 most common final signs overall + 'other'), within length strata summed; null: the roundel / tablet label shuffled
within length strata (10,000). Prediction: roundel-only words differ. Writes data/s3b_roundel_words.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
O = {o["id"]: str(o.get("object", "")) for o in json.load(open(ROOT + "/data/objects.json"))}
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
TW, SW = set(), set()
for d in load_lineara():
    ob = O.get(d.id, "")
    for t in d.tokens:
        if t.kind.value == "word" and clean(t.text):
            if ob == "Tablet": TW.add(t.text)
            elif ob in ("Roundel", "Nodule", "Sealing"): SW.add(t.text)
R = sorted(SW - TW); T_ = sorted(TW)
W = R + T_; lab = [1] * len(R) + [0] * len(T_); L = [min(len(w.split("-")), 4) for w in W]
fin = collections.Counter(w.split("-")[-1] for w in W); top = [f for f, _ in fin.most_common(6)]
F = [w.split("-")[-1] if w.split("-")[-1] in top else "other" for w in W]
def chi(lab):
    tot = 0.0
    for l in set(L):
        idx = [i for i in range(len(W)) if L[i] == l]; n = len(idx)
        for g in (0, 1):
            ng = sum(lab[i] == g for i in idx)
            for f in set(F):
                nf = sum(F[i] == f for i in idx); o = sum(lab[i] == g and F[i] == f for i in idx); e = ng * nf / n
                if e > 0: tot += (o - e) ** 2 / e
    return tot
obs = chi(lab); rng = random.Random(3); ge = 0
st = collections.defaultdict(list)
for i, l in enumerate(L): st[l].append(i)
for _ in range(10000):
    s = lab[:]
    for idx in st.values():
        x = [s[i] for i in idx]; rng.shuffle(x)
        for i, y in zip(idx, x): s[i] = y
    ge += chi(s) >= obs
dist = {g: dict(collections.Counter(F[i] for i in range(len(W)) if lab[i] == g)) for g in (0, 1)}
out = dict(roundel_only_words=len(R), tablet_words=len(T_), top_finals=top, chi2=round(obs, 2), p=round((ge + 1) / 10001, 4),
           finals_roundel_only=dist[1], finals_tablet=dist[0], roundel_only=R)
print(json.dumps({k: v for k, v in out.items() if k != "roundel_only"}, ensure_ascii=False)); print(R)
json.dump(out, open(ROOT + "/data/s3b_roundel_words.json", "w"), indent=1, ensure_ascii=False)
