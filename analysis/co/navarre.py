"""Loader for the Navarre-AI/linear-a corpus dataset (github.com/Navarre-AI/linear-a; Matt Navarre, CC BY 4.0, with
SigLA-derived records CC BY-NC-SA 4.0 (Salgarella and Castellan); GORILA facts cited). The data stay OUTSIDE this
repository, in NAVARRE_ROOT (default ~/Downloads/linear-a-corpora/navarre-linear-a). Nothing from it is copied here;
analyses write counts and our own document ids only.
records() -> {our lineara-style id: record}; contested() -> list of contested positions."""
import os as _os, json
NAVARRE_ROOT = _os.environ.get("NAVARRE_ROOT") or _os.path.expanduser("~/mnt/Downloads/linear-a-corpora/navarre-linear-a")
if not _os.path.isdir(NAVARRE_ROOT): NAVARRE_ROOT = _os.path.expanduser("~/Downloads/linear-a-corpora/navarre-linear-a")
def records():
    C = json.load(open(_os.path.join(NAVARRE_ROOT, "corpus.json")))
    out = {}
    for k, r in C.items():
        key = r.get("lineara_id") or k.replace(" ", "")
        out[key] = r
    return out
def contested():
    return json.load(open(_os.path.join(NAVARRE_ROOT, "contested.json")))["entries"]
