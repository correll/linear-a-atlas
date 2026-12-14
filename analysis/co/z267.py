"""Z267 (data/z267_key.json): Z266 at Pylos."""
import os, json, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z266.py").read(); src = src[:src.index("R, O, hits = stat(LA)")]
g = {"__name__": "z266part"}; exec(compile(src, "z266_part", "exec"), g)
g["voc"]["KN"] = g["voc"]["PY"]   # stat() reads the Knossos slot; point it at Pylos
R, O, hits = g["stat"](g["LA"]); rng = random.Random(267); S = [g["stat"](g["synth"](rng))[:2] for _ in range(200)]
res = dict(PY_RE_RU=R, PY_other=O, matches=hits, synth_RE_RU_mean=round(float(np.mean([r for r, _ in S])), 2), synth_other_mean=round(float(np.mean([o for _, o in S])), 2),
           p_RE_RU=round((1 + sum(r >= R for r, _ in S)) / 201, 4), p_other=round((1 + sum(o >= O for _, o in S)) / 201, 4))
res["P1"] = dict(holds=res["p_RE_RU"] > 0.05)
res["reading"] = (f"P1 {'holds' if res['P1']['holds'] else 'fails'}: at Pylos {R} Linear A words ending -RE/-RU have an -o form ({res['synth_RE_RU_mean']} expected, p {res['p_RE_RU']}); other endings {O} ({res['synth_other_mean']}). "
                  + ("The -RE/-RU -> -ro adaptation is Knossian, as Minoan names should be." if res["P1"]["holds"] else "Pylos shows it too, so it may be a Linear B spelling habit for any -r- name, not Minoan names at Knossos."))
json.dump(res, open(ROOT + "/data/z267_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
