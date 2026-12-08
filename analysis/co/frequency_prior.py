"""Plan P2: the frequency prior. How often is a frequent word a personal name? Linear B (Knossos + Pylos): the hand key
is nearly complete for words with 6+ uses, so for frequency bands 6-9, 10-19, 20+ the shares of persons, places and
terms are close to unbiased (unlabelled words in each band are counted and shown). Counted by tablets, not tokens.
Transfer check (gate G5) on Linear A: anchors by the number of tablets they stand on; do Linear A's own
externally-labelled persons thin out with frequency in the same way?
Then every Linear A word on 4+ tablets with its context: tablets, headings, share of quantities that are 1, share
followed by a goods sign. Writes data/frequency_prior.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re, sys
import aegean
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from anchors import anchors
def tablets(corpus, keep):
    T = collections.defaultdict(set)
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        tab = re.sub(r"[a-e]$", "", d.id.split("+")[0])
        for t in d.tokens:
            if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text): T[t.text].add(tab)
    return T
BANDS = [(2, 3), (4, 5), (6, 9), (10, 19), (20, 10 ** 6)]
def band(n): return next(f"{a}-{b}" if b < 10 ** 6 else f"{a}+" for a, b in BANDS if a <= n <= b) if n >= 2 else "1"
if __name__ == "__main__":
    TB = tablets("damos", lambda i: i[:2] in ("KN", "PY")); out = {"Linear B": {}}
    for a, b in BANDS[2:]:
        W = [w for w, s in TB.items() if a <= len(s) <= b]; k = collections.Counter(("person" if GOLD[w] == "person" else "place" if GOLD[w] == "place" else "term") if w in GOLD else "unlabelled" for w in W)
        lab = len(W) - k["unlabelled"]
        out["Linear B"][band(a)] = dict(words=len(W), person=k["person"], place=k["place"], term=k["term"], unlabelled=k["unlabelled"], person_share_of_labelled=round(k["person"] / max(lab, 1), 3),
                                        person_share_if_all_unlabelled_were_persons=round((k["person"] + k["unlabelled"]) / len(W), 3))
        print("LB", band(a), out["Linear B"][band(a)])
    TA = tablets("lineara", lambda i: True); A = anchors(); out["Linear A anchors"] = {}
    for bn in ["1", "2-3", "4-5", "6-9", "10-19", "20+"]:
        k = collections.Counter(A[w][0] for w in A if w in TA and band(len(TA[w])) == bn)
        if k: out["Linear A anchors"][bn] = dict(k); print("LA anchors", bn, dict(k))
    ev = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
    ctx = collections.defaultdict(lambda: dict(heads=collections.Counter(), q=[], logo=0, n=0))
    for d in aegean.load("lineara"):
        T = [t for t in d.tokens if t.kind.value != "separator"]; W = [t.text for t in T if t.kind.value == "word"]
        for i, t in enumerate(T):
            if t.kind.value != "word" or len(TA.get(t.text, ())) < 4: continue
            c = ctx[t.text]; c["n"] += 1
            if W and W[0] != t.text: c["heads"][W[0]] += 1
            j = i + 1
            if j < len(T) and T[j].kind.value == "logogram": c["logo"] += 1; j += 1
            if j < len(T) and T[j].kind.value == "numeral": c["q"].append(T[j].text)
    out["Linear A words on 4+ tablets"] = {w: dict(tablets=len(TA[w]), uses=c["n"], kind=ev.get(w, {}).get("kind"), posterior=ev.get(w, {}).get("posterior"), anchor=A.get(w, (None, None))[1],
        headings=dict(c["heads"].most_common(6)), quantities=c["q"], goods_sign_after=round(c["logo"] / c["n"], 2)) for w, c in sorted(ctx.items(), key=lambda x: -len(TA[x[0]]))}
    for w, x in out["Linear A words on 4+ tablets"].items(): print(w, x["tablets"], x["kind"], x["posterior"], x["anchor"], "q", x["quantities"], "goods", x["goods_sign_after"], "heads", list(x["headings"])[:4])
    json.dump(out, open(ROOT + "/data/frequency_prior.json", "w"), indent=1, ensure_ascii=False)
