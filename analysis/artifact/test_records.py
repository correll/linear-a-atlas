"""Quick test of how analysis/add_artifact.py reads a typed record (seconds; no replay). Run after any change of the reader:
python analysis/artifact/test_records.py"""
import os, sys, io, contextlib
R = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.environ["ATLAS_ROOT"] = R
sys.argv = ["x"]; sys.path.insert(0, R + "/analysis"); import add_artifact as A
B = dict(site="Haghia Triada", support="Tablet", group="Administrative clay")
CASES = [   # name, record, what is read (None: the run stops), words the message must hold
    ("plain numerals for numbered signs", dict(id="HT900", text="PA3-NI-NA 3"), [["PA₃-NI-NA", "word", 0], ["3", "numeral", 0]], "is read as"),
    ("small letters", dict(id="HT900", text="ku-ro 6"), [["KU-RO", "word", 0], ["6", "numeral", 0]], "is read as"),
    ("en dash", dict(id="HT900", text="KU–RO 6"), [["KU-RO", "word", 0], ["6", "numeral", 0]], "is read as"),
    ("line break", dict(id="HT900", text="KU-RO\n6"), [["KU-RO", "word", 0], ["6", "numeral", 1]], ""),
    ("number with a fraction", dict(id="HT900", text="A-DU 2½"), [["A-DU", "word", 0], ["2", "numeral", 0], ["¹⁄₂", "numeral", 0]], ""),
    ("damaged word", dict(id="HT900", text="KU-[ 2"), [["KU-[", "unknown", 0], ["2", "numeral", 0]], "damaged"),
    ("unknown sign", dict(id="HT900", text="KU-RY-RO 2"), [["KU-RY-RO", "word", 0], ["2", "numeral", 0]], "RY"),
    ("number stuck to a word", dict(id="HT900", text="KU-RO:6"), [["KU-RO:6", "word", 0]], "RO:6"),
    ("id with a space, in the corpus", dict(id="HT 88", text="KU-RO 6"), [["KU-RO", "word", 0], ["6", "numeral", 0]], "takes the place"),
    ("id not of the form of the site", dict(id="XX1", text="KU-RO 6"), [["KU-RO", "word", 0], ["6", "numeral", 0]], "recognised by an id"),
    ("empty text", dict(id="HT900", text=" "), None, "empty"), ("comma in the id", dict(id="HT900,2", text="KU-RO 6"), None, "comma"), ("no id", dict(text="KU-RO 6"), None, "needs an id")]
bad = 0
for name, x, want, say in CASES:
    e = io.StringIO(); got = None
    with contextlib.redirect_stderr(e):
        try: got = A.normalise(dict(B, **x))["tokens"]
        except SystemExit as z: e.write(str(z))
    ok = got == want and say in e.getvalue(); bad += not ok; print("ok  " if ok else "FAIL", name, "" if ok else (got, e.getvalue()))
print(f"{len(CASES) - bad} of {len(CASES)} records read as they should"); sys.exit(bool(bad))
