"""P31 Z46 (pre-registered 14:49Z). (1) Sign-name map from SigLA's word spellings (Navarre corpus, word_source sigla) to
ours: on documents where both have the same number of clean words, align words in order and, where both words have the
same number of signs, signs in order; each SigLA sign name maps to the commonest of our names (kept if 80%+ agreement).
(2) With the map, real word-division differences on documents with recurring words. (3) Navarre-only documents' words
(joins de-duplicated: a Navarre-only id whose words all occur on one of our documents with the same leading id is
treated as a duplicate): which targets gain uses or become recurring. Writes data/z46_sigla_map.json (counts, our ids,
and word forms in our own transliteration)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections
import aegean
sys.path.insert(0, ROOT + "/analysis/co"); from navarre import records
N = records(); O = {d.id: d for d in aegean.load("lineara")}
clean = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
ours = {k: [t.text for t in O[k].tokens if t.kind.value == "word"] for k in O}
pairs = collections.defaultdict(collections.Counter)
for k, r in N.items():
    if k not in O or r.get("word_source") != "sigla": continue
    sw = [w for w in r.get("words") or []]; ow = ours[k]
    if len(sw) != len(ow): continue
    for a, b in zip(sw, ow):
        A, B = a.split("-"), b.split("-")
        if len(A) == len(B):
            for x, y in zip(A, B): pairs[x][y] += 1
MAP = {}
for x, c in pairs.items():
    y, n = c.most_common(1)[0]
    if n / sum(c.values()) >= .8: MAP[x] = y
def conv(w):
    A = w.split("-")
    if not all(x in MAP for x in A): return None
    return "-".join(MAP[x] for x in A)
out = {"sign_names_mapped": len(MAP), "sign_names_seen": len(pairs), "unmapped_examples": sorted(set(pairs) - set(MAP))[:20]}
nd = collections.Counter(w for k in O for w in set(ours[k]) if clean(w)); rec = {w for w, n in nd.items() if n >= 2}
TG = set(json.load(open(ROOT + "/data/recurring_unknown_targets.json")))
diff = collections.Counter(); onlyS = collections.Counter(); onlyO = collections.Counter(); examples = []
for k, r in N.items():
    if k not in O or r.get("word_source") != "sigla": continue
    sw = {conv(w) for w in r.get("words") or [] if clean(w)}; sw.discard(None)
    ow = {w for w in ours[k] if clean(w)}
    if not sw: continue
    if sw == ow: diff["same"] += 1; continue
    diff["differ"] += 1
    a, b = sw - ow, ow - sw
    for w in a: onlyS[w] += 1
    for w in b: onlyO[w] += 1
    if (a | b) & (rec | TG) and len(examples) < 40: examples.append((k, sorted(b), sorted(a)))
out["documents"] = dict(diff); out["recurring_or_target_words_affected"] = sorted((set(onlyS) | set(onlyO)) & (rec | TG))
out["examples (doc, ours only, SigLA only)"] = examples
# Navarre-only documents
new = collections.Counter(); dup = 0
for k, r in N.items():
    if k in O or not r.get("words"): continue
    ws = {conv(w) for w in r["words"] if clean(w)}; ws.discard(None)
    if not ws: continue
    # amended 14:55Z (first run counted joins we hold under another id, e.g. HT123a/b = our HT123+124a/b, PH31a/b =
    # our PH(?)31a/b): same site prefix and leading number after removing '(?)' and '+NNN', and half or more of the
    # words shared, counts as a duplicate
    def nid(x): x = x.replace("(?)", ""); m = re.match(r"([A-Z]+[A-Za-z]*?)(\d+)", x); return (m.group(1), m.group(2)) if m else (x, "")
    if any(nid(k2) == nid(k) and len(ws & set(ours[k2])) >= max(1, len(ws) / 2) for k2 in O): dup += 1; continue
    for w in ws: new[w] += 1
out["navarre_only_docs_with_words_duplicates"] = dup
out["navarre_only_new_word_uses"] = sum(new.values())
out["targets_gaining_uses"] = sorted(w for w in new if w in TG)
out["words_becoming_recurring"] = sorted(w for w in new if nd[w] + new[w] >= 2 and nd[w] < 2)
json.dump(out, open(ROOT + "/data/z46_sigla_map.json", "w"), indent=1, ensure_ascii=False)
for k, v in out.items(): print(k, v if not isinstance(v, list) or len(v) <= 25 else f"{len(v)}: {v[:25]}")
