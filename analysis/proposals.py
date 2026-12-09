"""Published vocabulary proposals for Linear A, one row per (word, proposal), for the test bench (owner's to-do A).
Glosses are paraphrased in a few words; no text is quoted. 'cat' is the checkable prediction used by vocab_bench.py
(total, transaction, heading, person, recipient, formula, goods:X, place:lat,lon); 'untestable' rows record proposals
the bench cannot check (a vessel word written on its own vessel sign, a place with no known location, a verb outside
the formula). 'basis': internal (inferred from Linear A context, so the bench only checks consistency), external (from
another language or a Linear B match), findspot (formula words: the prediction is the findspot).
Sources: Younger's online Linear A Lexicon (2008-2022, read 8 Dec 2026 via a summary of its entries), Gordon 1957 and
1966/1975, S. Davis 1959, Pope 1958, Uchitel 2007, Facchetti 1999, Valerio 2007/2008, Davis 2014/2026, Salgarella 2025,
Schrijver 2014, Finkelberg 1990, Neumann 1960, Thomas 2020. Writes data/proposals.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json
PL = {"Tylissos": (35.299, 25.019), "Ida": (35.21, 24.77), "Dikte": "35.162,25.445;35.198,26.258", "Sybrita": (35.25, 24.63),
      "Phaistos": (35.051, 24.814), "Inatos": (34.99, 25.29), "Syme": (35.04, 25.49), "Riruma": (35.37, 24.47), "Lyktos": (35.205, 25.37)}
def place(n): v = PL[n]; return "place:" + (v if isinstance(v, str) else "%s,%s" % v)
Y = "Younger, Linear A Lexicon (online, 2008-2022)"
R = []
def add(words, cat, gloss, source, basis):
    for w in words.split(): R.append(dict(word=w, cat=cat, gloss=gloss, source=source, basis=basis))
# --- Younger's lexicon: names compared with Linear B names (external: a Linear B match)
add("DA-I-PI-TA DI-DE-RU KI-DA-RO KU-PA₃-NU KU-PA₃-NA-TU KU-KU-DA-RA KU-RU-KU PA-RA-NE PA-JA-RE QA-RA₂-WA QA-QA-RU QE-KU-RE "
    "SA-MA-RO SI-KI-RA SI-MI-TA TA-NA-TI TE-JA-RE WA-DU-NI-MI WI-RA-RE-MI-TE QA-SA-RA-KU RI-RU-MA-TI", "person", "personal name (matches a Linear B name)", Y, "external")
# transaction terms, totals and headings (internal: from position in the accounts)
add("KU-RO", "total", "total", Y, "internal"); add("PO-TO-KU-RO", "total", "grand total", Y, "internal"); add("DA-I", "total", "possibly a total", Y, "internal")
add("A-KA-RA DA-DU-MA-TA KI-RA KI-RE-ZA KI-RI-SI KI-RO KI-RU KO-RU QE-DE-MI-NU DA-MI-NU", "transaction", "possible transaction term", Y, "internal")
add("A-KA-RU KI-RI-TA₂ MA-SI-DU SI-DA-TE TI-TI-KU JE-DI U-*34-SI U-MI-NA-SI", "heading", "word that heads a record", Y, "internal")
# places with a known location (external: a later place name)
for w, p in (("A-DI-KI-TE", "Dikte"), ("JA-DI-KI-TU", "Dikte"), ("A-TU-RI-SI-TI", "Tylissos"), ("TU-RU-SA", "Tylissos"), ("I-DA", "Ida"), ("I-DA-MI", "Ida"),
             ("SU-KI-RI-TA", "Sybrita"), ("PA-I-TO", "Phaistos"), ("I-NA-TA-I-ZU-DI-SI-KA", "Inatos"), ("WI-JA-SU-MA-TI-TI", "Syme")):
    add(w, place(p), "names " + p, Y, "external")
add("SE-TO-I-JA E-KA KU-PA-RI I-ZU-RI-NI-TA DI-NA-U KI-TA-NI-TE", "untestable", "place name, location unknown", Y, "external")
# libation-formula words (findspot)
add("A-TA-I-*301-WA-JA A-TA-I-*301-WA-E A-TA-I-*301-DE-KA JA-TA-I-*301-U-JA TA-NA-I-*301-TI TA-NA-I-*301-U-TI-NU TA-NA-RA-TE-U-TI-NU "
    "A-DI-KI-TE-TE-DU-PU₂-RE I-DA-A I-NA-JA-PA-QA I-PI-NA-MA I-PI-NA-MI-NA JA-SA-SA-RA-ME SI-RU-TE U-NA-KA-NA-SI U-NA-RU-KA-NA-TI "
    "PA₃-NI-WI A-KO-A-NE PI-TE-RI TU-ME-I O-SU-QA-RE JA-I-NWA-ZA", "formula", "word of the libation formula", Y, "findspot")
add("KI-KI-NA", "goods:NI|FIC", "figs", Y, "internal"); add("SA-SA-ME", "goods:SA|*415", "sesame (Linear B sa-sa-ma)", Y, "external")
add("KU-MI-NA-QE", "untestable", "compared with Linear B ku-mi-no (cumin); no cumin sign in Linear A", Y, "external")
# --- other authors
add("KU-RO", "total", "'all' (Semitic kull)", "Gordon 1957, 1966", "external")
add("KA-PA", "total", "'all', a total", "Gordon 1957; Pope 1958", "external")
add("KU-NI-SU", "goods:GRA", "emmer (Akkadian kunasu)", "Gordon 1966; Pope", "external")
add("MU-RU", "transaction", "issued (Akkadian)", "Gordon 1957", "external")
add("KI-RO", "transaction", "withheld, owed", "Gordon 1957", "external")
add("A-RA-NA-RE NE-TU-RI-RE", "person", "personal name (Egyptian-style)", "Gordon 1966", "external")
add("DA-WE-DA", "person", "personal name (West Semitic)", "Gordon 1966", "external")
add("SU-PU KA-RO-PA₃ QA-PA₃ SU-PA₃-RA PA-TA-QE", "untestable", "vessel names (Semitic), written on their vessel signs", "Gordon 1957, 1966", "external")
add("DA-ME U-TI QE-RA₂-U", "goods:GRA", "kinds of grain (Akkadian/West Semitic)", "S. Davis 1959", "external")
add("SA-SA-ME", "goods:SA|*415", "sesame", "S. Davis 1959; Facchetti 1999", "external")
add("A-DU", "recipient", "bakers", "Pope 1958", "external")
add("A-DU", "transaction", "assessment", "Younger 2024; Salgarella 2025", "internal")
add("DI-NA-U", "recipient", "a rank (decurion)", "Uchitel 2007", "external")
add("MA-I-MI", "recipient", "grown-ups, an age group", "Uchitel 2007; Finkelberg 1990", "external")
add("SA-RA₂", "recipient", "a class of people receiving rations", "Schrijver 2014", "external")
add("KI-RO", "person", "supervisor", "Facchetti 1999", "external")
add("A-SA-SA-RA-ME", "formula", "a goddess, or homage", "Evans 1921; Facchetti 1999", "findspot")
add("A-DI-KI-TE-TE-DU-PU₂-RE", "formula", "Diktaian master", "Valerio 2008", "findspot")
add("RI-RU-MA", place("Riruma"), "names a place (Rhithymna?)", "Valerio 2007", "external")
add("DU-PU₂-RE", "formula", "lord, master", "Davis 2026", "findspot")
add("A-SI-JA-KA", "heading", "a heading word", "Salgarella 2025", "internal")
add("JA-TI", "formula", "an offering", "Salgarella 2025", "findspot")
add("KU-RA", "total", "total (variant of KU-RO?)", "Younger 2024; Salgarella 2025", "internal")
add("KA-I-RO", "transaction", "balance", "Younger 2024; Salgarella 2025", "internal")
add("U-MI-NA-SI", "transaction", "owed", "Younger 2024; Salgarella 2025", "internal")
add("I-PI-NA-MA SI-RU-TE U-NA-KA-NA-SI JA-SA-SA-RA-ME", "formula", "formula slots (head noun, qualifier, verb, object)", "Thomas 2020", "findspot")
add("KI-KI-NA", "goods:NI|FIC", "sycamore figs", "Neumann 1960", "external")
# --- added 9 Dec from the published-readings layer (co/literature_readings.py), same categories
DV = "Davis and Valério 2020"; SE = "Salgarella 2024 (Element), HT 28"
add("MA-KA-RI-TE *21F-TU-NE SA-TA", "heading", "heading or subheading word, not a personal name", DV, "internal")
add("DA-RI-DA PA₃-NI DA-SI-*118 KU-ZU-NI", "recipient", "a recurring 'entity' of the accounts (person, group, workshop or building)", DV, "internal")
add("A-DI-KI-TE-TE", place("Dikte"), "of Dikte", "Valério 2008; Davis 2014; Salgarella 2025", "external")
add("SU-KI-RI-TE-I-JA", place("Sybrita"), "of Sybrita (adjective)", "Salgarella 2025", "external")
add("RI-KA-TA", place("Lyktos"), "Lyktos (Egyptian Kom el-Hetan list)", "Davis 2026", "external")
add("PA-SE-JA KU-PA₃-RI-JA PA-SA-RI-JA DA-KU-SE-NE-TI", "untestable", "place name or place adjective, location unknown", "Younger; Salgarella 2025", "external")
add("A-DA-RA", "person", "compared with a Linear B man's name", "Davis 2026", "external")
add("I-TA-JA", "person", "woman's name (also Linear B i-ta-ja)", SE + "; Davis 2026", "external")
add("JA-*21F A-RU-DA-RA PU-RA₂ WI-DI-NA", "person", "woman's name", SE, "internal")
add("A-RI-NI-TA", "person", "a name shared by Haghia Triada and Zakros", "Davis 2026", "internal")
add("MA-RU-ME KI-MA-RU", "untestable", "the wool monogram MA+RU with a sign beside it, not a word", "Younger; Salgarella 2024", "external")
seen = set(); out = []
for r in R:
    k = (r["word"], r["cat"], r["source"])
    if k not in seen: seen.add(k); out.append(r)
json.dump(out, open(ROOT + "/data/proposals.json", "w"), indent=1, ensure_ascii=False)
print(len(out), "proposals;", len({r['word'] for r in out}), "words;", sum(r["cat"] == "untestable" for r in out), "untestable")
