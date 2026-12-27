# Data licence and sources

The files in `data/` are derived data, released under
**Creative Commons Attribution-NonCommercial-ShareAlike 4.0** (CC BY-NC-SA 4.0),
to match the licences of the SigLA and DAMOS databases they draw on.

They combine and transform:

- **Linear A texts**: the corpus as normalised in the `pyaegean` Python package, following GORILA
  (L. Godart and J.-P. Olivier, *Recueil des inscriptions en linéaire A*, Études Crétoises 21, 1976–1985).
- **SigLA** (E. Salgarella and S. Castellan), the database of Linear A signs: measured dimensions and an
  independent reading, via `pyaegean`.
- **DAMOS** (University of Oslo), the database of Mycenaean (Linear B) texts, via `pyaegean`.
- **DBAS-HTC** (A. M. Jasink and others, University of Florence): seal identifications for the Haghia Triada
  sealings, from the Musint II site.
- **lineara.xyz** (R. Hogan): object metadata, museum numbers and GORILA page references, and John Younger's
  commentary, from which museum numbers, seal (CMS) numbers and tablet types were extracted.
  The commentary text itself is **not** included; the site links to it.
- **Wiktionary** contributors, CC BY-SA 4.0: lists of words described there as Pre-Greek (`data/raw/wiktionary/`).
- **Natural Earth** coastline (public domain).
- **Phaistos Disc signs** (`assets/fonts/phaistos.woff`): a subset of Noto Sans Symbols 2, © The Noto Project
  Authors, SIL Open Font License 1.1 (`assets/fonts/OFL.txt`). The Disc sign values are from B. Davis (2026), Table 49.

**Images are not included.** Drawings and photographs of the inscriptions are © École française d'Athènes
(GORILA). The site displays them by linking to their copies on lineara.xyz.

If you use these data, please cite the original sources above.
