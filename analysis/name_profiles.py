"""Meaning search, step 13: sound profiles of personal names. Names are Linear A's largest word class and name lists
are compiled the same way in every language (attested names, not stems), so they avoid the list-compilation
artefacts of step 12. Name sets:
  Linear A persons: words in runs of 'word 1' lists (name_endings.lists) plus words the combined kind model
    calls persons (data/combined_kinds.json);
  Linear B persons, Pylos and Knossos separately, from the same list rule (Pylos names are mostly Greek; Knossos
    keeps many Minoan names);
  Hittite-archive names: the Names_in_texts list of BONUS_SCRIBA (DigitalPasts, CC BY-SA 3.0; from Laroche's
    Noms des Hittites and its updates): Hittite, Luwian, Hurrian and other names of the Hittite world, kept outside
    the repository (/home/claude/dl/names).
Profiles and distances as in profile_match.py (Jensen-Shannon over vowels, consonant classes, final vowel, length,
vowel-initial). Every set is resampled to the size of the smaller of the two sets compared, 1,000 times.
Writes data/name_profiles.json."""
import sys, os, csv, re, json, random, collections, unicodedata
import numpy as np
g = {"__name__": "lib", "__file__": os.path.join(os.path.dirname(os.path.abspath(__file__)), "profile_match.py")}
exec(open(g["__file__"]).read(), g)
profile, dist, render, la_syl, vocab_syl = g["profile"], g["dist"], g["render"], g["la_syl"], g["vocab_syl"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from name_endings import lists
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def syl_ok(w): return all(la_syl(x) for x in w)
def tup(w): return tuple(x.upper().replace("2", "₂").replace("3", "₃") for x in w.split("-"))
def aegean_names(corpus, pref):
    names, _ = lists(corpus, pref)
    return sorted({tup(w) for w in names if syl_ok(tup(w))})
def la_names():
    n, _ = lists("lineara")
    S = {tup(w) for w in n}
    lex = json.load(open(os.path.join(ROOT, "data/combined_kinds.json")))["lexicon"]
    S |= {tup(w) for w, k in lex.items() if k == "person"}
    return sorted(w for w in S if len(w) >= 2 and syl_ok(w))
CUNE = {"š": "S", "ḫ": "K", "ṣ": "S", "ṭ": "T", "z": "S", "ž": "S", "j": "J", "y": "J", "w": "W"}
def hittite_names():
    out = []
    for row in csv.reader(open("/home/claude/dl/names/BONUS_SCRIBA/Names_in_texts.csv", encoding="utf-8-sig")):
        if len(row) < 3 or not row[2].strip(): continue
        n = re.sub(r"\(.*?\)", "", row[2]).strip()
        if re.search(r"[A-Z]{2}|\d|\?|\[|/", n): continue          # logograms, numbers, doubtful readings
        s = "".join(c for c in unicodedata.normalize("NFD", n.lower()) if unicodedata.category(c) != "Mn" or c == "̌")
        s = unicodedata.normalize("NFC", s)
        sca = "".join(CUNE.get(c, c.upper() if c.isalpha() and c.isascii() else "") for c in s)
        if len(sca) >= 3: out.append(render(sca))
    return out
if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    sets = {"Linear A persons": vocab_syl(la_names()),
            "Linear B persons, Pylos": vocab_syl(aegean_names("damos", "PY")),
            "Linear B persons, Knossos": vocab_syl(aegean_names("damos", "KN")),
            "Hittite-archive names": hittite_names()}
    for k, v in sets.items(): print(f"{k:28s} {len(v)}")
    rng = np.random.default_rng(3); res = {}; keys = list(sets)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            n = min(len(sets[a]), len(sets[b])); ds = []
            for _ in range(N):
                A = [sets[a][j] for j in rng.integers(0, len(sets[a]), n)]; B = [sets[b][j] for j in rng.integers(0, len(sets[b]), n)]
                ds.append(dist(profile(A), profile(B)))
            # self-distance baseline: two resamples of the same set
            res[f"{a} | {b}"] = dict(size=n, median=round(float(np.median(ds)), 4), q05=round(float(np.quantile(ds, .05)), 4), q95=round(float(np.quantile(ds, .95)), 4))
            print(f"{a:28s} vs {b:28s} n={n:4d}  {np.median(ds):.3f} [{np.quantile(ds, .05):.3f}, {np.quantile(ds, .95):.3f}]")
    for a in keys:
        n = len(sets[a]) // 2; ds = []
        for _ in range(N):
            idx = rng.permutation(len(sets[a])); A = [sets[a][j] for j in idx[:n]]; B = [sets[a][j] for j in idx[n:2 * n]]
            ds.append(dist(profile(A), profile(B)))
        res[f"{a} | itself (split halves)"] = dict(size=n, median=round(float(np.median(ds)), 4))
        print(f"{a:28s} split halves n={n}: {np.median(ds):.3f}")
    res["vowels"] = {k: [round(x, 3) for x in profile(v)[0]] for k, v in sets.items()}
    res["final_vowel"] = {k: [round(x, 3) for x in profile(v)[2]] for k, v in sets.items()}
    print(json.dumps(res["vowels"])); print(json.dumps(res["final_vowel"]))
    json.dump(dict(draws=N, sizes={k: len(v) for k, v in sets.items()}, distances=res), open(os.path.join(ROOT, "data/name_profiles.json"), "w"), indent=1, ensure_ascii=False)
