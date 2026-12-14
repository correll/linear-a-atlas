"""Z305 (data/z305_key.json): position on tablets of words shared with sealed documents. PYTHONHASHSEED=0. Run with analysis/ on sys.path."""
import os, re, sys, json, random, collections, aegean
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
ok = lambda t: t.kind.value == "word" and len(t.text.split("-")) >= 2 and not re.search(r"[\[\]?]", t.text) and "̣" not in t.text
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0].strip())
def run(corpus, keep, seed):
    rng = random.Random(seed); S = collections.defaultdict(set); first = collections.defaultdict(set); docs = collections.defaultdict(set); occ = collections.Counter(); ent = collections.Counter(); seenfirst = set()
    for d in sorted(aegean.load(corpus), key=lambda d: d.id):
        if not keep(d): continue
        toks = [t for t in d.tokens if t.kind.value != "separator"]; k = base(d.id)
        if re.search(r"W[a-z]", d.id):
            for t in toks:
                if ok(t): S[t.text].add(d.id)
            continue
        for i, t in enumerate(toks):
            if not ok(t): continue
            docs[t.text].add(k); occ[t.text] += 1; ent[t.text] += i + 1 < len(toks) and toks[i + 1].kind.value in ("numeral", "logogram")
            if k not in seenfirst: first[t.text].add(k)
            seenfirst.add(k)
    sh = sorted(w for w in S if w in docs); fs = lambda w: len(first[w]) / len(docs[w]); by = collections.defaultdict(list)
    for w in docs:
        if w not in S: by[len(docs[w])].append(w)
    cnts = sorted(by)
    if len(sh) < 8: return dict(shared=len(sh), words=sh, testable=False)
    obs = sum(fs(w) for w in sh) / len(sh); obse = sum(ent[w] for w in sh) / sum(occ[w] for w in sh); nu = []; nue = []
    for _ in range(2000):
        pick = [rng.choice(by[min(cnts, key=lambda c: abs(c - len(docs[w])))]) for w in sh]; nu.append(sum(fs(w) for w in pick) / len(pick)); nue.append(sum(ent[w] for w in pick) / sum(occ[w] for w in pick))
    return dict(shared=len(sh), testable=True, first_word_share=round(obs, 3), matched_mean=round(sum(nu) / 2000, 3), p_first=round((sum(x >= obs for x in nu) + 1) / 2001, 4), followed_by_number_share=round(obse, 3), matched_entry_mean=round(sum(nue) / 2000, 3),
                p_entry_lower=round((sum(x <= obse for x in nue) + 1) / 2001, 4), words={w: dict(sealed=sorted(S[w]), tablets=sorted(docs[w]), first_on=len(first[w]), followed_by_number=f"{ent[w]} of {occ[w]}", **({"kind": GOLD[w]} if w in GOLD else {})) for w in sh})
res = dict(linear_b=run("damos", lambda d: d.id.startswith(("KN", "PY", "TH", "MY")), 305), linear_a=run("lineara", lambda d: True, 306))
kb = [GOLD[w] for w in res["linear_b"].get("words", {}) if w in GOLD]; res["linear_b"]["kinds_of_shared"] = dict(collections.Counter(kb)); res["linear_b"]["kinds_in_key"] = dict(collections.Counter(GOLD.values()))
res["P1"] = dict(holds=res["linear_b"].get("p_first", 1) < 0.05); res["P2"] = dict(holds=res["linear_a"].get("p_first", 1) < 0.05)
_p = os.environ.get("OUT") or ROOT + "/data/z305_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps({k: ({a: b for a, b in v.items() if a != "words"} if isinstance(v, dict) else v) for k, v in res.items()}, ensure_ascii=False)); print(json.dumps(res["linear_a"].get("words"), ensure_ascii=False))
