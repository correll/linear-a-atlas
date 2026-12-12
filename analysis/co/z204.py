"""Z204: Z202's merged join with one counted component at a time (measure, size, sex, band). Key: data/z204_key.json."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z201 as Z, z202 as Y
def partial(Lo, M, comp):
    key = {"m": "pm", "s": "ps", "x": "q", "b": "band"}[comp]
    return {c: {**Lo[c], key: M[c][key]} for c in Lo}
if __name__ == "__main__":
    names = sorted(B.PRES); Lo = Y.lore_tables(); kn, _ = B.build(("Knossos",)); py, _ = B.build(("Pylos",)); out = {}
    for name, occ, tr in (("Pylos", py, kn), ("Knossos", kn, py), ("Thebes", B.build(("Thebes",))[0], kn + py), ("Mycenae+Tiryns", B.build(("Mycenae", "Tiryns"))[0], kn + py)):
        M = Y.merged_tables(Lo, Y.counted(tr)); r = {}
        for arm, T in [("lore", Lo), ("all", M)] + [("only_" + c, partial(Lo, M, c)) for c in "msxb"]:
            s, S = Y.score(occ, T, names); r[arm] = (round(Z.logscore(s, names, S), 3), Y.tie_exact(s, names, S))
        out[name] = r; print(name, r, flush=True)
    json.dump(out, open(B.ROOT + "/data/z204_counted_components.json", "w"), indent=1)
