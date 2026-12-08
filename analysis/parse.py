import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys; sys.path.insert(0, ROOT + '/analysis'); from support import support  # Zakros tablets fix
import json, collections, aegean
W = {w['word'] for w in json.load(open('out/words.json'))}
PRE = ['A', 'I', 'JA', 'U']
SUF = ['JA', 'TE', 'NA', 'RA', 'ME', 'RE', 'TI', 'SE', 'TA', 'RO', 'NE', 'MI', 'JE', 'TU', 'RI']
fam = collections.defaultdict(set)
for w in W:
    s = w.split('-')
    for i in (0, 1):
        for j in (0, 1):
            if len(s) - i - j < 2: continue
            if i and s[0] not in PRE: continue
            if j and s[-1] not in SUF: continue
            stem = '-'.join(s[i:len(s) - j])
            if stem in W or (i or j):
                fam[stem].add(w)
fams = {k: v for k, v in fam.items() if len(v) >= 3 and k in W}
print(len(fams), 'stems attested bare and with 2+ affixed forms')
for k, v in sorted(fams.items(), key=lambda kv: -len(kv[1]))[:20]: print(' ', k, '->', sorted(v))
# position of -JA words vs their bases on tablets: header (first word) vs entry (followed by a numeral)
docs = list(aegean.load('lineara'))
pos = collections.defaultdict(collections.Counter)
for d in docs:
    if support(d) not in ('Tablet', 'Lames (short thin tablet)'): continue
    t = d.tokens; first = next((x.text for x in t if x.kind.value == 'word'), None)
    for i, x in enumerate(t):
        if x.kind.value != 'word' or len(x.signs) < 2: continue
        role = 'header' if x.text == first else ('entry' if i + 1 < len(t) and t[i+1].kind.value == 'numeral' else 'other')
        cls = 'ends -JA' if x.signs[-1] == 'JA' else 'other words'
        pos[cls][role] += 1
for k, v in pos.items():
    n = sum(v.values()); print(k, dict(v), 'header share %.0f%%' % (100 * v['header'] / n))
# objects: -JA words on religious vs administrative
obj = collections.defaultdict(collections.Counter)
for d in docs:
    grp = 'religious' if support(d) in ('Stone vessel', 'Metal object', 'Stone object') else 'tablets' if support(d) in ('Tablet', 'Lames (short thin tablet)') else 'other'
    for x in d.words:
        if len(x.signs) >= 2: obj[grp]['-JA' if x.signs[-1] == 'JA' else 'other'] += 1
for g, v in obj.items(): print(g, dict(v), '%.0f%% end in -JA' % (100 * v['-JA'] / sum(v.values())))
json.dump({k: sorted(v) for k, v in fams.items()}, open('out/families.json', 'w'), indent=1)
