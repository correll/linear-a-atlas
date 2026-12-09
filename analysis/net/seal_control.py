"""Mycenaean control for the Haghia Triada seal result. At HT the seal impressed on a nodule predicts the family of
the written mark on it (kappa 0.77) while scribes do not keep commodity departments. Is that seal-over-scribe gap
Minoan, or does any sealing deposit show it? The one Mycenaean deposit whose nodules name the seal, the scribe and
what was written on the same object is Thebes, Odos Oidipodos (TH Wu: seal letters A-Z from the edition, scribe
Greek letters, a livestock logogram on face alpha and words on faces beta/gamma). On nodules that carry both a
seal and a scribe we compute, with the same chance-corrected agreement (P_same - P_diff)/(1 - P_diff):
  seal -> written mark,  scribe -> written mark   (HT: the mark; TH: one word drawn per nodule)
  seal -> commodity,     scribe -> commodity      (TH only: the logogram species)
gap = kappa(seal) - kappa(scribe) on the same nodules. HT seals are also matched to Thebes's seal profile (DRAWS);
NPERM label shuffles give each kappa's p. Writes data/seal_control.json."""
import os, re, json, random, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import aegean
rng = random.Random(11); nrng = np.random.default_rng(11)
NPERM = int(os.environ.get("NPERM", 10000)); DRAWS = int(os.environ.get("DRAWS", 2000)); REPS = int(os.environ.get("REPS", 200))
def c2(x): return (x * (x - 1) / 2).sum()
def kap(a, t):
    a = np.asarray(a); t = np.asarray(t); n = len(a)
    _, ai = np.unique(a, return_inverse=True); _, ti = np.unique(t, return_inverse=True)
    na = np.bincount(ai).astype(float); nt = np.bincount(ti).astype(float)
    nat = np.bincount(ai * (ti.max() + 1) + ti).astype(float)
    ps_pairs = c2(na); tot = n * (n - 1) / 2; ag = c2(nt); ags = c2(nat)
    if ps_pairs == 0 or tot == ps_pairs: return np.nan
    ps = ags / ps_pairs; pd = (ag - ags) / (tot - ps_pairs)
    return np.nan if pd >= 1 else (ps - pd) / (1 - pd)
def kap_sets(actors, targets, reps=REPS):
    """one target drawn per object (objects with several words), averaged over draws"""
    if all(len(t) == 1 for t in targets): return float(kap(actors, [next(iter(t)) for t in targets]))
    return float(np.nanmean([kap(actors, [rng.choice(sorted(t)) for t in targets]) for _ in range(reps)]))
def perm_p(actors, targets, obs, nperm=NPERM):
    fixed = [next(iter(t)) if len(t) == 1 else rng.choice(sorted(t)) for t in targets]; a = np.array(actors); ge = 0
    for _ in range(nperm):
        if kap(nrng.permutation(a), fixed) >= obs: ge += 1
    return (1 + ge) / (1 + nperm)
# Haghia Triada nodules
O = json.load(open(ROOT + "/data/objects.json"))
HT = [dict(seal=o["seal"], scribe=o.get("scribe"), mark={o["reading"]}, fam={o.get("mark")} if o.get("mark") else set())
      for o in O if o.get("site") == "Haghia Triada" and o["object"] == "Nodule" and o.get("seal") and o.get("reading")]
# Thebes Wu nodules
TH = []
for d in aegean.load("damos"):
    if not d.id.startswith("TH Wu"): continue
    s = [t.text.split("=")[1] for t in d.tokens if t.text.startswith("sigillum=")]
    if not s: continue
    w = {t.text for t in d.tokens if t.kind.value == "word" and not any(c in t.text for c in "[]?")}
    g = {re.sub(r"[:+].*$", "", t.text) for t in d.tokens if t.kind.value == "logogram"}
    sc = d.meta.scribe.replace("?", "").strip() or None
    TH.append(dict(seal=s[0], scribe=sc, mark=w, goods=g))
res = dict(n_HT=len(HT), seals_HT=len({x["seal"] for x in HT}), n_TH=len(TH), seals_TH=len({x["seal"] for x in TH}))
def block(X, target):
    Y = [x for x in X if x[target]]; Z = [x for x in Y if x["scribe"]]
    out = dict(objects=len(Y), seals=len({x["seal"] for x in Y}))
    ks = kap_sets([x["seal"] for x in Y], [x[target] for x in Y]); out["seal_all"] = dict(kappa=round(ks, 3), p=round(perm_p([x["seal"] for x in Y], [x[target] for x in Y], ks), 4))
    if len(Z) > 3:
        a = kap_sets([x["seal"] for x in Z], [x[target] for x in Z]); b = kap_sets([x["scribe"] for x in Z], [x[target] for x in Z])
        out["both"] = dict(objects=len(Z), seals=len({x["seal"] for x in Z}), scribes=len({x["scribe"] for x in Z}),
                           seal=round(a, 3), seal_p=round(perm_p([x["seal"] for x in Z], [x[target] for x in Z], a), 4),
                           scribe=round(b, 3), scribe_p=round(perm_p([x["scribe"] for x in Z], [x[target] for x in Z], b), 4), gap=round(a - b, 3))
    return out
res["HT_mark"] = block(HT, "mark"); print("HT mark", res["HT_mark"], flush=True)
res["HT_family"] = block(HT, "fam"); print("HT family", res["HT_family"], flush=True)
res["TH_word"] = block(TH, "mark"); print("TH word", res["TH_word"], flush=True)
res["TH_goods"] = block(TH, "goods"); print("TH goods", res["TH_goods"], flush=True)
# HT seals at Thebes's seal profile: as many seals as Thebes, each with as many nodules as its Thebes counterpart
# (HT seals with at least that many nodules, nodules drawn at random), kappa seal -> exact mark and -> mark family
def prof(X, target): return sorted(collections.Counter(x["seal"] for x in X if x[target]).values(), reverse=True)
for th in ("TH_word", "TH_goods"):
    P = prof(TH, "mark" if th == "TH_word" else "goods"); thk = res[th]["seal_all"]["kappa"]; out = dict(seal_profile=P)
    for tgt in ("mark", "fam"):
        by = collections.defaultdict(list)
        for x in HT:
            if x[tgt]: by[x["seal"]].append(x)
        vals = []
        for _ in range(DRAWS):
            used, S = set(), []
            for k in P:
                c = [h for h in by if len(by[h]) >= k and h not in used]
                if not c: S = None; break
                h = rng.choice(sorted(c)); used.add(h); S += rng.sample(by[h], k)
            if S:
                v = kap([x["seal"] for x in S], [next(iter(x[tgt])) for x in S])
                if v == v: vals.append(v)
        v = np.array(vals)
        out[tgt] = dict(draws=len(v), mean=round(float(v.mean()), 3), p5=round(float(np.percentile(v, 5)), 3), p95=round(float(np.percentile(v, 95)), 3),
                        share_HT_at_or_below_TH=round(float(np.mean(v <= thk)), 4))
    res[f"HT_seals_at_{th}_profile"] = out; print(th, out, flush=True)
# diagnostic: on HT nodules each inscribing hand writes (almost) one mark, so scribe -> mark is ~1 and the seal-versus-
# scribe gap cannot be read there (hands on single-sign nodules are told apart by the sign they wrote)
Z = [x for x in HT if x["scribe"]]; per = collections.defaultdict(set)
for x in Z: per[x["scribe"]] |= x["mark"]
res["HT_nodule_hands"] = dict(hands=len(per), hands_with_one_mark=sum(len(v) == 1 for v in per.values()),
                              seals_per_hand_max=max(len({y["seal"] for y in Z if y["scribe"] == h}) for h in per))
print(res["HT_nodule_hands"])
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/seal_control.json", "w"), indent=1)
# ---- robustness of the Thebes comparison ----
def eff(labels):  # effective number of classes, exp(Shannon entropy)
    c = np.array(list(collections.Counter(labels).values()), float); q = c / c.sum(); return float(np.exp(-(q * np.log(q)).sum()))
def ht_matched(P, lab, pool, draws=DRAWS):
    by = collections.defaultdict(list)
    for x in pool:
        l = lab(x)
        if l is not None: by[x["seal"]].append(l)
    vals = []
    for _ in range(draws):
        used, S, A = set(), [], []
        for k in P:
            c = [h for h in by if len(by[h]) >= k and h not in used]
            if not c: S = None; break
            h = rng.choice(sorted(c)); used.add(h); S += rng.sample(by[h], k); A += [h] * k
        if S:
            v = kap(A, S)
            if v == v: vals.append(v)
    return np.array(vals)
def th_kappa(lab):
    Y = [(x["seal"], lab(x)) for x in TH if lab(x) is not None]
    return kap([a for a, _ in Y], [b for _, b in Y]), [a for a, _ in Y], [b for _, b in Y]
rob = {}
# Thebes targets: goods (species), goods with sex, first word
TH_raw = {}
for d in aegean.load("damos"):
    if d.id.startswith("TH Wu"):
        s = [t.text.split("=")[1] for t in d.tokens if t.text.startswith("sigillum=")]
        lg = [t.text for t in d.tokens if t.kind.value == "logogram"]
        if s and lg: TH_raw[len(TH_raw)] = (s[0], lg[0])
th_targets = {"goods (species)": [(s, re.sub(r"[:+].*$", "", g)) for s, g in TH_raw.values()],
              "goods with sex": [(s, g) for s, g in TH_raw.values()]}
mark_counts = collections.Counter(next(iter(x["mark"])) for x in HT)
for name, pairs in th_targets.items():
    k_th = float(kap([a for a, _ in pairs], [b for _, b in pairs])); e_th = eff([b for _, b in pairs])
    P = sorted(collections.Counter(a for a, _ in pairs).values(), reverse=True)
    # HT marks coarsened to the same effective number of classes: keep the commonest m marks, rest -> "other"
    best = None
    for m in range(1, len(mark_counts) + 1):
        keep = {w for w, _ in mark_counts.most_common(m)}
        e = eff([w if w in keep else "other" for w in (next(iter(x["mark"])) for x in HT)])
        if best is None or abs(e - e_th) < abs(best[1] - e_th): best = (m, e, keep)
    m, e_ht, keep = best
    out = dict(thebes_kappa=round(k_th, 3), thebes_eff_classes=round(e_th, 2), thebes_nodules=len(pairs), seal_profile=P)
    for vname, lab, ee in (("HT exact mark", lambda x: next(iter(x["mark"])), eff([next(iter(x["mark"])) for x in HT])),
                           (f"HT commonest {m} marks + other", lambda x, keep=keep: (lambda w: w if w in keep else "other")(next(iter(x["mark"]))), e_ht)):
        v = ht_matched(P, lab, HT)
        out[vname] = dict(eff_classes=round(ee, 2), mean=round(float(v.mean()), 3), p5=round(float(np.percentile(v, 5)), 3), p95=round(float(np.percentile(v, 95)), 3),
                          share_HT_at_or_below_TH=round(float(np.mean(v <= k_th)), 4))
    # Thebes p by shuffling seals (NPERM)
    a = np.array([s for s, _ in pairs]); b = [g for _, g in pairs]
    out["thebes_p"] = round((1 + sum(kap(nrng.permutation(a), b) >= k_th for _ in range(NPERM))) / (1 + NPERM), 4)
    rob[name] = out; print("granularity", name, out, flush=True)
# leave one seal out: drop each HT seal with 20+ nodules in turn (goods-species profile, exact mark)
pairs = th_targets["goods (species)"]; k_th = float(kap([a for a, _ in pairs], [b for _, b in pairs]))
P = sorted(collections.Counter(a for a, _ in pairs).values(), reverse=True); loo = {}
for sd, n in collections.Counter(x["seal"] for x in HT).most_common():
    if n < 20: break
    v = ht_matched(P, lambda x: next(iter(x["mark"])), [x for x in HT if x["seal"] != sd], draws=max(200, DRAWS // 2))
    loo[sd] = dict(nodules=n, mean=round(float(v.mean()), 3), share_HT_at_or_below_TH=round(float(np.mean(v <= k_th)), 4))
rob["leave_one_seal_out"] = loo; print("loo", loo, flush=True)
rob["leave_one_seal_out_worst"] = max(loo.items(), key=lambda kv: kv[1]["share_HT_at_or_below_TH"])[0]
res["robustness"] = rob
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/seal_control.json", "w"), indent=1)
