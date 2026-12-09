"""Plan P1, classes within kinds, assembled from measured results (each class names its evidence):
  transaction: total (sums checked or position after the entries), owed / deficit, balance, assessment, heading term,
               in-list amount word (co/transaction_fields.py; published readings, data/literature_readings.json)
  religious:   formula verb (slot 1), formula object (JA-SA-SA-RA-ME), fixed formula word, variable slot-2 word
               (dedicant or place name; co/formula_slot2: one sanctuary each)
  person:      group (counted with 2+ people; Linear B: 88% not personal names) or individual (counted with 1)
  place:       place name; derived form (-JA adjective, -TI 'from')
Writes data/classes.json; shown in the annotations."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
if __name__ == "__main__":
    L = J("evidence")["ledger"]; TF = J("transaction_fields"); LIT = J("literature_readings"); FS = J("formula_slots"); S2 = J("formula_slot2")["slot2"]
    PC = J("people_counts")["Linear A"]["list"]
    C = {}
    def put(w, cls, ev): C.setdefault(w, dict(cls=cls, evidence=[]))["evidence"].append(ev)
    LITC = {"total": "total", "grand total": "total", "deficit, owed": "owed / deficit", "owed": "owed / deficit", "balance": "balance", "assessment": "assessment"}
    for w, rs in LIT.items():
        for r in rs:
            for k, c in LITC.items():
                if r["kind"] == "transaction" and r["reading"].startswith(k) and r["strength"] in ("secure", "perhaps"): put(w, c, f"published: {r['reading']} ({r['source']}, {r['strength']})")
            if "heading" in r["reading"]: put(w, "heading term", f"published: {r['reading']} ({r['source']})")
    for w, x in TF.items():
        if x["kind"] != "transaction": continue
        pc = x["position_class"]
        if pc == "total" and w not in C: put(w, "total", f"position: total in {x['tablets']} tablets (co/transaction_fields)")
        elif pc == "heading term" and w not in C: put(w, "heading term", "position: heads lists (co/transaction_fields)")
        elif pc == "in-list amount" and w not in C: put(w, "in-list amount word", "position: inside lists with an amount (co/transaction_fields)")
    verb = {v for x in FS if x["word"].startswith("A-TA-I-*301") for v in x.get("variants", {})} | {"A-TA-I-*301-WA-JA"}
    for x in FS:
        for v in list(x.get("variants", {})) + [x["word"]]:
            if v in verb: put(v, "formula verb (slot 1)", "first word of the offering formula (co/formula_slots)")
            elif "SA-SA-RA" in v: put(v, "formula object", "JA-SA-SA-RA-ME and variants: published 'offering' (Salgarella 2025, after Davis 2014)")
            elif v not in C: put(v, "fixed formula word", f"recurs in the formula at several sanctuaries (co/formula_slots, n={x['n']})")
    for w, site in S2.items():
        if w not in C: put(w, "variable formula word (dedicant or place)", f"slot 2 of the formula, only at {site} (co/formula_slot2)")
    for w, x in PC.items():
        if w in C: continue
        if x["entry"].startswith("group"): put(w, "group of people", f"counted with {max(x['counts'])} people (co/people_counts; Linear B: such words are not personal names 88%)")
        elif x["entry"].startswith("individual"): put(w, "individual", "counted with 1 person (co/people_counts)")
    UL = J("unit_lists")["Linear A words in unit lists"]
    for w in UL:
        if w not in C and L.get(w, {}).get("label") in ("person", "name"): put(w, "individual", "an entry with 1 in a run of 3+ such entries (co/unit_lists; Linear B: person or title 72%)")
    for w, e in L.items():
        if w in C: continue
        if e.get("entry") == "individual" and e["label"] in ("person", "name"): put(w, "individual", "counted with 1 person (co/people_counts)")
        elif e["label"] == "place" and float(e["label_p"]) >= .5:
            put(w, "place (derived form)" if re.search(r"-(JA|TI|TE)$", w) else "place name", "kind place in the evidence store" + (" with a -JA/-TI/-TE ending" if re.search(r"-(JA|TI|TE)$", w) else ""))
    # G1 for the cascade on Linear B (co/class_check_lb.py): how often each class is right there
    try:
        CK = J("class_check_lb")["hand key + series key"]
        CAL = {"individual": f"Linear B check: right {CK['individual']['precision']:.0%} (chance {CK['individual']['null_mean']:.0%}) — 'individual' means a likely personal name, not a sure one",
               "group of people": f"Linear B check: right {CK['group']['precision']:.0%}, but chance is {CK['group']['null_mean']:.0%} — no better than the base rate",
               "total": "Linear B check: the sum rule finds no total word there (several goods per tablet); in Linear A it rests on KU-RO's own record (4 of 12 sums, p 0.002) and the published reading"}
        for x in C.values():
            if x["cls"] in CAL: x["calibration"] = CAL[x["cls"]]
    except FileNotFoundError: pass
    json.dump(C, open(ROOT + "/data/classes.json", "w"), indent=1, ensure_ascii=False)
    print(len(C), "words with a class"); print(collections.Counter(x["cls"] for x in C.values()).most_common())
