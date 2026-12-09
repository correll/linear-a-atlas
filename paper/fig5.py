"""Fig. 5: the 34 hours as a timeline from the repository history (git log --format='%at|%s' > commits.txt).
Usage: python fig5.py commits.txt"""
import sys, os, re, datetime, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__))
rows = [l.rstrip("\n").split("|", 1) for l in open(sys.argv[1]) if "|" in l]
t0 = int(rows[0][0]); T = [(int(t) - t0) / 3600 for t, _ in rows]; S = [s for _, s in rows]
ERR = re.compile(r"correct|withdraw|weaken|fails transfer|rejected|fix(ed)? .*(label|oil)|misread|not used", re.I)
FIND = re.compile(r"finding|holds|against|gate|G[1-5]\b", re.I)
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
fig, a = plt.subplots(figsize=(7.2, 2.6))
a.plot(T, range(1, len(T) + 1), color="#2a5b8a", lw=1.2, label=f"commits ({len(T)})")
e = [(t, i + 1) for i, (t, s) in enumerate(zip(T, S)) if ERR.search(s)]
a.scatter([x for x, _ in e], [y for _, y in e], marker="v", color="#a33a2b", s=18, zorder=3, label=f"commits that correct or weaken a result ({len(e)})")
a.set_xlabel("hours since the first commit (7 Dec 2026, 13:35 EST)"); a.set_ylabel("cumulative commits")
a.legend(frameon=False, fontsize=7, loc="upper left"); a.set_xlim(0, max(T) + .5)
fig.tight_layout(); fig.savefig(os.path.join(H, "fig5.pdf")); print(len(T), round(max(T), 1), len(e))
