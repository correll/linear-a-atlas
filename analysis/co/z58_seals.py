"""Z58 + Z62 (pre-registered 15:4xZ). Seals as crossings.
Z58: which of the 98 recurring unknown targets have tablet context at all; seal batches for the
words that sit on sealed nodules/roundels (data/sigla_ht_seals.json, HT only).
Z62: single-sign marks on HT nodules as abbreviations: share of (word, seal) pairs on sealed
nodules/roundels whose first sign also appears as a single-sign mark under the same seal;
null: seal labels shuffled among the single-sign nodules (10,000). Writes data/z58_seals.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections, random
import aegean
sys.path.insert(0, ROOT + "/analysis"); from support import support
TG = json.load(open(ROOT + "/data/recurring_unknown_targets.json"))
S = {k.replace(" ", ""): v for k, v in json.load(open(ROOT + "/data/sigla_ht_seals.json")).items()}
base = lambda k: re.sub(r"(?<=\d)[ab]$", "", k)
use = collections.defaultdict(list); words_on_sealed = []; singles = []
for d in aegean.load("lineara"):
    sup = support(d); W = [t.text for t in d.tokens if t.kind.value == "word"]
    for w in TG:
        if w in W: use[w].append((d.id, sup))
    if d.id in S:
        if W: words_on_sealed += [(w, S[d.id], d.id) for w in W]
        L = [t.text for t in d.tokens if t.kind.value == "logogram"]
        if not W and len(L) == 1 and re.fullmatch(r"\*?[A-Z0-9₂₃]+", L[0]): singles.append((L[0], S[d.id]))
ctx = {}
for w in TG:
    tabs = {base(k) for k, s in use[w] if s == "Tablet"}
    ctx[w] = dict(uses=len(use[w]), tablets=len(tabs), types=dict(collections.Counter(s for _, s in use[w])))
no_tab = sorted(w for w in TG if ctx[w]["tablets"] == 0); one_tab = sorted(w for w in TG if ctx[w]["tablets"] == 1)
batches = collections.defaultdict(lambda: collections.defaultdict(list))
for w, s, k in words_on_sealed: batches[s][w].append(k)
# Z62
pairs = sorted({(w.split("-")[0], s) for w, s, _ in words_on_sealed if "-" in w})
def hits(sing): have = {(a, s) for a, s in sing}; return sum((a, s) in have for a, s in pairs)
obs = hits(singles); rng = random.Random(62); labs = [s for _, s in singles]; signs = [a for a, _ in singles]; null = []
for _ in range(10000):
    rng.shuffle(labs); null.append(hits(list(zip(signs, labs))))
p = (1 + sum(x >= obs for x in null)) / 10001
out = dict(Z58=dict(targets=len(TG), no_tablet=len(no_tab), one_tablet=len(one_tab), no_tablet_words=no_tab,
                    one_tablet_words=one_tab, seal_batches={s: {w: len(v) for w, v in d.items()} for s, d in batches.items()}),
           Z62=dict(pairs=pairs, single_sign_nodules=len(singles), hits=obs, null_mean=sum(null) / len(null),
                    null_p95=sorted(null)[9500], p=round(p, 4)))
json.dump(out, open(ROOT + "/data/z58_seals.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
