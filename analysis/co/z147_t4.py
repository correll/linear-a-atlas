"""Z147 T4 (pre-registered, descriptive): update demonstration. Remove each of the 20 most connected documents, refit,
export the MAP problem; CP-SAT and the comparison run in the cloud (z147_t4_score.py)."""
import os, sys, json, collections
sys.path.insert(0, os.path.dirname(__file__)); import z147_model as M
cnt = collections.Counter(o["doc"] for o in M.D["occ"]); top = [d for d, _ in cnt.most_common(20)]
out = M.ROOT + "/data/_scratch/z147_t4"; os.makedirs(out, exist_ok=True)
json.dump(dict(docs=[[d, cnt[d]] for d in top]), open(out + "/docs.json", "w"))
M.export_map(M.fit(gibbs=False), out + "/full.json")
for d in top: M.export_map(M.fit(gibbs=False, drop_docs=frozenset([d])), f"{out}/drop_{d}.json"); print(d, cnt[d], flush=True)
