"""Step 46 (owner's direction): the non-administrative Linear A texts, where religious or narrative lore would sit.
Every inscribed object that is not a tablet, nodule or roundel (stone vessels, clay vessels, metal objects, ink
inscriptions, architecture, graffiti), with its words split into: words of the fixed offering formula and their
variants (data/formula.json; Davis 2014, Duhoux), names matched to cult or place names (data/lore_names.json), words
that also occur in the accounts, and the rest. Questions: how much text is there outside the accounts; how much of
it is the formula; do the remaining words recur (a shared vocabulary of cult) or occur once at one place (names of
dedicants or local places); which are the longest texts that are not the formula.
Writes data/nonadmin_profile.json and notes/non-administrative-texts.md."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, re
import aegean
KIND_OF_PLACE = {"Iouktas": "peak sanctuary", "Kophinas": "peak sanctuary", "Vrysinas": "peak sanctuary", "Troullos": "sanctuary site", "Syme": "open-air sanctuary", "Psykhro": "cave",
                 "Arkhalkhori": "cave", "Palaikastro": "peak sanctuary (Petsophas) and town", "Apodoulou": "house", "Knossos": "palace and town", "Haghia Triada": "villa and town", "Zakros": "palace and town",
                 "Kythera": "peak sanctuary (overseas)", "Thera": "town (overseas)", "Troy": "overseas", "Mycenae": "mainland", "Platanos": "tomb", "Armenoi": "cemetery"}
if __name__ == "__main__":
    O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}; J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
    FORM = {x["form"]: x["canon"] for x in J("formula")}; LORE = {m["linear_a"]: m["lore"] for m in J("lore_names")["matches"]}
    adminw = collections.Counter(); T = {}
    for d in aegean.load("lineara"):
        g = O.get(d.id, {}).get("group", ""); ws = [t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text)]
        if g == "Administrative clay": adminw.update(set(ws))
        elif g in ("Religious / votive", "Pottery & graffiti") and ws: T[d.id] = dict(site=d.meta.site, object=O[d.id].get("object"), group=g, words=ws)
    where = collections.defaultdict(set)
    for i, x in T.items():
        for w in x["words"]: where[w].add(x["site"])
    cnt = collections.Counter(w for x in T.values() for w in x["words"])
    def cls(w):
        if w in FORM: return "formula"
        if w in LORE: return "cult or place name"
        if w in adminw: return "also in accounts"
        return "other"
    for i, x in T.items():
        x["classes"] = [cls(w) for w in x["words"]]; x["place_kind"] = KIND_OF_PLACE.get(x["site"], ""); x["formula_words"] = x["classes"].count("formula"); x["other_words"] = [w for w, c in zip(x["words"], x["classes"]) if c != "formula"]
    W = [w for x in T.values() for w in x["words"]]; C = collections.Counter(cls(w) for w in W); types = set(W)
    oth = [w for w in types if cls(w) == "other"]
    summ = dict(texts=len(T), texts_with_3plus_words=sum(len(x["words"]) >= 3 for x in T.values()), word_tokens=len(W), word_types=len(types), tokens_by_class=dict(C),
                texts_with_formula=sum(x["formula_words"] > 0 for x in T.values()),
                other_types=len(oth), other_types_used_once=sum(cnt[w] == 1 for w in oth), other_types_at_2plus_sites=sorted(w for w in oth if len(where[w]) >= 2),
                other_types_repeated_at_one_site=sorted(w for w in oth if cnt[w] >= 2 and len(where[w]) == 1),
                types_shared_with_accounts=sorted(w for w in types if w in adminw))
    longest = sorted((x for x in T.items() if x[1]["formula_words"] == 0 and len(x[1]["words"]) >= 3), key=lambda x: -len(x[1]["words"]))
    summ["longest_texts_without_formula"] = [dict(id=i, site=x["site"], object=x["object"], place_kind=x["place_kind"], words=x["words"]) for i, x in longest[:15]]
    def affix(ws):
        return dict(begin=dict(collections.Counter(w.split("-")[0] for w in ws).most_common(6)), end=dict(collections.Counter(w.split("-")[-1] for w in ws).most_common(6)))
    nf = [w for i, x in longest for w in x["words"]]; summ["non_formula_long_texts"] = dict(texts=len(longest), words=len(nf), mean_signs=round(sum(len(w.split("-")) for w in nf) / max(len(nf), 1), 2), **affix(nf))
    adm = [w for w in adminw]; summ["accounts_for_comparison"] = dict(mean_signs=round(sum(len(w.split("-")) for w in adm) / len(adm), 2), **affix(adm))
    json.dump(dict(summary=summ, texts=T), open(ROOT + "/data/nonadmin_profile.json", "w"), indent=1, ensure_ascii=False)
    L = ["# The non-administrative Linear A texts (9 Dec 2026)", "", f"{summ['texts']} inscribed objects outside the accounts carry at least one whole word ({summ['texts_with_3plus_words']} carry three or more); {summ['word_tokens']} words, {summ['word_types']} different.",
         f"Words by class: {summ['tokens_by_class']}. The offering formula stands on {summ['texts_with_formula']} objects.", "",
         f"Of {summ['other_types']} words that are neither formula, known name, nor found in the accounts, {summ['other_types_used_once']} occur once. Found at two or more sites: {', '.join(summ['other_types_at_2plus_sites']) or 'none'}. Repeated at one site: {', '.join(summ['other_types_repeated_at_one_site']) or 'none'}.", "",
         "## Longest texts without the formula", ""]
    for x in summ["longest_texts_without_formula"]: L.append(f"- **{x['id']}** ({x['site']}, {x['object']}; {x['place_kind']}): {' · '.join(x['words'])}")
    L += ["", "## All texts with three or more words", ""]
    for i, x in sorted(T.items(), key=lambda x: -len(x[1]["words"])):
        if len(x["words"]) >= 3: L.append(f"- **{i}** ({x['site']}, {x['object']}): " + " · ".join(w if c != "formula" else f"*{w}*" for w, c in zip(x["words"], x["classes"])) + "  (formula words in italics)")
    open(ROOT + "/notes/non-administrative-texts.md", "w").write("\n".join(L) + "\n")
    print(json.dumps(summ, ensure_ascii=False, indent=0)[:3800])
