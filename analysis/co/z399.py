"""Z399 (data/z399_key.json): attempts to break the two near misses of Z397, words before spice signs and before wine signs.
FIELD_=spices|wine. Writes data/z399_<field>.json."""
import os, sys, json, re, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/co"); import z397 as z; m = z.m
F = os.environ["FIELD_"]; r = random.Random(399); rng = np.random.default_rng(399); T, A = z.tied("LA"); W = T[F]; E = m.load()["All Semitic"]; rx = lambda s: re.compile(s, re.I); res = dict(words=W)
nn = collections.Counter(len(w.split("-")) for w in W); C = [w for w in A if w not in W and len(w.split("-")) in nn]; C = r.sample(C, min(450, len(C))); ok = lambda U, X, sd: m.setp(U, [w for w in X if sum(len(c.split("-")) == len(w.split("-")) for c in C) >= nn[len(w.split("-"))]], C, np.random.default_rng(sd))
OTHER = {"stones and minerals": r"\bstones?\b|mineral|gem\b|clay\b", "animals": r"animal|bird|fish|donkey|horse|insect|snake", "professions": r"official|profession|craftsman|worker|maker|priest|soldier|servant|attendant|overseer", "tools and weapons": r"\btools?\b|weapon|axe|knife|implement|sword|dagger|spear|hoe|plow", "body": r"part of the (human |animal )?body|hand|foot|head|skin|bone|belly|breast|eye",
 "buildings": r"house|building|temple|room|gate|wall|door|roof", "land and water": r"field|canal|river|land\b|ditch|garden|meadow|well\b", "law and trade": r"payment|tax|loan|price|debt|legal|contract|merchant|gift", "disease and magic": r"disease|illness|demon|ritual|prayer|omen|incantation", "words and time": r"word|speech|day|month|year|time\b|message", "vessels": m.VES.pattern}
fl = m.flags(E, rx(z.FIELD[F])); seeds = [m.uscore(W + C, E, fl, np.random.default_rng(s)) for s in range(5)]; res["p_over_seeds"] = [ok(U, W, 1)[2] for U in seeds]
t = {}
for k, p in {**{k: v for k, v in z.FIELD.items()}, **OTHER}.items():      # 1 which field of meaning suits the words best, against the other Linear A words?
    g = m.flags(E, rx(p)); t[k] = ok(m.uscore(W + C, E, g, rng), W, 2)[2]
res["1_field_p"] = dict(sorted(t.items(), key=lambda x: x[1])); res["1_holds"] = min(t, key=t.get) == F
G = [s for w in W for s in w.split("-")]; sets = []; pw = set()                # 2 same signs reshuffled
for _ in range(60):
    g = G[:]; r.shuffle(g); i = 0; q = []
    for w in W: n = len(w.split("-")); q.append("-".join(g[i:i + n])); i += n
    sets.append(q); pw |= set(q)
U = m.uscore(W + sorted(pw), E, fl, rng); o = np.mean([U[w][1] for w in W]); a = np.array([np.mean([U[w][1] for w in q]) for q in sets]); res["2_reshuffled"] = dict(u=round(float(o), 3), expected=round(float(a.mean()), 3), p=round(float((1 + (a <= o).sum()) / (len(a) + 1)), 3)); res["2_holds"] = res["2_reshuffled"]["p"] < .05
x = {w: ok(seeds[0], [v for v in W if v != w], 3)[2] for w in W}; res["3_leave_one_out"] = [min(x.values()), max(x.values()), max(x, key=x.get)]; res["3_holds"] = max(x.values()) < .05
plain = {"spices": r"cumin|sesame|coriander|perfume|incense|resin|myrrh|cassia|saffron|cress\b|\bmint\b|fennel|cyperus|cinnamon|balsam|aromatic|spice", "wine": r"\b(wine|must|grapes?|vines?|vineyard|winepress)\b(?!.*(container|vat\b|vinegar))"}[F]
g = m.flags(E, rx(plain)); res["4_named_goods_only"] = dict(entries=int(g.sum()), p=ok(m.uscore(W + C, E, g, rng), W, 4)[2]); res["4_holds"] = res["4_named_goods_only"]["p"] < .05
TB, B = z.tied("LB"); wb = [w for w in TB[F] if len(w.split("-")) in nn]; cb = r.sample([w for w in B if w not in TB[F] and len(w.split("-")) in nn], 450); UB = m.uscore(wb + cb, E, fl, rng); UA = seeds[0]      # 5 Linear B words before the same signs, most of them people: same size and shape
def z_(U, X, C):
    b = {n: np.array([U[c][1] for c in C if len(c.split("-")) == n]) for n in nn}; return float(np.mean([U[w][1] - b[len(w.split("-"))].mean() for w in X if len(b[len(w.split("-"))])]))
oa = z_(UA, W, C); k = min(len(W), len(wb) // 2) if len(wb) < 2 * len(W) else len(W); q = [z_(UB, r.sample(wb, k), cb) for _ in range(1000)]; res["5_linear_b"] = dict(words=len(wb), set_size=k, linear_a_gain=round(oa, 3), linear_b_gain=round(float(np.mean(q)), 3), share_as_good=float(np.mean([v <= oa for v in q]))); res["5_holds"] = res["5_linear_b"]["share_as_good"] <= .05
res["verdict"] = "CANDIDATE" if all(res[f"{i}_holds"] for i in range(1, 6)) else "NOT SUPPORTED"
json.dump(res, open(f"{ROOT}/data/z399_{F}.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
