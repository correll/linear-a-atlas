"""Z215: the Z147 corpus model with a clue-based concept prior and Minoan concepts (owner 12 Dec: 'Yes, both').
Patches z147_model in place (its file is unchanged): concepts from data/lore/clues/z215_concept_map.json are added to the
accounts / religious registers; within each kind the prior over concepts is proportional to 1 + independent clues
(word catalogues: distinct site x medium, image media weighted 0.41 for accounts concepts = Z214's 16%/39%; site catalogues:
distinct sites with the good, contemporaneous != 'no'); the kind level stays uniform as in Z147. Lore terms whose concept list
covers every old goods (religious) concept are extended to the new goods (religious) concepts. notext=True removes the
emission (word-use) evidence, leaving prior + lore only."""
import os, sys, json, glob, re, math, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co")
import z147_model as m
MAP = json.load(open(ROOT + "/data/lore/clues/z215_concept_map.json")); MARKS = json.load(open(ROOT + "/data/z214_marks.json"))
IMAGE = {"fresco", "seal", "relief_vessel", "figurine", "painted_pottery", "larnax", "other"}; IMG_W_ACC = 0.41
OLD_ACC, OLD_REL = list(m.CON["accounts"]), list(m.CON["religious"])
FIX_L12 = False   # Z217 amendment 2: the human-sacrifice switch (+50 to every concept but offering:human) must cover the new concepts too
OLD_GOODS = [c for c in OLD_ACC if m.kind(c) == "goods"]
def kind2(c):
    if c.startswith("good:"): return "goods"
    if c.startswith(("rite:", "symbol:", "being:")): return "religious"
    return m.kind(c)
def clue_weights():
    norm = lambda x: re.sub(r"\s+", " ", x.strip().lower()); lab2c = {l: c for c, ls in MAP["word_concepts"].items() for l in ls}
    ind = collections.defaultdict(dict)   # concept -> {(site, medium): weight}
    for f in glob.glob(ROOT + "/data/lore/clues/frozen_words/words_minoan*.jsonl"):
        for l in open(f):
            if not l.strip(): continue
            c = json.loads(l); con = lab2c.get(MARKS["names"].get(norm(c["concept"])))
            if not con: continue
            acc = con in OLD_ACC or con in MAP["new_accounts_concepts"]
            ind[con][(c.get("site") or "?", c["medium"])] = IMG_W_ACC if (acc and c["medium"] in IMAGE) else 1.0
    g2c = {g: c for c, gs in MAP["site_goods"].items() for g in gs}
    for f in ("mesara", "east", "north", "west_crafts"):
        for l in open(ROOT + f"/data/lore/clues/frozen/{f}.jsonl"):
            if not l.strip(): continue
            c = json.loads(l)
            if c.get("contemporaneous") == "no": continue
            for g in c.get("goods", []):
                if g in g2c: ind[g2c[g]][(c.get("site") or "?", "site-find")] = 1.0
    return {c: 1.0 + sum(v.values()) for c, v in ind.items()}
def setup(prior="clues", new_concepts=True):
    """prior: 'clues' or 'uniform'. Rebinds z147_model's globals."""
    acc = OLD_ACC + (MAP["new_accounts_concepts"] if new_concepts else []); rel = OLD_REL + (MAP["new_religious_concepts"] if new_concepts else [])
    m.CONCEPTS = acc + rel; m.CI = {c: i for i, c in enumerate(m.CONCEPTS)}; m.C = len(m.CONCEPTS)
    m.KOF = np.array([m.KI[kind2(c)] for c in m.CONCEPTS]); m.GOODS_MASK = m.KOF == m.KI["goods"]
    m.DOM = np.zeros((m.N, m.C), bool)
    for w, cs in m.F0["domain"].items():
        cs = list(cs) + ([c for c in acc if c not in OLD_ACC] if any(c in OLD_ACC for c in cs) else []) + ([c for c in rel if c not in OLD_REL] if any(c in OLD_REL for c in cs) else [])
        m.DOM[m.WI[w], [m.CI[c] for c in cs]] = True
    def ext(t):
        cs = set(t.get("concepts", []))
        if not cs: return t
        if FIX_L12 and t.get("source", "").startswith("L12"): return dict(t, concepts=[c for c in m.CONCEPTS if c != "offering:human"])
        if new_concepts and set(OLD_GOODS) <= cs: cs |= {c for c in acc if kind2(c) == "goods"}
        if new_concepts and set(OLD_REL) <= cs: cs |= set(rel)
        return dict(t, concepts=sorted(cs))
    m.F = dict(m.F0, unary=[ext(t) for t in m.F0["unary"]], switches={k: [ext(t) for t in v] for k, v in m.F0["switches"].items()})
    W8 = clue_weights() if prior == "clues" else {}
    def log_prior():
        lp = np.full((m.N, m.C), -np.inf)
        for i in range(m.N):
            ks = collections.Counter(m.KOF[m.DOM[i]]); nk = len(ks)
            for k in ks:
                cs = [c for c in np.where(m.DOM[i])[0] if m.KOF[c] == k]
                wt = np.array([W8.get(m.CONCEPTS[c], 1.0) for c in cs]) if prior == "clues" and m.KINDS[k] in ("goods", "religious") else np.ones(len(cs))
                lp[i, cs] = -math.log(nk) + np.log(wt / wt.sum())
        return lp
    m.log_prior = log_prior
    return W8
m.F0 = m.F; m.FEATS0, m.OV0 = m.FEATS, m.OV
def text(on=True):
    if on: m.FEATS, m.OV = m.FEATS0, m.OV0
    else: m.FEATS, m.OV = [("none", ["x"])], [np.zeros(len(m.D["occ"]), int)]
