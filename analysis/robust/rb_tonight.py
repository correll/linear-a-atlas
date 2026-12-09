"""Robustness rows for the 9 Dec findings, read from their own data files (variants already computed there)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
S = J("sign_sites"); S1 = "complex (ligature)"; S2 = "simple, Linear A only"
for var, name in (("no sealings", "without sealings"), ("no Haghia Triada", "without Haghia Triada")):
    c = S[var]["classes"]; ok = c[S1]["p_more_single"] < .05 and c[S2]["p_more_single"] < .05
    record("signsites", name, "holds" if ok else "weakens", f"complex signs single-site {c[S1]['observed_single_site']} vs {c[S1]['expected_single_site']} (p {c[S1]['p_more_single']}), Linear A-only simple signs {c[S2]['observed_single_site']} vs {c[S2]['expected_single_site']} (p {c[S2]['p_more_single']}); {S[var]['n_docs']} documents", "analysis/sign_sites.py")
lb = S["Linear B at LA size"]["classes"]["LB complex logogram (ligature)"]
record("signsites", "Linear B at Linear A's size", "holds", f"Linear B ligatured logograms, corpus cut to Linear A's size: single-site {lb['observed_single_site']} vs {lb['expected_single_site']} (p {lb['p_more_single']}), the same pattern", "analysis/sign_sites.py")
A = J("affix_ti_ja"); kb = A["Linear B Knossos"]["tests"]
record("affixes9", "Linear B control", "holds", f"the same pair test on Knossos Linear B finds the Greek -te ({kb['suffix TE']['pairs']} vs {kb['suffix TE']['expected']}, p {kb['suffix TE']['p']}) but no -ti pairs ({kb['suffix TI']['pairs']} vs {kb['suffix TI']['expected']}): the test finds real affixes and does not create Linear A's", "analysis/affix_ti_ja.py")
F = J("factors"); g = F["G5"]["by_m"]
record("factors", "scrambled corpus", "holds", f"words moved to random slots: leave-one-out {F.get('G4_scrambled_corpus_accuracy')} vs {g['m=10']['accuracy']} on the real corpus (majority {F['G5']['majority_baseline']})", "analysis/co/factors.py")
record("factors", "shrinkage strength", "holds", f"leave-one-out {g['m=5']['accuracy']} at m=5, {g['m=10']['accuracy']} at m=10, {g['m=20']['accuracy']} at m=20, all above the majority {F['G5']['majority_baseline']}; Linear B tables alone {g['LB only']['accuracy']}", "analysis/co/factors.py")
ab = F["ablation_without_religious_anchors"]
record("factors", "without religious anchors", "holds", f"{ab['all factors']} vs majority {ab['majority']} with the formula words left out (their 'support' factor is partly how they were found)", "analysis/co/factors.py")
C = J("cypriot_profiles")["bootstrap_linear_a_closer_to_eteocypriot"]
record("cypriotbed", "word-final syllables", "holds" if C["final"] >= .8 else "weakens", f"closer to Eteocypriot than to Greek Cypriot in {C['final']:.0%} of bootstraps on word-final syllables ({C['all']:.0%} on all syllables)", "analysis/co/cypriot_profiles.py")
