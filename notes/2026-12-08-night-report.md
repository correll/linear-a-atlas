# Night of 7–8 December: what was done

For the owner, in the order it matters. Details and numbers are in the findings (site: Findings, filter
'Recent' or 'Strongest'), `notes/2026-12-07-offline-tests.md` and `notes/big-picture.md`.

## Made more solid

- **10,000 permutations everywhere.** Every permutation test behind a p-value in the findings was re-run at
  10,000 draws or more (ledger `data/perm10k.json`). No conclusion crossed p 0.05. Several floors fell
  (0.0005 → 0.0001); some results strengthened (A-/JA- stems 0.013 → 0.004; I- prefix 0.005 → 0.0003).
- **One correction.** D~R alternation: the old null gave every consonant pair the same expectation. With each
  consonant's frequency kept, D~R is 1.5× (p 0.07), 26th of 190 pairs. Davis's D~R is a weak lead at best.
- **One upgrade.** Prefixes standing out as much as suffixes (unlike Greek) now holds: A- stands out on both
  transcriptions.
- **KI-RO** (lists of persons with one unit each) now holds: the within-tablet comparison (entries after vs before KI-RO) survives leaving out any tablet.
- **Vowel positions refined**: the word-final excess is e alone (+0.19, both transcriptions); o is rare in every position. Greek Linear B's late vowel is o; Cypriot Greek gets a late e from writing final consonants with -e, so a spelling device is one possible cause; but e-signs are also the likeliest to be added to whole words (2.7× chance vs 1.8–1.9× for a, i, u; p 0.004), which points to an ending.
- **Rations** re-counted once per tablet with faces merged; still hold (grain:oil p 0.001).
- New filter **Strongest** on the Findings page: holds, survives the correction across all findings, 3+
  robustness checks, none weakening (8 findings).

## Power audit of negative results

- Word endings vs role: the same test on Greek (which marks case) finds the link in only 18–28% of samples of Linear A's size, so the Linear A null result says nothing about case marking.
- Keftiu spell (4 words) and 'names of Keftiu' (random names match 5 in 7) cannot decide anything: set from 'against' to 'open'; their links in the hypothesis graph removed.
- Name endings beyond the lists: words predicted as persons from usage alone (model without the ending feature) do not show the -RE/-RU excess (2 of 21 vs 2 of 34; any -U leans the same way, p 0.06). Weak check (55 words), but the -RE/-RU pattern remains a Haghia Triada list feature so far.
- Place-name look-alikes: the test would need 18–41 of 164 look-alikes to be genuine to detect them; it rules out many, not a few.

## New results

- **roles3** (holds): a word's kind (person, place, transaction term, formula word) is predicted from its usage
  — 71% against 26% shuffled, judged against labels from outside Linear A; Linear B control 46% vs 25%. No one
  kind carries it. Persons known from Linear B get small numbers (median 2) after them.
- **vocabbench** (open): a test bench that scores any proposed vocabulary on every document against
  frequency-matched words and against shuffled meanings. Published meanings from outside Linear A pass as a
  group (p 0.0006); single words rarely can. Libation glosses cannot be tested beyond their findspot. Works on
  Linear B with known meanings.
- **goodslexicon** (holds): a word's place on the document is learnable from half the documents (68% vs 35%,
  100 of 100 splits); its goods are not (+0.15 vs Linear B's +0.50 at equal size). Linear A writes goods with
  signs; words are people, places and transactions.
- Earlier in the night: **greekadaptation** (holds; Knossos writes Minoan names with a Greek -o, 13 vs 1.6) and
  **chdiscstructure** (open; Hieroglyphic words built like Linear A words, the Disc's not).

## Answer to "when can we guess a vocabulary?"

For kinds and roles: now (roles3, role lexicon, bench). For meanings: only totals, persons and places can be
checked, and only in groups; goods meanings cannot be learned from this corpus. Decisive progress on meanings
needs a bilingual, more personnel lists outside Haghia Triada, or the KN Zg 57/58 readings.

## Tried and dropped

Goods-loan words between Linear B and Linear A (no power even within Greek); suffix vs role (6 pairs);
classifier order in two-word entries (18 entries); fraction values from KU-RO totals (4 usable totals). Lead
kept in notes: words ending in S-series signs look like place names (5 of 8; fits pre-Greek -s(s)- toponyms).
