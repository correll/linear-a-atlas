"""P31 Z49 (pre-registered 14:4xZ): is *301 a goods sign? On tablets only (support()): share of *301's logogram uses
that stand where goods signs stand (directly after a word, before a number) vs each other logogram-tagged sign with
10+ tablet uses; also how often *301 occurs INSIDE words (as a syllable). Permutation: sign labels shuffled over the
logogram uses on tablets (10,000), statistic = *301's goods-slot share. Writes data/z49_sign301.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections, random
import aegean
sys.path.insert(0, ROOT + "/analysis"); from support import support
uses = []; inword = 0; words = 0
for d in aegean.load("lineara"):
    if support(d) != "Tablet": continue
    T = list(d.tokens)
    for i, t in enumerate(T):
        if t.kind.value == "word":
            words += 1; inword += "*301" in t.text.split("-")
        if t.kind.value != "logogram": continue
        prev = T[i - 1] if i else None; nxt = T[i + 1] if i + 1 < len(T) else None
        slot = bool(prev is not None and prev.kind.value == "word" and nxt is not None and nxt.kind.value == "numeral")
        uses.append((re.match(r"\*\d+|[A-Z]+", t.text).group(0) if re.match(r"\*\d+|[A-Z]+", t.text) else t.text, slot))
c = collections.defaultdict(lambda: [0, 0])
for s, sl in uses: c[s][0] += 1; c[s][1] += sl
tab = {s: dict(n=n, goods_slot=k, share=round(k / n, 3)) for s, (n, k) in c.items() if n >= 10}
obs = round(c["*301"][1] / max(c["*301"][0], 1), 3); labs = [u[0] for u in uses]; slots = [u[1] for u in uses]; rng = random.Random(49); null = []
for _ in range(10000):
    rng.shuffle(labs); k = [sl for l, sl in zip(labs, slots) if l == "*301"]; null.append(sum(k) / max(len(k), 1))
out = dict(tablet_uses_301=c["*301"][0], share_301=obs, null_mean=round(sum(null) / len(null), 3), p_more=round((1 + sum(x >= obs for x in null)) / 10001, 4), p_fewer=round((1 + sum(x <= obs for x in null)) / 10001, 4),
           words_containing_301=inword, signs=dict(sorted(tab.items(), key=lambda x: -x[1]["n"])))
json.dump(out, open(ROOT + "/data/z49_sign301.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in out.items() if k != "signs"}); print({k: (v["n"], v["share"]) for k, v in list(out["signs"].items())[:16]})
