"""Z89 (pre-registered 18:5xZ): Semitic (Akkadian reflexes of Proto-Semitic roots) against Anatolian, head to head.
Both lexica subsampled to the same number of entries (100 subsamples). Per target with 2+ consonants: survivors(Akk) -
survivors(Anat). Statistic: mean over targets, averaged over subsamples. Null: the same with targets' signs shuffled
(1,000 shuffles, each against a fresh subsample pair). Two-sided p. Writes data/z89_rival.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import random, json, collections
_os.environ["MINLEN"] = "2"; _os.environ["LEXS"] = ""
src = open(ROOT + "/analysis/co/z43_dictionary.py").read().split("rng = random.Random(43); out =")[0]
g = {"__name__": "z89", "_os": _os}; exec(compile(src, "z43", "exec"), g)
IDX, survivors, TG, sk_la = g["IDX"], g["survivors"], g["TG"], g["sk_la"]
if _os.environ.get("BOARD"):   # Z90: only the 58 targets with uses on 2+ tablets (Z58)
    _B = set(json.load(open(ROOT + "/data/z63_board_fill.json"))["board"]); TG = [w for w in TG if w in _B]
A, B = "br_Akkadian", "anatolian"
flat = {L: [(k, e) for k, v in IDX[L].items() for e in v] for L in (A, B)}
n = min(len(flat[A]), len(flat[B])); rng = random.Random(89)
def sub(L):
    d = collections.defaultdict(list)
    for k, e in rng.sample(flat[L], n): d[k].append(e)
    return d
def surv(w, sk, idx, L):
    keep = IDX[L]; IDX[L] = idx
    try: return len(survivors(w, sk, L)) if sk and len(sk) >= 2 else None
    finally: IDX[L] = keep
def diff(skel_of, ia, ib):
    v = [(surv(w, skel_of(w), ia, A), surv(w, skel_of(w), ib, B)) for w in TG]
    v = [a - b for a, b in v if a is not None]
    return sum(v) / len(v)
real = sum(diff(sk_la, sub(A), sub(B)) for _ in range(100)) / 100
null = []
for _ in range(int(_os.environ.get("NNULL", 1000))):
    shf = {w: sk_la("-".join(rng.sample(w.split("-"), len(w.split("-"))))) for w in TG}
    null.append(diff(lambda w: shf[w], sub(A), sub(B)))
mu = sum(null) / len(null)
p = (1 + sum(abs(x - mu) >= abs(real - mu) for x in null)) / (1 + len(null))
out = dict(targets=len(TG), entries_each=n, entries=dict(A=len(flat[A]), B=len(flat[B])), real_mean_diff=round(real, 3), null_mean=round(mu, 3),
           null_p2_5=round(sorted(null)[int(.025 * len(null))], 3), null_p97_5=round(sorted(null)[int(.975 * len(null))], 3), p_two_sided=round(p, 4))
json.dump(out, open(ROOT + "/data/z89_rival" + ("_board" if _os.environ.get("BOARD") else "") + ".json", "w"), indent=1); print(out)
