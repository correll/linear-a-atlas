"""Big-picture next step: word-final e as an ending. For word types ending in -ME, -TE, -RE, -SE, -NE (and the other
e-syllables pooled), where do they stand: on offering objects (formula and votive texts) or in the accounts, and with
which kind in the evidence store (person/name, place, transaction, religious)? Each ending is compared with all word
types by shuffling endings among types (10,000). Writes data/e_endings.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections
import aegean
L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
votive = collections.Counter(); admin = collections.Counter()
for d in aegean.load("lineara"):
    nonadmin = re.search(r"[A-Z]Z[a-g]", d.id) is not None
    for t in d.tokens:
        if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text):
            (votive if nonadmin else admin)[t.text] += 1
W = sorted(set(votive) | set(admin))
end = {w: w.split("-")[-1] for w in W}
ENDS = ["ME", "TE", "RE", "SE", "NE", "DE", "JE", "KE", "PE", "QE", "WE", "ZE"]
grp = {w: (end[w] if end[w] in ("ME", "TE", "RE", "SE", "NE") else "other e" if re.fullmatch(r"[A-Z]*E", end[w]) else "not e") for w in W}
def stats(g):
    S = collections.defaultdict(lambda: [0, 0, collections.Counter()])
    for w in W:
        s = S[g[w]]; s[0] += 1; s[1] += votive[w] > 0 and admin[w] == 0
        e = L.get(w)
        if e and float(e["label_p"]) >= .5: s[2][e["label"]] += 1
    return S
obs = stats(grp); rng = random.Random(1); keys = list(grp.values()); N = 10000
nullv = collections.defaultdict(list)
for _ in range(N):
    rng.shuffle(keys); S = stats(dict(zip(W, keys)))
    for k in obs: nullv[k].append(S[k][1] / max(S[k][0], 1))
out = {}
for k, (n, v, kinds) in obs.items():
    sh = v / n; nl = nullv[k]
    out[k] = dict(word_types=n, votive_only_share=round(sh, 3), chance=round(sum(nl) / len(nl), 3), p_more_votive=round(sum(x >= sh for x in nl) / N, 4), p_less_votive=round(sum(x <= sh for x in nl) / N, 4), kinds=dict(kinds),
                  examples=[w for w in W if grp[w] == k][:12])
    print(f"{k:8s} types {n:4d} votive-only {sh:.2f} chance {out[k]['chance']:.2f} p+ {out[k]['p_more_votive']:.4f} p- {out[k]['p_less_votive']:.4f} kinds {dict(kinds)}")
json.dump(out, open(ROOT + "/data/e_endings.json", "w"), indent=1, ensure_ascii=False)
