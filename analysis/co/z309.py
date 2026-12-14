"""Z309 (key data/z309_key.json): what one tablet is worth. 40 documents (seed 309) are each left out of the corpus,
the evidence store is replayed without them (analysis/add_artifact.py) and compared with the full store.
Run in chunks: python analysis/co/z309.py FROM TO (indices into the sample); python analysis/co/z309.py summary.
Partial results: data/z309_parts/<id>.json; result: data/z309_result.json."""
import os, sys, json, random, statistics
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"; sys.path.insert(0, ROOT + "/analysis")
import add_artifact as AA
import aegean
docs = sorted(((d.id, sum(1 for t in d.tokens if t.kind.value == "word" and "-" in t.text)) for d in aegean.load("lineara")), key=lambda x: x[0])
pool = [i for i, n in docs if n >= 3]; NW = dict(docs)
sample = random.Random(309).sample(pool, 40)
PD = ROOT + "/data/z309_parts"; os.makedirs(PD, exist_ok=True)
fn = lambda i: PD + "/" + "".join(c if c.isalnum() else "_" for c in i) + ".json"
if sys.argv[1] != "summary":
    work = os.environ.get("WORK") or __import__("tempfile").mkdtemp(prefix="z309_"); AA.make_work(work)
    bf = work + "/base_store.json"
    if os.path.exists(bf): base = json.load(open(bf))
    else: base = AA.replay(work); json.dump(base, open(bf, "w"))
    for i in sample[int(sys.argv[1]):int(sys.argv[2])]:
        if os.path.exists(fn(i)): continue
        doc = AA.normalise(AA.export(i)); without = AA.replay(work, drop=[i]); rep = AA.compare(without, base, [doc])
        ws = {t[0] for t in doc["tokens"] if t[1] == "word" and "-" in t[0]}
        st = [w for w in sorted(ws) if w in without["ledger"] and without["ledger"][w]["label_p"] >= .8]
        rep["stability"] = dict(words=st, kept=[w for w in st if base["ledger"][w]["label"] == without["ledger"][w]["label"]])
        json.dump(rep, open(fn(i), "w"), indent=1, ensure_ascii=False); print(i, rep["words_moved"], len(rep["newly_at_80"]), flush=True)
else:
    R = {i: json.load(open(fn(i))) for i in sample if os.path.exists(fn(i))}
    rows = [dict(id=i, word_tokens=NW[i], words_moved=r["words_moved"], newly_at_80=len(r["newly_at_80"]), no_longer_at_80=len(r["no_longer_at_80"]), relabelled=len(r["relabelled"]),
                 bits=round(r["bits_after"] - r["bits_before"], 1), stable=len(r["stability"]["kept"]), stable_of=len(r["stability"]["words"])) for i, r in R.items()]
    def rho(x, y):
        rk = lambda v: [sorted(range(len(v)), key=lambda j: v[j]).index(k) for k in range(len(v))]
        def avg(v):
            o = sorted(range(len(v)), key=lambda j: v[j]); r = [0.0] * len(v); a = 0
            while a < len(o):
                b = a
                while b + 1 < len(o) and v[o[b + 1]] == v[o[a]]: b += 1
                for k in range(a, b + 1): r[o[k]] = (a + b) / 2
                a = b + 1
            return r
        rx, ry = avg(x), avg(y); mx, my = statistics.mean(rx), statistics.mean(ry)
        den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** .5
        return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / den if den else 0.0
    x = [r["word_tokens"] for r in rows]; y = [r["bits"] for r in rows]; r0 = rho(x, y); rng = random.Random(309); ge = 0
    for _ in range(10000):
        z = y[:]; rng.shuffle(z); ge += rho(x, z) >= r0
    kept = sum(r["stable"] for r in rows); of = sum(r["stable_of"] for r in rows); med = statistics.median(r["newly_at_80"] for r in rows)
    out = dict(test="Z309", documents=len(rows), sample_pool=len(pool), median_words_moved=statistics.median(r["words_moved"] for r in rows), median_newly_at_80=med,
               max_newly_at_80=max(r["newly_at_80"] for r in rows), documents_bringing_none=sum(r["newly_at_80"] == 0 for r in rows), median_bits=statistics.median(y), mean_bits=round(statistics.mean(y), 1),
               total_relabelled=sum(r["relabelled"] for r in rows), total_no_longer_at_80=sum(r["no_longer_at_80"] for r in rows),
               stability=dict(kept=kept, of=of, share=round(kept / of, 3) if of else None), rho_bits_vs_tokens=round(r0, 3), rho_p=round((ge + 1) / 10001, 4),
               P1=bool(of and kept / of >= .9), P2=bool(med <= 3), P3=bool(r0 >= .3 and (ge + 1) / 10001 < .05), rows=sorted(rows, key=lambda r: -r["bits"]))
    json.dump(out, open(ROOT + "/data/z309_result.json", "w"), indent=1, ensure_ascii=False); print({k: v for k, v in out.items() if k != "rows"})
