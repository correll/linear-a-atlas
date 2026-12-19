"""Z384 (data/z384_key.json): as Z383 with whole Linear B syllables and exact matches."""
import os, sys, json, re, random, collections, unicodedata
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis")
import aegean
NSYN = int(os.environ.get("NSYN", 1000)); NKA = int(os.environ.get("NKA", 100)); NKS = int(os.environ.get("NKS", 100)); NCTL = int(os.environ.get("NCTL", 10000))

# ---- Greek headword -> Linear B syllables (key: 'spelling')
LET = {"α": "a", "β": "p", "γ": "k", "δ": "d", "ε": "e", "ζ": "z", "η": "e", "θ": "t", "ι": "i", "κ": "k", "λ": "r", "μ": "m", "ν": "n",
       "ξ": "ks", "ο": "o", "π": "p", "ρ": "r", "σ": "s", "ς": "s", "τ": "t", "υ": "u", "φ": "p", "χ": "k", "ψ": "ps", "ω": "o", "ϝ": "w"}
STOPS = set("kptd"); DROP_BEFORE_C = set("srmn")
def plain(w):
    w = unicodedata.normalize("NFD", w.lower()); return "".join(c for c in w if not unicodedata.combining(c))
def greek_syllables(title):
    w = plain(title)
    if not w or w[0] == "-" or w[-1] == "-" or " " in w: return None
    w = w.replace("ει", "ε").replace("ου", "ο")
    out = []
    for i, ch in enumerate(w):
        if ch == "γ" and i + 1 < len(w) and w[i + 1] in "γκχξ": out.append("n"); continue
        if ch not in LET: return None
        out.append(LET[ch])
    s = re.sub(r"(.)\1", r"\1", "".join(out)); seq = list(s); sy = []; i = 0
    while i < len(seq):
        if seq[i] in "aeiou": sy.append(seq[i].upper()); i += 1; continue
        j = i
        while j < len(seq) and seq[j] not in "aeiou": j += 1
        cl = seq[i:j]
        if j == len(seq): break                                    # final consonants dropped
        v = seq[j]; kept = [c for k, c in enumerate(cl) if k == len(cl) - 1 or c not in DROP_BEFORE_C]
        kept = [c for k, c in enumerate(kept) if k == len(kept) - 1 or c in STOPS]
        for c in kept: sy.append((c + v).upper())
        i = j + 1
    return "-".join(sy) if sy else None

# ---- Linear A / Linear B skeletons (Z43 sk_la)
LBC = {"D": "T", "T": "T", "K": "K", "Q": "K", "P": "P", "R": "R", "S": "S", "Z": "S", "M": "M", "N": "N", "W": "W", "J": "Y"}
SY = re.compile(r"^([A-Z]*?)([AEIOU])$")
def sk_signs(t):
    out = []
    for s in t:
        if s in ("A", "E", "I", "O", "U"): continue
        c = LBC.get(s[0])
        if c is None: return None
        out.append(c)
    return "".join(out)
LA = set()
for d in aegean.load("lineara"):
    for w in d.words:
        if re.search(r"[\[\]?]", w.text or ""): continue
        s = tuple(x.upper() for x in (w.signs or w.text.split("-")))
        if len(s) >= 2 and all(SY.match(x) for x in s): LA.add(s)
LA = sorted(LA)
KN = set()
for d in aegean.load("damos"):
    if d.id.split()[0] != "KN": continue
    for w in d.words:
        if re.search(r"[\[\]?]", w.text): continue
        s = tuple(w.text.upper().split("-"))
        if len(s) >= 2 and all(SY.match(x) for x in s): KN.add(s)
KN = sorted(KN)

def markov(types):
    start = collections.Counter(t[0] for t in types); tr = collections.defaultdict(collections.Counter)
    for t in types:
        for a, b in zip(t, t[1:]): tr[a][b] += 1
    ks = sorted(start); sw = [start[k] for k in ks]; tk = {a: (sorted(c), [c[x] for x in sorted(c)]) for a, c in tr.items()}
    return ks, sw, tk, [len(t) for t in types]
def synth(model, n, rng):
    ks, sw, tk, lens = model; out = set(); tries = 0
    while len(out) < n and tries < 50 * n:
        tries += 1; L = rng.choice(lens); s = [rng.choices(ks, sw)[0]]
        while len(s) < L and s[-1] in tk: a, wts = tk[s[-1]]; s.append(rng.choices(a, wts)[0])
        if len(s) == L: out.add(tuple(s))
    return out
def skelset(types): return {"-".join(t) for t in types}

def load(f):
    t = json.load(open(ROOT + f"/data/raw/wiktionary/{f}.json"))["titles"]
    return {x: greek_syllables(x) for x in sorted(t) if greek_syllables(x)}
TEST, BORR, CTRL = load("pregreek_search"), load("pregreek_borrowed"), load("inherited_pie")
def sel(L, mn, mx=99): return {w: k for w, k in L.items() if mn <= len(k.split("-")) <= mx}
def matches(L, S): return sorted(w for w, k in L.items() if k in S)

rng = random.Random(384)
SLA = skelset(LA); mLA = markov(LA)
SYN = [skelset(synth(mLA, len(LA), rng)) for _ in range(NSYN)]
def vs_null(L, real_S, syn):
    r = len(matches(L, real_S)); v = [len(matches(L, s)) for s in syn]
    return dict(real=r, synth_mean=round(float(np.mean(v)), 2), synth_p95=float(np.percentile(v, 95)), p=round((1 + sum(x >= r for x in v)) / (1 + len(v)), 4))
def vs_control(L, Ctl, real_S, n=NCTL):
    r = len(matches(L, real_S)); bylen = collections.defaultdict(list)
    for w, k in sorted(Ctl.items()): bylen[len(k.split("-"))].append(k)
    need = collections.Counter(len(k.split("-")) for k in L.values()); v = []
    for _ in range(n):
        c = 0
        for L_, m in need.items():
            pool = bylen.get(L_) or []
            if not pool: continue
            c += sum(rng.choice(pool) in real_S for _ in range(m))
        v.append(c)
    return dict(real=r, control_mean=round(float(np.mean(v)), 2), p=round((1 + sum(x >= r for x in v)) / (1 + n), 4))

res = {"test": "Z384", "n_LA_types": len(LA), "n_KN_types": len(KN), "list_sizes": {"test": len(TEST), "borrowed": len(BORR), "control": len(CTRL)}}
for name, mn, mx in (("primary (3+ signs)", 3, 99), ("secondary (2 signs)", 2, 2)):
    T, B, C = sel(TEST, mn, mx), sel(BORR, mn, mx), sel(CTRL, mn, mx)
    res[name] = {"sizes": {"test": len(T), "borrowed": len(B), "control": len(C)},
                 "test_vs_phonotactic": vs_null(T, SLA, SYN), "test_vs_control": vs_control(T, C, SLA),
                 "borrowed_vs_phonotactic": vs_null(B, SLA, SYN), "control_vs_phonotactic": vs_null(C, SLA, SYN),
                 "matched": {w: T[w] for w in matches(T, SLA)}}

# ---- known answer: Knossos cut to Linear A's number of types; inherited Greek must beat the phonotactic null
C3 = sel(CTRL, 3); T3 = sel(TEST, 3); ka = []
for i in range(NKA):
    cut = sorted(rng.sample(KN, min(len(LA), len(KN)))); S = skelset(cut); m = markov(cut)
    syn = [skelset(synth(m, len(cut), rng)) for _ in range(NKS)]
    a = vs_null(C3, S, syn); b = vs_null(T3, S, syn)
    ka.append(dict(control_real=a["real"], control_synth=a["synth_mean"], control_p=a["p"], test_real=b["real"], test_synth=b["synth_mean"], test_p=b["p"]))
share = sum(x["control_p"] < 0.05 for x in ka) / len(ka)
res["known_answer"] = {"draws": len(ka), "share_control_beats_null_p05": round(share, 3), "share_test_beats_null_p05": round(sum(x["test_p"] < 0.05 for x in ka) / len(ka), 3),
                       "control_real_mean": round(float(np.mean([x["control_real"] for x in ka])), 2), "control_synth_mean": round(float(np.mean([x["control_synth"] for x in ka])), 2),
                       "test_real_mean": round(float(np.mean([x["test_real"] for x in ka])), 2), "test_synth_mean": round(float(np.mean([x["test_synth"] for x in ka])), 2),
                       "verdict": "PASSES" if share >= 0.8 else "UNDERPOWERED"}
P = res["primary (3+ signs)"]
a, b = P["test_vs_phonotactic"]["p"] < 0.01, P["test_vs_control"]["p"] < 0.05
res["verdict"] = "SIGNAL" if a and b else ("ABOVE CHANCE ONLY" if a else "NO SIGNAL")
if res["known_answer"]["verdict"] == "UNDERPOWERED" and res["verdict"] == "NO SIGNAL": res["verdict"] = "NO SIGNAL (UNINFORMATIVE: KNOWN ANSWER UNDERPOWERED)"
res["predictions"] = {"P1": res["known_answer"]["verdict"] == "PASSES", "P2": res["verdict"].startswith("NO SIGNAL")}
json.dump(res, open(ROOT + "/data/z384_result.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in res.items() if k not in ("primary (3+ signs)", "secondary (2 signs)")}, ensure_ascii=False, indent=1))
for k in ("primary (3+ signs)", "secondary (2 signs)"): print(k, json.dumps({x: y for x, y in res[k].items() if x != "matched"}, ensure_ascii=False))
