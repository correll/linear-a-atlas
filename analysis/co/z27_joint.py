"""P31 Z27 (pre-registered 13:58Z; scoring weights written 14:05Z BEFORE any run): joint reading of all tablets with a
recurring word. Each recurring word gets one role (sentences.ROLES). Score = sum over uses of role expectations minus
rule penalties. Expectations are hand-set leaps of faith (no Linear B, not tuned on the known words):
  TOTAL      +3 if its number equals the sum of a run of 2+ earlier entries of the tablet; +1 if it is the last numbered
             phrase of its section; -2 per use in a heading slot or first on the tablet
  DEFICIT    +1 if a TOTAL word stands earlier on the same tablet
  HEADING    +1 per use in a heading slot or unnumbered phrase; R4 penalty otherwise
  PERSON     +0.5 per entry use with a whole number of 1-10 and no fraction
  GOODS      +0.5 per use with a fraction or a commodity sign in its phrase
  PLACE      +0.25 per use in a heading slot or unnumbered phrase
  GROUP, TRANSACTION, OCCASION  +0.25 per use (any slot); UNKNOWN 0
  Penalties: R1 (list mixes roles) -2 per offending tablet-list; R2 -2; R3 (total below its section) -2; R4 -2.
Search: simulated annealing + coordinate ascent from 20 random starts; best kept. Check: strict knowns hidden;
recovered = KU-RO, PO-TO-KU-RO -> TOTAL, KI-RO -> DEFICIT, crib persons -> PERSON, places -> PLACE. Null: word tokens
shuffled among all word positions (tablet layouts kept), 200 runs. Writes data/z27_joint.json (+ _null)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, random, collections, math, copy
sys.path.insert(0, ROOT + "/analysis/co"); from sentences import tablets, violations, ROLES
D, rec = tablets(1)
if _os.environ.get("ALT"):   # Z61 (pre-registered 15:4xZ): force one SigLA alternative reading: ALT=doc|old|new
    _doc, _old, _new = _os.environ["ALT"].split("|")
    for t in D:
        if t["id"] != _doc: continue
        for p in t["phrases"]:
            W = p["words"]
            for k, x in enumerate(W):
                if x != _old: continue
                if k + 1 < len(W) and x + "-" + W[k + 1] == _new: W[k:k + 2] = [_new]
                elif k > 0 and W[k - 1] + "-" + x == _new: W[k - 1:k + 1] = [_new]
                else: W[k] = _new
                break
            p["entry"] = W[-1] if p["numbered"] else None; p["heads"] = W[:-1] if p["numbered"] else W
if _os.environ.get("AUDIT"):   # Z70 (pre-registered 15:5xZ): keep only tablets where GORILA and lineara agree exactly (Navarre audit matrix)
    _M = json.load(open(_os.path.expanduser("~/mnt/Downloads/linear-a-corpora/navarre-linear-a/corpus_audit_matrix.json")))["entries"]
    _LV = {(e.get("younger_id") or e["our_id"].replace(" ", "")): e["agreement_level"] for e in _M}
    D = [t for t in D if _LV.get(t["id"]) == "exact"]
if _os.environ.get("DROPRAND"):   # Z70 size-matched control: drop as many random tablets as AUDIT drops
    _M = json.load(open(_os.path.expanduser("~/mnt/Downloads/linear-a-corpora/navarre-linear-a/corpus_audit_matrix.json")))["entries"]
    _LV = {(e.get("younger_id") or e["our_id"].replace(" ", "")): e["agreement_level"] for e in _M}
    _n = (int(round(float(_os.environ["DROPFRAC"]) * len(D))) if _os.environ.get("DROPFRAC") else sum(1 for t in D if _LV.get(t["id"]) != "exact")); _r = random.Random(int(_os.environ["DROPRAND"]))   # Z73: DROPFRAC
    _drop = set(_r.sample([t["id"] for t in D], _n)); D = [t for t in D if t["id"] not in _drop]
src = open(ROOT + "/analysis/co/z9_subset_sums.py").read()
def sumhit(vals, v):
    return any(abs(sum(vals[a:b]) - v) < 1e-6 for a in range(len(vals)) for b in range(a + 2, len(vals) + 1))
def uses_of(D):
    U = collections.defaultdict(list)
    for t in D:
        P = t["phrases"]; num = [p for p in P if p["numbered"]]; seen_total = []
        sec_last = set(); cur = []
        for p in P:
            if p["numbered"]: cur.append(p["i"])
            else:
                if cur: sec_last.add(cur[-1])
                cur = []
        if cur: sec_last.add(cur[-1])
        for p in P:
            for w in p["heads"]:
                if w in rec: U[w].append(dict(t=t["id"], slot="head", first=p["i"] == 0))
            w = p["entry"]
            if w and w in rec:
                prev = [q["value"] for q in num if q["i"] < p["i"] and q["value"] is not None]
                U[w].append(dict(t=t["id"], slot="entry", first=p["i"] == 0, sumhit=p["value"] is not None and sumhit(prev, p["value"]),
                                 last=p["i"] in sec_last, small=p["value"] is not None and float(p["value"]).is_integer() and 1 <= p["value"] <= 10,
                                 frac=p["value"] is not None and not float(p["value"]).is_integer(), comm=bool(p["logs"])))
    return U
def unary(U):
    S = {}
    for w, L in U.items():
        s = dict.fromkeys(ROLES, 0.0)
        for u in L:
            h = u["slot"] == "head"
            if _os.environ.get("RULES") == "v3":   # Z31: the 'last in section' bonus only together with a sum match
                s["TOTAL"] += (-2 if (h or u["first"]) else (4 if u.get("sumhit") and u.get("last") else 3 if u.get("sumhit") else 0))
            else:
                s["TOTAL"] += (-2 if (h or u["first"]) else 3 * u.get("sumhit", False) + 1 * u.get("last", False))
            s["HEADING"] += 1 if h else -2
            s["PERSON"] += 0.5 if (not h and u.get("small")) else 0
            s["GOODS"] += 0.5 if (not h and (u.get("frac") or u.get("comm"))) else 0
            s["PLACE"] += 0.25 if h else 0
            for r in ("GROUP", "TRANSACTION", "OCCASION"): s[r] += 0.25
        S[w] = s
    if _os.environ.get("ENDP"):   # Z103 (pre-registered 19:4xZ): final-sign prior for HEADING, estimated leaving the word out
        _hc = collections.defaultdict(lambda: [0, 0]); _own = {}
        for w, L in U.items():
            h = sum(1 for u in L if u["slot"] == "head"); e = len(L) - h; _own[w] = (h, e)
            _hc[w.split("-")[-1]][0] += h; _hc[w.split("-")[-1]][1] += e
        for w in S:
            h0, e0 = _hc[w.split("-")[-1]]; h, e = _own[w]; h0 -= h; e0 -= e
            lo = math.log((h0 + 1) / (e0 + 1)) - math.log((sum(v[0] for v in _hc.values()) + 1) / (sum(v[1] for v in _hc.values()) + 1))
            S[w]["HEADING"] += max(-2.0, min(2.0, lo))
    if _os.environ.get("LORE"):   # Z80 (pre-registered 16:0xZ): lore candidate pairs (notes/lore-fabric.md) as a soft prior
        for w, rs in LORE_PRIOR.items():
            if w in S:
                for r in rs: S[w][r] += 1.0
    return S
LORE_PRIOR = {"KU-MI-NA-QE": ["GOODS"], "SA-MI-DA-E": ["GOODS"], "MU-RU": ["GOODS"],
              "MI-NU-TE": ["GOODS", "TRANSACTION"], "KA-DI": ["GOODS", "TRANSACTION"], "A-KA-RU": ["GOODS", "TRANSACTION"], "QE-RA₂-U": ["GOODS", "TRANSACTION"]}
def deficit_bonus(D, role):
    b = 0.0
    for t in D:
        tot = False
        for p in t["phrases"]:
            for w in p["heads"] + ([p["entry"]] if p["entry"] else []):
                if role.get(w) == "DEFICIT" and tot: b += 1
                if role.get(w) == "TOTAL": tot = True
    return b
TAB = {}
for t in D:
    for p in t["phrases"]:
        for w in p["words"]: TAB.setdefault(w, set()).add(t["id"])
TD = {t["id"]: t for t in D}
def tab_pen(t, role): return -2.0 * len(violations(t, role))
# Z57 (pre-registered 15:2xZ): SCRIBE=1 adds a soft crossing: words whose every tablet belongs to one named scribe form
# that scribe's group; two group members with different non-UNKNOWN roles cost 0.5 (scribes keep their vocabulary, Z56).
SCRIBE = bool(_os.environ.get("SCRIBE"))
_SC = {d.id: (d.meta.scribe or "").strip() for d in __import__("aegean").load("lineara")}
def scribe_groups(TAB, words):
    G = collections.defaultdict(list)
    for w in words:
        sc = {_SC.get(i, "") for i in TAB.get(w, ())}
        if len(sc) == 1 and next(iter(sc)) and "?" not in next(iter(sc)): G[next(iter(sc))].append(w)
    M = {}
    for g, ws in G.items():
        for w in ws: M[w] = [u for u in ws if u != w]
    return M
def scribe_pen(w, role, MATES):
    if not SCRIBE or role.get(w, "UNKNOWN") == "UNKNOWN": return 0.0
    return -0.5 * sum(1 for u in MATES.get(w, ()) if role.get(u, "UNKNOWN") not in ("UNKNOWN", role[w]))
def search(D, U, fixed, rng, starts=20, iters=4000):
    S = unary(U); words = sorted(w for w in U if w not in fixed); best = (-1e18, None)
    TABS = {w: [TD[i] for i in TAB.get(w, ())] for w in U}; MATES = scribe_groups(TAB, list(U))
    for st in range(starts):
        role = dict(fixed); role.update({w: rng.choice(ROLES) for w in words})
        T = 2.0
        for it in range(iters):
            w = rng.choice(words); old = role[w]; new = rng.choice(ROLES)
            if new == old: continue
            ts = TABS[w]
            d0 = S[w][old] + sum(tab_pen(t, role) for t in ts) + 2 * scribe_pen(w, role, MATES); role[w] = new; d1 = S[w][new] + sum(tab_pen(t, role) for t in ts) + 2 * scribe_pen(w, role, MATES)
            if d1 < d0 and rng.random() > math.exp((d1 - d0) / max(T, 1e-3)): role[w] = old
            T *= 0.999
        for _ in range(3):   # coordinate ascent
            for w in words:
                ts = TABS[w]; sc = {}
                for r in ROLES:
                    role[w] = r; sc[r] = S[w][r] + sum(tab_pen(t, role) for t in ts) + 2 * scribe_pen(w, role, MATES)
                role[w] = max(sc, key=sc.get)
        tot = sum(S[w][role[w]] for w in U) + sum(tab_pen(t, role) for t in D) + deficit_bonus(D, role) + sum(scribe_pen(w, role, MATES) for w in U)
        if tot > best[0]: best = (tot, dict(role))
    return best
LEX = {e["word"]: e for e in json.load(open(ROOT + "/data/lexicon.json"))}
CR = set(json.load(open(ROOT + "/data/w15_crib_defaults.json"))["contexts"])
PLACES = {"PA-I-TO", "SU-KI-RI-TA", "TU-RU-SA", "A-DI-KI-TE", "A-DI-KI-TE-TE", "I-DA", "SE-TO-I-JA", "PA-SE-JA", "KU-PA-RI", "RI-RU-MA"}
TRUTH = {"KU-RO": "TOTAL", "PO-TO-KU-RO": "TOTAL", "KI-RO": "DEFICIT"}
TRUTH.update({w: "PERSON" for w in CR}); TRUTH.update({w: "PLACE" for w in PLACES})
TRUTH = {w: r for w, r in TRUTH.items() if w in rec}
def score(role): return {w: (TRUTH[w], role.get(w)) for w in TRUTH}, sum(role.get(w) == r for w, r in TRUTH.items())
rng = random.Random(int(_os.environ.get("SEED", 27)))
if _os.environ.get("NULL"):
    # shuffle word tokens among all word positions, keep layouts
    allw = [w for t in D for p in t["phrases"] for w in p["words"]]; (random.Random(int(_os.environ["SHUF"])) if _os.environ.get("SHUF") else rng).shuffle(allw); k = 0  # Z63: SHUF fixes the shuffle apart from the search seed
    D = copy.deepcopy(D)
    for t in D:
        for p in t["phrases"]:
            n = len(p["words"]); p["words"] = allw[k:k + n]; k += n
            p["entry"] = p["words"][-1] if p["numbered"] else None; p["heads"] = p["words"][:-1] if p["numbered"] else p["words"]
    TD = {t["id"]: t for t in D}; TAB = {}
    for t in D:
        for p in t["phrases"]:
            for w in p["words"]: TAB.setdefault(w, set()).add(t["id"])
U = uses_of(D); best = search(D, U, {}, rng, starts=int(_os.environ.get("STARTS", 20)), iters=int(_os.environ.get("ITERS", 4000)))
detail, k = score(best[1])
out = dict(null=bool(_os.environ.get("NULL")), score=best[0], recovered=k, of=len(TRUTH), detail=detail,
           by_truth={r: [sum(1 for w in TRUTH if TRUTH[w] == r and best[1].get(w) == r), sum(1 for w in TRUTH if TRUTH[w] == r)] for r in set(TRUTH.values())},
           role_counts=dict(collections.Counter(best[1].values())), roles=best[1])
tag = ("_null" + _os.environ.get("SEED", "")) if out["null"] else ""
V3TAG = ("_v3" if _os.environ.get("RULES") == "v3" else "") + ("_scribe" if SCRIBE else "") + ("_audit" if _os.environ.get("AUDIT") else "") + ("_lore" if _os.environ.get("LORE") else "") + ("_endp" if _os.environ.get("ENDP") else "") + (("_drop" + (("f" + _os.environ["DROPFRAC"] + "_") if _os.environ.get("DROPFRAC") else "") + _os.environ["DROPRAND"]) if _os.environ.get("DROPRAND") else "")
json.dump(out, open(ROOT + f"/data/{'_scratch/' if out['null'] else ''}z27_joint{V3TAG}{tag}.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in out.items() if k not in ("roles", "detail")})

# ---- Z29 (pre-registered 14:12Z, after Z27 failed): crossword with given letters. Leave-one-out over the strict knowns:
# all other knowns fixed to their roles, the one hidden; recovered if the best joint reading gives it its role. Null:
# the same with word tokens shuffled among positions (layouts kept). MODE=loo.
if _os.environ.get("MODE") == "loo":
    hits = {}
    for w in sorted(TRUTH):
        fixed = {x: r for x, r in TRUTH.items() if x != w}
        b = search(D, U, fixed, rng, starts=int(_os.environ.get("STARTS", 5)), iters=int(_os.environ.get("ITERS", 2000)))
        hits[w] = (TRUTH[w], b[1].get(w))
    k = sum(a == b for a, b in hits.values())
    o = dict(null=bool(_os.environ.get("NULL")), recovered=k, of=len(hits), detail=hits)
    json.dump(o, open(ROOT + f"/data/{'_scratch/' if o['null'] else ''}z29_loo{V3TAG}{tag}.json", "w"), indent=1, ensure_ascii=False); print("LOO", k, len(hits), hits if not o["null"] else "")

# ---- Z30 (pre-registered 14:18Z, after Z29 passed narrowly): the fill. All strict knowns given; best joint reading
# (20 starts); per target, the LOCAL margin = score of its role minus the best other role with everything else held;
# margin >= 2 (one broken rule) counts as forced. Renders every tablet with 2+ recurring words. MODE=fill.
if _os.environ.get("MODE") == "fill":
    from sentences import render
    b = search(D, U, dict(TRUTH), rng, starts=int(_os.environ.get("FILLSTARTS", 20)), iters=int(_os.environ.get("FILLITERS", 4000))); role = b[1]; S = unary(U)  # Z63: env for seed runs
    TG = json.load(open(ROOT + "/data/recurring_unknown_targets.json")); mg = {}
    for w in TG:
        if w not in U: continue
        ts = [TD[i] for i in TAB.get(w, ())]; sc = {}
        cur = role[w]
        for r in ROLES:
            role[w] = r; sc[r] = S[w][r] + sum(tab_pen(t, role) for t in ts)
        role[w] = cur; srt = sorted(sc, key=sc.get, reverse=True)
        mg[w] = dict(role=cur, margin=round(sc[cur] - max(v for r, v in sc.items() if r != cur), 2), runner_up=srt[1] if srt[0] == cur else srt[0])
    forced = {w: m for w, m in mg.items() if m["margin"] >= 2}
    D2 = [t for t in D if len({w for p in t["phrases"] for w in p["words"]} & rec) >= 2]
    R = {t["id"]: render(t, role) for t in D2}
    json.dump(dict(score=b[0], targets=mg, forced=forced, readings=R), open(ROOT + (f"/data/_scratch/z63_fill{V3TAG}{('_null' + _os.environ.get('SHUF', '')) if _os.environ.get('NULL') else ''}{_os.environ.get('ALTTAG', '')}_s{_os.environ.get('SEED', '')}.json" if _os.environ.get("Z63") else f"/data/z30_fill{V3TAG}.json"), "w"), indent=1, ensure_ascii=False)
    print("forced", len(forced), collections.Counter(m["role"] for m in forced.values()), {w: (m["role"], m["margin"]) for w, m in sorted(forced.items(), key=lambda x: -x[1]["margin"])})
    print("all target roles", collections.Counter(m["role"] for m in mg.values()))
