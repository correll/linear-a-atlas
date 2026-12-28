"""Which objects carry signs that SigLA marks as not identified, and which of these INSCRIBE shows as a 3D model.

The list of objects with a model was copied by hand from https://www.inscribercproject.com/Linear_A.php in December 2026.
It is read from data/_scratch/ (not in the repository); without it, the marks already in data/unread_signs.json are kept.
Run: python analysis/unread_signs.py"""
import collections, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT, LIST = ROOT + "/data/unread_signs.json", ROOT + "/data/_scratch/inscribe_la_sigla.txt"
O = json.load(open(ROOT + "/data/objects.json", encoding="utf-8"))
O = O if isinstance(O, list) else list(O.values())
base = lambda k: re.sub("[a-z]+$", "", k)            # HT123a -> HT123
texts = [o for o in O if o.get("sigla_reading")]
signs, faces = collections.Counter(), collections.defaultdict(set)
for o in texts:
    n = o["sigla_reading"].count("*?")
    if n:
        signs[base(o["id"])] += n
        faces[base(o["id"])].add(o["id"])
if os.path.exists(LIST):
    ins = set(open(LIST).read().split())
    model = {b for b in signs if b in ins or faces[b] & ins}
else:
    model = {r["object"] for r in json.load(open(OUT, encoding="utf-8"))["objects"] if r["inscribe_model"]}
rows = [dict(object=b, unread_signs=signs[b], inscribe_model=b in model) for b in sorted(signs)]
res = dict(sigla_texts=len(texts), unread_signs=sum(signs.values()), objects_with_unread_signs=len(rows), of_these_with_model=len(model))
with open(OUT, "w", encoding="utf-8") as f:
    f.write(json.dumps(res, indent=1)[:-2] + ',\n "objects": [\n' + ",\n".join(json.dumps(r) for r in rows) + "\n]}\n")
print(res)
