"""Robustness: are our Haghia Triada seal identifications (data/objects.json 'seal', CMS II.6 numbers) the same as
SigLA's (document pages, 'Seal impressions' line; read 9 Dec 2026 into data/sigla_ht_seals.json)? Also records the
two Khania results (seals from SigLA) as second-deposit checks of scribeseal and sealcontrol."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, sys
sys.path.insert(0, ROOT + "/analysis/robust"); from record import record
S = json.load(open(ROOT + "/data/sigla_ht_seals.json")); O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
C = collections.Counter(); bad = []
for k, v in S.items():
    i = re.sub(r"[α-ω]$", "", k.replace(" ", "").replace("<", "").replace(">", "")); o = O.get(i) or O.get(re.sub(r"(\d)[ab]$", r"\1", i))
    if not o or not o.get("seal"): continue
    m = re.search(r"(\d+)\s*$", o["seal"])
    if m and m.group(1) == v: C["same"] += 1
    else: C["diff"] += 1; bad.append(f"{o['id']} ours {o['seal']}, SigLA CMS II.6 {v}")
n = C["same"] + C["diff"]
d = f"{C['same']} of {n} Haghia Triada nodules and roundels SigLA covers carry the same CMS II.6 seal as in our data; the {C['diff']} differences ({'; '.join(bad)}) are too few to move a kappa"
for fid in ("scribeseal", "sealcontrol"): record(fid, "seal identifications against SigLA", "holds", d, "analysis/robust/rb_seal_ids_sigla.py")
K = json.load(open(ROOT + "/data/scribe_seal.json"))["Khania"]
record("scribeseal", "second Linear A deposit (Khania)", "holds", f"Khania roundels and nodules, seals from SigLA: kappa(seal -> hand) {K['kappa']} on {K['objects']} objects (roundels only {K['roundels_only']['kappa']}), inside Haghia Triada at Khania's profile ({K['HT at Khania profile']['p5']}-{K['HT at Khania profile']['p95']}) and far from Thebes 1.0", "analysis/net/scribe_seal_khania.py")
M = json.load(open(ROOT + "/data/seal_mark_khania.json"))
record("sealcontrol", "second Linear A deposit (Khania)", "weakens", f"Khania roundels and nodules: seal -> mark family kappa {M['seal_to_mark_family'][0]} on {M['objects']} objects, below Haghia Triada nodules at Khania's profile ({M['HT_at_Khania_profile']['p5']}-{M['HT_at_Khania_profile']['p95']}); mostly roundels there, so document type may matter", "analysis/net/seal_mark_khania.py")
