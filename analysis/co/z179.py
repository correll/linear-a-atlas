"""Z179 (plan Y3): candidate kind (crop / animal / people) for every Linear A sign written before a numeral 2+ times,
by the no-lore format rule of Z168 (sex-mark share >= 0.3 -> animal; else fraction share >= 0.15 -> crop; else people).
Signs with a secure Linear B meaning are listed separately as the in-script check. Signs with a plain syllabic name
(KU, KA, SI ...) are flagged: used before numerals they are usually abbreviations or 'transaction' signs, not
commodities, so a kind for them is likely meaningless. Accuracy attached from the known-answer tests."""
import os, sys, json, re, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z164 as A, z168 as R
if __name__ == "__main__":
    la = A.build(); rk = R.rule_kinds(la); by = collections.defaultdict(list)
    for o in la: by[o["s"]].append(o)
    rows = []
    for s, Lx in sorted(by.items(), key=lambda kv: -len(kv[1])):
        rows.append(dict(sign=s, uses=len(Lx), documents=len({o["doc"] for o in Lx}), fraction_share=round(float(np.mean([o["meas"] == "measured" for o in Lx])), 2),
                         sex_share=round(float(np.mean([o["sexed"] for o in Lx])), 2), kind=rk[s],
                         status="known: " + A.GOLD[s] if s in A.GOLD else "syllabic name (abbreviation?)" if re.fullmatch(r"[A-Z]+[₂₃]?\d?", s) and s not in ("GRA", "NI", "OLIV", "OLE", "VIN", "CYP", "VIR", "CAP", "HIDE", "MUL") else "unknown"))
    known = [r for r in rows if r["status"].startswith("known")]
    out = dict(rule="sex share >= 0.3 -> animal; else fraction share >= 0.15 -> crop; else people (Z168)",
               accuracy={"Linear A known signs (Z168)": "9 of 11", "Linear B crop/animal/people, 250 tablets (Z173 post hoc)": "Pylos 0.76, Knossos 0.79",
                         "Linear B new archives (Z174)": "Thebes 6 of 6, Mycenae + Tiryns 6 of 7",
                         "Linear B all kinds incl. cloth/metal/equipment (Z173)": "Pylos 0.59, Knossos 0.51 - the rule has no 'other' answer"},
               caveat="the rule cannot answer 'cloth', 'metal', 'vessel' or 'equipment'; an unknown sign of those kinds always gets a wrong kind. A kind is a candidate, not a reading.",
               counts={k: collections.Counter(r["kind"] for r in rows if r["status"] == k).most_common() for k in ("unknown", "syllabic name (abbreviation?)")},
               signs=rows)
    json.dump(out, open(B.ROOT + "/data/z179_la_sign_kinds.json", "w"), indent=1, ensure_ascii=False)
    print("known:", [(r["sign"], r["status"], r["kind"]) for r in known])
    print("unknown:", [(r["sign"], r["uses"], r["kind"], r["fraction_share"], r["sex_share"]) for r in rows if r["status"] == "unknown"])
    print(out["counts"])
