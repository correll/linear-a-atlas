"""Z98 (pre-registered 19:2xZ): do lore entries (lists v1 + v2, fixed before today's layout tests) agree with the
leading layout pairs of Z97 beyond chance? A pair (sign, family) 'agrees' if some lore entry has a stem + 1 partner in
the family (any member word) and lists that sign among its la_signs. Leading pairs: document-level p < 0.05 plus
CYP-KU-PA. Null: the same number of pairs drawn at random from Z97's table (10,000). Writes data/z98_lore_layout.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random
L = {e["id"]: e for e in json.load(open(ROOT + "/data/lore_fabric.json"))["entries"] if e.get("list") in ("v1", "v2")}
P = json.load(open(ROOT + "/data/z74_lore_prefix_v1_v2.json"))["Z74"]["partners"]
T = json.load(open(ROOT + "/data/z96_word_before_sign_doclevel.json"))["top"]
def agree(r):
    words = set(r["words"]) | {r["family"]}
    return [i for i, ws in P.items() if set(ws) & words and r["sign"] in L[i]["la_signs"]]
lead = [r for r in T if r["p"] < 0.05] + [r for r in T if r["sign"] == "CYP" and r["family"] == "KU-PA"]
obs = sum(bool(agree(r)) for r in lead); rng = random.Random(98)
null = [sum(bool(agree(r)) for r in rng.sample(T, len(lead))) for _ in range(10000)]
p = (1 + sum(x >= obs for x in null)) / 10001
out = dict(lead=[(r["sign"], r["family"], agree(r)) for r in lead], table_pairs=len(T), agree=obs, null_mean=sum(null) / len(null),
           any_agree_in_table=[(r["sign"], r["family"], agree(r)) for r in T if agree(r)], p=round(p, 4))
json.dump(out, open(ROOT + "/data/z98_lore_layout.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, ensure_ascii=False, indent=1))
