"""Z307 (data/z307_key.json): ligatures at 2+ sites against frequency-matched words. PYTHONHASHSEED=0. Run with analysis/ on sys.path."""
import os, re, json, random, collections, aegean
ROOT = os.environ["ATLAS_ROOT"]; base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0].strip()); bad = lambda s: re.search(r"[\[\]?]", s) or "̣" in s
def run(keep, minc, seed):
    rng = random.Random(seed); docs = {"lig": collections.defaultdict(set), "word": collections.defaultdict(set)}; site = {}
    for d in aegean.load("lineara"):
        if re.search(r"Z[a-z]", d.id) or not keep(d): continue
        k = base(d.id); site[k] = d.meta.site
        for t in d.tokens:
            if bad(t.text): continue
            if t.kind.value == "logogram" and "+" in t.text: docs["lig"][t.text].add(k)
            elif t.kind.value == "word" and len(t.text.split("-")) >= 2: docs["word"][t.text].add(k)
    multi = lambda v: len({site[k] for k in v}) >= 2
    L = {x: v for x, v in docs["lig"].items() if len(v) >= minc}; W = {x: v for x, v in docs["word"].items() if len(v) >= minc}; by = collections.defaultdict(list)
    for x, v in W.items(): by[len(v)].append(multi(v))
    cs = sorted(by)
    if len(L) < 10 or not cs: return dict(ligatures=len(L), testable=False)
    obs = sum(multi(v) for v in L.values()); nu = [sum(rng.choice(by[min(cs, key=lambda c: abs(c - len(v)))]) for v in L.values()) for _ in range(10000)]
    return dict(testable=True, ligatures=len(L), at_2plus_sites=obs, words=len(W), words_at_2plus_sites=sum(multi(v) for v in W.values()), matched_mean=round(sum(nu) / 10000, 2), p=round((sum(x >= obs for x in nu) + 1) / 10001, 4),
                median_docs=dict(ligatures=sorted(len(v) for v in L.values())[len(L) // 2], words=sorted(len(v) for v in W.values())[len(W) // 2]), list={x: sorted({site[k] for k in v}) for x, v in sorted(L.items()) if multi(v)})
res = dict(all=run(lambda d: True, 3, 307), without_haghia_triada=run(lambda d: not d.id.startswith("HT"), 2, 308))
res["P1"] = dict(holds=res["all"].get("p", 1) < 0.05); res["P2"] = dict(testable=res["without_haghia_triada"]["testable"], holds=res["without_haghia_triada"].get("p", 1) < 0.05)
_p = os.environ.get("OUT") or ROOT + "/data/z307_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
