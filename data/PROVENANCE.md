# Where the data files come from

Most files in `data/` are written by a script in `analysis/` (see `analysis/README.md`; the Data page describes each file). A few are copies or were made by code that is not in this repository:

| File | Made by |
|---|---|
| anchor_knossos.json | `analysis/kn_py3.py` (writes `anchors/kn_py3.json` relative to the working folder; copied here). Re-run 7 Dec 2026: identical. |
| ab_summary.json, clusters.json, coastline.json, ht_roundels.json, seal_links.json, seal_practice.json, seal_practice_test.json, seals.json, toponym_hits.json, toponym_summary.json, locality.json | copied from working outputs by `analysis/build_site_data.py` |
| word_glosses.json | `analysis/glosses.py` (reads the local full texts, which are not public) |
| formula_slots.json | `analysis/formula_slots.py` (rebuilt 7 Dec 2026; the first version's code was not saved; numbers reproduce) |
| affix_kn_subsets.json | `analysis/affix_kn_subsets.py` |
| company_matrix.json | `analysis/company_matrix.py`, then `analysis/series_cohesion.py` adds the cohesion table (rebuilt 7 Dec 2026) |
| size_tests.json | `analysis/size_measured.py` (written to the working folder, copied by build_site_data.py) |
| sign_neighbors.json | `analysis/sign_neighbors.py`, then `analysis/sign_neighbors_controls.py` adds the controls (rebuilt 7 Dec 2026) |
| anchors_map.json | hand-curated table of word-to-place anchors (accepted / candidate / weak / rejected), from the anchor tests; no generating script |
| linear_b_parallels.json | the Linear B parallels listed by lineara.xyz for each word, as collected when the corpus was built; no generating script in this repository |
| robustness.json | `analysis/robust/*.py` through `analysis/robust/record.py`, plus checks read off the findings |
| knowledge.json | `analysis/knowledge_build.py` |

Permutation tests use Python sets in places, so with a different `PYTHONHASHSEED` their numbers move in the second or third decimal (checked for `suffix_lb.py` and `variants.py`); set `PYTHONHASHSEED=0` for exact reruns of future versions.
