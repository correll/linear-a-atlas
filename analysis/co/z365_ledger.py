"""After Z365 (sensitivity run named in data/z365_key.json; the split by person share is post hoc): the Linear A ledger with the list votes for
'person' at the rates of Z365. Nothing in data/evidence.json changes. Writes data/z365_ledger.json."""
import os, sys, json, collections, io, contextlib
ROOT = os.environ["ATLAS_ROOT"]; src = open(ROOT + "/analysis/co/z365.py").read(); sys.argv = ["z365"]; g = {"__name__": "x"}
exec(compile(src[:src.index("if DRY: print({a:")], "z365", "exec"), g); K, R, cellA, rateA = (g[k] for k in ("K", "R", "cellA", "rateA")); N = sum(cellA.values())
def share(a):   # persons among the words that receive a list vote
    c = collections.Counter()
    for d in R[a].values():
        for w, v in d.items(): c[K[w]] += len(v)
    return c["person"] / sum(c.values())
def rates(a, target=None):
    """right as 'person' and right as 'person or place', per cell; with target, persons are weighted so that they make up that share of the words"""
    b = share(a); f = 1 if target is None else (target / (1 - target)) / (b / (1 - b)); out = {}
    for c in cellA:
        n = collections.Counter()
        for w, v in R[a][c + ("person",)].items(): n[K[w]] += len(v)
        t = sum(n.values()) + (f - 1) * n["person"]; out[c] = (n["person"] * f / t, (n["person"] * f + n["place"]) / t)
    return out
mean = lambda r, i: round(sum(cellA[c] * r[c][i] for c in cellA) / N, 4)
s0 = share("random mix"); V = {"as drawn": rates("Linear A's mix"), "at the person share of the random draws": rates("Linear A's mix", s0), "random draws, votes for person": rates("random mix")}
ev = open(ROOT + "/analysis/co/evidence.py").read()
A1 = '        h = min(max(h, .01), .99); used[r["kind"]].append(r["factor"])\n'; A2 = '        if w in _PCL:'; A3 = "json.dump(dict(summary=summ"
assert all(ev.count(a) == 1 for a in (A1, A2, A3))
def ledger(T, low=False):
    q = ('%sif T_ and r["factor"] == "list" and r["kind"] == "person": _t = T_["in" if w in _ULW else "out", r["value"].replace(" (second round)", "")][%d]; h = min(h, _t) if LOW_ else _t\n')
    s = ev.replace(A1, q % ("        ", 0) + A1).replace(A2, q % ("        ", 1) + A2); s = s[:s.index(A3)]
    G = {"__name__": "x", "__file__": ROOT + "/analysis/co/evidence.py", "T_": T, "LOW_": low}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(s, "evidence", "exec"), G)
    return G["led"]
at = lambda L: {w: x["label"] for w, x in L.items() if x["label_p"] >= .8}
base = at(ledger(None)); stored = at(json.load(open(ROOT + "/data/evidence.json"))["ledger"]); assert base == stored, "the patched script does not give the stored ledger"
out = dict(note="the ledger of Linear A with the list votes for 'person' at the rates of Z365; sensitivity run, the stored ledger is unchanged", person_share={a: round(share(a), 3) for a in R}, now=dict(words=len(base), labels=dict(collections.Counter(base.values()))), runs={})
for name, T in V.items():
    for low in (False, True):
        L = at(ledger(T, low)); out["runs"][name + (", lower of the two rates" if low else "")] = dict(mean_rate_person=mean(T, 0), mean_rate_name=mean(T, 1), words=len(L), labels=dict(collections.Counter(L.values())), left=len(set(base) - set(L)), joined=len(set(L) - set(base)), persons_kept=sum(L.get(w) == "person" for w, k in base.items() if k == "person"))
json.dump(out, open(ROOT + "/data/z365_ledger.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1))
