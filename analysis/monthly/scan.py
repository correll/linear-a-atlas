"""Monthly search for new Linear A data, first half: Claude searches the web and reports what it found as JSON.

Every new text and every proposed identification is then read a second time in a new session, which is told where to look
but not what the first one read. analysis/monthly/update.py takes over from there. This half holds the Claude token and
reads the web, so it can neither run commands nor see or write files; update.py can write, and never sees the token.

  python analysis/monthly/scan.py OUT.json      needs ANTHROPIC_API_KEY or CLAUDE_CODE_OAUTH_TOKEN, or a login of the claude command
"""
import json, os, subprocess, sys, tempfile, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
CLAUDE = os.environ.get("CLAUDE_BIN", "claude"); MODEL = os.environ.get("ATLAS_MODEL") or "claude-opus-5-6"
CLASSES = ["person", "place", "transaction", "religious"]; MOST = 8   # second readings per month
S = {"type": "string"}
SOURCE = {"type": "object", "additionalProperties": False, "required": ["title", "authors", "year", "doi", "url", "where", "reviewed"],
          "properties": dict(title=S, authors=S, year={"type": "integer"}, venue=S, doi=S, url=S, where=dict(S, description="page, figure or catalogue number"), reviewed={"type": "boolean"})}
def lst(req, **p): return {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": req, "properties": p}}
SCAN = {"type": "object", "additionalProperties": False, "required": ["finds", "identifications", "papers"], "properties": dict(
    finds=lst(["id", "site", "support", "text", "corrects_known", "source", "note"], id=S, site=S, support=S, period=S, scribe=S, findspot=S, text=S, corrects_known={"type": "boolean"}, source=SOURCE, note=S),
    identifications=lst(["word", "class", "source", "note"], word=S, **{"class": dict(S, enum=CLASSES)}, source=SOURCE, note=S),
    papers=lst(["source", "note"], source=SOURCE, note=S))}
READ_TEXT = {"type": "object", "additionalProperties": False, "required": ["found", "text"], "properties": dict(found={"type": "boolean"}, text=S)}
READ_WORD = {"type": "object", "additionalProperties": False, "required": ["found", "class"], "properties": {"found": {"type": "boolean"}, "class": dict(S, enum=CLASSES + ["other", ""])}}

def ask(prompt, schema, budget):
    """One session with web search and web reading only, in an empty folder."""
    env = {k: v for k, v in os.environ.items() if v or k not in ("ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN")}
    cmd = [CLAUDE, "-p", "--model", MODEL, "--output-format", "json", "--json-schema", json.dumps(schema), "--tools", "WebSearch,WebFetch", "--allowedTools", "WebSearch,WebFetch",
           "--permission-mode", "dontAsk", "--safe-mode", "--strict-mcp-config", "--no-session-persistence", "--max-budget-usd", str(budget)]
    with tempfile.TemporaryDirectory() as empty: r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=empty, env=env, timeout=2400)
    try: out = json.loads(r.stdout)
    except ValueError: raise SystemExit(f"claude gave no JSON (exit {r.returncode}): {(r.stderr or r.stdout)[-600:]}")
    if out.get("is_error") or not isinstance(out.get("structured_output"), dict): raise SystemExit(f"claude did not finish: {out.get('subtype')}: {str(out.get('result'))[:600]}")
    return out["structured_output"], out.get("total_cost_usd") or 0

def main():
    data = lambda f: json.load(open(f"{ROOT}/data/{f}.json")); watch = data("watch"); today = dt.date.today()
    since = dt.date.fromisoformat(watch["checked"]) - dt.timedelta(days=90)   # indexes and repositories lag, so the search looks back further than the last run
    ids = [o["id"] for o in data("objects")] + [f["id"] for f in data("new_finds")]
    fill = dict(since=since.isoformat(), today=today.isoformat(), seen="\n".join("- " + s["title"] for s in watch["seen"]) or "- nothing yet", ids=", ".join(ids))
    p = open(HERE + "/scan_prompt.md").read()
    for k, v in fill.items(): p = p.replace("{" + k + "}", v)
    scan, cost = ask(p, SCAN, 10); todo = [("find", x) for x in scan["finds"]] + [("word", x) for x in scan["identifications"]]
    for kind, x in todo[:MOST]:
        s = x["source"]; q = open(HERE + "/read_prompt.md").read()
        task = (f"Object: {x['id']}, {x['support']}, {x['site']}. Copy its Linear A text sign by sign into `text`: signs of a word joined by hyphens in capitals (KU-RO), words, numbers and goods signs separated by spaces, ' | ' for a divider, ' / ' for a new line, fractions as 1/2, unvalued signs as *301, damaged words with their bracket."
                if kind == "find" else f"The Linear A word {x['word']}: what does the author argue it is? `class` is person (a personal name), place, transaction, religious, or other.")
        for k, v in dict(title=s["title"], year=str(s["year"]), doi=s["doi"] or "none", url=s["url"], where=s["where"] or "not given", task=task).items(): q = q.replace("{" + k + "}", v)
        try: x["second"], c = ask(q, READ_TEXT if kind == "find" else READ_WORD, 2); cost += c
        except (SystemExit, subprocess.TimeoutExpired) as e: x["second"] = {"found": False}; print(f"second reading failed: {str(e)[:300]}", file=sys.stderr)
    json.dump(dict(scan, date=today.isoformat(), model=MODEL), open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    print(f"{len(scan['finds'])} texts, {len(scan['identifications'])} identifications, {len(scan['papers'])} papers; {cost:.2f} USD at API prices")
if __name__ == "__main__":
    if len(sys.argv) != 2: raise SystemExit(__doc__)
    main()
