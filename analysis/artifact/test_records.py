"""Faulty and unusual records for analysis/add_artifact.py: how each is read, or why it is refused. Nothing is replayed or written.
Run: ATLAS_ROOT=$PWD python analysis/artifact/test_records.py; ends with an error if a record crashes the reader."""
import sys, io, json, contextlib, traceback, os
sys.path.insert(0, os.environ["ATLAS_ROOT"] + "/analysis"); import add_artifact as A
B = dict(id="HT 160", site="Haghia Triada", support="Tablet", group="Administrative clay", text="KU-RO 6")
C = {"id a number": dict(B, id=160), "text a list of lines": dict(B, text=["A-DU 1", "KU-RO 6"]), "text null": dict(B, text=None), "text a number": dict(B, text=6), "null scribe": dict(B, scribe=None), "null site": dict(B, site=None), "no site": {k: v for k, v in B.items() if k != "site"},
 "site a list": dict(B, site=["Haghia Triada"]), "tokens as strings": dict(id="X1", site="Zakros", tokens=["KU-RO", "6"]), "tokens two-part": dict(id="X1", site="Zakros", tokens=[["KU-RO", "word"], ["6", "numeral"]]), "token text a number": dict(id="X1", site="Zakros", tokens=[["KU-RO", "word", 0], [6, "numeral", 0]]),
 "dot divider": dict(B, text="A-DU · KU-RO 6"), "comma, colon": dict(B, text="A-DU, KU-RO: 6"), "underdot": dict(B, text="A-ḌU KU-RỌ 6"), "broken bracket": dict(B, text="] KU-RO [ 6"), "half bracket": dict(B, text="⌞KU⌟-RO 6 [ ]-RE 2"), "vacat": dict(B, text="KU-RO 6 vacat vest."), "mixed number": dict(B, text="KU-RO 6 1/2 A-DU 1½"), "decimal": dict(B, text="KU-RO 6.5"), "thousand": dict(B, text="KU-RO 1,200"),
 "minus": dict(B, text="KU-RO -6"), "plus form": dict(B, text="KU+RO 6"), "AB numbers": dict(B, text="AB81-AB02 6 A301-WA-JA *301-WA-JA"), "single sign": dict(B, text="KU 1 RO 6"), "word number joined": dict(B, text="KU-RO6"), "x5": dict(B, text="KU-RO x5"), "empty": dict(B, text="  "), "only number": dict(B, text="6"), "lower ligature": dict(B, text="vir+ka 20 ole+u 3"), "subscript typed": dict(B, text="PA_3-NI-NA 2 ra2-ru"), "trailing hyphen": dict(B, text="KU-RO- 6 -RO 2"), "cyrillic": dict(B, text="КU-RО 6"), "id slash": dict(B, id="KN Zg 57/58"), "id plus": dict(B, id="KN Zg 57+58"), "id dots": dict(B, id="../x"), "nested record": {"record": B}}
bad = 0
for n, x in C.items():
    e = io.StringIO(); r = ""
    with contextlib.redirect_stderr(e):
        try: y = A.normalise(json.loads(json.dumps(x))); r = json.dumps([y["id"], y["site"], y["scribe"], y["tokens"]], ensure_ascii=False); A.object_row(y)
        except SystemExit as q: r = "STOP " + str(q)
        except Exception as q: bad += 1; r = "CRASH " + type(q).__name__ + ": " + str(q)
    print(f"## {n}\n   {r[:260]}"); [print("   |", l[:200]) for l in e.getvalue().splitlines()]
sys.exit(f"{bad} records crash the reader" if bad else 0)
