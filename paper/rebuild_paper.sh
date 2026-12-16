#!/usr/bin/env bash
# Rebuild paper/paper.pdf from the data files. Usage (from the repository root): bash paper/rebuild_paper.sh
# 1. lists every number of the paper that moved since the last build (after a new artifact or a corrected reading),
# 2. rewrites paper/numbers.tex and the generated table, 3. redraws the figures, 4. builds the PDF, 5. runs the check.
# The data files themselves are rebuilt by the analysis scripts (paper/rebuild_v3.sh for the archive-level results;
# analysis/add_artifact.py shows what a new document changes before it is accepted into the corpus).
set -euo pipefail
cd "$(dirname "$0")/.."
export ATLAS_ROOT="$PWD" PYTHONHASHSEED=0
PY="${PY:-$HOME/venv/bin/python}"; FIGPY="${FIGPY:-/usr/local/bin/python3}"
"$PY" paper/make_numbers.py --check || true
"$PY" paper/make_numbers.py
"$PY" paper/table_factors.py > /dev/null; "$PY" paper/table_combos.py
"$PY" paper/listing_update.py > /dev/null; "$PY" paper/section_replay.py; "$FIGPY" paper/fig_replay.py; "$FIGPY" paper/fig_power.py
(cd paper && pdflatex -interaction=nonstopmode paper.tex > /dev/null; pdflatex -interaction=nonstopmode paper.tex | grep -E "^!|ndefined|Output written" || true)
"$PY" paper/check_paper.py
