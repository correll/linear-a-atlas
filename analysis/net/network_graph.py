"""Plan P7 N1: one heterogeneous graph of the Linear A record, built from existing data so that every channel can be
read from one file. Nodes: document (object id), word (word types), site, findspot (site + findspot), seal (CMS
number; Haghia Triada from data/objects.json, Khania from data/khania_seals.json, i.e. SigLA), hand (published
scribe), commodity (logogram, ligature base). Each word node carries its kind and probability from the evidence
store (data/evidence.json, label_p 0.8+ only). Edges (typed): contains (document-word, with count), found_at
(document-site), in_room (document-findspot), sealed_by (document-seal), written_by (document-hand),
records (document-commodity). Derived edges are left to the analyses (co-occurrence etc. are projections of this
graph). Writes data/network_graph.json (nodes, edges, counts by type)."""
import os, json, re, collections
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
O = json.load(open(ROOT + "/data/objects.json")); L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
KS = json.load(open(ROOT + "/data/khania_seals.json"))["objects"]
nodes = {}; edges = collections.Counter()
def node(t, k, **a):
    i = f"{t}:{k}"
    if i not in nodes: nodes[i] = dict(id=i, type=t, label=k, **a)
    return i
for o in O:
    d = node("document", o["id"], object=o.get("object"), group=o.get("group"), period=o.get("period"))
    if o.get("site"): edges[(d, node("site", o["site"]), "found_at")] += 1
    if o.get("site") and o.get("findspot"): edges[(d, node("findspot", o["site"] + " / " + o["findspot"]), "in_room")] += 1
    seal = o.get("seal") or (KS.get(o["id"]) or {}).get("seal")
    if seal: edges[(d, node("seal", seal), "sealed_by")] += 1
    if o.get("scribe"): edges[(d, node("hand", re.sub(r"^H Wc", "KH Wc", o["scribe"])), "written_by")] += 1
    for w in (o.get("words") or "").split():
        if "-" in w and not re.search(r"[\[\]?]", w):
            e = L.get(w, {}); kw = dict(kind=e.get("label"), p=e.get("label_p")) if e.get("label_p", 0) >= .8 else {}
            edges[(d, node("word", w, **kw), "contains")] += 1
    for g in (o.get("logograms") or "").split():
        b = g.split("+")[0]
        if b and b != "[?]": edges[(d, node("commodity", b), "records")] += 1
E = [dict(source=s, target=t, type=r, n=n) for (s, t, r), n in edges.items()]
out = dict(source="built by analysis/net/network_graph.py from data/objects.json, data/evidence.json, data/khania_seals.json",
           node_types=dict(collections.Counter(n["type"] for n in nodes.values())), edge_types=dict(collections.Counter(e["type"] for e in E)),
           nodes=list(nodes.values()), edges=E)
json.dump(out, open(ROOT + "/data/network_graph.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(out["node_types"], out["edge_types"])
