"""Direction 3: what kind of word is each Linear A word? Evidence fused from place, goods, scribe,
object type and position in the text. Every factor is scored against random documents of the same kind.
"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections
import numpy as np
import aegean, re
# the faces of one tablet (HT 86a, HT 86b) count as one document
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
rng = random.Random(9)
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
docs = list(aegean.load("lineara"))
occ = collections.defaultdict(list)    # word -> [(doc, position_info)]
doc_info = {}
for d in docs:
    o = O.get(d.id, {})
    toks = [t for t in d.tokens if t.kind != "separator"]
    words_here = []
    for i, t in enumerate(toks):
        if t.kind != "word" or len(t.text.split("-")) < 2 or "*" in t.text:
            continue
        nxt = toks[i + 1].kind if i + 1 < len(toks) else "end"
        first = not any(x.kind == "word" for x in toks[:i])
        last = not any(x.kind == "word" for x in toks[i + 1:])
        occ[t.text].append(dict(doc=base(d.id), next=nxt, first=first, last=last))
        words_here.append(t.text)
    k = base(d.id)
    prev = doc_info.get(k)
    goods = set(o.get("commodities") or []) | (set(prev["goods"]) if prev else set())
    doc_info[k] = dict(site=d.meta.site or "?", group=o.get("group", "Other"),
                       scribe=d.meta.scribe or (prev["scribe"] if prev else None),
                       goods=tuple(sorted(goods)), n_words=len(set(words_here)) + (prev["n_words"] if prev else 0))
by_group = collections.defaultdict(list)
for i, v in doc_info.items():
    if v["n_words"]:
        by_group[v["group"]].append(i)

def draw_like(ids):
    """random documents with the same object groups as ids"""
    out = []
    for i in ids:
        out.append(rng.choice(by_group[doc_info[i]["group"]]))
    return out
def n_distinct(ids, key):
    vals = [doc_info[i][key] for i in ids if doc_info[i][key]]
    return len(set(vals)), len(vals)
def goods_share(ids):
    vals = [g for i in ids for g in doc_info[i]["goods"]]
    if not vals: return None
    c = collections.Counter(vals)
    per_doc = [i for i in ids if doc_info[i]["goods"]]
    best = c.most_common(1)[0][0]
    return sum(best in doc_info[i]["goods"] for i in per_doc) / len(per_doc), best

rows = []
for w, L in occ.items():
    ids = sorted({x["doc"] for x in L})
    if len(ids) < 2:
        continue
    k = len(ids)
    s_obs, _ = n_distinct(ids, "site")
    sc_obs, sc_n = n_distinct(ids, "scribe")
    g_obs = goods_share(ids)
    sims_s, sims_sc, sims_g = [], [], []
    for _ in range(400):
        r = draw_like(ids)
        sims_s.append(n_distinct(r, "site")[0])
        if sc_n >= 3: sims_sc.append(n_distinct(r, "scribe")[0])
        gs = goods_share(r)
        sims_g.append(gs[0] if gs else 0)
    p_site = (sum(x <= s_obs for x in sims_s) + 1) / (len(sims_s) + 1)        # concentrated in few sites
    p_scribe = (sum(x <= sc_obs for x in sims_sc) + 1) / (len(sims_sc) + 1) if sims_sc else None
    p_goods = (sum(x >= g_obs[0] for x in sims_g) + 1) / (len(sims_g) + 1) if g_obs else None
    nx = collections.Counter(x["next"] for x in L)
    tot = sum(nx.values())
    grp = collections.Counter(doc_info[i]["group"] for i in ids)
    rows.append(dict(word=w, docs=k, sites=s_obs, p_site=round(p_site, 3),
                     scribes=sc_obs if sc_n else None, p_scribe=round(p_scribe, 3) if p_scribe else None,
                     goods=g_obs[1] if g_obs else None, goods_share=round(g_obs[0], 2) if g_obs else None,
                     p_goods=round(p_goods, 3) if p_goods else None,
                     then_number=round(nx["numeral"] / tot, 2), then_logogram=round(nx["logogram"] / tot, 2),
                     first=round(sum(x["first"] for x in L) / len(L), 2), last=round(sum(x["last"] for x in L) / len(L), 2),
                     votive=round(grp["Religious / votive"] / k, 2), main_group=grp.most_common(1)[0][0]))

def role(r):
    if r["votive"] >= 0.5:
        return "formula / religious"
    if r["last"] >= 0.4 and r["then_number"] >= 0.5 and r["sites"] >= 2 and r["docs"] >= 3:
        return "summary term (total, balance)"
    if r["p_goods"] is not None and r["p_goods"] < 0.05 and r["then_number"] < 0.5:
        return "goods term (commodity or transaction)"
    if r["then_logogram"] >= 0.4:
        return "before a commodity sign (recipient or kind of goods)"   # Linear B writes recipients there too
    if r["first"] >= 0.6 and r["then_number"] < 0.5:
        return "heading / title"
    if r["then_number"] >= 0.5 and (r["p_site"] < 0.1 or r["sites"] == 1):
        return "local entry word (name, or class of people or goods)"
    if r["then_number"] >= 0.5:
        return "entry word, widespread"
    return "unclear"
for r in rows:
    r["role"] = role(r)
rows.sort(key=lambda r: -r["docs"])
# check against anchors known from Linear B: names at Knossos and standard readings
known = {"PA-I-TO": "name", "KI-DA-RO": "name", "DA-I-PI-TA": "name", "PA-RA-NE": "name", "I-TA-JA": "name",
         "SU-KI-RI-TA": "name", "SE-TO-I-JA": "name", "KU-RO": "goods", "KI-RO": "goods", "PO-TO-KU-RO": "goods",
         "SA-RA₂": "goods", "A-TA-I-*301-WA-JA": "formula", "JA-SA-SA-RA-ME": "formula", "I-PI-NA-MA": "formula", "SI-RU-TE": "formula"}
check = []
for r in rows:
    if r["word"] in known:
        check.append((r["word"], known[r["word"]], r["role"]))
counts = collections.Counter(r["role"] for r in rows)
print(counts)
for c in check: print(" check", c)
json.dump(dict(roles=rows, counts=counts, check=check), open("anchors/word_roles2.json", "w"), ensure_ascii=False, indent=0)
for r in rows[:40]:
    print(r["word"], r["docs"], r["role"], "| sites", r["sites"], r["p_site"], "| goods", r["goods"], r["goods_share"], r["p_goods"], "| num", r["then_number"], "logo", r["then_logogram"], "first", r["first"])
