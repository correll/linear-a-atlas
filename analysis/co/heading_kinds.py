"""P1 class 'heading': a word that opens a document, is not followed by a number itself, and has 2+ numbered entries
after it. What kind of word stands there? Linear B (Knossos + Pylos, key words: hand key and series key): the kinds of
heading words, against the kinds of all keyed words that stand in entry slots (word + number). Linear A: the heading
words and what the evidence store says about them. Writes data/heading_kinds.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, re, sys
import aegean
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD, RARE_OTHER
from corpus_corrections import load_lineara
K = {**SERIES_GOLD, **RARE_OTHER, **GOLD}
ok = lambda w: "-" in w and not re.search(r"[\[\]?⟦⟧•̣]", w)
def scan(docs):
    H, E = collections.Counter(), collections.Counter()
    for d in docs:
        T = [t for t in d.tokens if t.kind.value not in ("separator",)]
        if not T or T[0].kind.value != "word" or not ok(T[0].text): continue
        num = lambda i: i < len(T) and (T[i].kind.value == "numeral" or (T[i].kind.value == "logogram" and i + 1 < len(T) and T[i + 1].kind.value == "numeral"))
        entries = [T[i].text for i in range(1, len(T)) if T[i].kind.value == "word" and ok(T[i].text) and num(i + 1)]
        if not num(1) and len(entries) >= 2: H[T[0].text] += 1
        for w in entries: E[w] += 1
    return H, E
H, E = scan([d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")])
hk = collections.Counter(K[w] for w in H if w in K); ek = collections.Counter(K[w] for w in E if w in K)
lb = dict(heading_words=len(H), keyed=sum(hk.values()), heading_kinds=dict(hk.most_common()), entry_kinds=dict(ek.most_common()),
          heading_shares={k: round(v / sum(hk.values()), 3) for k, v in hk.most_common()}, entry_shares={k: round(v / sum(ek.values()), 3) for k, v in ek.most_common()})
HA, EA = scan(load_lineara()); L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
la = [dict(word=w, documents=n, store=L.get(w, {}).get("label"), p=L.get(w, {}).get("label_p")) for w, n in HA.most_common()]
out = dict(linear_b=lb, linear_a_headings=la)
json.dump(out, open(ROOT + "/data/heading_kinds.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(lb)); print(len(la), la[:40])
