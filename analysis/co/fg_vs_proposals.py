"""Plan P15 G18: external check of the Linear A word-class layer (co/fg_anchor_la.py) against published proposals
(data/proposals_verdicts.json: one category per proposed word). Published categories are reduced to NAME (person,
place) vs NON-NAME (everything else); the model's classes likewise (person, place vs transaction). Anchor words are left
out (they were given to the model). Agreement rate against a null that shuffles the model's labels among the compared
words within document-count strata (1, 2, 3, 4, 5+), 10,000 shuffles. Also the list the owner asked for: non-name words
with model probability >= 0.9 on 3+ documents, with the published category where one exists. Writes
data/fg_vs_proposals.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections
F = json.load(open(ROOT + "/data/fg_anchor_la.json")); W = F["words"]; ANC = set(F["anchor_words"])
P = {}
for r in json.load(open(ROOT + "/data/proposals_verdicts.json"))["rows"]:
    P.setdefault(r["word"], collections.Counter())[r["cat"].split(":")[0]] += 1
pub = {w: c.most_common(1)[0][0] for w, c in P.items()}
NAME = {"person", "place", "name", "toponym", "anthroponym"}
pairs = [(w, pub[w] in NAME, W[w]["cls"] in ("person", "place"), min(W[w]["documents"], 5)) for w in pub if w in W and w not in ANC]
obs = sum(a == b for _, a, b, _ in pairs); st = collections.defaultdict(list)
for i, p in enumerate(pairs): st[p[3]].append(i)
rng = random.Random(9); ge = 0; tot = 0
for _ in range(10000):
    lab = [b for _, _, b, _ in pairs]
    for idx in st.values():
        L = [lab[i] for i in idx]; rng.shuffle(L)
        for i, l in zip(idx, L): lab[i] = l
    s = sum(p[1] == l for p, l in zip(pairs, lab)); tot += s; ge += s >= obs
conf = collections.Counter((("pub name" if a else "pub non-name"), ("model name" if b else "model non-name")) for _, a, b, _ in pairs)
# exploratory (chosen after the main test): only unambiguous published categories (person, place vs goods, total,
# transaction, formula); 'heading', 'recipient' and 'untestable' left out because they can be names or terms
KEEP = {"person", "place", "goods", "total", "transaction", "formula"}
p2 = [p for p in pairs if pub[p[0]] in KEEP]; obs2 = sum(a == b for _, a, b, _ in p2); st2 = collections.defaultdict(list)
for i, p in enumerate(p2): st2[p[3]].append(i)
ge2 = tot2 = 0; rng2 = random.Random(9)
for _ in range(10000):
    lab = [b for _, _, b, _ in p2]
    for idx in st2.values():
        L = [lab[i] for i in idx]; rng2.shuffle(L)
        for i, l in zip(idx, L): lab[i] = l
    s2 = sum(p[1] == l for p, l in zip(p2, lab)); tot2 += s2; ge2 += s2 >= obs2
exploratory = dict(compared=len(p2), agree_rate=round(obs2 / len(p2), 3), null_mean_rate=round(tot2 / 10000 / len(p2), 3), p=round((ge2 + 1) / 10001, 4), note="post hoc restriction to unambiguous published categories")
top = [dict(word=w, p=r["p"], documents=r["documents"], sites=r["sites"], published=pub.get(w)) for w, r in W.items() if r["cls"] == "transaction" and r["p"] >= 0.9 and r["documents"] >= 3]
out = dict(exploratory_unambiguous=None, compared=len(pairs), agree=obs, agree_rate=round(obs / len(pairs), 3), null_mean_rate=round(tot / 10000 / len(pairs), 3), p=round((ge + 1) / 10001, 4),
           confusion={f"{a} / {b}": n for (a, b), n in conf.items()}, published_categories=dict(collections.Counter(pub[w] for w, *_ in pairs).most_common()),
           confident_non_names_placeholder=None, confident_non_names=sorted(top, key=lambda r: (-r["documents"], -r["p"])))
out["exploratory_unambiguous"] = exploratory; out.pop("confident_non_names_placeholder")
print(json.dumps({k: v for k, v in out.items() if k != "confident_non_names"}, indent=1)); print(len(top), [(r["word"], r["documents"], r["published"]) for r in out["confident_non_names"][:30]])
json.dump(out, open(ROOT + "/data/fg_vs_proposals.json", "w"), indent=1, ensure_ascii=False)
