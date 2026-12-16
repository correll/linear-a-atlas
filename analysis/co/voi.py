"""Plan P5: what is one more unit of each kind of evidence worth? Measured on Linear B cut to Linear A's size, with the
blind version of the evidence store (co/gate_blind_lb.py: list neighbours, unit lists, frequency; flat prior). A draw
takes as many account lists as Linear A has, and 55 key words in them (or a third of those present, if fewer) as anchors. Newly anchored words are left out of the count on both sides. Then, paired on the same draw:
  +10 anchors, random      ten more key words identified (a bilingual, name matches in a new text)
  +10 anchors, best placed the ten unidentified words that share lists with the most others
  +50 tablets              fifty more account lists from the same archives
  +1 unit list             one more list of 5+ entries counted 1 each
Counted: key words (anchors excluded) whose kind reaches 80%+, and how many of those are right. 200 draws.
The value of an undeciphered sign cannot be simulated this way (kinds do not depend on sign values) and is left out.
Writes data/voi.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, random, re, sys, math
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
KINDS = ["person", "place", "transaction", "religious", "other"]
def k5(k): return "person" if k in ("person", "title") else k if k in ("place", "transaction", "religious") else "other"
def lists(corpus, keep):
    D = []
    for d in aegean.load(corpus):
        if not keep(d.id): continue
        T = [t for t in d.tokens if t.kind.value != "separator"]; E = []
        for i, t in enumerate(T):
            if t.kind.value == "word" and "-" in t.text and not re.search(r"[\[\]?]", t.text):
                j = i + 1
                if j < len(T) and T[j].kind.value == "logogram": j += 1
                if j < len(T) and T[j].kind.value == "numeral":
                    frac = j + 1 < len(T) and T[j + 1].kind.value == "numeral" and not T[j + 1].text.isdigit()
                    E.append((t.text, T[j].text if not frac else "x"))
        if len(E) < 2: continue
        U = set(); run = []
        for w, q in E + [(None, None)]:
            if q == "1": run.append(w)
            else:
                if len(run) >= 3: U |= set(run)
                run = []
        D.append((re.sub(r"[a-e]$", "", d.id.split("+")[0]), [w for w, q in E], U, len(U) >= 5))
    return D
def settled(D, anc, K, LC):
    near = collections.defaultdict(collections.Counter); tabs = collections.defaultdict(set); il = set()
    for tid, E, U, _ in D:
        il |= U; A = [anc[v] for v in E if v in anc and anc[v] != "transaction"]
        for w in E:
            tabs[w].add(tid)
            if w in K and w not in anc:
                for a in A: near[w][a] += 1
    out = {}
    for w in tabs:
        if w not in K or w in anc: continue
        ev = []
        if near.get(w):
            top, v = near[w].most_common(1)[0]; tot = sum(near[w].values())
            h = LC.get(("1 vote" if v == 1 else "2 votes" if v == 2 else "3+ votes") + (", unanimous" if v == tot else ", mixed"), {}).get("accuracy")
            if h: ev.append((top, h))
        if w in il: ev.append(("person", .72))
        if len(tabs[w]) >= 6: ev.append(("person", .14))
        if not ev: continue
        ll = {k: 0.0 for k in KINDS}
        for kk, h in ev:
            h = min(max(h, .01), .99)
            for k in KINDS: ll[k] += math.log2(h if k == kk else (1 - h) / 4)
        m = max(ll.values()); p = {k: 2 ** (v - m) for k, v in ll.items()}; best = max(p, key=p.get)
        if p[best] / sum(p.values()) >= .8: out[w] = best == K[w]
    return out
if __name__ == "__main__":
    K = {w: k5(k) for w, k in {**SERIES_GOLD, **GOLD}.items()}; LC = json.load(open(ROOT + "/data/list_calibration_certain.json"))["Linear B, 42 known neighbours (30 draws)"]
    LB = lists("damos", lambda i: i[:2] in ("KN", "PY")); LA = lists("lineara", lambda i: True); N0 = len(LA)
    res = collections.defaultdict(list); base = []
    for s in range(200):
        rng = random.Random(s); idx = list(range(len(LB))); rng.shuffle(idx); S = [LB[i] for i in idx[:N0]]; rest = [LB[i] for i in idx[N0:]]
        present = sorted({w for _, E, _, _ in S for w in E if w in K}); na = min(55, len(present) // 3); anc = {w: K[w] for w in rng.sample(present, na)}
        b = settled(S, anc, K, LC); base.append((len(b), sum(b.values()), len(present), na))
        def gain(x, new=()): return (len([w for w in x if w not in new]) - len([w for w in b if w not in new]), sum(v for w, v in x.items() if w not in new) - sum(v for w, v in b.items() if w not in new))
        free = [w for w in present if w not in anc]; new = rng.sample(free, min(10, len(free)))
        a2 = dict(anc); a2.update({w: K[w] for w in new}); res["+10 anchors, random"].append(gain(settled(S, a2, K, LC), new))
        deg = collections.Counter()
        for _, E, _, _ in S:
            for w in set(E):
                if w in K and w not in anc: deg[w] += len(set(E)) - 1
        new = [w for w, _ in deg.most_common(10)]; a3 = dict(anc); a3.update({w: K[w] for w in new}); res["+10 anchors, best placed"].append(gain(settled(S, a3, K, LC), new))
        res["+50 tablets"].append(gain(settled(S + rest[:50], anc, K, LC)))
        ul = [d for d in rest if d[3]]
        if ul: res["+1 unit list"].append(gain(settled(S + [ul[0]], anc, K, LC)))
    B = np.array(base, float); out = dict(linear_a_lists=N0, linear_b_lists=len(LB), draws=200,
        baseline=dict(key_words_present=round(B[:, 2].mean(), 1), anchors=round(B[:, 3].mean(), 1), settled=round(B[:, 0].mean(), 1), right=round(B[:, 1].mean(), 1), accuracy=round(B[:, 1].sum() / B[:, 0].sum(), 3)), gains={})
    for k, v in res.items():
        V = np.array(v, float); q = lambda c: [round(float(np.percentile(V[:, c], p)), 1) for p in (2.5, 97.5)]
        out["gains"][k] = dict(more_settled=round(V[:, 0].mean(), 2), interval=q(0), more_right=round(V[:, 1].mean(), 2), interval_right=q(1), accuracy_of_gain=round(V[:, 1].sum() / V[:, 0].sum(), 3) if V[:, 0].sum() else None)
    print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/voi.json", "w"), indent=1)
# The rates read here are those measured with certain known words (data/*_certain.json), because this test draws certain known words (Z352).
