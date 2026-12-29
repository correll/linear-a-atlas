"""Monthly search for new Linear A data, second half: check what scan.py reported, recompute, write the news.

  python analysis/monthly/update.py SCAN.json [HELD.md]

A text or an identification is taken in only if (1) its DOI exists and Crossref or DataCite give the title that was reported, or it stands in a digital edition named in EDITIONS,
(2) it is peer-reviewed as far as the search can tell, and neither a preprint nor a self-published file, and (3) the second, independent reading of the source agrees: the same words
and numbers, or the same class of word. Everything else goes to HELD.md for a person to look at, and is not published.

What is taken in is run through the evidence pipeline of analysis/add_artifact.py in a scratch copy: the store with the finds of
earlier months against the store with the new ones as well. An identification is tried on its own and is not kept: the known words
are a list made by hand. The rule for a news item was fixed before the first run (function moves).

Writes data/new_finds.json, data/news.json and data/watch.json, and no other file of the repository.
"""
import json, os, re, sys, tempfile, time, unicodedata, urllib.error, urllib.parse, urllib.request, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); os.environ["ATLAS_ROOT"] = ROOT
sys.path.insert(0, ROOT + "/analysis"); import add_artifact as AA
SELF = ("10.5281/", "10.48550/", "10.31234/", "10.31235/", "10.2139/", "10.20944/", "10.6084/", "10.21203/", "10.13140/")   # Zenodo, arXiv, OSF, SSRN, Preprints.org, Figshare, Research Square, ResearchGate
EDITIONS = {"sigla.phis.me": ("SigLA: The Signs of Linear A, a palaeographical database", "Salgarella, Castellan")}   # digital editions without a DOI that are taken as a source
STEP = .05   # a word moves the needle when its probability shifts by this much through a clue gained or lost

def get(url):
    """The JSON at an address, None if there is no such record. The registries are down now and then, so it is tried five times over about two minutes;
    after that the run stops with nothing written, and the failed job can be started again without a new search."""
    for wait in (5, 15, 30, 60, None):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "linear-a-atlas monthly check"}), timeout=30) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if wait is None or e.code < 500 and e.code != 429: raise
        except (urllib.error.URLError, TimeoutError):
            if wait is None: raise
        time.sleep(wait)
def flat(t): return set(re.findall(r"[a-z0-9]{3,}", unicodedata.normalize("NFKD", re.sub("<[^>]+>", "", t or "")).encode("ascii", "ignore").decode().lower()))
def record(s):
    """The registered facts of the source, or the reason why it is not accepted."""
    doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", (s.get("doi") or "").strip(), flags=re.I).lower()
    u = urllib.parse.urlparse(s.get("url") or "")
    if u.scheme == "https" and u.hostname in EDITIONS: t, who = EDITIONS[u.hostname]; return dict(title=t, authors=who, year=s["year"], doi="", url=u.geturl()[:300], reviewed=True), ""
    if not re.fullmatch(r"10\.\d{4,9}/\S{1,200}", doi): return None, "no DOI"
    q = urllib.parse.quote(doi, safe="/"); m = get("https://api.crossref.org/works/" + q)
    if m: m = m["message"]; title = " ".join(m.get("title") or [""]); kind = m.get("type", ""); year = ((m.get("issued") or {}).get("date-parts") or [[None]])[0][0]; who = [a.get("family") or a.get("name") or "" for a in m.get("author") or m.get("editor") or []]
    elif m := get("https://api.datacite.org/dois/" + q): m = m["data"]["attributes"]; title = (m.get("titles") or [{}])[0].get("title", ""); kind = (m.get("types") or {}).get("resourceTypeGeneral", ""); year = m.get("publicationYear"); who = [(a.get("familyName") or a.get("name") or "").split(",")[0] for a in m.get("creators") or []]
    else: return None, f"the DOI {doi} is not registered"
    a, b = flat(title), flat(s["title"])
    if not a or not b or len(a & b) < .6 * min(len(a), len(b)): return None, f"the DOI {doi} belongs to another title: {title[:120]}"
    who = [w for w in who if w]
    return dict(title=re.sub(r"\s+", " ", re.sub("<[^>]+>", "", title)).strip()[:300], authors=(", ".join(who[:3]) + (" and others" if len(who) > 3 else ""))[:160], year=year, doi=doi, url="https://doi.org/" + doi,
                reviewed=bool(s["reviewed"]) and not (doi.startswith(SELF) or kind.lower() in ("posted-content", "preprint", "dataset", "software", "text"))), ""

def core(text):
    """Words and numbers of a text, in order: what two readings must have in common."""
    return [t[0] for t in AA.tokens_of({"text": text}) if t[1] in ("word", "numeral", "logogram")]
def short(v): return None if v is None else dict(label=v["label"], p=round(v["p"], 2))
def moves(rep):
    """What counts as moving the needle. Fixed before the first run.
    A word counts if a clue was gained or lost and it (a) passes 80% in either direction, (b) gets another most probable class or
    (c) shifts by STEP. A shift through the refitted usage vote alone is no evidence and never counts. A word that was not known before counts from 80%.
    A result counts if its wording changes. Sums that change are reported with a news item, but are not news alone."""
    out = []
    for m in rep["moved"]:
        a, b = m["before"], m["after"]
        if m["why"] in ("usage vote only", "rate counted anew"): continue
        if a is None: hit = b["p"] >= .8
        elif b is None: hit = a["p"] >= .8
        else: hit = (a["p"] >= .8) != (b["p"] >= .8) or a["label"] != b["label"] or abs(a["p"] - b["p"]) >= STEP
        if hit: out.append(dict(word=m["word"], before=short(a), after=short(b), why=m["why"]))
    res = [dict(name=k, before=q["before"]["result"], after=q["after"]["result"]) for k, q in rep["questions"].items() if q["result_changes"]]
    sums = [dict(word=w, before=(t["before"] or [0, 0])[:2], after=(t["after"] or [0, 0])[:2]) for w, t in rep["totals_changed"].items() if (t["before"] or [0, 0])[:2] != (t["after"] or [0, 0])[:2]]
    return dict(words=sorted(out, key=lambda m: -abs((m["after"] or {"p": 0})["p"] - (m["before"] or {"p": 0})["p"])), results=res, sums=sums)
def names(L): return L[0] if len(L) == 1 else ", ".join(L[:-1]) + " and " + L[-1]

def main():
    scan = json.load(open(sys.argv[1])); held_path = sys.argv[2] if len(sys.argv) > 2 else None; data = lambda f: json.load(open(f"{ROOT}/data/{f}.json"))
    finds, news, watch = data("new_finds"), data("news"), data("watch"); date = dt.date.fromisoformat(scan["date"]).isoformat(); held, new, trials, papers = [], [], [], []
    seen = {s["doi"] for s in watch["seen"]}; done = {tuple(t) for t in watch["tried"]}; corpus = {o["id"]: o for o in data("objects")}; earlier = {f["id"]: f for f in finds}
    def hold(what, why, s):   # reported to a person once, not every month
        key = f"{what[:200]} | {s.get('title')}"
        if key not in watch["held"]: watch["held"].append(key); held.append(f"{what}\n  why it was held: {why}\n  source: {s.get('title')} ({s.get('year')}), {s.get('doi') or s.get('url')}, {s.get('where')}")
    for x in scan["finds"]:
        name = f"Text {x['id']} ({x['site']}, {x['support']}): {x['text']}"; src, why = record(x["source"])
        if not src: hold(name, why, x["source"]); continue
        try: d = AA.normalise({k: x[k] for k in ("id", "site", "support", "period", "scribe", "findspot", "text") if x.get(k)}); c1 = core(x["text"]); c2 = core(x["second"]["text"]) if x.get("second", {}).get("found") else None
        except SystemExit as e: hold(name, str(e), x["source"]); continue
        i = d["id"]
        if not re.fullmatch(r"[A-Za-z0-9+.()/ -]{2,30}", i) or len(d["tokens"]) > 400: hold(name, "unusual id or length", x["source"]); continue
        if i in earlier and core(earlier[i]["text"]) == c1: continue
        if i in corpus and not x["corrects_known"]: continue
        if not src["reviewed"]: hold(name, "not peer-reviewed: a preprint, a self-published file, or judged so by the search", x["source"]); continue
        if c2 is None: hold(name, "the second reading could not open the source or did not find the text", x["source"]); continue
        if c1 != c2: hold(name, f"the two readings differ; second: {x['second']['text']}", x["source"]); continue
        if d["site"] not in {o["site"] for o in corpus.values()}: hold(name, f"new site '{d['site']}': check the spelling and add its place on the map", x["source"]); continue
        if i in {n["id"] for n, _ in new}: continue
        new.append((d, dict(id=i, site=d["site"], support=d["support"], period=d["period"], scribe=d["scribe"], findspot=d["findspot"], text=x["text"], corrects=i in corpus, added=date, source=dict(src, where=x["source"]["where"][:120]))))
    for x in scan["identifications"]:
        name = f"{x['word']} as a {x['class']}"; src, why = record(x["source"])
        if not src: hold(name, why, x["source"]); continue
        if (AA.tidy(x["word"]), x["class"]) in done: continue
        if not src["reviewed"]: hold(name, "a preprint or a self-published file", x["source"]); continue
        if not x.get("second", {}).get("found") or x["second"]["class"] != x["class"]: hold(name, f"the second reading does not confirm it: {x.get('second')}", x["source"]); continue
        trials.append((x, src))
    for x in scan["papers"]:
        src, why = record(x["source"])
        if src and src["doi"] and src["doi"] not in seen: papers.append(src)
        elif not src and x["source"]["title"] not in {s["title"] for s in watch["seen"]}: hold("Paper", why, x["source"])

    items = []; old = [AA.normalise({k: v for k, v in f.items() if k in AA.FIELDS and v}) for f in finds]
    if new or trials:
        work = AA.make_work(tempfile.mkdtemp(prefix="monthly_")); before = AA.replay(work, add=old or None); docs = [d for d, _ in new]; now = [d for d in old if d["id"] not in {n["id"] for n in docs}] + docs
        if new:
            after = AA.replay(work, add=now); mv = moves(AA.compare(before, after, docs)); before = after; ids = [f["id"] for _, f in new]; hit = mv["words"] or mv["results"]
            finds = [f for f in finds if f["id"] not in ids] + [f for _, f in new]
            if hit:
                n = len(mv["words"]); what = f"{n} word{'s' if n != 1 else ''}" if n else "a result"
                items.append(dict(id=date + "-finds", date=date, kind="find", title=f"New text{'s' if len(ids) > 1 else ''}: {names(ids[:4])}" + (f" and {len(ids) - 4} more" if len(ids) > 4 else "") + f" change{'' if len(ids) > 1 else 's'} {what}", objects=ids, sources=[f["source"] for _, f in new], **mv))
        for k, (x, src) in enumerate(trials):
            try: K, _ = AA.identifications(f"{x['word']}={x['class']}", None, now)
            except SystemExit as e: hold(f"{x['word']} as a {x['class']}", str(e), x["source"]); continue
            w = next(iter(K)); rep = AA.compare(before, AA.replay(work, add=now or None, known=K)); mv = moves(rep); mv["words"] = [m for m in mv["words"] if m["word"] != w]; watch["tried"].append([w, x["class"]])
            if mv["words"] or mv["results"]: items.append(dict(id=f"{date}-{k}-{w}", date=date, kind="identification", title=f"If {w} is a {x['class'] if x['class'] in ('person', 'place') else x['class'] + ' term'}, other words change", word=w, **{"class": x["class"]}, sources=[src], **mv))
    known = {(s["doi"], s["title"]) for s in watch["seen"]}
    for s in [f["source"] for _, f in new] + [t[1] for t in trials] + papers:
        if (s["doi"], s["title"]) not in known: known.add((s["doi"], s["title"])); watch["seen"].append(dict({k: s[k] for k in ("title", "authors", "year", "doi", "url", "reviewed")}, listed=date))
    watch["checked"] = date
    for f, v in (("new_finds", finds), ("news", items + news), ("watch", watch)): json.dump(v, open(f"{ROOT}/data/{f}.json", "w"), ensure_ascii=False, indent=1); open(f"{ROOT}/data/{f}.json", "a").write("\n")
    if held_path and held:   # a zero-width space keeps web text from notifying anyone on GitHub; the fence keeps it plain
        body = "\n\n".join(held).replace("`", "'").replace("@", "@\u200b")[:55000]
        open(held_path, "w").write(f"The monthly search of {date} found these, and did not publish them. The text below was collected from the web by an AI model and is not checked.\n\n```text\n{body}\n```\n")
    print(f"taken in: {len(new)} texts; tried: {len(trials)} identifications; news items: {len(items)}; papers listed: {len(papers)}; held for a person: {len(held)}")
if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    main()
