"""Words listed with one unit each (runs of 3+ 'word 1' entries on a tablet, not followed by a fraction) are
most likely persons. Do their endings differ from the rest of the vocabulary? Salgarella (2025) notes that
Linear A names in -RU / -RE come out in Linear B as -o (Greek -os). Linear B Knossos run the same way as a
check that the method finds Greek name endings."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import aegean, collections, re, json, random
from scipy.stats import fisher_exact
SYL = re.compile(r"^[A-Z]{0,2}[AEIOU][₂₃]?$")
def lists(corpus, pref=None):
    names, tabs = set(), collections.defaultdict(set)
    for d in aegean.load(corpus):
        if pref and not d.id.startswith(pref): continue
        toks = [t for t in d.tokens if t.kind.value != "separator"]; seq = []
        for i, t in enumerate(toks[:-1]):
            nxt = toks[i + 1]
            if t.kind.value == "word" and "-" in t.text and nxt.kind.value == "numeral" and nxt.text == "1" \
               and not (i + 2 < len(toks) and toks[i + 2].kind.value == "logogram" and len(toks[i + 2].text) <= 2):
                seq.append(t.text.upper())
        if len(seq) >= 3:
            names |= set(seq)
            for w in seq: tabs[w].add(re.sub(r"[a-e]$", "", d.id.split("+")[0]))
    return names, tabs
def vocab(corpus, pref=None):
    V = set()
    for d in aegean.load(corpus):
        if pref and not d.id.startswith(pref): continue
        for t in d.tokens:
            if t.kind.value == "word" and "-" in t.text:
                w = t.text.upper()
                if all(SYL.match(s) for s in w.split("-")): V.add(w)
    return V
def test(names, tabs, V, endings, label, drop=()):
    N = [w for w in V if w in names and w not in drop]; O = [w for w in V if w not in names and w not in drop]
    hit = lambda w: w.split("-")[-1] in endings
    a, b = sum(map(hit, N)), sum(map(hit, O))
    _, p = fisher_exact([[a, len(N) - a], [b, len(O) - b]], alternative="greater")
    # tablet-level: shuffle which tablets' lists count as name lists is not possible; instead leave each tablet out
    T = sorted({t for w in N for t in tabs[w]}); loo = []
    for t in T:
        N2 = [w for w in N if tabs[w] - {t}]
        a2 = sum(map(hit, N2)); loo.append(round(a2 / max(len(N2), 1), 3))
    r = dict(corpus=label, endings=sorted(endings), names=len(N), names_hit=a, share_names=round(a / len(N), 3),
             others=len(O), others_hit=b, share_others=round(b / len(O), 3), p=round(p, 5), tablets=len(T),
             leave_one_tablet_out=[min(loo), max(loo)])
    print(r); return r
res = []
nA, tA = lists("lineara"); VA = vocab("lineara")
drop = {"PA-JA-RE", "DI-DE-RU"}     # the two words the claim was built on
res.append(test(nA, tA, VA, {"RE", "RU"}, "Linear A: -RE/-RU", drop))
res.append(test(nA, tA, VA, {s for s in {x.split('-')[-1] for x in VA} if s.rstrip("₂₃").endswith("U")}, "Linear A: any final -U", drop))
res.append(test(nA, tA, VA, {s for s in {x.split('-')[-1] for x in VA} if s.rstrip("₂₃").endswith("A")}, "Linear A: any final -A", drop))
nB, tB = lists("damos", "KN"); VB = vocab("damos", "KN")
res.append(test(nB, tB, VB, {s for s in {x.split('-')[-1] for x in VB} if s.endswith("O")}, "Linear B Knossos: any final -O (Greek -os)"))
res.append(test(nB, tB, VB, {s for s in {x.split('-')[-1] for x in VB} if s.endswith("A")}, "Linear B Knossos: any final -A"))
json.dump(res, open(ROOT + "/data/name_endings.json", "w"), indent=1, ensure_ascii=False)
