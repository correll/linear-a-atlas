"""Lore v5 step 1 (owner 16:02 local: 'build the lore idea ... once the entire body, and more importantly, descriptive text
is there'). Index every mention of a Linear A document siglum in the local descriptive texts (~/Downloads/linear-a-papers/txt,
outside the repo) and count context terms (objects, materials, places, activities, commodities) within +/-300 characters.
Stores counts and source file names only, no text. Writes data/lore_mentions.json."""
import os as _os, re, glob, json, collections
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
TXT = _os.path.expanduser("~/mnt/Downloads/linear-a-papers/txt")
SIG = re.compile(r"\b(HT|KH|ZA|PH|MA|KN|ARKH|PK|TY|GO|IO|SY|KO|PE|PL|PS|TL|VRY|AP|MI|SAM|THE|ZAK)\s?(W[a-d]|Z[a-g])?\s?(\d{1,4})([ab])?\b")
TERMS = {
 "storage": r"\bpith(?:os|oi)\b|\bstore-?rooms?\b|\bmagazines?\b|\bstorage\b", "textile": r"\bloom-?weights?\b|\bwool\b|\btextiles?\b|\bcloth\b|\bweaving\b|\bspindle",
 "wine": r"\bwine\b|\bvines?\b|\bgrapes?\b", "oil": r"\boil\b|\bolive oil\b", "olive": r"\bolives?\b", "grain": r"\bgrain\b|\bbarley\b|\bwheat\b|\bemmer\b|\bcereals?\b",
 "figs": r"\bfigs\b|\bfig-tree", "livestock": r"\bsheep\b|\bgoats?\b|\bcattle\b|\boxen\b|\bpigs?\b|\bflocks?\b|\bherds?\b", "aromatic": r"\bsaffron\b|\bcyperus\b|\bspices?\b|\bperfumed?\b|\baromatics?\b|\bcoriander\b",
 "metal": r"\bbronze\b|\bcopper\b|\bingots?\b|\btin\b|\bgold\b|\bsilver\b", "vessel": r"\bvessels?\b|\bjars?\b|\bcups?\b|\bjugs?\b|\bamphorae?\b", "sealing": r"\bnodul(?:e|es|i)\b|\broundels?\b|\bseal(?:s|ing|ings)?\b",
 "cult": r"\bsanctuar(?:y|ies)\b|\bshrines?\b|\bcult\b|\blibation\b|\boffering\b|\bpeak\b", "workshop": r"\bworkshops?\b|\bkiln\b|\bpress(?:es)?\b(?! ?,| of| \d)", "burial": r"\btombs?\b|\bburials?\b",
 "people": r"\bworkers?\b|\bpersonnel\b|\bmen\b|\bwomen\b|\bservants?\b", "trade": r"\btrade\b|\bexchange\b|\bimport(?:ed|s)?\b|\bexport(?:ed|s)?\b"}
TR = {k: re.compile(v, re.I) for k, v in TERMS.items()}
idx = collections.defaultdict(lambda: dict(mentions=0, files=set(), terms=collections.Counter()))
for f in sorted(glob.glob(TXT + "/*.txt")):
    t = open(f, errors="ignore").read(); name = _os.path.basename(f)
    for m in SIG.finditer(t):
        k = f"{m.group(1)}{m.group(2) or ''}{m.group(3)}{m.group(4) or ''}"
        w = t[max(0, m.start() - 300):m.end() + 300]; e = idx[k]; e["mentions"] += 1; e["files"].add(name)
        for term, rx in TR.items():
            if rx.search(w): e["terms"][term] += 1
out = {k: dict(mentions=v["mentions"], files=sorted(v["files"]), terms=dict(v["terms"])) for k, v in idx.items()}
json.dump(dict(_about=__doc__.strip(), files_scanned=len(glob.glob(TXT + "/*.txt")), documents=len(out), index=out), open(ROOT + "/data/lore_mentions.json", "w"), indent=1, ensure_ascii=False)
tot = collections.Counter(); [tot.update(v["terms"]) for v in out.values()]
print(len(out), "documents mentioned;", sum(v["mentions"] for v in out.values()), "mentions;", dict(tot.most_common()))
