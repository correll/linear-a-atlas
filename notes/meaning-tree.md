# Meaning tree: specification (draft, 22:40Z, 10 Dec 2026)

Owner's idea (22:32Z): draw a meaning for all words at once by a random walk down a tree of meanings. The first split is administrative vs religious; administrative then splits into goods families. Bias the draw with as many priors as possible, and judge each word on how meaningful its result is.

Status: specification only. No code has been run. It waits for the owner's go-ahead, then for the Linear B gate (Z136, below).

## What already exists, and what it taught us

- `analysis/co/meaning_anneal.py` (M4, M6) anneals all hidden words at once over flat classes. With coarse classes and a document commodity feature (M6), on Linear B it scores unary 70.5%, local 73.2%, annealed 72.8%, commonest 66.0%. Annealing adds nothing over local.
- The reason, M6: on Linear A the unknown words share a document in only 38 pairs, mostly through KU-RO. Their constraint graph is nearly disconnected, so a joint search has nothing to pass along.
- The tree must therefore add links between unknowns, not just a better search. A tree draw over the same disconnected graph would repeat M4.

## What the tree adds

1. **Document nodes.** Each document gets its own walk down the top of the tree (register, then goods family). Every word on the document is drawn under that document's node. Words are linked through the documents they share, including through names and frequent words, rather than only through direct word pairs. This is W5 / T6, which were queued and never run.
2. **Depth of resolution.** Each word reports the deepest node it reaches reliably, for example "administrative > grain" without a forced leaf. The flat method forced a fine class and was usually wrong.
3. **Priors on splits, not on leaves.** Each prior acts only at the split it bears on, so a weak prior cannot force a fine meaning.

## Tree levels

| Level | Split | Children |
|---|---|---|
| 0 | register | administrative, religious, other (labels, marks, names on objects) |
| 1a | administrative: what the line is about | goods families (grain, wine, oil and olives, figs, aromatics and spices, cloth and wool, livestock, vessels and metal, people), no goods |
| 2a | administrative: role of the word | party (person, place, title), term (total, owed, delivery, assessed), goods word (commodity name or qualifier) |
| 3a | term | total, owed, delivery, assessed |
| 1r | religious: formula slot | slot 1 (act or deity), origin, slot 2, slot 3 (offering), slot 4, slot 5, outside the formula |
| 2r | religious: role | deity, act, offering, origin (place or dedicant), epithet |

The religious branch reuses the Z131 board, with Z132's limits on slot 3 = offering, which rests on one table.

## Priors on each split

| Split | Prior | Source | Strength |
|---|---|---|---|
| register | object type: tablet, roundel or nodule vs libation table, stone vessel or metal object | corpus support, data/object_shapes.json | strong (Z123: the registers do not share words) |
| register | site and sanctuary context | data/find_context.json, lore cards | medium |
| goods family | goods signs on the same document | corpus | strong (Z33, Z109: within type a trend only) |
| goods family | scribe and tablet type | Z56, Z110, Z111 | strong within type |
| goods family | find context (HT 24 wool with loomweights; the wool tablet with the 45 noduli) | lore cards batches 1 and 3 | weak (one or two documents) |
| role | slot in the line, size of the number after it, position in the document | sentences.py rules, X3 | strong for terms |
| role | sealed documents lean to livestock | Y2 (Linear A lead, 11 documents) | weak |
| religious slot | formula order, origin slot | Z130, Z129 | strong |
| religious role | fused goods sign (SYZa2), votive repertoires | Z132, Z124 | weak (one table) |
| any | dictionary matches, deity names, lore domains | Z43, Z76, Z127 | none: all at chance, left out |

Each prior is a probability at its split, set before the gate run and written to `data/meaning_tree_priors.json`. Linear B patterns are evidence only. Linear B usage does not set any prior.

## The walk (move proposals)

- **State:** a node for every document at levels 0 and 1, and a node for every word down to its leaf.
- **Moves:**
  1. Re-draw one word's subtree below a random level. Sibling moves are proposed most often (weight 1/2 per level climbed).
  2. Re-draw one document's register or goods family. The words on it then move with it when they become inconsistent.
  3. Swap the leaves of two words that share a document.
- **Acceptance:** Metropolis with geometric cooling, as in meaning_anneal.py, with 20 restarts.
- **Brute-force option, the owner's "all at once":** draw complete assignments from the priors alone and weight each by its score (importance sampling). Then compare with the walk on the same budget.

## Scoring

- Tablet rules from sentences.py, with the strict knowns fixed (KU-RO, PO-TO-KU-RO, KI-RO, the crib persons and the 10 places).
- Agreement between a word's own leaf and its document's goods family.
- Formula order and slot rules on religious documents.
- Consistency of a word across its documents: one meaning per word type, with variants of one stem (Z41 families) sharing their level 0 and level 1 nodes.
- A weight on each term, tuned on Linear B only.

## Output: depth of resolution

For each word: the share of restarts, or of weighted draws, that agree at each level, and the deepest level where that share is at least 0.8. For example, "KU-RO: administrative > term > total (0.97)" and "SA-RA2: administrative > goods? (0.6), stops at level 0". This is the "individual meaningfulness" check: a word counts as read only as deep as the restarts agree.

## Linear B gate (Z136, pre-register before any run)

- **Data:** Linear B words with known classes (hand key and series key, as M4), mapped onto the tree.
- **Sparsity:** 30% hidden, plus an 80% condition that mimics Linear A.
- **Splits:** 20 random splits.
- **Pass:** the tree's accuracy at the deepest level it claims (0.8 agreement) beats both the flat annealing (M6 coarse) and the local baseline, by a paired test over splits, p < 0.05. Its calibration must also hold: words it claims at 0.8 should be right at least 75% of the time.
- **Fail:** Linear A is not run.
- **Check that the gain is real:** repeat with the document nodes removed. If the gain disappears, the document links did the work, not the tree.

## Open choices for the owner

- Whether "other" stays at level 0, or names on objects go under religious.
- How fine to make the goods families.
- Whether the brute-force sampler or the walk is the primary method.

## Results (23:43Z)

The owner said "keep going, make your own choices" (23:38Z). My choices: names on objects stay under 'other', the eight goods families plus 'none', and the walk as the primary method. The prior sampler was not run.

- **Z136 (cooled walk, 20 restarts):** fails. Mean correct depth: tree 1.42, flat annealing 1.36, local 1.40. Tree vs flat p 0.068, tree vs local p 0.20. Cooled restarts agree on almost every word, so the 80% rule never held back a claim, and claims were right only half the time.
- **Z136b (posterior sampling at temperature 1, the fix):** fails. Tree 1.41, flat 1.37, local 1.40 (tree vs local p 0.39). The tree's claims are right 65% of the time, against 58% for the others, still under the 75% bar.
- **Baseline:** claiming 'administrative > party' for every word scores 1.31. Every method is only a little above it.

**What it means:** on Linear B the tree is no worse than the alternatives and somewhat better calibrated. Document nodes help slightly (+0.035 depth). Still, no way of searching adds information the contexts don't already have. Before Linear A gets a tree run, the likelihood has to admit it is uncertain: occurrences of one word are not independent. One option is to count a word's evidence as at most a few effective occurrences, fixed in advance. The other is to add genuinely new links between words, such as scribe profiles (Z137) or stems shared across registers.
