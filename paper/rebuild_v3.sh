#!/usr/bin/env bash
# Rebuild everything behind paper/science-v3.pdf: data files, figures, tables, PDF, number check.
# Usage (from the repository root):  bash paper/rebuild_v3.sh [all|data|quick|paper]
#   all    every step below (about 20-30 min on a laptop)
#   data   only the analysis steps
#   quick  only the steps marked quick (< 1 min each) plus figures, tables, PDF and check
#   paper  figures, tables, PDF and check from the existing data files
# Runtimes are wall-clock on an Apple-silicon laptop (9 Dec 2026). Every step is seeded; PYTHONHASHSEED=0 fixes set
# order, so a rebuild reproduces the committed data files (checked for the quick steps). Made with Python 3.12.16,
# pyaegean 0.80.0, numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, TeX Live 2022.
set -euo pipefail
cd "$(dirname "$0")/.."
export ATLAS_ROOT="$PWD" PYTHONHASHSEED=0
PY="${PY:-$HOME/venv/bin/python}"
MODE="${1:-all}"
step() {  # step <quick|slow> <label> <command...>
  local speed="$1" label="$2"; shift 2
  if [[ "$MODE" == "paper" ]]; then return; fi
  if [[ "$MODE" == "quick" && "$speed" != "quick" ]]; then echo "skip  $label"; return; fi
  local t0=$SECONDS; echo "run   $label"; "$@" > /dev/null; echo "done  $label ($((SECONDS - t0)) s)"
}
# ---- 1. answerability map (Fig. 1A): each question x size x archive has its own seeded stream, so points can be
#      run separately and in any order; results merge into data/answerability.json (about 12 min in total)
step slow "answerability: grammar 0.5-4x, 100 draws (~70 s)"          env DRAWS=100 SIZES=0.5,1,2,4 Q=grammar "$PY" analysis/answer/answerability.py
step slow "answerability: word classes 0.5-4x, 100 draws (~90 s)"     env DRAWS=100 SIZES=0.5,1,2,4 Q=classes "$PY" analysis/answer/answerability.py
step quick "answerability: territory 0.5-4x, 100 draws (~3 s)"       env DRAWS=100 SIZES=0.5,1,2,4 Q=territory "$PY" analysis/answer/answerability.py
step quick "answerability: departments 0.125-2x, 100 draws (~45 s)"  env DRAWS=100 SIZES=0.125,0.25,0.5,1,2 Q=departments "$PY" analysis/answer/answerability.py
step slow "answerability: polity 0.5-2x, 40 draws (~70 s)"            env DRAWS=40 SIZES=0.5,1,2 Q=polity "$PY" analysis/answer/answerability.py
for c in a b c d; do  # polity at 4x: four independent chunks of 5 draws (~50 s each), merged below
  step slow "answerability: polity 4x, chunk $c"                       env DRAWS=5 SIZES=4 Q=polity STREAM=$c OUTF="/tmp/polity4$c.json" "$PY" analysis/answer/answerability.py
done
if [[ "$MODE" == "all" || "$MODE" == "data" ]]; then "$PY" - <<'PYEOF'
import json
ch = [json.load(open(f"/tmp/polity4{c}.json"))["questions"]["polity"]["4.0"] for c in "abcd"]
A = json.load(open("data/answerability.json"))
A["questions"]["polity"]["4.0"] = dict(power=round(sum(x["power"] * x["draws"] for x in ch) / sum(x["draws"] for x in ch), 2), example=ch[0]["example"], draws=sum(x["draws"] for x in ch), chunks="STREAM=a,b,c,d x 5 draws")
json.dump(A, open("data/answerability.json", "w"), indent=1, default=float)
PYEOF
fi
step quick "answerability: integrated polity 1x, 40 draws (~10 s)"   env DRAWS=40 SIZES=1 Q=polity_integrated "$PY" analysis/answer/answerability.py
step quick "answerability, Knossos only (~25 s)"                      env LBARCH=KN DRAWS=100 SIZES=1 Q=grammar,classes OUTF=data/answerability_KN.json "$PY" analysis/answer/answerability.py
step quick "answerability, Pylos only (~25 s)"                        env LBARCH=PY DRAWS=100 SIZES=1 Q=grammar,classes OUTF=data/answerability_PY.json "$PY" analysis/answer/answerability.py
step slow "language family power (Linear B vs Greek terms)"           "$PY" analysis/co/language_test.py
# ---- 2. channels on blind Linear B (Fig. 1B)
step slow "literature-free anchors"                                   "$PY" analysis/audit/litfree.py
step slow "channel ablation (~2 min)"                                 env DRAWS=200 "$PY" analysis/net/channel_ablation.py
# ---- 3. scribes, rooms, seals (Fig. 2, Table S1)
step quick "specialisation, 1000 draws (~30 s)"                        env DRAWS=1000 "$PY" analysis/net/specialisation.py
step quick "Thebes seal control, 10,000 shuffles (~15 s)"             "$PY" analysis/net/seal_control.py
step slow "office test, 10,000 draws (~60 s)"                         env DRAWS=10000 REPS=400 "$PY" analysis/net/office_test.py
step quick "Mycenae houses against Haghia Triada, 2,000 paired draws (~30 s)" "$PY" analysis/co/z280.py
step quick "Haghia Triada tablets with a total, Scribe 9 (~60 s)"            "$PY" analysis/co/z281.py
step quick "Haghia Triada agreement against shuffled hands (~45 s)"               "$PY" analysis/co/z285.py
step quick "Recurring words by hand, against matched Linear B (~5 s)"                    "$PY" analysis/co/z297.py
step quick "Khania seals against marks (~20 s)"                              "$PY" analysis/net/seal_mark_khania.py
step quick "seal against writing hand, Haghia Triada and Thebes (~20 s)"       "$PY" analysis/net/scribe_seal.py
step quick "seal against writing hand, Khania (~20 s)"                         "$PY" analysis/net/scribe_seal_khania.py
step quick "desk test, all words (~10 s)"                             env VARIANT="all words" DRAWS=2000 REPS=50 "$PY" analysis/net/desk_test.py
step quick "desk test, goods-bound words removed (~10 s)"             env VARIANT="goods-bound words removed" DRAWS=2000 REPS=50 "$PY" analysis/net/desk_test.py
step quick "persons labeller, F1 threshold (~10 s)"                   env DRAWS=2000 NTDRAWS=200 "$PY" analysis/net/persons_labeller.py
step quick "persons labeller, threshold 0.3 (~10 s)"                  env THR=0.3 DRAWS=2000 NTDRAWS=200 OUT=data/persons_labeller_strict.json "$PY" analysis/net/persons_labeller.py
# ---- 4. grammar (Fig. 3, Table S2)
step quick "prefix/suffix balance, matched (~40 s)"                   env NPSEUDO=100 DRAWS=200 "$PY" analysis/net/affix_matched.py
step quick "ending entropy, e/o, positional rho, matched (~30 s)"      env DRAWS=200 "$PY" analysis/net/grammar_matched.py
step quick "affix inventory (~45 s)"                                         "$PY" analysis/affix_inventory.py
step quick "sign position (~3 s)"                                     "$PY" analysis/net/sign_position.py
step slow "position entropy"                                          "$PY" analysis/position_entropy.py
step slow "vowel position (~115 s)"                                       "$PY" analysis/vowel_position.py
step slow "Cypriot profiles"                                          "$PY" analysis/co/cypriot_profiles.py
step quick "Cypriot transfer of the grammar tests, 10,000 draws (~55 s)" env NRES=10000 NPSEUDO=100 "$PY" analysis/net/cypriot_transfer.py
step quick "spelling convention of word ends, 10,000 draws (~10 s)"  env NRES=10000 "$PY" analysis/net/spelling_convention.py
step slow "word-kind factors"                                         "$PY" analysis/co/factors.py
# ---- robustness reported in the findings (not quoted in the paper)
step quick "grammar stress tests (~15 s)"                             "$PY" analysis/net/grammar_robust.py
step quick "genre check (~20 s)"                                      env DRAWS=200 NPSEUDO=100 "$PY" analysis/net/genre_check.py
step quick "genre x site (~15 s)"                                     env NPERM=10000 RARE=20 "$PY" analysis/net/genre_geo.py
# ---- 5. paper
if [[ "$MODE" != "data" ]]; then
  cd paper
  for f in fig_answer fig_spec fig3_matched fig_method table_spec table_affix table_transfer; do "$PY" "$f.py" > /dev/null && echo "built $f"; done
  pdflatex -interaction=nonstopmode science-v3.tex > /dev/null; pdflatex -interaction=nonstopmode science-v3.tex > /dev/null
  echo "built science-v3.pdf"; cd ..
  "$PY" paper/check_v3.py
fi
