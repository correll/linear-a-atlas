#!/usr/bin/env python3
"""What does a new Linear A find confirm, contradict or unlock?

Usage:
    python check_find.py find.json            # one find
    python check_find.py finds.json --md out.md   # a list of finds, report to a file

A find is JSON like:
    {"id": "NEW 1", "site": "Zakros", "object": "Tablet",
     "text": "KU-PA3-NU 1 SA-MA-RO 1 | KU-RO 2",
     "seals": ["CMS II.7 45"],                 # optional: seal identities of impressions
     "disc_signs": [["02", "12", "13"]],        # optional: sign groups in Phaistos Disc numbering
     "disc_mapping": {"19": "DA", "23": "NA"}}  # optional: a proposed disc-to-Linear A mapping to score

Text conventions: words are hyphenated syllables (PA3 or PA₃ both work); numerals are digits;
fractions are J E F B D K (or JE); '|' is a word divider; anything else in capitals
without hyphens is read as a logogram or single sign.

Needs only the Python standard library and the data files in ./data.
"""
import json, math, re, sys, random, statistics, collections
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
FACTS = json.load(open(HERE / "facts.json"))
WORDS = {w["word"]: w for w in json.load(open(DATA / "words.json"))}
INS = json.load(open(DATA / "inscriptions.json"))
SITES = {s["site"]: s for s in json.load(open(DATA / "sites.json"))}
SEALS = json.load(open(DATA / "seals.json"))
DISC = json.load(open(DATA / "disc_text.json"))
PLACES = {**{k: (v["lat"], v["lon"]) for k, v in SITES.items() if v.get("lat") is not None},
          "Sybrita": (35.255, 24.637), "Sklavokambos": (35.256, 24.952)}

SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
FRAC = {"J": Fr(1, 2), "E": Fr(1, 4), "F": Fr(1, 8), "JE": Fr(3, 4)}
UNCERTAIN_FRAC = {"B": [Fr(1, 5), Fr(1, 3)], "D": [Fr(1, 6), Fr(1, 5)], "K": [Fr(1, 10), Fr(1, 16)]}
LOGOS = {l for d in INS for l in d["logograms"].split()}
TOTALS = ("KU-RO", "PO-TO-KU-RO")


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return round(6371 * 2 * math.asin(math.sqrt(h)))


def norm(tok):
    if "-" in tok:
        return "-".join(re.sub(r"([A-Z])(\d)$", lambda m: m.group(1) + m.group(2).translate(SUB), s) for s in tok.split("-"))
    return tok


def tokenize(text):
    out = []
    for raw in text.replace("|", " | ").split():
        t = norm(raw.upper())
        if t == "|":
            out.append(("sep", t))
        elif t.isdigit():
            out.append(("num", Fr(int(t))))
        elif t in FRAC or t in UNCERTAIN_FRAC:
            out.append(("frac", t))
        elif "-" in t:
            out.append(("word", t))
        else:
            out.append(("logo", t))
    return out


def numbers(tokens):
    """Merge numerals with following fractions. Returns list of (kind, text, value, uncertain_symbols)."""
    ent = []
    for k, v in tokens:
        if k == "num":
            ent.append(["n", str(v), v, []])
        elif k == "frac":
            val = FRAC.get(v, UNCERTAIN_FRAC.get(v, [None])[0])
            unc = [v] if v in UNCERTAIN_FRAC else []
            if ent and ent[-1][0] == "n":
                ent[-1][1] += " " + v; ent[-1][2] += val; ent[-1][3] += unc
            else:
                ent.append(["n", v, val, unc])
        else:
            ent.append([k, v, None, []])
    return ent


# ---------------------------------------------------------------- checks
def check_arithmetic(tokens):
    res = []
    ent = numbers(tokens)
    last = -1
    for i, (k, t, v, unc) in enumerate(ent):
        if k == "word" and t in TOTALS and i + 1 < len(ent) and ent[i + 1][0] == "n":
            total, prev = ent[i + 1], [e for e in ent[last + 1:i] if e[0] == "n"]
            last = i + 1
            s, hit = Fr(0), 0
            for n, e in enumerate(reversed(prev), 1):
                s += e[2]
                if n >= 2 and s == total[2]:
                    hit = n; break
            fact = "F-KURO" if t == "KU-RO" else "F-POTOKURO"
            uncs = sorted({u for e in prev[-hit:] + [total] for u in e[3]}) if hit else []
            if hit and uncs and all(balances(prev[-hit:], total, u, alt) for u in uncs for alt in UNCERTAIN_FRAC[u][1:]):
                uncs = []  # the uncertain fraction cancels out: says nothing about its value
            if hit and not uncs:
                res.append(("confirms", fact, f"{t} {total[1]} = sum of the last {hit} entries"))
            elif hit and uncs:
                res.append(("unlocks", "F-" + uncs[0], f"{t} {total[1]} balances only if {', '.join(uncs)} has its working value: evidence to settle that fraction"))
            else:
                alt = try_alternatives(prev, total)
                if alt:
                    res.append(("unlocks", "F-" + alt[0], f"{t} {total[1]} balances if {alt[0]} = {alt[1]} instead of the working value"))
                else:
                    res.append(("open", fact, f"{t} {total[1]} does not balance against the entries before it ({', '.join(e[1] for e in prev[-6:])})"))
    return res


def balances(entries, total, sym, alt):
    base = UNCERTAIN_FRAC[sym][0]
    adj = lambda e: e[2] + e[3].count(sym) * (alt - base)
    return sum((adj(e) for e in entries), Fr(0)) == adj(total)


def try_alternatives(prev, total):
    for sym, vals in UNCERTAIN_FRAC.items():
        if not any(sym in e[3] for e in prev + [total]):
            continue
        for alt in vals[1:]:
            adj = lambda e: e[2] + e[3].count(sym) * (alt - vals[0])
            s = Fr(0)
            for n, e in enumerate(reversed(prev), 1):
                s += adj(e)
                if n >= 2 and s == adj(total):
                    return sym, str(alt)
    return None


def check_vocabulary(tokens, site):
    res = []
    words = [t for k, t in tokens if k == "word"]
    lib = set(next(f for f in FACTS["facts"] if f["id"] == "F-LIBATION")["words"])
    for w in dict.fromkeys(words):
        known = WORDS.get(w)
        if w in FACTS["toponyms"]:
            place = FACTS["toponyms"][w]
            d = km(PLACES[site], PLACES[place]) if place and site in PLACES and place in PLACES else None
            tag = "confirms" if d is not None and d <= 40 else "new"
            res.append((tag, "F-LBVAL", f"{w} reads as the Linear B place name for {place or 'an unlocated place'}" + (f"; the find is {d} km from it" if d is not None else "")))
        if w in lib:
            res.append(("confirms", "F-LIBATION", f"{w} belongs to the libation formula" + (f" (now at {len(known['sites'].split(';')) + (site not in known['sites'])} sites)" if known else "")))
        if not known:
            res.append(("new", "vocab", f"{w} is not in the corpus: a new word"))
            continue
        where = known["sites"]
        if site and site not in where:
            res.append(("unlocks", "F-LOCAL", f"{w} was only known from {where}: first attestation at {site}, a new link between sites"))
        if known["n_docs"] == 1:
            res.append(("unlocks", "context", f"{w} was a one-off ({known['docs']}): a second context to compare"))
    return res


def check_context(tokens):
    res = []
    for i, (k, t) in enumerate(tokens):
        if k == "word" and t == "KI-RO":
            res.append(("unlocks", "F-KIRO", "KI-RO in a new context: check whether the following list is outstanding amounts"))
        if k == "logo" and t.split("+")[0] in ("GRA", "VIN", "OLE", "OLIV", "CYP", "VIR", "CAP") and i and tokens[i - 1][0] == "word":
            res.append(("new", "F-LOGO", f"{tokens[i-1][1]} stands before {t}: a word tied to a commodity"))
    return res


def check_seals(find):
    res = []
    for s in find.get("seals", []):
        key = re.sub(r"\s+|^CMS", "", re.sub(r"\s+", "", s).upper())
        hits = [r for r in SEALS if key and any(key == re.sub(r"^CMS", "", re.sub(r"\s+", "", part).upper())
                                               for part in r["cms"].split("=")) or (key and key in re.sub(r"\s+", "", r["cms"]).upper())]
        if hits:
            for r in hits:
                fact = "F-RO-SEAL" if r["seal"] == "S6" else "F-SEALS"
                new_site = find.get("site") and find["site"] not in r["sites"]
                res.append(("unlocks" if new_site else "confirms", fact,
                            f"Seal {s} = {r['seal']} ({r['motif']}), already at {r['sites']}" + (f"; {find['site']} joins this chain" if new_site else "")))
                if r["signs"]:
                    signs = {t for k, t in tokenize(find.get("text", "")) if k in ("logo", "word")}
                    same = signs & set(r["signs"].split())
                    if same:
                        res.append(("confirms", "F-RO-SEAL", f"Same seal and same countermark {', '.join(same)} as {r['inscribed']}: shared practice across sites"))
                    elif signs:
                        res.append(("contradicts", "F-RO-SEAL", f"Same seal but a different countermark ({', '.join(signs)}) than {r['inscribed']} ({r['signs']})"))
        else:
            res.append(("new", "F-SEALS", f"Seal {s} not yet in the seal table: add it and check CMS for matches"))
    return res


def check_disc(find):
    res = []
    groups = ["-".join(g for g in w if g not in ("46", "??")) for side in ("side_a", "side_b") for w in DISC[side]]
    for g in find.get("disc_signs", []):
        seq = "-".join(g)
        hits = [i for i, w in enumerate(groups) if seq in w]
        res.append(("unlocks", "F-DISC-NOTLA",
                    f"Disc-script signs {seq} on a second object" + (f"; the sequence also occurs in {len(hits)} disc groups" if hits else "")
                    + ": the first independent text in the disc script would allow internal analysis"))
    if find.get("disc_mapping"):
        sys.path.insert(0, str(HERE))
        from disc_test import test
        r = test(find["disc_mapping"], list(WORDS))
        verdict = "beats" if r["p_value"] < 0.05 else "does not beat"
        res.append(("confirms" if r["p_value"] < 0.05 else "open", "F-DISC-VALUES",
                    f"Proposed mapping: {r['hits']} of {r['pairs_tested']} disc sign pairs read as Linear A pairs; random mappings give {r['null_mean']} (p = {r['p_value']}); it {verdict} chance"))
    return res


def check(find):
    tokens = tokenize(find.get("text", ""))
    site = find.get("site")
    out = []
    out += check_arithmetic(tokens)
    out += check_vocabulary(tokens, site)
    out += check_context(tokens)
    out += check_seals(find)
    out += check_disc(find)
    signs = [s for k, t in tokens if k == "word" for s in t.split("-")]
    inv = {s for w in WORDS for s in w.split("-")}
    for s in dict.fromkeys(signs):
        if s not in inv:
            out.append(("new", "signs", f"Sign {s} does not occur inside any known word"))
    return out


ORDER = ["contradicts", "confirms", "unlocks", "new", "open"]
TITLES = {"contradicts": "Contradicts a listed fact", "confirms": "Confirms", "unlocks": "Unlocks or strengthens",
          "new": "New information", "open": "Open / no verdict"}


def report(find, results):
    tier = {f["id"]: f["tier"] for f in FACTS["facts"]}
    lines = [f"## {find.get('id', 'New find')} ({find.get('site', 'site unknown')}, {find.get('object', 'object unknown')})", "",
             f"Text: `{find.get('text', '')}`", ""]
    if not results:
        lines.append("Nothing in this find bears on the listed facts.")
    for kind in ORDER:
        rows = [r for r in results if r[0] == kind]
        if rows:
            lines.append(f"**{TITLES[kind]}**")
            for _, fact, msg in rows:
                t = f" [{fact}, {tier[fact]}]" if fact in tier else ""
                lines.append(f"- {msg}{t}")
            lines.append("")
    return "\n".join(lines)


def main(argv):
    if len(argv) < 2:
        print(__doc__); return 1
    finds = json.load(open(argv[1]))
    finds = finds if isinstance(finds, list) else [finds]
    md = "\n\n".join(report(f, check(f)) for f in finds)
    if "--md" in argv:
        Path(argv[argv.index("--md") + 1]).write_text(md + "\n")
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
