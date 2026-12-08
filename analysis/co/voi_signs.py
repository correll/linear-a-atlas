"""Plan P5, value of information: which undeciphered sign would unlock most? Linear A signs without an agreed sound
value (written *NNN in the transcription; the *3xx range and a few others inside words). For each: the word types and
tokens it occurs in, how many of those words already have a kind, whether it stands in formula words (where variants
could fix its value), and its positions in the word. Ranked by word types. Goods and vessel signs (co/tokens.py) are
left out. Writes data/voi_signs.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, re, sys
import aegean
sys.path.insert(0, ROOT + "/analysis/co"); from tokens import sign_class, LOGO
if __name__ == "__main__":
    led = json.load(open(ROOT + "/data/evidence.json"))["ledger"]; S = collections.defaultdict(lambda: dict(types=set(), tokens=0, pos=collections.Counter()))
    for d in aegean.load("lineara"):
        for t in d.tokens:
            if t.kind.value != "word" or "-" not in t.text or sign_class(t.text) == "sign": continue
            P = t.text.split("-")
            for i, p in enumerate(P):
                if re.match(r"^\*\d+[A-Z]?$", p) and not LOGO.match(p):
                    s = S[p]; s["types"].add(t.text); s["tokens"] += 1; s["pos"]["first" if i == 0 else "last" if i == len(P) - 1 else "middle"] += 1
    out = {}
    for sg, s in sorted(S.items(), key=lambda x: -len(x[1]["types"])):
        T = sorted(s["types"]); out[sg] = dict(word_types=len(T), tokens=s["tokens"], with_kind=sum(1 for w in T if w in led), formula_words=[w for w in T if led.get(w, {}).get("kind") == "religious"],
                                              positions=dict(s["pos"]), examples=T[:8])
    for sg, x in list(out.items())[:12]: print(sg, x["word_types"], x["tokens"], x["with_kind"], x["positions"], x["formula_words"][:3], x["examples"][:4])
    print(len(out), "signs;", sum(x["word_types"] for x in out.values()), "word types touched")
    json.dump(out, open(ROOT + "/data/voi_signs.json", "w"), indent=1, ensure_ascii=False)
