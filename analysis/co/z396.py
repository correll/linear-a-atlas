"""Z396 (data/z396_key.json): attempts to break Z395's result that HT 31's vessel words have Semitic partners.
PART=1 meaning field, 2 same signs reshuffled, 3 leave one out and vowel weights, 4 other vessel words, 5 Linear B words of
the same shape. Writes data/z396_<part>.json."""
import os, sys, json, re, random, itertools, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co"); import z395 as m
rng = np.random.default_rng(396); r = random.Random(396); P = os.environ["PART"]; D = m.load(); LA = m.z.LA; SEM = ["Akkadian", "Ugaritic", "Aramaic", "Hebrew", "All Semitic"]
LAW = sorted({w for o in json.load(open(ROOT + "/data/objects.json")) for w in (o.get("words") or "").split() if "*" not in w and "-" in w})
REP = ["PU-KO", "DA-RO-PA", "DA-RI-DA", "DU-KA", "PU₂-RE"]; ct = [w for w in m.controls(LAW, LA + REP) if len(w.split("-")) in (2, 3)]
hits = lambda E, rx: (lambda H: (lambda w: m.skel(m.signs(w)) in H))(m.skeletons(E, rx)); res = {}
FIELD = {"vessels": m.VES.pattern, "clothing and textiles": r"garment|cloth|textile|wool|linen|headdress|robe|sash|shoe", "stones and minerals": r"\bstones?\b|mineral|gem\b|clay\b", "plants": r"\bplants?\b|tree|herb|shrub|thorn|reed", "food and drink": r"\bfood|bread|cake|flour|beer|wine|milk|barley|meat|cheese", "animals": r"animal|bird|fish|sheep|goat|donkey|horse|ox\b|insect|snake|lamb|cattle",
 "professions": r"official|profession|craftsman|worker|maker|priest|soldier|servant|attendant|smith|overseer", "tools and weapons": r"\btools?\b|weapon|axe|knife|implement|sword|dagger|spear|bow\b|hoe|plow", "body": r"part of the (human |animal )?body|hand|foot|head|skin|bone|belly|breast|eye", "buildings": r"house|building|temple|room|gate|wall|door|roof", "metals and ornaments": r"gold|silver|copper|bronze|ornament|jewel|ring\b|necklace", "furniture and wood": r"wood|chair|bed|table|furniture|beam|chest\b",
 "land and water": r"field|canal|river|land\b|ditch|garden|meadow|well\b", "law and trade": r"payment|tax|loan|price|debt|legal|contract|merchant|gift", "disease and magic": r"disease|illness|demon|ritual|prayer|omen|incantation", "words and time": r"word|speech|day|month|year|time\b|message"}
if P == "1":      # is 'vessels' the field that suits these words best?
    for k in ("Akkadian", "Greek", "All Semitic"):
        t = {}
        for f, rx in FIELD.items():
            rx = re.compile(rx, re.I); fl = m.flags(D[k], rx)
            if fl.sum() < 10: continue
            U = m.uscore(LA, D[k], fl, rng); t[f] = (int(fl.sum()), round(float(np.mean([U[w][1] for w in LA])), 3), sum(map(hits(D[k], rx), LA)))
        res[k] = dict(sorted(t.items(), key=lambda x: x[1][1]))
if P == "2":      # the thirteen signs of the five words put together in other ways: same signs, same lengths
    G = [s for w in LA for s in w.split("-")]; pw = set(); sets = []
    while len(sets) < 1500:
        g = G[:]; r.shuffle(g); i = 0; q = []
        for w in LA: n = len(w.split("-")); q.append("-".join(g[i:i + n])); i += n
        if len(set(q) & set(LA)) <= 1: sets.append(q); pw |= set(q)
    for k in D:
        fl = m.flags(D[k], m.VES); U = m.uscore(LA + sorted(pw), D[k], fl, rng); h = hits(D[k], m.VES); H = {w: h(w) for w in list(pw) + LA}; o = np.mean([U[w][1] for w in LA]); oc = sum(H[w] for w in LA)
        a = np.array([np.mean([U[w][1] for w in q]) for q in sets]); b = np.array([sum(H[w] for w in q) for q in sets]); res[k] = dict(u=round(float(o), 3), u_exp=round(float(a.mean()), 3), p=round(float((1 + (a <= o + 1e-9).sum()) / (len(sets) + 1)), 4), same_consonants=int(oc), expected=round(float(b.mean()), 2), p_same_consonants=round(float((1 + (b >= oc).sum()) / (len(sets) + 1)), 4))
if P == "3":
    for lam in (0, .15, .3):
        m.VC[:] = lam; np.fill_diagonal(m.VC, 0); m.VC[5, :] = m.VC[:, 5] = 0
        for a, b in (("e", "i"), ("o", "u")): m.VC[m.V2[a], m.V2[b]] = m.VC[m.V2[b], m.V2[a]] = lam / 3
        for k in ("Akkadian", "All Semitic", "Sumerian"):
            U = m.uscore(LA + ct, D[k], m.flags(D[k], m.VES), rng); res[f"{k}, vowel weight {lam}"] = dict(all=m.setp(U, LA, ct, rng)[2], **{"without " + w: m.setp(U, [x for x in LA if x != w], ct, rng)[2] for w in LA})
if P == "4":      # words beside a vessel sign, other than the five written on the drawings
    for k in D:
        fl = m.flags(D[k], m.VES); U = m.uscore(REP + ct, D[k], fl, rng); h = hits(D[k], m.VES); res[k] = dict(p=m.setp(U, REP, ct, rng), same_consonants=sum(map(h, REP)), nearest={w: (round(U[w][0], 2), round(U[w][1], 2), next(x for x in D[k]["ent"][U[w][2]] if m.VES.search(x[1]))) for w in REP})
if P == "5":      # Linear B vessel names of two or three full syllables, the shape of the HT 31 words
    import z387
    VL = [w for w in m.z.LB if (s := m.signs(w)) and all(c for c, _ in s) and len(s) in (2, 3)]; LBW = sorted({t.text for d in z387.damos for t in d.tokens if t.kind.value == "word"}); cb = [w for w in m.controls(LBW, VL) if len(w.split("-")) in (2, 3)]; cb = r.sample(cb, 500)
    for k in D:
        fl = m.flags(D[k], m.VES); U = m.uscore(VL + cb, D[k], fl, rng); UA = m.uscore(LA, D[k], fl, rng); o = np.mean([UA[w][1] for w in LA]); f = [np.mean([U[w][1] for w in c]) for c in itertools.combinations(VL, 5)]
        res[k] = dict(words=VL, linear_b=m.setp(U, VL, cb, rng), hit_words=[w for w in VL if hits(D[k], m.VES)(w)], ht31_u=round(float(o), 3), linear_b_fives_u=round(float(np.mean(f)), 3), share_of_fives_as_good=round(float(np.mean([x <= o for x in f])), 4))
json.dump(res, open(f"{ROOT}/data/z396_{P}.json", "w"), indent=1, ensure_ascii=False); print(P, json.dumps(res, ensure_ascii=False))
