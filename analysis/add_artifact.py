"""What does one artifact change? Adds a document to (or leaves one out of) the Linear A corpus in a scratch copy of
the repository, replays the evidence pipeline there, and reports which word probabilities, labels and totals move.
The repository's own data files are never written; reports go to data/artifact_updates/<id>.json.

Usage (from the repository root, with ATLAS_ROOT set to it):
  python analysis/add_artifact.py --add new.json            a new document (or several): store with it against the store now
  python analysis/add_artifact.py --drop HT88               the store without HT 88 against the store now
  python analysis/add_artifact.py --replay HT88             leave HT 88 out, then add it back from its exported JSON:
                                                            reports what the tablet contributes and checks that the
                                                            add path gives back the present store exactly
  python analysis/add_artifact.py --export HT88 > ht88.json write a document of the corpus in the input format
  python analysis/add_artifact.py --format-test             every document of the corpus written as plain text and read back
  python analysis/add_artifact.py --known "KU-PA=place"     a new identification tried out: the word joins the known words (several: comma)
  python analysis/add_artifact.py --without-known KU-PA-RI  a known word withdrawn; both go alone or together with --add
  options: --work DIR (scratch folder; default a temporary one), --keep (do not delete it), --quiet
           --typed  with --replay: add the document back from plain text and the facts of the find only, as a new find is typed
           --paper  also recount the Linear A results that paper/paper.tex prints and list every number of the paper that
                    moves, with the section it stands in (about 10 minutes more; with --full also the ten-seed check)

Input: a JSON list of documents (or one document):
  {"id": "XX 1", "site": "Haghia Triada", "support": "Tablet", "group": "Administrative clay",
   "scribe": "", "findspot": "", "period": "LMIB",
   "text": "A-DU VIR+KA 20 RE-ZA 6 NI | KI-RO | KU-RO 26"}
'text' is split on spaces: a token with a hyphen is a word, digits and fractions are numbers, '|' is a divider, a new
line is ' / ' (or a line break); small letters, 'PA3' for 'PA₃' and 'HT 88' for 'HT88' are put into the spelling of the corpus, and
each such change is printed; a field or a name of the corpus typed with other capitals, or as 'hand', 'date', 'type', is put right and said aloud, an unknown one is named; a word with a bracket, a question mark or a hyphen at its end is kept as damaged and not counted; dots under doubtful signs and half brackets are taken off, so the word counts as read; sign numbers (AB81, A301) are put into the spelling of the corpus; remarks such as 'vacat' are left out; a sign of the corpus that is not a word keeps its kind there (so '—' is a divider); anything else is a goods sign. For full control give "tokens": [["A-DU", "word", 0], ["20", "numeral", 0]]
(text, kind, line) instead. A sealed object may carry "seal" (the CMS number). Tablets of Haghia Triada are recognised
by an id that starts with HT and a digit. 'group' is one of the groups of data/objects.json; 'Religious / votive' marks an offering
object, which the object-type clue reads; left out, it is filled with the group that objects of this 'support' mostly have.
A word of three or more signs is compared with the words of Knossos by rule (co/name_match.py) and receives the name-match
clue, or the place anchor, like every other word. It does not become one of the known words from which the usage and list
clues are learned: that set is fixed by hand (data/knowledge.json). --known shows what a new identification would change, at the assumed rate of
an anchor (0.90); to keep it, enter it there.

How it works: the corpus is edited through analysis/artifact/sitecustomize.py (so every script sees the same corpus
without being changed), data/objects.json is edited in the scratch copy, and the steps in CHAIN are rerun there. Three
of them read the store they feed, so the last block is repeated until the store stops changing. The clue rates
measured on Linear B are read as stored: a Linear A document does not move them. The results that are not word classes
(hands and goods, findspots and goods, seals and hands, order of the offering formula) are recounted by analysis/artifact/questions.py. Both sides of every comparison are
replayed the same way."""
import os, sys, json, re, shutil, subprocess, tempfile, hashlib, time
ROOT = os.environ.get("ATLAS_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.environ.get("PY") or sys.executable
HOOK = ROOT + "/analysis/artifact"
ONCE = [("total_words", {}, "analysis/total_words.py"), ("formula_slots", {}, "analysis/formula_slots.py"), ("roles3", {}, "analysis/roles3.py"),
        ("kind_ensemble", {"NOLEN": "1"}, "analysis/kind_ensemble.py"), ("list_calibration", {}, "analysis/list_calibration.py"),
        ("derivation_pairs", {}, "analysis/derivation_pairs.py"), ("unit_lists", {"HANDONLY": "1"}, "analysis/co/unit_lists.py"),
        ("entry_slot", {}, "analysis/co/entry_slot.py")]
LOOP = [("evidence", {}, "analysis/co/evidence.py"), ("second_evidence", {"HANDONLY": "1"}, "analysis/co/second_evidence.py"),
        ("frequency_prior", {}, "analysis/co/frequency_prior.py"), ("people_counts", {}, "analysis/co/people_counts.py"),
        ("evidence", {}, "analysis/co/evidence.py")]
CHAIN = ONCE + LOOP
sys.path.insert(0, HOOK); import paper_effect as PE
KINDS = ("word", "numeral", "logogram", "separator", "punct", "unknown")
NUM = re.compile(r"^(≈ )?[0-9]+([/.][0-9]+)?$|^(≈ )?[⁰¹²³⁴⁵⁶⁷⁸⁹]+⁄[₀₁₂₃₄₅₆₇₈₉]+$|^[¼½¾⅓⅔⅕⅙⅛⅜⅝⅞]$")

FRACTION = {"1/2": "¹⁄₂", "½": "¹⁄₂", "1/4": "¹⁄₄", "¼": "¹⁄₄", "3/4": "³⁄₄", "¾": "³⁄₄", "1/3": "¹⁄₃", "⅓": "¹⁄₃", "1/5": "¹⁄₅", "⅕": "¹⁄₅", "1/6": "≈ ¹⁄₆", "⅙": "≈ ¹⁄₆",
            "1/8": "¹⁄₈", "⅛": "¹⁄₈", "3/8": "³⁄₈", "⅜": "³⁄₈", "1/16": "¹⁄₁₆"}   # typed form -> the form of the corpus, the only one the sums can value
def signs_of_corpus():
    """{token that is not a word: its kind in the corpus}, so that a dash or an illegible sign typed in is not taken for a goods sign."""
    if not hasattr(signs_of_corpus, "K"):
        import aegean, collections
        C = collections.defaultdict(collections.Counter)
        for d in aegean.load("lineara"):
            for t in d.tokens:
                if t.kind.value != "word": C[t.text][t.kind.value] += 1
        signs_of_corpus.K = {t: max(sorted(c), key=c.get) for t, c in C.items()}
    return signs_of_corpus.K

def words_of_corpus():
    if not hasattr(words_of_corpus, "V"):
        import aegean
        words_of_corpus.V = {t.text for d in aegean.load("lineara") for t in d.tokens if t.kind.value == "word"}
    return words_of_corpus.V
def word_signs():
    """Every sign that stands in a word of the corpus."""
    if not hasattr(word_signs, "W"): word_signs.W = {s for w in words_of_corpus() for s in w.split("-")}
    return word_signs.W
def damaged(t): return bool(re.search(r"[\[\]?]|^-.|.-$", t)) and t not in words_of_corpus() and t not in signs_of_corpus()

SUB = str.maketrans("234", "₂₃₄")
REMARK = {"vacat", "vac.", "vac", "vest.", "vestigia", "mut.", "mutila", "deest"}   # an editor's remark, no part of the text
def sign_numbers():
    """{'AB81': 'KU', 'A301': '*301'}: the sign numbers of the editions, from the names of the signs in Unicode, where the corpus writes a value."""
    if not hasattr(sign_numbers, "N"):
        import aegean, unicodedata; N = {}; here = word_signs() | set(signs_of_corpus())
        for g in aegean.load("lineara").sign_inventory:
            m = re.match(r"LINEAR A SIGN (AB?)0*([0-9]+[A-Z]?)$", unicodedata.name(chr(g.codepoint), "") if g.codepoint else "")
            for v in (g.label, g.label.translate(SUB)):
                if m and v in here: N[m[1] + m[2]] = v
        for v in here:   # signs without a value: A303, *303
            if re.match(r"\*[0-9]+[A-Z]?$", v): N.setdefault("A" + v[1:], v); N.setdefault("AB" + v[1:], v)
        sign_numbers.N = N
    return sign_numbers.N
def unmarked(t):
    """Without the marks of an edition that leave the reading as it is: dots under doubtful signs, half brackets, a comma or colon after the word."""
    import unicodedata
    if t in signs_of_corpus() or t in words_of_corpus(): return t
    if t in ("·", "•", "∙", ",", ";", ":"): return "|"
    q = unicodedata.normalize("NFC", re.sub("[\u0323⌞⌟⸢⸣⌜⌝]", "", unicodedata.normalize("NFD", t))); return re.sub(r"(?<=[^\W_])[,;:]+$", "", q) or t
def tidy(t):
    """One typed token in the spelling of the corpus: 'ku-ro' -> 'KU-RO', 'PA3-NI-NA' -> 'PA₃-NI-NA', an en dash between signs -> a hyphen."""
    K, W = signs_of_corpus(), word_signs(); t = unmarked(t)
    if t in K or t in ("/", "|") or t in words_of_corpus(): return t
    N = sign_numbers(); t = "-".join(N.get(re.sub(r"^(AB?)0+", r"\1", g.upper()), g) if g not in W and g not in K else g for g in t.split("-"))
    t = re.sub(r"(?<=[^\W_])[\u2010\u2011\u2012\u2013](?=[^\W_]|\*)", "-", t); known = W if "-" in t else set(K) | W
    return "-".join(next((f for f in (g.translate(SUB) if re.match(r"[A-Za-z]", g) else g, g.upper().translate(SUB) if re.match(r"[A-Za-z]", g) else g, g, g.upper()) if f in known), g) for g in t.split("-"))

def parts_of(text):
    """The typed tokens; a line break counts as '/', and '2½' is a number and a fraction."""
    q = re.sub(r"(?<![^\s])([0-9]+)([¼½¾⅓⅔⅕⅙⅛⅜⅝⅞])(?![^\s])", r"\1 \2", re.sub(r"\r?\n", " / ", text.strip("\r\n"))); return q.split()

def tokens_of(x):
    if "tokens" in x: return [[str(t[0]), t[1], t[2] if len(t) > 2 else 0] for t in x["tokens"]]
    K = signs_of_corpus(); out, line = [], 0; parts = [tidy(t) for t in parts_of(x["text"]) if t.lower() not in REMARK]; i = 0
    while i < len(parts):
        t = parts[i]; two = " ".join(parts[i:i + 2]); i += 1
        if t == "/": line += 1
        elif t in FRACTION: out.append([FRACTION[t], "numeral", line])
        elif two != t and (two in K or NUM.match(two)): out.append([two, K.get(two, "numeral"), line]); i += 1   # '≈ ¹⁄₆', 'double mina'
        elif t == "|": out.append(["𐄁", "separator", line])
        elif t in K and "-" not in t: out.append([t, K[t], line])
        elif NUM.match(t): out.append([t, "numeral", line])
        elif damaged(t): out.append([t, "unknown", line])   # a damaged word is no word type of its own
        elif "-" in t: out.append([t, "word", line])
        else: out.append([t, "logogram", line])
    return out

def format_test():
    """Write every document of the corpus as plain text, read it back, count the documents that return token for token."""
    import aegean; same = words = n = 0; bad = []
    for d in aegean.load("lineara"):
        t = [(x.text, x.kind.value, x.line_no or 0) for x in d.tokens]; parts = []; at = 0
        for a, k, l in t: parts += ["/"] * (l - at) + [a]; at = l
        g = [tuple(x) for x in tokens_of({"text": " ".join(parts)})]; t = [(FRACTION.get(a, a), k, l) for a, k, l in t]; n += 1; same += g == t; bad += [] if g == t else [d.id]
        words += [x for x in g if x[1] == "word"] == [x for x in t if x[1] == "word"]
    return dict(documents=n, read_back_exactly=same, words_read_back_exactly=words, not_exact=bad, note="one spelling of fractions; written by analysis/add_artifact.py --format-test")

def typed(doc_id):
    """The record of a document as someone would type it for a new find: plain text and the facts of the find, nothing else."""
    x = export(doc_id); o = x.pop("object_row") or {}; parts = []; at = 0
    for a, k, l in x.pop("tokens"): parts += ["/"] * ((l or 0) - at) + [a]; at = l or 0
    return dict({k: v for k, v in x.items() if v}, text=" ".join(parts), **({"seal": o["seal"]} if o.get("seal") else {}))

FIELDS = {"id": "id", "site": "site", "support": "object", "object": "object", "group": "group", "scribe": "scribe", "findspot": "findspot", "period": "period", "seal": "seal", "subject": None, "text": None, "tokens": None, "object_row": None, "note": None}
ALIAS = {"hand": "scribe", "date": "period", "dating": "period", "type": "support", "kind": "support", "findplace": "findspot", "room": "findspot", "transcription": "text", "transliteration": "text", "name": "id", "number": "id", "series": "subject", "topic": "subject"}
def near(v, known): import difflib; m = difflib.get_close_matches(v, sorted(known), 1, .6); return f"; did you mean '{m[0]}'?" if m else "; check the spelling"
def fields(x):
    """A field or a name of the corpus typed with other capitals or spaces is put right and said aloud; a field the tool does not know is named, not dropped in silence."""
    O = json.load(open(ROOT + "/data/objects.json")); flat = lambda v: re.sub(r"\s+", "", str(v)).lower(); out = {}; name = x.get("id", "record")
    for k, v in x.items():
        q = k if k in FIELDS else next((f for f in FIELDS if f == flat(k)), None) or (ALIAS.get(flat(k)) if ALIAS.get(flat(k)) not in x else None)
        if q is None: print(f"warning: {name}: the field '{k}' is not known and is left out; the fields are {', '.join(f for f in FIELDS if f not in ('object', 'object_row'))}", file=sys.stderr); continue
        if q != k: print(f"note: {name}: the field '{k}' is read as '{q}'", file=sys.stderr)
        if q not in ("id", "seal") and FIELDS[q] and v and isinstance(v, str) and v not in (known := {o.get(FIELDS[q]) for o in O if o.get(FIELDS[q])}):
            c = [w for w in sorted(known) if flat(w) == flat(v)]
            if c: c = max(c, key=lambda w: sum(o.get(FIELDS[q]) == w for o in O)); print(f"note: {name}: {q} '{v}' is read as '{c}'", file=sys.stderr); v = c
        if v is None: continue   # an empty field counts as not given
        if q == "text" and isinstance(v, list) and all(isinstance(l, str) for l in v): v = "\n".join(v)
        if q == "id" and isinstance(v, int): v = str(v)
        if q != "tokens" and not isinstance(v, str): raise SystemExit(f"{name}: the field '{k}' must be a text between quotation marks; found: {json.dumps(v, ensure_ascii=False)[:60]}")
        out[q] = v
    return out

def load_records(path):
    try: x = json.load(open(path, encoding="utf-8-sig"))
    except FileNotFoundError: raise SystemExit(f"there is no file {path}")
    except json.JSONDecodeError as e: raise SystemExit(f"{path} is not valid JSON: {e.msg}, line {e.lineno}, column {e.colno}. A frequent cause is a comma after the last field, or curly quotation marks")
    x = x if isinstance(x, list) else [x]
    if not x or not all(isinstance(d, dict) for d in x): raise SystemExit(f"{path} holds no record: a record is one JSON object, or a list of them")
    return x

def known_ids(ids):
    import aegean; K = {d.id for d in aegean.load("lineara")}; ids = [i if i in K else re.sub(r"\s+", "", i) for i in ids]
    for i in ids:
        if i not in K: raise SystemExit(f"{i} is not in the corpus{near(i, K)}")
    return ids

CLASSES = ("person", "place", "transaction", "religious")
def identifications(known, unknown, docs):
    """--known 'W=class,...' and --without-known 'W,...': words are put into the spelling of the corpus and must occur in it or on an added object."""
    sys.path.insert(0, ROOT + "/analysis/co"); from anchors import anchors
    A = {w: k for w, (k, s) in anchors().items()}; here = words_of_corpus() | {t[0] for d in docs for t in d["tokens"] if t[1] == "word"}; K = {}
    for x in (known or "").replace(" ", "").split(",") if known else []:
        w, _, k = x.partition("="); w = tidy(w); k = k.lower()
        if k not in CLASSES: raise SystemExit(f"{x}: write WORD=class with one of the classes {', '.join(CLASSES)}")
        if w not in here: raise SystemExit(f"{w} is not a word of the corpus{near(w, here)}")
        if A.get(w) == k: print(f"note: {w} is already entered as a {k}", file=sys.stderr)
        elif w in A: print(f"note: {w} is entered as a {A[w]}; tried here as a {k}", file=sys.stderr)
        K[w] = k
    U = [tidy(w) for w in unknown.replace(" ", "").split(",")] if unknown else []
    for w in U:
        if w not in A: raise SystemExit(f"{w} is not one of the {len(A)} known words{near(w, A)}")
        if w in K: raise SystemExit(f"{w} stands under both --known and --without-known")
    return K, U

def check(x):
    """Stops on a record that cannot be read and warns where a field looks unlike the corpus."""
    if not x.get("id") or not ("text" in x or "tokens" in x): raise SystemExit(f"{x.get('id', 'record')}: a record needs an id and either text or tokens; found: {', '.join(k for k in x if x[k]) or 'nothing'}")
    bad = [t for t in x.get("tokens", []) if not isinstance(t, list) or len(t) < 2 or t[1] not in KINDS]
    if bad: raise SystemExit(f"{x['id']}: token kinds are {', '.join(KINDS)}; not understood: {bad[:3]}")
    if "," in x["id"]: raise SystemExit(f"{x['id']}: an id cannot contain a comma")
    if not tokens_of(x): raise SystemExit(f"{x['id']}: the text is empty")
    O = json.load(open(ROOT + "/data/objects.json")); say = lambda m: print(f"{m[0]}: {x['id']}: {m[1]}", file=sys.stderr)
    if x["id"] in {o["id"] for o in O}: say(("note", "this id is in the corpus; the record takes the place of the document there"))
    if x.get("site") == "Haghia Triada" and x.get("support", "Tablet") == "Tablet" and not re.match(r"HT[0-9]", x["id"]): say(("warning", "a tablet of Haghia Triada is recognised by an id such as HT160; under this id it is left out of the counts of its tablets"))
    for a, k, *_l in tokens_of(x):
        if k == "word" and (b := [s for s in a.split("-") if s not in word_signs() and s not in signs_of_corpus()]): say(("warning", f"'{a}' has a sign that the corpus does not know: {', '.join(b)}; check the spelling"))
    if not x.get("site"): say(("warning", "no site given; the object counts for no site"))
    if "text" in x:
        for t in dict.fromkeys(parts_of(x["text"])):
            if t.lower() in REMARK: say(("note", f"'{t}' is taken for a remark of the editor and left out")); continue
            if tidy(t) != t: say(("note", f"'{t}' is read as '{tidy(t)}'"))
            if damaged(tidy(t)): say(("note", f"'{t}' is damaged; it is kept in the text but not counted as a word"))
        for a, k, _l in tokens_of(x):
            if k == "numeral" and not a.isdigit() and a not in FRACTION.values(): print(f"warning: {x['id']}: the fraction '{a}' has no value in the table; a sum with it is not checked", file=sys.stderr)
            if k == "logogram" and a not in signs_of_corpus(): print(f"warning: {x['id']}: '{a}' is not a sign of the corpus; it is read as a goods sign", file=sys.stderr)
    for k in ("scribe", "findspot", "seal"):
        if x.get(k) and x[k] not in {o.get(k) for o in O}: print(f"note: {x['id']}: {k} '{x[k]}' does not occur in the corpus; it counts as a new one{near(x[k], {o.get(k) for o in O if o.get(k)}).replace('; check the spelling', '')}", file=sys.stderr)
    if x.get("subject"):   # known from outside the text (Section 4.5, Z362): not a clue of the ledger, but counted, since enough of them would bring the hand into play
        z = json.load(open(ROOT + "/data/z362_result.json")); n = len({o["id"] for o in O if o.get("subject")} | {x["id"]}); same = sorted(o["id"] for o in O if x.get("scribe") and o.get("scribe") == x["scribe"] and o["id"] != x["id"] and o.get("object") == "Tablet")
        say(("note", f"the subject '{x['subject']}' is kept with the record and moves no probability: no subject is a clue of the ledger. Objects of known subject with this one: {n}; on Linear B about {z['number_needed']} in {z['shape']['tablets']} tablets are needed before the hand helps to tell what the others record. " + (f"Other tablets of {x['scribe']}: {', '.join(same) or 'none'}" if x.get("scribe") else "No hand is given, so it would tell nothing about other tablets")))
    for k, f in (("site", "site"), ("group", "group"), ("support", "object")):
        if x.get(k) and x[k] not in {o.get(f) for o in O}: print(f"warning: {x['id']}: {k} '{x[k]}' does not occur in the corpus{near(x[k], {o.get(f) for o in O if o.get(f)})}", file=sys.stderr)

def normalise(x):
    x = dict(x) if "object_row" in x else fields(x)
    if x.get("id") and re.search(r"\s", x["id"]):   # the corpus writes HT88, the editions HT 88
        print(f"note: the id '{x['id']}' is read as '{re.sub(r'\s+', '', x['id'])}'", file=sys.stderr); x["id"] = re.sub(r"\s+", "", x["id"])
    check(x); x["tokens"] = tokens_of(x); x.setdefault("support", x.get("object", "Tablet")); 
    if not x.get("group"):   # the object-type clue reads this field, so a missing one is filled from the kind of object and said aloud
        c = __import__("collections").Counter(o.get("group") for o in json.load(open(ROOT + "/data/objects.json")) if o.get("object") == x["support"] and o.get("group")); x["group"] = c.most_common(1)[0][0] if c else "Administrative clay"
        print(f"note: {x['id']}: no group given; '{x['group']}' taken, the commonest for {x['support']}", file=sys.stderr)
    for k in ("site", "scribe", "findspot", "period"): x.setdefault(k, "")
    return x

def object_row(x):
    if x.get("object_row"): return x["object_row"]
    w = [t[0] for t in x["tokens"] if t[1] == "word"]; lg = [t[0] for t in x["tokens"] if t[1] == "logogram"]
    return dict(id=x["id"], site=x["site"], region="Crete", object=x["support"], group=x["group"], period=x["period"], scribe=x["scribe"],
                findspot=x["findspot"], words=" ".join(w), logograms=" ".join(lg), reading=" ".join(t[0] for t in x["tokens"]), n_signs=str(sum(len(t.split("-")) for t in w)), new=True, **{k: x[k] for k in ("seal", "subject") if x.get(k)})

def export(doc_id):
    import aegean
    d = {d.id: d for d in aegean.load("lineara")}[doc_id]; row = next((o for o in json.load(open(ROOT + "/data/objects.json")) if o["id"] == doc_id), None)
    return dict(id=d.id, site=d.meta.site, support=d.meta.support, group=(row or {}).get("group", "Administrative clay"), scribe=d.meta.scribe, findspot=d.meta.findspot,
                period=d.meta.period, tokens=[[t.text, t.kind.value, t.line_no] for t in d.tokens], object_row=row)

def make_work(work):
    os.makedirs(work, exist_ok=True)
    if not os.path.exists(work + "/data"):
        if sys.platform == "darwin" and subprocess.run(["cp", "-cR", ROOT + "/data", work + "/data"], capture_output=True).returncode == 0: pass   # copy-on-write clone
        else: shutil.copytree(ROOT + "/data", work + "/data")
        for d in ("analysis", "paper", "notes"):   # copies, not links: an edit of the repository during a run must not reach the run
            if not os.path.isdir(ROOT + "/" + d): continue
            if not (sys.platform == "darwin" and subprocess.run(["cp", "-cR", ROOT + "/" + d, work + "/" + d], capture_output=True).returncode == 0): shutil.copytree(ROOT + "/" + d, work + "/" + d, dirs_exist_ok=True)
        shutil.copy(work + "/data/objects.json", work + "/objects_original.json")
    return work

def replay(work, drop=(), add=None, quiet=True, paper=None, known=None, unknown=()):
    """Rerun the pipeline in the scratch copy with the given documents left out / added; returns the store."""
    objs = json.load(open(work + "/objects_original.json")); dropset = set(drop) | ({x["id"] for x in add} if add else set())
    objs = [o for o in objs if o["id"] not in dropset] + ([object_row(x) for x in add] if add else [])
    json.dump(objs, open(work + "/data/objects.json", "w"), ensure_ascii=False, separators=(",", ":"))
    env = dict(os.environ, ATLAS_ROOT=work, PYTHONHASHSEED="0", PYTHONPATH=HOOK + os.pathsep + os.environ.get("PYTHONPATH", ""), ATLAS_DROP=",".join(drop), ATLAS_ADD="")
    if known: env["KNOWNADD"] = " ".join(f"{w}={k}" for w, k in known.items())
    if unknown: env["KNOWNDROP"] = " ".join(unknown)
    if add:
        json.dump(add, open(work + "/added.json", "w"), ensure_ascii=False); env["ATLAS_ADD"] = work + "/added.json"
    def run(steps):
        for lab, e, script in steps:
            r = subprocess.run([PY, script], cwd=work, env=dict(env, **e), capture_output=True, text=True)
            if r.returncode: raise SystemExit(f"step {lab} failed in {work}:\n{r.stderr[-1500:]}")
    run(ONCE); last = None
    for i in range(6):
        run(LOOP); h = hashlib.sha1(open(work + "/data/evidence.json", "rb").read()).hexdigest()
        if h == last: break
        last = h
    else: print("warning: the store did not settle in 6 rounds", file=sys.stderr)
    run([("questions", {}, "analysis/artifact/questions.py")])
    if paper is not None: paper.update(PE.effect(work, env, "--full" in sys.argv))
    E = json.load(open(work + "/data/evidence.json")); T = json.load(open(work + "/data/total_words.json"))
    return dict(ledger=E["ledger"], rows=E["rows"], summary=E["summary"], totals={x["word"]: [x.get("matches"), x.get("checkable"), x.get("p")] for x in T["words"]}, rounds=i + 1, questions=json.load(open(work + "/data/_questions.json")))

def rowkey(r): return (r["word"], r["factor"], r["kind"], str(r["value"]))
def view(x): return None if x is None else dict(label=x["label"], p=x["label_p"], kind=x["kind"], posterior=x["posterior"], name_class=x["name_class"], bits=x["bits"], factors=x["factors"], uses=x["uses"])

def why_of(m):
    """What moved the word. On Linear B (data/z381_result.json) a new clue from a list or a count is some support for a name against a
    term, not safe support for the finer class; a move by the refitted usage vote alone is no evidence. The report keeps the kinds apart."""
    g, l = ({c.split(":")[0] for c in m[k]} for k in ("clues_gained", "clues_lost"))
    if g - {"usage"}: return "clue: " + ", ".join(sorted(g - {"usage"}))
    if l - {"usage"}: return "clue lost: " + ", ".join(sorted(l - {"usage"}))
    if g or l: return "usage vote only"
    return "rate counted anew"

def compare(A, B, docs=(), thr=0.005):
    """A = store before, B = store after. Returns the report."""
    la, lb = A["ledger"], B["ledger"]; ra = {rowkey(r): r for r in A["rows"]}; rb = {rowkey(r): r for r in B["rows"]}
    moved = []
    for w in sorted(set(la) | set(lb)):
        a, b = la.get(w), lb.get(w)
        if a is None or b is None or a["label"] != b["label"] or abs(a["label_p"] - b["label_p"]) >= thr or a["factors"] != b["factors"]:
            moved.append(dict(word=w, before=view(a), after=view(b), clues_gained=sorted({f"{k[1]}: {k[2]} ({k[3]})" for k in rb if k[0] == w and k not in ra}),
                              clues_lost=sorted({f"{k[1]}: {k[2]} ({k[3]})" for k in ra if k[0] == w and k not in rb}),
                              d_bits=round((b["bits"] if b else 0) - (a["bits"] if a else 0), 2)))
    for m in moved: m["why"] = why_of(m)
    at80 = lambda L: {w for w, x in L.items() if x["label_p"] >= .8}
    crossed_up = sorted(at80(lb) - at80(la)); crossed_down = sorted(at80(la) - at80(lb))
    relabelled = sorted(w for w in set(la) & set(lb) if la[w]["label"] != lb[w]["label"])
    keys = ["word_types", "with_evidence", "something_at_80", "posterior_80", "probable_50_80", "two_or_more_factors", "conflicts"]
    rep = dict(summary_before={k: A["summary"][k] for k in keys}, summary_after={k: B["summary"][k] for k in keys},
               bits_before=round(sum(x["bits"] for x in la.values()), 1), bits_after=round(sum(x["bits"] for x in lb.values()), 1),
               words_moved=len(moved), newly_at_80=crossed_up, no_longer_at_80=crossed_down, relabelled=relabelled,
               clue_rows_gained=dict(sorted(__import__("collections").Counter(k[1] for k in rb if k not in ra).items())),
               clue_rows_lost=dict(sorted(__import__("collections").Counter(k[1] for k in ra if k not in rb).items())),
               totals_changed={w: dict(before=A["totals"].get(w), after=B["totals"].get(w)) for w in sorted(set(A["totals"]) | set(B["totals"])) if A["totals"].get(w) != B["totals"].get(w)},
               why=dict(__import__("collections").Counter(m["why"].split(":")[0] for m in moved)), moved=moved)
    rep["questions"] = {k: dict(before=A["questions"][k], after=v, moved=v["value"] != A["questions"][k]["value"] or v["n"] != A["questions"][k]["n"], result_changes=v["result"] != A["questions"][k]["result"]) for k, v in B["questions"].items()}
    rep["documents"] = []
    for x in docs:
        ws = [t[0] for t in x["tokens"] if t[1] == "word" and "-" in t[0]]
        rd = lambda L: sum(1 for w in ws if w in L and L[w]["label_p"] >= .8)
        rep["documents"].append(dict(id=x["id"], word_tokens=len(ws), word_types=len(set(ws)), new_word_types=sorted(w for w in set(ws) if w not in la and w in lb or (w not in la and w not in lb)),
                                     tokens_read_at_80_before=rd(la), tokens_read_at_80_after=rd(lb),
                                     words=[dict(word=w, before=view(la.get(w)), after=view(lb.get(w))) for w in dict.fromkeys(ws)]))
    return rep

def show(rep, title):
    f = lambda v: "no entry" if v is None else f"{v['label']} {v['p']:.2f}"
    print(f"\n== {title}"); a, b = rep["summary_before"], rep["summary_after"]
    print("   " + ("; ".join(f"{k.replace('_', ' ')} {a[k]} -> {b[k]}" for k in a if a[k] != b[k]) or "no summary count changes"))
    print(f"   evidence in the store {rep['bits_before']} -> {rep['bits_after']} bits; {rep['words_moved']} words moved; newly at 80%+: {rep['newly_at_80'] or 'none'}; no longer: {rep['no_longer_at_80'] or 'none'}")
    why = {m["word"]: m["why"] for m in rep["moved"]}
    print("   why they moved: " + (", ".join(f"{k} {v}" for k, v in rep["why"].items()) or "-") + ". Only a gained clue is new evidence; a usage vote is refitted on the whole corpus.")
    for d in rep["documents"]:
        print(f"   {d['id']}: {d['word_tokens']} words, read at 80%+ {d['tokens_read_at_80_before']} -> {d['tokens_read_at_80_after']}")
        for w in d["words"]: print(f"      {w['word']:<18} {f(w['before'])} -> {f(w['after'])}" + (f"   [{why[w['word']]}]" if w["word"] in why else ""))
    inside = {w["word"] for d in rep["documents"] for w in d["words"]}
    out = [m for m in rep["moved"] if m["word"] not in inside]; big = lambda m: not m["before"] or not m["after"] or m["before"]["label"] != m["after"]["label"] or abs(m["after"]["p"] - m["before"]["p"]) >= .02 or m["why"] != "usage vote only"
    if n := sum(not big(m) for m in out): print(f"   elsewhere: {n} further words move by less than 0.02 through the refitted usage vote alone; the report file lists them")
    for m in out:
        if big(m): print(f"   elsewhere: {m['word']:<18} {f(m['before'])} -> {f(m['after'])}   gained {m['clues_gained']} lost {m['clues_lost']}   [{m['why']}]")
    for w, t in rep["totals_changed"].items():
        if (t["before"] or [None, None])[:2] != (t["after"] or [None, None])[:2]: print(f"   sums for {w}: {t['before']} -> {t['after']} (matches, checkable, p)")

    print("   results that are not word classes:")
    for k, q in rep["questions"].items():
        a, b = q["before"], q["after"]; print(f"      {k}: " + (f"{a['value']} ({a['n']} {a['unit']}) -> {b['value']} ({b['n']}); " if q["moved"] else f"unchanged at {b['value']} ({b['n']} {b['unit']}); ") + (f"RESULT CHANGES: {a['result']} -> {b['result']}" if q["result_changes"] else f"result stands: {b['result']}") + f" [compared with {b['compared_with']}]")

def main():
    a = sys.argv[1:]
    for k in ("--add", "--drop", "--replay", "--export", "--known", "--without-known", "--work"):
        if k in a and (a.index(k) + 1 == len(a) or a[a.index(k) + 1].startswith("--")): raise SystemExit(f"{k} needs a value after it; run without options for the instructions")
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    if "--export" in a: print(json.dumps([export(known_ids([opt("--export")])[0])], ensure_ascii=False, indent=1)); return
    if "--format-test" in a:
        t = format_test(); print(t); json.dump(t, open(ROOT + "/data/artifact_text_format.json", "w"), indent=1, ensure_ascii=False); return
    gone = known_ids((opt("--drop") or opt("--replay")).split(",")) if {"--drop", "--replay"} & set(a) else []
    if not {"--add", "--drop", "--replay", "--known", "--without-known"} & set(a): print(__doc__); return
    ident = bool({"--known", "--without-known"} & set(a))
    if ident and {"--drop", "--replay"} & set(a): raise SystemExit("--known and --without-known go alone or with --add")
    work = opt("--work") or tempfile.mkdtemp(prefix="artifact_"); make_work(work); quiet = "--quiet" in a; t0 = time.time()
    os.makedirs(ROOT + "/data/artifact_updates", exist_ok=True)
    if "--add" in a:   # read first: a faulty record stops the run before the replay, not after it
        docs = [normalise(d) for d in load_records(opt("--add"))]
        if len({d["id"] for d in docs}) < len(docs): raise SystemExit("two records have the same id")
    else: docs = []
    K, U = identifications(opt("--known"), opt("--without-known"), docs) if ident else ({}, [])
    base = replay(work); P = {} if "--paper" in a else None; Q = {} if "--paper" in a else None
    said = "; ".join(filter(None, [", ".join(f"{w} known as {k}" for w, k in K.items()), ", ".join(f"{w} not known" for w in U)]))
    words = [dict(id="words identified or withdrawn", tokens=[[w, "word", 0] for w in [*K, *U]])] if ident else []
    if ident and "--add" not in a:
        rep = compare(base, replay(work, paper=P, known=K, unknown=U), words); rep.update(mode="known", ids=[], known=K, without_known=U); name = "known_" + "_".join([*K, *("not_" + w for w in U)])[:60]; title = said + ", against the store now"
    elif "--add" in a:
        rep = compare(base, replay(work, add=docs, paper=P, known=K, unknown=U), docs + words); rep.update(known=K, without_known=U) if ident else None; rep.update(mode="add", ids=[d["id"] for d in docs]); name = docs[0]["id"] + ("_new_reading" if docs[0]["id"] in {o["id"] for o in json.load(open(ROOT + "/data/objects.json"))} else ""); title = "with " + ", ".join(rep["ids"]) + (f" and {said}" if ident else "") + " against the store now"; name += "_known" if ident else ""
    elif "--drop" in a:
        ids = gone; docs = [normalise(export(i)) for i in ids]
        rep = compare(replay(work, drop=ids, paper=P), base, docs); rep.update(mode="drop", ids=ids); name = ids[0] + "_drop"; title = "what " + ", ".join(ids) + " contributes (store without -> store now)"
    elif "--replay" in a:
        i = gone[0]; doc = normalise(typed(i) if "--typed" in a else export(i)); without = replay(work, drop=[i], paper=P); back = replay(work, add=[doc], paper=Q)
        rep = compare(without, back, [doc]); rep.update(mode="replay", ids=[i], round_trip_exact=(back["ledger"] == base["ledger"] and back["questions"] == base["questions"])); name = i; title = f"{i} left out, then added back"
    else: print(__doc__); return
    if P: rep["paper"] = P
    if Q: rep["paper_after_round_trip"] = Q
    rep["seconds"] = round(time.time() - t0, 1); rep["made"] = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
    name += ("_typed" if "--typed" in a else "") + ("_paper" if P else ""); out = ROOT + "/data/artifact_updates/" + re.sub(r"[^A-Za-z0-9_<>-]", "_", name) + ".json"
    json.dump(rep, open(out, "w"), indent=1, ensure_ascii=False)
    if not quiet: show(rep, title)
    if P and not quiet: PE.show(P, "with it" if "--add" in a else "without it")
    if Q and not quiet: PE.show(Q, "after the round trip")
    if rep.get("round_trip_exact") is not None: print("   round trip (added back = store now):", "exact" if rep["round_trip_exact"] else "DIFFERS")
    print("   report:", os.path.relpath(out, ROOT), f"({rep['seconds']} s)")
    if "--keep" not in a and not opt("--work"): shutil.rmtree(work, ignore_errors=True)
if __name__ == "__main__": main()
