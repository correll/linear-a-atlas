"""Plan P2, offering-text genre: words on offering objects sorted by how widely they occur. A dedication in the
cultures around the Aegean names some of: dedicant, verb of giving, the thing given, the deity, the place, a purpose.
A word found at 3+ sanctuaries cannot be a dedicant or a local place (core formula word: verb, thing given, shared
deity or epithet, purpose); a word on one object only may be anything. Prior work: Davis 2014, Thomas 2020, Facchetti
1999 reach the same division from the formula's order; here it is recorded as class evidence with counts.
Writes data/offering_classes.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re
import aegean
if __name__ == "__main__":
    O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}; occ = collections.defaultdict(list)
    for d in aegean.load("lineara"):
        if O.get(d.id, {}).get("group") != "Religious / votive": continue
        W = [t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text]; obj = re.sub(r"[a-e]$", "", d.id)
        for i, w in enumerate(W): occ[w].append((obj, d.meta.site, i))
    words = {}
    for w, v in occ.items():
        no = len({y[0] for y in v}); ns = len({y[1] for y in v})
        c = "core formula word (3+ sites)" if ns >= 3 else "two objects" if no >= 2 else "one object only"
        words[w] = dict(objects=no, sites=sorted({y[1] for y in v}), positions=[y[2] for y in v], spread=c,
                        cannot_be=["dedicant", "local place"] if ns >= 3 else [])
    out = dict(objects=len({y[0] for v in occ.values() for y in v}), word_types=len(words), by_spread=dict(collections.Counter(x["spread"] for x in words.values())),
               core=[w for w, x in words.items() if x["spread"].startswith("core")], words=words)
    print({k: v for k, v in out.items() if k != "words"})
    json.dump(out, open(ROOT + "/data/offering_classes.json", "w"), indent=1, ensure_ascii=False)
