"""Knowledge graph of Linear A grammar and vocabulary -> data/knowledge.json

Three layers of facts, all as subject-predicate-object triples with provenance:
  literature  what published work says (analysis/knowledge_seed.py, paraphrased, with sources)
  measured    what this project's data and findings show (corpus, roles, contexts, parallels, findings)
  derived     new facts produced by explicit rules from the two layers above (analysis/knowledge_rules.py)
Entities: w: words, m: affixes, pl: places, c: commodities, lb: Linear B words, g: grammar topics,
s: sites, f: findings, src: literature.
"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections, sys, hashlib
sys.path.insert(0, ROOT + "/analysis")
import knowledge_seed as SEED
import knowledge_rules as RULES
import knowledge_measure as MEAS
import knowledge_signs as SIGNS
import knowledge_goods as GOODS

ROOT = ROOT + "/data/"
J = lambda n: json.load(open(ROOT + n + ".json"))
words = J("words"); roles = {r["word"]: r for r in J("word_roles2")["roles"]}
lit = {r["id"]: r for r in J("literature")}
findings = J("findings")

E = {}          # id -> entity
FACTS = []
def ent(i, **kw):
    if i not in E:
        typ = {"w": "word", "m": "affix", "pl": "place", "c": "commodity", "lb": "Linear B", "g": "grammar",
               "s": "site", "f": "finding", "src": "source", "grp": "group", "sg": "sign", "ser": "series", "frac": "fraction", "doc": "document"}[i.split(":")[0]]
        E[i] = dict(id=i, type=typ, label=i.split(":", 1)[1])
    E[i].update({k: v for k, v in kw.items() if v is not None})
    return i
def fact(s, p, o, layer, status, refs=(), works=(), finding=None, rule=None, note="", score=None, lit_o=False):
    """o is an entity id unless lit_o (then it is a literal string)"""
    ent(s)
    if not lit_o: ent(o)
    fid = hashlib.md5(f"{s}|{p}|{o}|{layer}|{rule}|{finding}|{','.join(refs)}".encode()).hexdigest()[:10]
    FACTS.append(dict(id=fid, s=s, p=p, o=o, literal=lit_o, layer=layer, status=status, refs=list(refs),
                      works=[w for w in works if w], finding=finding, rule=rule, note=note, score=score))

# ---- words from the corpus -----------------------------------------------------------------------
for w in words:
    sites = re.findall(r"([^;(]+?) \((\d+)\)", w["sites"])
    ent("w:" + w["word"], n_docs=w["n_docs"], n_sites=w["n_sites"], sites=w["sites"], groups=w["groups"],
        docs=w["docs"].split(), signs=w["word"].split("-"))
    if w["n_sites"] == 1 and w["n_docs"] >= 3:
        s = sites[0][0].strip()
        fact("w:" + w["word"], "only_at", "s:" + s, "measured", "measured", note=f"{w['n_docs']} documents, all at {s}")

# ---- literature layer --------------------------------------------------------------------------
for s, p, o, status, refs, works, note in SEED.FACTS:
    is_lit = not re.match(r"^(w|m|pl|c|lb|g|frac|sg|ser|doc):", o)
    fact(s, p, o, "literature", status, refs, works, note=note, lit_o=is_lit)

for s, p, o, fid, rel in SEED.PROJECT:
    st = next((f["status"] for f in findings if f["id"] == fid), "")
    fact(s, p, o, "measured", "measured", finding=fid, note=(rel + "; " if rel else "") + f"finding status: {st}", lit_o=True)

# ---- measured layer ----------------------------------------------------------------------------
ROLE_SHORT = {"local entry word (name, or class of people or goods)": "local entry word (name, or class of people or goods)",
              "before a commodity sign (recipient or kind of goods)": "word before a commodity sign (recipient or kind of goods)",
              "heading / title": "heading", "formula / religious": "religious formula word",
              "summary term (total, balance)": "summary term (total, balance)", "entry word, widespread": "entry word found at several sites"}
for w, r in roles.items():
    if r["role"] in ROLE_SHORT:
        ent("w:" + w, first=r["first"], last=r["last"], then_number=r["then_number"], then_logogram=r["then_logogram"])
        fact("w:" + w, "role", ROLE_SHORT[r["role"]], "measured", "measured", finding="roles2", lit_o=True,
             note=f"{r['docs']} tablets; followed by a number {int(r['then_number']*100)}% of the time; first word {int(r['first']*100)}%")
for c in J("word_context"):
    kind, val = c["context"].split(": ", 1)
    if c["q"] > 0.05: continue
    if kind == "commodity":
        fact("w:" + c["word"], "goes_with", "c:" + val, "measured", "measured", finding="goods",
             note=f"{c['k']} of {c['n']} documents ({c['share_pct']}% vs {c['base_pct']}% base), q {c['q']:.1g}", score=c["q"])
    elif kind in ("object", "site type"):
        fact("w:" + c["word"], "found_on" if kind == "object" else "found_at_kind_of_site", val, "measured", "measured",
             note=f"{c['k']} of {c['n']} documents, q {c['q']:.1g}", lit_o=True, score=c["q"])
    elif kind == "next":
        fact("w:" + c["word"], "followed_by", val, "measured", "measured", note=f"{c['k']} of {c['n']}, q {c['q']:.1g}", lit_o=True, score=c["q"])
for x in J("linear_b_parallels"):
    if x["kind"] == "same word in Linear B":
        fact("w:" + x["word"], "same_as_linear_b", "lb:" + x["word"].lower(), "measured", "measured",
             note=f"{x['n']} Linear B documents: {x['linear_b'][:80]}")
    elif x["kind"] == "same root in Linear B" and x["n"] >= 2:
        fact("w:" + x["word"], "root_in_linear_b", "lb:" + x["word"].lower() + "-…", "measured", "measured",
             note=f"{x['n']} Linear B documents")
for x in J("ab_matches"):     # tested Linear A / Linear B matches of 3+ signs (finding 'knossosnames')
    fact("w:" + x["word"], "in_linear_b_as", x["linear_b_use"], "measured", "measured", finding="knossosnames",
         note=f"{x['linear_b_series']}; {x['linear_b_n']} Linear B and {x['linear_a_n']} Linear A documents", lit_o=True)
for x in J("greek_adaptation_3plus")["KN -o"]["pairs"] + J("greek_adaptation_3plus")["KN -a"]["pairs"]:
    fact("w:" + x[0], "adapted_in_linear_b_as", "lb:" + x[1].lower(), "measured", "measured", finding="greekadaptation",
         note="same stem with the final vowel changed (Greek adaptation of a Minoan word)")
for w, x in J("roles3")["predictions"].items():   # usage-based kind, from a model checked against outside labels
    if x["margin"] >= 0.5:
        fact("w:" + w, "usage_suggests", x["kind"], "derived", "model", finding="roles3", lit_o=True,
             note=f"nearest-centroid on usage; margin {x['margin']}, {x['uses']} uses", score=x["margin"])
_KLAB = {"person": "person (a name or a recipient designation)", "place": "place", "transaction": "transaction term", "religious": "word of the offering formula", "other": "goods or vessel sign, or its name"}
for w, x in J("evidence")["ledger"].items():   # constraint-optimisation evidence store (analysis/co/evidence.py; finding 'meaningsearch', steps 16-26)
    if x.get("label_p", x["posterior"]) >= 0.7:
        fact("w:" + w, "kind_calibrated", _KLAB.get(x.get("label", x["kind"]), x.get("label", x["kind"])) + (" (a group, not one person)" if x.get("entry") == "group" else ""), "derived", "model", finding="meaningsearch", lit_o=True, score=x.get("label_p", x["posterior"]),
             note=f"probability {round(100 * x.get('label_p', x['posterior']))}% from {', '.join(x['factors'])} ({x['bits']} bits over an even prior)" + (f"; other evidence points to {', '.join(x['conflicts'])}" if x["conflicts"] else "")
                  + "; rates measured on Linear B, except anchors and sign classes (set at 90-95%)")
for _r in J("proposals"):   # published proposals collected systematically (owner's to-do A; analysis/proposals.py)
    fact("w:" + _r["word"], "proposed_as", _r["gloss"], "literature", "proposed", refs=[_r["source"]], lit_o=True,
         note=f"prediction tested by the bench: {_r['cat'].split(':')[0]}; basis {_r['basis']}")
_seen = set()
for _v in J("vocab_bench")["vocabularies"].values():   # published meanings checked against where the word stands
    for e in _v["entries"]:
        k = (e["word"], e["gloss"])
        if k in _seen: continue
        _seen.add(k)
        verdict = "fits" if e["fit"] > e["bin_mean"] else "does not fit"
        fact("w:" + e["word"], "meaning_check", f"'{e['gloss'][:60]}' {verdict} its prediction ({e['cat'].split(':')[0]}): {e['fit']:.2f} vs {e['bin_mean']:.2f} for words of similar frequency",
             "measured", "measured", finding="vocabbench", lit_o=True, note=f"basis: {e['basis']}; source: {e['source']}; {e['uses']} uses")
RLAB = {"head": "heads its document", "close": "closes a numbered list", "entry": "is an entry followed by a quantity", "other": "stands inside a line without a quantity"}
for w, x in J("role_cv")["word_roles"].items():   # role stable across documents (cross-validated as a class: finding goodslexicon)
    if x["share"] >= 0.7:
        fact("w:" + w, "usually", RLAB[x["role"]], "measured", "measured", finding="goodslexicon", lit_o=True, note=f"{round(100 * x['share'])}% of {x['uses']} uses on {x['documents']} documents")
for w, x in J("list_calibration")["Linear A words given a kind by their list"]["words"].items():   # kind from list neighbours (meaningsearch, steps 5 and 15)
    hr = x["linear_b_hit_rate"]
    fact("w:" + w, "list_suggests", x["kind"], "derived", "model", finding="meaningsearch", lit_o=True, score=hr,
         note=f"commonest kind of the outside-labelled entries on the same documents ({x['evidence']}); Linear B words with evidence this strong: {round(100 * hr)}% right" if hr is not None else "commonest kind of the outside-labelled entries on the same documents")
for w, site in J("formula_slot2")["slot2"].items():
    fact("w:" + w, "fills", "the formula's variable second slot (place, deity or dedicant) at " + site, "measured", "measured", finding="meaningsearch", lit_o=True, note="the word after A-TA-I-*301-WA-JA or a variant; fixed formula words recur at 3-5 sites. Known: Facchetti 1999, Thomas 2020, Davis 2014/2026")
for x in J("toponym_hits"):
    fact("w:" + x["word"], "names_place", "pl:" + x["linear_b_place"], "measured", "measured", finding="toponyms",
         note=f"found {x['km']} km from the place ({x['doc']})")
for m in J("morph"):
    for ex in m["examples"]:
        a, b = [t.strip() for t in ex.split("/")]
        if m["kind"] == "prefix":
            fact("w:" + b, "has_prefix", "m:" + m["sign"] + "-", "measured", "measured", finding="morph", note=f"beside {a}")
            fact("w:" + b, "derived_from", "w:" + a, "measured", "measured", finding="morph", note=f"prefix {m['sign']}-")
        else:
            fact("w:" + b, "has_suffix", "m:-" + m["sign"], "measured", "measured", finding="morph", note=f"beside {a}")
            fact("w:" + b, "derived_from", "w:" + a, "measured", "measured", finding="morph", note=f"suffix -{m['sign']}")
canon = collections.defaultdict(collections.Counter)
for r in J("formula"):
    if r["form"] != r["canon"]: canon[r["canon"]][r["form"]] += 1
for cw, forms in canon.items():
    for fw, n in forms.items():
        if fw and "[" not in fw:
            fact("w:" + fw, "variant_of", "w:" + cw, "measured", "measured", finding="formula", note=f"same slot of the libation formula ({n}×)")

# affix inventory (finding 'affixinventory'): signs that stand out as prefixes or suffixes
AI = {r["corpus"]: r for r in J("affix_inventory")}; AS = J("affix_inventory_sigla")
for kind in ("prefix", "suffix"):
    sig = {r["sign"]: r for r in AS[kind]}
    for r in AI["Linear A"][kind]:
        if r["p"] > 0.05: continue
        m = "m:" + (r["sign"] + "-" if kind == "prefix" else "-" + r["sign"])
        s2 = sig.get(r["sign"])
        rep = f"; SigLA {s2['pairs']} vs {s2['expected']} (p {s2['p']})" if s2 else "; fewer than 2 pairs on SigLA"
        fact(m, "productive_" + kind, f"{r['pairs']} pairs vs {r['expected']} expected (p {r['p']}, q {r['q']})" + rep, "measured", "measured",
             finding="affixinventory", lit_o=True, score=r["p"])
    for r in AS[kind]:
        if r["q"] < 0.05 and not any(x["sign"] == r["sign"] and x["p"] <= 0.05 for x in AI["Linear A"][kind]):
            m = "m:" + (r["sign"] + "-" if kind == "prefix" else "-" + r["sign"])
            fact(m, "productive_" + kind, f"on SigLA only: {r['pairs']} pairs vs {r['expected']} expected (q {r['q']})", "measured", "measured",
                 finding="affixinventory", lit_o=True, score=r["p"])

# vowel sequences inside words (exploratory, analysis/vowel_sequences.py)
VS = J("vowel_sequences")["tests_vs_knossos"]
fact("g:Minoan", "diphthong_ai", f"a vowel sign I after an A-syllable (a-i) in {VS['A-I']['linear_a_words']} of 782 words, more than Knossos Linear B ({VS['A-I']['knossos_words']} of 1,382)",
     "measured", "measured", lit_o=True, note=f"exploratory, p {VS['A-I']['p_two_sided']}; fits Davis 2026 hyp. 19 (ai, au in Minoan; e and o from them)")
fact("g:Minoan", "no_eu", f"e-u inside words in {VS['E-U']['linear_a_words']} Linear A word against {VS['E-U']['knossos_words']} at Knossos, where it spells Greek -eus",
     "measured", "measured", lit_o=True, note=f"exploratory, p {VS['E-U']['p_two_sided'] or '< 0.0001'}; one more Greek trait Linear A lacks")

CP = {r["corpus"]: r for r in J("coronal_position")}
a, k = CP["Linear A"], CP["Linear B Knossos"]
fact("g:Minoan", "coronals_at_end", f"n, r, s, t syllables: {round(a['coronal']['initial']*100)}% of first, {round(a['coronal']['final']*100)}% of last syllables (Knossos {round(k['coronal']['initial']*100)}% and {round(k['coronal']['final']*100)}%)",
     "measured", "measured", lit_o=True, note="exploratory (analysis/coronal_position.py); final-heavy as in Greek, so not by itself a mark of Minoan suffixes; bears on Davis 2026 hyp. 22")
fact("g:Minoan", "added_signs", f"signs added to a whole word are n/r/s/t or e/o {round(a['added_signs']['coronal_or_eo']*100)}% of the time, as often as final signs in general ({round(a['added_signs']['all_final']*100)}%, p {a['added_signs']['p']})",
     "measured", "measured", lit_o=True, note="exploratory; tension: Davis 2026 hyp. 22 expects suffixes to favour these sounds")

# findings that discuss a word
wordset = {w["word"] for w in words}
tok = re.compile(r"\b[A-Z*0-9₂₃]+(?:-[A-Z*0-9₂₃]+)+\b")
for f in findings:
    ent("f:" + f["id"], title=f["title"], status=f["status"])
    text = " ".join(str(f.get(k, "")) for k in ("claim", "detail")) + " " + " ".join(str(n.get("label", "")) for n in f.get("numbers", []))
    for w in sorted(set(tok.findall(text)) & wordset):
        fact("w:" + w, "discussed_in", "f:" + f["id"], "measured", "measured", finding=f["id"])

# robustness of each finding (data/robustness.json)
ROBF = J("robustness")
for fid, L in ROBF.items():
    c = collections.Counter(x["verdict"] for x in L)
    weak = [x["check"] for x in L if x["verdict"] in ("weakens", "fails")]
    ent("f:" + fid, title=next((f["title"] for f in findings if f["id"] == fid), fid))
    fact("f:" + fid, "robustness", f"{c['holds']} of {len(L)} checks hold" + (f"; weakens under: {', '.join(weak)}" if weak else ""), "measured", "measured",
         finding=fid, lit_o=True)

# literature that discusses a word (top works by mentions)
for w, L in J("lit_words").items():
    for wid, n in L[:3]:
        if wid in lit and n >= 2:
            r = lit[wid]
            ent("src:" + wid, label=f"{(r.get('authors') or ['?'])[0].split()[-1]} {r.get('year')}", title=r.get("title"))
            fact("w:" + w, "discussed_in", "src:" + wid, "literature", "mention", works=[wid], note=f"{n} mentions")

mfacts, mtables = MEAS.run()
for d in mfacts:
    if not d["literal"] and d["o"].startswith("c:"): ent(d["o"])
    fact(d["s"], d["p"], d["o"], "measured", "measured", note=d["note"], score=d["score"], lit_o=d["literal"])

# word groups: communities in the graph of words that share tablets more than chance
import networkx as nx, math
G = nx.Graph()
for r in mtables["cooccurrence"]: G.add_edge(r["a"], r["b"], weight=-math.log10(max(r["p"], 1e-30)))
OBJ = {o["id"]: o for o in J("objects")}
basek = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
groups = []
for gi, c in enumerate(sorted(nx.community.louvain_communities(G, weight="weight", seed=1), key=lambda c: (-len(c), sorted(c)))):
    if len(c) < 3: continue
    docs = sorted({d for w in c for d in E.get("w:" + w, {}).get("docs", [])})
    tabs = collections.Counter(basek(d) for w in c for d in E.get("w:" + w, {}).get("docs", []))
    goods = collections.Counter(g for d in docs for g in (OBJ.get(d, {}).get("commodities") or []))
    sites = collections.Counter(OBJ.get(d, {}).get("site", "?") for d in docs)
    gid = f"grp:{gi+1}"
    top = [t for t, n in tabs.most_common(4)]
    ent(gid, label=f"Group {gi+1}: " + ", ".join(sorted(c)[:3]) + ("…" if len(c) > 3 else ""), words=sorted(c), tablets=top,
        goods=[g for g, n in goods.most_common(4)], sites=[s for s, n in sites.most_common(3)])
    groups.append(dict(id=gid, words=sorted(c), tablets=top, goods=[g for g, n in goods.most_common(4)], sites=[s for s, n in sites.most_common(3)]))
    for w in c:
        fact("w:" + w, "in_group", gid, "measured", "measured", note=f"shares tablets with others in the group (most often {', '.join(top[:3])})")
mtables["groups"] = groups

# sign layer
sents, sfacts = SIGNS.run()
for k, v in sents.items(): E[k] = v
for d in sfacts:
    fact(d["s"], d["p"], d["o"], d["layer"], d["status"], refs=d["refs"], works=d["works"], finding=d["finding"], rule=d["rule"], note=d["note"], lit_o=d["literal"])

# goods layer
gents, gfacts = GOODS.run()
for k, v in gents.items(): E.setdefault(k, v)
for d in gfacts:
    fact(d["s"], d["p"], d["o"], d["layer"], d["status"], refs=d["refs"], works=d["works"], finding=d["finding"], rule=d["rule"], note=d["note"], lit_o=d["literal"])
# R16: a ligature built on a known commodity sign is a kind of that commodity
for k in list(E):
    if k.startswith("c:") and "+" in k:
        base = k[2:].split("+")[0]
        added = k[2:].split("+")[1:]
        if base in GOODS.LOGO and not all(len(a) == 1 for a in added):
            fact(k, "kind_of", "c:" + GOODS.LOGO[base], "derived", "derived", rule="R16",
                 note=f"{base} with {k[2:].split('+', 1)[1]} added; the added sign may name the kind or its use")

# ---- derived layer ----------------------------------------------------------------------------
corpus = RULES.corpus()
derived, rules_meta, tables = RULES.run(E, FACTS, corpus)
tables.update(mtables)
rules_meta += [dict(id="R12", title="Check a sign's value against its company", text="Where the consonant predicted from a sign's company (its neighbours in words) matches the Linear B value, the value gains support; where it differs, the value is flagged. The prediction is right about one time in four, so a flag is a prompt, not a verdict."),
               dict(id="R16", title="Ligatures name kinds of goods", text="A commodity sign with another sign joined to it (OLE+KI, GRA+PA) is taken as a kind of the base commodity."),
               dict(id="R13", title="Join a sound hypothesis to a measured alternation", text="Where a published sound value explains a measured spelling alternation, the two are linked.")]
for d in derived:
    fact(d["s"], d["p"], d["o"], "derived", "derived", rule=d["rule"], note=d.get("note", ""), score=d.get("score"),
         lit_o=d.get("literal", False), refs=d.get("refs", ()), works=d.get("works", ()))

# R19: published affixes against the affix test --------------------------------------------------
AIn = {("m:" + (r["sign"] + "-" if k == "prefix" else "-" + r["sign"])): r for k in ("prefix", "suffix") for r in J("affix_inventory")[0][k]}
ASg = {("m:" + (r["sign"] + "-" if k == "prefix" else "-" + r["sign"])): r for k in ("prefix", "suffix") for r in J("affix_inventory_sigla")[k]}
pub = sorted({f["s"] for f in FACTS if f["layer"] == "literature" and f["s"].startswith("m:") and f["s"].count("-") == 1})
r19 = []
for m in pub:
    a, s = AIn.get(m), ASg.get(m)
    def d(r): return f"{r['pairs']} vs {r['expected']} (p {r['p']})" if r else "under 2 pairs"
    ok_a, ok_s = bool(a and a["p"] < 0.05), bool(s and s["p"] < 0.05)
    verdict = "enriched on both transcriptions" if ok_a and ok_s else "enriched on one transcription" if ok_a or ok_s else "not enriched in either transcription"
    fact(m, "affix_test", verdict, "derived", "derived", rule="R19", lit_o=True, note=f"lineara.xyz {d(a)}; SigLA {d(s)}")
    r19.append(dict(affix=m[2:], verdict=verdict, main=d(a), sigla=d(s)))
tables["published_affixes"] = r19
rules_meta.append(dict(id="R19", title="Check published affixes against the affix test", text="Every single-sign affix proposed in print is looked up in the affix test (finding 'affixinventory') on both transcriptions."))

# R18: competing published readings of the same thing -----------------------------------------------
comp = collections.defaultdict(list)
for f in FACTS:
    if f["layer"] == "literature" and f["p"] in ("means", "value") and f["literal"]:
        comp[(f["s"], f["p"])].append(f)
comptab = []
for (s, p), L in comp.items():
    vals = {}
    for f in L: vals.setdefault(f["o"], []).extend(f["refs"])
    if len(vals) > 1:
        txt = " | ".join(f"{o} ({', '.join(dict.fromkeys(r))})" for o, r in vals.items())
        fact(s, "competing_readings", txt, "derived", "derived", rule="R18", lit_o=True, note=f"{len(vals)} different published readings")
        comptab.append(dict(about=s, label=E.get(s, {}).get("label", s), readings=[dict(reading=o, refs=list(dict.fromkeys(r))) for o, r in vals.items()]))
tables["competing"] = comptab
rules_meta.append(dict(id="R18", title="Competing readings", text="Where published works give different meanings or values for the same word or sign, the alternatives are listed side by side."))

# R17: lines of evidence that converge on one kind of word --------------------------------------
def kinds(f):
    p, o = f["p"], str(f["o"]).lower()
    out = []
    if p in ("listed_with_one_unit",) or (p == "quantities" and "ones" in o) or (p == "probably" and "personal name" in o) \
       or (p == "in_linear_b_as" and any(k in o for k in ("name", "man", "woman"))) or (p == "function" and "personal name" in o):
        out.append("person")
    if p == "names_place" or (p == "in_linear_b_as" and "place" in o):
        out.append("place")
    if (p == "means" and any(k in o for k in ("total", "deficit", "owed", "balance", "assessment"))) or (p == "role" and "summary" in o):
        out.append("transaction term")
    if p in ("term_for", "heading_for") or (p == "role" and "before a commodity" in o) or p == "stands_before_sign" or (p == "means" and any(k in o for k in ("wheat", "fig", "sesame"))):
        out.append("goods term")
    if (p == "role" and "formula" in o) or (p == "found_on" and "religious" in o) or (p == "function" and "libation" in o) or (p == "in_group" and f["o"] == "grp:5"):
        out.append("religious")
    if p == "adapted_in_linear_b_as": out.append("person")
    if p == "usage_suggests": out.append({"transaction": "transaction term"}.get(f["o"], f["o"]))
    return out
conv = collections.defaultdict(lambda: collections.defaultdict(list))
for f in FACTS:
    if f["s"].startswith("w:"):
        for k in kinds(f):
            conv[f["s"]][k].append(f"{f['layer']}: {f['p'].replace('_', ' ')}" + (f" ({', '.join(f['refs'])})" if f.get("refs") else ""))
convtab = []
for w, K in conv.items():
    for k, L in K.items():
        lines = sorted(set(L)); layers = {x.split(":")[0] for x in lines}
        if len(lines) >= 2:
            others = [o for o in K if o != k and len(set(K[o])) >= 2]
            fact(w, "converges_on", k, "derived", "derived", rule="R17", lit_o=True, score=len(lines),
                 note=f"{len(lines)} lines of evidence from {len(layers)} layer(s): " + "; ".join(lines) + (f". Also points to: {', '.join(others)}" if others else ""))
            convtab.append(dict(word=w[2:], kind=k, lines=len(lines), layers=sorted(layers), evidence=lines, also=others))
convtab.sort(key=lambda r: (-r["lines"], r["word"]))
tables["convergence"] = convtab
rules_meta.append(dict(id="R17", title="Converging lines of evidence", text="Counts the separate statements that point to the same kind of word (person, place, transaction term, goods term, religious word). Two or more lines make a convergence; a word with convergences on two kinds is ambiguous and worth a closer look."))

# lexicon: one line per word, distilled from all layers ---------------------------------------------
lex = []
byw = collections.defaultdict(list)
for f in FACTS:
    if f["s"].startswith("w:"): byw[f["s"]].append(f)
SKIP = {"discussed_in", "only_at", "same_stem_as", "same_ending_part_as", "shares_tablets_with"}
for w, L in byw.items():
    L2 = [f for f in L if f["p"] not in SKIP]
    if not L2: continue
    K = conv.get(w, {})
    kind_scores = sorted(((len(set(v)), k) for k, v in K.items()), reverse=True)
    kind = kind_scores[0][1] if kind_scores else ""
    if len(kind_scores) > 1 and kind_scores[1][0] == kind_scores[0][0]: kind = kind + " / " + kind_scores[1][1]
    gl = [f"{f['o']} ({', '.join(f['refs'][:2])}{', contested' if f['status'] == 'contested' else ''})" for f in L2 if f["layer"] == "literature" and f["p"] in ("means", "names_place", "function")]
    gl = [g.replace("pl:", "place: ") for g in gl]
    cand = sorted({f["o"] for f in L2 if f["p"] in ("related_meaning", "term_for", "heading_for", "receives_or_gives", "probably")})
    aff = sorted({f["o"][2:] for f in L2 if f["p"] in ("has_prefix", "has_suffix")})
    role = next((f["o"] for f in L2 if f["p"] == "role"), "")
    grp = next((f["o"] for f in L2 if f["p"] == "in_group"), "")
    e = E.get(w, {})
    usually = next((f["o"] + f" ({f['note'].split(' of ')[0]})" for f in L if f["p"] == "usually"), "")
    checks = sorted({f["o"].split(" its prediction")[0] for f in L if f["p"] == "meaning_check"})
    lex.append(dict(word=w[2:], docs=e.get("n_docs", 0), kind=kind, evidence=kind_scores[0][0] if kind_scores else 0,
                    glosses=gl, candidates=cand, affixes=aff, role=role, usually=usually, checks=checks, group=grp, statements=len(L)))
lex.sort(key=lambda r: (-(len(r["glosses"]) > 0), -r["evidence"], -r["docs"], r["word"]))
tables["lexicon"] = lex

# label sources for works cited by facts
for f in FACTS:
    for wid in f["works"]:
        if wid in lit and "src:" + wid not in E:
            r = lit[wid]; ent("src:" + wid, label=f"{(r.get('authors') or ['?'])[0].split()[-1]} {r.get('year')}", title=r.get("title"))

# keep only entities that take part in a fact, plus words with 2+ documents
used = {f["s"] for f in FACTS} | {f["o"] for f in FACTS if not f["literal"]}
ents = {k: v for k, v in E.items() if k in used or (v["type"] == "word" and v.get("n_docs", 0) >= 2)}
# de-duplicate facts by id
seen = set(); FF = []
for f in FACTS:
    if f["id"] in seen: continue
    seen.add(f["id"]); FF.append({k: v for k, v in f.items() if v not in (None, "", [], False) or k in ("s", "p", "o")})
deg = collections.Counter()
for f in FF:
    deg[f["s"]] += 1
    if not f.get("literal"): deg[f["o"]] += 1
for k in ents: ents[k]["degree"] = deg[k]
for m in rules_meta: m["n"] = sum(f.get("rule") == m["id"] for f in FF)
out = dict(note="Knowledge graph of Linear A grammar and vocabulary. layer: literature (published claims, paraphrased), "
                "measured (this project's data and findings), derived (made by the rules listed). status: accepted / proposed / "
                "contested for literature; measured; derived. Derived facts are leads for testing, not results.",
           counts=dict(entities=len(ents), facts=len(FF), by_layer=collections.Counter(f["layer"] for f in FF),
                       by_type=collections.Counter(v["type"] for v in ents.values())),
           rules=rules_meta, tables=tables, entities=ents, facts=FF)
json.dump(out, open(ROOT + "knowledge.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(json.dumps(out["counts"], ensure_ascii=False))
for r in rules_meta: print(r["id"], r["n"], r["title"])
