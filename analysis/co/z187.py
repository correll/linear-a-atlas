"""Z187: the owner's idea at word level through tablet context: 'if oil is on the tablet, an oil word is likely'.
Linear B (Knossos + Pylos tablets, z158.build context bags). Each word type's family profile = which commodity families
(z158 GOLD -> lore family; vessel signs -> equipment) appear on its tablets; score per family = log lift against the
family's tablet base rate; top family. KEY: 21 Linear B goods words of known meaning (below). Recall: key words whose
top family is their own family; null: family labels permuted among key words (10,000). Precision: among all word types
on 3+ tablets with a given top family, the share that are key words of that family (how likely a word on oil tablets is
an oil word)."""
import os, sys, json, math, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B
KEY = {"e-ra3-wo": "liquid", "e-ra-wo": "liquid", "me-ri": "liquid", "ko-ri-ja-do-no": "food", "ko-ri-a2-da-na": "food", "sa-sa-ma": "food",
       "ka-na-ko": "food", "ku-pa-ro": "food", "ku-pa-ro2": "food", "mi-ta": "food", "si-to": "grain", "pe-mo": "grain", "pe-ma": "grain",
       "ka-ko": "metal", "ku-ru-so": "metal", "pa-we-a": "textile", "pa-we-a2": "textile", "i-qo": "livestock", "i-qi-ja": "equipment",
       "di-pa": "equipment", "ti-ri-po": "equipment", "ko-wo": "people", "ko-wa": "people"}
def fam(b):
    if B.vessel(b): return "equipment"
    g = B.GOLD.get(b); return B.PRES[g]["family"] if g in B.PRES else None
if __name__ == "__main__":
    occ, ctx = B.build(); tabs = []
    for tid, bag in ctx.items():
        F = {fam(x[2:]) for x in bag if x.startswith("s:")} - {None}; Wd = {x[2:] for x in bag if x.startswith("w:")}
        if F: tabs.append((Wd, F))
    N = len(tabs); base = collections.Counter(f for _, F in tabs for f in F); fams = sorted(base)
    cnt = collections.defaultdict(collections.Counter); nw = collections.Counter()
    for Wd, F in tabs:
        for w in Wd:
            nw[w] += 1
            for f in F: cnt[w][f] += 1
    def top(w): return max(fams, key=lambda f: math.log((cnt[w][f] + 0.5) / (nw[w] * base[f] / N + 0.5)))
    key = {w: f for w, f in KEY.items() if nw[w] >= 1}; tk = {w: top(w) for w in key}
    rec = np.mean([tk[w] == f for w, f in key.items()]); rng = random.Random(187); labs = list(key.values()); null = []
    for _ in range(10000):
        rng.shuffle(labs); null.append(np.mean([tk[w] == l for w, l in zip(key, labs)]))
    words = [w for w in nw if nw[w] >= 3]; tops = {w: top(w) for w in words}
    prec = {f: dict(words_with_top=sum(t == f for t in tops.values()), key_words=sum(1 for w, t in tops.items() if t == f and KEY.get(w) == f)) for f in fams}
    for f in prec: prec[f]["precision"] = round(prec[f]["key_words"] / max(1, prec[f]["words_with_top"]), 3)
    out = dict(tablets_with_goods=N, key_found=len(key), recall=round(float(rec), 3), null_mean=round(float(np.mean(null)), 3), null_q95=round(float(np.quantile(null, .95)), 3),
               p=(sum(x >= rec for x in null) + 1) / 10001, key_detail={w: dict(truth=f, top=tk[w], tablets=nw[w]) for w, f in key.items()}, precision=prec)
    print(json.dumps({k: v for k, v in out.items() if k != "key_detail"}, ensure_ascii=False)); print(out["key_detail"])
    json.dump(out, open(B.ROOT + "/data/z187_lb_word_context.json", "w"), indent=1, ensure_ascii=False)
