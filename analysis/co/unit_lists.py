"""Plan P1/P4: a document-level factor to light up dark artifacts. A word that stands in a run of 3+ entries each
followed by the number 1 (a 'unit list') — is it a person? Linear B (Knossos + Pylos, hand key + format key): the
share of persons among words in unit lists, against words with quantity 1 outside such lists. Linear A check on
its own anchors. Writes data/unit_lists.json (rates, and the Linear A words in unit lists)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re, sys
import aegean
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD; from anchors import anchors
def scan(corpus, keep, minrun=3):
    inlist = collections.Counter(); single = collections.Counter()
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]; E = []   # entries: (word, quantity text)
        for i, t in enumerate(T):
            if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text):
                j = i + 1
                if j < len(T) and T[j].kind.value == "logogram": j += 1
                if j < len(T) and T[j].kind.value == "numeral":
                    frac = j + 1 < len(T) and T[j + 1].kind.value == "numeral" and not T[j + 1].text.isdigit()
                    E.append((t.text, T[j].text if not frac else "x"))
        run = []
        for w, q in E + [(None, None)]:
            if q == "1": run.append(w)
            else:
                for x in run: (inlist if len(run) >= minrun else single)[x] += 1
                run = []
    return inlist, single
if __name__ == "__main__":
    K = dict({} if _os.environ.get('HANDONLY') else SERIES_GOLD); K.update(GOLD); out = {}   # S13: HANDONLY=1 hand key only
    il, sg = scan("damos", lambda i: i[:2] in ("KN", "PY"))
    def share(C): W = [w for w in C if w in K]; return sum(K[w] == "person" for w in W), len(W), dict(collections.Counter(K[w] for w in W))
    a, n, ka = share(il); b, m, kb = share({w: 1 for w in sg if w not in il})
    out["Linear B"] = dict(in_unit_lists=dict(persons=a, words=n, kinds=ka, share=round(a / max(n, 1), 3)), quantity_1_elsewhere=dict(persons=b, words=m, kinds=kb, share=round(b / max(m, 1), 3)))
    print(out["Linear B"])
    ila, sga = scan("lineara", lambda i: True); A = {w: k for w, (k, s) in anchors().items()}
    ka = collections.Counter(A[w] for w in ila if w in A); out["Linear A anchors in unit lists"] = dict(ka)
    out["Linear A words in unit lists"] = sorted(ila); print(dict(ka), len(ila))
    json.dump(out, open(ROOT + "/data/unit_lists" + ("_step25_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1, ensure_ascii=False)
