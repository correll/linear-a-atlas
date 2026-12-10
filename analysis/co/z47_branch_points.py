"""P31 Z47 (pre-registered 14:49Z): branch points of the crossword. For each recurring target word, its uses on
documents where (a) SigLA's reading (Navarre corpus, mapped to our transliteration with the Z46 map) does not contain
the word, i.e. SigLA divides or reads it differently, or (b) Navarre's contested index has a word-divider entry.
Each such use is a branch: the crossing holds only under our reading. Writes data/z47_branch_points.json (our ids,
our word forms, SigLA alternatives in our transliteration)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections
sys.path.insert(0, ROOT + "/analysis/co"); from navarre import records, contested
src = open(ROOT + "/analysis/co/z46_sigla_map.py").read().split('out = {"sign_names_mapped"')[0]; g = {"__name__": "z47"}; exec(compile(src, "z46", "exec"), g)
conv, clean, O, ours = g["conv"], g["clean"], g["O"], g["ours"]
N = records(); C = contested()
divd = collections.defaultdict(int)
for e in C:
    if e.get("kind") == "divider": divd[(e.get("doc") or "").replace(" ", "")] += 1
nd = collections.Counter(w for k in O for w in set(ours[k]) if clean(w)); rec = {w for w, n in nd.items() if n >= 2}
TG = json.load(open(ROOT + "/data/recurring_unknown_targets.json"))
out = {}
for w in TG + ["KU-RO", "KI-RO", "DI-DE-RU", "SA-RU"]:
    uses = [k for k in O if w in ours[k]]; br = []
    for k in uses:
        r = N.get(k); alt = None
        if r and r.get("word_source") == "sigla" and r.get("words"):
            sw = [conv(x) for x in r["words"] if clean(x)]
            if all(sw) and w not in sw:
                cand = sorted({x for x in sw if x and (w in x or x in w or x.split("-")[0] == w.split("-")[0])})
                alt = cand or ["(not in SigLA's word list)"]
        if alt or divd.get(k):
            br.append(dict(doc=k, sigla=alt, contested_dividers=divd.get(k, 0)))
    if br: out[w] = dict(uses=len(uses), branch_uses=len(br), branches=br)
summ = dict(targets_with_branches=sum(1 for w in out if w in TG), of=len(TG),
            all_uses_branched=sorted(w for w, v in out.items() if v["branch_uses"] == v["uses"]))
json.dump(dict(summary=summ, words=out), open(ROOT + "/data/z47_branch_points.json", "w"), indent=1, ensure_ascii=False)
print(summ)
for w, v in sorted(out.items(), key=lambda x: -x[1]["branch_uses"])[:22]:
    print(w, f"{v['branch_uses']}/{v['uses']}", [(b["doc"], b["sigla"], b["contested_dividers"]) for b in v["branches"]][:4])
