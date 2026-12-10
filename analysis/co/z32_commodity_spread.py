"""P31 Z32 (pre-registered 14:30Z): commodity spread. Families on each tablet from its logograms (grain GRA/HORD, wine
VIN, oil OLE, olives OLIV, figs NI/FIC, CYP, cloth TELA, livestock *21/*22/*23/*85/CAP, people VIR/MUL). For each
recurring word: its tablets that carry 1+ family, and the number of distinct families over them. Check: the crib
persons' mean distinct families vs families shuffled over those tablets (word sets kept; 10,000). Then the targets.
Writes data/z32_commodity_spread.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections, random
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); from support import support
FAM = [("grain", r"^(GRA|HORD)"), ("wine", r"^VIN"), ("oil", r"^OLE"), ("olives", r"^OLIV"), ("figs", r"^(NI|FIC)\b"), ("CYP", r"^CYP"),
       ("cloth", r"^TELA"), ("livestock", r"^(\*21|\*22|\*23|\*85|CAP)"), ("people", r"^(VIR|MUL)")]
clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
T = {}
MERGE = bool(_os.environ.get("MERGE"))   # amendment 14:37Z before reading Z33: sides a/b of one tablet merged (HT86a + HT86b -> HT86)
for d in aegean.load("lineara"):
    fams = {n for t in d.tokens if t.kind.value == "logogram" for n, rx in FAM if re.match(rx, t.text)}
    W = {t.text for t in d.tokens if t.kind.value == "word" and clean(t.text)}
    k = re.sub(r"(?<=\d)[ab]$", "", d.id) if MERGE else d.id
    if W or k in T:
        w0, f0 = T.get(k, (set(), set())); T[k] = (w0 | W, f0 | fams)
T = {k: v for k, v in T.items() if v[0]}
nd = collections.Counter(w for W, _ in T.values() for w in W); rec = {w for w, n in nd.items() if n >= 2}
ids = [i for i in T if T[i][1]]; fams = [T[i][1] for i in ids]
def spread(F):
    ff = dict(zip(ids, F)); out = {}
    for w in rec:
        ts = [i for i in ids if w in T[i][0]]
        if ts: out[w] = (len(ts), len(set().union(*[ff[i] for i in ts])))
    return out
S = spread(fams)
CR = [w for w in json.load(open(ROOT + "/data/w15_crib_defaults.json"))["contexts"] if w in S and S[w][0] >= 2]
obs = np.mean([S[w][1] for w in CR]); rng = random.Random(32); null = []
for _ in range(10000):
    F = fams[:]; rng.shuffle(F); s = spread(F) if False else None
    ff = dict(zip(ids, F)); null.append(np.mean([len(set().union(*[ff[i] for i in ids if w in T[i][0]])) for w in CR]))
out = dict(tablets_with_family=len(ids), crib_persons_tested=len(CR), crib_mean_families=round(float(obs), 3), null_mean=round(float(np.mean(null)), 3),
           p_more=round((1 + sum(x >= obs for x in null)) / 10001, 4), p_fewer=round((1 + sum(x <= obs for x in null)) / 10001, 4),
           crib_detail={w: S[w] for w in CR})
TG = json.load(open(ROOT + "/data/recurring_unknown_targets.json"))
out["targets multi-family (2+)"] = {w: S[w] for w in TG if w in S and S[w][1] >= 2}
out["targets one family on 3+ tablets"] = {w: (S[w], sorted(set().union(*[T[i][1] for i in ids if w in T[i][0]]))) for w in TG if w in S and S[w][1] == 1 and S[w][0] >= 3}
out["grain readings"] = {w: (S.get(w), sorted(set().union(*[T[i][1] for i in ids if w in T[i][0]])) if w in S else None) for w in ("DA-ME", "QE-RA₂-U", "KU-NI-SU", "SA-RU", "DI-DE-RU", "MI-NU-TE")}
json.dump(out, open(ROOT + "/data/z32_commodity_spread" + ("_merged" if MERGE else "") + ".json", "w"), indent=1, ensure_ascii=False)
for k, v in out.items(): print(k, v if not isinstance(v, dict) or len(v) < 40 else f"{len(v)} words")

# ---- Z33 (pre-registered 14:35Z after Z32): are recurring words in general bound to one commodity family? All recurring
# words with 2+ tablets that carry a family; mean distinct families vs families shuffled over tablets (10,000).
WS = [w for w in rec if S.get(w, (0, 0))[0] >= 2]
inc = {w: [k for k, i in enumerate(ids) if w in T[i][0]] for w in WS}
def meanfam(F): return np.mean([len(set().union(*[F[k] for k in inc[w]])) for w in WS])
obs2 = meanfam(fams); null2 = []
for _ in range(10000):
    F = fams[:]; rng.shuffle(F); null2.append(meanfam(F))
z33 = dict(words=len(WS), mean_families=round(float(obs2), 3), null_mean=round(float(np.mean(null2)), 3), null_5=round(float(np.percentile(null2, 5)), 3),
           p_fewer=round((1 + sum(x <= obs2 for x in null2)) / 10001, 4), one_family=sum(S[w][1] == 1 for w in WS))
out["Z33"] = z33; json.dump(out, open(ROOT + "/data/z32_commodity_spread" + ("_merged" if MERGE else "") + ".json", "w"), indent=1, ensure_ascii=False); print("Z33", z33)

# ---- Z35 (pre-registered 14:30Z; literature: Schoep 2002 and later studies tie Haghia Triada scribes to commodities):
# Z33 repeated with families shuffled only among tablets of the same scribe (tablets with a named scribe only).
if _os.environ.get("Z35"):
    SC = {}
    for d in aegean.load("lineara"):
        k = re.sub(r"(?<=\d)[ab]$", "", d.id) if MERGE else d.id
        if d.meta.scribe and "?" not in d.meta.scribe: SC[k] = d.meta.scribe
    ids2 = [i for i in ids if i in SC]; F0 = {i: T[i][1] for i in ids2}
    WS2 = [w for w in rec if sum(w in T[i][0] for i in ids2) >= 2]
    inc2 = {w: [i for i in ids2 if w in T[i][0]] for w in WS2}
    def mf(F): return np.mean([len(set().union(*[F[i] for i in inc2[w]])) for w in WS2])
    groups = collections.defaultdict(list)
    for i in ids2: groups[SC[i]].append(i)
    obs3 = mf(F0); nw, na = [], []
    for _ in range(10000):
        F = {}
        for g, L in groups.items():
            v = [F0[i] for i in L]; rng.shuffle(v); F.update(zip(L, v))
        nw.append(mf(F))
        v = [F0[i] for i in ids2]; rng.shuffle(v); na.append(mf(dict(zip(ids2, v))))
    z35 = dict(tablets=len(ids2), scribes=len(groups), words=len(WS2), mean_families=round(float(obs3), 3),
               within_scribe_null=round(float(np.mean(nw)), 3), p_within=round((1 + sum(x <= obs3 for x in nw)) / 10001, 4),
               across_null=round(float(np.mean(na)), 3), p_across=round((1 + sum(x <= obs3 for x in na)) / 10001, 4))
    json.dump(z35, open(ROOT + "/data/z35_scribe_commodity.json", "w"), indent=1); print("Z35", z35)

# Z109 (pre-registered 20:0xZ): Z33 with families shuffled only among tablets of the same Schoep type.
if _os.environ.get("Z109"):
    _A = json.load(open(ROOT + "/data/annotations.json")); TYP = {}
    for d_, x in _A.items():
        m = re.search(r"Schoep 2002 type ([IV]+[ab]?)", json.dumps(x, ensure_ascii=False))
        if m: TYP[re.sub(r"(?<=\d)[ab]$", "", d_) if MERGE else d_] = m.group(1)
    ids3 = [i for i in ids if i in TYP]; F0 = {i: T[i][1] for i in ids3}
    WS3 = [w for w in rec if sum(w in T[i][0] for i in ids3) >= 2]
    inc3 = {w: [i for i in ids3 if w in T[i][0]] for w in WS3}
    def mf3(F): return np.mean([len(set().union(*[F[i] for i in inc3[w]])) for w in WS3])
    groups = collections.defaultdict(list)
    for i in ids3: groups[TYP[i]].append(i)
    obs4 = mf3(F0); nw = []
    for _ in range(10000):
        F = {}
        for g, L in groups.items():
            v = [F0[i] for i in L]; rng.shuffle(v); F.update(zip(L, v))
        nw.append(mf3(F))
    z109 = dict(tablets=len(ids3), types=len(groups), words=len(WS3), mean_families=round(float(obs4), 3),
                within_type_null=round(float(np.mean(nw)), 3), p_within=round((1 + sum(x <= obs4 for x in nw)) / 10001, 4))
    json.dump(z109, open(ROOT + "/data/z109_type_commodity.json", "w"), indent=1); print("Z109", z109)
