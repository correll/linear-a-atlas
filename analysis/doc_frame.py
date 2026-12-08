"""Document frame: on administrative documents, each word token is a heading (before the first entry, no
quantity), an entry (followed by a quantity), a total (KU-RO / PO-TO-KU-RO in Linear A, to-so / to-sa in Linear B)
or 'inside, no quantity' (between entries, not followed by a quantity: sub-headings, qualifiers, titles).
Shares per script and the commonest 'inside' words. Linear B (Knossos + Pylos) documents with 2+ entries; per-document shares with a
10,000-draw bootstrap over documents. Writes data/doc_frame.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections, random
import numpy as np, aegean
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
TOT = {"KU-RO", "PO-TO-KU-RO", "to-so", "to-sa"}
def frame(docs):
    c = collections.Counter(); inside = collections.Counter(); n = 0
    for d in docs:
        T = [t for t in d.tokens if t.kind.value != "separator"]
        q = lambda i: i + 1 < len(T) and (T[i + 1].kind.value == "numeral" or (T[i + 1].kind.value == "logogram" and i + 2 < len(T) and T[i + 2].kind.value == "numeral"))
        W = [i for i, t in enumerate(T) if t.kind.value == "word"]
        E = [i for i in W if q(i)]
        if len(E) < 2: continue
        n += 1
        for i in W:
            w = T[i].text
            k = "total" if w in TOT else "entry" if q(i) else "heading" if i < E[0] else "inside, no quantity"
            c[k] += 1
            if k == "inside, no quantity": inside[w] += 1
    tot = sum(c.values()); return n, {k: round(v / tot, 3) for k, v in c.items()}, inside
def per_doc(docs):
    out = []
    for d in docs:
        n, s, _ = frame([d])
        if n: out.append(s.get("inside, no quantity", 0.0))
    return np.array(out)
LAd = [d for d in aegean.load("lineara") if O.get(d.id, {}).get("group") == "Administrative clay"]
nA, sA, iA = frame(LAd); print("Linear A", nA, sA, iA.most_common(15))
LB = [d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")]
nB, sB, iB = frame(LB); print("Linear B", nB, sB, iB.most_common(15))
pa, pb = per_doc(LAd), per_doc(LB)
rng = np.random.default_rng(3); N = 10000
diff = np.array([rng.choice(pb, len(pb)).mean() - rng.choice(pa, len(pa)).mean() for _ in range(N)])
res = dict(per_document_inside_share=dict(linear_a_mean=round(float(pa.mean()), 3), linear_a_zero=round(float((pa == 0).mean()), 3),
           linear_b_mean=round(float(pb.mean()), 3), linear_b_zero=round(float((pb == 0).mean()), 3),
           difference_ci95=[round(float(np.percentile(diff, 2.5)), 3), round(float(np.percentile(diff, 97.5)), 3)]))
print(res)
json.dump(dict(linear_a=dict(documents=nA, shares=sA, inside_words=iA.most_common(40)), linear_b=dict(documents=nB, shares=sB, inside_words=iB.most_common(40)), **res),
          open(ROOT + "/data/doc_frame.json", "w"), indent=1, ensure_ascii=False)
