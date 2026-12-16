"""Z356: what the finds outside GORILA changed. GORILA (1976-1985) is the corpus of reference; the documents it does not hold (later
finds, and a few old ones first read later) are left out of the corpus together, the ledger is replayed without them, and the result is
compared with the ledger now. Design, predictions and rule: data/z356_key.json.
  python analysis/co/z356.py list     writes the document list (no ledger is computed)
  python analysis/co/z356.py run      leaves them out, replays, writes data/z356_result.json
A document counts as outside GORILA if it has no GORILA page in data/objects.json, and its number lies above the last number of its
series that has one (or the series has none). The list is compared with the GORILA pages that Younger's edition gives (local text)."""
import json, os, re, sys, collections, tempfile
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [ROOT + "/analysis", ROOT + "/analysis/co"]
KEY = ROOT + "/data/z356_documents.json"

def series(i):
    m = re.match(r"^([A-Z]+?)(W[a-z]|Z[a-z]|tab\.)?[<(?]*\)?(\d+)", i)
    return (m.group(1), m.group(2) or "", int(m.group(3))) if m else (i, "", None)

def build():
    from corpus_corrections import load_lineara
    O = json.load(open(ROOT + "/data/objects.json")); text = {d.id: d for d in load_lineara() if len(d.tokens)}
    inG = lambda o: bool(o.get("gorila")) or "GORILA" in (o.get("edition_link") or ""); last = collections.defaultdict(int)
    for o in O:
        a, b, n = series(o["id"])
        if inG(o) and n: last[a, b] = max(last[a, b], n)
    cand = [o["id"] for o in O if not inG(o) and o["id"] in text and not (series(o["id"])[2] is not None and series(o["id"])[2] <= last[series(o["id"])[:2]])]
    lib = os.path.expanduser("~/Downloads/linear-a-papers/txt/Younger_2024_LA_texts_"); Y = " ".join(open(lib + f + ".txt").read() for f in ("HT", "other")); Y = re.sub(r"\s+", " ", Y)
    held = {}
    for i in cand:
        a, b, n = series(i)
        if n is None: continue
        for m in re.finditer(rf"(?<![A-Za-z]){a}(?:\(\?\))? {b + ' ' if b else ''}{n},? [^()\]]{{0,60}}\([^()]{{0,60}}\) \(?GORILA [IV]+: ?[\d–-]+", Y): held[i] = m.group(0)[-60:]
    docs = [i for i in cand if i not in held]
    w = lambda i: [t.text for t in text[i].tokens if t.kind.value == "word" and "-" in t.text]
    return dict(documents=docs, candidates=len(cand), taken_out_because_younger_gives_a_gorila_page=held, with_words=sum(1 for i in docs if w(i)), word_tokens=sum(len(w(i)) for i in docs), word_types=len({x for i in docs for x in w(i)}),
                by_site=dict(collections.Counter(next(o["site"] for o in O if o["id"] == i) for i in docs).most_common()), corpus_documents_with_text=len(text))

if __name__ == "__main__":
    if sys.argv[1:] == ["list"]:
        R = build(); json.dump(R, open(KEY, "w"), indent=1, ensure_ascii=False); print({k: v for k, v in R.items() if k != "documents"}); print(" ".join(R["documents"]))
    elif sys.argv[1:] == ["run"]:
        import add_artifact as A
        ids = json.load(open(KEY))["documents"]; work = tempfile.mkdtemp(prefix="z356_"); A.make_work(work)
        base = A.replay(work); docs = [A.normalise(A.export(i)) for i in ids]; without = A.replay(work, drop=ids); rep = A.compare(without, base, docs)
        E = json.load(open(ROOT + "/data/evidence.json")); same = base["ledger"] == E["ledger"]; la, lb = without["ledger"], base["ledger"]
        fixed = {"anchor", "arithmetic", "logogram", "vessel name"}; on = {x["word"] for d in rep["documents"] for x in d["words"]}
        at = {w: x for w, x in la.items() if x["label_p"] >= .8}; meas = {w for w in at if any(r["word"] == w and r["factor"] not in fixed and r["hit_rate"] for r in without["rows"])}
        keep = lambda S: dict(n=len(S), same_label=sum(1 for w in S if w in lb and lb[w]["label"] == at[w]["label"]), still_at_80=sum(1 for w in S if w in lb and lb[w]["label_p"] >= .8 and lb[w]["label"] == at[w]["label"]), changed=sorted(w for w in S if w not in lb or lb[w]["label"] != at[w]["label"] or lb[w]["label_p"] < .8))
        new = [w for w in rep["newly_at_80"]]; why = {m["word"]: m["why"] for m in rep["moved"]}
        R = dict(test="Z356", documents=len(ids), base_equals_stored_ledger=same, summary_before=rep["summary_before"], summary_after=rep["summary_after"], bits_before=rep["bits_before"], bits_after=rep["bits_after"], words_moved=rep["words_moved"], why=rep["why"],
                 newly_at_80={w: dict(label=lb[w]["label"], p=lb[w]["label_p"], on_a_dropped_document=w in on, clues=sorted({r["factor"] for r in base["rows"] if r["word"] == w and r["hit_rate"]}), why=why.get(w)) for w in new}, no_longer_at_80=rep["no_longer_at_80"], relabelled={w: dict(before=[la[w]["label"], la[w]["label_p"]], after=[lb[w]["label"], lb[w]["label_p"]], why=why.get(w)) for w in rep["relabelled"]}, new_word_types=len(set(lb) - set(la)), largest_move_elsewhere=max(abs(lb[w]["label_p"] - la[w]["label_p"]) for w in set(la) & set(lb) if w not in on and la[w]["label"] == lb[w]["label"]),
                 labels_at_80_without=keep(set(at)), of_these_with_a_measured_clue=keep(meas), of_these_on_a_dropped_document=keep({w for w in at if w in on}),
                 clue_rows_gained=rep["clue_rows_gained"], clue_rows_lost=rep["clue_rows_lost"], questions=rep["questions"], totals_changed=rep["totals_changed"])
        from corpus_corrections import load_lineara   # what kind of documents they are (counted after the run; enters no prediction)
        W = {d.id: [t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text] for d in load_lineara() if len(d.tokens)}; old = {x for i, v in W.items() if i not in set(ids) for x in v}
        R["length"] = dict(three_words_or_more=sum(1 for i in ids if len(W[i]) >= 3), three_words_or_more_in_gorila=sum(1 for i, v in W.items() if i not in set(ids) and len(v) >= 3), words=sum(len(W[i]) for i in ids), words_also_in_gorila=sum(1 for i in ids for x in W[i] if x in old))
        R["predictions"] = dict(P1_labels_kept=R["labels_at_80_without"]["still_at_80"] >= .95 * R["labels_at_80_without"]["n"], P2_results_stand=not any(q["result_changes"] for q in R["questions"].values()), P3_few_new_labels=len(new) < 13)
        json.dump(R, open(ROOT + "/data/z356_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(R, ensure_ascii=False, indent=1)[:6000])
    else: print(__doc__)
