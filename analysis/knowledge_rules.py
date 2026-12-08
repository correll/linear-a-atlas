"""Rules that derive new facts for the knowledge graph (used by knowledge_build.py).

Each rule reads the entity/fact lists built so far and returns derived facts with a rule id and a note
saying exactly what they rest on. Derived facts are leads; the tables give the counts behind each rule.
"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re

ROOT = ROOT + "/data/"

def corpus():
    W = json.load(open(ROOT + "words.json"))
    voc = {}
    for w in W:
        sites = [s.strip() for s, _ in re.findall(r"([^;(]+?) \((\d+)\)", w["sites"])]
        voc[w["word"]] = dict(signs=w["word"].split("-"), n=w["n_docs"], sites=set(sites), groups=w["groups"])
    return voc

def run(E, FACTS, voc):
    out, meta, tables = [], [], {}
    def add(rule, s, p, o, note, score=None, literal=False, refs=(), works=()):
        out.append(dict(rule=rule, s=s, p=p, o=o, note=note, score=score, literal=literal, refs=list(refs), works=list(works)))
    by_s = collections.defaultdict(list)
    for f in FACTS: by_s[f["s"]].append(f)
    def meanings(eid):
        """literature meanings / place names / functions of an entity"""
        res = []
        for f in by_s.get(eid, []):
            if f["layer"] == "literature" and f["p"] in ("means", "function", "names_place") and f["status"] != "contested":
                res.append((f["p"], f["o"].split(":", 1)[1] if not f["literal"] else f["o"], f))
            if f["layer"] == "measured" and f["p"] == "names_place":
                res.append(("names_place", f["o"].split(":", 1)[1], f))
        return res
    SYL = re.compile(r"^[A-Z]{0,2}[AEIOU][₂₃]?$")
    LOGO = {"OLE", "GRA", "TELA", "VINA", "CYPE"}
    voc = {w: v for w, v in voc.items() if all(SYL.match(s) and s not in LOGO for s in v["signs"]) or "*" in w}   # drop words with a logogram inside
    multi = {w: v for w, v in voc.items() if len(v["signs"]) >= 2 and "*" not in w}
    long = {w: v for w, v in multi.items() if len(v["signs"]) >= 3}

    # R1 / R2: affix stripping ------------------------------------------------------------------
    pre = collections.defaultdict(list); suf = collections.defaultdict(list)
    for w, v in long.items():
        s = v["signs"]
        tail, head = "-".join(s[1:]), "-".join(s[:-1])
        if tail in multi: pre[s[0]].append((w, tail))
        if head in multi: suf[s[-1]].append((w, head))
    r_pre = sum(len(x) for x in pre.values()) / len(long)
    r_suf = sum(len(x) for x in suf.values()) / len(long)
    first = collections.Counter(v["signs"][0] for v in long.values())
    last = collections.Counter(v["signs"][-1] for v in long.values())
    tp, ts = [], []
    for P, L in pre.items():
        exp = first[P] * r_pre
        tp.append(dict(affix=P + "-", pairs=len(L), words_starting=first[P], expected=round(exp, 2), ratio=round(len(L) / exp, 2) if exp else None,
                       examples=[f"{b} → {a}" for a, b in L[:6]]))
        for a, b in L:
            add("R1", "w:" + a, "has_prefix", "m:" + P + "-", f"{a} = {P}- + {b} (both attested); {P}- strips to a known word {len(L)} times, {exp:.1f} expected", score=len(L))
            add("R1", "w:" + a, "derived_from", "w:" + b, f"prefix {P}-", score=len(L))
    for S, L in suf.items():
        exp = last[S] * r_suf
        ts.append(dict(affix="-" + S, pairs=len(L), words_ending=last[S], expected=round(exp, 2), ratio=round(len(L) / exp, 2) if exp else None,
                       examples=[f"{b} → {a}" for a, b in L[:6]]))
        for a, b in L:
            add("R2", "w:" + a, "has_suffix", "m:-" + S, f"{a} = {b} + -{S} (both attested); -{S} strips to a known word {len(L)} times, {exp:.1f} expected", score=len(L))
            add("R2", "w:" + a, "derived_from", "w:" + b, f"suffix -{S}", score=len(L))
    tp.sort(key=lambda r: -r["pairs"]); ts.sort(key=lambda r: -r["pairs"])
    tables["prefixes"] = tp; tables["suffixes"] = ts
    meta += [dict(id="R1", title="Strip one sign from the front", text="A word of three or more signs whose last signs form another attested word is taken to carry a prefix. The table compares each prefix with the rate expected from how often words start with that sign."),
             dict(id="R2", title="Strip one sign from the end", text="A word of three or more signs whose first signs form another attested word is taken to carry a suffix, with the same comparison.")]

    # R3: compounds -------------------------------------------------------------------------------
    n3 = 0
    for w, v in voc.items():
        s = v["signs"]
        if len(s) < 4 or "*" in w: continue
        for k in range(2, len(s) - 1):
            a, b = "-".join(s[:k]), "-".join(s[k:])
            if a in multi and b in multi:
                add("R3", "w:" + w, "compound_of", "w:" + a, f"{w} = {a} + {b}, both attested", score=min(voc[a]["n"], voc[b]["n"]))
                add("R3", "w:" + w, "compound_of", "w:" + b, f"{w} = {a} + {b}, both attested", score=min(voc[a]["n"], voc[b]["n"]))
                n3 += 1
    meta.append(dict(id="R3", title="Split into two known words", text="A word of four or more signs that splits into two attested words of two or more signs each."))

    # R4: stem families (same word, different last sign) and initial alternation --------------------
    stems = collections.defaultdict(list); tails = collections.defaultdict(list)
    for w, v in multi.items():
        s = v["signs"]
        if len(s) >= 3: stems["-".join(s[:-1])].append(w)
        if len(s) >= 3: tails["-".join(s[1:])].append(w)
    endpairs = collections.Counter(); inipairs = collections.Counter(); fam = []
    for st, L in stems.items():
        if len(L) < 2: continue
        ends = sorted(voc[w]["signs"][-1] for w in L)
        fam.append(dict(stem=st, words=sorted(L), endings=ends, sites=sorted(set().union(*[voc[w]["sites"] for w in L]))))
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                a, b = sorted([L[i], L[j]])
                e = tuple(sorted([voc[a]["signs"][-1], voc[b]["signs"][-1]]))
                endpairs[e] += 1
                add("R4", "w:" + a, "same_stem_as", "w:" + b, f"stem {st}-, endings -{e[0]} / -{e[1]}", score=len(L))
    for t, L in tails.items():
        if len(L) < 2: continue
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                a, b = sorted([L[i], L[j]])
                e = tuple(sorted([voc[a]["signs"][0], voc[b]["signs"][0]]))
                inipairs[e] += 1
                add("R4", "w:" + a, "same_ending_part_as", "w:" + b, f"…-{t}, first signs {e[0]}- / {e[1]}-", score=len(L))
    fam.sort(key=lambda r: (-len(r["words"]), r["stem"]))
    tables["stem_families"] = fam
    tables["ending_pairs"] = [dict(pair=f"-{a} / -{b}", n=n) for (a, b), n in endpairs.most_common(30)]
    tables["initial_pairs"] = [dict(pair=f"{a}- / {b}-", n=n) for (a, b), n in inipairs.most_common(30)]
    meta.append(dict(id="R4", title="Words that differ in one sign at the edge", text="Words of three or more signs that share all but the last sign (a stem family), or all but the first. The tables count which endings and which first signs swap."))

    # R5: meanings carried through derivation -----------------------------------------------------
    deriv = [(d["s"], d["o"], d["note"], d["rule"]) for d in out if d["p"] == "derived_from"]
    def affix_of(x, y):
        a, b = x.split(":")[1].split("-"), y.split(":")[1].split("-")
        if len(a) == len(b) + 1 and a[1:] == b: return f"prefix {a[0]}-"
        if len(a) == len(b) + 1 and a[:-1] == b: return f"suffix -{a[-1]}"
        aff = [f["o"].split(":")[1] for f in by_s.get(x, []) if f["p"] in ("has_prefix", "has_suffix")]
        return ("prefix " if aff and aff[0].endswith("-") else "suffix ") + aff[0] if aff else ""
    deriv += [(f["s"], f["o"], affix_of(f["s"], f["o"]), "lit") for f in FACTS if f["p"] == "derived_from"]
    done5 = set()
    affix_mean = {}
    for f in FACTS:
        if f["s"].startswith("m:") and f["p"] == "means" and f["layer"] == "literature" and f["status"] != "contested":
            affix_mean.setdefault(f["s"], f["o"])
    for x, y, note, src in deriv:
        aff = re.search(r"(prefix|suffix) (\S+)", note)
        affix = None
        if aff:
            a = aff.group(2); affix = "m:" + a
        for kind, val, f in meanings(y):
            what = {"means": f"'{val}'", "function": f"a {val}", "names_place": f"the place {val}"}[kind]
            gl = affix_mean.get(affix)
            txt = f"{y.split(':')[1]} is {what} ({', '.join(f.get('refs') or ['this project'])}); {x.split(':')[1]} adds {affix.split(':')[1] if affix else 'an affix'}"
            if gl: txt += f", which is read as '{gl}' ({affix.split(':')[1]})"
            key = (x, val)
            if key in done5: continue
            done5.add(key)
            add("R5", x, "related_meaning", (f"{gl} + " if gl else "") + (val if kind != 'function' else val), txt, literal=True,
                refs=f.get("refs", ()), works=f.get("works", ()))
    meta.append(dict(id="R5", title="Carry a meaning through a derivation", text="If a word is built on another word whose meaning, function or place is known, the derived word gets a candidate meaning: the base meaning plus the affix (and the affix's published reading, where there is one)."))

    # R6: variants share function ----------------------------------------------------------------
    for f in FACTS:
        if f["p"] == "variant_of":
            for kind, val, g in meanings(f["o"]):
                add("R6", f["s"], "shares_function_with", f["o"], f"{f['s'][2:]} is a variant of {f['o'][2:]}, which is {val}", refs=g.get("refs", ()), works=g.get("works", ()))
    meta.append(dict(id="R6", title="Variants share their function", text="A spelling variant in the same slot inherits the meaning or function of the main form."))

    # R7: commodity terms ------------------------------------------------------------------------
    role = {f["s"]: f["o"] for f in FACTS if f["p"] == "role"}
    for f in FACTS:
        if f["p"] == "goes_with" and f["s"].startswith("w:") and not f["literal"]:
            r = role.get(f["s"], "")
            c = f["o"][2:]
            if "before a commodity" in r:
                add("R7", f["s"], "term_for", c, f"stands right before commodity signs and is tied to {c} ({f['note']}): a kind of {c} or its recipient", literal=True)
            elif "heading" in r:
                add("R7", f["s"], "heading_for", c, f"heads tablets and is tied to {c} ({f['note']})", literal=True)
            elif "local entry" in r or "entry word" in r:
                add("R7", f["s"], "receives_or_gives", c, f"entry word followed by numbers and tied to {c} ({f['note']})", literal=True)
    meta.append(dict(id="R7", title="Word role plus commodity", text="A word tied to one commodity is read by its role: right before a commodity sign it names a kind of that commodity or its recipient; as a heading it heads lists of that commodity; as an entry word it is a person or place that gives or receives it."))

    # R8: personal names from Linear B ---------------------------------------------------------------
    places = {f["s"] for f in FACTS if f["p"] == "names_place"}
    for f in FACTS:
        if f["p"] in ("same_as_linear_b", "adapted_in_linear_b_as") and f["s"] not in places:
            r = role.get(f["s"], "")
            if "local entry" in r or "entry word" in r or any(g["p"] == "in_linear_b_as" and g["s"] == f["s"] and "name" in g["o"] for g in FACTS):
                add("R8", f["s"], "probably", "personal name", f"the same word is in Linear B ({f['note'][:40]}…) and here it is an entry word followed by numbers; words shared with Knossos Linear B are mostly names (finding 'anchors')", literal=True)
    meta.append(dict(id="R8", title="Shared with Linear B and an entry word", text="A word also written in Linear B that is followed by numbers in Linear A is most likely a personal name, since the words shared with Knossos are mostly names."))

    # R9: local variants: one-sign differences between words of different sites --------------------
    n9 = 0; loc = []
    for d in out:
        if d["rule"] == "R4" and d["p"] == "same_stem_as":
            a, b = d["s"][2:], d["o"][2:]
            sa, sb = voc[a]["sites"], voc[b]["sites"]
            if sa and sb and not (sa & sb) and len(sa) == 1 and len(sb) == 1:
                loc.append(dict(a=a, site_a=next(iter(sa)), b=b, site_b=next(iter(sb))))
                add("R9", d["s"], "local_variant_of", d["o"], f"{a} only at {next(iter(sa))}, {b} only at {next(iter(sb))}; same stem")
    tables["local_variants"] = loc
    meta.append(dict(id="R9", title="Same stem, different sites", text="Stem-family pairs whose two forms are each found at one site only, and at different sites: candidates for local forms of one word."))

    # R10: affix readings applied to new words ------------------------------------------------------
    for d in list(out):
        if d["p"] in ("has_prefix", "has_suffix") and d["o"] in affix_mean:
            add("R10", d["s"], "affix_reading", affix_mean[d["o"]], f"{d['o'][2:]} is read as '{affix_mean[d['o']]}' in the literature", literal=True)
    meta.append(dict(id="R10", title="Apply published affix readings", text="Where a published reading exists for an affix (I- 'to/at', -TE/-TI 'from/of', -JA adjectival), every word found to carry that affix gets the reading as a candidate."))

    # R14: person-like by ending ------------------------------------------------------------------
    listed = {f["s"] for f in FACTS if f["p"] == "listed_with_one_unit"}
    for f in FACTS:
        if f["p"] == "role" and ("local entry" in f["o"] or "entry word" in f["o"]) and f["s"] not in listed:
            last = f["s"][2:].split("-")[-1]
            if last in ("RE", "RU"):
                add("R14", f["s"], "probably", "personal name (by its ending)", f"entry word followed by numbers and ending in -{last}, the ending persons in lists favour (finding 'nameendings')", literal=True)
    meta.append(dict(id="R14", title="Name by ending", text="An entry word followed by numbers that ends in -RE or -RU, the endings that persons in single-unit lists favour, is flagged as a probable personal name."))

    # R15: published multi-sign affixes found in other words ------------------------------------------
    litaff = {x for f in FACTS if f["layer"] == "literature" for x in (f["s"], f["o"]) if isinstance(x, str) and x.startswith("m:") and x.count("-") >= 2}
    allv = corpus()
    for m in sorted(litaff):
        a = m[2:]
        for w, v in allv.items():
            if w == a.strip("-"): continue
            hit = (a.endswith("-") and w.startswith(a) and len(v["signs"]) >= a.count("-") + 1) or \
                  (a.startswith("-") and w.endswith(a) and len(v["signs"]) >= a.count("-") + 1)
            if hit:
                genre = "offering text" if "Religious" in v["groups"] else v["groups"].split(" (")[0]
                add("R15", "w:" + w, "has_prefix" if a.endswith("-") else "has_suffix", m,
                    f"carries the published affix {a} ({genre}); " + ("a candidate verb, as in the libation formula" if "offering" in genre else "outside offering texts, so perhaps a different element"), literal=False)
    meta.append(dict(id="R15", title="Find published multi-sign affixes elsewhere", text="Affixes of two or more signs proposed in print (TA-NA-, -U-TI-NU) are looked for in every word; in offering texts the word becomes a candidate verb, elsewhere the match is flagged as possibly a different element."))

    # R20: what the Linear B series say about shared words -------------------------------------------
    SER = {"A": "personnel lists", "B": "personnel lists", "C": "livestock", "D": "sheep records (shepherds and places)",
           "E": "grain and land records", "Fp": "oil offerings to deities", "Fs": "offerings", "Fr": "perfumed oil", "F": "foodstuffs",
           "G": "spices", "J": "bronze", "K": "vessels", "L": "textiles", "M": "hides and dues", "N": "flax", "O": "wool",
           "R": "weapons", "S": "chariots", "T": "furniture and vessels", "U": "miscellaneous", "V": "lists of persons or things", "W": "labels", "X": "unclassified"}
    def domain(ser):
        for k in (ser[:2], ser[:1]):
            if k in SER: return SER[k]
        return None
    for x in json.load(open(ROOT + "linear_b_parallels.json")):
        if x["kind"] != "same word in Linear B": continue
        sers = re.findall(r"\b(KN|PY|TH|MY|TI|KH)\s+([A-Z][a-z]?)", x["linear_b"])
        doms = collections.Counter(domain(s) for _, s in sers if domain(s))
        if not doms: continue
        top = ", ".join(f"{d} ({n})" for d, n in doms.most_common(3))
        people = sum(n for d, n in doms.items() if d.startswith(("personnel", "sheep", "lists of persons")))
        add("R20", "w:" + x["word"], "linear_b_context", top, "Linear B series of the same word: " + ", ".join(f"{a} {s}" for a, s in sers[:8]), literal=True)
        if people >= max(1, sum(doms.values()) / 2) and ("w:" + x["word"]) not in places:
            add("R20", "w:" + x["word"], "probably", "personal name (Linear B lists it among people)", "most of its Linear B occurrences are in personnel or sheep lists, where names stand", literal=True)
        if any(d.startswith(("oil offerings", "offerings")) for d in doms):
            add("R20", "w:" + x["word"], "may_be", "a deity, sanctuary or offering term (Linear B offering tablets)", "found on Linear B offering tablets (Fp, Fs)", literal=True)
    meta.append(dict(id="R20", title="Read shared words by their Linear B series", text="A Linear A word that Linear B also writes takes a hint from the Linear B tablet series it appears in: personnel and sheep lists suggest a name, offering tablets a deity or sanctuary word."))

    # R11: conflicts between layers ---------------------------------------------------------------
    conf = []
    for s, L in by_s.items():
        litm = [f for f in L if f["layer"] == "literature" and f["p"] in ("means", "function") and f["status"] in ("accepted", "proposed")]
        r = role.get(s)
        if not (litm and r): continue
        lm = " ".join(f["o"] for f in litm).lower()
        transaction = any(k in lm for k in ("total", "deficit", "owed", "balance", "assessment"))
        if transaction and "summary" not in r and "before a commodity" not in r:
            conf.append(dict(word=s[2:], literature="; ".join(f["o"] for f in litm), measured=r))
            add("R11", s, "conflict", f"literature: {litm[0]['o']}; our role: {r}", "the published meaning and the measured role disagree", literal=True)
        if "name" in lm and "formula" in r:
            conf.append(dict(word=s[2:], literature="; ".join(f["o"] for f in litm), measured=r))
    tables["conflicts"] = conf
    meta.append(dict(id="R11", title="Flag disagreements", text="Words whose published meaning (a transaction term) disagrees with the role our counts give them."))
    for m in meta: m["n"] = sum(d["rule"] == m["id"] for d in out)
    return out, meta, tables
