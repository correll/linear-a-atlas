"""Z130 (pre-registered 21:5xZ): is the order of the offering-formula anchors fixed?"""
import os as _os, re, json, random, collections, aegean
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
ANCH = [("ATAI", r"A-TA-I-\*301"), ("SASARA", r"SA-SA-RA"), ("UNAKANA", r"U-NA-KA-NA|U-NA-RU-KA-NA"), ("IPINA", r"I-PI-NA-M"), ("SIRU", r"^SI-RU")]
RANK = {a: i for i, (a, _) in enumerate(ANCH)}
SH = json.load(open(ROOT + "/data/object_shapes.json"))["shapes"]
objs = []
for d in aegean.load("lineara"):
    W = [t.text for t in d.tokens if t.kind.value == "word"]
    seq = []
    for w in W:
        for a, rx in ANCH:
            if re.search(rx, w): seq.append(a); break
    if len(set(seq)) >= 1: objs.append((d.id, d.meta.site, seq, W))
def pairs(seqs):
    c = t = 0
    for s in seqs:
        for i in range(len(s)):
            for j in range(i + 1, len(s)):
                if s[i] != s[j]: t += 1; c += RANK[s[i]] < RANK[s[j]]
    return c, t
multi = [o for o in objs if len(set(o[2])) >= 2]
c, t = pairs([o[2] for o in multi]); obs = c / t
rng = random.Random(130); null = []
for _ in range(10000):
    seqs = []
    for _, _, s, W in multi:
        idx = [k for k, w in enumerate(W) if any(re.search(rx, w) for _, rx in ANCH)]
        perm = rng.sample(range(len(W)), len(idx)); perm.sort(key=lambda x: rng.random())
        order = sorted(range(len(idx)), key=lambda k: perm[k]); seqs.append([s[k] for k in order])
    cc, tt = pairs(seqs); null.append(cc / tt)
p_val = (1 + sum(x >= obs for x in null)) / 10001
pres = [(o[0], o[1], SH.get(re.sub(r"(?<=\d)[a-z]$", "", o[0]), {}).get("cls"), sorted(set(o[2]), key=RANK.get)) for o in objs]
out = dict(objects_with_anchor=len(objs), objects_with_2plus=len(multi), pairs=t, canonical_share=round(obs, 3), null_mean=round(sum(null) / len(null), 3), p=round(p_val, 4),
           out_of_order=[(o[0], o[2]) for o in multi if pairs([o[2]])[0] < pairs([o[2]])[1]], presence=pres)
json.dump(out, open(ROOT + "/data/z130_formula_order.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in out.items() if k != "presence"}); print(collections.Counter(tuple(x[3]) for x in pres).most_common(10))
