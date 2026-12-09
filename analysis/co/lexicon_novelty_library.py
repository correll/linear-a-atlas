"""Extends co/lexicon_novelty.py from Younger's texts to the whole library of reviewed literature
(linear-a-papers/txt, outside the repo). Preprints are left out (owner's rule, 9 Dec): a file counts as a preprint when
its OpenAlex record (incoming/linear-a-openalex-expanded.json) has type 'preprint' or its host is Zenodo, arXiv, SSRN,
Academia, ResearchGate, OSF, Preprints.org or figshare; files without an OpenAlex id are kept only if they are named
for a known edition or author (Younger, Hallager, Schoep, Davis, GORILA, Salgarella, Thebes edition). For each word with
a kind at 80%+ the script counts library files that mention it and files with a kind cue (as in lexicon_novelty.py)
within 60 characters. Adds a 'library' block per word to data/lexicon_novelty.json and a summary."""
import os, re, json, glob, collections
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
LIB = os.environ.get("LA_LIB") or os.path.join(os.path.dirname(ROOT), "linear-a-papers")
src = open(ROOT + "/analysis/co/lexicon_novelty.py").read(); CUES = None
exec(src[src.index("CUES = {"):src.index("OURS = {")])
OA = {r["id"].split("/")[-1]: r for r in json.load(open(LIB + "/incoming/linear-a-openalex-expanded.json"))}
PRE = re.compile(r"zenodo|arxiv|ssrn|academia|researchgate|osf\.io|preprints|figshare", re.I)
KEEP = re.compile(r"Younger|Hallager|Schoep|Davis|GORILA|Salgarella|Thebes|Kerameja|Kanta|Del_Freo|CH07|CH_appendix|DOI_10", re.I)
files = []
for f in sorted(glob.glob(LIB + "/txt/*.txt")):
    b = os.path.basename(f); m = re.search(r"W\d+", b)
    if m and m.group(0) in OA:
        r = OA[m.group(0)]; host = json.dumps(r.get("primary_location") or {}) + json.dumps(r.get("best_oa_location") or {})
        if r.get("type") == "preprint" or PRE.search(host): continue
    elif not KEEP.search(b): continue
    files.append(f)
T = {f: re.sub(r"\s+", " ", open(f, errors="ignore").read()).replace("₂", "2").replace("₃", "3") for f in files}
R = json.load(open(ROOT + "/data/lexicon_novelty.json")); D = R["words_detail"]; C = collections.Counter()
for w, x in D.items():
    pat = re.compile(r"(?<![A-Za-z0-9*-])" + re.escape(w.replace("₂", "2").replace("₃", "3")) + r"(?![A-Za-z0-9*-])")
    men = 0; cue = collections.Counter(); cue_files = 0
    for f, t in T.items():
        ms = list(pat.finditer(t))
        if not ms: continue
        men += 1; c = collections.Counter(k for m in ms for k, rx in CUES.items() if re.search(rx, t[max(0, m.start() - WIN):m.end() + WIN], re.I))
        if c: cue_files += 1; cue.update(c)
    ours = x["ours"]; ok = cue[ours] > 0 or (ours == "name" and (cue["person"] or cue["place"]))
    st = "kind stated, agrees" if cue and ok else "kind stated, differs" if cue else "mentioned, no kind stated" if men else "not in the library"
    x["library"] = dict(files=men, files_with_kind=cue_files, cues=dict(cue), status=st); C[st] += 1
R["library_summary"] = dict(files_read=len(files), status=dict(C))
json.dump(R, open(ROOT + "/data/lexicon_novelty.json", "w"), indent=1, ensure_ascii=False)
print(len(files), dict(C))
print("differs:", [(w, x["ours"], x["library"]["cues"]) for w, x in D.items() if x["library"]["status"] == "kind stated, differs"][:30])
# Combined verdict: also the published proposals collected in data/proposals_verdicts.json (Younger's online lexicon,
# Valerio, Gordon, Davis, Pope and others; their category = kind).
PV = collections.defaultdict(set)
for r in json.load(open(ROOT + "/data/proposals_verdicts.json"))["rows"]:
    c = r["cat"].split(":")[0]   # proposal categories: person, recipient, place:<coords>, transaction, total, heading, formula, goods:<sign>
    if c == "untestable": continue
    PV[r["word"]].add({"recipient": "person", "transaction": "term", "total": "term", "heading": "term", "formula": "religious", "goods": "other"}.get(c, c))
CC = collections.Counter(); KK = collections.defaultdict(collections.Counter)
for w, x in D.items():
    ours = x["ours"]; pub = set(x.get("published", [])) | PV.get(w, set())
    def agree(k): return k == ours or (ours == "name" and k in ("person", "place"))
    if pub: v = "published kind agrees" if any(agree(k) for k in pub) else "published kind differs"
    elif x["status"] == "published kind agrees" or x["library"]["status"] == "kind stated, agrees": v = "literature states the kind (cue)"
    elif x["status"] == "published kind conflicts" or x["library"]["status"] == "kind stated, differs": v = "literature cue differs"
    else: v = "no published kind found"
    x["combined"] = v; CC[v] += 1; KK[ours][v] += 1
R["combined_summary"] = dict(status=dict(CC), by_kind={k: dict(v) for k, v in KK.items()})
json.dump(R, open(ROOT + "/data/lexicon_novelty.json", "w"), indent=1, ensure_ascii=False)
print("combined", dict(CC)); [print(" ", k, dict(v)) for k, v in KK.items()]
print("no published kind, not name/person:", [(w, x["ours"]) for w, x in D.items() if x["combined"] == "no published kind found" and x["ours"] not in ("name", "person", "other")])
