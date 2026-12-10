"""Z92 (pre-registered 19:2xZ): form-only overlap of Linear A targets with five language families at equal lexicon size."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, re
_os.environ["MINLEN"] = "2"; _os.environ["LEXS"] = ""
src = open(ROOT + "/analysis/co/z43_dictionary.py").read().split("rng = random.Random(43); out =")[0]
g = {"__name__": "z92", "_os": _os}; exec(compile(src, "z43", "exec"), g)
sk_sem, sk_la, TG, reflex, R = g["sk_sem"], g["sk_la"], g["TG"], g["reflex"], g["R"]
LX = _os.path.expanduser("~/mnt/Downloads/linear-a-lexicons")
IPA = str.maketrans({"ʃ": "š", "ʒ": "š", "χ": "k", "ɡ": "g", "β": "p", "ð": "θ", "ɬ": "s", "ç": "š", "x": "k", "ħ": "", "ʔ": "", "ʕ": ""})
def ipa_forms(f):
    out = []
    for line in list(open(LX + "/" + f))[1:]:
        p = line.rstrip("\n").split("\t")
        if len(p) > 1: out.append(p[1].translate(IPA))
    return out
fam = {"semitic_akk": [reflex(x["ps"], "Akkadian") for x in R]}
an = []
for f in ("ediana_lemmata_all.tsv", "cll_lemmata.tsv"):
    for line in open(LX + "/" + f):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 2:
            m = re.match(r"(.+?)\s*[‘']", p[1])
            if m: an += [x.strip(" -*()0123456789") for x in m.group(1).split("/")]
for line in list(open(LX + "/kaikki_Hittite.tsv"))[1:]:
    p = line.rstrip("\n").split("\t"); an.append(p[1] or p[0])
fam["anatolian"] = an
for k, f in (("elamite", "lexicon_elx.tsv"), ("hurrian", "lexicon_xhu.tsv"), ("etruscan", "lexicon_ett.tsv")): fam[k] = ipa_forms(f)
SK = {k: [s for s in {sk_sem(x) for x in v} if len(s) >= 2] for k, v in fam.items()}
n = min(len(v) for v in SK.values()); rng = random.Random(92)
T = [w for w in TG if sk_la(w) and len(sk_la(w)) >= 2]
def share(skels, S): return sum(1 for s in skels if s in S) / len(skels)
res = {}
for k, v in SK.items():
    ex = []
    for _ in range(200):
        S = set(rng.sample(v, n))
        real = share([sk_la(w) for w in T], S)
        shf = sum(share([sk_la("-".join(rng.sample(w.split("-"), len(w.split("-"))))) or "" for w in T], S) for _ in range(20)) / 20
        ex.append(real - shf)
    ex.sort(); res[k] = dict(distinct_skeletons=len(v), mean_excess=round(sum(ex) / len(ex), 4), ci95=[round(ex[5], 4), round(ex[194], 4)])
sem = res["semitic_akk"]; passed = all(sem["ci95"][0] > r["mean_excess"] for k, r in res.items() if k != "semitic_akk")
out = dict(targets=len(T), subsample_size=n, families=res, pass_=passed)
json.dump(out, open(ROOT + "/data/z92_five_families.json", "w"), indent=1); print(json.dumps(out, indent=1))
