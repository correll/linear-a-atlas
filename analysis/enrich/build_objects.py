"""One enriched record per Linear A object, plus typed links between objects (same scribe, same seal, shared rare word, Younger cross-reference)."""
import json, re, collections, itertools
REPO = "/home/claude/dl/lineara/repo"
base = {r["id"]: r for r in json.load(open("out/inscriptions.json"))}
Y = json.load(open("enrich/younger.json"))
INS = dict((n, r) for n, r in json.load(open(f"{REPO}/items_analysis/inscriptions.json")))
SUP = {r["name"]: r for r in json.load(open(f"{REPO}/items_analysis/supplement.json"))}
SPR = json.load(open("enrich/sprites/index.json")); URL = json.load(open("enrich/sprite_urls.json"))
SIZE = json.load(open("enrich/size_est.json")) if __import__("os").path.exists("enrich/size_est.json") else {}
PAPERS = json.load(open("out/papers.json"))
DBAS = json.load(open("enrich/dbas_map.json"))
SIG = json.load(open("enrich/sigla_layer.json"))
DBAS_MOTIF = {}
for _y in Y.values():
    for _s in _y.get("seals", []): DBAS_MOTIF.setdefault(_s["cms"], _s["motif"])
DBAS_MOTIF.update({"CMS II.6 132": "fish among palmettes", "CMS II.6 130": "talismanic jug motif", "CMS II.6 136": "boar's tusk helmet", "CMS II.6 135": "cruciform talismanic motif", "CMS II.6 142": "geometric lines and angles", "CMS II.6 21": "human figure, convex lentoid", "CMS II.6 33": "woman, oval ring", "CMS II.6 77": "two fighting dogs", "CMS II.6 148": "crouching animal", "CMS II.6 101": "2 griffins tête-bêche", "CMS II.6 105": "displayed wings-tail [Zakros Master]", "CMS II.6 114": "bird with open wings", "CMS II.6 122": "bird (stone ring)", "CMS II.6 80": "dog moving right", "CMS II.6 98": "Minoan genius holds lion", "CMS II.6 115": "bird with open wings (cushion)", "CMS II.6 22": "human figure, hard stone"})
site_papers = collections.defaultdict(list)
for p in PAPERS: site_papers[p["site"]].append(p["paper"])
objs = []
for i, b in base.items():
    y = Y.get(i, {}); ins = INS.get(i, {}); sup = SUP.get(i, {}); sp = SPR.get(i, {})
    o = {k: b.get(k) for k in ["id", "site", "region", "object", "group", "period", "scribe", "findspot", "words", "logograms", "numerals", "reading", "cluster"]}
    o["museum"] = y.get("museum") or sup.get("catalogue") or ""
    o["gorila"] = y.get("gorila", "")
    src = ins.get("imageRightsURL", "")
    o["edition_link"] = ("https://lineara.xyz/" + src) if src.startswith("papers/") else (src if src.startswith("http") else "")
    o["image_credit"] = ins.get("imageRights", "")
    o["shape"] = y.get("shape", ""); o["material"] = y.get("material", "")
    o["schoep_type"] = (y.get("schoep_type", "") + (" " + y["schoep_label"] if y.get("schoep_label") else "")).strip()
    s0 = (y.get("seals") or [{}])[0]
    o["seal"] = s0.get("cms", ""); o["seal_motif"] = s0.get("motif", ""); o["seal_source"] = "Younger" if o["seal"] else ""
    dk = re.sub(r"[<>()?]", "", i)
    if dk in DBAS and DBAS[dk] != o["seal"]:
        if o["seal"]: o["seal_note"] = f"Younger gives {o['seal']}; DBAS-HTC gives {DBAS[dk]} (used here)"
        o["seal"] = DBAS[dk]; o["seal_source"] = "DBAS-HTC"; o["seal_motif"] = DBAS_MOTIF.get(DBAS[dk], "")
    o["context_note"] = y.get("context_note", "")
    o["commentary"] = (y.get("text", "")[:900])
    o["scholars"] = ", ".join(y.get("scholars", []))
    dims = sup.get("dimensions") or {}
    o["dims_cm"] = " x ".join(dims[k] for k in ["height", "length", "thickness"] if dims.get(k)) if dims else ""
    sg = SIG.get(i, {})
    if sg.get("h_cm"):
        o["h_cm"], o["w_cm"], o["t_cm"] = sg["h_cm"], sg["w_cm"], sg.get("t_cm")
        o["dims_cm"] = f'{sg["h_cm"]} high x {sg["w_cm"]} wide' + (f' x {sg["t_cm"]} thick' if sg.get("t_cm") else "") + " (SigLA)"
    else:
        o["h_cm"] = o["w_cm"] = o["t_cm"] = None
    def nz(ws): return {w.replace("ZU", "*79").replace("PA₃", "*56").replace("*21F", "QI").replace("*22F", "CAP") for w in ws.split() if len(w.split("-")) >= 2 and "?" not in w}
    a, b2 = nz(b.get("words") or ""), nz(sg.get("sigla_words", ""))
    o["sigla_reading"] = sg.get("sigla_words", "")
    o["reading_differs"] = bool(sg) and a != b2
    for kind in ["photo", "drawing"]:
        if kind in sp:
            o[kind + "_sheet"] = "/_blob/" + URL[sp[kind]["sheet"]]; o[kind + "_cell"] = sp[kind]["cell"]
            o[kind + "_px"] = f'{sp[kind]["w"]}x{sp[kind]["h"]}'
        else:
            o[kind + "_sheet"] = ""; o[kind + "_cell"] = -1; o[kind + "_px"] = ""
    se = SIZE.get(i, {})
    o["est_h_cm"] = se.get("h"); o["est_w_cm"] = se.get("w")
    o["lineara_link"] = f"https://lineara.xyz/items/{i}.html"
    o["n_signs"] = sum(len(w.split("-")) for w in (b.get("words") or "").split())
    o["kuro"] = "KU-RO" in ((b.get("words") or "") + " " + (b.get("logograms") or ""))
    o["site_papers"] = len(site_papers.get(b["site"], []))
    objs.append(o)
# links
links = []
by = collections.defaultdict(lambda: collections.defaultdict(list))
for o in objs:
    if o["scribe"]: by["same scribe"][o["scribe"]].append(o["id"])
    if o["seal"]: by["same seal"][o["seal"]].append(o["id"])
wordocc = collections.defaultdict(set)
for o in objs:
    for w in set((o["words"] or "").split()):
        if len(w.split("-")) >= 3: wordocc[w].add(o["id"])
for w, ids in wordocc.items():
    if 2 <= len(ids) <= 6: by["shared rare word"][w] = sorted(ids)
for kind, groups in by.items():
    for key, ids in groups.items():
        if len(ids) > 60:  # keep big groups as membership only
            continue
        for a, b in itertools.combinations(sorted(set(ids)), 2):
            links.append({"a": a, "b": b, "kind": kind, "via": key})
ids = set(base)
for k, y in Y.items():
    if k not in ids: continue
    for x in y.get("xrefs", []):
        x2 = x.replace(" ", "")
        cand = [i for i in ids if i == x2 or (i.startswith(x2) and len(i) <= len(x2) + 1)]
        for c in cand[:2]:
            if c != k: links.append({"a": k, "b": c, "kind": "cited together (Younger)", "via": x})
print(len(objs), len(links), collections.Counter(l["kind"] for l in links))
json.dump(objs, open("out/objects.json", "w"), ensure_ascii=False)
json.dump(links, open("out/object_links.json", "w"), ensure_ascii=False)
import os; print(os.path.getsize("out/objects.json") / 1e6, os.path.getsize("out/object_links.json") / 1e6, "MB")
