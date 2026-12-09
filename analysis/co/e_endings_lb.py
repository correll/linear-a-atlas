"""Linear B control for the Linear A e-ending lead (co/e_endings.py): in Greek, do e-final words lean to the
religious tablets the way -TE leans to the Linear A offering texts? Religious tablets: KN Fp, Fs, Gg, Fh (offerings
to deities and sanctuaries), PY Fr, Fn, Tn, Un 219, Un 718. Share of word types found only on those, by final
syllable vowel group (-e syllables pooled and -de, -ne, -re, -te separately), against endings shuffled among types
(10,000). In Greek the datives of consonant stems end in -e (po-se-da-o-ne 'to Poseidon', di-we 'to Zeus', ma-te-re
'to the Mother'), so a lean here would show what such a pattern can mean. Writes data/e_endings_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, random, collections
import aegean
REL = re.compile(r"^(KN (Fp|Fs|Gg|Fh)|PY (Fr|Fn|Tn)|PY Un (219|718))\b")
rel = collections.Counter(); oth = collections.Counter()
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    for t in d.tokens:
        if t.kind.value == "word" and re.fullmatch(r"[a-z0-9*]+(-[a-z0-9*]+)+", t.text):
            (rel if REL.match(d.id) else oth)[t.text] += 1
W = sorted(set(rel) | set(oth)); last = {w: w.split("-")[-1] for w in W}
def g(w):
    e = last[w]
    if e in ("de", "ne", "re", "te", "me", "se"): return "-" + e
    return "other e" if e.endswith("e") else "not e"
grp = {w: g(w) for w in W}
def share(gr):
    S = collections.defaultdict(lambda: [0, 0])
    for w in W: S[gr[w]][0] += 1; S[gr[w]][1] += rel[w] > 0 and oth[w] == 0
    return S
obs = share(grp); rng = random.Random(1); keys = list(grp.values()); N = 10000; nul = collections.defaultdict(list)
for _ in range(N):
    rng.shuffle(keys); S = share(dict(zip(W, keys)))
    for k in obs: nul[k].append(S[k][1] / max(S[k][0], 1))
out = {}
for k, (n, r) in sorted(obs.items()):
    sh = r / n; nl = nul[k]
    out[k] = dict(word_types=n, religious_only_share=round(sh, 3), chance=round(sum(nl) / N, 3), p_more=round(sum(x >= sh for x in nl) / N, 4),
                  examples=[w for w in W if grp[w] == k and rel[w] and not oth[w]][:10])
    print(f"{k:8s} types {n:5d} religious-only {sh:.3f} chance {out[k]['chance']:.3f} p {out[k]['p_more']:.4f} {out[k]['examples'][:6]}")
json.dump(out, open(ROOT + "/data/e_endings_lb.json", "w"), indent=1, ensure_ascii=False)
