"""Goods recorded in each site's Linear A documents set beside what archaeology has found there
(data/site_context.json). Counts documents (sides merged) that mention each class of goods, from the commodity signs
in data/objects.json ('logograms'). Writes data/site_life.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections
CLASS = [("grain", r"^GRA"), ("oil", r"^OLE"), ("olives", r"^OLIV"), ("wine", r"^VIN"), ("figs", r"^(NI|FIC)"), ("cyperus", r"^CYP"),
         ("people", r"^(VIR|MUL|\*86|\*307|\*318)"), ("livestock", r"^(OVIS|CAP|SUS|BOS)"), ("cloth", r"^TELA"), ("wool", r"^(MA\+RU|\*559|\*560|A559|A560|LANA)"),
         ("talent / metal", r"^\*118"), ("vessels", r"^(\*4\d\d|VAS)"), ("spice", r"^AROM"), ("*304 (unidentified)", r"^\*304"), ("*308 (unidentified)", r"^\*308")]
def classes(lg):
    out = set()
    for t in lg.split():
        for name, pat in CLASS:
            if re.match(pat, t): out.add(name)
    return out
if __name__ == "__main__":
    O = json.load(open(ROOT + "/data/objects.json")); CTX = json.load(open(ROOT + "/data/site_context.json"))
    docs = collections.defaultdict(set); site = {}
    for o in O:
        d = re.sub(r"[a-e]$", "", o["id"]); site[d] = o["site"]; docs[d] |= classes(o.get("logograms") or "")
    per = collections.defaultdict(collections.Counter); ndoc = collections.Counter()
    for d, cs in docs.items():
        if cs: ndoc[site[d]] += 1
        for c in cs: per[site[d]][c] += 1
    out = {}
    for s in sorted(per, key=lambda s: -ndoc[s]):
        ctx = CTX.get(s, {})
        out[s] = dict(documents_with_goods=ndoc[s], goods={k: v for k, v in per[s].most_common()}, production_evidence=ctx.get("production", []),
                      finds=ctx.get("finds", []), cult=ctx.get("cult", []))
    json.dump(out, open(ROOT + "/data/site_life.json", "w"), indent=1, ensure_ascii=False)
    for s, x in out.items():
        if x["documents_with_goods"] >= 3: print(f"{s:15s} {x['documents_with_goods']:4d} docs | {dict(list(x['goods'].items())[:8])} | archaeology: {x['production_evidence']}")
