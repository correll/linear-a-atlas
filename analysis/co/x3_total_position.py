"""X3 (pre-registered; operationalised in CLAUDE.md before running): do A-MI, PA-RA, I-SI, A-PA, NU-TI, SA-RA stand where KU-RO / KI-RO stand?"""
import os as _os, re, json, random, collections, aegean
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
TARGETS = ["A-MI", "PA-RA", "I-SI", "A-PA", "NU-TI", "SA-RA"]
occ = collections.defaultdict(list)
for d in aegean.load("lineara"):
    T = [t for t in d.tokens if t.kind.value != "separator"]; n = len(T)
    for k, t in enumerate(T):
        if t.kind.value != "word": continue
        before = any(x.kind.value == "numeral" for x in T[:k])
        nxt = next((x.text for x in T[k + 1:] if x.kind.value == "numeral"), None)
        m = re.match(r"\d+", nxt or ""); big = bool(m) and int(m.group()) >= 10
        last = n > 0 and k >= (2 * n) / 3
        occ[t.text].append(before and big and last)
share = {w: sum(v) / len(v) for w, v in occ.items()}
def binof(u): return 1 if u == 1 else 2 if u == 2 else 3 if u <= 4 else 4 if u <= 8 else 5
pool = collections.defaultdict(list)
for w, v in occ.items():
    s = w.split("-")
    if len(s) == 2 and w not in TARGETS + ["KU-RO", "KI-RO"] and not re.search(r"[*+]", w): pool[binof(len(v))].append(w)
obs = sum(share[w] for w in TARGETS) / len(TARGETS)
rng = random.Random(3); ge = 0; null = []
for _ in range(10000):
    x = sum(share[rng.choice(pool[binof(len(occ[w]))])] for w in TARGETS) / len(TARGETS); null.append(x); ge += x >= obs
out = dict(targets={w: dict(uses=len(occ[w]), total_like=sum(occ[w]), share=round(share[w], 3)) for w in TARGETS},
           calibration={w: dict(uses=len(occ[w]), total_like=sum(occ[w]), share=round(share[w], 3)) for w in ["KU-RO", "KI-RO", "PO-TO-KU-RO"] if w in occ},
           observed_mean=round(obs, 4), null_mean=round(sum(null) / len(null), 4), null_95=round(sorted(null)[9500], 4),
           p_val=(ge + 1) / 10001, pool_sizes={b: len(v) for b, v in pool.items()})
json.dump(out, open(ROOT + "/data/x3_total_position.json", "w"), indent=1)
print(json.dumps(out, indent=1))
