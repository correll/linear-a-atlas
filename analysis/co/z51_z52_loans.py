"""P31 Z51 + Z52 (pre-registered 15:1xZ; owner 09:55 local: loanwords via trade). Uses the Z43 lexicon index and skeletons.
Z51 calibration: Semitic loanwords long accepted in Mycenaean Greek (Masson 1967; Rosół 2013; list to be checked
against Rosół when the owner provides it): ku-mi-no 'cumin', ku-pa-ro 'cyperus / henna', ki-to 'tunic, linen',
sa-sa-ma 'sesame', ku-ru-so 'gold'. Does each skeleton match an entry whose meaning names that good (regex below)?
Chance: the same for its own signs shuffled and for random LB-length sign strings (1,000 each).
Z52: for each Linear A target whose tablets carry exactly ONE goods family, does its skeleton match an entry naming
that good (grain / wine / oil / olives / figs / cloth / livestock)? Count vs the same words with random or shuffled
spellings (1,000 each). Writes data/z51_z52_loans.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, random, collections
src = open(ROOT + "/analysis/co/z43_dictionary.py").read()
g = {"__name__": "z51"}; exec(compile(src.split("BASE = share(")[0], "z43", "exec"), g)
IDX, sk_la, sk_sem, dom, COM, rec = g["IDX"], g["sk_la"], g["sk_sem"], g["dom"], g["COM"], g["rec"]
# full index without the role filter: skeleton -> meanings
FULL = collections.defaultdict(list)
LEX = g["LEX"]
R = json.load(open(LEX + "/semitic_roots.json"))["roots"]
for x in R: FULL[sk_sem(x["ps"])].append(x.get("meaning", "") or "")
for f in ("hebrew_lexicon.jsonl", "akkadian_lexicon.jsonl", "aramaic_lexicon.jsonl", "syriac_lexicon.jsonl", "amarna_canaanite.jsonl"):
    for line in open(LEX + "/" + f):
        e = json.loads(line); FULL[sk_sem(e.get("normalized") or e.get("root") or e.get("form") or "")].append(e.get("meaning", "") or "")
def hit(skel, rx): return skel is not None and any(re.search(rx, m, re.I) for m in FULL.get(skel, []))
rng = random.Random(51); out = {}
LOANS = {"KU-MI-NO": r"cumin", "KU-PA-RO": r"henna|cyper|galingale|bitumen|pitch|copher", "KI-TO": r"tunic|linen|garment|flax|cloth", "SA-SA-MA": r"sesame", "KU-RU-SO": r"\bgold"}
lbsigns = "DA DE DI DO DU KA KE KI KO KU MA ME MI MO MU NA NE NI NO NU PA PE PI PO PU RA RE RI RO RU SA SE SI SO SU TA TE TI TO TU WA WE WI WO JA JE JO A E I O U".split()
z51 = {}
for w, rx in LOANS.items():
    obs = hit(sk_la(w), rx); sh = []; rn = []
    for _ in range(1000):
        sh.append(hit(sk_la("-".join(rng.sample(w.split("-"), len(w.split("-"))))), rx)); rn.append(hit(sk_la("-".join(rng.choice(lbsigns) for _ in w.split("-"))), rx))
    z51[w] = dict(skeleton=sk_la(w), found=obs, chance_shuffled=round(sum(sh) / 1000, 3), chance_random=round(sum(rn) / 1000, 3))
out["Z51"] = z51; print("Z51", z51, flush=True)
TG = [w for w in json.load(open(ROOT + "/data/recurring_unknown_targets.json")) if sk_la(w)]
one = [w for w in TG if len(dom[w]) == 1]
pool = [s for w in rec for s in w.split("-") if not re.search(r"[*₃+]", s)]
def count(skel_of): return sum(1 for w in one if hit(skel_of(w), COM[next(iter(dom[w]))]))
obs = count(sk_la); nr, ns = [], []
for _ in range(1000):
    rnd = {w: sk_la("-".join(rng.choice(pool) for _ in w.split("-"))) for w in one}; nr.append(count(lambda w: rnd[w]))
    shf = {w: sk_la("-".join(rng.sample(w.split("-"), len(w.split("-"))))) for w in one}; ns.append(count(lambda w: shf[w]))
out["Z52"] = dict(targets_one_family=len(one), families=dict(collections.Counter(next(iter(dom[w])) for w in one)), matches=obs,
                  words=[(w, next(iter(dom[w])), [m for m in FULL.get(sk_la(w), []) if re.search(COM[next(iter(dom[w]))], m, re.I)][:3]) for w in one if hit(sk_la(w), COM[next(iter(dom[w]))])],
                  random_mean=round(sum(nr) / 1000, 2), p_random=round((1 + sum(x >= obs for x in nr)) / 1001, 4), shuffled_mean=round(sum(ns) / 1000, 2), p_shuffled=round((1 + sum(x >= obs for x in ns)) / 1001, 4))
print("Z52", out["Z52"])
json.dump(out, open(ROOT + "/data/z51_z52_loans" + ("_hk" if _os.environ.get("HK") else "") + ".json", "w"), indent=1, ensure_ascii=False)
