"""Z192: proto-cuneiform known-answer test of the goods-inventory idea (plan Y4). Proto-cuneiform meanings were recovered
largely from number systems and context, so it is the closest known-answer case to Linear A. Data: CDLI bulk ATF
(cdliatf_unblocked.atf, github.com/cdli-gh/data), texts with '#atf: lang qpc'. Occurrence = the first non-numeral sign
after a block of numerals on a line ('3(N14) 2(N01) , GAR'); signs with 2+ occurrences enter. Observables: measured =
the numeral block contains a sub-unit of the grain capacity system (N24-N30, N39); size = counted units (N01=1, N14=10,
N34=60, N45=600, N48=3600); no sex marks. Lore: data/lore/uruk/goods_inventory.json (written before any text was seen).
Known answer: standard sign meanings (GOLD below, by sign base without ~variant / @modifier). Scoring as Z164 (exact
assignment, greedy, M1 top-3), against 500 lore shuffles. Primary arm WITH abundance (uncontaminated here).
Usage: z192.py <path to cdliatf_unblocked.atf>;  z192.py --selftest"""
import os, sys, re, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z164 as A
LORE = json.load(open(B.ROOT + "/data/lore/uruk/goods_inventory.json"))["present"]
GOLD = {"SZE": "barley", "ZIZ2": "emmer", "GAR": "bread", "KASZ": "beer", "KU6": "fish", "UDU": "sheep", "U8": "ewe",
        "UDUNITA": "ram", "UD5": "goat", "GU4": "cattle", "SZAH2": "pig", "SAL": "woman", "KUR": "man", "TUG2": "cloth", "SIG2": "wool"}
FRAC = {"N24", "N25", "N26", "N27", "N28", "N29", "N30", "N39"}; VAL = {"N01": 1, "N14": 10, "N34": 60, "N45": 600, "N48": 3600}
NUM = re.compile(r"^(\d+)\((N\d+)[^)]*\)$")
def base(t): return re.split(r"[~@#?!*]", t.strip("[]<>()|"))[0]
def texts(path):
    cur, lang = [], None
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        if line.startswith("&"):
            if cur and lang == "qpc": yield cur
            cur, lang = [], None
        elif line.startswith("#atf:") and "lang" in line: lang = (line.split("lang", 1)[1].strip().split() or [""])[0]   # parser fix 12 Dec: some CDLI texts have an empty "#atf: lang" line
        elif re.match(r"^\d+[\.\w']*\.\s", line): cur.append(line.split(".", 1)[1] if False else re.sub(r"^\S+\s+", "", line))
    if cur and lang == "qpc": yield cur
def build(path):
    occ = []
    for k, lines in enumerate(texts(path)):
        for ln in lines:
            toks = [t for t in re.split(r"[\s,]+", ln) if t and t not in ("...", "x", "X")]
            i = 0; nums = []
            while i < len(toks) and NUM.match(toks[i].strip("[]#?!")): nums.append(NUM.match(toks[i].strip("[]#?!")).groups()); i += 1
            if not nums or i >= len(toks): continue
            s = base(toks[i])
            if not s or NUM.match(s): continue
            v = sum(int(n) * VAL.get(c, 0) for n, c in nums); frac = any(c in FRAC for _, c in nums)
            occ.append(dict(s=s, doc=k, meas="measured" if frac else "count", size=B.size(v) if v >= 1 else None, sexed=False))
    by = collections.Counter(o["s"] for o in occ)
    return [o for o in occ if by[o["s"]] >= 2]
def run(occ):
    A.GOLD = GOLD; rng = random.Random(192); out = {}
    sze = [o for o in occ if o["s"] == "SZE"]; out["gate_sze_measured_share"] = round(float(np.mean([o["meas"] == "measured" for o in sze])), 3) if sze else None
    out["n_occurrences"] = len(occ); out["n_signs"] = len({o["s"] for o in occ}); out["gold_found"] = sorted({o["s"] for o in occ} & set(GOLD))
    for ab in (True, False):
        r = A.scores(*A.unary(occ, LORE, ab)); sh = []
        for _ in range(500):
            keys = sorted(LORE); specs = [LORE[k] for k in keys]; rng.shuffle(specs); sh.append(A.scores(*A.unary(occ, dict(zip(keys, specs)), ab)))
        r["shuffled"] = {k: {"mean": round(float(np.mean([x[k] for x in sh])), 3), "q95": round(float(np.quantile([x[k] for x in sh], .95)), 3),
                             "p": (sum(x[k] >= r[k] for x in sh) + 1) / 501} for k in ("exact", "greedy", "m1")}
        out["with_abundance" if ab else "no_abundance"] = r
    return out
SELF = """&P999001 = synthetic self-test
#atf: lang qpc
@obverse
1. 3(N14) 2(N01) , SZE~a
2. 1(N01) 2(N39~a) , SZE~a
3. 5(N14) , GAR
4. 2(N14) , UDU~a
&P999002 = synthetic, other language
#atf: lang sux
1. 3(disz) udu
&P999003 = synthetic self-test 2
#atf: lang qpc
1.a. 4(N01) , GAR
1.b. 6(N01) , UDU~a EN~a
2. 1(N34) 1(N24) , SZE~a#
"""
if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        import tempfile
        f = tempfile.NamedTemporaryFile("w", suffix=".atf", delete=False); f.write(SELF); f.close(); occ = build(f.name); os.unlink(f.name)
        print([(o["s"], o["meas"], o["size"]) for o in occ])
        assert [(o["s"], o["meas"]) for o in occ] == [("SZE", "count"), ("SZE", "measured"), ("GAR", "count"), ("UDU", "count"), ("GAR", "count"), ("UDU", "count"), ("SZE", "measured")], "parser self-test failed"
        print("selftest ok"); sys.exit()
    occ = build(sys.argv[1]); out = run(occ); print(json.dumps(out, indent=1, ensure_ascii=False))
    json.dump(out, open(B.ROOT + "/data/z192_proto_cuneiform.json", "w"), indent=1, ensure_ascii=False)
