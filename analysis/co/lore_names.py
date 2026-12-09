"""Step 45 (owner's direction, 8 Dec): traces of Cretan religious and mythical lore in the non-administrative
Linear A texts. Linear B holds no stories (only accounts), so the lore list has three layers, all spelled as the
syllabary would write them:
  cult    names of gods, shrines and cult words in the Linear B tablets (standard readings; Knossos-specific ones
          marked K: likely Minoan heritage)
  myth    names from Cretan myth and cult known from later Greek (Minos, Ariadne, Daidalos ...), in Linear B spelling
          by the usual spelling rules; these spellings are ours and approximate
  places  Cretan sacred mountains, caves and towns of the myths
Linear A texts are split into administrative (tablets, nodules, roundels) and other (stone vessels, cups, pins,
rings, graffiti). A Linear A word matches a lore name when it is the same; or the same but for the vowel of the
last sign (Linear A -u/-e against Greek -o/-a); or the name plus one more sign; or the name behind one of the
formula prefixes A-, JA-, I-. Null: Linear A sign values shuffled among the signs (2,000 times), same search.
Writes data/lore_names.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, random, re
import aegean
CULT = """pa-de:K pi-pi-tu-na:K qe-ra-si-ja:K da-pu2-ri-to:K di-ka-ta:K e-re-u-ti-ja:K a-mi-ni-so:K pa-ja-wo:K e-nu-wa-ri-jo:K e-ri-nu:K a-ta-na:K a-ne-mo:K da-da-re-jo:K pa-si-te-o:K
ma-na-sa po-ti-ni-ja da-ma-te ma-ri-ne-u di-wi-ja di-we di-wo i-je-re-ja ma-ka e-ra di-ri-mi-jo i-pe-me-de-ja pe-re-swa ko-ma-we-te-ja do-qe-ja qo-wi-ja po-se-da-o di-wo-nu-so e-ma-a2 a-re
ze-pu2-ro ti-ri-se-ro-e do-po-ta wa-na-ka a-te-mi-to ra-to te-o i-je-ro""".split()
MYTH = """mi-no mi-no-ta-u-ro a-ri-ja-da-na a-ri-ja-de-na pa-si-pa-a da-da-ro i-ka-ro e-u-ro-pa ra-da-ma-tu sa-pa-do sa-pe-do ta-ro pi-ri-to-ma-ti di-ku-tu-na we-ka-no ku-re-te ko-re-te
ka-ra-u-ko de-u-ka-ri-jo a-ka-ka-ri a-te-ri-jo i-do-me-ne-u me-ri-jo-ne ka-te-re-u a-do-ro-ke-o da-ku-tu-ro ra-pu-ri-to te-se-u pa-da-re-o mi-re-to ka-u-ko pa-si-pa-e""".split()
PLACES = "i-da di-ka-ta ko-no-so pa-i-to tu-ri-so ru-ki-to ku-do-ni-ja i-ta-no ra-su-to su-ki-ri-ta a-pa-ta-wa se-to-i-ja u-ta-no wi-na-to pa-ra-i-so ka-u-da ti-ri-to".split()
def norm(s): return s.lower().replace("₂", "2").replace("₃", "3")
def vow(x): return x[-1] if x and x[-1] in "aeiou" else (x[-2] if len(x) > 1 and x[-2] in "aeiou" else "")
def cons(x): return re.sub(r"[aeiou]\d?$", "", x)
def match(word, name):
    w, n = tuple(word), tuple(name)
    if w == n: return "same"
    if len(w) == len(n) and w[:-1] == n[:-1] and cons(w[-1]) == cons(n[-1]) and len(n) >= 2: return "last vowel differs"
    if len(w) == len(n) + 1 and w[:-1] == n and len(n) >= 3: return "name + one sign"
    if len(w) == len(n) + 1 and w[0] in ("a", "ja", "i") and w[1:] == n and len(n) >= 3: return "prefix + name"
    return None
if __name__ == "__main__":
    O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
    lore = {}
    for layer, L in (("cult", CULT), ("myth", MYTH), ("place", PLACES)):
        for x in L:
            nm, _, k = x.partition(":"); lore.setdefault(tuple(nm.split("-")), layer + (" (Knossos)" if k else ""))
    words = collections.defaultdict(lambda: dict(admin=0, other=0, docs=set()))
    for d in aegean.load("lineara"):
        g = O.get(d.id, {}).get("group", ""); adm = g == "Administrative clay"
        for w in d.words:
            s = tuple(norm(x) for x in w.signs)
            if len(s) >= 2 and all(re.fullmatch(r"[a-z]+\d?", x) for x in s): x = words[s]; x["admin" if adm else "other"] += 1; x["docs"].add(d.id)
    def search(W):
        hits = []
        for w in W:
            for n, layer in lore.items():
                m = match(w, n)
                if m: hits.append((w, n, layer, m))
        return hits
    H = search(words); signs = sorted({x for w in words for x in w}); rng = random.Random(1)
    def count(hits, W): return dict(all=len({h[0] for h in hits}), other=len({h[0] for h in hits if W[h[0]]["other"] > 0}), admin_only=len({h[0] for h in hits if W[h[0]]["other"] == 0}),
                                     strict=len({h[0] for h in hits if h[3] == "same" and len(h[0]) >= 3 or h[3] != "same" and len(h[1]) >= 3}))
    obs = count(H, words); null = collections.defaultdict(list); N = 2000
    for i in range(N):
        p = signs[:]; rng.shuffle(p); M = dict(zip(signs, p)); W2 = {tuple(M[x] for x in w): v for w, v in words.items()}
        c = count(search(W2), W2)
        for k, v in c.items(): null[k].append(v)
    # the place layer holds names already known to match (Phaistos, Sybrita, Setoia, Ida): a fair test uses cult and myth names only
    lore_all = dict(lore); lore = {n: l for n, l in lore.items() if not l.startswith("place")}
    Hc = search(words); obs_c = count(Hc, words); nc = collections.defaultdict(list); rng = random.Random(2)
    for i in range(N):
        p = signs[:]; rng.shuffle(p); M = dict(zip(signs, p)); W2 = {tuple(M[x] for x in w): v for w, v in words.items()}
        for k, v in count(search(W2), W2).items(): nc[k].append(v)
    cult_myth = dict(names=len(lore), observed=obs_c, shuffled_mean={k: round(sum(v) / N, 2) for k, v in nc.items()}, p={k: (sum(x >= obs_c[k] for x in v) + 1) / (N + 1) for k, v in nc.items()})
    lore = lore_all
    nother = sum(1 for v in words.values() if v["other"] > 0)
    out = dict(lore_names=len(lore), linear_a_words=len(words), words_on_non_administrative_objects=nother,
               cult_and_myth_only=cult_myth, observed=obs, shuffled_mean={k: round(sum(v) / N, 2) for k, v in null.items()}, p={k: (sum(x >= obs[k] for x in v) + 1) / (N + 1) for k, v in null.items()}, shuffles=N,
               matches=[dict(linear_a="-".join(w).upper(), lore="-".join(n), layer=layer, how=m, on_non_administrative=words[w]["other"], on_administrative=words[w]["admin"], documents=sorted(words[w]["docs"])[:6]) for w, n, layer, m in sorted(H, key=lambda h: (-words[h[0]]["other"], h[0]))])
    json.dump(out, open(ROOT + "/data/lore_names.json", "w"), indent=1, ensure_ascii=False)
    print({k: v for k, v in out.items() if k != "matches"})
    for m in out["matches"]: print(m["linear_a"], "~", m["lore"], "|", m["layer"], "|", m["how"], "| other", m["on_non_administrative"], "admin", m["on_administrative"], m["documents"][:3])
