"""Build data/clues.json for the website from the frozen clue catalogues (data/lore/clues/frozen*/). Statements and notes are
the compilers' own words; sources are citations with links. Nothing from the researchers' scratch files is published."""
import os, json, glob
ROOT = os.environ.get("ATLAS_ROOT", os.getcwd())
CAT = {"pylos": ("Mycenaean", "finds", "Pylos, room by room"), "mycenaean_sites": ("Mycenaean", "finds", "Other Linear B sites"),
       "mesara": ("Minoan", "finds", "Mesara: Haghia Triada, Phaistos, Kommos"), "east": ("Minoan", "finds", "East Crete"),
       "north": ("Minoan", "finds", "North-central Crete"), "west_crafts": ("Minoan", "finds", "West Crete and crafts"),
       "words_minoan_frescoes": ("Minoan", "concepts", "Minoan wall paintings"), "words_minoan_seals_objects": ("Minoan", "concepts", "Minoan seals, relief vessels, figurines"),
       "words_minoan_practices": ("Minoan", "concepts", "Minoan practices shown by finds"), "words_mycenaean_images": ("Mycenaean", "concepts", "Mycenaean images"),
       "words_mycenaean_practices": ("Mycenaean", "concepts", "Mycenaean practices shown by finds")}
ALIAS = {"hagia triada": "Haghia Triada", "ayia triada": "Haghia Triada", "agia triada": "Haghia Triada", "chania": "Khania", "kato zakros": "Zakros",
         "zakro": "Zakros", "mallia": "Malia", "arkhanes": "Archanes", "phaestos": "Phaistos", "palace of nestor": "Pylos", "juktas": "Iouktas"}
import re
def site_name(x):
    """'Pylos (Ano Englianos), Palace of Nestor' -> 'Pylos'; 'Agia Triada (Crete)' -> 'Haghia Triada'; 'Akrotiri, Thera' -> 'Akrotiri (Thera)'."""
    b = re.split(r"[,(]", x)[0].strip(); low = b.lower()
    if low == "akrotiri": return "Akrotiri (Thera)"
    return ALIAS.get(low, b) if b else x.strip()
KEEP = ["id", "site", "building", "room", "period", "contemporaneous", "statement", "goods", "activity", "evidence_type", "strength",
        "concept", "concept_class", "medium", "source", "url", "note"]
out = []
for d in ("frozen", "frozen_words"):
    for f in sorted(glob.glob(f"{ROOT}/data/lore/clues/{d}/*.jsonl")):
        k = os.path.basename(f)[:-6]; culture, kind, title = CAT[k]
        for line in open(f):
            if not line.strip(): continue
            c = json.loads(line); r = {x: c[x] for x in KEEP if c.get(x) not in (None, "", [])}
            if r.get("site"): r["site"] = site_name(r["site"])
            if not str(r.get("url", "")).startswith(("http://", "https://")): r.pop("url", None)
            r.update(catalogue=title, culture=culture, kind=kind); out.append(r)
res = {}
for t in ("z213_clues_test", "z214_result"):
    p = f"{ROOT}/data/{t}.json"
    if os.path.exists(p):
        d = json.load(open(p)); res[t] = {"verdict": d.get("verdict"), "reading": d.get("reading")}
json.dump({"about": "Archaeological clue catalogues, frozen 12 Dec 2026 before testing. Each clue is one published find, installation or image, "
           "described in our own words with its citation. 'finds' clues list goods found at a site or room (test Z213); 'concepts' clues name "
           "things people demonstrably cared about (test Z214). Compiled blind to all inscriptions.", "tests": res, "clues": out},
          open(f"{ROOT}/data/clues.json", "w"), ensure_ascii=False)
print(len(out))
