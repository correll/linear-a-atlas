"""Lore v5 L5-3(a): source-quality class for each local text file, from its first 4,000 characters (journal names,
DOIs, publisher lines, preprint markers). Classes: peer_reviewed, reference (editions and scholarly compilations),
preprint_or_self (Zenodo, SSRN, arXiv, Academia, 'independent researcher', protocols), unknown. Stores file, class,
evidence keyword, year if visible; no text. Writes data/lore_sources.json."""
import os as _os, re, glob, json, collections
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
TXT = _os.path.expanduser("~/mnt/Downloads/linear-a-papers/txt")
PRE = re.compile(r"zenodo|ssrn|arxiv|academia\.edu|researchgate|preprint|independent researcher|pre-?registration|protokoll|self-published|not peer[- ]reviewed|osf\.io|figshare|medium\.com|substack", re.I)
PEER = re.compile(r"Kadmos|Minos\b|Pasiphae|Aegaeum|Studi Micenei|SMEA|Annual of the British School|BSA\b|American Journal of Archaeology|Hesperia|Journal of Archaeological Science|Ariadne|Cretan Studies|Talanta|Journal of Hellenic Studies|Antiquity\b|Oxford Journal of Archaeology|Cambridge University Press|Oxford University Press|Brill|De Gruyter|Peeters|INSTAP|Mediterranean Archaeology and Archaeometry|Bulletin de correspondance hellénique|Revue|Annuario|Creta Antica|Corpus der minoischen|CMS Beiheft|Leiden University|thesis", re.I)
REF = re.compile(r"GORILA|Younger|Linear A texts|Godart|Olivier|Recueil des inscriptions", re.I)
DOI = re.compile(r"\b10\.\d{4,9}/\S+")
out = []
for f in sorted(glob.glob(TXT + "/*.txt")):
    name = _os.path.basename(f); t = open(f, errors="ignore").read(4000)
    m = PRE.search(t); p = PEER.search(t); r = REF.search(name + " " + t[:600]); d = DOI.search(t); y = re.search(r"\b(19[5-9]\d|20[0-2]\d)\b", t)
    if m and not (p and d and "zenodo" not in d.group(0).lower()): cls, ev = "preprint_or_self", m.group(0)
    elif p: cls, ev = "peer_reviewed", p.group(0)
    elif name.startswith("Younger") or (r and not d): cls, ev = "reference", r.group(0) if r else "Younger"
    elif d: cls, ev = "unknown_with_doi", d.group(0)[:40]
    else: cls, ev = "unknown", ""
    out.append(dict(file=name, cls=cls, evidence=ev, year=y.group(1) if y else None))
c = collections.Counter(o["cls"] for o in out)
json.dump(dict(_about=__doc__.strip(), counts=dict(c), files=out), open(ROOT + "/data/lore_sources.json", "w"), indent=1, ensure_ascii=False)
print(dict(c))
