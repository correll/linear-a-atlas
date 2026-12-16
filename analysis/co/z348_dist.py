"""Distances between Haghia Triada tablets by the drawings of their signs, centred by sign, for Z348. Drawings: SigLA (CC
BY-NC-SA, kept outside the repository). For each sign the mean distance between drawings on different tablets is taken off,
so that the mix of signs two tablets share does not count. Reads the images as net/sigla_hands.py does. Writes argv[1]."""
import os, sys, re, json, glob, collections
import numpy as np
from PIL import Image
ROOT = os.environ["ATLAS_ROOT"]; s = open(ROOT + "/analysis/net/sigla_hands.py").read(); s = s[s.index("ROOT = os.environ.get"):]; a = s.index('if os.environ.get("LOAD")'); b = s.index("else:\n", a) + 6
exec(s[:a]); import textwrap; exec(textwrap.dedent(s[b:s.index("    docs = sorted(d for d in D if")]))
key = lambda d: re.sub(r"\s+", "", d); O = {o["id"].replace(" ", ""): o for o in json.load(open(ROOT + "/data/objects.json"))}
def o(d): return O.get(key(d)) or O.get(re.sub(r"[ab]$", "", key(d))) or {}
docs = sorted(d for d in D if re.match(r"HT\s*\d", d) and sum(map(len, D[d].values())) >= 3); tab = np.array([re.sub(r"[a-e]$", "", key(d)) for d in docs]); n = len(docs); tot = np.zeros((n, n)); cnt = np.zeros((n, n))
for sg in sorted({x for d in docs for x in D[d]}):
    have = [i for i, d in enumerate(docs) if sg in D[d]]
    if len(have) < 2: continue
    A = np.full((n, n), np.nan)
    for x, i in enumerate(have):
        for j in have[:x]: A[i, j] = A[j, i] = np.mean([np.linalg.norm(u - v) for u in D[docs[i]][sg] for v in D[docs[j]][sg]])
    far = ~np.isnan(A) & (tab[:, None] != tab[None, :])
    if far.sum() < 2: continue
    ok = ~np.isnan(A); tot[ok] += A[ok] - A[far].mean(); cnt[ok] += 1
np.savez(sys.argv[1], docs=np.array(docs), tablet=tab, hand=np.array([o(d).get("scribe") or "" for d in docs]), dist=np.where(cnt > 0, tot / np.maximum(cnt, 1), np.nan), shared=cnt)
