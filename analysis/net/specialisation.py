"""P7 archaeological question with known answers: were Minoan scribes departmentalised like Mycenaean ones?
For each archive with hand attributions (Linear A: Haghia Triada, Khania, Zakros; Linear B: Knossos, Pylos), tablets
(faces merged) carry a set of words and a set of commodity signs. Specialisation = how much more often two tablets by
the same hand share a word (or a commodity) than two tablets by different hands: ratio and difference. Linear B
archives are sampled to the Minoan archive's exact hand profile (same number of hands, same tablets per hand), 500
draws, so size and hand counts are matched. Variants: content words only (the archive's 5 commonest words removed);
attribution noise (share of Knossos hand labels reassigned at random needed to fall to the Minoan value).
Writes data/specialisation.json."""
import os, sys, re, json, random, itertools, collections
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import aegean
rng = random.Random(8); N = int(os.environ.get("DRAWS", 500))
def clean(w): return "-" in w and not any(c in w for c in "[]?⌞⌟̣")
def tablets(corpus, keep, hand_of):
    T = collections.defaultdict(lambda: [None, set(), set()])
    for d in aegean.load(corpus):
        if not keep(d): continue
        h = hand_of(d)
        if not h: continue
        key = re.sub(r"[a-e]$", "", d.id.split("+")[0].strip()); t = T[key]; t[0] = h
        t[1] |= {x.text for x in d.tokens if x.kind.value == "word" and clean(x.text)}
        t[2] |= {coarse(x.text) for x in d.tokens if is_good(x)} - {None}
    return [tuple(v) for v in T.values() if v[1] or v[2]]
COARSE = [("grain", ("GRA", "HORD", "FAR")), ("wine", ("VIN",)), ("oil", ("OLE",)), ("olives", ("OLIV",)), ("figs", ("NI",)),
          ("livestock", ("OVIS", "CAP", "SUS", "BOS", "EQU")), ("people", ("VIR", "MUL")), ("textiles", ("LANA", "TELA", "TUN")),
          ("metal", ("AES", "AUR")), ("spices", ("CYP", "AROM", "CROC")), ("vessels", ("VAS",))]
LA_SIGNS = [("livestock", r"\*2[123][FM]?|AU|CAPm|CAPf"), ("olives", r"\*OLIV"), ("wine", r"VIN[ab]|\*131[ABC]?"), ("vessels", r"\*4(0\d|1[0-8])(VAS|-VS.*)?")]   # Linear A's own signs for sheep, goat, cattle (*21-*23), pig (AU) and vessels (*400-*418)
def coarse(sign):
    s = re.sub(r"[\[\]:;].*$", "", sign.split("+")[0])
    for k, pat in LA_SIGNS:
        if re.fullmatch(pat, s): return k
    for k, keys in COARSE:
        if s in keys or (k == "vessels" and "VAS" in sign): return k
    return None
def is_good(x): return x.kind.value == "logogram" or re.match(r"\*4(0\d|1[0-8])-VS", x.text) is not None   # a vessel sign with a word written in it is stored as a word
def tab_kind(d): return re.match(r"^[A-Z]+\d", d.id) is not None   # Linear A tablet ids (no W/Z class letters)
LA = {s: tablets("lineara", lambda d, s=s: d.id.startswith(s) and tab_kind(d), lambda d: d.meta.scribe) for s in ("HT", "KH", "ZA")}
LB = {s: tablets("damos", lambda d, s=s: d.id.startswith(s), lambda d: d.meta.scribe.replace("?", "").strip() or None) for s in ("KN", "PY", "TH", "MY")}
def _fs(d): return (d.meta.findspot or "").split(",")[-1].strip().split(":")[0].split(" — ")[0].split("+")[0].strip()
# one office: hands drawn only from a single deposit (Pylos Archives Room 8; Knossos I3)
LB["PY Room 8"] = tablets("damos", lambda d: d.id.startswith("PY") and _fs(d) == "Room 8", lambda d: d.meta.scribe.replace("?", "").strip() or None)
LB["KN I3"] = tablets("damos", lambda d: d.id.startswith("KN") and _fs(d) == "I3", lambda d: d.meta.scribe.replace("?", "").strip() or None)
def stat(T, which, drop=frozenset()):
    sets = [(t[1] - drop) if which == "words" else t[2] for t in T]; hands = [t[0] for t in T]
    same, diff = [], []
    for i, j in itertools.combinations(range(len(T)), 2):
        if not sets[i] or not sets[j]: continue
        (same if hands[i] == hands[j] else diff).append(bool(sets[i] & sets[j]))
    s = np.mean(same) if same else np.nan; d = np.mean(diff) if diff else np.nan
    return s, d
def top(T, k=5):   # ties broken by the word itself, not by hash order
    c = collections.Counter(w for t in T for w in t[1]); return frozenset(w for w, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:k])
def profile(T): return sorted(collections.Counter(t[0] for t in T).values(), reverse=True)
def matched(Tlb, prof):
    by = collections.defaultdict(list)
    for t in Tlb: by[t[0]].append(t)
    out = []; used = set()
    for k in prof:
        cand = [h for h, v in by.items() if len(v) >= k and h not in used]
        if not cand: return None
        h = rng.choice(cand); used.add(h); out += rng.sample(by[h], k)
    return out
def matched_relaxed(Tlb, prof):
    """for a single deposit with fewer large hands: the largest available hands take the largest slots, each giving
    min(k, its tablets) tablets"""
    by = collections.defaultdict(list)
    for t in Tlb: by[t[0]].append(t)
    hs = sorted(by, key=lambda h: -len(by[h]))
    if len(hs) < len(prof): return None
    out = []
    for k, h in zip(prof, hs[:len(prof)]): out += rng.sample(by[h], min(k, len(by[h])))
    return out
def summarise(vals):
    v = np.array([x for x in vals if np.isfinite(x)]); return dict(mean=round(float(v.mean()), 3), p5=round(float(np.percentile(v, 5)), 3), p95=round(float(np.percentile(v, 95)), 3))
def kappa_goods(T, reps=50):
    """one commodity class drawn per tablet (tablets with goods only); chance-corrected same-hand agreement
    (P_same - P_diff) / (1 - P_diff), averaged over draws"""
    G = [t for t in T if t[2]]; ks = []
    for _ in range(reps):
        pick = [rng.choice(sorted(t[2])) for t in G]; same, diff = [], []
        for i, j in itertools.combinations(range(len(G)), 2): (same if G[i][0] == G[j][0] else diff).append(pick[i] == pick[j])
        if same and diff and np.mean(diff) < 1: ks.append((np.mean(same) - np.mean(diff)) / (1 - np.mean(diff)))
    return float(np.mean(ks)) if ks else np.nan
res = {}
for la, T in LA.items():
    prof = [k for k in profile(T) if k >= 1]; Th = [t for t in T]
    if len(prof) < 2: continue
    r = dict(tablets=len(T), hands=len(prof), profile=prof)
    for which in ("words", "content words", "goods"):
        drop = top(T) if which == "content words" else frozenset(); w = "goods" if which == "goods" else "words"
        s, d = stat(T, w, drop); r[which] = dict(minoan=dict(same=round(s, 3), diff=round(d, 3), excess=round(s - d, 3), ratio=round(s / d, 2) if d else None))
        for lb, TB in LB.items():
            ex, ra = [], []
            for _ in range(N):
                M = matched(TB, prof)
                if M is None: break
                s2, d2 = stat(M, w, top(M) if which == "content words" else frozenset()); ex.append(s2 - d2); ra.append(s2 / d2 if d2 else np.inf)
            if ex:
                ex = np.array(ex); r[which][lb] = dict(excess=summarise(ex), ratio=summarise([x for x in ra if np.isfinite(x)]),
                                                        share_at_or_below_minoan=round(float((ex <= s - d).mean()), 4))
        print(la, which, r[which], flush=True)
    kg = kappa_goods(T, 400); kd = {}
    for lb, TB in LB.items():
        vals = []
        for _ in range(max(N // 5, 40)):
            M = (matched_relaxed if " " in lb else matched)([t for t in TB if t[2]] , [k for k in profile([t for t in T if t[2]])])
            if M is None: break
            vals.append(kappa_goods(M, reps=10))
        if vals: kd[lb] = dict(summarise(vals), share_at_or_below_minoan=round(float(np.mean(np.array(vals) <= kg)), 4))
    r["goods_kappa_one_class_per_tablet"] = dict(minoan=round(kg, 3), **kd); print(la, "kappa", r["goods_kappa_one_class_per_tablet"], flush=True)
    res[la] = r
# attribution noise on Knossos at Haghia Triada's profile: share of labels reassigned that brings the excess to HT's
prof = profile(LA["HT"]); s, d = stat(LA["HT"], "words"); ht_ex = s - d; noise = {}
for q in (0, .25, .5, .75, 1.0):
    ex = []
    for _ in range(max(N // 5, 50)):
        M = matched(LB["KN"], prof); hs = [t[0] for t in M]
        M = [(rng.choice(hs) if rng.random() < q else t[0], t[1], t[2]) for t in M]; s2, d2 = stat(M, "words"); ex.append(s2 - d2)
    noise[str(q)] = round(float(np.mean(ex)), 3)
kn = {}
GT = [t for t in LA["HT"] if t[2]]; profg = profile(GT)
for q in (0, .25, .5, .75, .9, 1.0):
    vals = []
    for _ in range(40):
        M = matched([t for t in LB["KN"] if t[2]], profg); hs = [t[0] for t in M]
        M = [(rng.choice(hs) if rng.random() < q else t[0], t[1], t[2]) for t in M]; vals.append(kappa_goods(M, reps=10))
    kn[str(q)] = round(float(np.mean(vals)), 3)
res["knossos_attribution_noise_vs_HT"] = dict(HT_excess=round(ht_ex, 3), knossos_excess_by_share_reassigned=noise, HT_goods_kappa=round(kappa_goods(LA["HT"], 400), 3), knossos_goods_kappa_by_share_reassigned=kn)
print(res["knossos_attribution_noise_vs_HT"])
# single-commodity tablets only
sc = {}
for la in ("HT", "KH"):
    T = [t for t in LA[la] if len(t[2]) == 1]; hc = collections.Counter(t[0] for t in T); T = [t for t in T if hc[t[0]] >= 2]
    kg = kappa_goods(T, 5); row = dict(tablets=len(T), hands=len({t[0] for t in T}), minoan=round(kg, 3))
    for lb in ("KN", "PY"):
        TB = [t for t in LB[lb] if len(t[2]) == 1]; vals = []
        for _ in range(100):
            M = matched(TB, profile(T))
            if M is None: break
            vals.append(kappa_goods(M, 3))
        if vals: row[lb] = dict(summarise(vals), share_at_or_below_minoan=round(float(np.mean(np.array(vals) <= kg)), 4))
    sc[la] = row
res["single_commodity_tablets"] = sc; print("single", sc)
# rooms (findspots): hand-room and room-commodity agreement, Haghia Triada vs Knossos findspots matched in size
def rooms(corpus, pre, tabonly):
    T = collections.defaultdict(lambda: [None, None, set()])
    for d in aegean.load(corpus):
        if not d.id.startswith(pre) or (tabonly and not tab_kind(d)) or not d.meta.findspot: continue
        fs = d.meta.findspot if corpus == "lineara" else d.meta.findspot.split(",")[-1].strip().split(":")[0]
        if not fs: continue
        k = re.sub(r"[a-e]$", "", d.id.split("+")[0].strip()); t = T[k]; t[0] = fs
        t[1] = (d.meta.scribe or "").replace("?", "").strip() or t[1]; t[2] |= {coarse(x.text) for x in d.tokens if is_good(x)} - {None}
    return list(T.values())
def kap_pairs(items):
    same, diff = [], []
    for (a1, b1), (a2, b2) in itertools.combinations(items, 2): (same if a1 == a2 else diff).append(b1 == b2)
    pd = np.mean(diff); return (np.mean(same) - pd) / (1 - pd)
RH, RK = rooms("lineara", "HT", True), rooms("damos", "KN", False)
hr = [(t[1], t[0]) for t in RH if t[1]]; prof_hr = sorted(collections.Counter(h for h, _ in hr).values(), reverse=True)
byh = collections.defaultdict(list)
for t in RK:
    if t[1]: byh[t[1]].append((t[1], t[0]))
vals = []
for _ in range(200):
    used = set(); M = []
    for k in prof_hr:
        c = [h for h, v in byh.items() if len(v) >= k and h not in used]; h = rng.choice(c); used.add(h); M += rng.sample(byh[h], k)
    vals.append(kap_pairs(M))
rc = [(t[0], None, t[2]) for t in RH if t[2]]; rc_k = kappa_goods(rc)
byr = collections.defaultdict(list)
for t in RK:
    if t[2]: byr[t[0]].append((t[0], None, t[2]))
prof_rc = sorted(collections.Counter(t[0] for t in rc).values(), reverse=True); v2 = []
for _ in range(100):
    used = set(); M = []
    for k in prof_rc:
        c = [h for h, v in byr.items() if len(v) >= k and h not in used]; h = rng.choice(c); used.add(h); M += rng.sample(byr[h], k)
    v2.append(kappa_goods(M, 10))
def room_fs_py(fs): return fs.split(" — ")[0].split("+")[0].strip()
RP = [[room_fs_py(t[0]), t[1], t[2]] for t in rooms("damos", "PY", False)]
byp = collections.defaultdict(list)
for t in RP:
    if t[2]: byp[t[0]].append((t[0], None, t[2]))
v3 = []
for _ in range(100):
    used = set(); M = []
    for k in prof_rc:
        c = [h for h, v in byp.items() if len(v) >= k and h not in used]
        if not c: M = None; break
        h = rng.choice(c); used.add(h); M += rng.sample(byp[h], k)
    if M: v3.append(kappa_goods(M, 10))
res["rooms_HT"] = dict(hand_room=dict(minoan=round(kap_pairs(hr), 3), KN=summarise(vals)), room_commodity=dict(minoan=round(rc_k, 3), KN=dict(summarise(v2), share_at_or_below_minoan=round(float(np.mean(np.array(v2) <= rc_k)), 4)),
                       PY=dict(summarise(v3), share_at_or_below_minoan=round(float(np.mean(np.array(v3) <= rc_k)), 4)) if v3 else None))
print("rooms", res["rooms_HT"])
# names vs terms shared by same-hand tablets (Linear A kinds from the evidence store; Linear B from the key)
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
KB = {**SERIES_GOLD, **GOLD}; KA = {w: v.get("kind") for w, v in json.load(open(ROOT + "/data/evidence.json"))["ledger"].items()}
def exc(T, K, kinds):
    same, diff = [], []
    for a, b in itertools.combinations(T, 2):
        A = {w for w in a[1] if K.get(w) in kinds}; B = {w for w in b[1] if K.get(w) in kinds}
        if A and B: (same if a[0] == b[0] else diff).append(bool(A & B))
    return (np.mean(same) - np.mean(diff)) if same and diff else np.nan
nt = {}
for name, ka, kb in (("names", ("person", "name"), ("person",)), ("terms", ("transaction", "place", "religious", "other"), ("transaction", "place", "qualifier", "function", "title", "goods", "religious"))):
    e = exc(LA["HT"], KA, ka); vals = []
    for _ in range(200):
        v = exc(matched(LB["KN"], profile(LA["HT"])), KB, kb)
        if v == v: vals.append(v)
    nt[name] = dict(HT=round(float(e), 3), KN=dict(summarise(vals), share_at_or_below_minoan=round(float(np.mean(np.array(vals) <= e)), 4)))
res["names_vs_terms_HT"] = nt; print("names/terms", nt)
# where Haghia Triada does specialise: seals on nodules against the two families of written marks (sealmarks)
NOD = [o for o in json.load(open(ROOT + "/data/objects.json")) if o.get("site") == "Haghia Triada" and o["object"] == "Nodule" and o.get("seal")]
def mg(o):
    m = (o.get("reading") or "").split("-")
    return "*301/ZE" if ("*301" in m or "ZE" in m) else "KA/KU/SI/RO/TE" if any(x in m for x in ("KA", "KU", "SI", "RO", "TE")) else None
sm = [(o["seal"], mg(o)) for o in NOD if mg(o)]
ss = [(o["seal"], o["scribe"]) for o in NOD if o.get("scribe")]
ring = collections.Counter(o["scribe"] for o in NOD if o["seal"] == "CMS II.6 11" and o.get("scribe"))
res["HT_seal_vs_mark_family"] = dict(nodules=len(sm), seals=len({a for a, _ in sm}), kappa=round(float(kap_pairs(sm)), 3),
                                     seal_vs_nodule_scribe_kappa=round(float(kap_pairs(ss)), 3), nodules_with_scribe=len(ss),
                                     ring_CMS_II_6_11=dict(scribes=len(ring), nodules=sum(ring.values()), mark_family_purity=next((r["purity_pct"] for r in json.load(open(ROOT + "/data/seal_marks.json")) if r["seal"] == "CMS II.6 11"), None)))
print("seals", res["HT_seal_vs_mark_family"])
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/specialisation.json", "w"), indent=1)
# upper bound: Knossos hands degraded by reassigning a share q of labels; for which true agreement would a value as low
# as Haghia Triada's still appear in 5% of matched draws?
ub = {}; GT = [t for t in LA["HT"] if t[2]]; profg = profile(GT); htk = kappa_goods(LA["HT"], 400)
for q in (0.3, 0.4, 0.5, 0.6, 0.7):
    vals = []
    for _ in range(60):
        M = matched([t for t in LB["KN"] if t[2]], profg); hs = [t[0] for t in M]
        M = [(rng.choice(hs) if rng.random() < q else t[0], t[1], t[2]) for t in M]; vals.append(kappa_goods(M, 8))
    ub[str(q)] = dict(mean_kappa=round(float(np.mean(vals)), 3), share_at_or_below_HT=round(float(np.mean(np.array(vals) <= htk)), 3))
res["upper_bound_HT"] = dict(HT_kappa=round(htk, 3), knossos_degraded=ub); print("upper bound", res["upper_bound_HT"])
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/specialisation.json", "w"), indent=1)
# robustness: each script's own commodity signs (no mapping between the scripts)
def raw(x):
    h = re.sub(r"[\[\]:;].*$", "", x.split("+")[0])
    return h if (len(h) >= 3 and h.isupper() and h.isalpha()) or h.startswith("*") else None
def raw_tabs(corpus, keep, hand):
    T = collections.defaultdict(lambda: [None, set(), set()])
    for d in aegean.load(corpus):
        if not keep(d) or not hand(d): continue
        k = re.sub(r"[a-e]$", "", d.id.split("+")[0].strip()); t = T[k]; t[0] = hand(d)
        t[2] |= {raw(x.text) for x in d.tokens if x.kind.value == "logogram"} - {None}
    return [tuple(v) for v in T.values() if v[2]]
RHT = raw_tabs("lineara", lambda d: d.id.startswith("HT") and tab_kind(d), lambda d: d.meta.scribe)
rk = kappa_goods(RHT, 400); rr = dict(HT=round(rk, 3), tablets=len(RHT))
for lb in ("KN", "PY"):
    TB = raw_tabs("damos", lambda d, lb=lb: d.id.startswith(lb), lambda d: d.meta.scribe.replace("?", "").strip() or None)
    vals = [kappa_goods(matched(TB, profile(RHT)), 8) for _ in range(60)]
    rr[lb] = dict(summarise(vals), share_at_or_below_minoan=round(float(np.mean(np.array(vals) <= rk)), 4))
res["raw_logograms_HT"] = rr; print("raw", rr)
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/specialisation.json", "w"), indent=1)
# words written by 3+ hands: Haghia Triada vs Linear B matched to its hand profile
def multi(T, k=3):
    H = collections.defaultdict(set)
    for h, ws, _ in T:
        for w in ws: H[w].add(h)
    return sorted([w for w in H if len(H[w]) >= k], key=lambda w: -len(H[w])), {w: len(H[w]) for w in H}
ws, Hn = multi(LA["HT"]); mh = dict(HT=dict(n=len(ws), words={w: Hn[w] for w in ws}))
for lb in ("KN", "PY"):
    vals = []; ex = collections.Counter()
    for _ in range(200):
        m, _ = multi(matched(LB[lb], profile(LA["HT"]))); vals.append(len(m)); ex.update(m)
    mh[lb] = dict(summarise(vals), share_at_or_above_minoan=round(float(np.mean(np.array(vals) >= len(ws))), 4), commonest=ex.most_common(6))
res["words_by_3plus_hands"] = mh; print("multihand", mh)
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/specialisation.json", "w"), indent=1)
# summaries vs primary records; within single Haghia Triada rooms
TOT = {"to-so", "to-sa", "to-so-de", "to-sa-de", "to-so-pa"}
def lb_tot(pre):
    T = collections.defaultdict(lambda: [None, set(), set(), False])
    for d in aegean.load("damos"):
        if not d.id.startswith(pre) or not d.meta.scribe: continue
        k = re.sub(r"[a-e]$", "", d.id.split("+")[0].strip()); t = T[k]; t[0] = d.meta.scribe.replace("?", "").strip()
        ws = {x.text for x in d.tokens if x.kind.value == "word"}; t[1] |= ws; t[2] |= {coarse(x.text) for x in d.tokens if is_good(x)} - {None}; t[3] = t[3] or bool(ws & TOT)
    return [tuple(v[:3]) for v in T.values() if v[2] and v[3]]
HTg = [t for t in LA["HT"] if t[2]]
summ = dict(HT_with_KU_RO=dict(kappa=round(kappa_goods([t for t in HTg if "KU-RO" in t[1]]), 3), tablets=sum("KU-RO" in t[1] for t in HTg)),
            HT_without=dict(kappa=round(kappa_goods([t for t in HTg if "KU-RO" not in t[1]]), 3), tablets=sum("KU-RO" not in t[1] for t in HTg)))
for lb in ("KN", "PY"):
    S_ = lb_tot(lb); summ[lb + "_summaries"] = dict(kappa=round(kappa_goods(S_), 3), tablets=len(S_), hands=len({t[0] for t in S_}))
res["summaries_vs_primary"] = summ; print("summaries", summ)
RT = collections.defaultdict(lambda: [None, set(), set(), None])
for d in aegean.load("lineara"):
    if d.id.startswith("HT") and tab_kind(d) and d.meta.scribe:
        k = re.sub(r"[a-e]$", "", d.id.split("+")[0].strip()); t = RT[k]; t[0] = d.meta.scribe; t[3] = d.meta.findspot
        t[2] |= {coarse(x.text) for x in d.tokens if is_good(x)} - {None}
wr = {}
for room in ("Villa Magazine", "Casa Room 7"):
    G = [(a, b, c) for a, b, c, f in RT.values() if f == room and c]; hc = collections.Counter(a for a, _, _ in G); G = [g for g in G if hc[g[0]] >= 2]
    k = kappa_goods(G); vals = [kappa_goods(M, 8) for M in (matched(LB["KN"], profile(G)) for _ in range(60)) if M]
    wr[room] = dict(tablets=len(G), hands=len({g[0] for g in G}), kappa=round(k, 3), KN=dict(summarise(vals), share_at_or_below_minoan=round(float(np.mean(np.array(vals) <= k)), 4)) if vals else None)
res["within_room_HT"] = wr; print("within room", wr)
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/specialisation.json", "w"), indent=1)
# is there one generalist 'chief scribe' (as Pylos Hand 1) or are all Haghia Triada hands generalists?
def hand_diversity(T, mint=3):
    """per hand with mint+ tablets: 1 - Simpson concentration of one class drawn per tablet (expected over draws)"""
    by = collections.defaultdict(list)
    for h, _, g in T:
        if g: by[h].append(sorted(g))
    out = []
    for h, L in by.items():
        if len(L) < mint: continue
        ds = []
        for _ in range(50):
            c = collections.Counter(rng.choice(x) for x in L); n = sum(c.values()); ds.append(1 - sum((v / n) ** 2 for v in c.values()))
        out.append(float(np.mean(ds)))
    return sorted(out)
HTd = hand_diversity(LA["HT"]); chief = dict(HT=dict(hands=len(HTd), median=round(float(np.median(HTd)), 3), values=[round(x, 2) for x in HTd]))
for lb, TB, mf in (("KN", LB["KN"], matched), ("PY", LB["PY"], matched), ("PY Room 8", LB["PY Room 8"], matched_relaxed)):
    meds = []; mins = []
    for _ in range(100):
        M = mf([t for t in TB if t[2]], profile([t for t in LA["HT"] if t[2]]))
        if M: v = hand_diversity(M); meds.append(np.median(v)); mins.append(min(v))
    chief[lb] = dict(median=summarise(meds), share_median_at_or_above_HT=round(float(np.mean(np.array(meds) >= np.median(HTd))), 4))
res["generalist_hands"] = chief; print("chief", chief)
# leave one hand out, and bootstrap over tablets, for Haghia Triada's kappa
G = [t for t in LA["HT"] if t[2]]; hs = sorted({t[0] for t in G}); lo = {}
for h in hs:
    if sum(t[0] == h for t in G) >= 3: lo[h] = round(kappa_goods([t for t in G if t[0] != h], 100), 3)
bs = [kappa_goods(rng.sample(G, int(.8 * len(G))), 20) for _ in range(200)]   # 80% subsamples (resampling with replacement duplicates tablets and inflates same-hand agreement)
res["HT_kappa_stability"] = dict(leave_one_hand_out=lo, subsample80_5_95=[round(float(np.percentile(bs, 5)), 3), round(float(np.percentile(bs, 95)), 3)])
print("stability", res["HT_kappa_stability"])
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/specialisation.json", "w"), indent=1)
# tablet level: do multi-entry lists keep to one commodity? Haghia Triada vs Linear B matched by number of entries
def lists(corpus, keep):
    T = collections.defaultdict(lambda: [0, set()])
    for d in aegean.load(corpus):
        if not keep(d): continue
        k = re.sub(r"[a-e]$", "", d.id.split("+")[0].strip()); toks = [t for t in d.tokens if t.kind.value != "separator"]
        T[k][0] += sum(1 for i, t in enumerate(toks[:-1]) if t.kind.value == "word" and toks[i + 1].kind.value in ("numeral", "logogram"))
        T[k][1] |= {coarse(t.text) for t in toks if is_good(t)} - {None}
    return [(e, len(g)) for e, g in T.values() if g and e >= 3]
HL = lists("lineara", lambda d: d.id.startswith("HT") and tab_kind(d)); BL = lists("damos", lambda d: d.id[:2] in ("KN", "PY"))
byb = collections.defaultdict(list)
for e, g in BL: byb[min(e, 10)].append(g)
mv, ov = [], []
for _ in range(500):
    smp = [rng.choice(byb[min(e, 10)]) for e, _ in HL if byb[min(e, 10)]]; mv.append(np.mean(smp)); ov.append(np.mean([x == 1 for x in smp]))
res["lists_mixing_goods"] = dict(HT=dict(tablets=len(HL), mean_classes=round(float(np.mean([g for _, g in HL])), 2), share_one_class=round(float(np.mean([g == 1 for _, g in HL])), 2)),
                                 LB_matched_by_entries=dict(mean_classes=summarise(mv), share_one_class=summarise(ov)))
print("lists", res["lists_mixing_goods"])
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/specialisation.json", "w"), indent=1)
# headings: do tablets that open with the same word record the same goods?
def heads(corpus, keep):
    T = {}
    for d in aegean.load(corpus):
        if not keep(d): continue
        k = re.sub(r"[a-e]$", "", d.id.split("+")[0].strip()); ws = [t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text]
        g = {coarse(t.text) for t in d.tokens if is_good(t)} - {None}
        if k not in T and ws: T[k] = [ws[0], set(ws), set(g)]
        elif k in T: T[k][2] |= g
    return [tuple(v) for v in T.values() if v[2]]
HH = heads("lineara", lambda d: d.id.startswith("HT") and tab_kind(d)); hc = collections.Counter(h for h, _, _ in HH); HH = [t for t in HH if hc[t[0]] >= 2]
hk = kappa_goods(HH, 300); LBH = heads("damos", lambda d: d.id[:2] in ("KN", "PY"))
hv = [kappa_goods(M, 10) for M in (matched(LBH, profile(HH)) for _ in range(100)) if M]
res["headings_HT"] = dict(tablets=len(HH), headings=len({t[0] for t in HH}), top=collections.Counter(t[0] for t in HH).most_common(5), kappa=round(hk, 3),
                         LB_matched=dict(summarise(hv), share_at_or_below_minoan=round(float(np.mean(np.array(hv) <= hk)), 4)))
print("headings", res["headings_HT"])
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/specialisation.json", "w"), indent=1)
# persons (names only) recorded by 3+ hands: Haghia Triada vs Linear B matched (Pylos also without its chief scribe, Hand 1)
def nmulti(T, K, kinds):
    H = collections.defaultdict(set)
    for h, ws, _ in T:
        for w in ws:
            if K.get(w) in kinds: H[w].add(h)
    return sum(len(v) >= 3 for v in H.values())
pm = dict(HT=nmulti(LA["HT"], KA, ("person", "name")))
for lb, TB in (("KN", LB["KN"]), ("PY", LB["PY"]), ("PY without Hand 1", [t for t in LB["PY"] if t[0] != "1"])):
    v = [nmulti(matched(TB, profile(LA["HT"])), KB, ("person",)) for _ in range(200)]
    pm[lb] = dict(summarise(v), share_at_or_above_minoan=round(float(np.mean(np.array(v) >= pm["HT"])), 4))
res["persons_by_3plus_hands"] = pm; print("persons", pm)
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/specialisation.json", "w"), indent=1)
# format: page-like tablets only (3+ entries) in both scripts
def entries_of(corpus, keep):
    E = collections.Counter()
    for d in aegean.load(corpus):
        if not keep(d): continue
        k = re.sub(r"[a-e]$", "", d.id.split("+")[0].strip()); toks = [t for t in d.tokens if t.kind.value != "separator"]
        E[k] += sum(1 for i, t in enumerate(toks[:-1]) if t.kind.value == "word" and toks[i + 1].kind.value in ("numeral", "logogram"))
    return E
def keyed(corpus, keep, hand):
    T = collections.defaultdict(lambda: [None, set(), set()])
    for d in aegean.load(corpus):
        if not keep(d) or not hand(d): continue
        k = re.sub(r"[a-e]$", "", d.id.split("+")[0].strip()); t = T[k]; t[0] = hand(d)
        t[2] |= {coarse(x.text) for x in d.tokens if is_good(x)} - {None}
    return {k: tuple(v) for k, v in T.items() if v[2]}
EA = entries_of("lineara", lambda d: d.id.startswith("HT") and tab_kind(d)); EB = entries_of("damos", lambda d: d.id[:2] in ("KN", "PY"))
HTk = keyed("lineara", lambda d: d.id.startswith("HT") and tab_kind(d), lambda d: d.meta.scribe)
LBk = keyed("damos", lambda d: d.id[:2] in ("KN", "PY"), lambda d: d.meta.scribe.replace("?", "").strip() or None)
HTp = [v for k, v in HTk.items() if EA[k] >= 3]; hcp = collections.Counter(t[0] for t in HTp); HTp = [t for t in HTp if hcp[t[0]] >= 2]
LBp = [v for k, v in LBk.items() if EB[k] >= 3]
pk = kappa_goods(HTp, 300); vals = [kappa_goods(M, 10) for M in (matched(LBp, profile(HTp)) for _ in range(100)) if M]
res["page_tablets_only"] = dict(HT=dict(tablets=len(HTp), hands=len({t[0] for t in HTp}), kappa=round(pk, 3)), LB_pages=dict(tablets=len(LBp), hands=len({t[0] for t in LBp})),
                                LB_matched=dict(summarise(vals), share_at_or_below_minoan=round(float(np.mean(np.array(vals) <= pk)), 4)) if vals else None)
print("pages", res["page_tablets_only"])
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/specialisation.json", "w"), indent=1)
# same commodity inventory: Linear B restricted to the classes Haghia Triada records (and to tablets that keep any)
HTcls = collections.Counter(g for t in LA["HT"] for g in t[2]); keep_cls = {c for c, n in HTcls.items() if n >= 3}
def restrict(T): return [(h, w, g & keep_cls) for h, w, g in T if g & keep_cls]
HTr = restrict(LA["HT"]); rk2 = kappa_goods(HTr, 300); inv = {}
for lb in ("KN", "PY"):
    TB = restrict(LB[lb]); vals = [kappa_goods(M, 10) for M in (matched(TB, profile(HTr)) for _ in range(100)) if M]
    inv[lb] = dict(summarise(vals), share_at_or_below_minoan=round(float(np.mean(np.array(vals) <= rk2)), 4)) if vals else None
res["same_commodity_inventory"] = dict(classes=sorted(keep_cls), HT=round(rk2, 3), **inv); print("inventory", res["same_commodity_inventory"])
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/specialisation.json", "w"), indent=1)
# seal vs mark family against shuffled seals (same deposit; keeps each seal's number of nodules)
sl_seals = [a for a, _ in sm]; sl_marks = [b for _, b in sm]; nulls = []
for _ in range(500):
    p = sl_seals[:]; rng.shuffle(p); nulls.append(kap_pairs(list(zip(p, sl_marks))))
res["HT_seal_vs_mark_family"]["shuffled_seals"] = dict(mean=round(float(np.mean(nulls)), 3), p95=round(float(np.percentile(nulls, 95)), 3),
                                                       p=round(float((1 + sum(x >= kap_pairs(sm) for x in nulls)) / 501), 4))
print("seal null", res["HT_seal_vs_mark_family"]["shuffled_seals"])
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/specialisation.json", "w"), indent=1)
# provenance of Haghia Triada hand attributions; Linear B with plain numeric hands only
PT = collections.defaultdict(lambda: [set(), set()])
for d in aegean.load("lineara"):
    if d.id.startswith("HT") and tab_kind(d):
        k = re.sub(r"[a-e]$", "", d.id.split("+")[0]); PT[k][0].add(d.meta.scribe or ""); PT[k][1] |= {coarse(t.text) for t in d.tokens if is_good(t)} - {None}
att = [v for v in PT.values() if v[0] - {""}]; un = [v for v in PT.values() if not (v[0] - {""})]
def mix(L):
    c = collections.Counter(g for v in L for g in v[1]); n = sum(c.values()); return {k: round(x / n, 2) for k, x in c.most_common()}
res["HT_attribution"] = dict(tablets=len(PT), attributed=len(att), uncertain=sum(any("?" in h for h in v[0]) for v in att),
                             conflicting_faces=sum(len(v[0] - {""}) > 1 for v in att), goods_attributed=mix(att), goods_unattributed=mix(un))
plain = {}
for lb in ("KN", "PY"):
    TB = [t for t in LB[lb] if t[2] and re.fullmatch(r"\d+", t[0])]
    vals = [kappa_goods(M, 10) for M in (matched(TB, profile([t for t in LA["HT"] if t[2]])) for _ in range(150)) if M]
    plain[lb] = dict(summarise(vals), tablets=len(TB), hands=len({t[0] for t in TB}), share_at_or_below_minoan=round(float(np.mean(np.array(vals) <= kappa_goods(LA["HT"], 400))), 4))
res["LB_plain_numeric_hands"] = plain; print("provenance", res["HT_attribution"]["attributed"], plain)
json.dump(json.loads(json.dumps(res, default=float)), open(ROOT + "/data/specialisation.json", "w"), indent=1)
