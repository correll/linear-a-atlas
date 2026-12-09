"""Attribution-free handwriting (opportunity item 3). SigLA (Salgarella and Castellan; CC BY-NC-SA 4.0, drawings kept
outside the repository in linear-a-papers/sigla/) gives a drawing of every sign occurrence. Each drawing becomes a
normalised ink image (alpha or dark pixels, cropped, padded square, resized to 24x24, unit norm). For two documents,
their drawing distance is the mean, over sign types both contain, of the mean Euclidean distance between their
drawings of that sign. Tests (NPERM label permutations over documents):
  (a) do documents given to the same scribe in the published attributions (data/objects.json, Haghia Triada tablets)
      draw the same signs more alike than documents given to different scribes?
  (b) do documents from the same site draw more alike than documents from different sites?
  (pairs of faces of the same tablet are excluded throughout)
  (c) attribution-free: nearest-neighbour agreement - share of attributed documents whose closest document by drawing
      has the same published scribe, against shuffled labels.
Caveat: SigLA drawings are modern tracings, which may smooth hand differences. Writes data/sigla_hands.json."""
import os, re, json, glob, random, collections
import numpy as np
from PIL import Image
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
SG = os.environ.get("SIGLA") or os.path.join(os.path.dirname(ROOT), "linear-a-papers", "sigla", "sigla")
NPERM = int(os.environ.get("NPERM", 10000)); rng = np.random.default_rng(53); S = 24
if os.environ.get("LOAD"):   # distance matrix and labels from an earlier DUMP run (images not needed)
    Z = np.load(os.environ["LOAD"], allow_pickle=False)
    docs = list(Z["docs"]); dist = Z["dist"]; hand = Z["hand"]; site = Z["site"]; spot = Z["spot"]; tablet = Z["tablet"]
    n = len(docs); OCC = int(Z["occurrences"])
else:
    M = []
    for f in sorted(glob.glob(SG + "/manifest_part*.json")): M += json.load(open(f))
    occ = [m for m in M if "occ" in m and "numeral" not in m["cls"] and "number" not in m["cls"]]
    def lab(s): s = re.sub(r"^#\d+:\s*", "", s).strip(); return s.split()[0] if s else ""
    def vec(doc, i):
        p = os.path.join(SG, re.sub(r"[^A-Za-z0-9_.-]", "_", doc), f"{i}.png")
        if not os.path.exists(p): return None
        im = np.asarray(Image.open(p).convert("RGBA"), float) / 255
        ink = im[..., 3] * (1 - im[..., :3].mean(-1)) if im[..., 3].min() < 0.99 else 1 - im[..., :3].mean(-1)
        ys, xs = np.where(ink > 0.2)
        if len(xs) < 5: return None
        ink = ink[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = ink.shape; n = max(h, w)
        pad = np.zeros((n, n)); pad[(n - h) // 2:(n - h) // 2 + h, (n - w) // 2:(n - w) // 2 + w] = ink
        v = np.asarray(Image.fromarray((pad * 255).astype(np.uint8)).resize((S, S), Image.BILINEAR), float).ravel()
        nv = np.linalg.norm(v); return v / nv if nv else None
    D = collections.defaultdict(lambda: collections.defaultdict(list))
    for m in occ:
        l = lab(m["label"])
        if not l or l in ("?", "[?]"): continue
        v = vec(m["doc"], m["occ"])
        if v is not None: D[m["doc"]][l].append(v)
    docs = sorted(d for d in D if sum(len(v) for v in D[d].values()) >= 3)
    idx = {d: i for i, d in enumerate(docs)}; n = len(docs)
    # vectorised: for each sign, mean distance between every pair of documents' drawings of it; then mean over signs
    tot = np.zeros((n, n)); cnt = np.zeros((n, n))
    for sg in sorted({s for d in docs for s in D[d]}):
        have = [d for d in docs if sg in D[d]]
        if len(have) < 2: continue
        X = np.vstack([v for d in have for v in D[d][sg]]); owner = np.concatenate([[idx[d]] * len(D[d][sg]) for d in have])
        sq = (X ** 2).sum(1); P = np.sqrt(np.maximum(sq[:, None] + sq[None, :] - 2 * X @ X.T, 0))
        A = np.zeros((len(owner), n)); A[np.arange(len(owner)), owner] = 1; k = A.sum(0)
        M_ = A.T @ P @ A; ok = np.outer(k, k) > 0
        tot[ok] += (M_[ok] / np.outer(k, k)[ok]); cnt[ok] += 1
    np.fill_diagonal(cnt, 0)
    with np.errstate(invalid="ignore"): dist = np.where(cnt > 0, tot / np.maximum(cnt, 1), np.nan)
    # labels
    O = {o["id"].replace(" ", ""): o for o in json.load(open(ROOT + "/data/objects.json"))}
    def key(d): return re.sub(r"\s+", "", d)
    site = np.array([re.match(r"[A-Z]+", d).group(0) if re.match(r"[A-Z]+", d) else "?" for d in docs])
    hand = np.array([(O.get(key(d)) or O.get(re.sub(r"[ab]$", "", key(d))) or {}).get("scribe") or "" for d in docs])
    tablet = np.array([re.sub(r"[a-e]$", "", key(d)) for d in docs])
    NOTSAME = tablet[:, None] != tablet[None, :]   # the two faces of one tablet are never compared
    spot = np.array([(O.get(key(d)) or O.get(re.sub(r"[ab]$", "", key(d))) or {}).get("findspot") or "" for d in docs])
    OCC = sum(len(v) for d in docs for v in D[d].values())
    if os.environ.get("DUMP"):
        np.savez(os.environ["DUMP"], docs=np.array(docs), dist=dist, hand=hand, site=site, spot=spot, tablet=tablet,
                 occurrences=sum(len(v) for d in docs for v in D[d].values()))
        raise SystemExit("dumped")
NOTSAME = tablet[:, None] != tablet[None, :]   # the two faces of one tablet are never compared
def contrast(lbl, mask):
    """mean distance of pairs with different labels minus pairs with the same label, over pairs in mask"""
    iu = np.triu_indices(n, 1); ok = ~np.isnan(dist[iu]) & mask[iu]
    same = (lbl[:, None] == lbl[None, :])[iu][ok]; d = dist[iu][ok]
    return (d[~same].mean() - d[same].mean()) if same.any() and (~same).any() else np.nan, int(same.sum()), int((~same).sum())
def perm_test(lbl, sel):
    """permute labels among the selected documents"""
    mask = sel[:, None] & sel[None, :] & NOTSAME; obs, ns, nd = contrast(lbl, mask); ge = 0; L = lbl.copy(); ids = np.where(sel)[0]
    for _ in range(NPERM):
        L[ids] = rng.permutation(lbl[ids]); c, _, _ = contrast(L, mask); ge += c >= obs
    return dict(contrast=round(float(obs), 4), same_pairs=ns, diff_pairs=nd, p=round((1 + ge) / (1 + NPERM), 4))
res = dict(documents=n, occurrences=OCC)
hsel = np.array([h.startswith("HT Scribe") for h in hand]); res["attributed_HT_tablets"] = int(hsel.sum())
def perm_within(lbl, sel, strata):
    """(a) again, permuting hands only among tablets from the same findspot: is the hand signal more than a findspot signal?"""
    mask = sel[:, None] & sel[None, :] & NOTSAME; obs, ns, nd = contrast(lbl, mask); ge = 0; L = lbl.copy()
    groups = [np.where(sel & (strata == g))[0] for g in set(strata[sel])]
    for _ in range(NPERM):
        for ids in groups: L[ids] = rng.permutation(lbl[ids])
        c, _, _ = contrast(L, mask); ge += c >= obs
    return dict(contrast=round(float(obs), 4), p_within_findspot=round((1 + ge) / (1 + NPERM), 4), findspots=len(groups))
res["a_same_hand_closer"] = perm_test(hand, hsel) if hsel.sum() > 5 else None
res["a2_same_hand_within_findspot"] = perm_within(hand, hsel, spot) if hsel.sum() > 5 else None
ssel = np.array([s != "?" for s in site]); res["b_same_site_closer"] = perm_test(site, ssel)
# HT only, site fixed: same hand within HT tablets is (a); also same site contrast excluding HT dominance
def nn_agree(lbl, sel, L=None):
    L = lbl if L is None else L; ids = np.where(sel)[0]; hits = tot = 0
    for i in ids:
        row = dist[i, ids].copy(); row[ids == i] = np.nan; row[tablet[ids] == tablet[i]] = np.nan
        if np.all(np.isnan(row)): continue
        j = ids[np.nanargmin(row)]; hits += L[i] == L[j]; tot += 1
    return hits / tot if tot else np.nan
if hsel.sum() > 5:
    obs = nn_agree(hand, hsel); null = []
    for _ in range(min(NPERM, 2000)):
        L = hand.copy(); ids = np.where(hsel)[0]; L[ids] = rng.permutation(hand[ids]); null.append(nn_agree(hand, hsel, L))
    res["c_nearest_neighbour_same_hand"] = dict(observed=round(float(obs), 3), null_mean=round(float(np.mean(null)), 3), p=round(float((1 + np.sum(np.array(null) >= obs)) / (1 + len(null))), 4))
print(json.dumps(res, indent=0))
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/sigla_hands.json", "w"), indent=1)
