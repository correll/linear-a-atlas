"""Z135 (pre-registered in CLAUDE.md before running): do documents from the same findspot share more word types?"""
import os as _os, json, random, itertools, collections, aegean
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
DROP = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
docs = []
for d in aegean.load("lineara"):
    W = {t.text for t in d.tokens if t.kind.value == "word"} - DROP
    if len(W) >= 2 and (d.meta.findspot or "").strip(): docs.append((d.id, d.meta.site, d.meta.findspot.strip(), d.meta.scribe or "", W))
def run(D, strata_key, seed):
    n = len(D); pairs = [(i, j, len(D[i][4] & D[j][4]) / len(D[i][4] | D[j][4])) for i, j in itertools.combinations(range(n), 2) if D[i][1] == D[j][1]]
    def stat(lab):
        s = [x for i, j, x in pairs if lab[i] == lab[j]]; o = [x for i, j, x in pairs if lab[i] != lab[j]]
        return (sum(s) / len(s) - sum(o) / len(o)) if s and o else float("nan")
    lab = [d[2] for d in D]; obs = stat(lab); rng = random.Random(seed); ge = 0
    groups = collections.defaultdict(list)
    for k, d in enumerate(D): groups[strata_key(d)].append(k)
    for _ in range(10000):
        L2 = lab[:]
        for ks in groups.values():
            v = [lab[k] for k in ks]; rng.shuffle(v)
            for k, x in zip(ks, v): L2[k] = x
        ge += stat(L2) >= obs
    return dict(documents=n, findspots=dict(collections.Counter(lab)), observed=round(obs, 4), p_val=(ge + 1) / 10001)
out = dict(sites=dict(collections.Counter(d[1] for d in docs)),
           primary=run(docs, lambda d: d[1], 135),
           within_scribe=run([d for d in docs if d[3]], lambda d: (d[1], d[3]), 1351))
json.dump(out, open(ROOT + "/data/z135_deposits.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1))
# Z135b (pre-registered in CLAUDE.md before running): Khania and Zakros deposits from Younger 2024's findspot notes.
import re
def dep(doc_id):
    m = re.match(r"(KH|ZA)(\d+)", doc_id)
    if not m: return None
    n = int(m.group(2))
    if m.group(1) == "KH":
        if n in (1, 2, 3, 4, 79, 88, 89, 90): return "Plateia Ayia Aikaterini"
        if 5 <= n <= 78 or 80 <= n <= 87 or n == 91: return "Katre archive"
        return None
    return {4: "XVI A", 5: "XVI A", 8: "XVI A", 11: "XVI A", 14: "XVI A", 16: "XVI A", 20: "XVI A", 6: "XVI B", 15: "XVI B",
            7: "XXVIII", 9: "XXVIII", 10: "XXVIII", 1: "House A", 12: "XVI Gamma"}.get(n)
docsKZ = []
for d in aegean.load("lineara"):
    if d.meta.site not in ("Khania", "Zakros") or re.search(r"W[a-z]|Z[a-g]", d.id): continue
    W = {t.text for t in d.tokens if t.kind.value == "word"} - DROP
    g = dep(d.id)
    if len(W) >= 2 and g: docsKZ.append((d.id, d.meta.site, g, d.meta.scribe or "", W))
out["Z135b_khania_zakros"] = run(docsKZ, lambda d: d[1], 1352)
json.dump(out, open(ROOT + "/data/z135_deposits.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(out["Z135b_khania_zakros"], indent=1))
