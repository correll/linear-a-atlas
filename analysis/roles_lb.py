"""Validate the Linear A position rules on Linear B (Knossos + Pylos), where word meanings are known.
Same rules as analysis/roles2.py (without the site test): words on 3+ documents, classified by what follows
them. The 'before a number' and 'heading' groups are then sorted by hand into names (persons, places,
ethnics) and common words, using standard Mycenaean readings."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections
import aegean
occ = collections.defaultdict(list)
for d in aegean.load('damos'):
    if not (d.id.startswith('KN') or d.id.startswith('PY')): continue
    toks = [t for t in d.tokens if t.kind.value != 'separator']
    for i, t in enumerate(toks):
        if t.kind.value != 'word' or len(t.text.split('-')) < 2 or '[' in t.text or ']' in t.text: continue
        nxt = toks[i + 1].kind.value if i + 1 < len(toks) else 'end'
        first = not any(x.kind.value == 'word' for x in toks[:i])
        occ[t.text].append((d.id, nxt, first))
rows = []
for w, L in occ.items():
    ids = {x[0] for x in L}
    if len(ids) < 3: continue
    n = len(L); num = sum(x[1] == 'numeral' for x in L) / n; lg = sum(x[1] == 'logogram' for x in L) / n; fi = sum(x[2] for x in L) / n
    r = 'before logogram' if lg >= 0.4 else 'heading' if (fi >= 0.6 and num < 0.5) else 'before number' if num >= 0.5 else 'other'
    rows.append(dict(word=w, docs=len(ids), slot=r))
HAND = {  # 'name' = person, place, ethnic or divine name; 'common' = noun, adjective, verb form, title
 'before number': {'name': ['o-na-se-u', 'pa-qo-si-jo', 'a-ka-ma-wo', 're-u-ka-ta', 'ra-ma-jo', 'ma-no-u-ro', 'da-*83-jo'],
                   'common': ['ko-wo', 'ko-wa', 'ḳọ-wo', 'ḳọ-wa', 'me-zo-e', 'me-zo', 'me-u-jo-e', 'me-wi-jo-e', 'me-u-jo', 'qe-ro2', 'o-pa-wo-ta', 'a-ko-so-ne'],
                   'unclear': ['ri-zo', 'ke-ki', 'di-zo']},
 'heading': {'common': ['de-do-me-na', 'qe-te-o', 'a-re-po-zo-o', 'ri-ta'],
             'unclear': ['e-po', 'a-nu-mo', 'qe-ro', 'pe-ri-to-wo', 'ke-re-u', 'pa-ke-te-ja', 'e-u-ko-ro', 'ka-ro-qo']}}
heads = [r['word'] for r in sorted(rows, key=lambda r: -r['docs']) if r['slot'] == 'heading']
HAND['heading']['name'] = [w for w in heads if w not in HAND['heading']['common'] + HAND['heading']['unclear']]
out = dict(rows=rows, counts=collections.Counter(r['slot'] for r in rows), hand=HAND,
           summary={k: {c: len(v) for c, v in d.items()} for k, d in HAND.items()})
print(out['counts'], out['summary'])
json.dump(out, open(ROOT + '/data/roles_lb.json', 'w'), indent=1, ensure_ascii=False)
