"""Plan P5, value of information: where would one new anchor help most? Dark artifacts are mostly outside Haghia Triada
because the anchors (Linear B name matches, published readings) are Haghia Triada words. For each site: the entry
words (followed by a quantity) and, for each of them, how many other words would get a labelled list neighbour if it
alone were identified (say, by a name match in a new Linear B text or a bilingual). Reported per site: entry words,
words already with evidence, the best single anchor and how many words it reaches, and how many anchors it takes to
reach half of the site's entry words (greedy). Writes data/voi_anchors.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re
import aegean
if __name__ == "__main__":
    led = json.load(open(ROOT + "/data/evidence.json"))["ledger"]; docs = collections.defaultdict(list)
    for d in aegean.load("lineara"):
        T = [t for t in d.tokens if t.kind.value != "separator"]; E = set()
        for i, t in enumerate(T[:-1]):
            if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text):
                j = i + 1
                if T[j].kind.value == "logogram": j += 1
                if j < len(T) and T[j].kind.value == "numeral": E.add(t.text)
        if len(E) >= 2: docs[d.meta.site].append(E)
    out = {}
    for site, D in docs.items():
        W = set().union(*D); reach = {w: set().union(*[E for E in D if w in E]) - {w} for w in W}
        best = max(sorted(reach), key=lambda w: len(reach[w])); covered = set(); picks = []
        while len(covered) < len(W) / 2 and len(picks) < len(W):
            w = max(sorted(reach), key=lambda x: len(reach[x] - covered)); picks.append(w); covered |= reach[w] | {w}   # sorted: ties by word, not by hash order
        out[site] = dict(lists=len(D), entry_words=len(W), with_evidence_now=sum(1 for w in W if w in led), kind_at_80_now=sum(1 for w in W if led.get(w, {}).get("posterior", 0) >= .8),
                         best_single_anchor=best, words_it_reaches=len(reach[best]), anchors_to_reach_half=len(picks), those_anchors=picks[:8])
        # new identifications only: words not at 80% now. Reach = linked words; first = linked words with no other settled neighbour (80% or better, terms of the accounts not counted)
        at = {w for w in W if led.get(w, {}).get("label_p", 0) >= .8}; opened = sorted(W - at); settled = {w for w in at if led[w]["label"] != "transaction"}
        bare = {w for w in W if not reach[w] & settled}; covered = set(); picks = []
        if opened:
            b1 = max(opened, key=lambda w: len(reach[w]))
            while len(covered) < len(W) / 2 and len(picks) < len(opened):
                w = max(opened, key=lambda x: len((reach[x] | {x}) - covered)); picks.append(w); covered |= reach[w] | {w}
            b2 = max(opened, key=lambda w: len(reach[w] & bare))
            out[site]["new"] = dict(settled_now=len(at), open_words=len(opened), best=b1, best_reaches=len(reach[b1]), median_reach=sorted(len(reach[w]) for w in opened)[len(opened) // 2], to_reach_half=len(picks) if len(covered) >= len(W) / 2 else None, without_settled_neighbour=len(bare), best_first=b2, best_first_reaches=len(reach[b2] & bare))
    for s, x in sorted(out.items(), key=lambda x: -x[1]["entry_words"])[:10]: print(s, x)
    json.dump(out, open(ROOT + "/data/voi_anchors.json", "w"), indent=1, ensure_ascii=False)
