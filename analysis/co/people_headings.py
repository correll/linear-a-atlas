"""Plan P13 T3: heading words of people lists. Heading = the first word of a document when it is not itself an entry
(not followed by a number within three tokens). Candidate collective noun = a word heading at least MINH people lists
(signature genre 'people') and never found on a goods document (signature genres metal, cloth, vessels, livestock,
aromatics, oil/figs/rations, grain). Linear B gate (signature genres from co/story_genres_lb.py, word classes from the
gold list): are candidates enriched for titles and occupations (e-re-ta 'rowers', ko-wa 'girls', do-e-ro 'servants')
over all gold-labelled words on people lists? 10,000 label permutations. Linear A: the candidates are listed (no gold).
Also reported: all Linear B headings of MINH+ people lists, whether or not on goods documents (collective nouns can
head ration tablets, since goods are issued TO groups). Writes data/people_headings.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, collections, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
from lb_gold import GOLD
import aegean
with contextlib.redirect_stdout(io.StringIO()): import story_genres_lb as SLB
from corpus_corrections import load_lineara
with contextlib.redirect_stdout(io.StringIO()): import story_genres_la as SLA
N = int(_os.environ.get("NPERM", 10000)); MINH = int(_os.environ.get("MINH", 2)); rng = random.Random(3)
GOODS = {"metal", "cloth", "vessels", "livestock", "aromatics", "oil, figs, rations", "grain and land"}
def heading(d):
    T = [t for t in d.tokens if t.kind.value != "separator"]
    for i, t in enumerate(T):
        if t.kind.value == "word":
            for u in T[i + 1:i + 4]:
                if u.kind.value == "numeral": return None
                if u.kind.value != "logogram": break
            return t.text
    return None
def run(docs, guess, minh=MINH):
    head = collections.Counter(); goods = set(); onppl = set()
    for d in docs:
        g = guess(d); W = {t.text for t in d.tokens if t.kind.value == "word"}
        if g in GOODS: goods |= W
        if g == "people":
            onppl |= W; h = heading(d)
            if h: head[h] += 1
    cand = sorted(w for w, n in head.items() if n >= minh and w not in goods)
    return cand, onppl, head
LBD = [d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")]
cand, onppl, head = run(LBD, SLB.guess)
lab = [w for w in onppl if w in GOLD]; isc = [w in cand for w in lab]; ist = [GOLD[w] in ("title", "function") for w in lab]
obs = sum(a and b for a, b in zip(isc, ist)); ge = 0
for _ in range(N):
    rng.shuffle(isc); ge += sum(a and b for a, b in zip(isc, ist)) >= obs
nc = sum(w in cand for w in lab)
out = dict(min_headings=MINH, linear_b=dict(candidates=len(cand), gold_labelled_candidates=nc, titles_among_them=obs,
           title_rate_candidates=round(obs / max(nc, 1), 3), title_rate_all_people_words=round(sum(ist) / len(ist), 3), p=round((ge + 1) / (N + 1), 4),
           candidates_with_class={w: GOLD.get(w, "?") for w in cand},
           recurring_headings_any={w: dict(lists=n, gold=GOLD.get(w, "?")) for w, n in head.most_common() if n >= MINH}))
LAD = list(load_lineara()); lac, _, lah = run([d for d in LAD if d.id in SLA.docs], SLA.guess, 1)
out["linear_a"] = dict(people_lists_with_heading=sum(lah.values()), headings_never_on_goods={w: lah[w] for w in lac}, headings_also_on_goods=sorted(w for w in lah if w not in lac))
print(json.dumps(out, indent=1, ensure_ascii=False)); json.dump(out, open(ROOT + "/data/people_headings.json", "w"), indent=1, ensure_ascii=False)
