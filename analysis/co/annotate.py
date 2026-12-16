"""Annotate every inscribed object: each word and sign with what is known about it, the evidence, whether it agrees
with the literature, and what is not known; one colour per token and per object, from green (meaning known) to red
(nothing known).
Levels: 4 green        meaning known (totals, 'owed', identified places; goods signs of known meaning; numbers)
        3 light green  kind known at 80%+ (a person, a place, an accounting or formula word), or a known good with an
                       unread qualifier
        2 yellow       class known: a name (person, including titles, or place) at 80%+; a mark on a sealing (function known, sense not)
        1 orange       probable only (50-80%), or a sign used as an abbreviation whose sense is unknown
        0 red          unknown word or undeciphered sign
        grey           damaged or illegible (not counted)
Object score = mean level / 4 over its words and signs (numbers are left out: they are always read).
Evidence links name the finding on the site. Literature: published proposals for each word with our test verdict
(data/proposals_verdicts.json), the papers that cite the object (data/literature.json), and hand-checked notes
(HAND below) where an object was verified against the literature one by one.
Writes data/annotations.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, itertools, collections, re
import aegean
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
GOODS = {"*559": "wool (the monogram MA+RU; Greek mallos)", "*560": "wool (MA+RU monogram, variant *560)", "MA+RU": "wool (the monogram MA+RU; Greek mallos)", "GRA": "grain", "VIN": "wine", "OLE": "oil", "OLIV": "olives", "NI": "figs", "FIC": "figs", "CYP": "cyperus", "VIR": "man / person", "MUL": "woman", "OVIS": "sheep", "CAP": "goat", "SUS": "pig",
         "BOS": "cattle", "TELA": "cloth", "AROM": "aromatic", "HIDE": "hide", "AU": "pig (sign AU)", "*21F": "ewe", "*21M": "ram", "*22F": "she-goat", "*22M": "he-goat", "*23M": "ox", "*23F": "cow", "*131A": "wine", "*131B": "wine", "*131C": "wine", "VINa": "wine", "VINb": "wine"}
MEAN = {"KU-RO": "total", "PO-TO-KU-RO": "grand total", "KI-RO": "owed / outstanding", "PA-I-TO": "Phaistos", "SU-KI-RI-TA": "Sybrita", "I-DA": "Mount Ida", "A-DI-KI-TE": "Dikte", "A-DI-KI-TE-TE": "Dikte (a form of)", "SE-TO-I-JA": "Setoia"}
FACTOR_FINDING = {"anchor": "knossosnames", "name match": "knossosnames", "usage": "roles3", "list": "meaningsearch", "unit list": "kiro", "arithmetic": "accounts", "findspot": "formula", "derivation": "network", "logogram": "meaningsearch", "vessel name": "vocabbench",
                  "frequency": "meaningsearch", "people count": "meaningsearch", "entry slot": "meaningsearch"}
LABEL = {"name": "a name (person, including titles and designations, or place)", "person": "a person (name or designation)", "place": "a place", "transaction": "an accounting word", "religious": "a word of the offering formula", "other": "a goods or vessel sign written out"}
COL = ["red", "orange", "yellow", "lightgreen", "green"]
import sys as _sys; _sys.path.insert(0, ROOT + '/analysis/co'); from hand_checks import HAND
from glyphs import glyphs as GLY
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
    for x in J("formula_slots"):
        for v in x.get("variants", {}): FORM.setdefault(v, x["word"])
    EDC = J("edition_check"); NUMC = J("numeral_check"); SPREAD = J("word_spread")["words"]; SIG = J("sigla_check"); CLS = J("classes")
    from edition_notes import Y as EDN, range_note, OTHER_SOURCE
    SEALN = collections.Counter(v["seal"].split(" =")[0] for v in EDC.values() if v.get("seal"))
    LIT = J("literature_readings"); LV = {"secure": 4, "perhaps": 3, "pair": 3, "proposed": 1}
    SECURE_KURO = {"HT9a", "HT9b", "HT11a", "HT11b", "HT13", "HT25a", "HT25b", "HT85a", "HT88", "HT89", "HT94a", "HT94b", "HT104", "HT117a", "HT118", "HT123+124a", "HT127b", "PH(?)31a", "ZA15b"}
    props = collections.defaultdict(list)
    for r in J("proposals_verdicts")["rows"]: props[r["word"]].append(dict(gloss=r["gloss"], source=r["source"].split(",")[0], verdict=r["verdict"], cat=r["cat"]))
    cited = collections.defaultdict(list)
    for p in J("literature"):
        for i in p.get("inscriptions") or []: cited[i].append((p.get("cited") or 0, f"{(p['authors'] or ['?'])[0].split()[-1]} {p['year']}"))
    PC = J("people_counts")["Linear A"]["list"]; out = {}
    # documents known only from SigLA (co/sigla_additions.py): tokens built from SigLA's reading, signs normalised
    from types import SimpleNamespace as NS
    SIGN = {"AB21f/OVIS": "*21F", "AB22f/CAP": "*22F", "A559": "*559", "AB04": "TE", "AB77": "KA"}
    def sig_tok(x):
        if x.startswith("[") or x == "?": return NS(kind=NS(value="unknown"), text=x)
        if re.fullmatch(r"\d+", x): return NS(kind=NS(value="numeral"), text=x)
        if "-" in x: return NS(kind=NS(value="word"), text=x)
        return NS(kind=NS(value="logogram"), text=SIGN.get(x, re.sub(r"^A(\d+)\w*$", r"*\1", x)))
    SIGDOCS = [NS(id=o["id"], meta=NS(site=o["site"]), tokens=[sig_tok(x) for x in ((o.get("sigla_reading") or "") + " " + (o.get("logograms") or "")).split()] or [NS(kind=NS(value="unknown"), text="[no signs read]")])
               for o in O.values() if (o.get("source") or "").startswith("SigLA")]
    for d in itertools.chain(aegean.load("lineara"), SIGDOCS):
        o = O.get(d.id, {}); sealing = o.get("group") == "Sealing devices"; toks = []; unknown = []; lit = []; T = [t for t in d.tokens if t.kind.value != "separator"]
        for i, t in enumerate(T):
            k = t.kind.value; x = t.text
            if k == "numeral": toks.append(dict(t=x, c="num")); continue
            if k == "unknown": toks.append(dict(t=x if len(x) < 12 else "[…]", c="grey", n="damaged or illegible")); continue
            if k == "logogram" or (k == "word" and "-" not in x):
                lv, g, why = sign_token(x, sealing); toks.append(dict(t=x, c=COL[lv], lv=lv, g=g, n=why, gl=GLY(x)))
                if lv == 0: unknown.append(x)
                continue
            e = led.get(x)
            if x in MEAN: lv, g = 4, "“" + MEAN[x] + "”"
            elif e and e["label_p"] >= .8 and e["label"] != "name": lv, g = 3, LABEL[e["label"]]
            elif e and e["label_p"] >= .8: lv, g = 2, LABEL["name"]
            elif e and e["label_p"] >= .5: lv, g = 1, "probably " + LABEL.get(e["label"], e["label"])
            else: lv, g = 0, "unknown word"
            if x in FORM and FORM[x] != x and lv < 2: lv, g = 2, "a word of the offering formula (variant of " + FORM[x] + ")"
            lits = LIT.get(x, []) or [dict(L_, reading=L_["reading"] + " (said of " + FORM[x] + "; this is a variant)", strength="proposed") for L_ in LIT.get(FORM.get(x, ""), [])] if x in FORM and FORM[x] != x else LIT.get(x, []); conflict = None
            for L_ in lits:
                if LV[L_["strength"]] is not None and (LV[L_["strength"]] > lv or (LV[L_["strength"]] == lv and L_["strength"] in ("secure", "perhaps"))): lv, g = LV[L_["strength"]], ("“" + L_["reading"] + "”" if L_["strength"] in ("secure", "perhaps") else L_["reading"])
            ours = e["label"] if e and e["label_p"] >= .5 else None
            for L_ in lits:
                if ours and L_["kind"] and not (L_["kind"] == ours or (ours == "name" and L_["kind"] in ("person", "place")) or (ours in ("person", "place") and L_["kind"] in ("person", "place") and L_["strength"] == "proposed")):
                    conflict = f"our evidence says {LABEL.get(ours, ours)}; {L_['source']} reads it as {L_['reading']}"; lv = min(lv, 1); g = "disputed: " + L_["reading"]
            tk = dict(t=x, c=COL[lv], lv=lv, g=g, gl=GLY(x))
            if lits: tk["pub"] = [dict(reading=L_["reading"], strength=L_["strength"], source=L_["source"]) for L_ in lits]
            if conflict: tk["conflict"] = conflict
            if e:
                tk["p"] = e["label_p"]; tk["ev"] = [dict(f=f, finding=FACTOR_FINDING.get(f, "meaningsearch")) for f in e["factors"]]
                if e.get("entry") == "group": tk["g"] += "; a group of people"
            if x in CLS: tk["cls"] = CLS[x]["cls"]; tk["cls_ev"] = CLS[x]["evidence"][0] + (" | " + CLS[x]["calibration"] if CLS[x].get("calibration") else "")
            if x in SPREAD:
                sp = SPREAD[x]; tk["spread"] = f"{'Crete-wide' if sp['n_sites'] >= 3 else 'two sites' if sp['n_sites'] == 2 else 'one site only'}: {', '.join(sp['sites'])} ({sp['n_docs']} documents)"
            if x in FORM: tk["ev"] = tk.get("ev", []) + [dict(f="offering formula" + ("" if FORM[x] == x else f" (variant of {FORM[x]})"), finding="formula")]
            if x in props:
                tk["lit"] = props[x]
                for pr in props[x]:
                    if False: pass
                    elif pr["verdict"].startswith("fits"): lit.append(f"{x}: {pr['gloss']} ({pr['source']}) fits")
                    elif pr["verdict"] == "does not fit": lit.append(f"{x}: {pr['gloss']} ({pr['source']}) does NOT fit where the word stands")
            if lv == 0: unknown.append(x)
            toks.append(tk)
        scored = [t["lv"] for t in toks if "lv" in t]
        if not toks: continue
        score = round(sum(scored) / (4 * len(scored)), 3) if scored else None
        colour = "grey" if score is None else COL[min(4, int(score * 5))] if score < 1 else "green"
        notes = []
        ed = EDC.get(d.id)
        if ed:
            meta = ", ".join(x for x in (ed["gorila"], ed["scribe"], f"Schoep 2002 type {ed['schoep_type']}" if ed["schoep_type"] else None) if x)
            if ed["our_words_not_in_edition"]: notes.append(dict(text=f"Compared with Younger's edition ({meta}): {', '.join(ed['our_words_not_in_edition'])} not found in that form there (often a notation difference for ligatures and vessel signs; otherwise a reading difference).", finding=None))
            elif ed["n_our_words"]: notes.append(dict(text=f"Compared with Younger's edition ({meta}): all {ed['n_our_words']} words agree.", finding=None))
        if ed and ed.get("seal"):
            n_same = SEALN[ed["seal"].split(" =")[0]] - 1
            notes.append(dict(text=f"Sealed with seal {ed['seal']} (Younger's edition, after GORILA){'; the same seal marks ' + str(n_same) + ' other sealings in the edition' if n_same else ''}.", finding=None))
        ek = (ed or {}).get("edition_id") or re.sub(r"[a-e]$", "", d.id)
        sg = SIG.get(d.id)
        if sg is not None:
            if sg.get("from_sign_records") and sg["ours_not_in_sigla"] and not sg["sigla_not_in_ours"]:
                notes.append(dict(text="SigLA's sign-by-sign records (Salgarella and Castellan) agree where they overlap, but do not include our " + ", ".join(sg["ours_not_in_sigla"]) + " (SigLA may record only part of this object).", finding=None))
            elif sg["ours_not_in_sigla"] or sg["sigla_not_in_ours"]:
                notes.append(dict(text="SigLA (Salgarella and Castellan) reads differently: our " + (", ".join(sg["ours_not_in_sigla"]) or "—") + "; SigLA " + (", ".join(sg["sigla_not_in_ours"]) or "—") + " (sign notation normalised; many differences are ligatures or word division).", finding=None))
            else: notes.append(dict(text="SigLA (Salgarella and Castellan) reads the same words (allowing for word division and unread signs).", finding=None))
        if range_note(d.id): notes.append(dict(text="Younger's edition: " + range_note(d.id), finding=None))
        if not (o.get("source") or "").startswith("SigLA") and not ed and sg is None and ek not in EDN and not HAND.get(d.id) and not range_note(d.id) and ek.replace("r", "").replace("v", "") not in EDN:
            notes.append(dict(text="Not cross-checked: no entry or commentary found for this object in Younger's edition (the copy read) or in SigLA. Our reading rests on our corpus alone.", finding=None))
        if ek not in EDN and re.sub(r"[rv]$", "", d.id) in EDN: ek = re.sub(r"[rv]$", "", d.id)
        if (o.get("source") or "").startswith("SigLA"): notes.append(dict(text="Known to us only from SigLA (Salgarella and Castellan, read 2026); not in our base corpus or in the copy of Younger's edition we read. Signs as SigLA gives them" + (f"; size {o['size']}" if o.get("size") else "") + ".", finding=None))
        if ek in EDN: notes.append(dict(text=(f"Published description ({OTHER_SOURCE[ek]}, summarised): " if ek in OTHER_SOURCE else "Younger's commentary (summarised): ") + EDN[ek], finding=None))
        if False and d.id in NUMC:
            nc = NUMC[d.id]; notes.append(dict(text=f"Numbers: the transliteration has {nc['reading_only'] or 'nothing'} where the sign string has {nc['glyphs_only'] or 'nothing'}; one of the two fields of our corpus is wrong." + ((" Younger's edition has " + str(ed["numbers_edition"]["glyph_values_in_edition"]) + ", as the sign string: the transliteration is wrong.") if ed and ed.get("numbers_edition", {}).get("glyph_values_in_edition") and not ed["numbers_edition"]["reading_values_in_edition"] else ""), finding=None))
        a = re.sub(r"[a-e]$", "", d.id.split("+")[0]); words = [t for t in T if t.kind.value == "word" and "-" in t.text]
        ones = sum(1 for i, t in enumerate(T[:-1]) if t.kind.value == "word" and T[i + 1].kind.value == "numeral" and T[i + 1].text == "1")
        if ones >= 3: notes.append(dict(text=f"A list of {ones} entries with 1 each: individuals (persons or their designations).", finding="kiro"))
        for c in (R.get(a, {}).get("sums") or []) if d.id == a or d.id.endswith(("a", "b")) and any(t.text == "KU-RO" for t in T) else []:
            notes.append(dict(text=f"KU-RO {c['total']}: " + ("equals the sum of the entries above it." if c["agrees"] else f"does not equal the sum above ({c['sum_above']}) with the simple section rule."), finding="accounts"))
        for i in range(len(T) - 2):
            if T[i].kind.value == "word" and "-" in T[i].text and T[i + 1].kind.value == "word" and "-" in T[i + 1].text and T[i + 2].kind.value == "numeral" and i and T[i - 1].kind.value == "numeral":
                if led.get(T[i].text, {}).get("label") == "transaction" or T[i].text in LIT and any(L_["kind"] == "transaction" for L_ in LIT[T[i].text]): continue
                notes.append(dict(text=f"{T[i].text} {T[i + 1].text} stand before one number. Usually a numeral is lost after {T[i].text} (as the edition restores on HT 25a), or {T[i].text} is a heading or subheading (as SA-TA on HT 117a); rarely one entry of two words.", finding=None)); break
        if d.id in SECURE_KURO: notes.append(dict(text="KU-RO 'total' is treated as secure on this tablet in the literature (Schoep 2002; Younger 2003; cited in Davis 2026).", finding="accounts"))
        disputed = [t for t in toks if t.get("conflict")]
        if disputed: notes.append(dict(text="Our evidence and the literature disagree on: " + "; ".join(f"{t['t']} ({t['conflict']})" for t in disputed) + ".", finding=None))
        if any(t.text in FORM for t in words): notes.append(dict(text="Carries words of the offering formula (fixed order across sanctuaries).", finding="formula"))
        grp = [t.text for t in words if PC.get(t.text, {}).get("entry", "").startswith("group")]
        if grp: notes.append(dict(text="Counted with two or more people, so groups not individuals: " + ", ".join(sorted(set(grp))) + ".", finding="meaningsearch"))
        if sealing and scored: notes.append(dict(text="A sealing: the sign is a mark that goes with the seal, not a word.", finding="sealmarks"))
        dmg = sum(1 for t in toks if t["c"] == "grey")
        cs = sorted(cited.get(d.id, []), reverse=True)
        out[d.id] = dict(site=d.meta.site, object=o.get("object"), group=o.get("group"), score=score, colour=colour, tokens=toks, notes=notes, literature=sorted(set(lit)),
                         cited_by=dict(papers=len(cs), most_cited=[x[1] for x in cs[:4]]), unknown=sorted(set(unknown)), damaged=dmg, hand_checked=HAND.get(d.id), edition=EDC.get(d.id), numeral_mismatch=NUMC.get(d.id), published=sorted({f"{t['t']}: {p['reading']} ({p['source']}; {p['strength']})" for t in toks for p in t.get('pub', [])}))
    json.dump(out, open(ROOT + "/data/annotations.json", "w"), ensure_ascii=False, separators=(",", ":"))
    c = collections.Counter(x["colour"] for x in out.values()); print(len(out), dict(c)); g = collections.defaultdict(collections.Counter)
    for x in out.values(): g[x["group"]][x["colour"]] += 1
    for k, v in g.items(): print(k, dict(v))
    print(_os.path.getsize(ROOT + "/data/annotations.json") // 1024, "KB"); x = out["HT25a"]; print(x["score"], x["colour"], [(t["t"], t["c"]) for t in x["tokens"]], x["notes"], x["cited_by"])
