"""P31 Z55 (pre-registered 15:1xZ; idea from van der Poel 2019, Leiden BA thesis, not cited). Lists fixed before the run.
TEST: Greek stems with both a Semitic and a Pre-Greek etymology (consonant skeletons of the stems, Greek endings
dropped, aspirates merged with their stops, collapsed as in Z43: K T P R S M N W Y):
  gelg- 'garlic' KRK, kann- 'reed' KN, kanon- 'rod' KNN, kophin- 'basket' KPN, plinth- 'brick' PRNT, tympan- 'drum' TMPN,
  kem- 'muzzle' KM, merinth- 'cord' MRNT, plastig- 'scales' PRSTK, sagen- 'net' SKN, skorpi- 'scorpion' SKRP,
  titan- 'lime' TTN, chlain- 'mantle' KRN, chlamy- 'mantle' KRM.
CONTROL: inherited Indo-European Greek stems of like length: pater PTR, meter MTR, dom- TM, anem- NM, potam- PTM,
  nephel- NPR, thugater TKTR, ker- KR, sperm- SPRM, dendr- TNTR, xul- KSR, gen- KN, zug- SK, agr- KR.
Statistic: stems with an identical skeleton among recurring Linear A words (Z43 skeletons). Nulls: each list's
skeletons with consonants shuffled, and random skeletons of the same lengths from the lists' consonant pool (10,000)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, random, collections
src = open(ROOT + "/analysis/co/z43_dictionary.py").read(); g = {"__name__": "z55"}
exec(compile(src.split("# ---- lexicon index")[0], "z43", "exec"), g); sk_la = g["sk_la"]
import aegean
clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
nd = collections.Counter(w for d in aegean.load("lineara") for w in {t.text for t in d.tokens if t.kind.value == "word" and clean(t.text)})
LA = collections.defaultdict(list)
for w, n in nd.items():
    if n >= 2 and sk_la(w): LA[sk_la(w)].append(w)
TEST = {"gelg- garlic": "KRK", "kann- reed": "KN", "kanon- rod": "KNN", "kophin- basket": "KPN", "plinth- brick": "PRNT", "tympan- drum": "TMPN", "kem- muzzle": "KM",
        "merinth- cord": "MRNT", "plastig- scales": "PRSTK", "sagen- net": "SKN", "skorpi- scorpion": "SKRP", "titan- lime": "TTN", "chlain- mantle": "KRN", "chlamy- mantle": "KRM"}
CTRL = {"pater": "PTR", "meter": "MTR", "dom-": "TM", "anem-": "NM", "potam-": "PTM", "nephel-": "NPR", "thugater": "TKTR", "ker-": "KR", "sperm-": "SPRM",
        "dendr-": "TNTR", "xul-": "KSR", "gen-": "KN", "zug-": "SK", "agr-": "KR"}
rng = random.Random(55); out = {}
for name, L in (("test", TEST), ("control", CTRL)):
    hits = {k: LA[v] for k, v in L.items() if v in LA}; obs = len(hits)
    pool = [c for v in L.values() for c in v]; sh, rn = [], []
    for _ in range(10000):
        sh.append(sum("".join(rng.sample(v, len(v))) in LA for v in L.values())); rn.append(sum("".join(rng.choice(pool) for _ in v) in LA for v in L.values()))
    out[name] = dict(stems=len(L), matched=obs, matches=hits, shuffled_mean=round(sum(sh) / 1e4, 2), p_shuffled=round((1 + sum(x >= obs for x in sh)) / 10001, 4),
                     random_mean=round(sum(rn) / 1e4, 2), p_random=round((1 + sum(x >= obs for x in rn)) / 10001, 4))
    print(name, out[name])
json.dump(out, open(ROOT + "/data/z55_pregreek_conduit.json", "w"), indent=1, ensure_ascii=False)
