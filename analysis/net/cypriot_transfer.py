"""Does the grammar test transfer to a third script with a known answer? The Cypriot syllabary writes Greek (Marion,
Kurion) and the non-Greek Eteocypriot (Amathus). For each corpus, word types are drawn down to m types (NRES draws per
size, without replacement) and two measures are taken, both as in the Linear A tests:
  word-final rho / word-initial rho   Spearman correlation, over shared signs with 5+ uses, of the share of a sign's
                                      uses that end (begin) a word, against the whole Knossos Linear B vocabulary
  prefix/suffix balance               affix_matched's enrichment against position-shuffled pseudo-vocabularies
'Power' at size m = share of paired draws in which the Greek corpus is the more Greek-like of the two (higher rho,
lower balance). Pylos Linear B and Linear A drawn to the same m are shown for reference. Caveat built in: Cypriot
spelling writes word-final consonants with a dead -e syllable (-se, -ne, -re), so word endings partly reflect spelling;
the measures are also run with such final syllables dropped (as Linear B would spell the word).
Writes data/cypriot_transfer.json."""
import os, sys, json, random, collections
import numpy as np
from scipy.stats import spearmanr
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
gsrc = open(ROOT + "/analysis/net/grammar_matched.py").read(); exec(gsrc[:gsrc.index("LA = set()")])
asrc = open(ROOT + "/analysis/net/affix_matched.py").read(); exec(asrc[asrc.index("def counts(V)"):asrc.index("LAd = list")])
sys.path.insert(0, ROOT + "/analysis/co"); import cypriot_bed as CB
rng = random.Random(71); NRES = int(os.environ.get("NRES", 2000)); NP = int(os.environ.get("NPSEUDO", 30))
def tup(w): return tuple(x.upper().replace("₂", "2").replace("₃", "3") for x in w.split("-"))
def dropfinal(t): return t[:-1] if len(t) >= 3 and t[-1] in ("SE", "NE", "RE", "KE") else t
C = {"Greek (Marion, Kurion)": [tup(w) for w in CB.types("cypriot", lambda d: d.meta.site in ("Marion", "Kurion"))],
     "Eteocypriot (Amathus)": [tup(w) for w in CB.types("cypriot", lambda d: d.meta.site == "Amathus")]}
KN = [d for d in aegean.load("damos") if d.id.startswith("KN")]; PYD = [d for d in aegean.load("damos") if d.id.startswith("PY")]
KF = set().union(*[wt(d) for d in KN]); rk = rates(KF)
C["Linear B Pylos (reference)"] = sorted(set().union(*[wt(d) for d in PYD]))
C["Linear A (reference)"] = sorted(set().union(*[wt(d) for d in aegean.load("lineara")]))
def rho(V, which, minuse=5):
    occ = collections.Counter(x for w in V for x in w); ini = collections.Counter(w[0] for w in V); fin = collections.Counter(w[-1] for w in V)
    r = {s: (ini if which == 0 else fin)[s] / occ[s] for s in occ if occ[s] >= minuse}; b = rk[which]; S = sorted(set(r) & set(b))
    return spearmanr([r[s] for s in S], [b[s] for s in S])[0] if len(S) > 5 else float("nan")
def balance(V):
    e = enrich(set(V)); return e["balance"] if e["balance"] is not None else float("nan")
res = {"word_types": {k: len(v) for k, v in C.items()}}
full = {}
for k, V in C.items():
    full[k] = dict(final=round(float(rho(V, 1)), 3), initial=round(float(rho(V, 0)), 3), balance=round(float(balance(V)), 3),
                   final_dropped_dead_e=round(float(rho([dropfinal(w) for w in V], 1)), 3) if k in ("Greek (Marion, Kurion)", "Eteocypriot (Amathus)") else None,
                   balance_dropped_dead_e=round(float(balance([dropfinal(w) for w in V])), 3) if k in ("Greek (Marion, Kurion)", "Eteocypriot (Amathus)") else None)
res["full_corpus"] = full; print(full, flush=True)
G, E = C["Greek (Marion, Kurion)"], C["Eteocypriot (Amathus)"]
SIZES = [m for m in (25, 50, 75, 100) if m <= min(len(G), len(E))]; curve = {}
for m in SIZES:
    out = {"draws": NRES}
    for meas, fn in (("final", lambda V: rho(V, 1)), ("final_dropped_dead_e", lambda V: rho([dropfinal(w) for w in V], 1)), ("initial", lambda V: rho(V, 0))):
        g = np.array([fn(rng.sample(G, m)) for _ in range(NRES)]); e = np.array([fn(rng.sample(E, m)) for _ in range(NRES)])
        ok = ~np.isnan(g) & ~np.isnan(e)
        out[meas] = dict(greek_mean=round(float(np.nanmean(g)), 3), eteo_mean=round(float(np.nanmean(e)), 3), valid=int(ok.sum()),
                         power_greek_higher=round(float(np.mean(g[ok] > e[ok])), 3) if ok.any() else None)
    nb = max(50, NRES // 20); g = np.array([balance(rng.sample(G, m)) for _ in range(nb)]); e = np.array([balance(rng.sample(E, m)) for _ in range(nb)])
    ok = ~np.isnan(g) & ~np.isnan(e)
    out["balance"] = dict(draws=nb, greek_mean=round(float(np.nanmean(g)), 3), eteo_mean=round(float(np.nanmean(e)), 3), valid=int(ok.sum()),
                          power_greek_lower=round(float(np.mean(g[ok] < e[ok])), 3) if ok.any() else None)
    curve[str(m)] = out; print(m, out, flush=True)
res["size_curve"] = curve
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/cypriot_transfer.json", "w"), indent=1)
