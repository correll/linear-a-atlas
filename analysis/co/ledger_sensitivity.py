"""Sensitivity of the stored ledger, all runs in one go: one pass of co/evidence.py (a) without clue types (DROPFACTORS),
(b) with each site's unit-list rate (ULRATE, ULCOARSE), (c) with the hand and findspot votes entered (CTXVOTE). Run it in a
scratch copy after every change of the ledger and copy the three files it writes (data/layout_clue_sensitivity.json,
data/unit_rate_sensitivity.json, and ledger_effect_z323_rates in data/z314_result.json). The scratch ledger is restored."""
import os, sys, json, subprocess, collections
ROOT = os.environ["ATLAS_ROOT"]; assert not os.path.exists(ROOT + "/.git"), "scratch copy only"
EV = ROOT + "/data/evidence.json"; raw = open(EV).read()
def one(**env):
    subprocess.run([sys.executable, *([] if os.environ.get("ATLAS_ADD") or os.environ.get("ATLAS_DROP") else ["-I"]), ROOT + "/analysis/co/evidence.py"], env=dict(os.environ, **env), check=True, capture_output=True); return json.load(open(EV))
base = one(); assert open(EV).read() == raw, "the plain pass must reproduce the stored ledger"
at = lambda e: {w: x["label"] for w, x in e["ledger"].items() if x["label_p"] >= .8}; A = at(base); cnt = lambda p: {f"{a} -> {b}": n for (a, b), n in collections.Counter(p).items()}
def drop(x):
    e = one(DROPFACTORS=x) if x else base; a = at(e); ch = cnt((A[w], a[w]) for w in A if w in a and A[w] != a[w])
    o = dict(rows=e["summary"]["rows"], by_factor=e["summary"]["by_factor"], at_80=len(a))
    if x: o.update(lost=len(set(A) - set(a)), gained=len(set(a) - set(A)), label_changed=sum(ch.values()), changes=ch)
    o["labels_at_80"] = dict(collections.Counter(a.values())); return o
NOTE = "Written by analysis/co/ledger_sensitivity.py in a scratch copy; the plain pass reproduces data/evidence.json exactly."
L = dict(note="analysis/co/evidence.py with DROPFACTORS. " + NOTE, runs={"without unit list, entry slot and usage": drop("unit list,entry slot,usage"), "without unit list and entry slot": drop("unit list,entry slot"), "stored": drop("")})
def rate(site, fine, coarse=None):
    e = one(ULRATE=str(fine), **({"ULCOARSE": str(coarse)} if coarse else {})); a = at(e); P, Q = base["ledger"], e["ledger"]; ch = cnt((P[w]["label"], Q[w]["label"]) for w in P if P[w]["label"] != Q[w]["label"])
    o = dict(site=site, something_at_80=len(a), largest_shift=round(max(abs(P[w]["label_p"] - Q[w]["label_p"]) for w in P), 3))
    if coarse: return dict(site=site, fine=fine, coarse=coarse, something_at_80=len(a), labels_changed=ch, rise_to_80=sorted(set(a) - set(A)), fall_below_80=sorted(set(A) - set(a)), largest_shift=o["largest_shift"], labels_changed_at_80=cnt((A[w], a[w]) for w in A if w in a and A[w] != a[w]))
    return dict(o, fine_at_80=e["summary"]["posterior_80"], labels_changed=sum(ch.values()), cross_80=sorted(set(a) ^ set(A)), changes=ch)
U = dict(what="Ledger with the unit-list rate set to each site's value from Z316 instead of the pooled 0.634. " + NOTE, runs={"0.565": rate("Knossos", .565), "0.789": rate("Pylos", .789)}, baseline=dict(rate=.634, something_at_80=len(A)),
         both_rates=dict(what="fine rate (person or title) and class-level rate (person, title or place) both set to one site's values; pooled values 0.634 and 0.854", runs=dict(kn=rate("Knossos", .565, .826), py=rate("Pylos", .789, .947))))
c = one(CTXVOTE="1")["summary"]; z = json.load(open(ROOT + "/data/z314_result.json")); z["ledger_effect_z323_rates"].update(rows=[base["summary"]["rows"], c["rows"]], something_at_80=[len(A), c["something_at_80"]])
open(EV, "w").write(raw)
for f, d in (("layout_clue_sensitivity", L), ("unit_rate_sensitivity", U), ("z314_result", z)): json.dump(d, open(f"{ROOT}/data/{f}.json", "w"), indent=1, ensure_ascii=False)
print({k: (v["at_80"], v.get("lost"), v.get("gained"), v["labels_at_80"].get("person"), v.get("changes")) for k, v in L["runs"].items()}); print({k: {a: b for a, b in v.items()} for k, v in {**U["runs"], **U["both_rates"]["runs"]}.items()}); print(z["ledger_effect_z323_rates"])
