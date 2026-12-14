"""Corpus hook for analysis/add_artifact.py. Python imports this file at start-up when its folder is on PYTHONPATH.
It changes what aegean.load("lineara") returns, so that every analysis script sees the same edited corpus without
being edited itself:
  ATLAS_DROP   comma-separated document ids to leave out
  ATLAS_ADD    path of a JSON file with a list of documents to add (format: analysis/add_artifact.py, 'Input')
Nothing happens when neither variable is set."""
import os, json
_DROP = {x for x in os.environ.get("ATLAS_DROP", "").split(",") if x}
_ADD = os.environ.get("ATLAS_ADD", "")
if _DROP or _ADD:
    try:
        from aegean.core import corpus as _c, model as _m
        _orig = _c.Corpus.load.__func__
        def _doc(x):
            toks, lines = [], {}
            for i, t in enumerate(x["tokens"]):
                text, kind = t[0], t[1]; ln = t[2] if len(t) > 2 and t[2] is not None else 0
                toks.append(_m.Token(text=text, kind=_m.TokenKind(kind), signs=tuple(text.split("-")) if kind == "word" else (text,), line_no=ln, position=i))
                lines.setdefault(ln, []).append(i)
            meta = _m.DocumentMeta(site=x.get("site", ""), support=x.get("support", ""), scribe=x.get("scribe", ""), findspot=x.get("findspot", ""), period=x.get("period", ""), name=x["id"])
            return _m.Document(id=x["id"], script_id="lineara", tokens=toks, lines=[lines[k] for k in sorted(lines)], meta=meta)
        def _load(cls, script_id, *a, **k):
            C = _orig(cls, script_id, *a, **k)
            if script_id != "lineara": return C
            docs = [d for d in C if d.id not in _DROP]
            if _ADD:
                new = [_doc(x) for x in json.load(open(_ADD))]; ids = {d.id for d in new}
                docs = [d for d in docs if d.id not in ids] + new
            return _c.Corpus(docs, C.sign_inventory, C.provenance, "lineara")
        _c.Corpus.load = classmethod(_load)
    except Exception as e:   # never break an unrelated Python start-up
        import sys; print("artifact hook not installed:", e, file=sys.stderr)
