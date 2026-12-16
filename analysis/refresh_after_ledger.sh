#!/bin/sh
# Everything outside the paper that is computed from data/evidence.json. Run after the ledger changes, in a scratch copy first
# (ATLAS_ROOT=<copy>), then read the differences. The paper's own files are handled by paper/rebuild_paper.sh and
# analysis/ledger_dependents.py. The last two lines rebuild what the website shows.
set -e
: "${ATLAS_ROOT:?set ATLAS_ROOT}"; cd "$ATLAS_ROOT"; export PYTHONHASHSEED=0; PY="${PY:-$HOME/venv/bin/python}"
for f in co/artifact_coverage co/concept_prior co/crosssite co/e_endings co/ending_classes co/transaction_fields co/voi_signs net/total_entries word_spread \
  co/dark_artifacts co/genre_concentrated_words co/goods_fields co/hand_spread_check_la co/heading_kinds co/lexicon_novelty co/lexicon_novelty_library \
  co/local_personnel co/person_or_place co/proposals_vs_store co/term_fingerprint co/untyped_recurring co/w13_place_sources net/network_graph \
  net/shared_names_sites co/dictionary_build lexicon_site generator_build; do "$PY" analysis/$f.py > /dev/null; echo "$f"; done
