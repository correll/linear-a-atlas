"""Plan P26 V10 (pre-registered 09:25Z): share of clay-vessel vs stone-vessel inscriptions (data/objects.json object) with at
least one clean word (2+ signs) also found on a tablet; Fisher one-sided (clay more). Writes data/v10_clay_stone.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
from scipy.stats import fisher_exact
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
docs = list(load_lineara()); ob = lambda d: str(O.get(d.id, {}).get("object", "")).lower()
tabw = {t.text for d in docs if ob(d) == "tablet" for t in d.tokens if t.kind.value == "word" and clean(t.text)}
res = {}
for k in ("clay vessel", "stone vessel"):
    ds = [d for d in docs if ob(d) == k and any(t.kind.value == "word" and clean(t.text) for t in d.tokens)]
    hit = [d.id for d in ds if any(t.text in tabw for t in d.tokens if t.kind.value == "word" and clean(t.text))]
    res[k] = dict(documents_with_words=len(ds), sharing=len(hit), share=round(len(hit) / max(1, len(ds)), 3),
                  shared_words=sorted({t.text for d in ds for t in d.tokens if t.kind.value == "word" and t.text in tabw})[:30])
p = fisher_exact([[res["clay vessel"]["sharing"], res["clay vessel"]["documents_with_words"] - res["clay vessel"]["sharing"]],
                  [res["stone vessel"]["sharing"], res["stone vessel"]["documents_with_words"] - res["stone vessel"]["sharing"]]], alternative="greater").pvalue
res["p"] = round(float(p), 4); print(json.dumps(res, ensure_ascii=False)); json.dump(res, open(ROOT + "/data/v10_clay_stone.json", "w"), indent=1, ensure_ascii=False)
