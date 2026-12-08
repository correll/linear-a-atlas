"""Proposed meanings of Linear A words in the literature: a quoted gloss (‘…’, “…”, '…', "…") within a
short window after the word. Keeps the gloss (a few words) and the citing work; no passages."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, os, collections
W = json.load(open(ROOT + '/data/words.json'))
L = {r['id']: r for r in json.load(open(ROOT + '/data/literature.json'))}
words = [w['word'].replace('₂','2').replace('₃','3') for w in W if '-' in w['word'] and '*' not in w['word']]
T = {f[:-4]: re.sub(r'([a-zA-Z])- (?=[a-zA-Z]{1,3}\b)', r'\1-', re.sub(r'\s+', ' ', open('texts/' + f, errors='ignore').read())).replace('₂','2').replace('₃','3') for f in os.listdir('texts')}
Q = re.compile(r'^[^.;]{0,40}?(?:means?|meaning|=|“|‘|"|\'|\(|as|perhaps|probably|i\.e\.)\s*[“‘"\']([A-Za-z][A-Za-z ,/\-]{1,50}?)[”’"\']')
out = collections.defaultdict(list)
for wid, t in T.items():
    if wid not in L: continue
    for w in words:
        pat = re.compile(r'(?<![A-Za-z\-])(?:' + re.escape(w) + '|' + re.escape(w.lower()) + r')(?![A-Za-z\-])')
        for m in pat.finditer(t):
            g = Q.match(t[m.end(): m.end() + 110])
            if g:
                gl = g.group(1).strip(' ,')
                if len(gl) > 1 and not re.fullmatch(r'[A-Z\-]+', gl):
                    out[w].append(dict(gloss=gl, work=wid))
res = {}
for w, lst in out.items():
    c = collections.defaultdict(set)
    for x in lst: c[x['gloss'].lower()].add(x['work'])
    res[w] = sorted([dict(gloss=g, works=sorted(v), refs=sorted({(L[v_]['authors'][0].split()[-1] if L[v_]['authors'] else '?') + ' ' + str(L[v_]['year']) for v_ in v})) for g, v in c.items()], key=lambda x: -len(x['works']))
json.dump(res, open(ROOT + '/data/word_glosses.json', 'w'), ensure_ascii=False, indent=0)
print(len(res), 'words with proposed glosses')
for w in ['KU-RO', 'KI-RO', 'PO-TO-KU-RO', 'SA-RA₂', 'KU-NI-SU', 'A-SA-SA-RA-ME', 'JA-SA-SA-RA-ME', 'DA-ME', 'PA-I-TO', 'A-DU', 'KA-PA', 'I-PI-NA-MA', 'SI-RU-TE', 'U-NA-KA-NA-SI', 'A-TA-I-*301-WA-JA']:
    if w in res: print(w, [(x['gloss'], len(x['works'])) for x in res[w][:6]])
