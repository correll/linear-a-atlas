# The evidence tree: joining the priors (owner, 12 Dec: "the challenge is to correctly connect all these priors")

## The tree
For one unknown sign or word w with hidden meaning g (a good, or a word class):

    culture lore ............ P(g)            what was traded at all (presence; weak alone, Z159/Z162)
      |
      g --- how g is written ... P(unit, size, sex mark, abundance | g)        Z158-Z177 (sign level)
      |
      g --- family F(g) --- what the room held ... P(finds in room | F)       Z193 (this step)
      |                        (pithoi, stirrup jars, loomweights, bronze)
      |
      g --- goods on the same tablet ... P(other signs on the tablet | g)     Z160 (hurt as a hard coupling)
      |
      g --- words beside it ... P(words | domain of g)                        Z187 (gives the domain, not the good)

## How the layers join
- Each layer is a likelihood of what we SEE given the hidden meaning, so independent layers multiply (add in log),
  and a layer that sees nothing (a tablet from the archive room, no finds) adds exactly 0. This is what lets weak
  layers be stacked without drowning the strong ones.
- Layers that act on the KIND of good (room finds, word context, abundance) enter through the family F(g); layers that
  act on the GOOD (units, sizes) enter directly. The kind layers can only choose among kinds; within a kind, only the
  writing layer and quantities choose (Z175-Z177).
- Hidden room functions: a room's function is itself uncertain (a magazine of pithoi may be oil or wine), so it is a
  distribution, summed out per tablet: P(F | room finds).
- One weight per layer, fixed in advance (1.0 = trust the lore's probabilities as written); never tuned on the test.
- Every layer gets its own control (its lore shuffled) and every join gets an ablation (drop one layer).

## Where each layer can be tested on a known answer
| Layer | Linear B (Pylos, Knossos) | Sumerian (ED IIIb) | Proto-cuneiform | Linear A |
|---|---|---|---|---|
| writing (unit, size, sex) | yes | yes (units on words) | yes (Z192, awaiting download) | yes, weak (Z164-Z178) |
| room finds | Pylos: ~90 tablets in storerooms / workshop; Knossos room codes not yet mapped | no (no find contexts in ORACC) | no (Uruk dump contexts) | only 1 of 7 findspots has contents in our papers (Z113); needs excavation reports (Haghia Triada Villa / Casa, Zakros, Khania) |
| goods on the same tablet | yes | yes | yes | yes |
| words beside it | yes (Z187) | yes | no | yes |

The find-context layer needs room-by-room find lists for Linear A sites before it can help Linear A; the gate on Pylos
(Z193) says whether it is worth getting them.

## Results so far (12 Dec)
| Test | Result |
|---|---|
| Z193 room finds added to the writing layer, Pylos | no gain; oil magazines exactly right (36 of 41 OLE uses); NE Workshop lore wrong for its tablets |
| Z194 room finds in place of the writing layer | fails: oil goes to a rare sign that sits only in oil rooms |
| Z195 full tree, one layer dropped at a time | Pylos 0.318 vs writing alone 0.182, every layer earns its place; Knossos no better than writing alone |
| Z196 shuffled lore per layer, Pylos | rooms p 0.050, co-occurrence p 0.065: right direction, edge of chance |
| Z197 replication: Pylos halves; Thebes, Mycenae+Tiryns | does not replicate: full beats writing alone in 30% of halves; co-occurrence adds nothing elsewhere; abundance helps everywhere |
| Z198 join as a proper likelihood (sum over uses) | room layer still cannot name oil (it acts on the family); post hoc, summed writing + abundance best at Pylos (0.302) |
| Z199 confirmation at Knossos | confirmed: summed writing + abundance 0.328 vs 0.198 averaged (80% of halves); small archives do not gain |
| Z200 tempered join, rho fitted on exact accuracy | does not carry: exact is too noisy to fit on |
| Z201 tempered join, rho fitted on log score | carries: rho 0.2 (~5 effective uses per sign); Pylos 0.364 (0.327 tie-aware, Z202), best calibration at Pylos and Thebes; plain sum grossly overconfident |
| Z202-Z204 lore vs tables counted on another archive | counts from the other palace hurt at the palaces (measure mix does not transfer), size mix helps small archives; no single weight carries; Linear A keeps the lore tables |
| Z205-Z206 leakage and smoothing controls | the lore resembles both palaces' pooled counts (written after seeing them): an upper bound; smoothed palace counts match it at small archives, not between palaces |
| Z209 Linear B counts on Linear A known signs | Minoan lore best (log -3.09), counted size+sex -3.53, all counted -3.68; counts informative (p 0.005) but weaker; Linear A keeps the lore |
| Z210-Z211 robustness and ladder | lead robust (96% of perturbed lore files); all of it from measured/counted + sex marks, size brackets add nothing |

Reading: joined, the layers help where each has something to say (Pylos: oil rooms, goods recorded together); each
alone is weak. The gain is 1-2 goods per layer at Pylos and did NOT replicate (Z197): of the new layers, none yet
holds beyond one palace; abundance is the only layer that helps at every archive.

Update after Z198-Z199: **how the layers are joined matters more than which layers are added.** Multiplying the
writing evidence over a sign's uses (a proper likelihood) lifts both palaces to about 0.30-0.33 exact; adding the room
and co-occurrence layers on top does not help yet. Kind-level layers (room finds, goods recorded together) cannot tell
oil from wine: they need a good-level partner, and joining them with one-to-one assignment gives the kind's best sign
to whichever good of that kind the assignment prefers.

## Method and full map (12 Dec)
The replicable method is notes/method-evidence-tree.md; every lore statement is encoded at every layer in
data/lore/factor_map.json (built and checked by analysis/co/factor_map.py). The layers above map onto its seven layers:
culture lore -> L1 inventory; how g is written -> L2 sign; room finds -> L3 document; goods on the same tablet -> L4 together;
words beside it -> L5 slot and L6 word; one-to-one -> L7 global.
