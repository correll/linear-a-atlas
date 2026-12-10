"""Plan P23 R10 (pre-registered 06:04Z): what a list counts as a word-type cue. Linear B, Knossos and Pylos separately.
Entries = clean words followed by a number (directly or after one logogram). A document is a PEOPLE document if any of its
logograms is VIR or MUL (any variant). Statistic: share of wide-key PERSONS among classed entries on people documents
minus on other documents, averaged over length strata (2 / 3 / 4+ signs) weighted by entries; null: the people flag
shuffled among the site's documents with classed entries (10,000). Passes if p < 0.01 at BOTH sites with the same sign.
Also reported: precision of 'entry on a people document -> person' and its recall. Writes data/people_lists_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from lb_gold import GOLD
import lb_gold_series as _S
GOLD = GOLD if _os.environ.get('HANDONLY') else {**_S.SERIES_GOLD, **_S.RARE_OTHER, **GOLD}   # P27 W8
NPERM = int(_os.environ.get("NPERM", 10000))
def clean(w): return not re.search(r"[\[\]̣?]", w) and w.count("-") >= 1
def people(t): return t.kind.value == "logogram" and re.match(r"(VIR|MUL)", t.text) is not None
def entries(T):
    E = []
    for i, x in enumerate(T[:-1]):
        if x.kind.value != "word" or not clean(x.text): continue
        a = T[i + 1]; b = T[i + 2] if i + 2 < len(T) else None
        if a.kind.value == "numeral" or (a.kind.value == "logogram" and b is not None and b.kind.value == "numeral"): E.append(x.text)
    return E
out = dict(nperm=NPERM, sites={})
for s in ("KN", "PY"):
    docs = []
    for d in aegean.load("damos"):
        if d.id[:2] != s: continue
        T = [x for x in d.tokens if x.kind.value != "separator"]
        E = [(w, GOLD[w] == "person", min(len(w.split("-")), 4)) for w in entries(T) if w in GOLD]
        if E: docs.append((any(people(t) for t in T), E))
    def stat(flags):
        tot = 0; num = 0.0
        for L in (2, 3, 4):
            a = [p for f, (_, E) in zip(flags, docs) for (w, p, l) in E if l == L and f]; b = [p for f, (_, E) in zip(flags, docs) for (w, p, l) in E if l == L and not f]
            if a and b: n = len(a) + len(b); num += n * (sum(a) / len(a) - sum(b) / len(b)); tot += n
        return num / tot
    F = [f for f, _ in docs]; obs = stat(F); rng = random.Random(10); ge = 0; le = 0
    for _ in range(NPERM):
        G = F[:]; rng.shuffle(G); v = stat(G); ge += v >= obs; le += v <= obs
    allE = [(f, p) for f, E in docs for (_, p, _) in E]
    tp = sum(1 for f, p in allE if f and p); fp = sum(1 for f, p in allE if f and not p); fn = sum(1 for f, p in allE if not f and p)
    r = dict(documents=len(docs), people_documents=sum(F), classed_entries=len(allE), stratified_difference=round(obs, 3),
             p_greater=round((ge + 1) / (NPERM + 1), 4), p_less=round((le + 1) / (NPERM + 1), 4),
             person_share_on_people_docs=round(tp / max(1, tp + fp), 3), person_share_elsewhere=round(fn / max(1, len(allE) - tp - fp), 3),
             recall_of_persons=round(tp / max(1, tp + fn), 3))
    out["sites"][s] = r; print(s, r, flush=True)
json.dump(out, open(ROOT + "/data/people_lists_lb" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1)
