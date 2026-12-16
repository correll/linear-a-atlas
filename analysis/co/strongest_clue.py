"""The Linear A ledger with only the strongest clue of each word (highest rate, as in Z331), and how many key words of Linear B could
decide whether all clues together do better. No test: a description of the ledger and a count. Writes data/strongest_clue.json."""
import os, sys, json, math, io, contextlib, collections
ROOT = os.environ["ATLAS_ROOT"]; sys.path[:0] = [ROOT + "/analysis", ROOT + "/analysis/co"]; J = lambda n: json.load(open(f"{ROOT}/data/{n}.json"))
src = open(ROOT + "/analysis/co/evidence.py").read(); EV = {"__name__": "x"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src[:src.index("led = {}\n")], "evidence", "exec"), EV)
blk = compile(src[src.index("_ULW = {"):src.index("FINE = {w: x")], "ledger", "exec")
def ledger(rows): G = dict(EV); G["rows"] = rows; exec(blk, G); return G["led"]
rows = EV["rows"]; full = ledger([dict(r) for r in rows]); old = J("evidence")["ledger"]; at = lambda L: {w: x["label"] for w, x in L.items() if x["label_p"] >= .8}
assert at(full) == at(old), "the combining block does not give back the stored ledger"
by = collections.defaultdict(list)
for r in rows:
    if r["factor"] != "bench" and r.get("hit_rate"): by[r["word"]].append(r)
one = at(ledger([dict(max(R, key=lambda r: r["hit_rate"])) for R in by.values()])); A = at(full)
# the sites whose tablets no test of the ledger has used
s = open(ROOT + "/analysis/co/z331.py").read(); a = 'if d.id[:2] in ("KN", "PY")}; clean'; assert s.count(a) == 1; s = s.replace(a, 'if d.id[:2] in ("TH", "MY", "TI")}; clean'); sys.argv = ["z331", "count"]; G = {"__name__": "x"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(s[:s.index("if COUNT: sys.exit()")], "z331", "exec"), G)
z = J("z331_result")["arms"]; d = {k: z[k]["log loss, pooled classes, words with two or more clues"] for k in z}; q = d["stored"]; half = (q["ci95"][1] - q["ci95"][0]) / 2
out = dict(linear_a=dict(at_80_all_clues=len(A), at_80_strongest=len(one), same_word_and_class=sum(one.get(w) == k for w, k in A.items()), lost=len([w for w in A if w not in one]), lost_by_label=dict(collections.Counter(k for w, k in A.items() if w not in one)), gained=sorted(w for w in one if w not in A), class_changed=sorted(w for w in A if w in one and one[w] != A[w]), by_label=dict(collections.Counter(one.values()))),
    pooled=dict(no_clue=round(math.log(4), 4), strongest=q["strongest_clue"], largest_gain_not_excluded=round(-min(v["ci95"][0] for v in d.values()), 3), words=q["words"], words_needed_for_the_observed_gain=int(math.ceil(q["words"] * (half / abs(q["difference"])) ** 2 / 10) * 10)),
    other_sites=dict(sites=["Thebes", "Mycenae", "Tiryns"], documents=len(G["IDS"]), key_words_with_two_or_more_clues=len({c[1] for c in G["cases"] if len(c[3]) > 1})))
json.dump(out, open(ROOT + "/data/strongest_clue.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
