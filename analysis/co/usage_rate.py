"""The rate of the usage clue as a smooth function of the share of votes (Z353): logit(rate) = a + b * share, fitted on Linear B with
known words as uncertain as Linear A's. `rate(share)` is what the ledger uses. `Rates` is a table of rates in which the usage clue is
looked up by its share; `fitted` and `ranges` serve the checks that measure the rates on other words. USAGETABLE=1 (checks only,
never in the pipeline) keeps the former table of four ranges."""
import os, json, math
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TABLE = bool(os.environ.get("USAGETABLE") or os.environ.get("CLEANKNOWN"))
_z = json.load(open(ROOT + "/data/z353_result.json")); AB = (_z["a"], _z["b"])
def rate(share, ab=AB): return 1 / (1 + math.exp(-(ab[0] + ab[1] * share)))
EDGES = (.5, .7, .9)
def range_of(share): return sum(share >= e for e in EDGES)
class Rates(dict):
    """f: share -> rate for keys ("usage", share); every other key as in a plain dict"""
    def __init__(self, d=(), f=rate): super().__init__(d); self.f = f
    def __contains__(self, k): return (k[0] == "usage" and self.f is not None) or super().__contains__(k)
    def __getitem__(self, k): return self.f(k[1]) if k[0] == "usage" and self.f is not None else super().__getitem__(k)
def fitted(V):
    """V: word -> [(share, right)]. Maximum likelihood with two pseudo-words at the mean share, one right and one wrong (as the
    other rates are measured in Z331). Returns the function share -> rate"""
    x = np.array([s for v in V.values() for s, _o in v], float); y = np.array([o for v in V.values() for _s, o in v], float); m = len(x) / len(V)
    X = np.append(x, [x.mean()] * 2); Y = np.append(y, [1, 0]); W = np.append(np.ones(len(x)), [m, m]); D = np.stack([np.ones_like(X), X], 1); t = np.zeros(2)
    for _ in range(60):
        p = 1 / (1 + np.exp(-D @ t)); d = np.linalg.solve((D * (W * p * (1 - p))[:, None]).T @ D + 1e-9 * np.eye(2), D.T @ (W * (Y - p))); t += d
        if abs(d).max() < 1e-9: break
    t = (float(t[0]), float(t[1])); return lambda s: rate(s, t)
