# Linear A Atlas

**Site:** https://correll.github.io/linear-a-atlas/

Every known Linear A inscription in one place, each linked to its findspot, object, scribe, seal,
measurements, images and publications, together with a set of statistical tests, each run against a
control, including the ones that failed.


## Where it stands

A standing summary, revised as results come in, is in [`notes/big-picture.md`](notes/big-picture.md): which
hypotheses the evidence carries, what a proposed vocabulary can be checked against, and which future finds would
decide most. Every permutation test uses 10,000 draws; old and new p-values are logged in `data/perm10k.json`.

## What is here

| Page | What it shows |
|---|---|
| Objects | All 1,721 inscribed objects, with drawing/photo (linked from lineara.xyz), Linear A glyphs, reading, SigLA's reading, findspot, scribe, museum number, size, seal, and links to connected objects |
| Map | Findspots, shared words between sites, and seals that stamped clay at more than one site |
| Findings | Each test with the observed number and its control; 'Recent' shows what was added or updated last |
| Hypotheses | What rests on what, and which future finds would change most |
| Data & methods | Every data file, sources and licences |

## Headline results

- Linear B sound values carry over: 11 Linear A words occur letter for letter in Linear B, against 0.7 on average with shuffled values (6 at most in 10,000 shuffles).
- Vocabulary is local to sites, but Greek Linear B is local in the same way (75% vs 74% of repeated words at one site), so locality is no evidence of locally different meanings.
- At Haghia Triada each seal goes with one of two sets of written marks (*301/ZE or KA/KU/SI/RO/TE), confirmed on an independent seal catalogue; whether a nodule was written on at all depended on the seal.
- Tablet format is set by the site, not by the scribe.
- The libation formula keeps a fixed word order everywhere; east Crete spells it differently.
- Signs that Linear B gives the same consonant keep the same company inside Linear A words (21% vs 7% by chance; 35% vs 8% on the SigLA transcription), which the "shapes only" view cannot easily explain (open: the effect leans on the R series and is not clear in either half of the corpus split by site). Vowels do not group as they do in Greek, and the P, J and Z series look doubtful.
- Linear A has no small set of favourite word endings, unlike Greek in either Linear B or the Cypriot syllabary; the I- prefix is specific to Linear A, while the A- excess also appears in Greek.
- Offering texts favour words beginning with I- or JA- (a third of word families against a tenth on tablets; not so in Greek offering texts), while their endings look like the tablets': the religious register is marked at the front of words.
- Methods are checked on Linear B where meanings are known: 'followed by a number' picks common words as often as names there, so the Linear A label is now 'local entry word'.

See the Findings page for numbers, controls, caveats and the negative results.

## Knowledge graph

`data/knowledge.json` (built by `analysis/knowledge_build.py`) links what is known about Linear A grammar and vocabulary as subject–predicate–object statements, each with its source:

- **literature**: published claims, paraphrased, with references and the local texts that state them (`analysis/knowledge_seed.py`);
- **measured**: this project's counts and findings (word roles, contexts, quantities, co-occurrence groups, sign values, affix tests, `analysis/knowledge_measure.py`, `analysis/knowledge_signs.py`);
- **derived**: statements made by explicit rules from the other two (`analysis/knowledge_rules.py`: affix stripping, compounds, stem families, meaning carried through derivation, variants, commodity terms, names, local variants, sign-value checks, disagreements).

Derived statements are leads for testing, not results. The site's Knowledge page searches the graph, shows every statement about a word, affix, sign or topic, and lists the tables behind each rule.

## Robustness

Every finding has been put through the checks that fit it, and the results are stored in `data/robustness.json` (scripts in `analysis/robust/`) and shown under each finding on the site: a second transcription (SigLA), counting the two faces of a tablet once, shuffling whole tablets instead of single entries, leaving one site or tablet out, splitting the documents into random halves, frequency-matched nulls, Linear B positive controls at Linear A's size, sensitivity to sealing batches and to research bias, other random seeds, and re-running the original script. A check "weakens" a finding when the result shrinks or loses significance under it; several findings were restated or set back to "open" this way. `data/PROVENANCE.md` says which script makes each data file.

## Layout

```
index.html            single-page site (no build step)
assets/css, js, img   styles, app code (d3 v7 from cdnjs), motifs
data/                 JSON data behind every number (CC BY-NC-SA 4.0, see DATA_LICENSE.md)
analysis/             Python scripts that produced the data (index in analysis/README.md)
notes/                dated working notes on test sessions
```

The analysis scripts were written in a working environment and read local copies of the sources
(pyaegean corpora, a clone of the lineara.xyz repository, the DBAS-HTC catalogue); paths will need adjusting.
`analysis/build_site_data.py` assembles `data/` from their outputs. `analysis/checker/` is a small tool
that checks what a new find would confirm or contradict.

## Run locally

```
python3 -m http.server
```
then open http://localhost:8000.

## Credits

Texts: GORILA via pyaegean. Images © École française d'Athènes, served by lineara.xyz. Commentary and
metadata: John Younger via lineara.xyz. Measurements: SigLA. Linear B: DAMOS. Haghia Triada sealings:
DBAS-HTC (University of Florence). Coastline: Natural Earth.

Code: MIT. Data: CC BY-NC-SA 4.0.

## Literature layer

`analysis/literature_build.py` builds `data/literature.json`, `lit_objects.json`, `lit_words.json` and `lit_stats.json` from an OpenAlex harvest (about 600 works) and from full texts extracted from the PDFs we could open. Profiles are generated from computed features: topics, cited inscriptions, Linear A words and distinctive terms. Abstracts and paper text are not redistributed. The PDFs and extracted texts stay local and are not in this repository.
