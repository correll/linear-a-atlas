"""Plan P7 / L2: how Minoan does a written name look? A sign-bigram model of Linear A words (Minoan) against one of
Pylos Linear B words (Greek, with some substrate names), scored on the stem (final sign dropped, so Greek endings do
not decide). Cross-validated: held-out Linear A words vs held-out Pylos words (AUC). Writes data/name_lang.json with
the model's check and a score for every Knossos and Pylos Linear B word."""
import os, sys, json, math, random, collections
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import aegean
random.seed(3)
def norm(s): return s.replace("₂", "2").replace("₃", "3").upper()
def ok(w): return "-" in w and not any(c in w for c in "[]?*") and all(x.isalpha() or x[:-1].isalpha() for x in w.split("-"))
LA = sorted({norm(t.text) for d in aegean.load("lineara") for t in d.tokens if t.kind.value == "word" and ok(t.text)})
LBw = collections.defaultdict(set)
for d in aegean.load("damos"):
    for t in d.tokens:
        if t.kind.value == "word" and ok(t.text): LBw[d.id[:2]].add(norm(t.text))
PY = sorted(LBw["PY"]); KN = sorted(LBw["KN"])
def stem(w): s = w.split("-"); return ["<"] + (s[:-1] if len(s) > 2 else s[:1]) + [">"]
class LM:
    def __init__(self, words, a=0.5):
        self.b = collections.Counter(); self.u = collections.Counter(); self.a = a
        for w in words:
            s = stem(w)
            for x, y in zip(s, s[1:]): self.b[(x, y)] += 1; self.u[x] += 1
        self.V = len({y for _, y in self.b}) + 1
    def lp(self, w):
        s = stem(w); return sum(math.log((self.b[(x, y)] + self.a) / (self.u[x] + self.a * self.V)) for x, y in zip(s, s[1:])) / (len(s) - 1)
def score(mA, mB, w): return mA.lp(w) - mB.lp(w)
def auc(pos, neg):
    s = sorted([(x, 1) for x in pos] + [(x, 0) for x in neg]); r = 0; npos = 0
    for x, l in s:
        if l: npos += 1
        else: r += npos
    return 1 - r / (len(pos) * len(neg))
# 5-fold check, words shared by the two lists removed from both
shared = set(LA) & set(PY); A = [w for w in LA if w not in shared]; B = [w for w in PY if w not in shared]
random.shuffle(A); random.shuffle(B); aucs = []
for k in range(5):
    tA = A[k::5]; tB = B[k::5]; mA = LM([w for w in A if w not in set(tA)]); mB = LM([w for w in B if w not in set(tB)])
    aucs.append(auc([score(mA, mB, w) for w in tA], [score(mA, mB, w) for w in tB]))
mA, mB = LM(A), LM(B)
out = dict(model="sign bigrams on the stem (final sign dropped for 3+ signs), Linear A vs Pylos Linear B", la_words=len(A), py_words=len(B),
           cv_auc=[round(x, 3) for x in aucs], cv_auc_mean=round(sum(aucs) / 5, 3),
           kn={w: round(score(mA, mB, w), 3) for w in KN}, py_in_sample={w: round(score(mA, mB, w), 3) for w in PY})
json.dump(out, open(ROOT + "/data/name_lang.json", "w"), indent=0, ensure_ascii=False)
print(out["cv_auc"], out["cv_auc_mean"], len(KN))
import statistics as st
print("KN median", st.median(out["kn"].values()), "PY median", st.median(out["py_in_sample"].values()))
