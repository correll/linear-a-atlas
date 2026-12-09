"""Which Linear A signs are confined to one site, and which are shared between sites?
Classes from the Unicode Linear A names (after GORILA numbering): AB = simple signs shared with Linear B;
A3xx = simple signs found only in Linear A; A5xx-A6xx = complex signs (ligatures and juxtapositions); A7xx = fractions.
Unit = document (sides of one object merged). For every sign attested on 2+ documents we count the sites it occurs at.
Null: site labels shuffled across documents (each site keeps its number of documents), 10,000 permutations; a sign's
chance of being single-site then reflects only its frequency and the sizes of the sites. Writes data/sign_sites.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, unicodedata, collections, numpy as np
from scipy import sparse
def cls(ch):
    n = unicodedata.name(ch, "")
    m = re.search(r"SIGN (AB|A)(\d{3})", n)
    if not m: return None, None
    num = int(m.group(2)); code = m.group(1) + m.group(2)
    if m.group(1) == "AB": return code, "simple, shared with Linear B"
    if num >= 700: return code, "fraction"
    if num >= 500: return code, "complex (ligature)"
    if num >= 400: return code, "vessel sign (A4xx)"
    return code, "simple, Linear A only"
def la_docs(O):
    docs = collections.defaultdict(set); site = {}; kind = {}
    for o in O:
        d = re.sub(r"[a-e]$", "", o["id"]); site[d] = o["site"]
        for ch in o.get("glyphs") or "":
            code, c = cls(ch)
            if code: docs[d].add(code); kind[code] = c
    return docs, site, kind
def lb_docs(sample=None, seed=2):
    import sys; sys.path.insert(0, ROOT + "/analysis"); import aegean, random
    D = list(aegean.load("damos"))
    if sample: random.Random(seed).shuffle(D); D = D[:sample]
    docs = collections.defaultdict(set); site = {}; kind = {}
    for x in D:
        site[x.id] = re.match(r"[A-Z]+", x.id).group(0)
        for t in x.tokens:
            if t.kind.value == "logogram" and not re.fullmatch(r"[A-Z]", t.text):
                k = "LB complex logogram (ligature)" if "+" in t.text else "LB simple logogram"
            elif t.kind.value == "word":
                for syl in t.text.split("-"): docs[x.id].add("syl:" + syl); kind["syl:" + syl] = "LB syllabic sign"
                continue
            else: continue
            docs[x.id].add(t.text); kind[t.text] = k
    return docs, site, kind
def run(docs, site, kindmap, label, N=10000, seed=1):
    D = sorted(docs); di = {d: i for i, d in enumerate(D)}; S = sorted({site[d] for d in D}); si = {s: i for i, s in enumerate(S)}
    signs = collections.defaultdict(list)
    for d in D:
        for s in docs[d]: signs[s].append(di[d])
    K = [s for s in signs if len(signs[s]) >= 2]
    kind = {s: kindmap[s] for s in K}
    rows = [k for k, s in enumerate(K) for _ in signs[s]]; cols = [i for s in K for i in signs[s]]
    P = sparse.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(K), len(D)))
    lab = np.array([si[site[d]] for d in D])
    def nsites(l):
        Sm = np.zeros((len(D), len(S))); Sm[np.arange(len(D)), l] = 1
        return np.asarray((P @ Sm > 0).sum(1)).ravel()
    obs = nsites(lab); rng = np.random.default_rng(seed); one = np.zeros(len(K))
    classes = sorted(set(kind.values())); cidx = {c: np.array([kind[s] == c for s in K]) for c in classes}
    null_rate = {c: [] for c in classes}
    for _ in range(N):
        ns = nsites(rng.permutation(lab)); single = ns == 1; one += single
        for c in classes: null_rate[c].append(single[cidx[c]].mean())
    exp1 = one / N
    out = dict(label=label, n_docs=len(D), n_sites=len(S), classes={})
    for c in classes:
        m = cidx[c]; o_rate = float((obs[m] == 1).mean()); nr = np.array(null_rate[c])
        out["classes"][c] = dict(n_signs=int(m.sum()), observed_single_site=round(o_rate, 3), expected_single_site=round(float(nr.mean()), 3),
                                 p_more_single=round(float(((nr >= o_rate).sum() + 1) / (N + 1)), 4), p_fewer_single=round(float(((nr <= o_rate).sum() + 1) / (N + 1)), 4))
    out["signs"] = {s: dict(kind=kind[s], n_docs=len(signs[s]), n_sites=int(obs[k]), sites=sorted({site[D[i]] for i in signs[s]}), p_single_by_chance=round(float(exp1[k]), 3)) for k, s in enumerate(K)}
    return out
if __name__ == "__main__":
    O = json.load(open(ROOT + "/data/objects.json"))
    R = {}
    R["all documents"] = run(*la_docs(O), "Linear A, all documents")
    R["no sealings"] = run(*la_docs([o for o in O if o.get("group") != "Sealing devices"]), "Linear A without sealings (nodules, roundels)")
    R["no Haghia Triada"] = run(*la_docs([o for o in O if o["site"] != "Haghia Triada"]), "Linear A without Haghia Triada")
    R["Linear B"] = run(*lb_docs(), "Linear B, all documents (control)", N=2000)
    R["Linear B at LA size"] = run(*lb_docs(sample=1553), "Linear B, 1,553 random documents (control at Linear A size)")
    json.dump(R, open(ROOT + "/data/sign_sites.json", "w"), indent=1, ensure_ascii=False)
    for k, v in R.items():
        print(f"== {v['label']}: {v['n_docs']} documents, {v['n_sites']} sites")
        for c, x in v["classes"].items(): print(f"   {c:32s} n={x['n_signs']:3d}  single-site {x['observed_single_site']:.2f} vs chance {x['expected_single_site']:.2f}  p(more)={x['p_more_single']}  p(fewer)={x['p_fewer_single']}")
