"""Compare our corpus words with SigLA's reading of the same object (Salgarella and Castellan; field sigla_reading in
data/objects.json; for objects without one, the words rebuilt from SigLA sign records in data/sigla_words.json). SigLA writes *56 for PA3, *79 for ZU, QI for *21F, and *? for an unread sign; these are normalised
first. Words containing an unread sign are compared only on their readable part. Differences in word division are
recognised when the joined signs agree. Writes data/sigla_check.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections
def norm(w):
    w = w.replace("₂", "2").replace("₃", "3").replace("*21F", "QI").replace("*28B", "*28B")
    return "-".join({"PA3": "*56", "ZU": "*79"}.get(s, s) for s in w.split("-"))
def words(s): return [norm(w) for w in (s or "").split() if "-" in w and "[" not in w and "?" not in w.replace("*?", "")]
if __name__ == "__main__":
    O = json.load(open(ROOT + "/data/objects.json")); out = {}; C = collections.Counter()
    try: SW = json.load(open(ROOT + "/data/sigla_words.json"))["objects"]    # words rebuilt from SigLA's sign records
    except FileNotFoundError: SW = {}
    for o in O:
        rebuilt = not o.get("sigla_reading") and o["id"] in SW
        if rebuilt: o = dict(o, sigla_reading=SW[o["id"]]); C["compared via rebuilt SigLA words"] += 1
        if not o.get("sigla_reading"): continue
        ours = [w for w in words(o.get("words")) if "+" not in w and "VS" not in w]
        sig = words(o["sigla_reading"])
        if not ours and not sig: continue
        sig_clear = [w for w in sig if "*?" not in w]; sig_part = [w for w in sig if "*?" in w]
        js = "-" + "-".join(sig) + "-"
        diff = []
        for w in ours:
            if w in sig: continue
            if "-" + w + "-" in js: C["word division differs"] += 1; continue           # SigLA joins it with a neighbour
            pat = re.compile("^" + "-".join("(?:" + re.escape(s) + r"|\*\?)" for s in w.split("-")) + "$")
            if any(pat.match(x) for x in sig_part): C["SigLA leaves a sign unread"] += 1; continue
            diff.append(w)
        extra = [w for w in sig_clear if w not in ours and ("-" + w + "-") not in ("-" + "-".join(ours) + "-")]
        out[o["id"]] = dict(ours_not_in_sigla=diff, sigla_not_in_ours=extra, **({"from_sign_records": True} if rebuilt else {}))
        C["objects compared"] += 1; C["objects agreeing" if not diff and not extra else "objects with a reading difference"] += 1
    json.dump(out, open(ROOT + "/data/sigla_check.json", "w"), indent=1, ensure_ascii=False)
    print(dict(C))
    for k, v in out.items():
        if v["ours_not_in_sigla"] or v["sigla_not_in_ours"]: print(" ", k, v["ours_not_in_sigla"], "| SigLA:", v["sigla_not_in_ours"])
