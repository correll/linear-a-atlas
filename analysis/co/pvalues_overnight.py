"""Ledger of the pre-registered tests run overnight 9-10 Dec 2026 (Plans P13-P20; numbers copied from their data files,
see CLAUDE.md), with Benjamini-Hochberg (5%) across them. Kept apart from data/pvalues.json, which is built from the
site's findings (analysis/pvalues_build.py) - none of these is a site finding until the owner decides. Exploratory and
post hoc results are listed but not corrected. Writes data/pvalues_overnight.json."""
import json
T = [  # (id, label, p, kind)  kind: test (pre-registered direction) | exploratory
 ("T1", "P13 list size recurs for PY An (gate)", 1.0, "test"), ("T2", "P13 name overlap PY An > random (gate)", 0.9997, "test"),
 ("I1", "P14 image themes predict site genre mix", 0.70, "test"), ("I4", "P14 HT Villa vs Casa genre mix", 0.026, "test"),
 ("I5py", "P14 findspot genre prior, Pylos (permutation)", 0.0001, "test"), ("I5kn", "P14 findspot genre prior, Knossos (permutation)", 0.0001, "test"),
 ("I7py", "P14 names cluster by findspot, Pylos", 0.0232, "test"), ("I7kn", "P14 names cluster by findspot, Knossos", 0.0001, "test"), ("I7ht", "P14 names cluster by findspot, HT tablets", 0.1626, "test"),
 ("I9", "P14 talent sign at copper-ingot sites", 0.111, "test"), ("I11", "P14 acrophony, Linear A combined", 0.05, "test"),
 ("I12a", "P14 goat logogram at goat-image sites", 0.389, "test"), ("I12b", "P14 vessel logograms at stone-vessel sites", 0.762, "test"),
 ("G6", "P15 word classes: joint vs slot (hand key)", 0.0367, "test"), ("G6w", "P15 genre factor on inferred genres, wide key (post hoc fix)", 0.018, "exploratory"),
 ("G18", "P15 name/non-name vs published categories", 0.1738, "test"), ("G18x", "P15 same, unambiguous categories (post hoc)", 0.0268, "exploratory"),
 ("G23a", "P15 non-names rarer on people lists (retracted model)", 0.0001, "exploratory"), ("G23b", "P15 non-names more on totalled accounts (retracted model)", 0.981, "exploratory"),
 ("H1py", "P16 room spread persons < terms, Pylos", 0.5239, "test"), ("H1kn", "P16 room spread persons < terms, Knossos", 0.9765, "test"),
 ("H2", "P16 genre-concentrated words hold fewer persons", 0.959, "test"),
 ("K1py", "P17 scribe genre prior, Pylos (permutation)", 0.0001, "test"), ("K1kn", "P17 scribe genre prior, Knossos (permutation)", 0.0001, "test"),
 ("K2", "P17 HT scribe predicts genre beyond findspot", 0.0685, "test"), ("K3", "P17 people-list hands write KU-RO documents", 0.9149, "test"),
 ("L1py", "P18 hand spread persons < terms, Pylos (predicted direction)", 0.9976, "test"), ("L1kn", "P18 hand spread persons < terms, Knossos (predicted direction)", 0.9578, "test"),
 ("L3", "P18 HT names more hand-spread (evidence store, label_p 0.8)", 0.7506, "test"),
 ("N1py", "P20 same-genre scribes share vocabulary, Pylos", 0.243, "test"), ("N1kn", "P20 same-genre scribes share vocabulary, Knossos", 0.0003, "test"), ("N1ht", "P20 same, HT", 0.3648, "test"),
 ("T5", "P13 festival lists more equal (gate)", 0.1888, "test"),
]
rows = sorted([dict(id=i, label=l, p=p) for i, l, p, k in T if k == "test"], key=lambda r: r["p"]); m = len(rows)
for j, r in enumerate(rows, 1): r["bh_threshold"] = round(0.05 * j / m, 5)
k = max([j for j, r in enumerate(rows, 1) if r["p"] <= r["bh_threshold"]] or [0])
for j, r in enumerate(rows, 1): r["survives_bh"] = j <= k
out = dict(n=m, survive=k, tests=rows, exploratory=[dict(id=i, label=l, p=p) for i, l, p, kk in T if kk == "exploratory"])
print(m, "tests;", k, "survive:", [r["id"] for r in rows if r["survives_bh"]]); json.dump(out, open("data/pvalues_overnight.json", "w"), indent=1)
