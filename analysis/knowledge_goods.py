"""Goods layer of the knowledge graph: commodity signs (c:GRA …), the goods they stand for (c:grain …),
how each is counted, which sites recorded it, fixed ration ratios, and goods recorded together."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json
ROOT = ROOT + "/data/"
J = lambda n: json.load(open(ROOT + n + ".json"))
LOGO = {"GRA": "grain", "VIN": "wine", "OLE": "oil", "OLIV": "olives", "FIC": "figs", "NI": "figs", "CYP": "cyperus",
        "VIR": "people", "TELA": "cloth", "OVIS": "livestock", "CAP": "livestock", "SUS": "livestock", "BOS": "livestock"}
def run():
    ents, facts = {}, []
    def F(s, p, o, layer, status, note="", finding=None, refs=(), works=(), literal=True, rule=None):
        facts.append(dict(s=s, p=p, o=o, layer=layer, status=status, note=note, finding=finding, refs=list(refs), works=list(works), literal=literal, rule=rule))
    for g in set(LOGO.values()):
        ents["c:" + g] = dict(id="c:" + g, type="commodity", label=g)
    for sgn, g in LOGO.items():
        ents.setdefault("c:" + sgn, dict(id="c:" + sgn, type="commodity", label=sgn))
        F("c:" + sgn, "stands_for", "c:" + g, "literature", "accepted", "reading carried over from Linear B ideograms" + (" (NI as the fig sign: acrophony, Neumann)" if sgn == "NI" else ""),
          refs=["standard"], literal=False)
    for r in J("quantities")["rows"]:
        g = "c:" + r["commodity"]
        ents.setdefault(g, dict(id=g, type="commodity", label=r["commodity"]))
        F(g, "counted_as", f"median {r['median']}, up to {r['max']}; {r['share_with_fractions_pct']}% of entries with fractions, {r['share_round_10_pct']}% round tens",
          "measured", "measured", f"{r['entries']} entries", finding="quantities")
    se = J("site_economy")
    for site, mix in se["mix"].items():
        tot = sum(mix.values())
        top = sorted(mix.items(), key=lambda x: -x[1])[:3]
        for g, n in top:
            if n >= 3 and "c:" + g in ents:
                F("s:" + site, "records", "c:" + g, "measured", "measured", f"{n} of {tot} commodity entries", finding="siteeconomy", literal=False)
                ents.setdefault("s:" + site, dict(id="s:" + site, type="site", label=site))
    for g, r in se["scale"].items():
        if r["p"] < 0.05 and "c:" + g in ents:
            F("c:" + g, "scale_differs_by_site", ", ".join(f"{s} median {m}" for s, m in r["medians"].items()), "measured", "measured", f"p {r['p']}", finding="siteeconomy")
    for r in J("ration_ratios")["pairs"]:
        if r["p"] >= 0.05: continue
        a, b = r["pair"].split(":")
        if "c:" + a not in ents or "c:" + b not in ents: continue
        F("c:" + a, "allotted_with", "c:" + b, "measured", "measured",
          f"{r['entries']} entries; median ratio {r['ratio_median']} : 1; spread of log ratio {r['sd_log_ratio']} vs {r['null_sd']} shuffled (p {r['p']})", finding="rations", literal=False)
    for r in J("commodity_pairs")["pairs"]:
        for side, key, word in (("more", "q_more", "recorded_with"), ("fewer", "q_fewer", "kept_apart_from")):
            if r[key] < 0.05 and "c:" + r["a"] in ents and "c:" + r["b"] in ents:
                F("c:" + r["a"], word, "c:" + r["b"], "measured", "measured", f"on {r['together']} tablets together, {r['expected']} expected (q {r[key] if r[key] >= 0.0001 else '< 0.0001'})", finding="goods", literal=False)
    return ents, facts
