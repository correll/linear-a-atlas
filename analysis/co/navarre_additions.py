"""Owner 09:43 local: 'try to pull in the lacking records from Navarre'. Builds data/navarre_additions.json from the
Navarre-AI/linear-a corpus (Matt Navarre, CC BY 4.0; SigLA-derived records CC BY-NC-SA 4.0, Salgarella and Castellan;
compatible with this repository's CC BY-NC-SA data licence; credit both): every Navarre record our corpus lacks,
minus duplicates of joins we hold under another id (Z46 rule), with words in OUR transliteration (Z46 sign map; words
with an unmapped sign kept as None-free lists only) and the sign stream in order (syllabograms grouped into words by
SigLA's word list; logograms and fractions as their GORILA numbers, with our names where the map knows them).
SigLA's sign lists carry no numerals, so these records add words and goods signs, not arithmetic."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re
import aegean
sys.path.insert(0, ROOT + "/analysis/co"); from navarre import records
src = open(ROOT + "/analysis/co/z46_sigla_map.py").read().split('out = {"sign_names_mapped"')[0]; g = {"__name__": "z46"}; exec(compile(src, "z46", "exec"), g)
MAP, conv, clean, O = g["MAP"], g["conv"], g["clean"], g["O"]
ours = {k: {t.text for t in O[k].tokens if t.kind.value == "word"} for k in O}
LOG = {"AB120": "GRA", "AB131": "VIN", "AB122": "OLE", "AB30": "NI", "AB100": "VIR", "AB21": "*21", "AB22": "*22", "AB23": "*23", "AB85": "*85",
       "AB54": "TELA", "A301": "*301", "A304": "*304", "AB118": "*118", "AB164": "*164", "AB188": "*188"}
def nid(x): x = x.replace("(?)", ""); m = re.match(r"([A-Z]+[A-Za-z]*?)(\d+)", x); return (m.group(1), m.group(2)) if m else (x, "")
N = records(); out = {}
for k, r in N.items():
    if k in O: continue
    ws = [conv(w) for w in r.get("words") or [] if clean(w)]
    wset = {w for w in ws if w}
    if wset and any(nid(k2) == nid(k) and len(wset & ours[k2]) >= max(1, len(wset) / 2) for k2 in O): continue
    stream = []; sw = [w for w in (r.get("words") or [])]; S = r.get("signs") or []; i = 0
    for w in sw:
        n = len(w.split("-")) if w and not re.fullmatch(r"A\d+|\*\d+", w) else 1
        # advance over non-syllabic signs first
        while i < len(S) and S[i]["role"] in ("logogram", "fraction", "erasure"):
            s = S[i]; stream.append({"kind": "numeral" if s["role"] == "fraction" else "logogram", "text": LOG.get(s["type"], s["type"])}) if s["role"] != "erasure" else None; i += 1
        cw = conv(w) if clean(w) else None
        stream.append({"kind": "word", "text": cw or w.upper()}); i += n
    while i < len(S):
        s = S[i]
        if s["role"] in ("logogram", "fraction"): stream.append({"kind": "numeral" if s["role"] == "fraction" else "logogram", "text": LOG.get(s["type"], s["type"])})
        i += 1
    if not stream: continue
    out[k] = dict(navarre_id=r.get("id"), sources=r.get("sources"), site=r.get("site") or None, support=(r.get("type") or "unknown").replace("_", " ").capitalize(),
                  period=r.get("period") or None, scribe=r.get("scribe") or None, findspot=r.get("findspot") or None, parent_object=r.get("parent_object"),
                  tokens=stream, credit="Navarre-AI/linear-a (M. Navarre, CC BY 4.0)" + ("; SigLA (E. Salgarella and S. Castellan, CC BY-NC-SA 4.0)" if "sigla" in (r.get("sources") or []) else ""))
json.dump(out, open(ROOT + "/data/navarre_additions.json", "w"), indent=1, ensure_ascii=False)
print(len(out), "records added;", sum(1 for v in out.values() if any(t["kind"] == "word" for t in v["tokens"])), "with words")
