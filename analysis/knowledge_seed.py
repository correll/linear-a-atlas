"""What the literature already says about Linear A grammar and vocabulary, as triples.

Each fact: (subject, predicate, object, status, refs, works, note)
  subject/object ids: w:WORD  m:PREFIX-  m:-SUFFIX  pl:Place  g:feature  lb:linear-b-word  c:COMMODITY
  status: accepted (standard in handbooks), proposed (one author or a few), contested (argued against in print)
  refs: short citations as the source gives them; works: OpenAlex ids of the local texts that state the
  fact (directly or citing the original). Wording is ours (paraphrase), never a quotation.
"""
S25 = "W4413366030"   # Salgarella 2025, Writing in Bronze Age Crete (Cambridge Elements)
D26 = "W7138899230"   # Davis 2026, The Undeciphered Aegean Scripts
T20 = "W3172850040"   # Thomas 2020, Kadmos 59
F99 = "W2046316751"   # Facchetti 1999, Non-onomastic elements in Linear A
H75 = "W2316780695"   # Hooker 1975
N63 = "W1517841093"   # Nagy 1963
Y03 = "W1608725009"   # Younger 2003
S14 = "W2561791224"   # Schrijver 2014, Fractions and food rations
P60 = "W2060719915"   # Pope 1960
S26 = "W7215199355"   # Salgarella (ed.) 2026, AURA Suppl. 15
V08 = "W2010486532"   # Valério 2008, Diktaian Master
SD59 = "W2098500371"  # S. Davis 1959, New Light on Linear A
G75 = "W2170104863"   # Gordon 1975
P71 = "W2312703423"   # Packard 1971
C21 = "W3083124647"   # Corazza, Ferrara, Montecchi, Tamburini, Valério 2021 (J. Archaeol. Sci.)
U07 = "W2146255036"   # Uchitel 2007, Kadmos 45
Y15 = "W645155654"    # Younger 2015, Pyrgos and Gournia roundels: suffixes, prefixes
T14 = "W2329393875"   # Tomas 2014, Minoan Potnia in written sources
K24 = "WARI1841"      # Kanta, Nakassis, Palaima & Perna 2024 (Ariadne Suppl. 5), the Knossos ivory sceptre

FACTS = [
    # ---- transaction vocabulary -------------------------------------------------------------
    ("w:KU-RO", "means", "total (sum of the entries above)", "accepted", ["Schoep 2002", "Younger 2024", "Davis 2026"], [S25, D26, F99], "Comes at the end of a list and is followed by the sum of the entries."),
    ("w:PO-TO-KU-RO", "means", "grand total", "accepted", ["Schoep 2002", "Younger 2024"], [S25], ""),
    ("w:PO-TO-KU-RO", "contains", "w:KU-RO", "accepted", ["Younger 2024"], [S25], ""),
    ("w:KU-RA", "means", "total (variant of KU-RO?)", "proposed", ["Younger 2024"], [S25], "Zakros."),
    ("w:DA-I", "means", "total", "proposed", ["Younger 2024"], [S25], ""),
    ("w:KI-RO", "means", "deficit, owed", "accepted", ["Schoep 2002", "Younger 2003", "Younger 2024"], [S25, Y03, N63], ""),
    ("w:KI-RO", "means", "supervisor", "proposed", ["Facchetti 1999"], [F99], "Offered alongside a second sense."),
    ("w:KI-RO", "doubt", "the reading 'owed' fits HT 123 but not most other uses", "contested", ["Hooker 1975"], [H75], "Doubt about the standard reading."),
    ("w:U-MI-NA-SI", "means", "owed", "proposed", ["Younger 2024"], [S25], ""),
    ("w:A-DU", "means", "assessment", "proposed", ["Younger 2024"], [S25], ""),
    ("w:A-DU", "used_as", "prefix (A-DU-KU-MI-NA, A-DU-RE-ZA)", "proposed", ["Younger 2024"], [S25], ""),
    ("w:A-DU-KU-MI-NA", "contains", "w:A-DU", "proposed", ["Younger 2024"], [S25], ""),
    ("w:KA-I-RO", "means", "balance", "proposed", ["Younger 2024"], [S25], "Zakros."),
    ("w:KI-RA", "means", "balance", "proposed", ["Younger 2024"], [S25], ""),
    ("w:KU-RO", "parallels", "lb:to-so", "accepted", ["Nagy 1963"], [N63], "Linear B uses to-so / to-sa for totals."),
    ("w:KI-RO", "parallels", "lb:o-pe-ro", "accepted", ["Nagy 1963"], [N63], "Linear B o-pe-ro 'owed'."),
    ("w:KU-NI-SU", "means", "emmer wheat (Semitic loan)", "proposed", ["Pope", "Gordon 1966"], [SD59, G75], "Akkadian kunāšu; stands before the wheat sign."),
    ("w:SA-SA-ME", "means", "sesame", "proposed", ["Facchetti 1999"], [F99], "Cf. Linear B sa-sa-ma."),
    ("w:SA-SA-ME", "parallels", "lb:sa-sa-ma", "proposed", ["Facchetti 1999"], [F99], ""),
    # ---- places --------------------------------------------------------------------------------
    ("w:PA-I-TO", "names_place", "pl:Phaistos", "accepted", ["standard"], [S25, D26], "Linear B pa-i-to."),
    ("w:SU-KI-RI-TA", "names_place", "pl:Sybrita", "accepted", ["standard"], [S25, D26], "Linear B su-ki-ri-ta."),
    ("w:TU-RU-SA", "names_place", "pl:Tylissos", "proposed", ["Valério 2007"], [S25], "Linear B tu-ri-so."),
    ("w:A-DI-KI-TE", "names_place", "pl:Dikte", "proposed", ["Valério 2008", "Davis 2026"], [V08, D26], ""),
    ("w:A-DI-KI-TE-TE", "names_place", "pl:Dikte", "proposed", ["Davis 2026", "Salgarella 2026"], [D26, S26], ""),
    ("w:I-DA", "names_place", "pl:Ida", "proposed", ["traditional"], [T20], "Thomas (2020) warns this may read later knowledge back."),
    ("w:SE-TO-I-JA", "names_place", "pl:Setoija", "accepted", ["standard"], [F99, T20], "Linear B se-to-i-ja, a Knossos place."),
    ("w:PA-SE-JA", "names_place", "pl:Paseja", "proposed", ["Duhoux 1997"], [S25], "Linear A only."),
    ("w:KU-PA-RI", "names_place", "pl:Kupari", "proposed", ["Salgarella 2025"], [S25], ""),
    ("w:RI-RU-MA", "names_place", "pl:Riruma", "proposed", ["Valério 2007"], [S25], ""),
    # ---- names shared with Linear B ------------------------------------------------------------
    ("w:DI-DE-RU", "parallels", "lb:di-de-ro", "accepted", ["Steele & Meissner 2017"], [S25], "Same man's name; Greek adds -os."),
    ("w:PA-JA-RE", "parallels", "lb:pa-ja-ro", "accepted", ["Steele & Meissner 2017"], [S25], ""),
    ("w:DI-DE-RU", "function", "personal name", "accepted", ["Steele & Meissner 2017"], [S25], ""),
    ("w:PA-JA-RE", "function", "personal name", "accepted", ["Steele & Meissner 2017"], [S25], ""),
    # ---- derivation --------------------------------------------------------------------------
    ("w:A-TU-RI-SI-TI", "derived_from", "w:TU-RU-SA", "proposed", ["Valério 2007"], [S25], "'from Tylissos' with prefix A- and suffix -TI."),
    ("w:A-TU-RI-SI-TI", "has_suffix", "m:-TI", "proposed", ["Valério 2007"], [S25], ""),
    ("w:A-TU-RI-SI-TI", "has_prefix", "m:A-", "proposed", ["Valério 2007"], [S25], ""),
    ("w:RI-RU-MA-TI", "derived_from", "w:RI-RU-MA", "proposed", ["Valério 2007"], [S25], "'from Riruma'."),
    ("w:RI-RU-MA-TI", "has_suffix", "m:-TI", "proposed", ["Valério 2007"], [S25], ""),
    ("w:I-PA-SA-JA", "derived_from", "w:PA-SE-JA", "proposed", ["Duhoux 1997"], [S25], "'to/at Paseja'."),
    ("w:I-PA-SA-JA", "has_prefix", "m:I-", "proposed", ["Duhoux 1997"], [S25], ""),
    ("w:I-DA-MA-TE", "derived_from", "w:DA-MA-TE", "proposed", ["Duhoux 1997"], [T20], ""),
    ("w:I-DA-MA-TE", "has_prefix", "m:I-", "proposed", ["Duhoux 1997"], [T20], ""),
    ("w:JA-SA-SA-RA-ME", "variant_of", "w:A-SA-SA-RA-ME", "accepted", ["standard"], [T20, F99], "Same slot in the libation formula."),
    ("w:JA-SA-SA-RA-ME", "has_prefix", "m:I-", "contested", ["Duhoux 1997", "Thomas 2020"], [S25, T20], "Read as i- + a-sa-sa-ra-me by some; Thomas argues against."),
    ("w:SU-KI-RI-TE-I-JA", "derived_from", "w:SU-KI-RI-TA", "accepted", ["Younger 2024", "Salgarella 2025"], [S25, D26], "Adjective 'of Sybrita', cf. Linear B su-ki-ri-ta-jo."),
    ("w:SU-KI-RI-TE-I-JA", "has_suffix", "m:-JA", "accepted", ["Younger 2024"], [S25], ""),
    ("w:PA-SA-RI-JA", "derived_from", "w:PA-SE-JA", "proposed", ["Salgarella 2025"], [S25], "Possibly."),
    ("w:KU-PA₃-RI-JA", "derived_from", "w:KU-PA-RI", "proposed", ["Salgarella 2025"], [S25], "Possibly."),
    # ---- morphemes ----------------------------------------------------------------------------
    ("m:-TE", "means", "from / of (ablative or genitive), or adjective of origin", "proposed", ["Valério 2007", "Davis 2026"], [S25, D26, T20], ""),
    ("m:-TI", "means", "from / of", "proposed", ["Valério 2007"], [S25], "Treated with -TE as one suffix."),
    ("m:-TI", "allomorph_of", "m:-TE", "proposed", ["Valério 2007"], [S25], ""),
    ("m:I-", "means", "to / at / in", "proposed", ["Duhoux 1997"], [S25, T20], ""),
    ("m:JA-", "allomorph_of", "m:I-", "contested", ["Duhoux 1997", "Thomas 2020"], [S25, T20], ""),
    ("m:JA-", "alternates_with", "m:A-", "accepted", ["Owens 1999", "Facchetti 1999"], [T20, F99], "ja-/a- in the same slot."),
    ("m:JA-", "means", "trace of a laryngeal, not a prefix", "proposed", ["Owens 1999"], [T20], ""),
    ("m:A-", "is", "prefix of unknown function", "accepted", ["Duhoux 1978", "Davis 2026", "Salgarella 2025"], [S25, D26], ""),
    ("m:-JA", "means", "forms adjectives (ethnic, of a place)", "proposed", ["Younger 2024"], [S25], ""),
    ("m:-RE", "is", "suffix", "proposed", ["Davis 2026"], [D26], ""),
    ("m:-RO", "is", "suffix", "proposed", ["Davis 2026"], [D26], ""),
    ("m:-RU", "parallels", "lb:-o (Greek -os)", "proposed", ["Salgarella 2025"], [S25], "Names in -RU / -RE come out as -o in Linear B."),
    ("m:-RE", "parallels", "lb:-o (Greek -os)", "proposed", ["Salgarella 2025"], [S25], ""),
    ("m:TA-NA-", "is", "verbal prefix (perhaps plural subject)", "proposed", ["Thomas 2020"], [T20], "On IO Za 6, PS Za 2, PR Za 1."),
    # ---- libation formula ---------------------------------------------------------------------
    ("w:A-TA-I-*301-WA-JA", "function", "libation formula, slot 1 (verb?)", "proposed", ["Davis 2014", "Thomas 2020"], [T20, S25], ""),
    ("w:JA-SA-SA-RA-ME", "function", "libation formula, slot 3 (object; deity name?)", "proposed", ["Palmer 1958", "Thomas 2020"], [T20], ""),
    ("w:A-SA-SA-RA-ME", "means", "sacred boon, homage", "proposed", ["Facchetti 1999"], [F99], ""),
    ("w:U-NA-KA-NA-SI", "function", "libation formula, slot 4; goes with oil (OLE on SY Za 2)", "proposed", ["Thomas 2020"], [T20], ""),
    ("w:I-PI-NA-MA", "function", "libation formula, slot 5; head noun of the object", "proposed", ["Thomas 2020"], [T20], ""),
    ("w:SI-RU-TE", "function", "libation formula, slot 6; qualifier", "proposed", ["Thomas 2020"], [T20], ""),
    ("w:I-PI-NA-MA", "means", "divine favour (with SI-RU-TE)", "proposed", ["Salgarella 2026"], [S26], ""),
    ("w:DA-MA-TE", "means", "Demeter?", "proposed", ["Davis 2026"], [D26], ""),
    # ---- grammar and phonology ----------------------------------------------------------------
    ("g:Minoan", "word_order", "VSO (verb first)", "proposed", ["Davis 2013", "Davis 2014", "Davis 2026"], [S25, D26, T20], "From the libation formula."),
    ("g:Minoan", "affixation", "uses many prefixes; not strongly suffixing", "proposed", ["Duhoux 1978", "Davis 2026"], [D26, S25], "Argues against Indo-European."),
    ("g:Minoan", "verb", "polysynthetic (assumed)", "proposed", ["Thomas 2020"], [T20], ""),
    ("g:Minoan", "vowels", "three primary vowels a, i, u; e and o secondary, mostly in the last two syllables", "proposed", ["Davis 2026"], [D26], ""),
    ("g:Minoan", "stops", "no phonemic voicing or aspiration", "proposed", ["Davis 2026"], [D26], ""),
    ("g:Minoan", "d-series", "a dental fricative (θ/ð)", "proposed", ["Davis 2026"], [D26], ""),
    ("g:Minoan", "z-series", "an affricate (tʃ)", "proposed", ["Davis 2026"], [D26], ""),
    ("g:Minoan", "r-series", "both l and r", "accepted", ["standard"], [D26], "As in Linear B."),
    ("g:Minoan", "suffix_consonants", "n, r, s, t and the vowels e, o mark suffixes", "proposed", ["Davis 2026"], [D26], ""),
    ("g:Minoan", "cluster_spelling", "word-internal clusters spelled differently in central and eastern Crete", "proposed", ["Davis 2026"], [D26], ""),
    ("g:Minoan", "unity", "one language across Crete", "proposed", ["Davis 2026"], [D26], "Syllabotactic test."),
    ("g:Minoan", "not", "Greek", "accepted", ["Davis 2026", "standard"], [D26], ""),
    ("g:Minoan", "affiliation", "Semitic", "contested", ["Gordon 1966", "Best 1972"], [S25], ""),
    ("g:Minoan", "affiliation", "Anatolian (Luwian)", "contested", ["Palmer 1958", "Finkelberg 1990", "Brown 1990"], [S25], ""),
    ("g:Minoan", "affiliation", "Hurrian", "contested", ["Monti 2002", "van Soesbergen 2017"], [S25], ""),
    ("g:Minoan", "affiliation", "Etruscan / Tyrsenian", "contested", ["Facchetti 2001"], [S25], ""),
    ("g:Minoan", "affiliation", "Hattic", "contested", ["Schrijver 2018"], [S25], ""),
    ("g:Minoan", "affiliation", "Greek", "contested", ["Georgiev 1963", "Nagy 1963"], [S25, N63], ""),
    ("g:Accounting", "fractions", "J = 1/2, E = 1/4 and other fraction signs", "accepted", ["Bennett", "Schrijver 2014"], [S14], "Exact values of the smaller ones debated."),
    ("g:Accounting", "countermarks", "marks on Haghia Triada nodules are not tied to one seal and are not abbreviations", "contested", ["Pope 1960"], [P60], "See finding 'nodulemarks'."),
    # ---- Davis 2026, sect. 5.1: a conjectural reading of the libation formula (offered "for illustration") ----
    ("w:A-TA-I-*301-WA-JA", "means", "gives (verb; conjectural)", "proposed", ["Davis 2026"], [D26], "Verb slot of a VSO clause; illustration only."),
    ("w:A-TA-I-*301-WA-E", "means", "give (plural subject; conjectural)", "proposed", ["Davis 2026"], [D26], "PK Za 11, two dedicants."),
    ("w:A-TA-I-*301-WA-E", "variant_of", "w:A-TA-I-*301-WA-JA", "proposed", ["Davis 2026"], [D26], ""),
    ("w:TA-NA-I-*301-U-TI-NU", "means", "gives (conjectural)", "proposed", ["Davis 2026"], [D26], "IO Za 6."),
    ("w:TA-NA-I-*301-U-TI-NU", "has_prefix", "m:TA-NA-", "proposed", ["Davis 2026", "Thomas 2020"], [D26, T20], ""),
    ("w:TA-NA-I-*301-U-TI-NU", "has_suffix", "m:-U-TI-NU", "proposed", ["Davis 2026"], [D26], "Verb built as TA-NA- + two-sign root + -U-TI-NU."),
    ("m:-U-TI-NU", "is", "verbal suffix (with TA-NA- prefix)", "proposed", ["Davis 2026"], [D26], "From IO Za 2 and IO Za 6."),
    ("w:JA-SA-SA-RA-ME", "means", "(an) offering (object; conjectural)", "proposed", ["Davis 2026"], [D26], ""),
    ("w:U-NA-KA-NA-SI", "means", "requesting, praying for (conjectural)", "proposed", ["Davis 2026"], [D26], "Opens a dependent clause."),
    ("w:I-PI-NA-MA", "means", "(a) favour (conjectural)", "proposed", ["Davis 2026"], [D26], ""),
    ("w:SI-RU-TE", "means", "divine (adjective after its noun; conjectural)", "proposed", ["Davis 2026"], [D26], ""),
    ("w:I-DA-A", "means", "'this thing' (an object standing in for the offering word; conjectural)", "proposed", ["Davis 2026"], [D26], ""),
    ("w:I-NA-JA-PA-QA", "means", "having requested (conjectural)", "proposed", ["Davis 2026"], [D26], "PK Za 12."),
    ("w:A-DI-KI-TE-TE-DU-PU₂-RE", "means", "(to the) Diktaian lord", "proposed", ["Valério 2008", "Davis 2026"], [V08, D26], ""),
    ("w:A-DI-KI-TE-TE-DU-PU₂-RE", "contains", "w:A-DI-KI-TE-TE", "proposed", ["Valério 2008"], [V08], ""),
    ("g:Minoan", "adjective_order", "adjectives follow their nouns (SI-RU-TE after I-PI-NA-MA)", "proposed", ["Davis 2026"], [D26], "Conjectural."),
    ("g:Minoan", "alternative_order", "VOS on some vessels (the commonest alternative in VSO languages)", "proposed", ["Davis 2026"], [D26], ""),
    # ---- figs ------------------------------------------------------------------------------------------
    ("w:KI-KI-NA", "means", "sycamore figs", "proposed", ["Neumann 1960"], [S25, N63], "Cf. a Greek gloss for the sycamore fruit; HT 88."),
    ("w:KI-KI-NA", "goes_with", "c:FIC", "accepted", ["Neumann 1960"], [N63], "Follows the fig sign on HT 88."),
    # ---- fractions and rations (Schrijver 2014) -------------------------------------------------------
    ("frac:J", "value", "1/2", "accepted", ["Bennett 1980", "Schrijver 2014"], [S14], "Supported by summing tablets such as HT 104."),
    ("frac:J", "value", "1/4 or 3/4", "contested", ["Was 1971", "Facchetti 1994", "Pugliese Carratelli 1945"], [S14], "Argued against by Schrijver."),
    ("frac:E", "value", "1/4", "accepted", ["Bennett 1980"], [S14], ""),
    ("frac:H", "value", "1/3", "proposed", ["Schrijver 2014"], [S14], "From HT 123a."),
    ("frac:D", "value", "1/5", "proposed", ["Schrijver 2014"], [S14], "From the rations on HT 94."),
    ("g:Accounting", "additions", "KU-RO sums are exact; the rare mismatches may be deliberate (HT 94: 111 listed, 110 entitled)", "proposed", ["Schrijver 2014"], [S14], ""),
    ("g:Accounting", "measures", "Linear B units are usually assumed: 96 litres dry, 28.8 litres liquid", "proposed", ["Schoep 2002"], [S14], "An assumption, not a finding."),
    ("w:SA-RA₂", "means", "a class of people receiving rations (100 of them on HT 94)", "proposed", ["Schrijver 2014"], [S14], "Their rations stand in a fixed ratio, 3 : 2 for *303 and figs."),
    ("g:Accounting", "ration_ratio", "*303 and figs are given in the ratio 3 : 2 to different groups", "proposed", ["Schrijver 2014"], [S14], "HT 94."),
    # ---- fraction values, Corazza et al. 2021 (optimal system; J, E, F 'relatively consensual') ---------
    ("frac:J", "value", "1/2", "accepted", ["Corazza et al. 2021"], [C21], ""),
    ("frac:E", "value", "1/4", "accepted", ["Corazza et al. 2021"], [C21], ""),
    ("frac:F", "value", "1/8", "accepted", ["Corazza et al. 2021"], [C21], ""),
    ("frac:B", "value", "1/5", "proposed", ["Corazza et al. 2021"], [C21], "Or B = 1/6 with D = 1/5 in a near-equal solution."),
    ("frac:D", "value", "1/6", "proposed", ["Corazza et al. 2021"], [C21], "Against Schrijver's 1/5."),
    ("frac:K", "value", "1/10", "proposed", ["Corazza et al. 2021"], [C21], ""),
    ("frac:L2", "value", "1/20", "proposed", ["Corazza et al. 2021", "Schrijver 2014"], [C21, S14], ""),
    ("frac:L3", "value", "1/30", "proposed", ["Corazza et al. 2021", "Schrijver 2014"], [C21, S14], ""),
    ("frac:L4", "value", "1/40", "proposed", ["Corazza et al. 2021", "Schrijver 2014"], [C21, S14], ""),
    ("frac:L6", "value", "1/60", "proposed", ["Corazza et al. 2021", "Schrijver 2014"], [C21, S14], ""),
    ("frac:H", "value", "1/16 (tentative)", "proposed", ["Corazza et al. 2021"], [C21], "Against Schrijver's 1/3."),
    ("frac:A", "value", "1/24 (tentative)", "proposed", ["Corazza et al. 2021"], [C21], ""),
    ("g:Accounting", "fraction_base", "fractions mix halving (1/2, 1/4, 1/8) with a base of 60 (1/20, 1/30, 1/60)", "proposed", ["Corazza et al. 2021"], [C21], ""),
    # ---- personnel lists, Uchitel 2007 --------------------------------------------------------------
    ("w:MA-I-MI", "means", "grown-ups, an age group (Anatolian participle of 'grow')", "proposed", ["Finkelberg 1990", "Uchitel 2007"], [U07], "HT 89, beside *305."),
    ("c:*86", "means", "ship; in personnel lists a group of sailors", "proposed", ["Uchitel 2007"], [U07], ""),
    ("c:*305", "means", "double bow; marks an age group", "proposed", ["Uchitel 2007"], [U07], ""),
    ("c:*318", "means", "table; with *306 perhaps female cooks", "proposed", ["Uchitel 2007"], [U07], ""),
    ("c:*306", "means", "marks female gender", "proposed", ["Uchitel 2007"], [U07], ""),
    ("c:*317", "means", "double axe; with QE the age of people, with KI the age of animals", "proposed", ["Uchitel 2007"], [U07], ""),
    ("c:VIR", "means", "man, person; with *313a–c, KA and others, kinds of personnel", "accepted", ["Uchitel 2007", "standard"], [U07], ""),
    ("g:Accounting", "personnel_lists", "six totalled personnel lists at Haghia Triada (HT 27a ×2, 89, 94a, 100, 127b)", "accepted", ["Uchitel 2007"], [U07], ""),
    # ---- Younger 2015 (roundels: suffixes and prefixes) -----------------------------------------------
    ("m:-I-SE", "is", "a suffix written I-S plus a vowel that echoes the base word (sounding /-is/); perhaps 'to' or a place word", "proposed", ["Younger 2015"], [Y15], "U-TA-I-SE / U-TA-I-SI; MA-KA-I-SE / MA-KA-I-TA."),
    ("m:-I-SI", "allomorph_of", "m:-I-SE", "proposed", ["Younger 2015"], [Y15], "Vowel chosen to match the base word."),
    ("w:MA-KA-I-SE", "variant_of", "w:MA-KA-I-TA", "proposed", ["Younger 2015"], [Y15], "Perhaps 'upper' and 'lower' place."),
    ("w:U-TA-I-SE", "variant_of", "w:U-TA-I-SI", "proposed", ["Younger 2015"], [Y15], ""),
    ("w:A-SA-SU-MA-I-SE", "derived_from", "w:SU-MA", "proposed", ["Younger 2015"], [Y15], "Prefixed and suffixed; GO Wc 1."),
    ("w:JA-SU-MA-TU", "derived_from", "w:SU-MA", "proposed", ["Younger 2015"], [Y15], "'to the one from SU-MA' (I- + A- + -TU)."),
    ("m:-TU", "means", "from", "proposed", ["Valério 2007", "Younger 2015"], [Y15], ""),
    ("m:A-", "means", "from (with a suffix)", "proposed", ["Valério 2007", "Younger 2015"], [Y15], ""),
    ("g:Minoan", "vowel_harmony", "suffix vowels echo the vowel of the base word", "proposed", ["Younger 2015"], [Y15], ""),
    # ---- Tomas 2014 (A/JA-SA-SA-RA) ---------------------------------------------------------------
    ("w:JA-SA-SA-RA-ME", "is", "the commonest word of the corpus, only on ritual objects, never on tablets", "accepted", ["Schoep 1994", "Tomas 2014"], [T14], ""),
    ("w:A-SA-SA-RA-ME", "means", "a goddess (Mother Goddess)", "proposed", ["Evans 1921"], [T14], ""),
    ("w:A-SA-SA-RA-ME", "means", "a goddess name like Hittite Ishhara or Asherah", "contested", ["Owens 1996"], [T14], "Rests on sound likeness only."),
    ("m:JA-", "means", "a glide written after a word ending in a vowel", "proposed", ["Pope & Goold 1955"], [T14], ""),
    ("m:-ME", "means", "a suffix or possessive pronoun", "proposed", ["Georgiev 1983"], [T14], "In JA-SA-SA-RA-ME."),
    # ---- the Knossos ivory sceptre (preliminary publication, Kanta et al. 2024) -------------------------
    ("doc:KN Zg 57", "is", "an ivory ring from the cult centre of Knossos (Anetaki plot), about 119 signs on four faces: the longest Linear A inscription", "accepted", ["Kanta et al. 2024"], [K24], "Full reading not yet published."),
    ("doc:KN Zg 57", "contains", "no numerals; signs set in framed panels (metopes) instead of word dividers; read left to right", "accepted", ["Kanta et al. 2024"], [K24], ""),
    ("doc:KN Zg 57", "records", "12 animals, at least ten vases (some with a syllabic sign in ligature), textiles, hides, olives: the elements of a ritual feast", "proposed", ["Kanta et al. 2024"], [K24], ""),
    ("doc:KN Zg 57", "has_few_parallels", "few of its sign groups occur elsewhere in Linear A", "accepted", ["Kanta et al. 2024"], [K24], ""),
    ("doc:KN Zg 58", "is", "an ivory handle found with the ring: an accounting text with numerals and fractions, by a different hand", "accepted", ["Kanta et al. 2024"], [K24], ""),
    ("doc:KN Zg 58", "fractions", "six fraction signs in sequence, giving their relative order, which differs from all values proposed so far", "proposed", ["Kanta et al. 2024"], [K24], "Bears on the fraction debate (Corazza et al. 2021, Schrijver 2014)."),
    ("doc:KN Zg 58", "contains", "two signs otherwise known only from Cretan Hieroglyphic (*180, *181)", "accepted", ["Kanta et al. 2024"], [K24], ""),
]

# What this project's findings add (layer 'measured'). Last field: how it sits with the literature.
PROJECT = [
    ("g:Minoan", "sound_values", "Linear B sound values mostly work for Linear A", "values", "agrees: standard view"),
    ("g:Minoan", "phonotactics", "sign patterns closest to the Minoan names kept at Knossos", "phonotactics", ""),
    ("g:Minoan", "word_beginnings", "word-initial signs behave as in Linear B; word-final signs do not", "signpos", ""),
    ("g:Minoan", "word_endings", "no small set of favourite word endings, unlike Greek in either script", "endingspread", "agrees: Duhoux 1978, Davis 2026 (not strongly suffixing)"),
    ("g:Minoan", "suffixation", "adds an ending to an existing word less often than Greek does", "suffixpairs", "agrees: Duhoux 1978, Davis 2026"),
    ("m:-ME", "is", "the ending most often added to an existing word", "suffixpairs", "new"),
    ("g:Minoan", "vowel_agreement", "neighbouring syllables share a vowel no more than chance; in Linear B they do (copy vowels)", "vowelagree", "bears on Davis 2026 cluster spelling: no sign of Greek-style copy vowels; tension: Younger 2015 (suffix vowels echo the base)"),
    ("g:Minoan", "reduplication", "repeated syllables (QA-QA-RU, KU-PA₃-PA₃) fall short of chance less than in Linear B (0.81× against 0.47–0.49×)", "vowelagree", "new"),
    ("m:I-", "is", "a real prefix: I- + word pairs well above chance", "morph", "agrees: Duhoux 1997"),
    ("m:A-", "is", "A- + word pairs no more frequent than Greek shows by accident", "morph", "tension: Duhoux 1978, Davis 2026 list a- as a prefix"),
    ("g:Minoan", "alternation", "D and R swap in otherwise identical words about as often as their frequency predicts (1.5×, p 0.07): a weak lead only", "alternations", "tension: Davis 2026 (D a fricative near l/r)"),
    ("g:Minoan", "unity", "sign patterns differ across Crete no more than within one language", "onelanguage", "agrees: Davis 2026 (one language across Crete)"),
    ("g:Minoan", "religious_register", "offering texts favour words that begin with I-, JA- or U-", "votiveinitials", "builds on Duhoux 1997, Facchetti 1999, Thomas 2020"),
    ("g:Minoan", "spelling_variants", "last-sign variants of a word spread across sites, unlike Linear B", "spellvariants", ""),
    ("g:Minoan", "endings_and_role", "a word's last sign says little about its role on the tablets", "endingsroles", "tension: -TE/-TI as case endings (Valério 2007) would predict more"),
    ("g:Minoan", "word_order", "the libation formula alone cannot yet settle verb-first order", "formulaslots", "tension: VSO (Davis 2013, Thomas 2020)"),
    ("g:Libation formula", "order", "fixed order of words; Palaikastro spells it differently (by word p 0.0075, by inscription p 0.13)", "formula", "agrees: Davis 2014"),
    ("g:Accounting", "counting", "people are counted in whole numbers; goods are measured with fractions", "quantities", ""),
    ("g:Accounting", "totals", "KU-RO totals add up commodity by commodity", "accounts", "agrees: KU-RO 'total'"),
    ("g:Accounting", "grain_words", "words tied to grain are recipients, not kinds of grain", "recipients", ""),
    ("g:Accounting", "rations", "goods were allotted in steady ratios from tablet to tablet (about 3 grain to 1 oil, 4 figs to 5 wine, 2 cyperus to 1 figs)", "rations", "agrees: Schrijver 2014 (fixed ratios on HT 94)"),
    ("frac:H", "lead", "the HT 123 entry that would fix the values of A and H is uncertain and broken in GORILA, so it cannot decide them", "ht123", "tension: Schrijver 2014 takes H = 1/3 from HT 123a"),
    ("w:SA-RA₂", "context", "heads a fixed bundle of grain, oil, figs and wine on 8 tablets, and of cyperus, figs, wine and oil on 4, like a central store", "sara", "tension: Schrijver 2014 reads it as a class of people receiving rations"),
    ("w:KI-RO", "heads", "lists of persons with one unit each, closed by a KU-RO equal to their number", "kiro", "agrees: 'owed' (Younger); answers Hooker 1975's doubt"),
    ("w:SA-RA₂", "opens", "two fixed bundles of goods", "sara", ""),
    ("w:KU-NI-SU", "goes_with", "grain (2 of 2 tablets)", "loanwords", "agrees: 'emmer' (Pope, Gordon)"),
    ("w:A-DI-KI-TE-TE", "found_at", "Palaikastro, where Diktaian Zeus was later worshipped", "dikte", "agrees: Valério 2008, Davis 2026"),
    ("g:Minoan", "vowel_position", "e is a word-final vowel (last minus first syllable +0.19; Greek Linear B −0.09) and o is rare in every position (2–4%); in Greek the late vowel is o. E-signs are the likeliest to be added to whole words (2.7× chance against 1.8–1.9× for a, i, u; p 0.004), so final e looks like an ending", "vowelposition", "agrees: Davis 2026 hyp. 19 (a, i, u primary; e, o late, at word ends)"),
    ("g:Minoan", "final_alternation", "words that differ only in the last sign keep its consonant more than chance (SA-RA / SA-RO / SA-RU / SA-RI), at 1.3× against Greek 2.2×; not at word starts", "kober", "Kober's method; fits stems with changing final vowels"),
    ("g:Minoan", "name_endings", "persons in lists end in -RE/-RU and -U more often, and in -A less often, than other words; at Haghia Triada only (1 of 19 elsewhere)", "nameendings", "agrees: Salgarella 2025 (-RU, -RE = Greek -os)"),
    ("m:-RE", "marks", "personal names more often than other words (13 of 76 persons end in -RE/-RU, 6% of others)", "nameendings", "agrees: Salgarella 2025"),
    ("m:-RU", "marks", "personal names more often than other words", "nameendings", "agrees: Salgarella 2025"),
    ("g:Seals", "nodule_marks", "seals share one set of marks but each uses it in its own mix", "nodulemarks", "tension: Pope 1960 (no partiality)"),
    ("g:Minoan", "greek_adaptation", "Knossos Linear B writes Minoan names with a Greek -o in place of a final vowel 8 times more than chance (13 vs 1.6); 7 of the 13 end in -RE/-RU", "greekadaptation", "agrees: Salgarella 2025 (-RU, -RE = Greek -os)"),
    ("m:-RE", "becomes_in_greek", "-RO (Knossos Linear B renders -RE/-RU names as -ro)", "greekadaptation", ""),
    ("g:Hieroglyphic", "word_structure", "Cretan Hieroglyphic words are built like Linear A words (same length mix, same sign-position contrast); Phaistos Disc words are not", "chdiscstructure", "genre-sensitive: Linear A offering texts differ from Linear A accounts"),
    ("g:Accounting", "goods_words", "words keep their place in a document across tablets (68% held-out vs 35%) but not their goods (+0.15 vs Linear B +0.50 at equal size): goods are written with signs, words name people, places and transactions", "goodslexicon", "agrees: grain words are recipients"),
    ("g:Accounting", "persons_get", "small numbers: words known from Linear B to be personal names are followed by a median of 2 (35% exactly 1), totals by 58, places by 8", "roles3", "agrees: KI-RO lists of persons with one unit"),
    ("g:Accounting", "list_syntax", "accounts are bare lists: 7% of words per document stand between entries without a quantity, against 26% in Linear B (prepositions, verbs, connectives)", "docframe", ""),
    ("g:Minoan", "word_kinds", "persons, places, transaction terms and formula words can be told apart from usage alone (71% vs 26% shuffled, 42 outside-labelled words)", "roles3", ""),
]
