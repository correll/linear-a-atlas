"""Sensitivity of the Linear A ledger to the block of Z336 (it stays in the ledger): the ledger rebuilt without unit list, entry
slot and people count in a scratch copy (argument: an empty folder). Writes only data/z336_la.json."""
import os, sys, json, collections
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); import add_artifact as AA
os.environ["DROPFACTORS"] = "unit list,entry slot,people count"; w = sys.argv[1]; AA.make_work(w); AA.replay(w); B = json.load(open(w + "/data/evidence.json")); A = json.load(open(ROOT + "/data/evidence.json"))
at = lambda E: {k: v["label"] for k, v in E["ledger"].items() if v["label_p"] >= .8}; a, b = at(A), at(B); F = collections.defaultdict(list); [F[r["word"]].append(r["assumed"]) for r in B["rows"] if r["hit_rate"] is not None]
assert not {"unit list", "entry slot", "people count"} & {r["factor"] for r in B["rows"]}
out = dict(test="Z336, Linear A sensitivity", stored=len(a), without_the_block=len(b), by_label=dict(collections.Counter(b.values())), on_measured_clues_alone=sorted(k for k in b if not any(F[k])), gained=sorted(set(b) - set(a)), lost=sorted(set(a) - set(b)))
json.dump(out, open(ROOT + "/data/z336_la.json", "w"), indent=1, ensure_ascii=False); print(out["without_the_block"], out["by_label"], len(out["on_measured_clues_alone"]), out["gained"], len(out["lost"]))
