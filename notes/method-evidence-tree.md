# Method: joining lore priors and word-type statistics in one evidence tree (12 Dec 2026)

A recipe another group can follow to combine (a) what archaeology, pictures and neighbouring archives say about a
society ("lore") with (b) the statistics of how signs and words are used, in order to assign meanings to the signs
and words of an undeciphered administrative script. Theory and sources: `reports/Evidence trees for decipherment
priors.md` (notes in `research_notes/Evidence trees for decipherment priors/`). The lore-to-factor map is
`data/lore/factor_map.json`, built and checked by `analysis/co/factor_map.py`.

## 1. The model

The tree is a **constrained log-linear model on a factor graph** (a Constrained Conditional Model, Chang, Ratinov
and Roth 2012; a Markov random field with hard constraints). Hidden variables:
- g_s: the good (or "other") meant by each unknown commodity sign s;
- c_w: the class of each word type w (person, place, official, transaction, total, qualifier, religious, goods);
- t_d: the genre of each document d (rations, livestock, land, offerings, equipment, other).

Observed: the signs, numbers, measure signs, word positions, findspots, archives, scribes.

The score of a full assignment y = (g, c, t) is

    S(y) =  Σ_s log P0(g_s)                                     L1 inventory / abundance prior
          + Σ_s η(n_s) Σ_{uses u of s} λ_W log P(unit_u, size_u, sex_u | g_s)          L2 writing
          + Σ_d λ_R · 1[F(g) of d's signs ∈ G(room_d)] + Σ_d log P(t_d | signature_d)    L3 document
          + Σ_{s,s' on one document} λ_C log P(g_s' with g_s)                         L4 together
          + Σ_w η(n_w) Σ_{uses u of w} log P(slot_u | c_w)                             L5 slot
          + Σ_w Σ_{rules r that fire on w} α_r · 1[c_w ∈ C_r]                          L6 word (labelling functions)
          + Σ_{d, w on d} log P(c_w | t_d)                                            genre <-> class link
    subject to   Σ_s 1[g_s = ℓ] ≤ 1 for every good ℓ (one-to-one)                      L7 global
                 numerals and measure signs are not goods; a total equals the sum of its entries

and P(y | data) ∝ exp S(y). Every term is a log likelihood ratio of something seen given a hidden label, so a term
that sees nothing adds 0 and weak terms can be stacked without drowning strong ones.

**η(n) is the tempered join.** A sign used n times does not give n independent pieces of evidence (the uses share
a scribe, a series, a formula). Each item's summed evidence is scaled to n_eff = n / (1 + (n − 1) ρ), i.e. multiplied
by η(n) = n_eff / n. ρ is a single dependence parameter, fitted on known-answer archives by **log score** (not exact
accuracy, which is too noisy: Z200). Fitted value: ρ = 0.2 (Z201), about 5 effective uses per sign. Plain summing
(ρ = 0) is grossly overconfident (log score −340 vs −2.7 at Pylos); plain averaging (ρ = 1) throws away evidence in
large archives (Z199). This is the generalised-Bayes / power-likelihood result (Bissiri, Holmes and Walker 2016;
Grünwald and van Ommen 2017): with a misspecified, dependent likelihood the right learning rate is below 1.

## 2. Two kinds of prior, one currency

- **Linguistic priors** (word-type statistics) are *likelihood tables*: P(slot | class), P(unit | good),
  P(number size | good). They are learned on a deciphered archive or, when the format differs (G11, R3b: slot
  conventions do not transfer between Linear B archives), inside the target archive from its own anchors.
- **Lore priors** are *statements* (data/lore/*/statements.json): one fact each, with a source, a status (secure,
  contested, assumption) and the observable it predicts. A statement is not a number; the method turns it into one or
  more factors, one per layer where it predicts something.

Both end up as terms of S(y), so they are combined by addition in log space with one weight per factor.

## 3. Encoding a lore statement: walk the tree

For every statement, ask the seven layer questions in order and write one cell per layer
(`data/lore/factor_map.json`, `rows[*].layers`). A cell is either an encoding or `none` with the reason.

| Layer | Question | Typical form |
|---|---|---|
| L1 inventory | Does it say which goods / classes / genres exist, or how common they are? | `label_set`, `prior` (abundance band), `expectation` (aggregate share) |
| L2 sign | Does it say how the good is written: picture, measure system, sex mark, size of numbers? | `hard` (pictograph), `likelihood` (unit, size) |
| L3 document | Does it say what a room, archive, object or kind of document holds? | `group` (room -> kind), `prior` (genre) |
| L4 together | Does it say which goods are recorded together? | `pairwise` |
| L5 slot | Does it say where a kind of word stands in an entry (heading, entry, total, after a goods sign)? | `lf` |
| L6 word | Does it say what a word that behaves so-and-so over all its uses is? | `lf` |
| L7 global | Does it constrain the whole assignment (one-to-one, arithmetic, definitions)? | `capacity`, `hard` |

Choose the **weakest form the statement supports** (Ganchev et al. 2010; Mann and McCallum 2010):
1. `hard` only for definitions read off the script itself (a sign that depicts a man counts men; numerals are not
   goods; a total is the sum). Never for an archaeological fact.
2. `expectation` (posterior regularisation with slack) for aggregate claims about shares: "the religious register is
   present but small", "staples are most of the entries".
3. `group` for statements about a **kind** of good (liquid, livestock, equipment): exp(s · 1[F(g) ∈ G]). It moves
   probability between kinds and never inside one.
4. `prior` for abundance bands and genre frequencies.
5. `likelihood` for statements about how goods are written, with the table learned from data and the lore only
   fixing which observable to look at.
6. `lf` (labelling function) for per-word rules ("a word before a people sign is a person or a group"). It votes a
   class set when its condition holds and **abstains** otherwise; its accuracy is learned on a known archive
   (data programming, Ratner et al. 2016/2019; Dawid and Skene 1979).

### Images and other evidence that an activity existed (added 12 Dec)
An image or find shows that an activity existed (bull sports, boxing, processions, saffron gathering). It enters:
- L1 as a label (genre, word class, good) by **presence only**: how many works survive measures preservation and museum
  selection, not frequency (Minoan G02). An 'other/unattested' label keeps reserved mass, because lack of lore is not
  absence (G01). Boxing (two works) is therefore exactly as likely as bull sports (three works).
- L3 as a genre prior **multiplied by the record channel**: P(topic on a clay account) = P(topic) x P(clay | topic).
  Each statement carries a `channel` field (clay, perishable, votive, unknown). Bull and cult imagery went to sealings
  of perishable documents (finding I2), and dedicatory texts to stone and metal votives, so their topics get little
  weight on clay accounts. Without this factor the tree would look for bull words in grain accounts.
- L4-L6 through the merged pair and word-rule factors (people with grain, vessels with people, role words heading
  participant lists, persons counted one each).

## 4. Double counting: one source, one factor

Every statement carries an **evidential root** (excavation, zooarchaeology, iconography, pictograph, numerals,
neighbour archives, geography, assumption, reading). Two statements with the same root that act on the same layer
target are one factor, not two (`factor_id`; e.g. all room statements -> `M_room`; A08/A10/N04/P09 -> `M_writing`;
G01/A12/N08 -> `R11_both_archives`). Statements with different roots that agree are also merged when the factor's
table is learned from data and the lore only sets which observable to use (the lore cannot add strength the data
did not give). The checker in `factor_map.py` fails if two same-root statements act on one layer as separate,
unmerged factors. Current map: 64 statements x 7 layers, 40 merged factors, 0 double-count flags.

Text-derived statements (T*: facts known only because the script was read) form the **informed arm** and are never
priors for the undeciphered script. They are used to show what perfect lore would add, as an upper bound.

## 5. Weights

- Fixed a priori, before any test: 1.0 for likelihood and group factors (trust the tables as learned), 0.5 for
  labelling functions, 0.7 for the together term (as used Z179-Z201). Never tuned on the test archive.
- If enough known answers exist (Linear B: hundreds of words, ~25 goods per archive), learn per-factor weights
  out-of-fold on one archive and apply them to another, non-negative, shrunk toward the a-priori values.
- With few known answers (goods: ~10-25 per archive), fit **only** ρ (and at most one temperature) on held-out
  archives by log score. Report the weights used and their sensitivity.
- Tables counted on a known archive enter as a Dirichlet update of the lore table, P = (κ·P_lore + counts)/(κ + n),
  one table at a time, and only tables that pass a transfer check between two known archives (Z204: measure mix
  fails, size mix passes for small archives). Lore and counts on the same table are ONE factor, never two.

## 6. Inference and output

- Unary factors only: exact MAP by the Hungarian algorithm (one-to-one) per archive.
- With pairwise factors: ILP, or two rounds of mean-field followed by Hungarian (as Z195-Z201).
- Marginals: from k-best assignments or swap-move sampling under the one-to-one constraint.
- Output per unknown sign: the MAP good, its marginal, the margin to the runner-up, and the **kind-level** posterior.
  Name a specific good only if its marginal exceeds 0.5; otherwise report the kind and abstain on the good.
  Kind-level lore (rooms, goods recorded together) cannot choose between goods of one kind (permutation symmetry,
  Z194, Z198); only good-level factors (writing, abundance) or elimination by the one-to-one constraint can.

## 7. Validation protocol (on scripts whose answers are known)

1. **Pre-register** each run (data/zNNN_key.json with a `date -u` timestamp, committed before the run): the archives,
   the factors switched on, the weights, the pass rule.
2. **Test beds**, at the target's size: Linear B Pylos, Knossos, Thebes, Mycenae+Tiryns; Sumerian ED IIIb (Z156);
   proto-cuneiform (Z192, awaiting the CDLI download). The target script is scored only after the gates pass.
3. **Three fits side by side**: prior only (lore factors, no corpus statistics), data only (linguistic factors, no
   lore), joint. The joint fit must beat both; otherwise the lore (or the data) carried nothing.
4. **Ablation**: leave each factor out in turn; **control**: shuffle each factor's lore (rooms between rooms,
   abundance bands between goods, pairs between goods), 1,000+ draws.
5. **Scores**: exact accuracy (top-1), log score, Brier score, and the calibration (Cox) slope stratified by number
   of uses. Fit ρ on log score only.
6. **Replication**: a factor counts only if it helps in at least two archives (Z197: rooms and co-occurrence helped at
   Pylos and nowhere else; abundance helped everywhere).
7. **Blind vs informed arm**: run once with only blind statements, once with the informed ones added; the gap is
   what better lore could buy.

## 8. What the tests have shown so far (Z193-Z201)

- The join matters more than the number of layers: summed writing + abundance evidence lifts both Linear B palaces
  to 0.30-0.33 exact vs 0.17-0.20 averaged (Z198, Z199); tempering with ρ = 0.2 gives the best log score at Pylos
  and Thebes and 0.364 exact at Pylos (Z201).
- Abundance (L1) helps at every archive; rooms (L3) and goods-together (L4) helped at Pylos only and did not
  replicate (Z195-Z197).
- Room evidence alone sends oil to whichever sign sits in oil rooms (Z194): kind-level factors need a good-level
  partner.
- Small archives still prefer averaging on exact accuracy (Thebes, Mycenae+Tiryns, Z201): with few uses the
  tempering parameter is poorly determined.
- Exact accuracy has ties: goods with identical lore tie under permutation, so a single Hungarian run reports an
  arbitrary tie-break (Z202). Report exact as the mean over random tie-breaks (Pylos lore 0.327, not 0.364).
- Statistical priors from another archive (Z202-Z204): tables counted on one palace are WORSE than the hand lore at
  the other palace, because which measure sign follows a good does not transfer between archives; counted size mixes
  help the small archives; a single fitted weight for the counts does not carry (Z203). So the statistical prior is
  combined table by table, each table checked for transfer between known archives before it is used, not with one
  global weight.
- Lore written after seeing the answers is an upper bound (Z205: the Mycenaean goods lore resembles the pooled counts of
  both palaces, and counts that include the test palace beat it). Rule: lore must be written, frozen and committed
  before its author sees the target archive's counts; lore that fails this is reported as an informed arm only.
- Smoothed counts from related archives (alpha fitted by log score, Z206) replace hand lore at the writing layer for
  small archives, but not between large archives with different recording habits.

- Word layer (Z207-Z208): lore rules about word kinds ('a word before a people sign is a person or a group', 'a word
  in both archives is not a name', 'a heading names a place or office') carry almost no information on Linear B, even
  with accuracies learned inside the archive (balanced 0.27-0.30, chance 0.20), and their accuracies do not transfer
  between palaces. At the word layer, lore supplies the label inventory only; kinds come from within-archive
  statistics learned from anchors.

- Linear A goods (Z209-Z211): the Minoan lore beats every Linear B-counted prior on the 10 known goods, robustly (Z210),
  and its whole lead comes from general knowledge (crops measured, animals counted with sex marks); its size brackets
  add nothing. Use the general-knowledge rungs only.

- A clue's hit rate must be measured on the words the model actually gives it to. A rate measured on all
  words overstates a clue used only when stronger clues are absent (X2c-X2d: list votes outside unit lists 0.72
  vs 0.86 stated; entry slot without other clues 0.49 vs 0.83).

## 9. Applying it to a new script

1. Write the lore as statements (one fact, source, status, observable), with the root of each.
2. Run the walk of section 3 for each statement; record cells, factor ids and reasons in a factor map; run the
   double-count check.
3. Learn the likelihood tables on the closest deciphered archive, or inside the target from its anchors when the
   format differs (check transfer first: G11).
4. Fix the weights in advance; fit ρ on the known-answer archives by log score.
5. Run the validation of section 7 and publish the prior-only, data-only and joint fits with the ablation table.
6. Report kind-level posteriors everywhere and good-level names only above 0.5.

## 10. Open problems

- Slack and penalty values for expectation constraints are hand-set; no theory fixes them.
- How much the lore statements themselves depend on each other (the same excavators, the same museums) is only
  roughly captured by roots.
- Find contexts for Linear A tablets (Haghia Triada Villa and Casa, Zakros, Khania) are not yet in the data, so L3 is
  empty for Linear A; the Linear B gate (Z193-Z197) says it helped at one palace only.
- No published work compares MLN, PSL and plain ILP on a decipherment task; we use plain ILP / Hungarian because the
  factors are few and the constraint is a matching.
