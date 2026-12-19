"""Checks paper/paper.tex against the data files. (1) numbers.tex is what make_numbers.py writes now; (2) every macro
the text uses exists and every number typed directly into the text is on the list below with its source; (3) the
statements made in words (names, verdicts, 'no shuffle reaches', 'gain on the wide key only') agree with the data."""
import json, os, re, subprocess, sys
P = os.path.dirname(os.path.abspath(__file__)); ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(P)
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
T = open(P + "/paper.tex").read(); N = open(P + "/numbers.tex").read()
if os.path.exists(P + "/section_replay.tex"): T = T.replace("\\input{section_replay.tex}", open(P + "/section_replay.tex").read())
macros = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*?)\}%", N)); checks = {}
r = subprocess.run([sys.executable, P + "/make_numbers.py", "--check"], capture_output=True, text=True, env=dict(os.environ, ATLAS_ROOT=ROOT))
checks["numbers.tex is current"] = " 0 differ" in r.stdout
body = T[T.index("\\begin{abstract}"):T.index("\\begin{thebibliography}")]
own = set(re.findall(r"\\newcommand\{\\(\w+)\}", T))
used = set(re.findall(r"\\([A-Za-z]+)", body)); data_like = {u for u in used if u in macros}
LATEX = set("begin end section subsection label ref cite caption textbf emph texttt la lb todo input item small normalsize scriptsize footnotesize centering includegraphics linewidth toprule midrule bottomrule node draw usetikzlibrary noindent maketitle url quad qquad sum log lambda eta phi mid propto rho rightarrow mathrm bigl bigr tikzpicture textsc textit c ast normalsize chi S P kappa pm times".split())
checks["every macro is defined"] = not [u for u in used if u not in macros and u not in LATEX and u not in own and len(u) > 3 and u[0].islower() and any(ch.isupper() for ch in u)]
checks["every number macro is used"] = True   # informational below
unused = sorted(set(macros) - used)
# numbers typed directly into the text, each with its reason
ALLOW = {"1751": "name of nodule HT Wa 1751", "2009": "name of roundel KH Wc 2009", "1800": "date", "1450": "date", "80": "label threshold of the ledger / language_test key", "50": "ledger band", "0.5": "chance, two classes", "0.2": "chance, five classes", "0.20": "chance, five classes",
         "0.33": "chance, three classes", "10,000": "permutation draws", "30": "share of meanings hidden (meaning_anneal hide)", "20": "language_test key", "40": "language_test key",
         "95": "interval level", "88": "tablet HT 88", "1985": "year GORILA was completed", "27": "pass rule of Z357", "89": "tablet HT 89", "100": "", "4": "ledger: (1-h)/4"}
txt = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", "", body, flags=re.S); txt = re.sub(r"\\(ref|label|cite|input|includegraphics|url|texttt)(\[[^\]]*\])?\{[^}]*\}", "", txt)
txt = re.sub(r"p\{[\d.]+cm\}|Section~[\d.]+|Fig\.~\\ref|\$_\d\$", "", txt)
if os.path.exists(ROOT + "/data/z309_result.json"):
    for _r in J("z309_result")["rows"][:2]: ALLOW.update({re.sub(r"\D", "", _r["id"]): "Z309 leading document", f"{_r['bits']:.1f}": "Z309", str(_r["word_tokens"]): "Z309"})
if os.path.exists(ROOT + "/data/z310_result.json"):
    _z = J("z338_z310_result"); checks["update on Linear B: verdict words match"] = (("UPDATE-P1-FAILS" in T) == (not _z["P1"])) and _z["P2"] and all(_z["sites"][k]["two_plus"]["ci"][1] < 0 for k in ("KN", "PY"))
if os.path.exists(ROOT + "/data/z311_result.json"):
    _z = J("z338_z311_result"); checks["tempered update: verdict words match"] = _z["P1"] and _z["P2"] and (("TEMPER-P3-FAILS" in T) == (not _z["P3"])) and _z["rho_fitted_at"]["KN"] == _z["rho_fitted_at"]["PY"]
if os.path.exists(ROOT + "/data/z325b_result.json"):
    _a = J("z325b_result")["arms"]; checks["clue pairs: verdict words match"] = _a["usage + unit list (no list vote)"]["verdict"] == "CALIBRATED" and _a["usage + list + unit list"]["verdict"] == "CALIBRATED" and (("PAIRS-UL-UNDERPOWERED" in T) == (_a["usage + list (no unit list)"]["verdict"] == "UNDERPOWERED"))
if os.path.exists(ROOT + "/data/z314_result.json"):
    _l = J("z314_result")["linear_a"]; checks["hand and findspot votes: verdict words match"] = (("CTXVOTE-LA-FAILS" in T) == (not _l["hand"]["holds"] and not _l["findspot"]["holds"])) and all(J("z323_result")["passes"].values()) and max(v for f in _l.values() for v in f["bin_rates_used"].values()) <= .2 and "hand vote" not in J("evidence")["summary"]["by_factor"]
    _v = J("z315_result")["verdict"]; checks["power of the Linear A vote negative: verdict word matches"] = ("POWER-MIXED" in T) == (set(_v.values()) == {"MIXED"})
    _t = J("z316_all_targets"); checks["list and unit-list rate transfer: verdict words match"] = (("LISTRATE-TRANSFERS" in T) == all(abs(v["gap"]) <= 0.10 for v in _t["list_transfer"].values())) and (("UNITRATE-DIFFERS" in T) == (abs(_t["unit_list_gap_person_or_title"]) > 0.20))
    checks["no text hidden behind a comment marker"] = not [l for l in T.split("\n") if (lambda m: m and re.search(r"[A-Z0-9]+-[A-Z0-9-]+", m.group(1)) and re.search(r"[a-z]", re.sub(r"[A-Z0-9]+(-[A-Z0-9]+)+", "", m.group(1))))(re.search(r"(?<!\\)%(.*)$", l))]
    checks["usage rate transfer: verdict word matches"] = ("USERATE-TRANSFERS" in T) == (J("z325b_result")["linear_a_mix"]["verdict"] == "TRANSFERS" and J("z325b_result")["same_mix"]["verdict"] == "TRANSFERS")
    checks["entry-slot rate transfer: verdict word matches"] = ("SLOTRATE-PARTLY" in T) == (J("z317_result")["verdict"] == "PARTLY")
ALLOW["0.8"] = "label threshold (80%)"
_srcs = open(ROOT + "/analysis/add_artifact.py").read() + open(ROOT + "/analysis/co/z334.py").read(); assert ".005" in _srcs; ALLOW["0.005"] = "smallest change of a probability that counts as a move (add_artifact.py, z334.py)"
assert "at least 0.75" in json.load(open(ROOT + "/data/z312_key.json"))["pass_rule"] and "at least 0.75" in json.load(open(ROOT + "/data/z329_key.json"))["rule"] and "at least 0.80" in json.load(open(ROOT + "/data/z331_key.json"))["rule"]; ALLOW["75"] = "pass line for combinations of clues (z312_key, z322_key, z329_key)"; ALLOW["0.7"] = "share of the votes, edge of a range"; ALLOW["0.9"] = "share of the votes, edge of a range"
_sg = open(ROOT + "/analysis/net/specialisation.py").read(); assert r'("livestock", r"\*2[123][FM]?|AU' in _sg and r'("vessels", r"\*4(0\d|1[0-8])' in _sg; ALLOW.update({k: "Linear A signs counted as livestock or vessels (net/specialisation.py)" for k in ("21", "22", "23", "400", "418")})
ALLOW["0.05"] = "level above which the text calls a p value open"
ALLOW["0.70"] = "pass line for the ranking of persons, written in CLAUDE.md, plan P24, S4, in the commit of its result"
assert "0.1" in json.dumps(json.load(open(ROOT + "/data/z181_key.json"))); ALLOW["0.10"] = "margin over the simple rule set in data/z181_key.json"
typed = [m for m in re.findall(r"(?<![\w.{\\])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?![\w}])", txt) if m not in ALLOW and not (m.isdigit() and int(m) <= 12)]
checks["no untraced typed number"] = not typed
H = J("artifact_updates/HT88"); d = H["documents"][0]
names = {"da-ta-re": "DA-TA-RE", "ka-ju": "KA-JU", "ku-pa$_3$-pa$_3$": "KU-PA₃-PA₃", "sa-ma-ro": "SA-MA-RO", "pa-ja-re": "PA-JA-RE"}
checks["HT 88: the five names"] = sorted(names.values()) == sorted(H["newly_at_80"]) and all("\\la{" + k + "}" in T for k in names)
same = {w["word"]: (w["before"], w["after"]) for w in d["words"]}
checks["HT 88: KU-RO, KI-RO, A-DU unmoved"] = all(same[w][0] and same[w][0]["p"] == same[w][1]["p"] for w in ("KU-RO", "KI-RO", "A-DU"))
checks["HT 88: round trip exact"] = H.get("round_trip_exact") is True
import collections
sys.path.insert(0, ROOT + "/analysis/co"); import corpus_corrections
ht = next(x for x in corpus_corrections.load_lineara() if x.id == "HT88"); tk = [(t.text, t.kind.value) for t in ht.tokens]; i = [a for a, _ in tk].index("KI-RO"); j = [a for a, _ in tk].index("KU-RO")
ent = [tk[k][0] for k in range(i, j) if tk[k][1] == "word" and tk[k][0] != "KI-RO" and k + 1 < len(tk) and tk[k + 1] == ("1", "numeral")]
checks["HT 88: six names with 1 each, KU-RO 6"] = len(ent) == 6 and tk[j + 1][0] == "6"
E = J("evidence")["ledger"]; checks["KU-PA3-NU is a person at 80%+"] = E["KU-PA₃-NU"]["label"] == "person" and E["KU-PA₃-NU"]["label_p"] >= .8
pp = list(J("z338_result")["hands_shuffled"].values()) + list(J("z339_result")["findspot"].values()); checks["no shuffle reaches the hand and findspot gains"] = len(pp) == 4 and all(v["reach"] == 0 for v in pp) and J("z339_result")["draws"] == 10000
_s3 = J("section32_check"); checks["thinned archives: verdict word follows from the intervals"] = ("THINNED-GAIN-HOLDS" in T) == all(v["gain_95"][0] > 0 for v in _s3["A"].values())
_sk = {k: v["against"][v["best_single"]]["balanced_95"][0] > 0 for k, v in _s3["B"].items()}; checks["channels of evidence: gain on the wide key only"] = ("CHANNEL-GAIN-WIDE-KEY-ONLY" in T) == (_sk["wide key"] and not _sk["hand-made key"]) and round(_s3["B"]["wide key"]["words"]) == J("channel_ablation")["linear_b_5fold"]["words"]
checks["30% hidden in the meaning search"] = J("z341_result")["settings"]["HIDE"] == "0.3"
checks["finds only on offering objects"] = all("offering" in str(r["value"]) for r in J("evidence")["rows"] if r["factor"] == "findspot")
a = J("fg_anchor_la_nolen"); checks["Linear A has one place anchor"] = a["anchors"]["place"] == 1 and "administrative documents have one." in T
z = J("z233_result")["arms"]
def _left_out():   # goods signs of Linear A tablets that the project glosses (co/annotate.py) but the list of goods does not class
    import ast as _ast, aegean as _ae
    ns = dict(re=re); exec(_sg[_sg.index("COARSE = ["):_sg.index("def tab_kind")], ns); t = open(ROOT + "/analysis/co/annotate.py").read(); i = t.index("GOODS = {"); gl = _ast.literal_eval(t[i + 8:t.index("}", i) + 1])
    return {x.text.split("+")[0] for d in _ae.load("lineara") if re.match(r"^[A-Z]+\d", d.id) for x in d.tokens if ns["is_good"](x) and not ns["coarse"](x.text) and (x.text in gl or x.text.split("+")[0] in gl)}
checks["hands and goods: every glossed goods sign is counted, but for hides and the wool sign"] = _left_out() <= {"HIDE", "*560", "*559", "MA"}
def _knossos_matches():   # the rules of Section 3.6 as printed, from the two corpora and the key
    import aegean as _ae; sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD as _h; from lb_gold_series import SERIES_GOLD as _s
    wide = {k.upper(): v for k, v in {**_s, **_h}.items()}; hand = {k.upper(): v for k, v in _h.items()}; pl = {w for w, v in wide.items() if v in ("place", "ethnic")}; plain = re.compile(r"[A-Z]*?[AEIOU]$"); voc = {"KN": set(), "PY": set()}
    for d in _ae.load("damos"):
        if d.id.split()[0] in voc: voc[d.id.split()[0]] |= {w.text.upper() for w in d.words if not re.search(r"[\[\]?]", w.text)}
    la = {w.text.upper() for d in _ae.load("lineara") for w in d.words}; la = {w for w in la if w.count("-") >= 2 and all(plain.match(x) for x in w.split("-"))}; kn = voc["KN"] - pl
    def near(w): return any(x in kn for x in [w[:-1] + v for v in "AEIOU" if v != w[-1]] + [w + "-JO", w + "-JA"] + ([w[2:]] if w.startswith("A-") and w.count("-") >= 3 else []))
    nm = {r["word"] for r in J("evidence")["rows"] if r["factor"] == "name match"}; ex = {w for w in la if w in kn}; lo = {w for w in la - ex - voc["KN"] if near(w)}
    a = [wide[w] for w in kn if w in wide and w.count("-") >= 2]; b = [hand[w] for w in hand if w in voc["KN"] | voc["PY"]]; sh = lambda v, k: round(sum(x in k for x in v) / len(v), 4)
    return [len(la), len(ex), len(lo), len(nm & ex), len(nm & lo), len(nm - ex - lo), sh(a, ("person", "title")), sh(b, ("person", "title")), sh(a, ("person",)), sh(b, ("person",))]
_z1 = J("z351_result"); _lm = J("lexicon_matches")
checks["name matches at Knossos recomputed from the corpora by the printed rules"] = _knossos_matches() == [_z1["linear_a_words"], _z1["groups"]["exact"]["matches"], _z1["groups"]["looser"]["matches"], 4, _lm["name_matches"] - len(_lm["words"]) - 4, len(_lm["words"]), _z1["person_share_of_knossos_key_words"], _z1["person_share_of_hand_key"], _z1["without_titles"]["person_share_of_knossos_key_words"], _z1["without_titles"]["person_share_of_hand_key"]]
def _kinds():   # Section 3.1 from the records, by the definitions printed in Materials and methods
    import aegean as _ae; tr = dict(A=0, V=0, C=1, D=1, E=2, F=3, G=4, J=5, K=6, L=7); O = [(5, "AES AUR"), (7, "TELA LANA *146"), (6, 0), (1, "OVIS CAP SUS BOS"), (4, "AROM CYP PYC KO SA ME"), (3, "OLE NI VIN OLIV FAR"), (2, "GRA HORD"), (0, "VIR MUL")]; R = []; C_ = collections.Counter
    for d in _ae.load("damos"):
        m = re.match(r"(KN|PY) ([A-Z][a-z]?)", d.id); T = [t for t in d.tokens if t.kind.value != "separator"]
        if not m or not any(t.kind.value in ("logogram", "word") for t in T): continue
        L = {re.split(r"[+:;]", t.text.upper())[0] for t in T if t.kind.value == "logogram"}; run = best = 0
        for a, b in zip(T, T[1:]):
            if a.kind.value == "word": run = run + 1 if b.kind.value == "numeral" and b.text == "1" else 0; best = max(best, run)
        c = next((k for k, v in O if (any(re.match(r"\*2\d\d", x) or x.endswith("VAS") for x in L) if v == 0 else L & set(v.split()))), 0 if best >= 3 else 9); f = re.match(r"(?:PY|KN),?\s*([^—\-]+)", d.meta.findspot or "")
        R.append((m[1], c, 8 if m[2] in ("Fp", "Fr", "Tn") else tr.get(m[2][0], 9), f and f[1].strip().rstrip(","), d.meta.scribe))
    out = []
    for col in (3, 4):
        for s in ("PY", "KN"):
            Q = [r for r in R if r[0] == s and r[col]]; B, U = collections.defaultdict(C_), collections.defaultdict(C_); [(B[r[1]].update([r[2]]), U[r[1], r[col]].update([r[2]])) for r in Q]; h = [0, 0]
            for r in Q:
                x, y = B[r[1]].copy(), U[r[1], r[col]].copy(); x[r[2]] -= 1; y[r[2]] -= 1; p = max(x, key=x.get); q = max(y, key=y.get) if sum(y.values()) >= 3 else p; h[0] += p == r[2]; h[1] += q == r[2]
            out += [f"{100 * v / len(Q):.1f}" for v in h]
    return out
checks["document kinds recomputed from the records by the printed rule"] = _kinds() == [re.search(r"\\newcommand\{\\" + k + r"\}\{(.*?)\}", open(ROOT + "/paper/numbers.tex").read())[1] for k in ("findPyBase", "findPyWith", "findKnBase", "findKnWith", "handPyBase", "handPyWith", "handKnBase", "handKnWith")]
_r6 = J("z364_result"); checks["stronger reader of the signs: verdict word matches"] = ("STRONGER-READER-HOLDS" in T) == all(_r6["predictions"].values())
_r7 = J("z365_result"); _c7 = _r7["arms"]["Linear A's mix"]; _x7 = _c7["cells"].values(); _U7 = {r["word"] for r in J("evidence")["rows"] if r["factor"] == "unit list"}; _l7 = collections.Counter((("in" if r["word"] in _U7 else "out") + " | " + r["value"], r["rate_used"]) for r in J("evidence")["rows"] if r["factor"] == "list" and r["kind"] == "person")
checks["list votes for 'person': cells from the ledger, means and verdict recomputed"] = {(k, v["stated"]): v["linear_a_rows"] for k, v in _c7["cells"].items()} == dict(_l7) and abs(sum(v["linear_a_rows"] * v["right"] for v in _x7) / sum(v["linear_a_rows"] for v in _x7) - _c7["right"]) < 2e-4 and abs(sum(v["linear_a_rows"] * v["stated"] for v in _x7) / sum(v["linear_a_rows"] for v in _x7) - _r7["stated"]) < 2e-4 and ("LIST-PERSON-OVERSTATED" in T) == (_c7["right_95"][1] < _r7["stated"])
_r8 = J("z366_result"); _s8 = J("z366_shifts"); checks["usage rate by class: verdict word, rates of the shifts and labels agree"] = ("USAGE-RATE-BY-CLASS" in T) == any(v["verdict"] in ("OVERSTATED", "UNDERSTATED") for v in _r8["by_class"].values()) and all(abs(_s8["as measured"][k]["right"] - v["right"]) < 2e-4 and abs(_s8["as measured"][k]["stated"] - v["stated"]) < 2e-4 for k, v in _r8["by_class"].items()) and {r["classes"]["person"]["shift"] for r in J("z366_ledger")["runs"].values()} == {v["person"]["shift"] for v in _s8.values()}
_r9, _r10 = J("z367_result"), J("z368_result"); checks["clues as likelihoods: verdict words follow from the intervals"] = ("LIKELIHOOD-FORM-BELOW-THE-LINE" in T) == (_r9["arms"]["explicit prior"]["minus_ledger_five_95"][1] < 0 and _r9["arms"]["explicit prior"]["right_80"] < .8) and ("LIKELIHOOD-COMBINATION-POOLED-ONLY" in T) == all(_r10[p + ": all clues minus strongest"]["pooled classes, two or more clues"]["ci95"][1] < 0 < _r10[p + ": all clues minus strongest"]["five classes, two or more clues"]["ci95"][1] for p in ("explicit prior", "flat prior")) and all(abs(_r10["arms"][p + " | all clues"][m] - _r10["arms"][p + " | strongest clue"][m] - _r10[p + ": all clues minus strongest"][n]["difference"]) < 2e-4 for p in ("explicit prior", "flat prior") for m, n in (("log_loss_five_two_clues", "five classes, two or more clues"), ("log_loss_pooled_two_clues", "pooled classes, two or more clues")))
_r11 = J("z369_result"); checks["entry opening: verdict word follows from the intervals"] = ("ENTRY-OPENING-FAILS" in T) == (_r11["A"]["explicit prior, five classes"]["ci95"][1] >= 0 and any(_r11["at_80"][a]["difference_95"][0] <= 0 for a in ("ledger form | stored rates", "ledger form | -")))
_kk = J("z370_result")["sites"]; _ok = {k: v["gain_95"][0] > 0 and v["p"] < .05 for k, v in _kk.items()}; checks["gain from document kinds: verdict follows from intervals and shuffles"] = ("KINDS-GAIN-HOLDS-LENGTH-MATTERS" in T) == (all(v for k, v in _ok.items() if k.endswith("with length")) and _ok["wide key | Pylos | without length"] and not any(_ok[k] for k in ("wide key | Knossos | without length", "hand-made key | Pylos | without length", "hand-made key | Knossos | without length"))) and all(v["p"] < 2e-4 for k, v in _kk.items() if k.endswith("with length"))
_um = J("z371_result"); checks["one more tablet: sum falls and mean rises on both keys, at both sites, with and without word length"] = ("SUM-FALLS-MEAN-RISES-BOTH-KEYS" in T) == (len(_um["cells"]) == 8 and all(c["summed"]["change_95"][1] < 0 < c["averaged"]["change_95"][0] for c in _um["cells"].values())) and all(_um["cells"][f"hand-made key | {s} | with length"]["averaged"]["change"] < _um["cells"][f"wide key | {s} | with length"]["averaged"]["change"] for s in ("Pylos", "Knossos"))
_wc = J("z372_result")["cells"]; checks["word classes at Linear A's size: hand-made key below the line, wide key above"] = ("CLASSES-HAND-KEY-BELOW-THE-LINE" in T) == (_wc["hand-made key | 1"]["told_from_chance"] < .8 <= _wc["wide key | 1"]["told_from_chance"]) and abs(_wc["hand-made key | 1"]["told_from_chance"] - .5) < .1
checks["lexicon matches: verdict word in the text"] = "LEXICON-MATCHES-ASSUMED" in T
def _seal_agreement(P):   # the rule of Materials and methods, "Agreement", counted pair by pair
    import itertools as _it; n = {True: [0, 0], False: [0, 0]}
    for (a, h), (b, g) in _it.combinations(P, 2): n[a == b][0] += h == g; n[a == b][1] += 1
    s_, d_ = (n[k][0] / n[k][1] for k in (True, False)); return (s_ - d_) / (1 - d_)
_ob = J("objects"); _ks = J("khania_seals")["objects"]; _ss = J("scribe_seal"); _pk = [(_ks[o["id"]]["seal"], o["scribe"], o["object"]) for o in _ob if o["site"] == "Khania" and o.get("scribe") and _ks.get(o["id"], {}).get("seal")]
checks["seal and hand recomputed from the records by the printed rule"] = all(abs(x - y) < 6e-4 for x, y in ((_seal_agreement([(o["seal"], o["scribe"]) for o in _ob if o["site"] == "Haghia Triada" and o["object"] == "Nodule" and o.get("seal") and o.get("scribe")]), _ss["Haghia Triada"]["kappa"]), (_seal_agreement([x[:2] for x in _pk]), _ss["Khania"]["kappa"]), (_seal_agreement([x[:2] for x in _pk if x[2] == "Roundel"]), _ss["Khania"]["roundels_only"]["kappa"])))
checks["hands and goods: samples at the Haghia Triada value only on tablets with one class"] = all(a["at_or_below_haghia_triada"] == 0 for k in ("sets", "mixed") for a in J("z347_result")["comparisons"][k]["archives"].values()) and all(a["at_or_below_haghia_triada"] == 0 for a in J("goods_by_hand")["archives"].values()) and "none in any other line" in T
checks["departments: none of the Mycenaean kind, a weak tie shown"] = J("goods_by_hand")["no_departments"] and ("HT-WEAK-TIE" in T) == J("goods_by_hand")["tie_shown"]
if os.path.exists(ROOT + "/data/z309_result.json") and "\\repDocs" in T:
    z = J("z309_result"); say = lambda ok, yes, no: (yes in T) if ok else (no in T)
    checks["flat prior: verdict word matches"] = ("PRIOR-UNDECIDED" in T) == (J("z328_result")["verdict"] == "UNDECIDED")
    checks["people count with list vote: verdict word matches"] = ("PEOPLE-LIST-FAILS" in T) == (J("z329_result")["arms"]["with list vote"]["verdict"] == "FAILS")
    checks["frequency clue: verdict word matches"] = ("FREQUENCY-LEAVES" in T) == (J("z330_result")["frequency"]["verdict"] == "LEAVES")
    checks["whole ledger: verdict word matches"] = ("WHOLE-LEDGER-FAILS" in T) == (J("z331_result")["arms"]["stored"]["verdict"] == "FAILS")
    checks["tempering: verdict word matches"] = ("TEMPERING-FAILS" in T) == (J("z332_result")["adopted_form"] is None)
    checks["pulled rates: verdict word matches"] = ("SHRINK-FAILS" in T) == (J("z333_result")["verdict"] == "FAILS"); _a4 = J("z334_result")["arms"]["stored"]
    checks["second form on Linear A: verdict word matches"] = ("LABELS-ROBUST-TO-FORM" in T) == (J("z382_result")["verdict"] == "ROBUST")
    checks["moves in the report: verdict word matches"] = ("NEW-CLUE-LEDGER-RATES-ONLY" in T) == (J("z381_result")["verdict_new_clue"] == "WITH THE RATES OF THE LEDGER ONLY")
    checks["tablet added on Linear B: verdict words match"] = ("ADD-DOC-PASSES" in T) == (_a4["verdict"] == "PASSES") and ("ADD-ELSEWHERE-UNDECIDED" in T) == (_a4["elsewhere"]["five_classes"]["ci95"][0] < 0 < _a4["elsewhere"]["five_classes"]["ci95"][1])
    _n5 = J("z351_result"); checks["name matches: verdict word matches, and the ledger uses the measured rates"] = ("NAME-MATCH-HALF-CHANCE" in T) == (_n5["verdict"]["looser"] == "ASSUMED RATE TOO HIGH") and {r["word"] for r in J("evidence")["rows"] if r["factor"] == "name match"} >= {w for v in _n5["anchors"].values() for w in v} and not any(r["factor"] == "anchor" and r["kind"] == "person" for r in J("evidence")["rows"])
    _l6, _c6 = J("list_calibration"), J("list_calibration_certain"); _s3 = J("z353_result"); checks["list and usage rates are those with uncertain known words"] = _l6["Linear B, 42 known neighbours (30 draws)"] != _c6["Linear B, 42 known neighbours (30 draws)"] and all(abs(r["hit_rate"] - 1 / (1 + 2.718281828459045 ** -(_s3["a"] + _s3["b"] * r["value"]))) < 6e-4 for r in J("evidence")["rows"] if r["factor"] == "usage")
    _c5 = {k: v["verdict"] for k, v in J("z335_result")["clues"].items()}; checks["gate inside the ledger: verdict words match"] = ("GATE-USAGE-LIST-PASS" in T) == (_c5["usage"] == _c5["list"] == "PASSES") and ("GATE-SINGLE-FAIL" in T) == (_c5["unit list"] == _c5["entry slot"] == _c5["people count"] == "LEAVES") and ("GATE-BLOCK-PASSES" in T) == (J("z336_result")["block_verdict"] == "PASSES")
    _qq = {k: v["after"]["value"] for k, v in J("artifact_updates/HT88")["questions"].items()}; _ss = J("scribe_seal"); checks["results recounted by the tool = stored results"] = abs(_qq["hands keep to their goods, Haghia Triada"] - J("goods_by_hand")["haghia_triada"]["kappa"]) < .001 and _qq["a seal goes with one hand, Haghia Triada"] == _ss["Haghia Triada"]["kappa"] and _qq["a seal goes with one hand, Khania"] == _ss["Khania"]["kappa"] and _qq["order of the offering formula"] == J("z373_result")["inversions"] and J("artifact_updates/HT88")["questions"]["order of the offering formula"]["after"]["n"] == J("z373_result")["texts"]
    checks["ranking of persons on Linear A: verdict word matches"] = ("RANK-LA-FAILS" in T) == (not J("pu_persons")["S5"]["all_known_bottom_half"])
    checks["ledger as an order: verdict word matches"] = ("ORDER-HOLDS" in T) == (J("z337_result")["verdict"] == "HOLDS")
    checks["smooth usage rate: verdict word matches"] = ("SMOOTH-RATE-ADOPTED" in T) == (J("z353_result")["part_B"]["verdict"] == "ADOPTED"); _lb = J("z336_result")["labels_at_80"]["cross-fitted"]; checks["labels with and without the block: verdict word matches"] = ("BLOCK-LABELS-BETTER-WITHOUT" in T) == (_lb["usage and list"]["right"] >= .8 > _lb["all five clues"]["right"]); _z = J("z380_result")["verdicts"]; checks["position tables without the ties: verdict words match"] = ("KINDS-FROM-SIGNS-ALONE" in T) and ("TRANSFER-HANDKEY-SPLIT" in T) == (_z["hand_key"] == "SPLIT AS BEFORE") and _z["wide_key"] == "FAILS BOTH WAYS"
    checks["replay: verdict words match P1-P3"] = say(z["P1"], "REPLAY-P1-HOLDS", "REPLAY-P1-FAILS") and say(z["P2"], "REPLAY-P2-HOLDS", "REPLAY-P2-FAILS") and say(z["P3"], "REPLAY-P3-HOLDS", "REPLAY-P3-FAILS")
sys.path.insert(0, ROOT + "/analysis"); import ledger_dependents as LD; _fp, _st = LD.fingerprint(ROOT), J("ledger_stamp")   # a result left behind by a later ledger fails here
_nw = {w["word"]: w for d in J("artifact_updates/example_new_words")["documents"] for w in d["words"]}; checks["name match and unit run: verdict word matches"] = ("NAME-UNIT-UNDECIDED" in T) == (J("z355_result")["verdict"] == "UNDECIDED"); import re as _r; _kn = set(J("key_order")["rows"]); _zs = {_r.match(r"z\d+", z)[0] for z in _r.findall(r'"(z\d+\w*)"', open(ROOT + "/paper/make_numbers.py").read()) if os.path.exists(f"{ROOT}/data/{z}.json") and not z.endswith("_key")}; checks["order of keys and results: every test read here was checked"] = _zs <= _kn; checks["made-up record: one place anchor, one name match"] = ("tried on a made-up record" in T) and _nw["A-MI-NI-SO"]["after"]["label"] == "place" and _nw["KU-RU-ME-NI"]["after"]["factors"] == ["name match"]; checks["results computed on the ledger were reproduced on the present one"] = all(_fp[k] == _st[k] for k in ("ledger", "rows")); checks["Linear B tests of the ledger used its present rates"] = _fp["rates"] == _st["rates"]
_f = J("z342_result")["results"]; checks["findspot: verdict word matches"] = ("FINDSPOT-PY-FAILS" in T) == (_f["findspot PY"]["verdict"] != "PASS" == _f["findspot KN"]["verdict"])
checks["hands on long tablets: verdict word matches"] = ("LONG-TABLETS-HOLD" in T) == (set(J("z346_result")["verdict"].values()) == {"CONTRAST REMAINS"}); checks["no number opens a displayed formula"] = "$$" not in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "numbers.tex")).read(); checks["wrong attributions: tested on the stored Haghia Triada value"] = J("z348_result")["haghia_triada"] == J("goods_by_hand")["haghia_triada"]["kappa"]; checks["no single scribe: verdict word matches"] = ("NO-SINGLE-SCRIBE" in T) == (set(J("z350_result")["verdict"].values()) == {"HOLDS"}); checks["tool counts findspots as the stored test does"] = abs(J("artifact_updates/HT88")["questions"]["findspots keep to their goods, Haghia Triada"]["after"]["value"] - J("z349_result")["haghia_triada"]["sets"]["agreement"]) < .001; checks["places and goods: verdict word matches"] = ("PLACES-KNOSSOS-ONLY" in T) == (J("z349_result")["verdict"]["KN"] == "CONTRAST SHOWN" and J("z349_result")["one_place_left_out"]["PY"]["Room 23"] < .05); checks["wrong attributions: verdict word matches"] = ("ATTRIBUTION-NOT-EXCLUDED" in T) == (set(J("z348_result")["verdict"].values()) == {"NOT EXCLUDED"}); checks["hands and mixed lists: verdict word matches"] = ("MIXED-LISTS-HOLD" in T) == all(v == "CONTRAST REMAINS" for e in J("z347_result")["comparisons"].values() for v in e["verdict"].values()); checks["seals at Thebes: verdict word matches"] = ("SEAL-THEBES-NOT-SHOWN" in T) == (J("z345_result")["verdict"] == "NOT SHOWN"); checks["hand key: verdict words match"] = ("RANK-HANDKEY-FAILS" in T) == (not J("w2_pu_handkey")["S4_passes"]) and "TRANSFER-HANDKEY-SPLIT" in T; checks["Haghia Triada against shuffled hands: verdict word matches"] = ("HT-CHANCE-UNDECIDED" in T) == (J("z339_result")["ht"]["p"] >= .05)
checks["documents outside GORILA: verdict word matches"] = ("OUTSIDE-GORILA-HOLDS" in T) == all(J("z356_result")["predictions"].values()) and f'{J("z356_documents")["corpus_documents_with_text"]:,}' == __import__("re").search(r"newcommand\{\\nDocs\}\{(.*?)\}", open(ROOT + "/paper/numbers.tex").read())[1]
sys.path[:0] = [ROOT + "/analysis"]; import corpus_corrections as _cc; checks["typed form was tried on every document"] = J("artifact_text_format")["documents"] == len(_cc.load_lineara())
checks["control for the documents outside GORILA: verdict word matches"] = ("OUTSIDE-POORER-FAILS" in T) == (not J("z357_result")["predictions"]["P1_outside_bring_less"])
_kw = J("z358_result"); checks["known words left out: verdict words match, and the control run is the stored ledger"] = ("KNOWN-ONE-HOLDS" in T) == (_kw["P1"] == "HOLDS") and ("KNOWN-CLASS-FAILS" in T) == (_kw["P2"] == "FAILS") and ("KNOWN-GROUP-FAILS" in T) == (_kw["P3"] == "FAILS") and J("z358_parts/00")["ledger"] == {w: [x["label"], x["label_p"]] for w, x in J("evidence")["ledger"].items()}
_k1, _k2 = J("artifact_updates/known_not_PA-I-TO"), J("artifact_updates/known_KU-PA-RI"); _kz = next(r for r in _kw["single"] if r["run"] == "PA-I-TO"); checks["a known word withdrawn or entered again through the tool"] = set(_k1["no_longer_at_80"]) == {w for w, v in _kz["lost"].items() if v[1][1] < .8} and set(_k1["newly_at_80"]) == set(_kz["new"]) and _k2["known"] == {"KU-PA-RI": "place"} and _k2["words_moved"] == 0
_eo = J("evidence"); _lo = J("roles3")["labelled"]; _ow = {r["word"] for r in _eo["rows"] if r["factor"] == "findspot"}; _or = next(r["hit_rate"] for r in _eo["rows"] if r["factor"] == "findspot"); checks["object type: no word at 80% carries it, rate = five religious of nine"] = all(_eo["ledger"][w]["label_p"] < .8 for w in _ow) and sum(k == "religious" for k in _lo.values()) == 5 and abs(_or - 5 / 9) < 6e-4
checks["hand and findspot through the document kind: verdict word matches"] = ("CHAIN-FAILS" in T) == (set(J("z359b_result")["verdict"].values()) == {"FAILS"})
checks["hand and findspot without known kinds: verdict word matches"] = ("UNKNOWN-KINDS-FAIL" in T) == (set(J("z361_result")["verdict"].values()) == {"FAILS"}) and J("z360_result")["verdict"] == {"hand": "PASSES", "findspot": "FAILS"} and all(r["right_with"] < J("z361_result")["results"][k]["right_without"] for k, r in J("z360_result")["results"].items() if k == "hand KN") and all(r["right_without"] < J("z361_result")["results"][k]["right_without"] for k, r in J("z360_result")["results"].items()) and J("z360_result")["results"]["hand PY"]["right_with"] > J("z361_result")["results"]["hand PY"]["right_without"] and J("z359b_result")["hand"]["gains"]["H"]["logp"]["pooled"]["ci95"][0] > 0
_nk = J("z362_result"); checks["number of known kinds needed: twenty, as the text says"] = ("TWENTY-ENOUGH" in T) == (_nk["number_needed"] == 20) and not _nk["holds_at"]["10"] and _nk["results"]["A 20 PY"]["above_zero"] < .85
_z1 = J("z331_result")["arms"]; _pl = "log loss, pooled classes, words with two or more clues"; checks["combining the clues of a word: no gain on pooled classes, strongest clue alone above the line with other rates"] = ("COMBINATION-POOLED-OPEN" in T) == all(a[_pl]["ci95"][0] < 0 < a[_pl]["ci95"][1] for a in _z1.values()) and _z1["cross-fitted"]["strongest_clue_at_80"]["right"] >= .8 > _z1["stored"]["strongest_clue_at_80"]["right"]
checks["no Linear A person at 80% by the strongest clue alone"] = ("NO-PERSON-BY-ONE-CLUE" in T) == (J("strongest_clue")["linear_a"]["by_label"].get("person", 0) == 0) and J("strongest_clue")["linear_a"]["at_80_all_clues"] == sum(x["label_p"] >= .8 for x in J("evidence")["ledger"].values())
_q = J("clue_mix"); checks["share right for Linear A's mix of clues: interval contains the line, combinations as in the whole-ledger check"] = ("CLUE-MIX-OPEN" in T) == (_q["arms"]["stored"]["mix"]["ci95"][0] < .8 < _q["arms"]["stored"]["mix"]["ci95"][1]) and all(abs(x["right"] - J("z331_result")["arms"]["stored"]["by_clues"][f]["right"]) < .001 for f, x in _q["arms"]["stored"]["by_clues"].items() if "name match" not in f and x["key_words"])
# numbers written as words, or typed as digits up to 12, whose value comes from the data
_g8 = next((g for g in _kw["groups"] if g["run"] == "LATER"), None)
_lt = J("z316_all_targets")["list_transfer"]; _ut = J("z325b_result")["linear_a_mix"]["transfer"]; checks["list and usage rates carry 'within three points'"] = T.count("within three points") == 2 and max(abs(v["gap"]) for v in _lt.values()) < .035 and max(abs(v["stated"] - v["observed"]) for v in _ut.values()) < .035
_tj = {k: v for k, v in J("z201_tempered_logscore").items() if isinstance(v, dict) and isinstance(v.get("rho"), list)}; checks["tempered join ahead of the mean 'at two of three archives'"] = len(_tj) == 3 and sum(v["rho"][1] > v["mean"][1] for v in _tj.values()) == 2 and all(v["rho"][1] > v["sum"][1] for v in _tj.values())
_wr = J("z331_result")["arms"]["stored"]["wrong_at_80"]; _w5 = {}; [_w5.__setitem__(k.split(" ")[0], _w5.get(k.split(" ")[0], 0) + v) for k, v in _wr.items()]; checks["five words make up most wrong labels: so much (two forms), debt, new, old"] = set(sorted(_w5, key=lambda w: -_w5[w])[:5]) == {"to-so", "to-sa", "o-pe-ro", "ne-wo", "pa-ra-jo"}
checks["ten secure commodity signs"] = J("z165_shrinkage")["linear_a"]["n_goods"] == 10 and "\\robBest{} of 10 signs" in T
checks["known persons left out: 'all but one of them below 80%'"] = _g8 is not None and sum(v[1][1] >= .8 for v in _g8["lost"].values()) == 1
# the ledger computed again from its rows by the rule of Materials and methods alone
def _product(cs, votes):
    p = {c: 1 / len(cs) for c in cs}
    for k, h in votes: p = {c: v * (h if c == k else (1 - h) / (len(cs) - 1)) for c, v in p.items()}
    return {c: v / sum(p.values()) for c, v in p.items()}
_ev = J("evidence"); _rw = {}; [_rw.setdefault(r["word"], []).append(r) for r in _ev["rows"]]; _again = {}
for w in _ev["ledger"]:
    _f = [(r["kind"], r["rate_used"]) for r in _rw[w] if "rate_used" in r]; _a = _product(["person", "place", "transaction", "religious", "other"], _f); _b = _product(["name", "transaction", "religious", "other"], [("name" if r["kind"] in ("person", "place") else r["kind"], r["name_rate_used"]) for r in _rw[w] if "name_rate_used" in r])["name"]
    _k = max(_a, key=_a.get); _again[w] = (_k, _a[_k]) if _f and _a[_k] >= .8 else ("name", _b) if not _f or (_b >= .5 and _b >= _a[_k]) else (_k, _a[_k])
checks["the ledger computed again from its rows alone"] = all(_again[w][0] == x["label"] and abs(_again[w][1] - x["label_p"]) < .00051 for w, x in _ev["ledger"].items())
checks["the second round of list votes adds no row now"] = not any(r["factor"] == "list" and "second round" in str(r["value"]) for r in _ev["rows"]) and "in the present ledger this adds no row" in T
import glob as _gl; _r4 = [m for p in _gl.glob(ROOT + "/data/z309_parts/*.json") for m in json.load(open(p))["moved"] if m["why"] == "clue: list" and any("second round" in c for c in m["clues_lost"])]
checks["four persons on HT 85b lose a second-round vote in the replays"] = len(_r4) == int(macros["repMovesRest"]) and all("person (2 votes" in m["clues_lost"][0] and "1 vote" in m["clues_gained"][0] and m["after"]["label"] == "person" and m["after"]["p"] >= .8 for m in _r4) and {m["word"] for m in _r4} <= set(next(o for o in J("objects") if o["id"] == "HT85b")["words"].split())
_md = [(p.split("/")[-1][:-5], m) for p in _gl.glob(ROOT + "/data/z309_parts/*.json") for m in json.load(open(p))["moved"] if m["word"] == "MA-DI" and any(c.startswith("usage: transaction") for c in m["clues_gained"]) and any(c.startswith("list: person (3+ votes, mixed)") for c in m["clues_gained"])]; _ob = {o["id"]: set(o.get("words", "").split()) for o in J("objects")}
checks["MA-DI: neighbour on HT 85b; on the one sampled tablet whose replay moves the four, it gains a mixed list vote and a usage vote for a transaction term"] = len(_md) == 1 and "MA-DI" in _ob["HT85b"] and "MA-DI" in _ob[_md[0][0]] and {m["word"] for m in _r4} <= _ob["HT85b"] and all(_md[0][0] + ".json" in p for p in _gl.glob(ROOT + "/data/z309_parts/*.json") if any(m in _r4 for m in json.load(open(p))["moved"]))
# every number typed as digits or as a word, and every number macro, was read in its place once, with the words around it (paper/reviewed_numbers.json);
# a new or changed one is listed here until it is read and accepted with: python paper/check_paper.py --reviewed
_W = "two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty hundred half third quarter twice none neither both".split()
_gen = open(P + "/section_replay.tex").read() if os.path.exists(P + "/section_replay.tex") else ""; assert _gen in body   # written by a script from the data on every build
_rt = re.sub(r"(?<!\\)%.*", "", body.replace(_gen, " ") if _gen else body); _rt = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", "", _rt, flags=re.S); _rt = re.sub(r"\s+", " ", re.sub(r"\\(ref|label|cite|input|includegraphics|url)(\[[^\]]*\])?\{[^}]*\}", "@", _rt))
seen_now = sorted({_rt[max(0, m.start() - 30):m.start()] + "[" + m[0] + "]" + _rt[m.end():m.end() + 20] for m in re.finditer(r"(?<![\w.{\\,])\d[\d,]*(?:\.\d+)?(?![\w}])|\b(?:" + "|".join(_W) + r")\b", _rt, re.I)} | {_rt[max(0, m.start() - 30):m.start()] + "[" + m[0] + "]" + _rt[m.end():m.end() + 20] for m in re.finditer(r"\\([A-Za-z]+)", _rt) if m[1] in macros})
if "--reviewed" in sys.argv: json.dump(seen_now, open(P + "/reviewed_numbers.json", "w"), indent=0, ensure_ascii=False)
_old = json.load(open(P + "/reviewed_numbers.json")) if os.path.exists(P + "/reviewed_numbers.json") else []; new_numbers = sorted(set(seen_now) - set(_old)) + ["gone: " + x for x in sorted(set(_old) - set(seen_now))]
checks["every number, number word and number macro was read in its place"] = not new_numbers
bad = [k for k, v in checks.items() if not v]
print(f"{len(checks) - len(bad)} of {len(checks)} checks agree" + ("; mismatches: " + ", ".join(bad) if bad else ""))
if typed: print("typed numbers without a source:", typed)
if new_numbers: print(f"{len(new_numbers)} places where a number, number word or number macro is new, changed or gone; read them against the data, then run with --reviewed:"); [print("   ", x) for x in new_numbers[:40]]
if unused: print(f"note: {len(unused)} numbers written but not used in the text:", ", ".join(unused))
