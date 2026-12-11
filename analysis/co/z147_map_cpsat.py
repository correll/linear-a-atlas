"""Z147: exact MAP of the lore-prior corpus model by CP-SAT (OR-Tools; runs in the cloud, the Mac has none).
Input: data/_scratch/z147_map_input_*.json written by z147_model.export_map (unary scores per word x concept, None = outside
the domain; pair terms 'same_goods' / 'same_reading' with weights). Scores scaled by 1000 to integers.
Usage: python z147_map_cpsat.py input.json output.json"""
import sys, json
from ortools.sat.python import cp_model
d = json.load(open(sys.argv[1])); W, C = d["W"], d["concepts"]; G = set(d["goods"]); SC = 1000
m = cp_model.CpModel(); x = {}; obj = []
for i, row in enumerate(d["unary"]):
    vs = []
    for c, v in enumerate(row):
        if v is None: continue
        x[i, c] = m.NewBoolVar(f"x{i}_{c}"); vs.append(x[i, c]); obj.append(int(round(v * SC)) * x[i, c])
    m.AddExactlyOne(vs)
for i, j, k, wt in d["pairs"]:
    for c in range(len(C)):
        if (i, c) in x and (j, c) in x and (k != "same_goods" or c in G):
            y = m.NewBoolVar(""); m.AddImplication(y, x[i, c]); m.AddImplication(y, x[j, c]); obj.append(int(round(wt * SC)) * y)
m.Maximize(sum(obj)); s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = 120; s.parameters.num_workers = 8
st = s.Solve(m)
read = {W[i]: C[c] for (i, c), v in x.items() if s.Value(v)}
json.dump(dict(status=s.StatusName(st), objective=s.ObjectiveValue() / SC, bound=s.BestObjectiveBound() / SC, readings=read),
          open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
print(s.StatusName(st), s.ObjectiveValue() / SC, s.BestObjectiveBound() / SC)
