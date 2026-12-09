"""Annotate every inscribed object: each word and sign with what is known about it, the evidence, whether it agrees
with the literature, and what is not known; one colour per token and per object, from green (meaning known) to red
(nothing known).
Levels: 4 green        meaning known (totals, 'owed', identified places; goods signs of known meaning; numbers)
        3 light green  kind known at 80%+ (a person, a place, an accounting or formula word), or a known good with an
                       unread qualifier
        2 yellow       class known: a name (person or place) at 80%+; a mark on a sealing (function known, sense not)
        1 orange       probable only (50-80%), or a sign used as an abbreviation whose sense is unknown
        0 red          unknown word or undeciphered sign
        grey           damaged or illegible (not counted)
Object score = mean level / 4 over its words and signs (numbers are left out: they are always read).
Evidence links name the finding on the site. Literature: published proposals for each word with our test verdict
(data/proposals_verdicts.json), the papers that cite the object (data/literature.json), and hand-checked notes
(HAND below) where an object was verified against the literature one by one.
Writes data/annotations.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, re
import aegean
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
GOODS = {"GRA": "grain", "VIN": "wine", "OLE": "oil", "OLIV": "olives", "NI": "figs", "FIC": "figs", "CYP": "cyperus", "VIR": "man / person", "MUL": "woman", "OVIS": "sheep", "CAP": "goat", "SUS": "pig",
         "BOS": "cattle", "TELA": "cloth", "AROM": "aromatic", "HIDE": "hide", "AU": "pig (sign AU)", "*21F": "ewe", "*21M": "ram", "*22F": "she-goat", "*22M": "he-goat", "*23M": "ox", "*23F": "cow", "*131A": "wine", "*131B": "wine", "*131C": "wine", "VINa": "wine", "VINb": "wine"}
MEAN = {"KU-RO": "total", "PO-TO-KU-RO": "grand total", "KI-RO": "owed / outstanding", "PA-I-TO": "Phaistos", "SU-KI-RI-TA": "Sybrita", "I-DA": "Mount Ida", "A-DI-KI-TE": "Dikte", "A-DI-KI-TE-TE": "Dikte (a form of)", "SE-TO-I-JA": "Setoia"}
FACTOR_FINDING = {"anchor": "knossosnames", "usage": "roles3", "list": "meaningsearch", "unit list": "kiro", "arithmetic": "accounts", "findspot": "formula", "derivation": "network", "logogram": "meaningsearch", "vessel name": "vocabbench",
                  "frequency": "meaningsearch", "people count": "meaningsearch", "entry slot": "meaningsearch"}
LABEL = {"name": "a name (person or place)", "person": "a person (name or designation)", "place": "a place", "transaction": "an accounting word", "religious": "a word of the offering formula", "other": "a goods or vessel sign written out"}
COL = ["red", "orange", "yellow", "lightgreen", "green"]
HAND = {  # objects checked one by one against the literature
 "HT25a": dict(checked="2026-12-08", note="A list of individuals with 1 each. Uchitel ('Listing by age and occupation in Minoan Linear A') prints every word as its own entry and restores the lost numbers after DI-NA-U, TU-QE-NU and DU-RU-WI: 11 preserved entries plus about 5 lost make the 16 of KU-RO on side b. So the three places where two words stand before one number are lost numerals, not two-word entries (our first reading on 8 Dec was wrong on this). Uchitel takes DI-NA-U, which recurs inside the list, as a supervisor of a work team ('decurion'); Davis (2026) lists DI-NA-U at Haghia Triada and Knossos and A-RI-NI-TA at Haghia Triada and Zakros among words shared between sites.", agrees=True),
 "HT25b": dict(checked="2026-12-08", note="KU-RO 16 totals the list on side a; then WI-TE-RO, I-TI and two counts of men, 28 + 24 = KU-RO 52. 'Total' for KU-RO is considered secure on this tablet (Schoep 2002; Younger 2003, cited by Davis 2026). WI-TE-RO stands where a heading would; its sense is unknown.", agrees=True)}
def sign_token(x, sealing):
    base = re.split(r"\+", x)[0]
    if x in GOODS: return 4, GOODS[x], "goods sign of known meaning"
    if base in GOODS: return 3, GOODS[base] + " (with an unread qualifier)", "known good, qualifier not understood"
    if re.match(r"^\*4\d\d", x) or "VAS" in x: return 3, "a vessel", "vessel sign"
    if sealing: return 2, "mark on a sealing", "function known (seals keep to one set of marks: finding sealmarks), sense unknown"
    if re.fullmatch(r"[A-Z]+[₂₃]?", x): return 1, "abbreviation", "a syllabic sign used as a goods or transaction sign; sense unknown"
    return 0, "undeciphered sign", "no value and no meaning known"
if __name__ == "__main__":
    led = J("evidence")["ledger"]; O = {o["id"]: o for o in J("objects")}; R = J("readings"); FORM = {x["form"]: x["canon"] for x in J("formula")}
    props = collections.defaultdict(list)
    for r in J("proposals_verdicts")["rows"]: props[r["word"]].append(dict(gloss=r["gloss"], source=r["source"].split(",")[0], verdict=r["verdict"], cat=r["cat"]))
    cited = collections.defaultdict(list)
    for p in J("literature"):
        for i in p.get("inscriptions") or []: cited[i].append((p.get("cited") or 0, f"{(p['authors'] or ['?'])[0].split()[-1]} {p['year']}"))
    PC = J("people_counts")["Linear A"]["list"]; out = {}
    for d in aegean.load("lineara"):
        o = O.get(d.id, {}); sealing = o.get("group") == "Sealing devices"; toks = []; unknown = []; lit = []; T = [t for t in d.tokens if t.kind.value != "separator"]
        for i, t in enumerate(T):
            k = t.kind.value; x = t.text
            if k == "numeral": toks.append(dict(t=x, c="num")); continue
            if k == "unknown": toks.append(dict(t=x if len(x) < 12 else "[…]", c="grey", n="damaged or illegible")); continue
            if k == "logogram" or (k == "word" and "-" not in x):
                lv, g, why = sign_token(x, sealing); toks.append(dict(t=x, c=COL[lv], lv=lv, g=g, n=why))
                if lv == 0: unknown.append(x)
                continue
            e = led.get(x)
            if x in MEAN: lv, g = 4, "“" + MEAN[x] + "”"
            elif e and e["label_p"] >= .8 and e["label"] != "name": lv, g = 3, LABEL[e["label"]]
            elif e and e["label_p"] >= .8: lv, g = 2, LABEL["name"]
            elif e and e["label_p"] >= .5: lv, g = 1, "probably " + LABEL.get(e["label"], e["label"])
            else: lv, g = 0, "unknown word"
            tk = dict(t=x, c=COL[lv], lv=lv, g=g)
            if e:
                tk["p"] = e["label_p"]; tk["ev"] = [dict(f=f, finding=FACTOR_FINDING.get(f, "meaningsearch")) for f in e["factors"]]
                if e.get("entry") == "group": tk["g"] += "; a group of people"
            if x in FORM: tk["ev"] = tk.get("ev", []) + [dict(f="offering formula" + ("" if FORM[x] == x else f" (variant of {FORM[x]})"), finding="formula")]
            if x in props:
                tk["lit"] = props[x]
                for pr in props[x]:
                    if pr["verdict"].startswith("fits"): lit.append(f"{x}: {pr['gloss']} ({pr['source']}) fits")
                    elif pr["verdict"] == "does not fit": lit.append(f"{x}: {pr['gloss']} ({pr['source']}) does NOT fit where the word stands")
            if lv == 0: unknown.append(x)
            toks.append(tk)
        scored = [t["lv"] for t in toks if "lv" in t]
        if not toks: continue
        score = round(sum(scored) / (4 * len(scored)), 3) if scored else None
        colour = "grey" if score is None else COL[min(4, int(score * 5))] if score < 1 else "green"
        notes = []; a = re.sub(r"[a-e]$", "", d.id.split("+")[0]); words = [t for t in T if t.kind.value == "word" and "-" in t.text]
        ones = sum(1 for i, t in enumerate(T[:-1]) if t.kind.value == "word" and T[i + 1].kind.value == "numeral" and T[i + 1].text == "1")
        if ones >= 3: notes.append(dict(text=f"A list of {ones} entries with 1 each: individuals (persons or their designations).", finding="kiro"))
        for c in (R.get(a, {}).get("sums") or []) if d.id == a or d.id.endswith(("a", "b")) and any(t.text == "KU-RO" for t in T) else []:
            notes.append(dict(text=f"KU-RO {c['total']}: " + ("equals the sum of the entries above it." if c["agrees"] else f"does not equal the sum above ({c['sum_above']}) with the simple section rule."), finding="accounts"))
        for i in range(len(T) - 2):
            if T[i].kind.value == "word" and "-" in T[i].text and T[i + 1].kind.value == "word" and "-" in T[i + 1].text and T[i + 2].kind.value == "numeral" and i and T[i - 1].kind.value == "numeral":
                notes.append(dict(text=f"{T[i].text} {T[i + 1].text} stand before one number: a two-word entry, or a number lost after {T[i].text} (as on HT 25a).", finding=None)); break
        if any(t.text in FORM for t in words): notes.append(dict(text="Carries words of the offering formula (fixed order across sanctuaries).", finding="formula"))
        grp = [t.text for t in words if PC.get(t.text, {}).get("entry", "").startswith("group")]
        if grp: notes.append(dict(text="Counted with two or more people, so groups not individuals: " + ", ".join(sorted(set(grp))) + ".", finding="meaningsearch"))
        if sealing and scored: notes.append(dict(text="A sealing: the sign is a mark that goes with the seal, not a word.", finding="sealmarks"))
        dmg = sum(1 for t in toks if t["c"] == "grey")
        cs = sorted(cited.get(d.id, []), reverse=True)
        out[d.id] = dict(site=d.meta.site, object=o.get("object"), group=o.get("group"), score=score, colour=colour, tokens=toks, notes=notes, literature=sorted(set(lit)),
                         cited_by=dict(papers=len(cs), most_cited=[x[1] for x in cs[:4]]), unknown=sorted(set(unknown)), damaged=dmg, hand_checked=HAND.get(d.id))
    json.dump(out, open(ROOT + "/data/annotations.json", "w"), ensure_ascii=False, separators=(",", ":"))
    c = collections.Counter(x["colour"] for x in out.values()); print(len(out), dict(c)); g = collections.defaultdict(collections.Counter)
    for x in out.values(): g[x["group"]][x["colour"]] += 1
    for k, v in g.items(): print(k, dict(v))
    print(_os.path.getsize(ROOT + "/data/annotations.json") // 1024, "KB"); x = out["HT25a"]; print(x["score"], x["colour"], [(t["t"], t["c"]) for t in x["tokens"]], x["notes"], x["cited_by"])
