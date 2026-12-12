# Archaeological clue catalogue (Z213): schema

One JSON object per line (JSONL), one clue per line. A clue is ONE physical find or installation reported by
excavators or specialists (pottery, residues, plant remains, bones, tools, raw materials, installations, imports,
images), tied to a place. Written in our own words; never copy text from a source.

Fields
- id: "<region>-<nnn>"
- site: site name as commonly spelled (Haghia Triada, Zakros, Khania, Phaistos, Knossos, Malia, Palaikastro,
  Petras, Tylissos, Gournia, Archanes, Pylos, Thebes, Mycenae, Tiryns, Midea, ...)
- building: building or area as published (e.g. "Villa", "Casa del Lebete", "Palace", "House of the Oil Merchant"); "" if site-wide
- room: room or deposit as published (e.g. "Room 23", "Magazine 104"); "" if not room-specific
- period: ceramic phase of the deposit (e.g. "LM IB", "LH IIIB2", "LM II-IIIA1")
- contemporaneous: "yes" if the deposit belongs to the destruction or use level of the site's tablets, "no" if earlier or later, "unclear"
- statement: one sentence, own words, what was found and where
- goods: list from the vocabulary below (what the find shows was stored, processed, produced, kept or used there)
- activity: list from: storage, pressing, cooking, feasting, weaving, dyeing, perfume_making, metalworking,
  pottery_making, herding, butchery, fishing, beekeeping, ritual, sealing, workshop, trade, residence
- evidence_type: find | installation | residue_analysis | archaeobotany | zooarchaeology | tool | raw_material | import | image
- strength: "direct" (the good itself or its residue, or an installation used only for it) or "indirect" (container type, tool, image)
- source: full citation (authors, year, title, journal or book, pages) of a published excavation report or peer-reviewed study
- url: link if the source is online, else ""
- note: anything needed to judge it ("residue identified by GC-MS", "quantity: 40 pithoi")

Goods vocabulary
grain, olive_oil, olives, wine, figs, pulses, aromatics (cyperus, coriander, saffron, herbs, resins), honey_wax,
sheep, goat, pig, cattle, horse, deer, fish_marine, wool, textile, flax_linen, purple_dye, perfumed_oil,
copper_bronze, tin, lead, silver, gold, ivory, stone_vessels, obsidian, timber, vessels (pottery for storage or
transport), chariots_wheels, weapons_armour, people_labour (rations, dormitories, work gangs shown by finds)

Rules
1. NEVER use what an inscription (Linear A, Linear B, hieroglyphic, seal legend) says, nor arguments that rest on
   reading tablets ("this room held the oil tablets"). Finds and installations only.
2. Only published excavation reports, specialist studies and peer-reviewed papers; no preprints, no blogs.
3. If unsure of the room, leave room "" and say so in note. If unsure a find exists, leave it out.
4. Absence is not a clue: do not write "no wine found".
