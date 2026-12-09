"""Plan P3 with fine semantic fields. The coarse test (co/language_hyp.py) gives Linear A terms only 'transaction',
'religious' or 'place'. Here each Linear A word with a published meaning (data/literature_readings.json, secure or
perhaps; proposed readings of a meaning, not of a kind) gets the Linear B field that meaning falls in, so a candidate
language must match form and specific meaning. Fields and terms fixed below before running. Same score and null as
co/language_test.py (fields shuffled among the terms, 10,000). Power is low at this size (about 20 terms: Linear B
against Greek reaches p < 0.05 in about a third of random 20-term subsets). Writes data/language_fine.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, sys
sys.path.insert(0, ROOT + "/analysis/co")
import language_test as LT, language_hyp as LH
PLACE = r"\b(city|town|village|mountain|place|land|river|country)\b"
TERMS = {   # word: field (LT.KEYS names, or 'place'); from published readings, fixed 9 Dec before the run
 "KU-RO": "total, so much", "PO-TO-KU-RO": "total, so much", "DA-I": "total, so much", "KU-RA": "total, so much",
 "KI-RO": "owed, not delivered", "U-MI-NA-SI": "owed, not delivered", "KA-I-RO": "owed, not delivered", "KI-RA": "owed, not delivered",
 "A-DU": "delivery, payment, allocation", "A-TA-I-*301-WA-JA": "delivery, payment, allocation", "JA-SA-SA-RA-ME": "delivery, payment, allocation",
 "DU-PU₂-RE": "official, rank, community", "DI-NA-U": "official, rank, community", "MA-I-MI": "age or status group",
 "MA-RU": "commodity, material", "KI-KI-NA": "commodity, material",
 "A-DI-KI-TE": "place", "A-DI-KI-TE-TE": "place", "JA-DI-KI-TU": "place", "I-DA": "place", "PA-I-TO": "place", "SU-KI-RI-TA": "place", "SE-TO-I-JA": "place",
 "TU-RU-SA": "place", "KU-PA-RI": "place", "PA-SE-JA": "place", "RI-KA-TA": "place",
}
if __name__ == "__main__":
    LT.KEYS["place"] = PLACE
    LT.KEYS["commodity, material"] = LT.KEYS["commodity, material"].replace("|red)", "|red|fig|figs|fleece|hair)")
    lists = [("Greek (Dodson)", LT.greek_index(), 5408), ("Hebrew (Strong)",) + LH.hebrew_index(), ("Akkadian (Oracc)",) + LH.akkadian_index(),
             ("Hittite (Wiktionary)",) + LH.kaikki_index("Hittite"), ("Hittite (HPM glossed texts)",) + LH.hittite_hpm_index(), ("Ugaritic (Wiktionary)",) + LH.kaikki_index("Ugaritic"),
             ("Luwian, Lycian, Lydian, Palaic (eDiAna)",) + LH.ediana_index(), ("Cuneiform Luwian (Melchert CLL 1993)",) + LH.cll_index()] + [(LH.NAMES[c],) + LH.tsv_index(c) for c in ("xhu", "ett", "elx", "sem-pro")]
    T = {w.replace("₂", "₂"): f for w, f in TERMS.items()}
    out = dict(terms=len(T), fields=sorted(set(T.values())), languages={})
    for name, I, n in lists:
        if I is None: out["languages"][name] = "list not available"; continue
        r = LT.run(T, I); out["languages"][name] = dict(glossed_entries=n, **r)
        print(f"{name:42s} n={n:6d} form matches {r['with_a_form_match']:2d}  meaning fits {r['meaning_fits']}  shuffled {r['shuffled_mean']:.2f}  p {r['p']:.3f}  {r['examples'][:3]}")
    json.dump(out, open(ROOT + "/data/language_fine.json", "w"), indent=1, ensure_ascii=False)
