"""Worked examples for the preprint on the Phaistos Disc (illustration only: no new test, no new p-value).

Selection rules:
 hidden text   for each condition of disc_power.py shown (Linear A with 15, 12, 9 and 0 right values, Greek with 15; none
               given up) the text whose margin (its score minus the mean of its 200 controls) is the median.
               (A first version followed one text through all conditions; it passes with 9 right values, which 73% of
               the texts do not, so it would have misled.)
 control Disc  the first of the 5,000 relabelled Discs of disc_davis49.py (up to four values given up) whose score
               equals the median of the controls.
All fits repeat the seeds of the published runs. Writes data/disc_examples.json."""
import collections, json, os, random, subprocess, tempfile
from multiprocessing import Pool
import numpy as np, disc_davis49 as D
NT, NN = 150, 200
def hidden(kind, i, R, lbw):                      # the text construction of disc_power.job, draw for draw
    rng = random.Random(f"{kind}{i}"); docs = D.DOCS[:]; rng.shuffle(docs); cut = int(.7 * len(docs))
    la = D.prep([w for d in docs[:cut] for w in d]); src = [w for d in docs[cut:] for w in d if len(w) > 1] if kind == "la" else lbw
    by = collections.defaultdict(list)
    for w in src: by[min(len(w), 5)].append(w)
    words = [list(rng.choice(by[min(L, 5)])) for L in D.LENS]; tx = D.text(words); cand = [j for j, s in enumerate(tx["signs"]) if s in D.VI]
    if len(tx["signs"]) > D.NV or len(cand) < 15: return None
    at = rng.sample(cand, 15); true = {j: D.VI[tx["signs"][j]] for j in at}; anchor = {j: true[j] for j in at[:R]}
    pool = [v for v in range(D.NV) if v not in anchor.values()]
    for j in at[R:]:
        v = rng.choice([x for x in pool if x != true[j]]); pool.remove(v); anchor[j] = v
    return words, tx, la, anchor
def run(a):
    kind, i, R, lbw = a; D.STEPS, D.RESTARTS = 30000, 2; h = hidden(kind, i, R, lbw)
    if h is None: return None
    words, tx, la, anchor = h; m = D.fit(tx, anchor, la[0], 0, 10**6 + i)
    null = [D.stats(tx, D.fit(tx, D.relabelled(tx, anchor, random.Random(f"{i}{r}")), la[0], 0, 1000 * i + r + 1), la)[0] for r in range(NN)]
    obs = D.stats(tx, m, la)[0]; free = [j for j in range(len(tx["signs"])) if j not in anchor]
    return dict(kind=kind, text=i, right=R, words=["-".join(w) for w in words], pairs=len(tx["pa"]), score=obs, null=null, p=D.pval(obs, null), margin=obs - float(np.mean(null)),
                fixed=[tx["signs"][j] for j in anchor], fitted={tx["signs"][j]: D.VALUES[m[j]] for j in range(len(m))},
                true_score=sum(bool(la[0][D.VI[tx['signs'][a]], D.VI[tx['signs'][b]]]) for a, b in zip(tx['pa'], tx['pb']) if tx['signs'][a] in D.VI and tx['signs'][b] in D.VI), free_signs=len(free), free_right=sum(D.VALUES[m[j]] == tx["signs"][j] for j in free))
def truth_full(i):                                 # correct reading of a hidden text scored on ALL documents except those its words were drawn from
    rng = random.Random(f"la{i}"); docs = D.DOCS[:]; rng.shuffle(docs); cut = int(.7 * len(docs)); by = collections.defaultdict(list)
    for k, d in enumerate(docs[cut:]):
        for w in d:
            if len(w) > 1: by[min(len(w), 5)].append((w, k))
    pick = [rng.choice(by[min(L, 5)]) for L in D.LENS]; used = {k for _, k in pick}
    ref = {q for k, d in enumerate(docs[cut:]) if k not in used for w in d for q in zip(w, w[1:])} | {q for d in docs[:cut] for w in d for q in zip(w, w[1:])}
    P = {q for w, _ in pick for q in zip(w, w[1:])}; return len(P & ref) / len(P)
def ctrl(a):
    tx, an, la, K, seed, st = a; D.STEPS, D.RESTARTS = st; return D.stats(tx, D.fit(tx, D.relabelled(tx, an, random.Random(seed)), la[0], K, seed), la)[0]
def tablets(tx, readings):                          # distinct pairs that each inscribed tablet shares with the Disc under a reading: HT 86a and the best tablets
    T = {d.id: {q for w in d.words for q in zip(w.signs, w.signs[1:])} for d in D.aegean.load("lineara") if "Za" not in d.id}; out = {}
    for n, v in readings.items():
        P = {(v[tx["signs"][a]], v[tx["signs"][b]]) for a, b in zip(tx["pa"], tx["pb"])}; c = sorted(((len(P & q), i) for i, q in T.items()), reverse=True); out[n] = dict(HT86a=len(P & T["HT86a"]), best=c[:4])
    return out
def slim(x): return {k: v for k, v in x.items() if k not in ("words", "fixed", "fitted")}
def median(v): v = sorted([x for x in v if x], key=lambda x: (x["margin"], x["text"])); return v[len(v) // 2]
if __name__ == "__main__":
    so = tempfile.mkdtemp() + "/fit.so"; subprocess.check_call(["cc", "-O2", "-shared", "-fPIC", "-o", so, os.path.dirname(os.path.abspath(__file__)) + "/disc_davis49.c"]); D.init(so)
    la = D.prep([w for d in D.DOCS for w in d]); tx = D.text(D.DW); ix = {s: i for i, s in enumerate(tx["signs"])}; an = {ix[s]: D.VI[v] for s, v in D.SHAPE15.items()}; lbw = D.lbwords()
    with Pool(8, D.init, (so,)) as p:
        C = {R: [x for x in p.map(run, [("la", i, R, None) for i in range(NT)], 5) if x] for R in (15, 12, 9, 0)}; A = C[15]; G = p.map(run, [("lb", i, 15, lbw) for i in range(NT)], 5)
        k0 = p.map(ctrl, [(tx, an, la, 0, r + 1, (30000, 2)) for r in range(5000)], 50); k4 = p.map(ctrl, [(tx, an, la, 4, 10_000 + r, (100000, 3)) for r in range(5000)], 50)
    med = int(np.median(k4)); r = k4.index(med); D.STEPS, D.RESTARTS = 100000, 3; at = D.relabelled(tx, an, random.Random(10_000 + r)); m = D.fit(tx, at, la[0], 4, 10_000 + r)
    ok = [x for x in A if x]; gk = [x for x in G if x]
    att = lambda val: [[bool(la[0][D.VI[val[a]], D.VI[val[b]]]) for a, b in zip(w, w[1:])] for w in D.DW]; cv = {s: D.VALUES[m[j]] for j, s in enumerate(tx["signs"])}
    out = dict(disc_words=["-".join(w) for w in D.DW], pairs=len(tx["pa"]), davis=dict(values=D.DAVIS49, score=sum(la[0][D.VI[D.DAVIS49[tx["signs"][a]]], D.VI[D.DAVIS49[tx["signs"][b]]]] for a, b in zip(tx["pa"], tx["pb"])).item(), found=att(D.DAVIS49)),
               control=dict(run=r, values=cv, score=D.stats(tx, m, la)[0], found=att(cv), moved={tx["signs"][j]: D.VALUES[v] for j, v in at.items()}),
               disc_controls_none_given_up=dict(sorted(collections.Counter(k0).items())), hidden=[median(C[15])] + [slim(median(C[R])) for R in (12, 9, 0)], greek=slim(median(G)),
               check=dict(la_pass={R: round(float(np.mean([x["p"] < .05 for x in v])), 3) for R, v in C.items()}, lb_pass=round(float(np.mean([x["p"] < .05 for x in gk])), 3), k0_mean=round(float(np.mean(k0)), 2), k4_ge_davis=sum(x >= 106 for x in k4)),
               truth_shares=[round(truth_full(i), 4) for i in range(NT)],
               hidden_reference_pairs=(lambda h: [[D.VALUES[x], D.VALUES[y]] for x, y in zip(*np.nonzero(h[2][0]))])(hidden("la", median(A)["text"], 15, None)),
               disc_real_mean=(lambda r: r["real_mean"])(json.load(open(D.ROOT + "/data/disc_power_disc.json"))["K0"]), disc_p=json.load(open(D.ROOT + "/data/disc_power_disc.json"))["K0"]["p_of_mean"],
               truth_share_full_corpus=(lambda v: dict(mean=round(float(np.mean(v)), 3), max=round(max(v), 3)))([truth_full(i) for i in range(NT)]),
               tablets=tablets(tx, dict(davis=D.DAVIS49, control=cv)),
               all_la=dict(texts=len(ok), free_signs=sum(x["free_signs"] for x in ok), free_right=sum(x["free_right"] for x in ok), fit_beats_truth=sum(x['score'] > x['true_score'] for x in ok), mean_true=float(np.mean([x['true_score'] for x in ok])), mean_score=float(np.mean([x["score"] for x in ok])), mean_pairs=float(np.mean([x["pairs"] for x in ok]))),
               glyphs={s.label: s.glyph for s in D.aegean.get_script("lineara").sign_inventory},
               example_docs={d.id: [[(t.text, t.kind.value) for t in ln] for ln in d.line_tokens] if not callable(d.line_tokens) else None for d in D.aegean.load("lineara") if d.id == "HT86a"})
    json.dump(out, open(os.environ.get("OUT", D.ROOT + "/data/disc_examples.json"), "w"), ensure_ascii=False, indent=1)
    print(out["truth_share_full_corpus"], out["check"], out["all_la"], out["control"]["score"], out["davis"]["score"]); [print(x["kind"], x["text"], x["right"], x["score"], x["pairs"], round(float(np.mean(x["null"])), 1), x["p"], x["true_score"], x["free_right"], x["free_signs"]) for x in out["hidden"] + [out["greek"]]]
