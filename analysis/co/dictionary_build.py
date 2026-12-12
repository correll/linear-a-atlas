"""The Linear A dictionary as one readable document: an entry for every word with any evidence (analysis/co/evidence.py).
Each entry: what the word is (kind or class) and how sure; one person or a group; where it occurs; what it is recorded
with; published proposals and how they tested; Linear B counterpart; related spellings; role in the accounts or the
offering formula. Nothing is translated beyond what the evidence supports.
Writes data/dictionary.json and notes/dictionary.md."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, re, itertools
import aegean
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
LAB = {"name": "a name (person, including titles and designations, or place)", "person": "a person (name or designation)", "place": "a place", "transaction": "an accounting word", "religious": "a word of the offering formula", "other": "a goods or vessel sign, or its name"}
MEAN = {"KU-RO": "total", "PO-TO-KU-RO": "grand total", "KI-RO": "owed, outstanding (stands before amounts still due)", "PA-I-TO": "Phaistos", "SU-KI-RI-TA": "Sybrita", "I-DA": "Mount Ida",
        "A-DI-KI-TE": "Dikte (the mountain)", "A-DI-KI-TE-TE": "Dikte (a form of)", "SE-TO-I-JA": "Setoia (a place known from Linear B)", "TU-RU-SA": "Tylissos?", "KU-PA-RI": "a place, or the men of a place (Petras)"}
if __name__ == "__main__":
    E = J("evidence"); led = E["ledger"]; rows = collections.defaultdict(list)
    for r in E["rows"]: rows[r["word"]].append(r)
    occ = collections.defaultdict(lambda: dict(sites=collections.Counter(), docs=[], goods=collections.Counter(), q=[]))
    for d in aegean.load("lineara"):
        T = [t for t in d.tokens if t.kind.value != "separator"]
        for i, t in enumerate(T):
            if t.kind.value == "word" and t.text in led:
                o = occ[t.text]; o["sites"][d.meta.site] += 1; o["docs"].append(d.id); j = i + 1
                if j < len(T) and T[j].kind.value == "logogram": o["goods"][T[j].text] += 1; j += 1
                if j < len(T) and T[j].kind.value == "numeral" and T[j].text.isdigit(): o["q"].append(int(T[j].text))
    props = collections.defaultdict(list)
    for r in J("proposals_verdicts")["rows"]: props[r["word"]].append(f"{r['gloss']} ({r['source'].split(',')[0]}): {r['verdict']}")
    lb = collections.defaultdict(list)
    for k, v in J("greek_adaptation_3plus").items() if _os.path.exists(ROOT + "/data/greek_adaptation_3plus.json") else []:
        if k.startswith("KN"):
            for a, b in v.get("pairs", []): lb[a].append(b.lower() + " (Knossos)")
    for m in J("ab_matches"): lb[m["word"]].append(m["word"].lower() + f" ({m['linear_b_sites']})")
    lore = {m["linear_a"]: m for m in J("lore_names")["matches"]}; TF = J("transaction_fields"); FORM = {x["form"]: x["canon"] for x in J("formula")}
    stem = collections.defaultdict(list)
    for w in led:
        s = w.split("-")
        if len(s) >= 3: stem[tuple(s[:-1])].append(w)
    D = {}
    for w, x in led.items():
        o = occ[w]; rel = [v for v in stem.get(tuple(w.split("-")[:-1]), []) if v != w] if len(w.split("-")) >= 3 else []
        D[w] = dict(is_=LAB.get(x["label"], x["label"]), probability=x["label_p"], fine_kind=None if x["kind"] == "name" else dict(kind=x["kind"], probability=x["posterior"]),
                    meaning=MEAN.get(w), one_or_many=x.get("entry"), uses=x["uses"], sites=dict(o["sites"]), documents=sorted(set(o["docs"]))[:12],
                    recorded_with=dict(o["goods"].most_common(5)), quantities=sorted(o["q"])[:12], evidence=[f"{r['factor']}: {r['value']}" for r in rows[w] if r.get("hit_rate") is not None],
                    conflicts=x.get("conflicts", []), published=props.get(w, []), linear_b=sorted(set(lb.get(w, []))), see_also=rel,
                    accounts_position=TF.get(w, {}).get("position_class"), formula=("variant of " + FORM[w] if w in FORM and FORM[w] != w else "formula word" if w in FORM else None),
                    lore=(f"cf. {lore[w]['lore']} ({lore[w]['layer']}; {lore[w]['how']})" if w in lore else None))
    json.dump(D, open(ROOT + "/data/dictionary.json", "w"), indent=1, ensure_ascii=False)
    S = E["summary"]; L = ["# A Linear A dictionary, as far as the evidence goes", "",
         f"{len(D)} of {S['word_types']} word types have an entry. {S['posterior_80']} have a kind at 80% or better; {S['name_class_only_80']} more are known to be a name (person, including titles, or place); {S['probable_50_80']} are probable (50–80%).",
         "Entries say what kind of word it is, not what it means, except where a meaning is given in quotation marks. Probabilities are calibrated on Linear B. Built by `analysis/co/dictionary_build.py`; do not edit by hand.", ""]
    for title, test in (("Settled (80% or better)", lambda e: e["probability"] >= .8), ("Probable (50–80%)", lambda e: .5 <= e["probability"] < .8), ("Weak evidence only", lambda e: e["probability"] < .5)):
        L += [f"## {title}", ""]
        for w, e in sorted(D.items(), key=lambda x: (-x[1]["probability"], x[0])):
            if not test(e): continue
            b = [f"**{w}** — {e['is_']}, " + ("at least 80%" if e['probability'] >= .8 else f"{round(100 * e['probability'])}%")]
            if e["meaning"]: b.append(f"“{e['meaning']}”")
            if e["fine_kind"] and e["is_"].startswith("a name"): b.append(f"perhaps {e['fine_kind']['kind']} ({round(100 * e['fine_kind']['probability'])}%)")
            if e["one_or_many"]: b.append("a group of people, not one person" if e["one_or_many"] == "group" else "one individual")
            if e["accounts_position"]: b.append(f"in accounts: {e['accounts_position']}")
            if e["formula"]: b.append(e["formula"])
            if e["lore"]: b.append(e["lore"])
            b.append(f"{e['uses']}× at " + ", ".join(e["sites"]) if e["sites"] else f"{e['uses']}×")
            if e["recorded_with"]: b.append("with " + ", ".join(e["recorded_with"]))
            if e["quantities"]: b.append("amounts " + ", ".join(map(str, e["quantities"][:6])))
            if e["linear_b"]: b.append("Linear B: " + ", ".join(e["linear_b"]))
            if e["published"]: b.append("published: " + "; ".join(e["published"][:2]))
            if e["see_also"]: b.append("see also " + ", ".join(e["see_also"][:4]))
            b.append("evidence: " + "; ".join(e["evidence"][:3]) if e["evidence"] else "evidence: class only")
            L.append("- " + ". ".join(b) + ".")
        L.append("")
    open(ROOT + "/notes/dictionary.md", "w").write("\n".join(L))
    print(len(D), "entries;", sum(1 for e in D.values() if e["meaning"]), "with a meaning;", sum(1 for e in D.values() if e["linear_b"]), "with a Linear B counterpart;", sum(1 for e in D.values() if e["published"]), "with published proposals")
    print("\n".join(L[5:12])[:1800])
