"""Plan P2, first cut of the concept inventory and its prior: what do Bronze Age Aegean accounts talk about, and how
often? Every word of the Linear B hand key (lb_gold.py) is put in a semantic field (standard Mycenaean readings);
the prior is the share of running words per field, (a) in all Knossos + Pylos documents and (b) only in documents of
the kind Linear A has: lists of farm goods and people (carrying a grain, oil, olive, wine, fig, cyperus or person
sign) — land-tenure, chariot and textile series are Linear B specialities and would mislead. Also per field: how many
distinct words carry it (how many Linear A words could share that meaning) and the rank of its commonest word.
Coverage: the share of running words in those documents that the key covers at all. Writes data/concept_prior.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, sys, re
import aegean
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
FIELD = {
 "total, so much": "to-so to-sa to-so-de to-sa-de",
 "owed, not delivered": "o-pe-ro qe-te-o o-u-di-do-si a-ta-ra-si-jo",
 "delivery, payment, allocation": "a-pu-do-si do-so-mo de-do-me-na o-no a-ko-ra o-pa ta-ra-si-ja",
 "land holding": "o-na-to o-na-ta e-to-ni-jo ko-to-na ko-to-na-o ke-ke-me-na ke-ke-me-na-o ki-ti-me-na ka-ma ko-to-no-o-ko te-re-ta ka-ma-e-u o-na pe-mo pe-ma",
 "occupation": "ka-ke-we ka-ke-u po-me po-me-ne ra-pte ra-pte-re su-qo-ta-o e-re-ta ka-na-pe-u a-ze-ti-ri-ja ri-ne-ja-o qo-u-ko-ro me-ri-te-wo a-ke-ro po-ku-ta ku-re-we",
 "official, rank, community": "e-qe-ta ko-re-te po-ro-ko-re-te qa-si-re-u da-mo ke-ro-si-ja qa-si-re-wi-ja mo-ro-qa ke-ki-de wa-na-ka-te-ro",
 "age or status group": "ko-wo ko-wa do-e-ro do-e-ra",
 "deity, cult": "te-o-jo pa-si-te-o-i po-se-da-o-ne po-ti-ni-ja di-we i-je-re-ja i-je-re-u te-o qe-ra-si-ja di-wo te-o-i po-ti-ni-ja-we-jo",
 "commodity, material": "pa-we-a ka-ko ko-ri-ja-do-no e-ra3-wo ri-no e-ri-ka e-re-pa-te tu-na-no po-ni-ki-jo ko-u-ra",
 "equipment, vessel, furniture": "pte-re-wa a-mo-ta ta-ra-nu pa-ka-na o-po-qo to-pe-za i-qi-ja di-pa ko-ru-to a-ni-ja a-ni-ja-pi o-pi-i-ja-pi",
 "quality, size, age (adjective)": "me-zo-e me-zo-a2 me-u-jo-a2 me-u-jo-e ne-wa ne-wo pa-ra-ja pa-ra-jo a-ja-me-na a-ja-me-no me-zo me-wi-jo-e me-wi-jo e-re-pa-te-jo re-u-ko-nu-ka e-re-u-te-ra a-ra-ro-mo-te-me-na te-mi-dwe-ta o-da-twe-ta wi-ri-ni-jo wi-ri-ne-o a-ra-ru-wo-a pa-ko-we po-ni-ki-ja we-ka-ta a-ro2-a a-no-wo-to ku-te-se-jo ke-ra-ja-pi",
 "time": "me-no we-te-i-we-te-i",
 "function word (from, has, and, not ...)": "pa-ro e-ke e-ke-qe o-da-a2 o-pi e-ko-te e-ko-si o-u-qe po-si me-ta-qe e-ne-ka e-ko-to au-de-pi pe-i pe-re wo-ze-qe o-ka",
}
F = {w: f for f, s in FIELD.items() for w in s.split()}
for w, k in GOLD.items():
    if k == "person": F[w] = "personal name"
    elif k == "place": F[w] = "place name or ethnic"
LIKE = re.compile(r"^(GRA|HORD|OLE|OLIV|VIN|NI|CYP|VIR|MUL)\b")
def count(farm_only):
    c = collections.Counter(); types = collections.defaultdict(set); total = 0; wc = collections.Counter()
    for d in aegean.load("damos"):
        if d.id[:2] not in ("KN", "PY"): continue
        if farm_only and not any(t.kind.value == "logogram" and LIKE.match(t.text) for t in d.tokens): continue
        for t in d.tokens:
            if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text):
                total += 1; wc[t.text] += 1
                if t.text in F: c[F[t.text]] += 1; types[F[t.text]].add(t.text)
    rank = {w: i + 1 for i, (w, _) in enumerate(wc.most_common())}; cov = sum(c.values())
    rows = {f: dict(share_of_key_words=round(n / cov, 3), share_of_all_words=round(n / total, 4), running_words=n, distinct_words=len(types[f]),
                    commonest=min(types[f], key=lambda w: rank[w]), commonest_rank=min(rank[w] for w in types[f])) for f, n in c.most_common()}
    return dict(running_words=total, covered_by_key=round(cov / total, 3), fields=rows)
if __name__ == "__main__":
    out = {"all Knossos + Pylos documents": count(False), "documents like Linear A's (farm goods and people)": count(True),
           "unassigned_key_words": sorted(w for w in GOLD if w not in F)}
    for k in list(out)[:2]:
        print(k, out[k]["running_words"], "covered", out[k]["covered_by_key"])
        for f, r in out[k]["fields"].items(): print(f"   {f:40s} {r['share_of_key_words']:.3f}  types {r['distinct_words']:2d}  commonest {r['commonest']} (rank {r['commonest_rank']})")
    print(out["unassigned_key_words"])
    json.dump(out, open(ROOT + "/data/concept_prior.json", "w"), indent=1, ensure_ascii=False)
    # rank-frequency prior: what are the 25 commonest words of the Linear A-like documents, and Linear A's own 25?
    wc = collections.Counter()
    for d in aegean.load("damos"):
        if d.id[:2] in ("KN", "PY") and any(t.kind.value == "logogram" and LIKE.match(t.text) for t in d.tokens):
            for t in d.tokens:
                if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text): wc[t.text] += 1
    top = [(w, n, F.get(w, "not in key")) for w, n in wc.most_common(25)]
    out["commonest 25 words, Linear B farm documents"] = top
    out["their fields"] = dict(collections.Counter(f for _, _, f in top))
    ev = json.load(open(ROOT + "/data/evidence.json"))["ledger"]; wa = collections.Counter()
    for d in aegean.load("lineara"):
        for t in d.tokens:
            if t.kind.value == "word" and "-" in t.text: wa[t.text] += 1
    out["commonest 25 words, Linear A"] = [(w, n, ev.get(w, {}).get("kind"), ev.get(w, {}).get("posterior")) for w, n in wa.most_common(25)]
    print(out["their fields"]); print(out["commonest 25 words, Linear A"])
    json.dump(out, open(ROOT + "/data/concept_prior.json", "w"), indent=1, ensure_ascii=False)
