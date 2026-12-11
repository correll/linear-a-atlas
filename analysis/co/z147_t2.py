"""Z147 T2 (pre-registered in CLAUDE.md, estimator fixed before running): scenario evidence for the contested switches.
Normalised lore prior per word (softmax of log prior + lore terms under the switch state); emissions refit by EM under each
state; log marginal likelihood = sum_w logsumexp_c [log prior_w(c) + E_w(kind(c))]; pair terms left out.
Writes data/z147_t2.json."""
import os, sys, json
import numpy as np
from scipy.special import logsumexp
sys.path.insert(0, os.path.dirname(__file__)); import z147_model as M
BASE = {"human_sacrifice": "off", "lb": "off"}
def lml(state):
    r = M.fit(state=state, gibbs=False); th = r["theta"]
    E = np.zeros((M.N, len(M.KINDS)))
    for f in range(len(M.FEATS)): np.add.at(E, M.OW, np.log(th[f][:, M.OV[f]]).T)
    U, _ = M.lore(state); L = np.where(M.DOM, M.log_prior() + U, -np.inf)
    L = L - logsumexp(L, axis=1, keepdims=True)
    return float(logsumexp(L + E[:, M.KOF], axis=1).sum())
CMP = [("human_sacrifice", {"human_sacrifice": "on"}, {"human_sacrifice": "off"}),
       ("dominant_goddess", {"dominant_goddess": "on"}, {}),
       ("palace_central", {"palace_central": "on"}, {"palace_central": "off"}),
       ("palace_purpose", {"palace_purpose": "redistribution"}, {"palace_purpose": "mobilisation"}),
       ("quantity_direction", {"quantity_direction": "on"}, {})]
out = []
for name, a, b in CMP:
    la, lb = lml({**BASE, **a}), lml({**BASE, **b})
    out.append(dict(switch=name, state_a=a, state_b=b, lml_a=round(la, 3), lml_b=round(lb, 3), log_bf_a_vs_b=round(la - lb, 3),
                    speaks=abs(la - lb) > 2))
    print(name, a, b, round(la, 2), round(lb, 2), "logBF", round(la - lb, 2))
json.dump(dict(estimator="normalised lore prior, plug-in EM emissions, per-word mixture likelihood; pairs omitted", results=out),
          open(M.ROOT + "/data/z147_t2.json", "w"), indent=1)
