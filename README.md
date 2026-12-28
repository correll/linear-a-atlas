# Linear A Atlas

**Site:** https://correll.github.io/linear-a-atlas/

1,735 Linear A inscriptions in one place, each linked to its findspot, object, scribe, seal,
measurements, images and publications, together with a set of statistical tests, each run against a
control, including the ones that failed.


## Where it stands

A standing summary, revised as results come in, is in [`notes/big-picture.md`](notes/big-picture.md): which
hypotheses the evidence carries, what a proposed vocabulary can be checked against, and which future finds would
decide most. Every permutation test uses 10,000 draws; old and new p-values are logged in `data/perm10k.json`.

## What is here

The site is organised from place to text to word to evidence. Four tabs, each linked to the others:

| Tab | What it shows |
|---|---|
| Places | The map of findspots. Each place has its own page: setting, buildings, finds without writing, production, cult, destruction, the goods its texts record, its commonest words and every inscribed object found there |
| Texts | Every inscribed object. Each text page shows the drawing or photo, the text in Linear A signs, the reading word by word (each word in Linear A, transliterated and glossed, coloured from green = meaning known to red = unknown), commentary, the record (findspot, scribe, seal, size, museum number) and connected objects |
| Words | The lexicon: every word in Linear A signs and transliteration with what is known about it. Each word page lists every text it occurs in, where, the evidence for its kind, published readings and Linear B parallels |
| Evidence | Hypotheses (including rejected ones), findings with their controls, statistics, seals, the meaning map, the knowledge graph, literature, and data and methods |

Created by Nikolaus Correll, Department of Aerospace and Mechanical Engineering, University of Notre Dame.

## Headline results

The page [Key findings](https://correll.github.io/linear-a-atlas/#/evidence/key) gives the current list; each entry links to its numbers, control and caveats.

- At Haghia Triada, scribes were not divided by goods, as they were at Knossos and Pylos. This was observed before (Schoep, Montecchi, Militello); the measurement against Linear B is new here.
- Each seal goes with its own set of written marks, but not with one writer.
- Linear B sound values work for Linear A, and the Linear B tablets of Knossos keep Minoan names, some with a Greek ending.
- Signs added at the front of words stand out as much as signs added at the end, where Greek favours endings.
- Totals add up commodity by commodity, goods were allotted in steady proportions (about three of grain to one of oil), and goods are listed in one order at every site.
- What kind of word it is can often be told; what it means cannot. On Linear B such labels are right about three times in four.
- No known language can be matched to Linear A yet, and the Phaistos Disc is too short to be read from its agreement with Linear A.

## Take part with your own AI agent

Point an agent that can run programs (Claude Code, Codex, Gemini CLI, Cursor or another) at your copy of this repository and tell it to read
[AGENTS.md](AGENTS.md). [CONTRIBUTING.md](CONTRIBUTING.md) has a first message to paste.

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
notes/                dated working notes on test sessions; notes/work-log.md holds the plans and the rules written before each test
AGENTS.md             instructions for AI agents that work on the atlas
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

## What does a new find change?

```
export ATLAS_ROOT="$PWD"
python analysis/add_artifact.py --add new.json            # add an inscribed object, see which word probabilities and results move
python analysis/add_artifact.py --known "KA-KU-PA=place"  # try out a new identification (also together with --add)
python analysis/add_artifact.py --without-known KU-PA-RI  # withdraw a word that was entered by hand as known
python analysis/add_artifact.py --replay HT88             # leave a known object out, then add it back
python analysis/add_artifact.py --replay HT88 --paper     # also list every number of the paper that moves (about half an hour)
```
The record is one JSON object with the text in plain transliteration and the facts of the find; the format is described at the top of
the script, and `analysis/artifact/example_new_words.json` is a made-up example. Small letters, `PA3` for `PA₃`, `HT 88` for `HT88`, the sign numbers of the editions (`AB81-AB2` for `KU-RO`), dots under doubtful signs and a text given as a list of lines are accepted; remarks such as `vacat` are left out;
a misspelt sign brings a warning, and so does a field, site or kind of object that the corpus does not know, with the nearest known one. A subject known from outside the text
(`"subject": "livestock"`) is kept with the record and counted, but it moves no probability. Read the
notes and warnings printed first: they say how the record was understood. Nothing in `data/` is overwritten: the work is done in
a scratch copy, and the report goes to `data/artifact_updates/`. A run takes one to three minutes. Needs Python with pyaegean, numpy and scipy;
on its first run pyaegean fetches its copy of the Linear B corpus (DAMOS, 3 MB) from the web into `~/.cache/pyaegean`.

## Work on Aegean scripts released on Zenodo

`data/aegean_releases.json` lists 298 works on Aegean and Cypriot scripts found on Zenodo on 27 December 2026, with the signs of AI use
in each; `python analysis/aegean_releases.py` counts the people per month. `data/unread_signs.json` (`analysis/unread_signs.py`) lists the
Linear A objects with signs marked as not identified in SigLA, and which of them the INSCRIBE project shows as a 3D model.

## Reproduce the method paper (paper/paper.tex)

```
bash paper/rebuild_paper.sh              # numbers, tables, figures, PDF and check from the committed data files: about a minute
python paper/check_paper.py --reviewed   # after an edit of the text: accept the new or changed numbers it lists, once they are read against the data
python analysis/ledger_dependents.py DIR # rerun in DIR every result that is computed on the word ledger (about 1.5 hours)
python analysis/key_order.py             # for each registered test: was its rule committed before its result?
```
`PY=` sets the interpreter for the numbers (pyaegean, numpy, scipy), `FIGPY=` the one for the figures (matplotlib). Made with Python
3.12.12, pyaegean 0.80.0, numpy 2.5.3, scipy 1.18.1, and matplotlib 3.10.8 for the figures; the PDF needs pdflatex, and `key_order.py` reads the git history, so it needs a clone and not a downloaded archive.

## Reproduce the paper draft (v3)

```
bash paper/rebuild_v3.sh quick   # quick analyses (< 1 min each), figures, tables, PDF, number check: ~5 min
bash paper/rebuild_v3.sh paper   # figures, tables, PDF and check from the committed data files: seconds
bash paper/rebuild_v3.sh all     # every analysis behind paper/science-v3.pdf: ~25-40 min
```
Needs Python with pyaegean, numpy, scipy and matplotlib (set `PY=` to its interpreter) and pdflatex; the committed
files were made with Python 3.12.16, pyaegean 0.80.0, numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 and TeX Live 2022. Every step is
seeded and run with `PYTHONHASHSEED=0`; the quick steps reproduce the committed data files byte for byte, and
`paper/check_v3.py` checks every number quoted in the paper against the data files.

## Credits

Texts: GORILA via pyaegean. Images © École française d'Athènes, served by lineara.xyz. Commentary and
metadata: John Younger via lineara.xyz. Measurements: SigLA. Linear B: DAMOS. Haghia Triada sealings:
DBAS-HTC (University of Florence). Coastline: Natural Earth.

Code: MIT. Data: CC BY-NC-SA 4.0.

## Literature layer

`analysis/literature_build.py` builds `data/literature.json`, `lit_objects.json`, `lit_words.json` and `lit_stats.json` from an OpenAlex harvest (about 600 works) and from full texts extracted from the PDFs we could open. Profiles are generated from computed features: topics, cited inscriptions, Linear A words and distinctive terms. Abstracts and paper text are not redistributed. The PDFs and extracted texts stay local and are not in this repository.
