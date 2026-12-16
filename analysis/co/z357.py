"""Z357: control for Z356. Is what the 168 documents outside GORILA bring little or much? The same number of documents is drawn at
random from those that GORILA holds, left out together and added back, 30 times. Design, predictions and rule: data/z357_key.json.
  python analysis/co/z357.py <first draw> <last draw>    one chunk, written to data/z357_parts/ (about 35 s a draw)
  python analysis/co/z357.py join                        data/z357_result.json"""
import json, os, sys, glob, random, tempfile, shutil
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [ROOT + "/analysis", ROOT + "/analysis/co"]; PARTS = ROOT + "/data/z357_parts"
J = lambda n: json.load(open(f"{ROOT}/data/{n}.json"))
if __name__ == "__main__":
    if sys.argv[1:] == ["join"]:
        D = [json.load(open(p)) for p in sorted(glob.glob(PARTS + "/*.json"))]; assert [d["draw"] for d in D] == list(range(30)); Z = J("z356_result"); z = Z["bits_after"] - Z["bits_before"]; zn = len(Z["newly_at_80"])
        med = lambda v: sorted(v)[len(v) // 2] if len(v) % 2 else sum(sorted(v)[len(v) // 2 - 1:len(v) // 2 + 1]) / 2; row = lambda k: dict(median=med([d[k] for d in D]), low=min(d[k] for d in D), high=max(d[k] for d in D))
        R = dict(test="Z357", draws=len(D), documents=D[0]["documents"], words=row("words"), three_words_or_more=row("three_words_or_more"), bits=row("bits"), newly_at_80=row("newly_at_80"), newly_by_measured_clue=row("newly_by_measured_clue"), kept_share=row("kept_share"), results_changed=sum(d["results_changed"] for d in D),
                 outside=dict(bits=round(z, 1), newly_at_80=zn, newly_by_measured_clue=1, kept_share=Z["labels_at_80_without"]["still_at_80"] / Z["labels_at_80_without"]["n"]), draws_with_more_bits=sum(d["bits"] > z for d in D), draws_with_more_new=sum(d["newly_at_80"] > zn for d in D))
        R["predictions"] = dict(P1_outside_bring_less=R["draws_with_more_bits"] >= 27, P2_random_sets_bring_more_words_to_80=R["newly_at_80"]["median"] > zn, P3_labels_kept=R["kept_share"]["median"] >= .95)
        json.dump(R, open(ROOT + "/data/z357_result.json", "w"), indent=1); print(json.dumps(R, indent=1))
    else:
        import add_artifact as A
        from corpus_corrections import load_lineara
        out = set(J("z356_documents")["documents"]); W = {d.id: [t.text for t in d.tokens if t.kind.value == "word" and "-" in t.text] for d in load_lineara() if len(d.tokens)}; pool = sorted(i for i in W if i not in out)
        work = tempfile.mkdtemp(prefix="z357_"); A.make_work(work); base = A.replay(work); lb = base["ledger"]; assert lb == J("evidence")["ledger"]; os.makedirs(PARTS, exist_ok=True); fixed = {"anchor", "arithmetic", "logogram", "vessel name"}
        for k in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            ids = sorted(random.Random(f"z357-{k}").sample(pool, len(out))); la = A.replay(work, drop=ids); L = la["ledger"]; at = {w for w, x in L.items() if x["label_p"] >= .8}; new = sorted(w for w, x in lb.items() if x["label_p"] >= .8 and w not in at)
            kept = [w for w in at if w in lb and lb[w]["label"] == L[w]["label"] and lb[w]["label_p"] >= .8]; meas = [w for w in new if not fixed & {r["factor"] for r in base["rows"] if r["word"] == w}]
            r = dict(draw=k, documents=len(ids), words=sum(len(W[i]) for i in ids), three_words_or_more=sum(len(W[i]) >= 3 for i in ids), at_80_without=len(at), kept=len(kept), kept_share=len(kept) / len(at), newly_at_80=len(new), newly_by_measured_clue=len(meas),
                     bits=round(sum(x["bits"] for x in lb.values()) - sum(x["bits"] for x in L.values()), 1), results_changed=sum(base["questions"][q]["result"] != la["questions"][q]["result"] for q in base["questions"]), which_changed=[q for q in base["questions"] if base["questions"][q]["result"] != la["questions"][q]["result"]], ids=ids)
            json.dump(r, open(f"{PARTS}/{k:02d}.json", "w"), indent=1, ensure_ascii=False); print({a: b for a, b in r.items() if a != "ids"}, flush=True)
        shutil.rmtree(work, ignore_errors=True)
