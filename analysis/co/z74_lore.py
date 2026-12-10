"""Z74, Z75, Z77 (pre-registered 16:0xZ; owner 10:57 'fabric of cultural lore'). Lore list: data/lore_fabric.json.
Z74: share of lore entries with a Linear A partner (a word in 2+ documents whose skeleton equals the skeleton of one of
the entry's Semitic forms; Z43 skeletons) vs 10,000 draws of Kaphtor Semitic lexicon forms with the same skeleton
lengths (one draw per form, grouped as in the entry). Z75: do the partners of entries with la_signs sit on documents
carrying those signs more than random words of the same document frequency? Z77: Fisher exact, Mycenaean-attested
entries vs the rest. HK=1 writes Semitic h-with-breve as K. Writes data/z74_lore[_hk].json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections, random
src = open(ROOT + "/analysis/co/z43_dictionary.py").read().split("def role_of")[0]
g = {"__name__": "z74", "_os": _os}; exec(compile(src, "z43", "exec"), g); sk_sem, sk_la = g["sk_sem"], g["sk_la"]
import aegean
LEX = _os.path.expanduser("~/mnt/Downloads/linear-a-lexicons/kaphtor")
L = [e for e in json.load(open(ROOT + "/data/lore_fabric.json"))["entries"] if e.get("list", "v1") in _os.environ.get("LISTS", "v1").split(",")]   # Z84: LISTS
docs = collections.defaultdict(set); logs = collections.defaultdict(set)
for d in aegean.load("lineara"):
    lg = {t.text for t in d.tokens if t.kind.value == "logogram"}
    lg |= {part for t in d.tokens if t.kind.value == "word" for part in re.split(r"[-+]", t.text) if part in ("VIN", "GRA", "OLE", "OLIV", "TELA", "CYP", "AROM")}
    for t in d.tokens:
        if t.kind.value == "word": docs[t.text].add(d.id)
    for t in d.tokens:
        if t.kind.value == "word": logs[t.text] |= {re.split(r"[+ ]", x)[0] for x in lg}
REC = [w for w, v in docs.items() if len(v) >= 2 and sk_la(w)]
BY = collections.defaultdict(list)
for w in REC: BY[sk_la(w)].append(w)
def partners(forms):
    if _os.environ.get("PREFIX"):   # Z78: the lore skeleton plus at most one more consonant at the end (Z41 stem + 1 sign)
        return sorted({w for f in forms if sk_sem(f) for s in BY for w in BY[s] if s.startswith(sk_sem(f)) and len(s) - len(sk_sem(f)) <= 1})
    return sorted({w for f in forms for w in BY.get(sk_sem(f), []) if sk_sem(f)})
real = {e["id"]: partners(e["sem"]) for e in L}; k_real = sum(1 for v in real.values() if v)
pool = collections.defaultdict(list)
for f in ("hebrew_lexicon.jsonl", "akkadian_lexicon.jsonl", "aramaic_lexicon.jsonl", "syriac_lexicon.jsonl", "amarna_canaanite.jsonl"):
    for line in open(LEX + "/" + f):
        e = json.loads(line); x = e.get("normalized") or e.get("root") or e.get("form") or ""; s = sk_sem(x)
        if s: pool[len(s)].append(x)
def partners_sk(sks):
    if _os.environ.get("PREFIX"): return sorted({w for k in sks if k for s in BY for w in BY[s] if s.startswith(k) and len(s) - len(k) <= 1})
    return sorted({w for k in sks for w in BY.get(k, []) if k})
rng = random.Random(74); null = []
for _ in range(10000):
    k = 0
    for e in L:
        if _os.environ.get("NULL") == "perm":   # Z79: same consonants, order shuffled within each lore skeleton
            k += bool(partners_sk(["".join(rng.sample(sk_sem(f), len(sk_sem(f)))) for f in e["sem"] if sk_sem(f)]))
        else:
            fs = [rng.choice(pool[len(sk_sem(f))]) for f in e["sem"] if sk_sem(f) and pool[len(sk_sem(f))]]
            k += bool(partners(fs))
    null.append(k)
p74 = (1 + sum(x >= k_real for x in null)) / 10001
# Z75
def fit(w, signs): return bool(logs[w] & set(signs))
pairs = [(e["id"], w, e["la_signs"]) for e in L if e["la_signs"] for w in real[e["id"]]]
obs = sum(fit(w, s) for _, w, s in pairs)
band = collections.defaultdict(list)
for w in REC: band[min(len(docs[w]), 6)].append(w)
n75 = []
for _ in range(10000):
    n75.append(sum(fit(rng.choice(band[min(len(docs[w]), 6)]), s) for _, w, s in pairs))
p75 = (1 + sum(x >= obs for x in n75)) / 10001 if pairs else None
# Z77
my = [e for e in L if e["myc"]]; no = [e for e in L if not e["myc"]]
a, b = sum(1 for e in my if real[e["id"]]), sum(1 for e in my if not real[e["id"]])
c, d_ = sum(1 for e in no if real[e["id"]]), sum(1 for e in no if not real[e["id"]])
from math import comb
def fisher_greater(a, b, c, d):
    n = a + b + c + d; r1 = a + b; c1 = a + c
    return sum(comb(c1, x) * comb(n - c1, r1 - x) for x in range(a, min(r1, c1) + 1)) / comb(n, r1)
out = dict(HK=bool(_os.environ.get("HK")), recurring_words=len(REC), Z74=dict(entries=len(L), with_partner=k_real, null_mean=sum(null) / len(null),
           null_p95=sorted(null)[9500], p=round(p74, 4), partners={k: v for k, v in real.items() if v}),
           Z75=dict(pairs=[(i, w, s, fit(w, s), sorted(logs[w])) for i, w, s in pairs], fits=obs, null_mean=sum(n75) / len(n75) if pairs else None, p=p75),
           Z77=dict(table=[[a, b], [c, d_]], p_one_sided=round(fisher_greater(a, b, c, d_), 4)))
json.dump(out, open(ROOT + "/data/z74_lore" + ("_hk" if out["HK"] else "") + ("_prefix" if _os.environ.get("PREFIX") else "") + ("_perm" if _os.environ.get("NULL") == "perm" else "") + _os.environ.get("TAG", "") + ".json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
