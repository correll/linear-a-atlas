"""Plan S7 (pre-registered 10:42Z): Linear A words standing directly before a VIR-type logogram, by ligature (VIR+KA,
VIR+*313a/b/c, VIR+*307, VIR+[?]). Statistic: number of (word, ligature) pairs seen on 2+ documents; null: ligature labels
shuffled among the VIR entries (10,000). Report counts and the entries. Writes data/s7_vir_ligatures_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections, sys
sys.path.insert(0, ROOT + "/analysis/co"); from corpus_corrections import load_lineara
E = []
for d in load_lineara():
    T = [x for x in d.tokens if x.kind.value != "separator"]
    for i, x in enumerate(T[:-1]):
        if x.kind.value == "word" and T[i + 1].kind.value == "logogram" and T[i + 1].text.startswith("VIR"):
            nx = " ".join(t.text for t in T[i + 2:i + 4]); E.append((d.id, x.text, T[i + 1].text, nx))
def stat(labels):
    docs = collections.defaultdict(set)
    for (doc, w, _, _), l in zip(E, labels): docs[(w, l)].add(doc)
    return sum(len(v) >= 2 for v in docs.values())
L = [e[2] for e in E]; obs = stat(L); rng = random.Random(7); ge = 0
for _ in range(10000):
    s = L[:]; rng.shuffle(s); ge += stat(s) >= obs
out = dict(entries=len(E), by_ligature=dict(collections.Counter(L)), repeated_word_ligature_pairs=obs, p=round((ge + 1) / 10001, 4), entries_list=E)
print(json.dumps({k: v for k, v in out.items() if k != "entries_list"})); [print(e) for e in E]
json.dump(out, open(ROOT + "/data/s7_vir_ligatures_la.json", "w"), indent=1, ensure_ascii=False)
