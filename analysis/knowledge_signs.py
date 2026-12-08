"""Sign layer of the knowledge graph: syllabic signs (sg:), consonant series (ser:), and what is known or
measured about their sound values. Used by knowledge_build.py."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections

ROOT = ROOT + "/data/"
J = lambda n: json.load(open(ROOT + n + ".json"))
D26 = "W7138899230"

def cons(sign):
    s = re.sub(r"[₂₃]", "", sign)
    m = re.match(r"^([A-Z]*?)([AEIOU])$", s)
    return (m.group(1) or "Ø") if m else None

def run():
    ents, facts = {}, []
    def F(s, p, o, layer, status, note="", finding=None, refs=(), works=(), literal=True, rule=None):
        facts.append(dict(s=s, p=p, o=o, layer=layer, status=status, note=note, finding=finding, refs=list(refs), works=list(works), literal=literal, rule=rule))
    # frequency and examples from the vocabulary
    freq = collections.Counter(); ex = collections.defaultdict(list)
    for w in J("words"):
        for s in w["word"].split("-"):
            if cons(s) is None: continue
            freq[s] += w["n_docs"]
            if len(ex[s]) < 6 and w["n_docs"] >= 2: ex[s].append(w["word"])
    for s, n in freq.items():
        c = cons(s)
        ents["sg:" + s] = dict(id="sg:" + s, type="sign", label=s, uses=n, examples=ex[s])
        ents.setdefault("ser:" + c, dict(id="ser:" + c, type="series", label=("vowel signs" if c == "Ø" else c + "-series")))
        F("sg:" + s, "in_series", "ser:" + c, "literature", "accepted", "value carried over from Linear B, as is standard", refs=["Ventris 1952", "standard"], literal=False)
    # position (finding signpos)
    for r in J("sign_position")["rows"]:
        if "sg:" + r["sign"] not in ents: continue
        F("sg:" + r["sign"], "position", f"starts {round(r['a_initial']*100)}% of the words it is in (Linear B {round(r['b_initial']*100)}%), ends {round(r['a_final']*100)}% (Linear B {round(r['b_final']*100)}%)",
          "measured", "measured", finding="signpos", note=f"{r['a_n']} words in Linear A, {r['b_n']} in Linear B")
    # value support (finding signvalues)
    for r in J("value_support")["rows"]:
        s = r["sign"]
        if "sg:" + s not in ents: continue
        lvl = "well supported" if r["combined"] < 0.25 else ("weakly supported" if r["combined"] < 0.6 else "not supported")
        F("sg:" + s, "value_support", lvl, "measured", "measured", finding="signvalues",
          note=f"company rank {r['company_main']} (SigLA {r['company_sigla']}; 0 best, 0.5 chance); start-of-word rank gap {r['initial_rank_gap']}; {r['anchor_words']} words shared with Linear B")
    # consonant predicted from company (finding signvalues)
    kp = J("sign_value_knn")["predictions"]
    for s, r in kp.items():
        if "sg:" + s not in ents: continue
        nb = ", ".join(x[0] for x in r["neighbours"])
        F("sg:" + s, "company_predicts", f"consonant {r['predicted_consonant']}", "measured", "measured", finding="signvalues", note=f"nearest in company: {nb}")
        c = cons(s)
        if c and r["predicted_consonant"] == c:
            F("sg:" + s, "value_check", "its company agrees with the Linear B consonant", "derived", "derived", rule="R12", note=f"predicted {c} from {nb}")
        elif c:
            F("sg:" + s, "value_check", f"its company points to {r['predicted_consonant']}, not {c}", "derived", "derived", rule="R12", note=f"nearest: {nb}; one test, right about one time in four")
    # series cohesion (finding signcompany)
    for r in J("company_matrix")["series_cohesion"]["rows"]:
        sid = "ser:" + r["series"]
        if sid not in ents: continue
        lb = r["linear_b"]
        F(sid, "keeps_company", f"same-series signs rank {r['linear_a']} among each other's nearest (0 best, 0.5 chance)" + (f"; Linear B {lb}" if lb is not None else ""),
          "measured", "measured", finding="signcompany")
    # alternations (finding alternations): p < 0.05
    for r in J("alternations")["Linear A"]["pairs"]:
        if r["p"] >= 0.05: continue
        a, b = r["pair"].split("~")
        F("ser:" + a, "alternates_with", "ser:" + b, "measured", "measured", finding="alternations",
          note=f"{r['observed']} word pairs differ only by these consonants, {r['expected']} expected (p {r['p']}, not corrected)", literal=False)
    # Davis 2026 on Minoan sounds (Appendix A, hyp. 7, 8, 13, 14, 17, 18)
    davis = [("ser:D", "sound", "a dental fricative, θ or ð; Linear B wrote it with d or r", "7"),
             ("ser:Z", "sound", "an affricate tʃ; borrowed into Linear B for ts/dz", "13"),
             ("ser:R", "sound", "both l and r", "14"),
             ("ser:S", "sound", "s or ʃ", "17"),
             ("ser:Q", "sound", "labialised kw (or gw)", "18"),
             ("ser:T", "sound", "t, with aspirated or voiced variants not kept apart", "1–3"),
             ("sg:PU₂", "sound", "with PA₂-type signs: a bilabial fricative ɸ (Davis writes p2)", "8")]
    for s, p, o, h in davis:
        if s in ents:
            F(s, p, o, "literature", "proposed", f"Davis 2026, appendix A, hyp. {h}", refs=["Davis 2026"], works=[D26])
    if "sg:NI" in ents:
        F("sg:NI", "also_used_as", "the logogram for figs, perhaps short for the Minoan word behind Greek nikuleon (a fig)", "literature", "proposed",
          "acrophony", refs=["Neumann 1958", "Salgarella 2025"], works=["W4413366030"])
    F("ser:D", "explains", "the D~R swap measured here fits Davis's θ/ð, written d or r in Linear B", "derived", "derived", rule="R13",
      note="literature (Davis 2026 hyp. 6–7) + measured (finding 'alternations', D~R 14 vs 2.4)")
    return ents, facts
