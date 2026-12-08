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
PNA_LANGS = ["Akkadian", "West Semitic", "Aramaic", "Phoenician", "Arabian", "Egyptian", "Anatolian", "Elamite", "Iranian", "Hurro-Urartian"]
def pna_names():
    """Neo-Assyrian prosopography network (Jauhiainen & Alstola 2022, Zenodo 6220409, CC BY-SA 3.0; languages as
    given by PNA). One transcription for every language: h is the velar fricative (k), aleph and long marks dropped."""
    out = collections.defaultdict(set)
    for r in csv.DictReader(open("/home/claude/dl/names/pna/Networks/NodeList.csv", encoding="utf-8"), delimiter=";"):
        n = re.sub(r"_\d+$", "", r["Label"]); n = re.sub(r"\(.*?\)", "", n).split(" or ")[0].strip()
        if "[" in n or "..." in n or r["NameLanguage"] not in PNA_LANGS: continue
        s = "".join(c for c in unicodedata.normalize("NFD", n.lower()) if unicodedata.category(c) != "Mn")
        sca = "".join({"h": "K", "q": "K"}.get(c, CUNE.get(c, c.upper() if c.isalpha() and c.isascii() else "")) for c in s)
        if len(sca) >= 3: out[r["NameLanguage"]].add(sca)
    return {k: [render(x) for x in sorted(v)] for k, v in out.items()}
def ranking(target, refs, n, N, rng):
    """how often each reference set is closest to the target, all sets resampled to n"""
    first = collections.Counter(); D = collections.defaultdict(list)
    for _ in range(N):
        T = profile([target[j] for j in rng.integers(0, len(target), n)])
        d = {k: dist(T, profile([v[j] for j in rng.integers(0, len(v), n)])) for k, v in refs.items()}
        first[min(d, key=d.get)] += 1
        for k in d: D[k].append(d[k])
    return {k: dict(first=round(first[k] / N, 3), median=round(float(np.median(D[k])), 3)) for k in sorted(refs, key=lambda k: np.median(D[k]))}
if __name__ == "__main__" and os.environ.get("NAMES_PNA"):
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000; n = int(os.environ.get("NAMES_N", "40"))
    rng = np.random.default_rng(11)
    P = pna_names(); P = {k: v for k, v in P.items() if len(v) >= n}
    refs = dict(P); refs["Hittite-archive names"] = hittite_names(); refs["Linear B persons, Pylos"] = vocab_syl(aegean_names("damos", "PY"))
    print({k: len(v) for k, v in refs.items()})
    out = {"sizes": {k: len(v) for k, v in refs.items()}, "n": n, "draws": N}
    # power check: half of each reference set as the probe; is the other half of the same set closest?
    power = {}
    for k, v in refs.items():
        idx = rng.permutation(len(v)); probe = [v[j] for j in idx[:len(v) // 2]]
        R = dict(refs); R[k] = [v[j] for j in idx[len(v) // 2:]]
        rk = ranking(probe, R, n, N // 5, rng); power[k] = rk[k]["first"]
        print(f"power {k:24s} own other half closest in {rk[k]['first']:.2f}")
    out["power_own_half_closest"] = power
    for lab, tgt in [("Linear A persons", vocab_syl(la_names())), ("Linear B persons, Knossos", vocab_syl(aegean_names("damos", "KN")))]:
        R = {k: v for k, v in refs.items()}
        rk = ranking(tgt, R, n, N, rng); out[lab] = rk
        print(lab); [print(f"   {k:24s} closest {v['first']:.3f}  median {v['median']:.3f}") for k, v in rk.items()]
    json.dump(out, open(os.path.join(ROOT, "data/name_profiles_pna%s.json" % ("_ou" if g["MERGE_OU"] else "")), "w"), indent=1, ensure_ascii=False)
    sys.exit()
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
