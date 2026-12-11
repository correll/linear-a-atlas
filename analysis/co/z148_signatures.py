"""Z148 (pre-registered in CLAUDE.md before this code): concept signatures from concept DEFINITIONS, per occurrence.
No word is named here. Writes data/_scratch/z148_signatures.json: per recurring word, counts of occurrences carrying
each signature, and the concepts each signature matches.
  sum        amount (2+) equals the sum of the 2+ entries right before it, or of 2+ earlier sums on the document
  after_sum  amount smaller than an earlier sum on the same document
  head_nosum heading word with an amount that is not a sum
  slot2..slot5  position in a dedication clause counted from a word containing the verb root I-*301 (verb = slot 1)
  fused      the word was written fused with a goods sign
  goodsign   directly followed by the same goods sign on 2+ documents"""
import os, re, json, collections
import aegean
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
D = json.load(open(ROOT + "/data/_scratch/z147_data.json")); REC = set(D["types_info"])
CON = json.load(open(ROOT + "/data/lore_statements.json"))["concepts"]
OFFER = [c for c in CON["religious"] if c.startswith("offering:")]
GOODS = [c for c in CON["accounts"] if c.startswith("food:")] + ["animal", "cloth/wool", "vessel", "metal", "aromatic"]
MATCH = {"sum": ["total"], "after_sum": ["owed"], "head_nosum": ["assessment", "balance"], "slot2": ["origin:place"],
         "slot3": ["offerer"], "slot4": OFFER, "slot5": [c for c in CON["religious"] if c.startswith("deity:")] + ["epithet"],
         "fused": OFFER + GOODS, "goodsign": GOODS}
FUSE = re.compile(r"^(.+)-(OLE|OLIV|VIN|GRA|CYP)$"); ok = lambda w: "-" in w and not re.search(r"[\[\]?]", w)
cnt = collections.defaultdict(collections.Counter); nocc = collections.Counter(); signdocs = collections.defaultdict(lambda: collections.defaultdict(set))
for d in aegean.load("lineara"):
    T = []
    for t in d.tokens:
        k = t.kind.value
        if k not in ("word", "numeral", "logogram"): continue
        m = FUSE.match(t.text) if k == "word" else None
        if m: T += [("word", m.group(1), True), ("logogram", m.group(2), False)]
        else: T.append((k, t.text, False))
    # entries: (index of the token that heads it, amount)
    ent = []; i = 0
    while i < len(T):
        k, x, _ = T[i]
        if k in ("word", "logogram"):
            j = i + 1; v = None
            while j < len(T) and T[j][0] == "logogram" and k == "word": j += 1
            while j < len(T) and T[j][0] == "numeral":
                mm = re.match(r"\d+", T[j][1])
                if mm: v = (v or 0) + int(mm.group())
                j += 1
            if v is not None: ent.append((i, v))
        i += 1
    amt = dict(ent); sums = []; flags = collections.defaultdict(set)
    for n, (i, v) in enumerate(ent):
        prev = [a for _, a in ent[:n]]
        isum = v >= 2 and any(sum(prev[-k:]) == v for k in range(2, len(prev) + 1))
        if not isum and len(sums) >= 2: isum = any(sum(sums[-k:]) == v for k in range(2, len(sums) + 1))
        if isum: flags[i].add("sum")
        elif any(s > v for s in sums): flags[i].add("after_sum")
        if isum: sums.append(v)
    words = [(i, x, f) for i, (k, x, f) in enumerate(T) if k == "word" and ok(x)]
    verb = None
    for n, (i, x, f) in enumerate(words):
        if "I-*301" in x: verb = n
        elif verb is not None and 2 <= n - verb + 1 <= 6:
            s = n - verb + 1; flags[i].add(f"slot{min(s, 5)}")
        if f: flags[i].add("fused")
        if n == 0 and i in amt and "sum" not in flags[i]: flags[i].add("head_nosum")
        if i + 1 < len(T) and T[i + 1][0] == "logogram": signdocs[x][re.split(r"[+:;\[\]]", T[i + 1][1])[0]].add(d.id)
    for i, x, f in words:
        if x not in REC: continue
        nocc[x] += 1
        for s in flags[i]: cnt[x][s] += 1
for x in REC:
    if any(len(v) >= 2 for v in signdocs[x].values()): cnt[x]["goodsign"] += 1
out = dict(match=MATCH, nocc=dict(nocc), counts={w: dict(c) for w, c in cnt.items() if c})
json.dump(out, open(ROOT + "/data/_scratch/z148_signatures.json", "w"), indent=1, ensure_ascii=False)
tot = collections.Counter(); [tot.update(c) for c in cnt.values()]; print("signature occurrences:", dict(tot))
for w in ["KU-RO", "PO-TO-KU-RO", "KI-RO", "JA-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-DA", "A-DU", "I-PI-NA-MA", "SI-RU-TE"]:
    print(w, nocc.get(w), dict(cnt.get(w, {})))
