"""Documents that SigLA (Salgarella and Castellan, sigla.phis.me; CC BY-NC-SA 4.0) has added or holds but our corpus
lacks, read from SigLA's document pages on 9 Dec 2026 (a local copy of the pages stays outside the repository:
../linear-a-papers/sigla/sigla_new_docs.json). Parsed into data/sigla_web.json (sign list, word sequences, support,
size, period). New documents are appended to data/objects.json with source 'SigLA'; existing objects without a SigLA
reading get one. Idempotent; called by analysis/build_site_data.py."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import json, re
SRC = _os.path.join(_os.path.dirname(ROOT), "linear-a-papers", "sigla", "sigla_new_docs.json")
SITES = {"THE": "Thera", "PE": "Petras", "KH": "Khania", "SA": "Samothrace", "PK": "Palaikastro", "KN": "Knossos", "MY": "Mycenae", "GO": "Gournia",
         "HT": "Haghia Triada", "KE": "Kea", "PYR": "Pyrgos", "PH": "Phaistos"}
NEW = {"THE 7a": "THE7a", "THE 7b": "THE7b", "THE 8": "THE8", "THE 9": "THE9", "THE 10": "THE10", "THE 11": "THE11", "THE 12": "THE12",
       "SA We 3": "SAMWe3", "PK Wy 22": "PKWy22", "KN Wc <24a>": "KNWc<24>a", "KN Wc <24b>": "KNWc<24>b", "KN Wc <25>": "KNWc<25>"}
GROUP = {"Tablet": "Administrative clay", "Roundel": "Sealing devices", "Nodule": "Sealing devices", "Sealing": "Sealing devices"}
def parse(sid, rec):
    p = rec.get("page", ""); w = rec.get("words", "")
    m = re.search(r"(Tablet|Roundel|Nodule|Sealing|Vessel|Pithos|Clay vessel|Stone vessel|Label|Bar|Lame|Other|[A-Z][a-z]+) found at (.+?) \(([\d.]+ cm × [\d.]+ cm(?: × [\d.]+ cm)?)\)Period: ?(.*?)(?:Link|\n|$)", p)
    signs = re.findall(r"#\d+: (.+?)(Syllabogram|Logogram|Fraction|Numeral|Punctuation|Unknown)", p)
    seqs = re.findall(r"Sequence #\d+: (\S+)", w)
    return dict(sigla_id=sid, support=m.group(1) if m else None, size=m.group(3) if m else None, period=(m.group(4).strip() or None) if m else None,
                signs=[dict(value=v, kind=k) for v, k in signs], words=[s.upper().strip("[]") for s in seqs if "?" not in s and "unclassified" not in s.lower()])
def apply(objs):
    if not _os.path.exists(SRC): return 0
    D = json.load(open(SRC)); P = {sid: parse(sid, r) for sid, r in D.items()}
    json.dump(P, open(ROOT + "/data/sigla_web.json", "w"), indent=1, ensure_ascii=False)
    have = {o["id"]: o for o in objs}; added = 0
    for sid, oid in NEW.items():
        if sid not in P or (oid in have and have[oid].get("source") != "SigLA (web, 2026)"): continue
        if oid in have: objs.remove(have[oid])
        r = P[sid]; pre = re.match(r"[A-Z]+", sid).group(0)
        words = " ".join(w for w in r["words"] if "-" in w)
        logos = " ".join(s["value"] for s in r["signs"] if s["kind"] == "Logogram")
        objs.append(dict(id=oid, site=SITES.get(pre, pre), object=r["support"] or "", group=GROUP.get(r["support"] or "", "Administrative clay" if (r["support"] or "") == "Tablet" else "Other"),
                         period=(r["period"] or "").replace(" ", ""), words=words, logograms=logos,
                         reading=" ".join(s["value"] for s in r["signs"]), sigla_reading=words, source="SigLA (web, 2026)", size=r["size"]))
        added += 1
    for sid, r in P.items():
        oid = re.sub(r"\s", "", sid).replace("+frr", "")
        o = have.get(oid) or have.get(re.sub(r"[ab]$", "", oid))
        if o is not None and not o.get("sigla_reading") and r["words"]: o["sigla_reading"] = " ".join(r["words"])
    return added
if __name__ == "__main__":
    p = ROOT + "/data/objects.json"; objs = json.load(open(p)); n = apply(objs)
    json.dump(objs, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
    P = json.load(open(ROOT + "/data/sigla_web.json"))
    print(n, "documents added;", len(P), "SigLA pages parsed")
    for k in NEW: print(" ", k, P.get(k, {}).get("support"), P.get(k, {}).get("period"), [s["value"] for s in P.get(k, {}).get("signs", [])], P.get(k, {}).get("words"))
