"""Z208: Z207's lore arm with rule accuracies from the test archive itself, leave-one-out (ceiling). Key: data/z208_key.json."""
import os, sys, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z207 as Z
if __name__ == "__main__":
    out = {}
    for a in ("KN", "PY"):
        test = Z.words_in(a); F = {w: Z.fired(w, O) for w, O in test.items()}; S = {}
        for w in test:
            LF = Z.lf_tables({x: O for x, O in test.items() if x != w}, Z.GK); S[w] = Z.eta(len(F[w])) * sum((LF[r] for r in F[w]), np.zeros(Z.K))
        out[a] = dict(loo=Z.score(S, list(test)), fired_on=sum(1 for w in test if F[w]),
                      rule_kinds={r: dict(collections.Counter(Z.GK[w] for w in test if r in F[w])) for r in Z.RULES})
        print(a, out[a], flush=True)
    out["verdict"] = "CARRY" if all(out[a]["loo"][0] >= 0.35 for a in ("KN", "PY")) else "FAILS"; print(out["verdict"])
    json.dump(out, open(Z.ROOT + "/data/z208_rules_ceiling.json", "w"), indent=1)
