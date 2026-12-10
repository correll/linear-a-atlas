"""Z127 (pre-registered 21:2xZ; list fixed in data/lore_deities.json before matching): do formula words (place names
excluded) match deity-name skeletons (stem + 1, Z78 rule) more than length-matched recurring tablet words do, against
the shuffled-consonant null? HK=1 writes h-with-breve as K. Writes data/z127_deities.json."""
import os as _os, re, json, random, collections
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
src = open(ROOT + "/analysis/co/z43_dictionary.py").read().split("def role_of")[0]
g = {"__name__": "z127", "_os": _os}; exec(compile(src, "z43", "exec"), g); sk_sem, sk_la = g["sk_sem"], g["sk_la"]
import aegean
DE = json.load(open(ROOT + "/data/lore_deities.json"))["deities"]
FORMULA = ["JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "JA-SA-SA-RA", "SA-SA-RA-ME", "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-TI", "I-PI-NA-MA", "I-PI-NA-MI-NA", "SI-RU-TE", "I-DA-MA-TE", "TA-NA-RA-TE-U-TI-NU"]
def m(word_sk, dsk):
    return bool(word_sk and dsk and word_sk.startswith(dsk) and len(word_sk) - len(dsk) <= 1) or (word_sk == dsk)
DS = [(d["name"], d["gender"], d["domain"], sk_sem(d["name"])) for d in DE]
DS = [x for x in DS if x[3]]
FS = {w: sk_la(w) for w in FORMULA if sk_la(w)}
def hits(fs, ds): return {w: [n for n, g_, dm, k in ds if m(s, k)] for w, s in fs.items() if any(m(s, k) for *_, k in ds)}
H = hits(FS, DS); obs = len(H)
rng = random.Random(127); null = []
for _ in range(10000):
    ds = [(n, g_, dm, "".join(rng.sample(k, len(k)))) for n, g_, dm, k in DS]; null.append(len(hits(FS, ds)))
p_perm = (1 + sum(x >= obs for x in null)) / 10001
docs = collections.Counter()
for d in aegean.load("lineara"):
    for w in {t.text for t in d.tokens if t.kind.value == "word"}: docs[w] += 1
REC = [w for w, c in docs.items() if c >= 2 and sk_la(w) and w not in FORMULA]
by = collections.defaultdict(list)
for w in REC: by[len(sk_la(w))].append(w)
ctl = []
for _ in range(2000):
    fs = {}
    for w, s in FS.items():
        c = rng.choice(by[len(s)]) if by[len(s)] else None
        if c: fs[c] = sk_la(c)
    ctl.append(len(hits(fs, DS)))
p_ctl = (1 + sum(x >= obs for x in ctl)) / 2001
out = dict(HK=bool(_os.environ.get("HK")), formula_words=FS, deities=len(DS), hits=H, n_hits=obs, null_shuffled_mean=round(sum(null) / len(null), 3), p_shuffled=round(p_perm, 4),
           control_words_mean=round(sum(ctl) / len(ctl), 3), p_vs_tablet_words=round(p_ctl, 4))
json.dump(out, open(ROOT + "/data/z127_deities" + ("_hk" if out["HK"] else "") + ".json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, ensure_ascii=False))
