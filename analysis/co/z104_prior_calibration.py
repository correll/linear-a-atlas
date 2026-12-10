"""Z104 (pre-registered 19:4xZ): do the soft priors (LORE, ENDP) change the 14 knowns' unary best roles, and do the
lost leave-one-out recoveries sit on those knowns? Writes data/z104_prior_calibration.json."""
import os as _os, json, subprocess, sys
ROOT = _os.environ.get("ATLAS_ROOT")
def unary_best(flag):
    env = dict(_os.environ); env.pop("LORE", None); env.pop("ENDP", None)
    if flag: env[flag] = "1"
    code = ("import os,sys;src=open(os.environ['ATLAS_ROOT']+'/analysis/co/z27_joint.py').read().split('rng = random.Random')[0];"
            "g={'__name__':'z104','_os':os};exec(compile(src,'z27','exec'),g);U=g['uses_of'](g['D']);S=g['unary'](U);"
            "import json;print(json.dumps({w:max(S[w],key=S[w].get) for w in g['TRUTH'] if w in S}))")
    return json.loads(subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True).stdout.strip().splitlines()[-1])
base = unary_best(None); out = {"base": base}
for f in ("LORE", "ENDP"):
    b = unary_best(f); out[f] = dict(best=b, changed={w: (base[w], b[w]) for w in base if b.get(w) != base[w]})
truth = None
json.dump(out, open(ROOT + "/data/z104_prior_calibration.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: (v if k == "base" else v["changed"]) for k, v in out.items()}, ensure_ascii=False, indent=1))
