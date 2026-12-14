"""The artifacts with four or more words of which none is read (label at 80%+): what each one is and what single
piece of evidence would light it. Also a Kober-style look at the six texts of 3+ words without the offering formula
(the only candidates for connected text): shared stems, prefixes, endings, words known from the accounts.
Writes notes/dark-artifacts.md and data/dark_artifacts.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, re, itertools
import aegean
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
if __name__ == "__main__":
    led = J("evidence")["ledger"]; O = {o["id"]: o for o in J("objects")}; A = collections.defaultdict(list)
    for d in aegean.load("lineara"): A[re.sub(r"[a-e]$", "", d.id.split("+")[0])].append(d)
    out = {}; site_anchor = collections.Counter()
    for a, docs in A.items():
        for d in docs:
            for t in d.tokens:
                if t.kind.value == "word" and led.get(t.text, {}).get("label_p", 0) >= .8: site_anchor[d.meta.site] += 1
    for a, docs in A.items():
        T = [t for d in docs for t in d.tokens if t.kind.value != "separator"]; W = [t.text for t in T if t.kind.value == "word" and "-" in t.text]
        if len(W) < 4 or any(led.get(w, {}).get("label_p", 0) >= .8 for w in W): continue
        nums = sum(t.kind.value == "numeral" for t in T); logos = sum(t.kind.value == "logogram" for t in T); dmg = sum(t.kind.value == "unknown" for t in T)
        ent = sum(1 for i, t in enumerate(T[:-1]) if t.kind.value == "word" and T[i + 1].kind.value in ("numeral", "logogram")); prob = [w for w in W if led.get(w, {}).get("label_p", 0) >= .5]
        g = O.get(docs[0].id, {}).get("group", "")
        if g != "Administrative clay": why = "not an account: no quantities to place its words; needs a parallel text or a known name"
        elif nums == 0: why = "an account without preserved numbers: words cannot be told from headings; needs the numbers (damage) or a join"
        elif ent < 5: why = "a short list (under five entries): the entry-slot evidence does not apply; one known name on it would settle its neighbours"
        elif prob: why = f"a long list whose words are only probable names ({len(prob)} at 50–80%): one anchor at {docs[0].meta.site} would settle them"
        else: why = "words stand between quantities without being entries (headings or qualifiers): needs the reading of its goods signs or a parallel"
        out[a] = dict(site=docs[0].meta.site, object=O.get(docs[0].id, {}).get("object"), words=len(W), numbers=nums, goods_signs=logos, damaged_tokens=dmg, entries=ent, probable=len(prob), settled_words_at_site=site_anchor[docs[0].meta.site], lacks=why,
                      text=" ".join(("‹" + t.text + "›") if t.kind.value == "logogram" else t.text for t in T)[:400])
    # six texts without the formula
    P = J("nonadmin_profile"); six = P["summary"]["longest_texts_without_formula"]; adminw = set()
    for d in aegean.load("lineara"):
        if O.get(d.id, {}).get("group") == "Administrative clay": adminw |= {t.text for t in d.tokens if t.kind.value == "word"}
    allw = [w for x in six for w in x["words"]]; kob = []
    for a, b in itertools.combinations(sorted(set(allw)), 2):
        sa, sb = a.split("-"), b.split("-"); k = 0
        while k < min(len(sa), len(sb)) and sa[k] == sb[k]: k += 1
        if k >= 2: kob.append(f"{a} / {b} share the beginning {'-'.join(sa[:k])}")
        k = 0
        while k < min(len(sa), len(sb)) and sa[-1 - k] == sb[-1 - k]: k += 1
        if k >= 2: kob.append(f"{a} / {b} share the ending {'-'.join(sa[len(sa) - k:])}")
    inacc = []
    for w in sorted(set(allw)):   # audit 14 Dec: sorted, the list order followed the hash seed
        s = w.split("-")
        hits = sorted(v for v in adminw if "-" in v and len(v.split("-")) >= 2 and (v == w or (len(s) > len(v.split("-")) and (w.startswith(v + "-") or w.endswith("-" + v)))))
        if hits: inacc.append(f"{w}: contains or equals the account word(s) {', '.join(hits[:4])}")
    pre = collections.Counter(w.split("-")[0] for w in allw); end = collections.Counter(w.split("-")[-1] for w in allw)
    kober = dict(texts=six, shared_stems=kob, account_words_inside=inacc, first_signs=dict(pre.most_common(6)), last_signs=dict(end.most_common(6)))
    json.dump(dict(dark=out, six_texts=kober), open(ROOT + "/data/dark_artifacts.json", "w"), indent=1, ensure_ascii=False)
    c = collections.Counter(x["lacks"].split(":")[0] for x in out.values())
    L = ["# Dark artifacts and the six texts without the formula (9 Dec 2026)", "", f"{len(out)} artifacts with four or more words have no word read. By what they lack:", ""] + [f"- {n} × {k}" for k, n in c.most_common()] + ["", "## Each artifact", ""]
    for a, x in sorted(out.items(), key=lambda x: -x[1]["words"]): L.append(f"- **{a}** ({x['site']}, {x['object']}; {x['words']} words, {x['numbers']} numbers, {x['damaged_tokens']} damaged). Lacks: {x['lacks']}.  \n  `{x['text']}`")
    L += ["", "## The six texts of three or more words without the offering formula", ""] + [f"- **{x['id']}** ({x['site']}, {x['object']}): {' · '.join(x['words'])}" for x in six]
    L += ["", "Shared beginnings or endings of two or more signs: " + ("; ".join(kob) if kob else "none."), "", "Account words inside them: " + ("; ".join(inacc) if inacc else "none."), "", f"Commonest first signs: {dict(pre.most_common(6))}; last signs: {dict(end.most_common(6))}."]
    open(ROOT + "/notes/dark-artifacts.md", "w").write("\n".join(L) + "\n")
    print(len(out), dict(c)); print(kob); print(inacc); print(dict(pre.most_common(6)), dict(end.most_common(6)))
