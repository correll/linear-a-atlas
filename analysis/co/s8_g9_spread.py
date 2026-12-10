"""Plan S8 (pre-registered 11:24Z; G9 on the cleaned lexicon): in data/factors_handkey_nooffer.json (hand key, offering
objects excluded), share of words at class probability >= 0.8 by the lexicon's own 'spread' feature (documents per word).
Prediction: rising with spread; words on one document mostly below 0.8. Also the same for the wide-key full lexicon, for
comparison. Writes data/s8_g9_spread.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections
out = {}
for f in ("factors_handkey_nooffer", "factors"):
    L = json.load(open(ROOT + f"/data/{f}.json"))["lexicon"]; c = collections.defaultdict(lambda: [0, 0])
    for w, e in L.items():
        if e.get("anchor"): continue
        c[e["features"]["spread"]][0 if e["p"] >= 0.8 else 1] += 1
    out[f] = {k: dict(at_80=v[0], below=v[1], share=round(v[0] / (v[0] + v[1]), 3)) for k, v in sorted(c.items())}
    print(f, out[f])
json.dump(out, open(ROOT + "/data/s8_g9_spread.json", "w"), indent=1)
