"""Collect p-values stated in data/findings.json and apply Benjamini–Hochberg (5%). Run after findings change."""
import json, re
F = json.load(open("data/findings.json"))
rows = []
for f in F:
    for n in f.get("numbers", []):
        if n.get("kind") in ("control", "exploratory"):  # comparison runs and post-hoc leads are not corrected claims
            continue
        txt = f"{n.get('observed', '')} {n.get('control', '')}"
        SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
        for m in re.finditer(r"p\s*(?:=|<|≤)?\s*(0?\.\d+|1\.0|\d(?:\.\d+)?\s*×\s*10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)", txt):
            v = m.group(1)
            if "×" in v:
                a, e = v.split("×"); v = float(a) * 10 ** int(e.strip()[2:].translate(SUP))
            rows.append(dict(finding=f["id"], status=f["status"], label=n["label"], p=float(v)))
rows.sort(key=lambda r: r["p"]); m = len(rows)
for i, r in enumerate(rows, 1): r["bh_threshold"] = round(0.05 * i / m, 5)
k = max([i for i, r in enumerate(rows, 1) if r["p"] <= r["bh_threshold"]] or [0])
for i, r in enumerate(rows, 1): r["survives_bh"] = i <= k
json.dump(dict(n=m, survive=k, rows=rows), open("data/pvalues.json", "w"), ensure_ascii=False, indent=1)
print(m, "p-values;", k, "survive")
