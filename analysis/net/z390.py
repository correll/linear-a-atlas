"""Z390 (data/z390_key.json), scenario 'the lost cousin': the word-shape screen of net/candidate_language.py with Etruscan and
Urartian running text (new) and Old Persian (control) added. Writes data/z390_result.json."""
import os, sys, json, re, csv, zipfile
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/net"); H = os.path.expanduser("~/Downloads/")
os.environ.setdefault("NRES", "1000"); os.environ.setdefault("NBAL", "60"); os.environ.setdefault("NP", "10"); os.environ["OUT"] = os.environ.get("OUT") or ROOT + "/data/z390_screen.json"
import candidate_corpora as cc
from candidate_corpora import C, KIND, spelled
KEEP = ("Linear A", "Linear B KN", "Linear B PY", "Greek (Iliad), respelled", "Hebrew (5 books), respelled", "Hittite (Hethitologie Portal texts), respelled", "Akkadian (UD treebank), respelled", "Turkish (UD treebank), respelled", "Basque (UD treebank), respelled", "Latin (UD treebank), respelled", "Eteocypriot (Amathus)")
for k in list(C):
    if k not in KEEP: del C[k]
et = [w for r in csv.DictReader(open(H + "linear-a-lexicons/larth/Etruscan.csv", encoding="utf-8")) for w in re.split(r"[\s:•|]+", r["Etruscan"] or "") if re.fullmatch(r"[a-zθχφσśšς']{2,}", w)]
def norms(z, p): return [re.sub(r"[=.\-]", "", n["n"]) for e in json.load(zipfile.ZipFile(z).open(p))["entries"] for n in e.get("norms", []) if n["n"] == n["n"].lower() and "x" not in n["n"].split("=")]
for k, w in (("Etruscan inscriptions, respelled", et), ("Urartian texts, respelled", norms(H + "linear-a-lexicons/ecut/ecut.zip", "ecut/gloss-xur.json")), ("Old Persian texts, respelled", norms(H + "linear-a-corpora/oracc_royal/ario.zip", "ario/gloss-peo.json"))):
    C[k] = spelled(w); KIND[k] = "running text"; print(k, len(C[k]), C[k][:6])
exec(open(ROOT + "/analysis/net/candidate_language.py").read())
T = json.load(open(os.environ["OUT"]))["tiers"]; res = {"test": "Z390", "tiers": {}}
for m, t in T.items():
    c = t["corpora"]; same = c["Linear B KN"]["distance_to"]["Linear B PY"]; ss = c["Linear B KN"]["distance_structural"]["Linear B PY"]
    res["tiers"][m] = dict(same_language=same, same_language_structural=ss, gate="PASS" if c["Greek (Iliad), respelled"]["distance_to"]["Linear B KN"] < c["Greek (Iliad), respelled"]["distance_to"]["Linear A"] else "FAIL",
        to_linear_a={k: [v["distance_to"]["Linear A"], v["distance_structural"]["Linear A"], v["nearest_share"], v["nearest_share_structural"]] for k, v in sorted(c.items(), key=lambda q: q[1]["distance_to"]["Linear A"]) if k != "Linear A"})
json.dump(res, open(ROOT + "/data/z390_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
