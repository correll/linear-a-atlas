"""Vowel signs written after another syllable inside a word (a-i, a-u, e-u …): how often in Linear A and
in Linear B (Knossos, Pylos). In Greek, e-u is the -eus ending; a-i and a-u spell diphthongs.
Exploratory: compares whole-site vocabularies, no correction."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, io, contextlib, json, collections
from scipy.stats import fisher_exact
sys.path.insert(0, ROOT + "/analysis")
with contextlib.redirect_stdout(io.StringIO()):
    from prefix_lb import vocab
V = {"Linear A": vocab("lineara"), "Linear B Knossos": vocab("damos", "KN"), "Linear B Pylos": vocab("damos", "PY")}
def seqs(W):
    c = collections.Counter(); words = collections.defaultdict(set)
    for w in W:
        for i in range(1, len(w)):
            if w[i] in "AEIOU":
                k = w[i - 1].rstrip("₂₃")[-1] + "-" + w[i]; c[k] += 1; words[k].add("-".join(w))
    return c, words
out = {}
for name, W in V.items():
    c, words = seqs(W)
    out[name] = dict(vocab=len(W), per_1000_words={k: round(1000 * n / len(W), 1) for k, n in c.most_common(12)}, counts=dict(c.most_common(12)))
cA, wA = seqs(V["Linear A"]); cK, _ = seqs(V["Linear B Knossos"])
tests = {}
for k in ("A-I", "A-U", "E-U"):
    a, b = len(wA[k]), sum(1 for w in V["Linear B Knossos"] if any(w[i] == k[-1] and w[i - 1].rstrip("₂₃")[-1] == k[0] for i in range(1, len(w))))
    p = fisher_exact([[a, len(V["Linear A"]) - a], [b, len(V["Linear B Knossos"]) - b]])[1]
    tests[k] = dict(linear_a_words=a, knossos_words=b, p_two_sided=round(p, 4), examples=sorted(wA[k])[:12])
out["tests_vs_knossos"] = tests
json.dump(out, open(ROOT + "/data/vowel_sequences.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(tests, ensure_ascii=False)[:600])
