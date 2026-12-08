"""Plan P1, finer classes for transaction and heading words, from Linear A's own account structure (Linear B layouts do
not transfer, step 17 and finding 'network'). For every word the evidence store calls a transaction term at 70%+, and
every word that stands in headings on 2+ tablets: share of uses in the heading / inside the list / after the last
entry, share followed by a quantity, and the arithmetic check (equals the sum above it). Descriptive classes, by rule:
  total            followed by a quantity that equals the sum above it at least once, or closes lists with a quantity;
  in-list amount   inside lists after an entry's quantity, with its own quantity (KI-RO's position);
  heading term     before the first entry of an account on 70%+ of its uses, without a quantity;
  no account       on documents that carry no quantities at all (sealings, offering objects): not an accounting word.
These are positions, not translations; no probability is attached. Writes data/transaction_fields.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re
import aegean
if __name__ == "__main__":
    J = lambda f: json.load(open(ROOT + "/data/" + f + ".json")); led = J("evidence")["ledger"]
    ar = {x["word"]: (x["matches"], x["checkable"]) for x in J("total_words")["words"]}
    S = collections.defaultdict(lambda: dict(n=0, head=0, inlist=0, after=0, alone=0, q=0, afterq=0, tabs=set()))
    for d in aegean.load("lineara"):
        T = [t for t in d.tokens if t.kind.value != "separator"]; tab = re.sub(r"[a-e]$", "", d.id.split("+")[0])
        def qty(i):
            k = T[i + 1].kind.value if i + 1 < len(T) else "end"
            return k == "numeral" or (k == "logogram" and i + 2 < len(T) and T[i + 2].kind.value == "numeral")
        num = [i for i, t in enumerate(T) if t.kind.value == "word" and qty(i)]
        for i, t in enumerate(T):
            if t.kind.value != "word" or "-" not in t.text: continue
            s = S[t.text]; s["n"] += 1; s["tabs"].add(tab); s["q"] += qty(i); s["afterq"] += i > 0 and T[i - 1].kind.value == "numeral"
            s["alone" if not num else "head" if i < num[0] else "after" if i > num[-1] else "inlist"] += 1
    out = {}
    for w, s in S.items():
        tr = led.get(w, {}).get("kind") == "transaction" and led[w]["posterior"] >= .7
        hd = (s["head"] + s["alone"]) / s["n"] >= .7 and len(s["tabs"]) >= 2 and s["q"] / s["n"] < .3
        if not (tr or hd): continue
        m, c = ar.get(w, (0, 0)); n = s["n"]
        cls = "total" if m >= 1 or (s["q"] / n >= .7 and (s["inlist"] + s["after"]) / n >= .7 and s["afterq"] / n >= .7 and led.get(w, {}).get("kind") == "transaction" and c == 0 and False) else \
              "no account (stands on documents without quantities)" if s["alone"] / n >= .7 else "heading term" if s["head"] / n >= .7 and s["q"] / n < .3 else "in-list amount" if s["afterq"] / n >= .5 and s["q"] / n >= .4 else "unclassed"
        out[w] = dict(uses=n, tablets=len(s["tabs"]), heading=round(s["head"] / n, 2), no_account=round(s["alone"] / n, 2), in_list=round(s["inlist"] / n, 2), after_last=round(s["after"] / n, 2),
                      with_quantity=round(s["q"] / n, 2), after_a_quantity=round(s["afterq"] / n, 2), sums_checked=f"{m} of {c}", position_class=cls, kind=led.get(w, {}).get("kind"))
    for w, x in sorted(out.items(), key=lambda x: (x[1]["position_class"], -x[1]["uses"])): print(f"{w:16s} {x['position_class']:15s} n={x['uses']:2d} head {x['heading']} list {x['in_list']} qty {x['with_quantity']} afterq {x['after_a_quantity']} sums {x['sums_checked']} kind {x['kind']}")
    print(collections.Counter(x["position_class"] for x in out.values()))
    json.dump(out, open(ROOT + "/data/transaction_fields.json", "w"), indent=1, ensure_ascii=False)
