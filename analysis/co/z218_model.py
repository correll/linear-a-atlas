"""Z218: the whole-vocabulary corpus model (Z217, amended) with the full Minoan concept inventory (owner 12 Dec: 'Yes, enlarge it').
Concepts = the 36 Z147 concepts + the 271 Minoan concepts of the word-clue catalogues (data/z214_marks.json labels attested in the
words_minoan* catalogues), prefixed 'm:'. The Z215 group concepts (good:*, rite:*, symbol:*, being:*) are dropped: they grouped these labels.
Kind of each Minoan concept from its catalogue class (fixed here): object, animal, plant, material, dress_body -> goods; place_type -> place;
deity_cult_symbol, event_rite -> religious; role_office -> person; activity -> religious for rites and contests (RITE below), 'sealing' ->
transaction, other activities -> person (the word for a craft names its workers, as Linear B occupational terms do).
Prior within a kind: proportional to 1 + independent clues (distinct site x medium; image media weighted 0.41 for non-religious concepts);
word clues count once, at the Minoan concept; the old goods concepts keep only the site-catalogue finds (z215 site_goods map).
Open classes (no vocabulary cap): person, official, workers, townsfolk, offerer, place, origin:place, origin:sanctuary (cult places),
deity:female, deity:male, epithet (divine names and epithets). Every other concept holds up to 3 words; each extra costs log 4.
Sign evidence: a Minoan goods concept inherits the commodity sign of the old concept the Z215 map puts it under (barley -> grain sign).
Everything else as Z217 amended (known words clamped/tier 2, soft registers, coverage log 10, no L15 pairs, L12 fixed)."""
import os, sys, json, glob, re, math, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import z215_model as Z, z147_model as m, z216_model as E, z217_model as K
RITE = {"ceremonial drinking / toast", "single combat / sword fighting", "offering of precious vessels", "boxing", "bull-leaping", "dance",
        "bull capture (roping / netting)", "singing (chorus)", "foot race", "bull hunt"}
KIND_OF_CLASS = {"object": "goods", "animal": "goods", "plant": "goods", "material": "goods", "dress_body": "goods", "place_type": "place",
                 "deity_cult_symbol": "religious", "event_rite": "religious", "role_office": "person"}
OPEN = ["person", "official", "workers", "townsfolk", "offerer", "place", "origin:place", "origin:sanctuary", "deity:female", "deity:male", "epithet"]
IMAGE = Z.IMAGE
def minoan():
    norm = lambda x: re.sub(r"\s+", " ", x.strip().lower()); cls = collections.defaultdict(collections.Counter); ind = collections.defaultdict(dict)
    for f in glob.glob(ROOT + "/data/lore/clues/frozen_words/words_minoan*.jsonl"):
        for l in open(f):
            if not l.strip(): continue
            c = json.loads(l); lab = Z.MARKS["names"][norm(c["concept"])]; cls[lab][c["concept_class"]] += 1
            ind[lab][(c.get("site") or "?", c["medium"])] = c["medium"]
    kinds, wts = {}, {}
    for lab, cc in cls.items():
        k = cc.most_common(1)[0][0]
        kind = KIND_OF_CLASS.get(k) or ("religious" if lab in RITE else "transaction" if lab == "sealing" else "person")
        kinds["m:" + lab] = kind
        wts["m:" + lab] = 1.0 + sum(1.0 if (kind == "religious" or med not in IMAGE) else Z.IMG_W_ACC for med in ind[lab].values())
    return kinds, wts
MK, MW = minoan()
def kind3(c): return MK[c] if c in MK else m.kind(c)
def site_weights():
    g2c = {g: c for c, gs in Z.MAP["site_goods"].items() for g in gs if c in Z.OLD_ACC}; ind = collections.defaultdict(set)
    for f in ("mesara", "east", "north", "west_crafts"):
        for l in open(ROOT + f"/data/lore/clues/frozen/{f}.jsonl"):
            if l.strip():
                c = json.loads(l)
                if c.get("contemporaneous") != "no":
                    for g in c.get("goods", []):
                        if g in g2c: ind[g2c[g]].add(c.get("site") or "?")
    return {c: 1.0 + len(s) for c, s in ind.items()}
def setup(known=True, text=True, prior="clues"):
    Z.FIX_L12 = True
    m.CONCEPTS = list(Z.OLD_ACC) + list(Z.OLD_REL) + sorted(MK); m.CI = {c: i for i, c in enumerate(m.CONCEPTS)}; m.C = len(m.CONCEPTS)
    m.KOF = np.array([m.KI[kind3(c)] for c in m.CONCEPTS]); m.GOODS_MASK = m.KOF == m.KI["goods"]; m.DOM = np.ones((m.N, m.C), bool)
    Z.kind2 = kind3
    goods = [c for c in m.CONCEPTS if kind3(c) == "goods"]; rel = [c for c in m.CONCEPTS if kind3(c) == "religious"]
    oldgoods = [c for c in Z.OLD_ACC if m.kind(c) == "goods"]
    def ext(t):
        cs = set(t.get("concepts", []))
        if not cs: return t
        if t.get("source", "").startswith("L12"): return dict(t, concepts=[c for c in m.CONCEPTS if c != "offering:human"])
        if set(oldgoods) <= cs: cs |= set(goods)
        if set(Z.OLD_REL) <= cs: cs |= set(rel)
        return dict(t, concepts=sorted(cs))
    m.F = dict(m.F0, unary=[ext(t) for t in m.F0["unary"]], switches={k: [ext(t) for t in v] for k, v in m.F0["switches"].items()})
    W8 = dict(site_weights(), **MW) if prior == "clues" else {}
    lp = np.full(m.C, 0.0)
    for k in range(len(m.KINDS)):
        cs = np.where(m.KOF == k)[0]; wt = np.array([W8.get(m.CONCEPTS[c], 1.0) for c in cs])
        lp[cs] = -math.log(len(m.KINDS)) + np.log(wt / wt.sum())
    m.log_prior = lambda: np.tile(lp, (m.N, 1))
    Z.text(text)
    # registers, known words, evidence (as Z217 amended)
    acc = [c for c in m.CONCEPTS if kind3(c) != "religious"]
    X = np.zeros((m.N, m.C)); ia = [m.CI[c] for c in acc]; ir = [m.CI[c] for c in rel]
    for o in ([] if os.environ.get("NO_SOFTREG") == "1" else m.D["occ"]):   # Z223 amendment 1: NO_SOFTREG=1 drops the soft register term
        i = m.WI[o["w"]]; X[i, ia if o["reg"] == "admin" else ir] += math.log(4) / m.NOCC[i]
    if known:
        for w, e in K.KNOWN.items():
            if w not in m.WI: continue
            cs = rel if "RELIGIOUS" in e["concepts"] else [c for c in e["concepts"] if c in m.CI]
            if e["tier"] == 1: X[m.WI[w], [c for c in range(m.C) if m.CONCEPTS[c] not in cs]] = -np.inf
            else: X[m.WI[w], [m.CI[c] for c in cs]] += K.TIERW[2]
    lab2old = {l: c for c, ls in Z.MAP["word_concepts"].items() for l in ls}
    E.OWN = {c: f for f, c in E.FAMS.items() if c}
    for c in MK:
        if lab2old.get(c[2:]) in E.OWN: E.OWN[c] = E.OWN[lab2old[c[2:]]]
    E.P_OWN, E.SKIP_PEOPLE, E.NO_OWN_MISMATCH = 0.9, False, True
    X += E.evidence(site=False)
    E.install(X)
    return dict(rel=rel)
