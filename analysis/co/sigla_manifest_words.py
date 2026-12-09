"""Words of every SigLA document, rebuilt from the sign-by-sign records of the SigLA database (Salgarella and
Castellan, sigla.phis.me; scraped 9 Dec 2026 into the library, outside the repo). SigLA marks each syllabogram
'even' or 'odd' by the parity of the word it belongs to, so a change of parity, or any non-syllabic sign
(logogram, fraction, transaction sign, erasure, divider), ends a word. Sign names are put in our spelling
(ka -> KA, 'ra 2' -> RA2, qif -> QI, unread -> *?). Faces of one object (HT 117a, HT 117b) are joined in order.
Known-answer check: for objects whose SigLA reading we already hold (data/objects.json sigla_reading, from the SigLA
export), the rebuilt words are compared with that reading. Writes data/sigla_words.json {object id: reading}."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, glob, re, collections
LIB = _os.environ.get("LA_LIB") or _os.path.expanduser("~/Downloads/linear-a-papers")
SPECIAL = {"qif": "QI", "[?]": "*?", "[unclassified]": "*?", "*22f": "CAP", "*100": "VIR", "*123": "AROM", "*164a": "*164",
           "*131a": "VIN", "*131b": "VIN", "*131c": "VIN", "ib": "I"}
def sign(lab):
    v = re.sub(r"^#\d+:\s*", "", lab).strip()
    if v in SPECIAL: return SPECIAL[v]
    v = re.sub(r"^([a-z]+) (\d)$", r"\1\2", v)
    v = re.sub(r"^A(\d{3})[abc]?$", r"*\1", v)
    return v.upper()
def doc_words(entries):
    words, cur, par = [], [], None
    for e in sorted(entries, key=lambda e: e["occ"]):
        c = e["cls"]
        if "syllabogram" in c:
            p = c.split()[-1]
            if cur and p != par: words.append(cur); cur = []
            cur.append(sign(e["label"])); par = p
        else:
            if cur: words.append(cur); cur = []
            par = None
            if "transaction" in c: words.append([sign(e["label"]).replace("AB04", "TE")])
    if cur: words.append(cur)
    return ["-".join(w) for w in words]
def build():
    M = [e for f in sorted(glob.glob(LIB + "/sigla/sigla/manifest_part*.json")) for e in json.load(open(f)) if "occ" in e]
    by = collections.defaultdict(list)
    seen = set()
    for e in M:                                      # the scrape saved some documents twice: one record per (doc, occ)
        if (e["doc"], e["occ"]) not in seen: seen.add((e["doc"], e["occ"])); by[e["doc"]].append(e)
    ids = {o["id"] for o in json.load(open(ROOT + "/data/objects.json"))}
    out, unmatched = {}, []
    for doc in sorted(by):
        k = doc.replace(" ", "")
        k = re.sub(r"[\u03b1-\u03c9]$", "", k)
        cands = [k, k[:-1] + k[-1].lower(), re.sub(r"(\d)a$", r"\1r", k), re.sub(r"(\d)b$", r"\1v", k)]
        if re.search(r"\d[a-eA-E]$", k): cands.append(k[:-1])
        cands += [re.sub(r"(\d)([A-Za-z]+)$", lambda m: m.group(1) + m.group(2).lower(), k), k + "(?)"]
        m = re.match(r"^([A-Z]+)(\d+)([a-z]?)$", k)
        if m: cands += [i for i in ids if re.match("^" + m.group(1) + m.group(2) + r"\+\d+" + m.group(3) + "$", i)]
        oid = next((c for c in cands if c in ids), None)
        if not oid: unmatched.append(doc); continue
        out.setdefault(oid, []).extend(doc_words(by[doc]))
    return {k: " ".join(v) for k, v in out.items()}, unmatched
if __name__ == "__main__":
    import sys; sys.path.insert(0, ROOT + "/analysis/co")
    from sigla_check import words as wnorm
    R, un = build()
    O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
    C = collections.Counter(); bad = []
    for k, r in R.items():
        s = O[k].get("sigla_reading")
        if not s: C["objects with no SigLA reading so far"] += 1; continue
        a, b = sorted(wnorm(r)), sorted(wnorm(s)); C["known-answer objects"] += 1
        if a == b: C["rebuilt = export"] += 1
        else:
            C["rebuilt differs"] += 1; bad.append((k, [w for w in a if w not in b], [w for w in b if w not in a]))
    ja = sum(len(set(wnorm(R[k])) & set(wnorm(O[k]["sigla_reading"]))) for k in R if O[k].get("sigla_reading"))
    jb = sum(len(set(wnorm(O[k]["sigla_reading"]))) for k in R if O[k].get("sigla_reading"))
    C["export words recovered"] = f"{ja}/{jb}"
    print(dict(C), "unmatched SigLA docs", len(un), un[:15])
    for b in bad[:25]: print("  ", b)
    json.dump(dict(source="SigLA (Salgarella and Castellan), sign records, rebuilt word division by parity", objects=R,
                   unmatched_sigla_documents=un, known_answer=dict(C)), open(ROOT + "/data/sigla_words.json", "w"), indent=1, ensure_ascii=False)
