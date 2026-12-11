# Design: a lore repository per culture, and known-answer tests with each (11 Dec 2026)

Owner, 11 Dec, after Z153e: "when testing the method on Linear B, we will need
different lore that is appropriate to Mycenaean culture. We should also try this on
other languages with a dedicated lore repository."

Status: design only. Nothing here is pre-registered and nothing has been fitted. Every
test below gets its own key file, committed before any fit, as usual.

## 1. Why the Z153 series cannot stand as the test of the lore

Z153-Z153e changed the corpus to Linear B but kept the Minoan lore: the 36 concepts of
`data/lore_statements.json` (23 accounts, 13 religious) and the class statements of
`z147_factors.py` (U3, L47, G02, U10). The tests therefore checked the *model* on a script
with a known answer, but checked the *lore* only as a foreign import. Two consequences:

- Concepts that Mycenaean tablets need are missing: chariots, wheels, armour and weapons,
  bronze allocated to smiths, land plots, sheep flocks counted by shepherd, women and
  children on rations, perfumed oil, spices. Their words fall into the nearest Minoan
  concept or into 'person', which is what Z153e's rules-only result showed (every bound
  word went to 'person').
- Some Minoan statements (peak-sanctuary libation formula, Syme, roundels) have nothing
  to bind on Linear B tablets, so the lore that entered was a thin, broad subset.

So the right test of the *method* (model plus lore) is: write lore for the test culture
the same way the Linear A lore was written, freeze it, then run the Z153 grid.

## 2. One lore repository per culture, one schema

Proposed layout (inside the atlas unless the owner prefers sibling repositories like
`../linear-a-lexicons`):

```
data/lore/<culture>/concepts.json     concept inventory, each concept mapped to one of the 5 kinds
data/lore/<culture>/statements.json   same fields as data/lore_statements.json
data/lore/<culture>/rules.json        class rules compiled from statements: condition on observables, concept set, weight
data/lore/<culture>/SOURCES.md        bibliography; what was checked in which text
```

`minoan/` is the existing lore (pointers to the current files, not moved). The model
code reads concepts and rules from the repository, so the same script runs on any corpus;
the five kinds (person, place, transaction, religious, goods) stay fixed so scores compare
across scripts.

Each statement keeps `status`, `verified`, `source`, `observable`, `effect`, and gains
one new field, **`provenance`**:

| provenance | meaning | allowed in the blind arm |
|---|---|---|
| `A` archaeology | findspots, architecture, objects, iconography, faunal and botanical remains | yes |
| `P` pictographic signs | what a logogram depicts (the Linear A lore's L02 does this) | yes |
| `N` neighbour analogy | practice in a related, read archive (for Linear A: Linear B; for Linear B: Near Eastern palace archives such as Ugarit, Alalakh, Nuzi) | yes |
| `T` the test texts read | anything known only because the script was deciphered | no: informed arm only |

## 3. The blindness problem (the hard part, flagged, not solved)

Linear A lore is A + P + N by construction: nobody can read the texts. For a deciphered
script almost everything we know about the culture's administration comes from reading
those very texts, and every possible lore author (the owner, me, any language model) has
read about them. Mycenaean "culture" knowledge leaks the answer key unless it is
policed. Proposed safeguards:

1. **Provenance rule.** Every statement in the blind arm must cite a source whose claim
   does not depend on reading the tablets (an excavation report, an iconographic study, a
   Near Eastern edition). Statements that fail go to `T`.
2. **Form rule.** Statements may name concepts and observables only (sign families,
   positions, findspots, numbers), never a word of the test corpus. Word-level lore stays
   what it is now: a random fraction f of the answer key, simulating known words.
3. **Concept inventory from pictograms plus archaeology.** The Mycenaean concept list is
   built from the logogram repertoire (what the signs depict) and the excavated contents
   of the archive rooms and storerooms, not from glossaries.
4. **Two arms.** Blind (A + P + N) is the primary test of the method. Informed (adds T)
   is a ceiling: how far good lore could carry the model if it were perfect. The gap
   between them measures how much the method depends on knowledge that Linear A cannot
   have.
5. **Freeze and audit.** The repository is committed before any fit; the owner (or a
   second reader) marks each statement's provenance independently; disagreements go to
   `T`.

A related leak already in Z153-Z153e: the **series letter** feature. Linear B series
(Da, Fh, Sc, ...) were assigned by editors who read the tablets, largely by subject.
Linear A has no such classification. The blind arm should replace series with
observables (logogram family, tablet shape, findspot room). Z153 used series and still
failed, so dropping it should make results worse, not better; it is still a leak to
close.

## 4. Mycenaean lore: what a blind repository could contain (sketch, not frozen)

- A: Pylos archive rooms by the palace entrance; oil magazines with stirrup jars and
  sealed jars; Knossos deposits in distinct rooms (arsenal, workshops); Thebes; sealings
  with logograms attached to goods. Frescoes with tribute and offering processions.
- P: logograms depict men and women, sheep, goats, pigs, cattle, horses, chariots and
  wheels, swords and corselets, cloth and wool, oil, wine, grain, figs, bronze, gold,
  vessels; these give the goods concepts and the 'workers' concepts directly.
- N: Near Eastern palace archives list personnel with rations, land held by officials,
  craftsmen issued metal, offerings to deities in the same accounts as goods: classes of
  entry, never words.
- Class rules then take the Linear A form (condition on observables, concept set,
  weight), but with Mycenaean concept sets, which are narrower than U3/G02 and so should
  not collapse onto 'person'.

## 5. Other scripts with a known answer

A useful test corpus needs: word-level kind labels (the answer key), administrative
records with numerals and commodity signs (Linear A's register), an open licence, and a
culture whose lore can be written from A + P + N sources.

| corpus | answer key | register | access | verdict |
|---|---|---|---|---|
| Linear B (KN, PY) | `analysis/lb_gold.py` | accounts | offline (aegean) | redo with Mycenaean lore (Z155) |
| Sumerian administrative texts, Ur III / proto-cuneiform (ORACC, CDLI) | ORACC lemmatisation tags PN, GN, DN, N, V: the five kinds almost for free | accounts with numerals and commodity signs: the closest structural match to Linear A | ORACC JSON, CC BY-SA; needs a download (owner's go-ahead) | best second script (Z156) |
| Cypriot syllabary | readable; key to be built | dedications and funerary texts, few accounts | offline (aegean) | tests the religious side only; weak for accounts |
| Ugaritic administrative texts | lexicon on disk (`../linear-a-lexicons/lexicon_uga.tsv`), corpus not on disk | accounts | licence unclear | possible later |
| Cretan Hieroglyphic | none (undeciphered) | accounts, seals | owner to supply | not a known-answer test; stays Z154's role |

Sumerian also has the same blindness problem as Linear B (Mesopotamian economic history
is read from these tablets), so it uses the same provenance rule. Its archaeology (temple
and household archives, sealings, ration bowls) and pictographic origin of the signs make
an A + P lore repository feasible.

## 6. Proposed tests (to be pre-registered one at a time)

- **Z155** Linear B with a blind Mycenaean lore repository: the Z153e grid and pass rule
  (EM + word lore + class lore as primary, anchors-only as secondary), series replaced by
  observables, plus the informed arm as a ceiling. Prediction to be written into the key
  file after the repository is frozen.
- **Z156** Sumerian administrative texts with a blind Mesopotamian lore repository, same
  grid, subsampled to Linear A's size in recurring occurrences.
- Only if a blind arm passes on at least one known-answer script do the Z147-family
  Linear A outputs count as validated.

## 7. Decisions for the owner

1. Where the repositories live: `data/lore/<culture>/` in the atlas (default) or sibling
   repositories.
2. Who writes the blind lore and who audits provenance. I can draft from cited sources,
   but I know the Linear B readings, so an independent provenance check matters.
3. Go-ahead to download ORACC Ur III data (licence CC BY-SA) for Z156.
4. Whether to drop the series-letter feature in all Linear B tests from now on.
