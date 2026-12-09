"""Plan P4: a structured reading of every artifact with 4+ words, built only from the evidence store. Each word is
shown by its kind when the store gives one at 80%+ (PERSON, PLACE, formula word, sign), by its position class when it
is an accounting word (total, amount word, heading term; co/transaction_fields.py), with a question mark at 50-80%,
and as the bare word otherwise. Goods signs and numbers are copied. Where KU-RO is followed by a number, the sum of
the entries above it is checked (back to the last word that carries no quantity, which opens a section). No translation is claimed beyond kinds and positions.
Writes data/readings.json: per artifact the tokens, one gloss line, the share read and the arithmetic check."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re, sys
import aegean
sys.path.insert(0, ROOT + "/analysis/co"); from tokens import sign_class
FR = {"¹⁄₂": .5, "¹⁄₄": .25, "¹⁄₃": 1 / 3, "¹⁄₈": .125, "³⁄₄": .75, "¹⁄₁₆": 1 / 16, "¹⁄₅": .2, "²⁄₃": 2 / 3, "¹⁄₆": 1 / 6, "≈ ¹⁄₆": 1 / 6, "³⁄₈": .375}
LAB = {"name": "NAME", "person": "PERSON", "place": "PLACE", "religious": "formula word", "transaction": "accounting word", "other": "sign"}
if __name__ == "__main__":
    J = lambda f: json.load(open(ROOT + "/data/" + f + ".json")); led = J("evidence")["ledger"]; TF = J("transaction_fields")
    POS = {w: x["position_class"] for w, x in TF.items() if x["position_class"] in ("total", "in-list amount", "heading term")}
    A = collections.defaultdict(list); site = {}
    from corpus_corrections import load_lineara
    for d in load_lineara():
        a = re.sub(r"[a-e]$", "", d.id.split("+")[0]); site[a] = d.meta.site; A[a].append(d)
    out = {}
    for a, docs in A.items():
        toks = []; nw = rd = 0; checks = []
        for d in docs:
            vals = []; T = [t for t in d.tokens if t.kind.value != "separator"]
            for i, t in enumerate(T):
                k = t.kind.value
                if k == "word" and "-" in t.text:
                    nw += 1; e = led.get(t.text, {}); p = e.get("label_p", 0); w = t.text
                    if sign_class(w) == "sign": g = f"‹{w}›"; rd += 1
                    elif w in POS and (e.get("kind") == "transaction" or POS[w] == "heading term"): g = f"{POS[w]} {w}"; rd += p >= .8
                    elif p >= .8: g = f"{LAB[e['label']]} {w}"; rd += 1
                    elif p >= .5: g = f"{LAB[e['label']]}? {w}"
                    else: g = w
                    toks.append(g)
                    nk = T[i + 1].kind.value if i + 1 < len(T) else "end"   # a word without a quantity opens a new section: the sum starts again
                    if w != "KU-RO" and not (nk == "numeral" or (nk == "logogram" and i + 2 < len(T) and T[i + 2].kind.value == "numeral")): vals = []
                    if w == "KU-RO":
                        j = i + 1; v = 0; ok = False
                        while j < len(T) and T[j].kind.value == "numeral":
                            x = T[j].text; v += int(x) if x.isdigit() else FR.get(x, 0); ok = True; j += 1
                        if ok and len(vals) >= 2: checks.append(dict(total=v, sum_above=round(sum(vals), 3), agrees=abs(sum(vals) - v) <= .5)); vals = []
                elif k == "numeral":
                    toks.append(t.text)
                    if i and T[i - 1].kind.value != "numeral" and not (T[i - 1].kind.value == "word" and T[i - 1].text == "KU-RO"):
                        v = int(t.text) if t.text.isdigit() else FR.get(t.text, 0); j = i + 1
                        while j < len(T) and T[j].kind.value == "numeral": v += int(T[j].text) if T[j].text.isdigit() else FR.get(T[j].text, 0); j += 1
                        vals.append(v)
                elif k == "logogram": toks.append(f"‹{t.text}›")
                elif k == "word": toks.append(f"‹{t.text}›")
            toks.append("/")
        if nw < 4: continue
        out[a] = dict(site=site[a], words=nw, read=round(rd / nw, 3), gloss=" ".join(toks[:-1]), sums=checks)
    ok = [c["agrees"] for x in out.values() for c in x["sums"]]
    print(len(out), "artifacts; KU-RO sums checked", len(ok), "agree", sum(ok))
    for a in ("HT88", "HT117", "HT13", "PK1", "IOZa2"): print(a, out[a]["read"], out[a]["gloss"][:420], out[a]["sums"])
    json.dump(out, open(ROOT + "/data/readings.json", "w"), indent=1, ensure_ascii=False)
