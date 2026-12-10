"""Z138 (pre-registered in CLAUDE.md before running): stems shared between inscribed objects and tablets once A-, I-, JA- are stripped."""
import os as _os, re, json, random, collections, aegean
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
Q = {"A", "I", "JA"}
obj, tab = collections.defaultdict(set), collections.defaultdict(set)
for d in aegean.load("lineara"):
    isobj = bool(re.search(r"Z[a-g]", d.id)); istab = (d.meta.support or "").lower() == "tablet"
    if not (isobj or istab): continue
    for t in d.tokens:
        if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text):
            (obj if isobj else tab)[t.text].add(d.id)
def stems(words):
    S = collections.defaultdict(set)
    for w in words:
        s = w.split("-")
        if len(s) >= 2: S["-".join(s)].add((w, False))
        if len(s) >= 3 and s[0] in Q: S["-".join(s[1:])].add((w, True))
    return S
def shared(O, T):
    so, stt = stems(O), stems(T); out = []
    for x in set(so) & set(stt):
        for wo, po in so[x]:
            for wt, pt in stt[x]:
                if (po or pt) and wo != wt: out.append((x, wo, wt))
    return sorted(set(out))
obs = shared(set(obj), set(tab)); nstem = len({x for x, _, _ in obs})
# null: first sign permuted across all 3+-sign word types (both registers), prefix set fixed
allw = sorted(set(obj) | set(tab)); long = [w for w in allw if len(w.split("-")) >= 3]
firsts = [w.split("-")[0] for w in long]; rng = random.Random(138); ge = 0; null = []
for _ in range(10000):
    rng.shuffle(firsts); m = {w: "-".join([f] + w.split("-")[1:]) for w, f in zip(long, firsts)}
    O2 = {m.get(w, w) for w in obj}; T2 = {m.get(w, w) for w in tab}
    n = len({x for x, _, _ in shared(O2, T2)}); null.append(n); ge += n >= nstem
out = dict(object_types=len(obj), tablet_types=len(tab), shared_stems=nstem, null_mean=round(sum(null) / len(null), 2),
           null_95=sorted(null)[9500], p_val=(ge + 1) / 10001,
           pairs=[dict(stem=x, object_word=wo, object_docs=sorted(obj[wo]), tablet_word=wt, tablet_docs=sorted(tab[wt])) for x, wo, wt in obs])
json.dump(out, open(ROOT + "/data/z138_shared_stems.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k != "pairs"}))
for p_ in out["pairs"]: print(p_["stem"], "|", p_["object_word"], p_["object_docs"][:3], "|", p_["tablet_word"], p_["tablet_docs"][:3])
