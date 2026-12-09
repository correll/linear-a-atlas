"""Gate G3 scoping: the Cypriot syllabary corpus in pyaegean (IG XV 1: 180 inscriptions) holds two languages in one
syllabary — Greek (Marion, Kurion) and the undeciphered, non-Greek Eteocypriot (Amathus). A language measure that
calls Linear A 'not Greek' should call Marion/Kurion Greek and Amathus not Greek. Measure: share of word types whose
written form (consonant skeleton as the syllabary writes it, co/language_test.keys_of) matches a Greek lemma
(Dodson), against the same words with their syllables shuffled within the corpus (1,000 shuffles). Linear B
(Knossos + Pylos) and Linear A for comparison, each cut to the same number of word types by random draws.
Writes data/cypriot_bed.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, sys, random, collections
sys.path.insert(0, ROOT + "/analysis/co")
import aegean, language_test as LT
I = LT.greek_index()
def clean(w):
    w = w.rstrip(".").lower()
    return w if re.fullmatch(r"[a-z₂₃]+(-[a-z₂₃]+)+", w) and ".." not in w else None
def types(corpus, keep):
    T = set()
    for d in aegean.load(corpus):
        if not keep(d): continue
        for t in d.tokens:
            if t.kind.value == "word":
                w = clean(t.text)
                if w: T.add(w)
    return sorted(T)
DROP_FINAL = False
def forms(w):
    """Cypriot spelling writes a word-final consonant with a dead e-vowel (-se, -ne, -re); Linear B leaves it out.
    With DROP_FINAL the word is also tried without such a final syllable, as Linear B would spell it."""
    F = [w]
    if DROP_FINAL and re.search(r"-(se|ne|re|ke)$", w): F.append(w.rsplit("-", 1)[0])
    return F
def rate(W):
    return sum(1 for w in W if any(k in I for f in forms(w) for k in LT.keys_of(f))) / max(len(W), 1)
def shuffled(W, rng):
    syl = [s for w in W for s in w.split("-")]; rng.shuffle(syl); out = []; i = 0
    for w in W:
        n = len(w.split("-")); out.append("-".join(syl[i:i + n])); i += n
    return out
if __name__ == "__main__":
    import builtins
    C = {"Greek Cypriot (Marion, Kurion)": types("cypriot", lambda d: d.meta.site in ("Marion", "Kurion")),
         "Eteocypriot (Amathus)": types("cypriot", lambda d: d.meta.site == "Amathus"),
         "Linear B (Knossos, Pylos)": types("damos", lambda d: d.id[:2] in ("KN", "PY")),
         "Linear A": types("lineara", lambda d: True)}
    n = min(len(W) for W in C.values()); out = dict(word_types_per_draw=n, corpora={})
    for drop in (False, True):
      globals()['DROP_FINAL'] = drop; rng = random.Random(1)
      for name, W in C.items():
        if drop and "ypriot" not in name: continue
        name = name + (" (final -se/-ne/-re/-ke also dropped)" if drop else "")
        draws = [rng.sample(W, n) for _ in range(50)] if len(W) > n else [W]
        obs = sum(rate(D) for D in draws) / len(draws)
        null = [rate(shuffled(rng.choice(draws), rng)) for _ in range(1000)]
        nm = sum(null) / len(null); p = sum(x >= obs for x in null) / len(null)
        out["corpora"][name] = dict(word_types=len(W), match_rate=round(obs, 3), shuffled=round(nm, 3), ratio=round(obs / nm, 2) if nm else None, p=round(p, 4))
        print(f"{name:32s} types {len(W):5d}  match {obs:.3f}  shuffled {nm:.3f}  ratio {obs / nm if nm else 0:.2f}  p {p:.4f}")
    json.dump(out, open(ROOT + "/data/cypriot_bed.json", "w"), indent=1, ensure_ascii=False)
