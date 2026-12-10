"""Step 42: a finer entry inside 'person' — an individual or a group? A count of people is a hard clue: a word counted
with more than one person cannot be one person's name; it names a group (an occupation, a class of people, the men
of a place). Linear B calibration (Knossos + Pylos): words standing directly before the man or woman sign and a
number; by the number (1, or 2 and more), the share that are personal names in the key.
Linear A: (a) words directly before a people sign (VIR and its ligatures) with a number; (b) entries of lists whose
heading carries a people sign and no goods sign stands before the entry. Words counted 2+ are marked 'group', words
counted 1 'individual'. Checked on Linear A anchors (names matched to Linear B personal names should be individuals).
Writes data/people_counts.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, re, sys
import aegean
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD; from anchors import anchors
PEOPLE = re.compile(r"^(VIR|MUL)")
def num(T, j):
    v = 0; ok = False
    while j < len(T) and T[j].kind.value == "numeral":
        if T[j].text.isdigit(): v += int(T[j].text); ok = True
        j += 1
    return (v if ok else None), j
def direct(corpus, keep, skip_heading=False):
    """word, people sign, number (skip_heading: leave out words before the first number of the document; in Linear A a
    heading word stands there and the count belongs to the people sign, not to it)"""
    C = collections.defaultdict(list)
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]
        first = next((i for i, t in enumerate(T) if t.kind.value == "numeral"), 0)
        for i, t in enumerate(T[:-2]):
            if skip_heading and i < first: continue
            if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text) and T[i + 1].kind.value == "logogram" and PEOPLE.match(T[i + 1].text):
                v, _ = num(T, i + 2)
                if v: C[t.text].append((v, d.id))
    return C
def headed(corpus):
    """Linear A style: a people sign in the heading (before the first number), then word-number entries with no sign between"""
    C = collections.defaultdict(list)
    for d in aegean.load(corpus):
        T = [t for t in d.tokens if t.kind.value != "separator"]; first = next((i for i, t in enumerate(T) if t.kind.value == "numeral"), None)
        if first is None: continue
        head = T[:first]; logos = [t.text for t in head if t.kind.value == "logogram"]
        if not logos or not PEOPLE.match(logos[-1]): continue
        i = first - 1 if first and T[first - 1].kind.value == "word" else first
        while i < len(T) - 1:
            t = T[i]
            if t.kind.value == "word" and t.text in ("KU-RO", "KI-RO", "PO-TO-KU-RO"): break
            if t.kind.value == "logogram" and not PEOPLE.match(t.text): break       # another commodity starts
            if t.kind.value == "word" and "-" in t.text and T[i + 1].kind.value == "numeral":
                v, j = num(T, i + 1)
                if v: C[t.text].append((v, d.id))
                i = j; continue
            i += 1
    return C
if __name__ == "__main__":
    K = {**({} if _os.environ.get('HANDONLY') else SERIES_GOLD), **GOLD}; LB = direct("damos", lambda i: i[:2] in ("KN", "PY")); out = {}
    cal = {}
    for lab, test in (("counted 1 only", lambda q: max(q) == 1), ("counted 2 or more", lambda q: max(q) >= 2)):
        W = [w for w, v in LB.items() if w in K and test([x for x, _ in v])]; c = collections.Counter(K[w] for w in W)
        cal[lab] = dict(key_words=len(W), kinds=dict(c), personal_name=round(c["person"] / max(len(W), 1), 3), all_words=sum(1 for w, v in LB.items() if test([x for x, _ in v])))
    out["Linear B, word + man/woman sign + number"] = cal
    A = direct("lineara", lambda i: True, skip_heading=True); Hd = headed("lineara"); led = json.load(open(ROOT + "/data/evidence.json"))["ledger"]; AN = anchors()
    words = {}
    for src, C in (("before a people sign", A), ("entry under a people heading", Hd)):
        for w, v in C.items():
            x = words.setdefault(w, dict(counts=[], documents=[], how=set())); x["counts"] += [q for q, _ in v]; x["documents"] += [i for _, i in v]; x["how"].add(src)
    for w, x in words.items():
        x["how"] = sorted(x["how"]); x["entry"] = "group (designation, class of people or the men of a place)" if max(x["counts"]) >= 2 else "individual"
        x["kind_now"] = led.get(w, {}).get("kind"); x["posterior_now"] = led.get(w, {}).get("posterior")
        x["anchor"] = AN[w][1] if w in AN else None
    out["Linear A"] = dict(words=len(words), groups=sum(x["entry"].startswith("group") for x in words.values()), individuals=sum(x["entry"] == "individual" for x in words.values()), list=words)
    nm = [w for w in words if w in AN and AN[w][0] == "person"]
    out["check on Linear A person anchors"] = dict(words=len(nm), individuals=sum(words[w]["entry"] == "individual" for w in nm), as_groups=[(w, words[w]["counts"]) for w in nm if words[w]["entry"] != "individual"])
    json.dump(out, open(ROOT + "/data/people_counts" + ("_handkey" if _os.environ.get("HANDONLY") else "") + ".json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out["Linear B, word + man/woman sign + number"])); print({k: v for k, v in out["Linear A"].items() if k != "list"}); print(out["check on Linear A person anchors"])
    print([(w, x["counts"], x["kind_now"]) for w, x in words.items() if x["entry"].startswith("group")])
