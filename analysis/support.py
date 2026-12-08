"""Object type of a Linear A document. pyaegean's metadata labels the 44 Zakros tablets (ZA 1-33) 'Stone vessel';
data/objects.json has them right. Use support(d) instead of d.meta.support."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json
_O = {o["id"]: o["object"] for o in json.load(open(ROOT + "/data/objects.json"))}
def support(d):
    return _O.get(d.id, d.meta.support)
