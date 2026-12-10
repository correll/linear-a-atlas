"""Opt-in corpus overlay: pyaegean's Linear A documents plus data/navarre_additions.json (owner 09:43 local). Use
load() in place of aegean.load('lineara') where a script supports CORPUS=plus. Added documents are light objects with
.id, .meta (site, support, scribe, findspot, period) and .tokens (each with .kind.value and .text); no numerals."""
import os as _os, json, types
import aegean
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
def _tok(k, t): return types.SimpleNamespace(kind=types.SimpleNamespace(value=k), text=t)
def load():
    D = list(aegean.load("lineara"))
    p = ROOT + "/data/navarre_additions.json"
    if _os.path.exists(p):
        for k, r in json.load(open(p)).items():
            meta = types.SimpleNamespace(site=r["site"], support=r["support"], scribe=r["scribe"], findspot=r["findspot"], period=r["period"], name=k, images=(), notes=())
            D.append(types.SimpleNamespace(id=k, meta=meta, tokens=[_tok(t["kind"], t["text"]) for t in r["tokens"]], source="navarre"))
    return D
