"""Sensitivity of the ledger to the name matches that no rule gives. Of the words entered as persons because their spelling is close to a
word at Knossos, some fit none of the rules whose matches were counted against made-up words (co/z351.py); a published lexicon pairs them.
They take the rate of the looser rules, which was not measured on them. Here they get other rates: the share of persons in the key (every
such match by chance), the lower end of the interval of the looser rules, and steps of 0.01 for the lowest rate that keeps every label.
The votes these words give as known persons are not changed. No key: a sensitivity run, its outcome follows from the rates of each word.
Scratch copy only; writes data/lexicon_matches.json."""
import os, sys, json, subprocess
ROOT = os.environ["ATLAS_ROOT"]; assert not os.path.exists(ROOT + "/.git"), "scratch copy only"; sys.path.insert(0, ROOT + "/analysis/co")
J = lambda n: json.load(open(f"{ROOT}/data/{n}.json")); EV, ZF = ROOT + "/data/evidence.json", ROOT + "/data/z351_result.json"; raw, zraw = open(EV).read(), open(ZF).read()
from name_match import matches
Z = json.loads(zraw); rows = [r for r in json.loads(raw)["rows"] if r["factor"] == "name match"]; M = matches(sorted(r["word"] for r in rows))
LEX = sorted(r["word"] for r in rows if r["word"] not in M); assert set(LEX) <= set(Z["anchors"]["looser"])
def one(rate=None):
    z = json.loads(zraw)
    if rate is not None: z["anchors"]["looser"] = [w for w in z["anchors"]["looser"] if w not in LEX]; z["anchors"]["lexicon"] = LEX; z["groups"]["lexicon"] = dict(rate=rate)
    json.dump(z, open(ZF, "w"), ensure_ascii=False); subprocess.run([sys.executable, *([] if os.environ.get("ATLAS_ADD") or os.environ.get("ATLAS_DROP") else ["-I"]), ROOT + "/analysis/co/evidence.py"], env=os.environ, check=True, capture_output=True); return json.load(open(EV))
at = lambda e: {w: x["label"] for w, x in e["ledger"].items() if x["label_p"] >= .8}
try:
    base = one(); assert open(EV).read() == raw, "the plain pass must reproduce the stored ledger"; A = at(base); r0 = Z["groups"]["looser"]["rate"]
    assert at(one(r0)) == A
    def run(rate):
        e = one(rate); a = at(e); return dict(rate=rate, at_80=len(a), lost=sorted(set(A) - set(a)), gained=sorted(set(a) - set(A)), other_class=sorted(w for w in a if w in A and a[w] != A[w]), now={w: [e["ledger"][w]["label"], e["ledger"][w]["label_p"]] for w in sorted(set(A) - set(a))})
    R = dict(chance=run(Z["person_share_of_hand_key"]), lower_end=run(Z["groups"]["looser"]["rate_95"][0])); k = round(r0, 2)
    while k > .2:
        x = run(round(k - .01, 2))
        if x["lost"] or x["other_class"]: break
        k = round(k - .01, 2)
finally: open(EV, "w").write(raw); open(ZF, "w").write(zraw)
out = dict(what="Ledger with the name matches that only a published lexicon gives at other rates. Written by analysis/co/lexicon_matches.py in a scratch copy; the plain pass reproduces data/evidence.json exactly.", words=LEX, name_matches=len(rows), rate_used=r0, at_80=len(A), words_at_80={w: A[w] for w in LEX if w in A}, runs=R, lowest_rate_that_keeps_every_label=k)
json.dump(out, open(ROOT + "/data/lexicon_matches.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, ensure_ascii=False, indent=1))
