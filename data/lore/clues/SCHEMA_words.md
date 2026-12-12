# Word-level clue catalogue (Z214): schema

One JSON object per line (JSONL). A word-level clue is ONE attested practice, role, rite, event, animal, plant,
object or material that people of the period demonstrably cared about, shown by an image (fresco, seal or sealing
impression, relief stone vessel, figurine, painted pottery, larnax) or by finds (installations, tools, offerings,
deposits). Each clue names the CONCEPT a word could exist for. Written in our own words; never copy a source.

Fields
- id: "<catalogue>-<nnn>"
- concept: short English noun phrase for the thing a word would name ("bull-leaping", "saffron gathering",
  "crocus/saffron", "boxing", "procession", "libation", "lyre", "priestess", "double axe", "griffin", "agrimi (wild goat)",
  "ship", "octopus", "lily", "peak sanctuary", "feast", "sacrifice of a bull", "chariot", "boar's-tusk helmet")
- concept_class: activity | event_rite | role_office | deity_cult_symbol | animal | plant | object | material | place_type | dress_body
- medium: fresco | seal | relief_vessel | figurine | painted_pottery | larnax | find | installation | other
- site, building, room: as published ("" if unknown)
- period: ceramic phase
- statement: one sentence, own words: what is shown or found
- source: full citation (authors, year, title, journal or book, pages; CMS volume and number for seals)
- url: link if online, else ""
- note: anything needed to judge it

Rules
1. Never use what any inscription says (Linear A, Linear B, hieroglyphic), nor interpretations that rest on reading
   texts. Images and finds only.
2. Only excavation reports, catalogues (CMS, museum catalogues), specialist studies, peer-reviewed papers and books.
   No preprints, no blogs; Wikipedia only to find real sources.
3. Every clue needs a real, checkable citation. Never invent one. If unsure, leave it out.
4. One concept per clue; the same concept may appear in several clues (different sites or media) - that is wanted.
