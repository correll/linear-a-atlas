"""Z144, descriptive step (pre-registered in CLAUDE.md): the corpus MAP reading of every Linear A word at the learned
parameters, all labels clamped, solved exactly by CP-SAT. Objective: sum of unary log-scores of the chosen kinds plus
beta x pair count for every list-mate pair that shares a kind. Scores are scaled by 1000 and rounded for the integer solver.
usage: python3 z144_map_cpsat.py <map input json> <out json>"""
import json, sys
import numpy as np
from ortools.sat.python import cp_model
inp, outp = sys.argv[1], sys.argv[2]
D = json.load(open(inp)); K = D["kinds"]; U = np.array(D["unary"]); N = len(D["types"]); beta = D["beta"]
clamp = {int(k): v for k, v in D["clamp"].items()}
m = cp_model.CpModel()
x = [[m.NewBoolVar(f"x{i}_{k}") for k in range(len(K))] for i in range(N)]
for i in range(N):
    m.AddExactlyOne(x[i])
    if i in clamp: m.Add(x[i][clamp[i]] == 1)
terms = []
for i in range(N):
    for k in range(len(K)): terms.append(int(round(1000 * U[i, k])) * x[i][k])
for a, b, c in D["pairs"]:
    for k in range(len(K)):
        y = m.NewBoolVar(f"y{a}_{b}_{k}"); m.AddImplication(y, x[a][k]); m.AddImplication(y, x[b][k])
        terms.append(int(round(1000 * beta * c)) * y)
m.Maximize(sum(terms))
s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = 120; s.parameters.num_workers = 8
st = s.Solve(m)
mapk = [K[[k for k in range(len(K)) if s.Value(x[i][k])][0]] for i in range(N)]
q = np.array(D["q"]); qk = [K[int(r.argmax())] for r in q]
free = [i for i in range(N) if i not in clamp]
agree = float(np.mean([mapk[i] == qk[i] for i in free]))
from collections import Counter
out = dict(status=s.StatusName(st), objective=s.ObjectiveValue() / 1000, bound=s.BestObjectiveBound() / 1000, types=N, free_types=len(free),
           map_vs_marginal_argmax_agreement=agree, map_kind_counts=dict(Counter(mapk[i] for i in free)),
           marginal_kind_counts=dict(Counter(qk[i] for i in free)), map=dict(zip(D["types"], mapk)))
json.dump(out, open(outp, "w"), indent=1)
print({k: v for k, v in out.items() if k != "map"})
