"""Writes paper/listing_update.tex: the record format of a new object and an excerpt of the report of
analysis/add_artifact.py, both taken from the stored example (analysis/artifact/example_HT88.json,
data/artifact_updates/HT88.json). No number is typed here."""
import json, os
R = os.environ.get("ATLAS_ROOT", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
def asc(s): return s.replace("₃", "3").replace("₂", "2").replace("\U00010101", "|")
rec = json.load(open(os.path.join(R, "analysis", "artifact", "example_HT88.json")))[0]
rep = json.load(open(os.path.join(R, "data", "artifact_updates", "HT88.json")))
L = ["\\begin{figure}[t]\\footnotesize", "\\begin{verbatim}", "record (new.json)", "{"]
for k in ("id", "site", "support", "scribe", "findspot", "period"): L.append(f'  "{k}": "{asc(str(rec.get(k)))}",')
toks = rec["tokens"]; L.append('  "tokens": [' + ", ".join(f'["{asc(t[0])}", "{t[1]}", {t[2]}]' for t in toks[:3]) + ",")
L.append("             " + ", ".join(f'["{asc(t[0])}", "{t[1]}", {t[2]}]' for t in toks[3:5]) + ", ...]"); L.append(f"             ({len(toks)} tokens, each: text, kind, line)")
L += ["}", "", "report"]
a, b = rep["summary_before"], rep["summary_after"]
for grp in ((("word_types", "word types"), ("something_at_80", "at 80%+")), (("two_or_more_factors", "on two or more clues"), ("conflicts", "conflicts"))): L.append("  " + "; ".join(f"{n} {a[k]} -> {b[k]}" for k, n in grp))
L.append(f"  evidence {rep['bits_before']} -> {rep['bits_after']} bits; {rep['words_moved']} words moved")
f = lambda x: "none" if not x else f"{x['label'] or 'open'} {x['p']:.2f}"
d = rep["documents"][0]; _why = {m["word"]: m["why"] for m in rep["moved"]}; L.append("  why they moved: " + ", ".join(f"{k} {v}" for k, v in sorted(rep["why"].items())))
for w in d["words"]: L.append((f"    {asc(w['word']):<14} {f(w['before']):<18} -> {f(w['after']):<18}" + (f"[{_why[w['word']]}]" if w["word"] in _why else "")).rstrip())
_on = {w["word"] for w in d["words"]}; m = next(x for x in rep["moved"] if x["word"] in _on and x["word"] in rep["newly_at_80"] and {"list", "unit list"} <= {c.split(":")[0] for c in x["clues_gained"]}); L.append(f"  clues gained by {asc(m['word'])}:"); L += ["    " + c for c in m["clues_gained"]]
q = rep["questions"]["hands keep to their goods, Haghia Triada"]; L.append(f"  hands and goods, Haghia Triada: {q['before']['value']:.3f} ({q['before']['n']} tablets) -> {q['after']['value']:.3f} ({q['after']['n']})"); L.append(f"    result stands: {q['after']['result']}"); assert not q["result_changes"]
q = rep["questions"]["findspots keep to their goods, Haghia Triada"]; L.append(f"  findspots and goods, Haghia Triada: {q['before']['value']:.3f} ({q['before']['n']} tablets) -> {q['after']['value']:.3f} ({q['after']['n']})"); L.append(f"    result stands: {q['after']['result']}"); assert not q["result_changes"]
L.append("  round trip (added back = ledger now): " + ("exact" if rep["round_trip_exact"] else "DIFFERS"))
L += ["\\end{verbatim}", "\\caption{\\textbf{A record and its report.} Above: the record of an inscribed object as the tool reads it (HT~88, abridged). Below: the report after the object is added: the totals of the ledger, each word on the object with its class and probability before and after and, in brackets, the clue that moved it, and the clues one of its words gained.}\\label{fig:listing}", "\\end{figure}"]
open(os.path.join(R, "paper", "listing_update.tex"), "w").write("\n".join(L) + "\n"); print("wrote paper/listing_update.tex,", len(L), "lines")
