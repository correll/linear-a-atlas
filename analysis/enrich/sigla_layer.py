"""SigLA layer: measured dimensions (cm) and SigLA's own word readings, compared with the GORILA-based corpus."""
import aegean, json, re, collections
S = list(aegean.load("sigla"))
O = {o["id"]: o for o in json.load(open("out/objects.json"))}
out = {}
diff_rows = []
for d in S:
    k = d.id.replace(" ", "")
    m = re.search(r"\(([\d.]+)×([\d.]+)(?:×([\d.]+))? ?cm\)", d.meta.name)
    rec = {}
    if m:
        rec["w_cm"], rec["h_cm"] = float(m.group(1)), float(m.group(2))
        if m.group(3): rec["t_cm"] = float(m.group(3))
    sw = [t.text for t in d.tokens if t.kind.value == "word"]
    rec["sigla_words"] = " ".join(sw)
    out[k] = rec
    if k in O:
        a = set(w for w in (O[k]["words"] or "").split() if len(w.split("-")) >= 2)
        b = set(w for w in sw if len(w.split("-")) >= 2 and "?" not in w)
        if a != b and (a or b):
            diff_rows.append({"id": k, "site": O[k]["site"], "corpus_only": " ".join(sorted(a - b)), "sigla_only": " ".join(sorted(b - a))})
json.dump(out, open("enrich/sigla_layer.json", "w"), ensure_ascii=False)
json.dump(diff_rows, open("out/reading_diffs.json", "w"), ensure_ascii=False, indent=0)
both = sum(1 for k in out if k in O)
print("sigla docs", len(out), "matched", both, "with dims", sum(1 for k in out if "h_cm" in out[k] and k in O), "reading differences", len(diff_rows))
for r in diff_rows[:25]: print(r)
