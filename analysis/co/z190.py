"""Z190: sensitivity of the Linear A results Z164, Z165, Z168, Z179 to the CAPm parsing gap. The only sex-marked form
z164.build misses is CAPm (2 uses; '*21F'-type forms are read; AROM is not a sex mark). Here CAPm is read as CAP with a
sex mark; everything else unchanged. Original result files are not touched."""
import os, sys, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z164 as A, z165 as K, z166 as L, z168 as R
def fixed_build():
    occ = A.build()   # CAPm stays a separate sign there with sexed False; z164 drops signs with < 2 uses
    return [dict(o, s="CAP", sexed=True) if o["s"] == "CAPm" else o for o in occ]
def summary(la):
    s, n, Sm = A.unary(la, A.LORE, False); z164 = A.scores(s, n, Sm); z165 = A.scores(s, n, K.shrink(s, Sm, la, 20))
    lk = R.lore_kinds(la, L.specs(3)); rk = R.rule_kinds(la); signs = {o["s"] for o in la}
    known = {x: R.KIND[A.LORE[g]["family"]] for x, g in A.GOLD.items() if x in signs}
    cap = [o for o in la if o["s"] == "CAP"]
    return dict(z164_primary={k: z164[k] for k in ("exact", "greedy", "m1")}, z165={k: z165[k] for k in ("exact", "greedy", "m1")},
                z168=dict(lore=round(float(np.mean([lk[x] == k for x, k in known.items()])), 3), rule=round(float(np.mean([rk[x] == k for x, k in known.items()])), 3), n_known=len(known)),
                cap=dict(uses=len(cap), sex_share=round(float(np.mean([o["sexed"] for o in cap])), 2) if cap else None, rule_kind=rk.get("CAP"), lore_kind=lk.get("CAP")),
                z179_unknown_counts=dict(collections.Counter(rk[x] for x in signs if x not in A.GOLD and not x.isalpha() or x in ("HIDE",))))
if __name__ == "__main__":
    out = dict(original=summary(A.build()), capm_fixed=summary(fixed_build()))
    print(json.dumps(out, indent=1)); json.dump(out, open(B.ROOT + "/data/z190_capm_sensitivity.json", "w"), indent=1)
