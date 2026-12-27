"""Phaistos Disc under the settings of disc_power.py (descriptive companion; the pre-registered Disc test is disc_davis49.py).
The 15 shape matches of Davis's Table 1, none given up (K = 0) or up to four (K = 4); 5,000 relabellings; the statistic
is averaged over 200 fits of the Disc and compared with single fits, and the p of a single fit is averaged as well.
Writes data/disc_power_disc.json."""
import json, os, random, subprocess, tempfile
from multiprocessing import Pool
import numpy as np, disc_davis49 as D
def one(a):
    tx, an, la, K, s, null = a; D.STEPS, D.RESTARTS = 30000, 2
    return D.stats(tx, D.fit(tx, D.relabelled(tx, an, random.Random(s)) if null else an, la[0], K, s), la)[0]
if __name__ == "__main__":
    so = tempfile.mkdtemp() + "/fit.so"; subprocess.check_call(["cc", "-O2", "-shared", "-fPIC", "-o", so, os.path.dirname(os.path.abspath(__file__)) + "/disc_davis49.c"])
    la = D.prep([w for d in D.DOCS for w in d]); tx = D.text(D.DW); ix = {s: i for i, s in enumerate(tx["signs"])}; out = {}
    an = {ix[s]: D.VI[v] for s, v in D.SHAPE15.items()}
    out["linear_a"] = dict(documents=len(D.DOCS), distinct_words_2plus=len({w for d in D.DOCS for w in d if len(w) > 1}), distinct_pairs=int(la[0].sum()), values=D.NV)
    with Pool(8, D.init, (so,)) as p:
        for K in (0, 4):
            real = p.map(one, [(tx, an, la, K, 10**6 + r, False) for r in range(200)], 10); null = np.array(p.map(one, [(tx, an, la, K, r + 1, True) for r in range(5000)], 50))
            out[f"K{K}"] = dict(real_mean=float(np.mean(real)), real_range=[min(real), max(real)], null_2p5_50_97p5=[float(x) for x in np.percentile(null, [2.5, 50, 97.5])], null_mean=round(float(null.mean()), 2), null_max=int(null.max()),
                p_of_mean=D.pval(np.mean(real), list(null)), mean_p_single_fit=round(float(np.mean([D.pval(x, list(null)) for x in real])), 4), share_single_fits_below_05=float(np.mean([D.pval(x, list(null)) < .05 for x in real])))
    json.dump(out, open(os.environ.get("OUT", D.ROOT + "/data/disc_power_disc.json"), "w"), indent=1); print(json.dumps(out, indent=1))
