"""Z289 (data/z289_key.json): Linear B gate, do signs of one kind sit together in the listing order? PYTHONHASHSEED=0."""
import os, re, json, random, collections, aegean
ROOT = os.environ["ATLAS_ROOT"]
KIND = {}
for k, v in {"plant food": "GRA HORD FAR NI OLIV CYP AROM CROC", "liquid": "OLE VIN", "livestock": "OVIS CAP SUS BOS EQU", "people": "VIR MUL", "cloth": "TELA LANA TUN *146", "metal and gear": "AES AUR ROTA ARM BIG"}.items():
    for s in v.split(): KIND[s] = k
basesign = lambda t: re.split(r"[+:;]", re.sub(r"[\[\]?⌜⌝]", "", t.upper()))[0]
D = {}
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    L = []
    for t in d.tokens:
        if t.kind.value == "logogram":
            b = basesign(t.text)
            if b in KIND and b not in L: L.append(b)
    if len(L) >= 3 and len({KIND[x] for x in L}) >= 2: D[d.id] = L
def adj(L): return sum(KIND[a] == KIND[b] for a, b in zip(L, L[1:]))
def guess(L): return sum(KIND[L[i]] == KIND[L[i - 1] if i else L[1]] for i in range(len(L)))
def run(keys, seed, NP=int(os.environ.get("NPERM", 10000))):
    rng = random.Random(seed); oa = sum(adj(D[k]) for k in keys); og = sum(guess(D[k]) for k in keys); n = sum(len(D[k]) for k in keys); na = []; ng = []
    for _ in range(NP):
        a = g = 0
        for k in keys:
            L = D[k][:]; rng.shuffle(L); a += adj(L); g += guess(L)
        na.append(a); ng.append(g)
    return dict(documents=len(keys), signs=n, adjacent_pairs=sum(len(D[k]) - 1 for k in keys), same_kind_adjacent=oa, null_mean=round(sum(na) / NP, 1), null_95=sorted(na)[int(0.95 * NP)],
                p=round((sum(x >= oa for x in na) + 1) / (NP + 1), 4), guess_right=round(og / n, 3) if n else None, guess_right_shuffled=round(sum(ng) / NP / n, 3) if n else None)
keys = sorted(D); res = dict(all=run(keys, 289), KN=run([k for k in keys if k[:2] == "KN"], 290), PY=run([k for k in keys if k[:2] == "PY"], 291))
res["kinds_per_document"] = dict(collections.Counter(len({KIND[x] for x in D[k]}) for k in keys)); res["examples"] = {k: D[k] for k in keys[:12]}
res["kind_pairs_on_documents"] = {" + ".join(p): c for p, c in collections.Counter(tuple(sorted({KIND[x] for x in D[k]})) for k in keys).most_common(12)}
res["P1"] = dict(holds=res["all"]["p"] < 0.01); res["P2"] = dict(holds=res["KN"]["p"] < 0.05 and res["PY"]["p"] < 0.05)
res["P3"] = dict(gain=round(res["all"]["guess_right"] - res["all"]["guess_right_shuffled"], 3)); res["P3"]["holds"] = res["P3"]["gain"] >= 0.10
_p = os.environ.get("OUT") or ROOT + "/data/z289_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
