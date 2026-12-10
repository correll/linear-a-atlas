"""Plan P26 V12 (pre-registered 09:29Z): the 7 stone-vessel words also on tablets (data/v10_clay_stone.json): on tablets,
share of their uses followed directly by a number or a logogram ('entry') vs all clean tablet words of the same length
(2 / 3 / 4+ signs), with a permutation null: 7 words drawn from the same length strata among tablet words with the same
number of tablet uses bin (1 / 2-3 / 4+), 10,000 draws, one-sided (shared words more often entries).
Writes data/v12_shared_on_tablets.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
W = json.load(open(ROOT + "/data/v10_clay_stone.json"))["stone vessel"]["shared_words"]
U = collections.defaultdict(lambda: [0, 0]); ctx = collections.defaultdict(list)
for d in load_lineara():
    if str(O.get(d.id, {}).get("object", "")) != "Tablet": continue
    T = [x for x in d.tokens if x.kind.value != "separator"]
    for i, x in enumerate(T):
        if x.kind.value == "word" and clean(x.text):
            e = i + 1 < len(T) and T[i + 1].kind.value in ("numeral", "logogram"); U[x.text][0 if e else 1] += 1
            if x.text in W: ctx[x.text].append(d.id + ": " + " ".join(t.text for t in T[max(0, i - 1):i + 3]))
share = lambda ws: sum(U[w][0] for w in ws) / max(1, sum(sum(U[w]) for w in ws))
L = lambda w: min(len(w.split("-")), 4); nb = lambda w: 1 if sum(U[w]) == 1 else 2 if sum(U[w]) <= 3 else 4
obs = share(W); pool = collections.defaultdict(list)
for w in U:
    if w not in W: pool[(L(w), nb(w))].append(w)
need = collections.Counter((L(w), nb(w)) for w in W); rng = random.Random(12); ge = 0; sims = []
for _ in range(10000):
    s = share([x for k, n in need.items() for x in rng.sample(pool[k], n)]); sims.append(s); ge += s >= obs
out = dict(words=W, entry_uses=sum(U[w][0] for w in W), uses=sum(sum(U[w]) for w in W), entry_share=round(obs, 3), null_mean=round(sum(sims) / len(sims), 3),
           p=round((ge + 1) / 10001, 4), per_word={w: U[w] for w in W}, contexts=dict(ctx))
print(json.dumps(out, ensure_ascii=False)[:2000]); json.dump(out, open(ROOT + "/data/v12_shared_on_tablets.json", "w"), indent=1, ensure_ascii=False)
