"""Z217 exact optimum: unary scores from z147_model.export_map + the sacred-document coverage term. Usage: input.json cover.json output.json
cover.json: {lambda, religious: [concept indices], docs: {doc: [word indices]}, forbid_religious_on_sacred: bool}"""
import sys, json
from ortools.sat.python import cp_model
P = json.load(open(sys.argv[1])); CV = json.load(open(sys.argv[2])); S = 1000
U = P["unary"]; N = len(U); C = len(P["concepts"]); REL = set(CV["religious"])
md = cp_model.CpModel(); x = {}
forbid = set()
if CV.get("forbid_religious_on_sacred"): forbid = {i for ws in CV["docs"].values() for i in ws}
for i in range(N):
    vs = []
    for c in range(C):
        if U[i][c] is None or (i in forbid and c in REL): continue
        x[i, c] = md.NewBoolVar(""); vs.append(x[i, c])
    md.AddExactlyOne(vs)
obj = [int(round(S * U[i][c])) * v for (i, c), v in x.items()]
for i, j, k, wt in P["pairs"]: raise SystemExit("Z217 expects no pair terms")
lam = int(round(S * CV["lambda"]))
for d, ws in CV["docs"].items():
    y = md.NewBoolVar(""); rel = [x[i, c] for i in ws for c in REL if (i, c) in x]
    if rel: md.Add(sum(rel) >= 1).OnlyEnforceIf(y)
    else: md.Add(y == 0)
    obj.append(lam * y)
V = CV.get("vocab")   # amendment 1: closed concepts hold up to cap words; each extra word costs mu
if V:
    for c in range(C):
        if P["concepts"][c] in V["open"]: continue
        xs = [x[i, c] for i in range(N) if (i, c) in x]
        if len(xs) <= V["cap"]: continue
        if V["mu"] is None: md.Add(sum(xs) <= V["cap"]); continue   # Z218 amendment 1: hard cap
        e = md.NewIntVar(0, len(xs), ""); md.Add(e >= sum(xs) - V["cap"]); obj.append(-int(round(S * V["mu"])) * e)
md.Maximize(sum(obj)); sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = 120; sv.parameters.num_workers = 8
st = sv.Solve(md)
read = {P["W"][i]: P["concepts"][c] for (i, c), v in x.items() if sv.Value(v)}
cov = sum(any(P["concepts"].index(read[P["W"][i]]) in REL for i in ws) for ws in CV["docs"].values())
json.dump(dict(status=sv.StatusName(st), objective=sv.ObjectiveValue() / S, bound=sv.BestObjectiveBound() / S, readings=read,
               sacred_docs=len(CV["docs"]), sacred_docs_covered=cov), open(sys.argv[3], "w"), ensure_ascii=False)
print(sv.StatusName(st), sv.ObjectiveValue() / S, "covered", cov, "of", len(CV["docs"]))
