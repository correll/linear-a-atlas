"""Sensitivity of the Linear A ledger to the exponent of Z332 (form 'all', not adopted): every measured clue counts t times,
clues with a fixed rate once. Runs the ledger's own code; writes only data/z332_la.json."""
import os, io, json, collections, contextlib
ROOT = os.environ["ATLAS_ROOT"]; s = open(ROOT + "/analysis/co/evidence.py").read(); s = s[:s.index("FINE = {w: x")]
for a, b in (('for k in KINDS: ll[k] += math.log2(h if k == r["kind"] else (1 - h) / K1)', 'for k in KINDS: ll[k] += (1 if r["assumed"] else TEMPER) * math.log2(h if k == r["kind"] else (1 - h) / K1)'), ("cl[c2] += math.log2(h if c2 == c else (1 - h) / 3)", 'cl[c2] += (1 if r["assumed"] else TEMPER) * math.log2(h if c2 == c else (1 - h) / 3)')):
    assert s.count(a) == 1, a; s = s.replace(a, b)
def led(t):
    g = {"__name__": "x", "TEMPER": t}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(s, "evidence", "exec"), g)
    return json.loads(json.dumps(g["led"]))
L0 = led(1); assert L0 == json.load(open(ROOT + "/data/evidence.json"))["ledger"]; a0 = {w for w, x in L0.items() if x["label_p"] >= .8}; t = json.load(open(ROOT + "/data/z332_result.json"))["exponent_on_all_key_words"]["all"]["stored rates"]; out = dict(test="Z332, Linear A sensitivity", stored=len(a0), by_exponent={})
for v in (t, .8, .85, .9):
    L = led(v); a = {w: x["label"] for w, x in L.items() if x["label_p"] >= .8}; out["by_exponent"][f"{v:.2f}"] = dict(at_80=len(a), by_label=dict(collections.Counter(a.values())), lost=sorted(a0 - set(a)), gained=sorted(set(a) - a0))
json.dump(out, open(ROOT + "/data/z332_la.json", "w"), indent=1, ensure_ascii=False); print({k: (v["at_80"], v["by_label"], len(v["gained"])) for k, v in out["by_exponent"].items()}); print(out["by_exponent"][f"{t:.2f}"]["lost"])
