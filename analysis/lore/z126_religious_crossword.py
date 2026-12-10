"""Z126 (pre-registered 21:2xZ): religious crossword, first test. Objects with formula words; slots in written order.
Each known place name (JA-DI-KI-TU, A-DI-KI-TE, A-DI-KI-TE-TE, TU-RU-SA, I-DA) is held out in turn; from the other
places, learn the place slots as positions relative to the formula anchors (the word right after A-TA-I-*301-WA-x, or the
word right before JA-SA-SA-RA-ME etc.); the held-out word is recovered if it sits in a learned place slot and no
non-place word on the board shares that slot more often. Null: word order shuffled within each object (1,000).
Writes data/z126_religious_crossword.json."""
import os as _os, re, json, random, collections, aegean
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
ANCH = [("ATAI", r"A-TA-I-\*301"), ("SASARA", r"SA-SA-RA"), ("UNAKANA", r"U-NA-KA-NA|U-NA-RU-KA-NA"), ("IPINA", r"I-PI-NA-M"), ("SIRU", r"^SI-RU")]
PLACES = {"JA-DI-KI-TU", "A-DI-KI-TE", "A-DI-KI-TE-TE", "TU-RU-SA", "I-DA"}
objs = []
for d in aegean.load("lineara"):
    W = [t.text for t in d.tokens if t.kind.value == "word" and not re.search(r"[\[\]?]", t.text)]
    if any(re.search(rx, w) for _, rx in ANCH for w in W): objs.append((d.id, W))
def slots(W):
    out = {}
    for i, w in enumerate(W):
        for name, rx in ANCH:
            if re.search(rx, w): out[i] = name
    lab = {}
    for i, w in enumerate(W):
        if i in out: continue
        if i - 1 in out: lab[i] = "after_" + out[i - 1]
        elif i + 1 in out: lab[i] = "before_" + out[i + 1]
        else: lab[i] = "free"
    return lab
def run(board):
    rows = [(w, s) for _, W in board for i, s in slots(W).items() for w in [W[i]]]
    rec = 0; tested = 0
    for held in PLACES:
        if not any(w == held for w, _ in rows): continue
        tested += 1
        pslots = collections.Counter(s for w, s in rows if w in PLACES and w != held and s != "free")
        other = collections.Counter(s for w, s in rows if w not in PLACES and s != "free")
        mine = [s for w, s in rows if w == held]
        if any(s in pslots and pslots[s] >= other.get(s, 0) for s in mine): rec += 1
    return rec, tested
obs, tested = run(objs); rng = random.Random(126); null = []
for _ in range(1000):
    b = [(i, rng.sample(W, len(W))) for i, W in objs]; null.append(run(b)[0])
p_val = (1 + sum(x >= obs for x in null)) / 1001
out = dict(objects=len(objs), places_tested=tested, recovered=obs, null_mean=round(sum(null) / len(null), 3), p=round(p_val, 4),
           place_slots={w: [s for _, W in objs for i, s in slots(W).items() if W[i] == w] for w in PLACES})
json.dump(out, open(ROOT + "/data/z126_religious_crossword.json", "w"), indent=1); print(out)
