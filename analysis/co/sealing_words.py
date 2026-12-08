"""Words that stand alone on sealings (nodules and roundels, no quantities): names of the sealer, or terms?
Linear A: for words of 2+ signs on sealed documents with a recorded seal, how many different words go with one seal and
how many seals with one word. If the word named the seal's owner, a seal would carry one word.
Linear B check: words on sealings (series Wa-Wz at Knossos, Pylos, Thebes, Mycenae) by kind where the key covers them.
Writes data/sealing_words.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re, sys
import aegean
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
if __name__ == "__main__":
    O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}; sw = collections.defaultdict(collections.Counter); ws = collections.defaultdict(collections.Counter)
    for d in aegean.load("lineara"):
        o = O.get(d.id, {})
        if o.get("object") not in ("Nodule", "Roundel") or not o.get("seal"): continue
        for t in d.tokens:
            if t.kind.value == "word" and "-" in t.text and not re.search(r"VS|\+", t.text): sw[o["seal"]][t.text] += 1; ws[t.text][o["seal"]] += 1
    multi = {s: dict(c) for s, c in sw.items() if len(c) >= 2}
    out = {"Linear A": dict(seals_with_words=len(sw), seals_with_2plus_different_words=len(multi), words=len(ws), words_with_2plus_seals=sum(len(c) >= 2 for c in ws.values()),
                            busiest_seals={s: c for s, c in sorted(multi.items(), key=lambda x: -sum(x[1].values()))[:6]})}
    c = collections.Counter(); n = 0
    for d in aegean.load("damos"):
        if re.match(r"(KN|PY|TH|MY) W[a-z] ", d.id):
            for t in d.tokens:
                if t.kind.value == "word" and "-" in t.text: n += 1; c[GOLD.get(t.text, "not in key")] += 1
    cov = n - c["not in key"]
    out["Linear B sealings"] = dict(running_words=n, covered_by_key=cov, kinds=dict(c), transaction_share_of_covered=round(c["transaction"] / max(cov, 1), 3))
    print(out)
    json.dump(out, open(ROOT + "/data/sealing_words.json", "w"), indent=1, ensure_ascii=False)
