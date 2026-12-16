"""Known words as Linear A has them (Z352). All 31 person anchors of Linear A are matches in spelling with words at Knossos, and such a
match marks a person only at the rate measured in co/z351.py. Where Linear B words serve as known neighbours or examples, each
known person therefore keeps its place only with that probability; otherwise a key word that is no person and is not among
the known words takes it and carries the label 'person'. CLEANKNOWN=1 switches this off."""
import os, json, random
ROOT = os.environ["ATLAS_ROOT"]; _g = json.load(open(ROOT + "/data/z351_result.json")); _n = {q: len(ws) for q, ws in _g["anchors"].items()}
RATE = sum(_n[q] * _g["groups"][q]["rate"] for q in _n) / sum(_n.values())
class Known(dict):
    """known words; .drawn holds the words drawn as known before any was replaced: only words outside it are scored, so that the scored
    words are the same with and without uncertain known words"""
    drawn = frozenset()
def drawn(known): return getattr(known, "drawn", None) or known
def noisy(known, key, seed, person="person", also_person=("title",)):
    """known: word -> class given as known; key: word -> true class of every key word that could stand among them"""
    if os.environ.get("CLEANKNOWN"): return dict(known)
    r = random.Random(f"known_noise {seed}"); pool = sorted(w for w, k in key.items() if w not in known and k != person and k not in also_person); r.shuffle(pool); out = Known(); out.drawn = frozenset(known)
    for w, k in sorted(known.items()):
        if k == person and pool and r.random() >= RATE: out[pool.pop()] = person
        else: out[w] = k
    return out
