"""Collect paper texts from saved browser tool results (single or newline-joined JSON objects)."""
import json, glob, base64, subprocess, os, re
dec = json.JSONDecoder()
done = set(x[:-4] for x in os.listdir("texts"))
errs = json.load(open("errors.json")) if os.path.exists("errors.json") else {}
chunks = {}
def handle(o):
    i = o.get("id")
    if not i: return
    if o.get("text") and len(o["text"]) > 2000:
        if i not in done:
            open(f"texts/{i}.txt", "w").write(o["text"]); done.add(i); print("text", i, o.get("pages"), len(o["text"]))
        errs.pop(i, None)
    elif "c" in o:
        chunks.setdefault(i, {})[o.get("i", 0)] = o["c"]
    elif o.get("err") and i not in done:
        errs[i] = o
for f in sorted(glob.glob("/tmp/claude-tool-results/*/*"), key=os.path.getmtime):
    if not (f.endswith(".json") or f.endswith(".txt")): continue
    try: top = json.load(open(f))
    except Exception: continue
    for it in (top if isinstance(top, list) else [top]):
        t = it.get("text", "") if isinstance(it, dict) else ""
        k = t.find('"')
        if k < 0: continue
        try: s, _ = dec.raw_decode(t[k:])
        except Exception: continue
        if not isinstance(s, str): continue
        for line in s.strip().split("\n"):
            line = line.strip()
            if line.startswith('{"id"'):
                try: handle(json.loads(line))
                except Exception: pass
for i, parts in chunks.items():
    if i in done: continue
    data = base64.b64decode("".join(parts[k] for k in sorted(parts)))
    if data[:5] == b"%PDF-":
        open(f"pdfs/{i}.pdf", "wb").write(data)
        subprocess.run(["pdftotext", "-layout", f"pdfs/{i}.pdf", f"texts/{i}.txt"])
        done.add(i); errs.pop(i, None); print("pdf", i)
json.dump(errs, open("errors.json", "w"), indent=0)
print("texts:", len(done), "| errors:", {k: v.get("err") for k, v in errs.items()})
