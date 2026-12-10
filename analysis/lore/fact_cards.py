"""Lore v5 step L5-2 (planned 21:0xZ): fact cards from the local texts. A card = one sentence that names a siglum, a find
verb and an object or place term. Stored: siglum, relation, object/place terms, file (no sentence text). SHOW=n prints n
random sentences for the hand check (to the console only). Writes data/lore_fact_cards.json."""
import os as _os, re, glob, json, random, collections
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
TXT = _os.path.expanduser("~/mnt/Downloads/linear-a-papers/txt")
SIG = re.compile(r"\b(HT|KH|ZA|PH|MA|KN|ARKH|PK|TY|GO|IO|SY|KO|PE|PL|PS|TL|VRY|AP|THE)\s?(W[a-d]|Z[a-g])?\s?(\d{1,4})([ab])?\b")
VERB = re.compile(r"\b(found|discovered|came from|comes? from|unearthed|excavated|lay|lying|stored|recovered|associated with|together with|along with|in the same (?:room|deposit|context))\b", re.I)
OBJ = {"pithos/storage": r"\bpith(?:os|oi)\b|\bstore-?rooms?\b|\bmagazines?\b", "loomweights/textile": r"\bloom-?weights?\b|\bspindle(?:\s?whorls?)?\b",
       "nodules/sealings": r"\bnodul(?:e|es|i)\b|\broundels?\b|\bsealings?\b", "vessels": r"\bvessels?\b|\bjars?\b|\bcups?\b|\bjugs?\b|\bconical cups?\b",
       "metal": r"\bbronze\b|\bingots?\b|\bcopper\b|\bgold\b", "cult": r"\bsanctuar(?:y|ies)\b|\bshrines?\b|\blibation tables?\b|\bcult\b|\bfigurines?\b",
       "tools": r"\btools?\b|\bknives\b|\bknife\b|\bblades?\b|\bobsidian\b", "room/place": r"\b(?:room|corridor|vestibule|magazine|portico|house|villa|palace|area|deposit|archive)\s+[A-Z0-9]+\b",
       "box/chest": r"\b(?:wooden )?(?:box|chest)\b", "burial": r"\btombs?\b|\bburials?\b"}
OR = {k: re.compile(v, re.I) for k, v in OBJ.items()}
cards = []; sents = []
for f in sorted(glob.glob(TXT + "/*.txt")):
    t = re.sub(r"\s+", " ", open(f, errors="ignore").read()); name = _os.path.basename(f)
    for s in re.split(r"(?<=[.;])\s+(?=[A-Z(])", t):
        if len(s) > 600 or not VERB.search(s): continue
        sig = {f"{m.group(1)}{m.group(2) or ''}{m.group(3)}{m.group(4) or ''}" for m in SIG.finditer(s)}
        objs = sorted(k for k, rx in OR.items() if rx.search(s))
        if sig and objs and len(sig) <= 6:
            for g in sorted(sig): cards.append(dict(siglum=g, relation=VERB.search(s).group(0).lower(), objects=objs, file=name))
            sents.append((name, sorted(sig), objs, s))
json.dump(dict(_about=__doc__.strip(), cards=len(cards), sentences=len(sents), sigla=len({c["siglum"] for c in cards}), items=cards),
          open(ROOT + "/data/lore_fact_cards.json", "w"), indent=1, ensure_ascii=False)
print("cards", len(cards), "sentences", len(sents), "sigla", len({c["siglum"] for c in cards}), collections.Counter(o for c in cards for o in c["objects"]).most_common())
n = int(_os.environ.get("SHOW", 0)); rng = random.Random(5)
for name, sig, objs, s in rng.sample(sents, min(n, len(sents))): print("\n--", name[:30], sig, objs, "|", s[:330])
