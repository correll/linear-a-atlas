"""Owner's question (9 Dec, 18:14 local): is the calibrated lexicon of word kinds new? For every word the evidence store
gives a kind at 80%+ (data/evidence.json, label_p), look up what the literature in our library says about that word:
(1) the published-readings layer (data/literature_readings.json: kind given by a named source); (2) Younger's 2024
Linear A texts and commentary (library copy, outside the repo): every sentence that contains the word is scanned for
kind cues within WIN characters of the word (place: toponym, place name, place; person: personal/man's/woman's name, anthroponym, person; term: total,
transaction, balance, owed, term, heading; commodity: commodity, product). Each word is classed as: published kind
agrees, published kind conflicts, mentioned without a kind, or not mentioned at all. Only the categories (no text)
are written to data/lexicon_novelty.json. ("name" is the class person-or-place of the store.) A heuristic triage: conflicts and 'not mentioned' words are the ones to
read by hand before any novelty claim."""
import os, re, json, collections
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
LIB = os.environ.get("LA_LIB") or os.path.join(os.path.dirname(ROOT), "linear-a-papers")
L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]; LR = json.load(open(ROOT + "/data/literature_readings.json"))
Y = " ".join(open(os.path.join(LIB, "txt", f), errors="ignore").read() for f in ("Younger_2024_LA_texts_HT.txt", "Younger_2024_LA_texts_other.txt"))
Y = re.sub(r"\s+", " ", Y); SENT = re.split(r"(?<=[.;!?])\s+", Y)
CUES = {"place": r"toponym|place.?name|\bplace\b|ethnic", "person": r"personal name|man's name|woman's name|anthroponym|\bperson|\bname of a man|\bindividual",
        "term": r"transaction term|\bterm\b|= ?\"?(total|balance|owed|deficit)", "commodity": r"= ?\"?(grain|wine|oil|figs|wool|cloth)|a commodity|kind of (grain|wine|oil)"}
WIN = int(os.environ.get("WIN", 60))
OURS = {"name": "name", "person": "person", "place": "place", "transaction": "term", "religious": "religious", "other": "other"}
def norm(w): return w.replace("₂", "2").replace("₃", "3")
out = {}; C = collections.Counter(); byk = collections.defaultdict(collections.Counter)
for w, e in L.items():
    if e.get("label_p", 0) < .8: continue
    ours = OURS.get(e["label"], e["label"])
    pub = {OURS.get(r.get("kind"), r.get("kind")) for r in LR.get(w, [])} - {None}
    pat = re.compile(r"(?<![A-Z0-9*-])" + re.escape(norm(w)) + r"(?![A-Z0-9*-])")
    sents = [s for s in SENT if pat.search(norm(s))]
    wins = [norm(Y)[max(0, m.start() - WIN):m.end() + WIN] for m in pat.finditer(norm(Y))]   # cue words close to the word only
    cues = collections.Counter(k for x in wins for k, c in CUES.items() if re.search(c, x, re.I))
    if pub: st = "published kind agrees" if ours in pub or (ours == "name" and pub & {"person", "place"}) else "published kind conflicts"; src = "readings layer"
    elif cues:
        top = cues.most_common(1)[0][0]; src = "Younger (cue words near the word)"
        ok = cues[ours] > 0 or (ours == "name" and (cues["person"] or cues["place"]))
        st = "published kind agrees" if ok else "published kind conflicts"
    elif sents: st = "mentioned without a kind"; src = "Younger"
    else: st = "not mentioned"; src = ""
    out[w] = dict(ours=ours, p=e["label_p"], uses=e.get("uses"), status=st, source=src, younger_sentences=len(sents), cues=dict(cues), published=sorted(pub))
    C[st] += 1; byk[ours][st] += 1
res = dict(words=len(out), status=dict(C), by_kind={k: dict(v) for k, v in byk.items()}, words_detail=out)
json.dump(res, open(ROOT + "/data/lexicon_novelty.json", "w"), indent=1, ensure_ascii=False)
print(dict(C)); [print(k, dict(v)) for k, v in byk.items()]
for st in ("published kind conflicts",):
    print(st, [(w, v["ours"], v["cues"] or v["published"]) for w, v in out.items() if v["status"] == st][:40])
print("not mentioned, non-person:", [(w, v["ours"]) for w, v in out.items() if v["status"] == "not mentioned" and v["ours"] != "person"])
