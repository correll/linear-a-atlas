"""Plan P13 T5: participants get equal shares, workers amounts scaled to role. Per document with 3+ entries (word
followed by a number, with at most two logograms/measure signs between): the share of entries carrying the document's
commonest amount ('equal-share index'). Linear B gate: festival-ration lists PY Fn and offering lists PY Fr / Tn vs
women's rations PY Ab and all other personnel/ration series; Linear A: signature people lists and ration/commodity
documents. Mann-Whitney style comparison with 10,000 label shuffles. Writes data/equal_shares.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
import aegean
rng = random.Random(29); N = 10000
def amounts(toks):
    T = [t for t in toks if t.kind.value != "separator"]; A = []
    for i, t in enumerate(T):
        if t.kind.value != "word": continue
        for u in T[i + 1:i + 4]:
            if u.kind.value == "numeral" and u.text.isdigit(): A.append(int(u.text)); break
            if u.kind.value != "logogram": break
    return A
def eq(A): return collections.Counter(A).most_common(1)[0][1] / len(A)
def compare(a, b):
    obs = sum(a) / len(a) - sum(b) / len(b); pool = a + b; ge = 0
    for _ in range(N):
        rng.shuffle(pool); x, y = pool[:len(a)], pool[len(a):]; ge += (sum(x) / len(x) - sum(y) / len(y)) >= obs
    return dict(n=[len(a), len(b)], mean=[round(sum(a) / len(a), 3), round(sum(b) / len(b), 3)], p_first_higher=round((ge + 1) / (N + 1), 4))
grp = collections.defaultdict(list)
for d in aegean.load("damos"):
    m = re.match(r"PY (Fn|Fr|Tn|Ab|Aa|An|Ad)", d.id)
    if not m: continue
    A = amounts(d.tokens)
    if len(A) >= 3: grp[m.group(1)].append(eq(A))
fest = grp["Fn"] + grp["Fr"] + grp["Tn"]; work = grp["Ab"] + grp["Aa"] + grp["An"] + grp["Ad"]
out = dict(linear_b=dict(by_series={k: dict(n=len(v), mean_equal_share=round(sum(v) / len(v), 3)) for k, v in grp.items() if v},
                         festival_vs_personnel=compare(fest, work) if fest and work else None))
G = json.load(open(ROOT + "/data/story_genres_la.json"))["by_document"]; la = collections.defaultdict(list)
for d in load_lineara():
    if d.id not in G: continue
    A = amounts(d.tokens)
    if len(A) >= 3: la[G[d.id]["guessed"]].append(eq(A))
out["linear_a"] = dict(by_genre={k: dict(n=len(v), mean_equal_share=round(sum(v) / len(v), 3)) for k, v in la.items() if v},
                       people_vs_rest=compare(la["people"], [x for k, v in la.items() if k != "people" for x in v]) if la["people"] else None)
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/equal_shares.json", "w"), indent=1)
