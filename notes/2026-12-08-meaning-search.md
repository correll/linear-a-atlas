# Meaning search (owner's proposal, 8 Dec morning)

Proposal: map a subset W of possible (English) concepts onto the Linear A vocabulary V, score the whole corpus for
whether it makes sense, and improve the mapping by local search; word kinds make this tractable.

## Plan

1. Blind calibration on Greek: the same pipeline on Linear B with meanings hidden, at Linear A's size.
2. Kinds first (person, place, title, goods, transaction, function, qualifier, religious), then meanings within a
   kind only where a hard check exists (arithmetic, goods signs, geography, findspot, quantities).
3. Every score against controls: answers shuffled; scrambled corpora.

## Results so far (finding `meaningsearch`, open)

- Gold kinds for 191 frequent Knossos/Pylos words: `analysis/lb_gold.py`.
- Step 1 (`analysis/meaning_search.py`): usage profiles + kind-to-kind transitions as the score. Pylos → Knossos at
  Linear A's size: 21% → 28% after local search (shuffled 18%); Knossos → Pylos 15% → 16% (12%). Weak even within
  Greek. Linear B kinds carried to Linear A: 41–55% on 22 outside-labelled words (shuffled 11–18%): persons and
  places transfer, totals and formula words do not.
- Step 2 (`analysis/meaning_search_semi.py`): Linear A's own labels 67% (leave-one-out); adding Linear B
  prototypes 62%; adding local search on Greek transitions 60%. Greek priors cost a little: Linear A accounts are
  bare lists (finding `docframe`), Greek documents are not.
- Step 3 (`analysis/total_words.py`): arithmetic as the check for 'total': only KU-RO (4 of 12 checkable, p 0.002);
  no second total word.

- Step 4 (`analysis/kind_ensemble.py`): 2,000 bootstrap fits give each frequent word a kind with a confidence: 6 of 55 words ≥90%, 34 ≥70% (scrambled corpus: 0 and 19). The model knows only 4 kinds (Linear A has no outside labels for goods, titles or qualifiers), so vessel words come out as transaction terms.

- Step 5 (`analysis/list_homogeneity.py`): lists are one kind of word (Linear B 79% of entry pairs vs 27%; Linear A 71% vs 51%, p 0.05). Spreading kinds along lists is 72% right in Linear B (leave-one-out, vs 34%); in Linear A it gives 111 mostly once-used words a kind (98 persons, 13 places). This reaches the 84% of word types used only once, which usage profiles cannot.

- Step 6 (`analysis/combined_kinds.py`): usage fit + list fit, local search over all 953 types. On the 42 labelled (mostly frequent) words the list term costs accuracy (74% → 67%); scrambled corpus 45% / 31%. Result: 393 words get a kind (322 persons, 37 places, 33 transaction, 1 formula); 560 stay open, 129 of them once-used words on offering objects. Use usage for frequent words and lists for once-used ones.

- Step 7 (offering texts; **known in the literature** — Facchetti 1999 'dedicating position', Thomas 2020 'subject' slot, Davis 2014/2026 dedicants; JA-DI-KI-TU was already compared with (j)a-di-ki-te-te by Facchetti): the word after A-TA-I-*301-WA-JA is a different word at every sanctuary (13 words in 14 inscriptions, used once each), while the fixed formula words recur at 3–5 sites: the second slot is the variable one (place, deity or dedicant). JA-DI-KI-TU at Iouktas joins A-DI-KI-TE(-TE) at Palaikastro as a Dikte-like word.

- Step 8 (`analysis/doc_score.py`): per-artifact score = how well each word's kind fits its slot (head, entry, close, inside, phrase, offering), as pointwise information learned from the labelled words, mapped to 0–1 (0.5 = chance). Global = power mean with exponent −2, so one gibberish artifact pulls it down hard; also geometric mean, minimum, share below chance. Linear A combined kinds 0.46 vs 0.22 shuffled (p 0.001); Linear B gold 0.49 vs 0.41 (p 0.005); stable for 3–6+ words. Worst Linear A artifacts: ZA Zb 3, PK Za 11, PK Za 12, SY Za 2 (offering texts).
- Step 9 (`analysis/score_search.py`, `analysis/score_search_prior.py`): local search on that score. Blind Greek: the search pushes the score to 0.57, above the true kinds' 0.38, with 14% recovery (chance). Anchored by usage fit and the expected kind mix: 21% → 24%. **The score can be gamed; the truth is not its optimum.** Acceptance test for any score from now on: on Linear B, the true reading must outscore everything the search finds.

- Step 10 (`analysis/truth_test.py`): on Linear B the kinds a search finds predict *held-out* documents better than the true kinds (10 of 10 splits; −3.20 vs −3.64 per occurrence; shuffled −4.00); the search moves 72% of words off their true kind. With 10–90% of words fixed at their true kind, the rest are recovered at 20–31%, no better than guessing the commonest kind (24–29%). Usage-based 'sense' scores reward usage classes, not meanings.

- Step 11 (`analysis/cognate_scan.py`, owner's go-ahead to download word lists): Linear A words read with Linear B values matched to 14 public lists (ancient-scripts-datasets: Wiktionary, eDiAna, Palaeolexicon; Greek from the Linear B–Greek list of Luo et al. 2019), each word reduced to what the syllabary can write. Strict match on Linear B: Greek 5.0× chance when the Greek list contains the tested words, **1.30× (p 0.16) when they are held out** (stricter hold-out: every Greek form of a sampled word removed). Power: on words from all Linear B sites the held-out excess is 2.15× (p 0.0004) at Linear A's size, 2.6× at 3× — Knossos words are name-heavy, like Linear A's. Linear A: Greek 1.51×, Hattic 1.46×, Hurrian 1.29×, others ≤1.24×. The method cannot identify even Greek honestly at this size, so the Linear A numbers say nothing either way. Loose (consonant-only) matching gives excess for every language on both scripts: real words resemble real words. Lists stay outside the repo (CC BY-SA sources); only counts and short examples are in data/. Prior work: the same dataset repo ships a phonetic-prior run on Linear A vs 18 languages (Phrygian first, Hittite last); its own validation ranks Latin last of five for Oscan, so the ranking is not evidence.

- Step 11b: an independent 2,000-word Ancient Greek list (phonetic-prior validation set, not from Linear B) matches Linear B words only 1.39× chance (all sites, p 0.07) and 1.28× (Knossos, p 0.10); Linear A 1.13×. Word-by-word matching cannot find Greek even in Linear B at this size.

- Step 12 (`analysis/profile_match.py`): whole sound profiles (vowels, consonant classes, final vowel, length, vowel-initial). Linear B → a Greek list closest in 100% of 1,000 resamples, independent list 0.12–0.17 vs next language 0.63. Linear A: Lycian 0.20, Hittite 0.22 … Greek 0.39 (9th); o/u merged: Greek 3rd (0.24); sounds only: Hurrian; structure only: Lycian, Hittite. Unstable, and nothing fits Linear A as Greek fits Linear B. Length/ending features depend on how lists were compiled (stems, citation forms).

- Step 13 (`analysis/name_profiles.py`): personal names. Linear A persons (246) vs Linear B persons (Pylos 123, Knossos 87) vs Hittite-archive names (2,137; BONUS_SCRIBA, from Laroche). All features: Hittite-archive 0.30, Knossos 0.68, Pylos 0.76 (Pylos–Knossos 0.19). o/u merged: 0.28 / 0.37 / 0.51. Without vowel features: Knossos 0.09, Hittite-archive 0.14, Pylos 0.29. Vowels make Linear A names look cuneiform-like; consonants and length make them look like Knossos names (Minoan names in Linear B, finding D1). Splitting the Hittite list by Hurrian/Luwian name elements is not usable (the elements dominate the profile).

- Step 13b (owner allowed the download): PNA network node list (Jauhiainen & Alstola 2022, Zenodo 6220409; 17,387 persons, language of each name as PNA gives it). Sets of 40 names: Linear A persons closest to Egyptian (0.25), Iranian, Anatolian (0.29), West Semitic (0.30), Elamite, Aramaic (0.32), Hittite-archive (0.33); Phoenician 0.46, Akkadian 0.52, Pylos 0.75. Power check: a half-set finds its own other half 96% (Akkadian), 94% (Hittite archive), 100% (Pylos), 0–59% for the small sets. Knossos names pick Pylos 100%. Linear A names are 'non-Greek, non-Akkadian, in cuneiform-like spelling', no single language. Name profiles have reached their limit at this size.

- Step 14 (`analysis/kind_calibration.py`): calibration of the kind ensemble's confidence. Leave-one-out: Linear A ≥0.9 → 13/13 right, 0.7–0.9 → 73%, 0.5–0.7 → 62%, <0.5 → 40%; Linear B at Linear A's size: 90%, 69%, 42%, 29%; shuffled labels: one ≥0.9 call in 420. Shares ≥0.9 are honest; lower ones overstate. Knowledge graph: new fact `kind_calibrated` for the 34 words with ≥70% (note gives the Linear B hit rate). Not added to the convergence rule (same evidence as `usage_suggests`).

- Step 15 (`analysis/list_calibration.py`): list-spread kinds by evidence strength. Linear B with 42 known neighbours: 1 vote 61% (mixed 27%), 2 votes 89–95%, 3+ 72–78%. Linear A: 89 of 111 words on 1 vote, 18 on 2+. `list_suggests` facts now carry the matching Linear B hit rate.

## What this means for the proposal

The score is everything. Usage profiles and kind sequences are too weak a score, even in Greek; Greek document
structure misleads on Linear A. The usable signal is in hard checks, and each check covers few words: arithmetic
(totals: KU-RO), goods signs (but goods words are not learnable here), geography (places), findspot (formula
words), quantities (persons). Next steps:

- A combined score over all hard checks with Linear A's outside labels as anchors, and an ensemble of searches to
  show which words get a stable kind and which stay open (the deliverable is per-word uncertainty).
- A scrambled-corpus control for every score.
- Concept inventory per genre (accounts vs offering texts) from Linear B and Near Eastern archives, for the
  meanings step; emotions and abstract words are not expected in either genre.
