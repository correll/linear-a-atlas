"""Published readings of Linear A words, cited word by word for the annotations. Paraphrased by hand from the
sources named; nothing is copied in bulk from any publication.
Strength:  secure    listed as securely identified in a recent synthesis (Salgarella 2025, after Schoep 2002 and
                     Younger's Linear A Lexicon)
           perhaps   listed there with 'perhaps'
           pair      the word, or its Greek-ending form, is a Linear B personal name (cited source)
           proposed  a specific meaning proposed by one study
Writes data/literature_readings.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections
S24E = "Salgarella 2024 (Element), HT 28 worked example"
S25 = "Salgarella 2025 (after Schoep 2002; Younger, Linear A Lexicon)"
CURATED = [
 ("KU-RO", "total", "transaction", "secure", S25), ("PO-TO-KU-RO", "grand total", "transaction", "secure", S25), ("DA-I", "total", "transaction", "secure", S25),
 ("KI-RO", "deficit, owed", "transaction", "secure", S25), ("A-DU", "assessment", "transaction", "secure", S25), ("KA-I-RO", "balance", "transaction", "secure", S25),
 ("KU-RA", "total", "transaction", "perhaps", S25), ("U-MI-NA-SI", "owed", "transaction", "perhaps", S25), ("KI-RA", "balance", "transaction", "perhaps", S25),
 ("KI-RO", "missing or absent (lists of people as attendance records)", "transaction", "proposed", "Davis and Valério 2020"),
 ("KI-KI-NA", "a kind of figs, of the sycamore (compared with a Cretan word in Hesychius)", "other", "proposed", "Neumann 1960, cited by Salgarella 2025"),
 ("DI-NA-U", "a supervisor of a work team; recurs inside lists of people as a counted subheading", "person", "proposed", "Uchitel, Listing by age and occupation in Minoan Linear A"),
 ("MA-KA-RI-TE", "a heading word, probably not a personal name", "transaction", "proposed", "Davis and Valério 2020"),
 ("*21F-TU-NE", "a heading word (qi-tu-ne), probably not a personal name", "transaction", "proposed", "Davis and Valério 2020"),
 ("SA-TA", "a subheading in a list of people", "transaction", "proposed", "Davis and Valério 2020"),
 ("DA-RI-DA", "one of the recurring 'entities' of Haghia Triada accounts (persons, groups, workshops or buildings)", "person", "proposed", "Davis and Valério 2020"),
 ("PA₃-NI", "one of the recurring 'entities' of Haghia Triada accounts", "person", "proposed", "Davis and Valério 2020"),
 ("DA-SI-*118", "one of the recurring 'entities' of Haghia Triada accounts", "person", "proposed", "Davis and Valério 2020"),
 ("KU-ZU-NI", "one of the recurring 'entities' of Haghia Triada accounts", "person", "proposed", "Davis and Valério 2020"),
 ("A-TA-I-*301-WA-JA", "the formula's verb, perhaps '(s/he) gives, dedicates'", "religious", "proposed", "Salgarella 2025, after Davis 2014 and Thomas 2020"),
 ("JA-SA-SA-RA-ME", "the formula's object, perhaps 'offering'", "religious", "proposed", "Salgarella 2025, after Davis 2014"),
 ("U-NA-KA-NA-SI", "perhaps a verb of request opening a dependent clause", "religious", "proposed", "Salgarella 2025, after Davis 2014"),
 ("JA-DI-KI-TU", "a form of the name of Dikte ('Diktaian'), with prefix JA-", "place", "proposed", "Valério 2008; Davis 2014"),
 ("A-DI-KI-TE-TE", "of Dikte", "place", "secure", "Valério 2008; Davis 2014; Salgarella 2025"), ("A-DI-KI-TE", "Dikte", "place", "secure", "Valério 2008; Salgarella 2025"),
 ("I-DA", "Mount Ida", "place", "secure", "Salgarella 2025"), ("TU-RU-SA", "Tylissos", "place", "perhaps", "Salgarella 2025"),
 ("PA-I-TO", "Phaistos", "place", "secure", "Salgarella 2025; Davis 2026"), ("SU-KI-RI-TA", "Sybrita", "place", "secure", "Salgarella 2025; Davis 2026"),
 ("SE-TO-I-JA", "Setaia", "place", "secure", "Davis 2026"), ("SU-KI-RI-TE-I-JA", "of Sybrita (adjective)", "place", "secure", "Salgarella 2025"),
 ("KU-PA-RI", "a place name", "place", "proposed", "Younger; Salgarella 2025"), ("PA-SE-JA", "a place name", "place", "proposed", "Salgarella 2025"),
 ("RI-KA-TA", "Lyktos? (compared with the Egyptian Kom el-Hetan list)", "place", "proposed", "Davis 2026"),
 ("DU-PU₂-RE", "compared with Linear B da-pu₂-ri-to-jo, 'of the Labyrinth'", "religious", "proposed", "Davis 2026"),
 ("A-DA-RA", "compared with a Linear B man's name", "person", "proposed", "Davis 2026"),
 ("PA-JA-RE", "a man's name (Linear B pa-ja-ro)", "person", "pair", "Salgarella 2025, after Steele and Meissner 2017"),
 ("DI-DE-RU", "a man's name (Linear B di-de-ro)", "person", "pair", "Salgarella 2025, after Steele and Meissner 2017"),
 ("MA-I-MI", "perhaps 'grown-ups', as an Anatolian participle; marks an age group in a personnel list", "other", "proposed", "Finkelberg 1990/91; Uchitel 2006"),
 ("JA-*21F", "a female personal name (ja-qi)", "person", "proposed", S24E),
 ("A-RU-DA-RA", "a female personal name", "person", "proposed", S24E),
 ("I-TA-JA", "a female personal name (also Linear B i-ta-ja)", "person", "proposed", S24E + "; Davis 2026"),
 ("PU-RA₂", "a female personal name", "person", "proposed", S24E),
 ("WI-DI-NA", "a female personal name", "person", "proposed", S24E),
 ("DU-PU₂-RE", "a title, 'master, lord' (in JA-DI-KI-TE-TE-DU-PU₂-RE, 'lord of Dikte')", "religious", "proposed", "Younger (online edition)"),
 ("A-TU-RI-SI-TI", "'from Tylissos' (TU-RI-SA with the suffix -TI 'from, of')", "place", "proposed", "Valério 2007; Younger; Salgarella 2024"),
 ("DA-KU-SE-NE-TI", "'from DA-KU-SE-NE' (suffix -TI)", "place", "proposed", "Younger (online edition)"),
 ("MA-RU-ME", "wool: the monogram MA+RU (Greek mallos) with ME beside it, not a word", "other", "perhaps", "Younger (online edition); Salgarella 2024"),
 ("KI-MA-RU", "wool: KI beside the monogram MA+RU (Greek mallos), not a word", "other", "perhaps", "Younger (online edition); Salgarella 2024"),
 ("KU-PA₃-RI-JA", "perhaps an adjective of the place name KU-PA-RI", "place", "proposed", "Younger; Salgarella 2025"),
 ("PA-SA-RI-JA", "an adjective, compare PA-SE-JA and I-PA-SA-JA ('to *PA-SA-JA')", "place", "proposed", "Younger (online edition)"),
 ("A-RI-NI-TA", "a word shared by Haghia Triada and Zakros", "person", "proposed", "Davis 2026"),
]
if __name__ == "__main__":
    R = collections.defaultdict(list)
    for w, r, k, s, src in CURATED: R[w].append(dict(reading=r, kind=k, strength=s, source=src))
    json.dump(R, open(ROOT + "/data/literature_readings.json", "w"), indent=1, ensure_ascii=False)
    print(len(R), "words;", dict(collections.Counter(x["strength"] for v in R.values() for x in v)))
