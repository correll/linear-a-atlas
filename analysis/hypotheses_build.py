"""Write data/hypotheses.json: hypotheses, the observations that bear on them, future observations that would test them, and the links between them."""
import json
H = [  # id, title, text, origin
 ("H1", "Linear B sound values (mostly) hold for Linear A", "Signs shared with Linear B had roughly the same sound values in Linear A.", "standard view"),
 ("H5", "Mycenaeans reused the shapes only", "Linear B took over Linear A's sign shapes but not their sounds.", "your hypothesis"),
 ("H2", "One language across Minoan Crete", "Linear A writes a single language (with regional spelling) at all sites.", "standard view"),
 ("H22", "Regional spelling or dialects", "Different parts of Crete spelled the same words differently.", "this project"),
 ("H4", "The language is not Greek", "Linear A's language is unrelated to Greek.", "standard view"),
 ("H23", "Inflects like Greek", "Linear A words change endings the way Greek nouns do (Kober's triplets).", "tested"),
 ("H19", "Prefixes A- and I- are grammar", "Linear A builds words with prefixes such as A- and I-.", "Duhoux; this project"),
 ("H6", "Related to an Anatolian language", "Linear A's language belongs with Luwian or another Anatolian language.", "proposed (Palmer, Finkelberg and others)"),
 ("H3", "Words meant different things at different sites", "Meaning was local: the same written word could mean different things in different places.", "your hypothesis"),
 ("H21", "Conventions are set by the settlement", "Vocabulary, names and tablet formats were set by each community, not by each office or scribe.", "this project"),
 ("H7", "The libation formula is a fixed liturgy", "The religious formula on offering tables was recited in a fixed order.", "Davis 2013"),
 ("H8", "A-DI-KI-TE is Mount Dikte", "The formula names Dikte, as Valério argued.", "Valério 2008"),
 ("H11", "KU-RO means 'total'", "KU-RO introduces the sum of the entries above it.", "standard view"),
 ("H12", "KI-RO marks a shortfall", "KI-RO introduces amounts owed or missing.", "standard view"),
 ("H13", "Fraction signs are measures", "Fraction signs subdivide units of capacity or weight, not counts.", "Bennett; Corazza et al. 2021"),
 ("H14", "SA-RA₂ is a store or allocation", "SA-RA₂ heads fixed bundles of goods: a central store or allotment.", "this project"),
 ("H15", "Grain-linked words are recipients", "KU-NI-SU, DA-ME, SA-RU, MI-NU-TE, DI-DE-RU name people or places receiving goods, not kinds of grain.", "Best; this project"),
 ("H16", "Scribes specialised by goods", "Individual scribes handled particular commodities, like Linear B departments.", "this project"),
 ("H9", "Seals stood for offices with fixed procedures", "Each seal belonged to an official or office that used its own set of written marks, or none.", "Pope 1960; Hallager 1996; this project"),
 ("H10", "Roundels are receipts naming people", "Roundels recorded individual transactions; seal 142's roundels name the people involved.", "Hallager 1996"),
 ("H20", "Seals trace chains of handling between sites", "The same seals at several sites mark goods or documents moving between them.", "your hypothesis"),
 ("H17", "The Phaistos Disc is in the Linear A language", "The Disc can be read with values derived from Linear A.", "Davis 2026 and others"),
 ("H24", "The Egyptian 'Keftiu' spell is Minoan", "The Keftiu incantation in an Egyptian papyrus preserves Linear A words.", "proposed"),
]
E = [  # id, title, finding id, status
 ("E_topo", "3 Cretan place names match (random values: 0.13)", "values"),
 ("E_ab", "11 Linear A words found in Linear B (shuffled: 0.7)", "values"),
 ("E_init", "Sign behaviour at word starts matches Linear B (ρ 0.68)", "signpos"),
 ("E_fin", "Word endings do not match Linear B (ρ 0.14)", "signpos"),
 ("E_o", "o-syllables rare: 9% of words vs 65% in Linear B", "phonotactics"),
 ("E_kn", "Linear A closer to Knossos names than Pylos", "phonotactics"),
 ("E_kober", "Kober-style alternations only marginal", "kober"),
 ("E_morph", "A- and I- prefix pairs far above chance", "morph"),
 ("E_locA", "75% of repeated words at one site (26% at random)", "locality"),
 ("E_locB", "Linear B shows the same: 74% vs 31%", "locality"),
 ("E_dep", "Haghia Triada deposits share vocabulary freely", "locality"),
 ("E_size", "Tablet size set by site, not scribe", "tabletsize"),
 ("E_order", "Formula word order fixed: 42 of 42 pairs", "formula"),
 ("E_east", "East Crete spells the formula differently (p 0.002)", "formula"),
 ("E_kuro", "KU-RO totals balance by commodity: 10 of 27 (random 1.2)", "accounts"),
 ("E_kiro", "KI tallies work as sub-totals (HT 118)", "accounts"),
 ("E_quant", "People never take fractions; cyperus half the time", "quantities"),
 ("E_sara", "SA-RA₂ heads two fixed bundles (38 of 46 pairs)", "sara"),
 ("E_roles", "Role model: grain-linked words behave as recipients (78%)", "recipients"),
 ("E_net", "Those words co-occur as a group on the same tablets", "wordnet"),
 ("E_scribe", "Scribes lean to particular goods, within site (p 0.006)", "scribegoods"),
 ("E_sealmark", "Each seal goes with one set of marks (MI 0.78 vs ≤0.21)", "sealmarks"),
 ("E_practice", "Writing on nodules depends on the seal", "sealpractice"),
 ("E_142", "Seal 142's roundels carry only words, in pairs", "roundels"),
 ("E_cross", "Same seals stamped clay at several sites", "sealmarks"),
 ("E_disc", "Disc 'fits' are matched by scrambled Discs", "disc"),
 ("E_keftiu", "Keftiu spell matches no more than random", "keftiu"),
]
L = [  # from, to, relation, weight
 ("E_topo", "H1", "supports", 2), ("E_ab", "H1", "supports", 2), ("E_init", "H1", "supports", 2),
 ("E_topo", "H5", "undermines", 2), ("E_ab", "H5", "undermines", 2), ("E_init", "H5", "undermines", 1),
 ("E_fin", "H4", "supports", 1), ("E_o", "H4", "supports", 1), ("E_fin", "H23", "undermines", 1), ("E_kober", "H23", "undermines", 1),
 ("E_kn", "H2", "supports", 1), ("E_morph", "H19", "supports", 2),
 ("E_locA", "H3", "supports", 1), ("E_locB", "H3", "undermines", 2), ("E_dep", "H3", "undermines", 1),
 ("E_locA", "H21", "supports", 1), ("E_dep", "H21", "supports", 1), ("E_size", "H21", "supports", 2),
 ("E_order", "H7", "supports", 2), ("E_east", "H22", "supports", 2), ("E_order", "H2", "supports", 1),
 ("E_kuro", "H11", "supports", 2), ("E_kiro", "H12", "supports", 1), ("E_quant", "H13", "supports", 2),
 ("E_sara", "H14", "supports", 2), ("E_roles", "H15", "supports", 2), ("E_net", "H15", "supports", 1),
 ("E_scribe", "H16", "supports", 1), ("E_sealmark", "H9", "supports", 2), ("E_practice", "H9", "supports", 2),
 ("E_142", "H10", "supports", 1), ("E_cross", "H20", "supports", 1),
 ("E_disc", "H17", "undermines", 2), ("E_keftiu", "H24", "undermines", 1),
 # dependencies between hypotheses: X requires Y
 ("H8", "H1", "requires", 1), ("H10", "H1", "requires", 1), ("H6", "H1", "requires", 1), ("H17", "H1", "requires", 1), ("H24", "H1", "requires", 1),
 ("H23", "H1", "requires", 1), ("H15", "H11", "requires", 1), ("H12", "H11", "requires", 1), ("H14", "H11", "requires", 1),
 ("H20", "H9", "requires", 1), ("H10", "H9", "requires", 1), ("H22", "H2", "requires", 1), ("H7", "H2", "requires", 1),
 ("H6", "H4", "requires", 1), ("H17", "H2", "requires", 1),
 # contradictions
 ("H5", "H1", "contradicts", 1), ("H3", "H2", "contradicts", 1), ("H3", "H21", "contradicts", 1),
]
T = [  # future observations that would decide things
 ("T1", "A bilingual text (Linear A with Egyptian, Akkadian or Greek)", "Would fix sound values and meanings at once.", ["H1", "H5", "H2", "H4", "H6", "H8", "H17"]),
 ("T2", "A long Linear A text (200+ signs, connected prose)", "Would show grammar: inflection, prefixes, word order.", ["H19", "H23", "H6", "H4"]),
 ("T3", "A tablet whose KU-RO fails on a complete, clean text", "One clear counter-example would weaken 'total'.", ["H11", "H12", "H14", "H15"]),
 ("T4", "Libation formula in west Crete with east-Cretan spellings", "Would separate dialect from local workshop habits.", ["H22", "H7", "H2"]),
 ("T5", "A Haghia Triada seal on a nodule found elsewhere, with its mark", "Would show the seal offices worked between sites.", ["H9", "H20"]),
 ("T6", "Seal 142's names on a tablet listing people", "Would confirm the roundel words are names.", ["H10", "H15"]),
 ("T7", "The same word with different commodities at two sites, in the same position", "The pattern local meaning predicts and a single language does not.", ["H3", "H21"]),
 ("T8", "A second object printed with Phaistos-Disc stamps", "More text is the only way to test any Disc reading.", ["H17"]),
]
nodes = [{"id": i, "type": "hypothesis", "title": t, "text": x, "origin": o} for i, t, x, o in H]
nodes += [{"id": i, "type": "evidence", "title": t, "finding": f} for i, t, f in E]
nodes += [{"id": i, "type": "future", "title": t, "text": x} for i, t, x, _ in T]
links = [{"source": a, "target": b, "rel": r, "w": w} for a, b, r, w in L]
links += [{"source": i, "target": h, "rel": "would test", "w": 1} for i, _, _, hs in T for h in hs]
ids = {n["id"] for n in nodes}
assert all(l["source"] in ids and l["target"] in ids for l in links)
json.dump({"nodes": nodes, "links": links}, open("data/hypotheses.json", "w"), ensure_ascii=False, indent=0)
print(len(nodes), "nodes", len(links), "links")
