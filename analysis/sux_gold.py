"""Z156 answer key for the ED IIIb Sumerian corpus: written form -> kind, from the ORACC lemmatisation (part of speech,
citation form, guide word) and the curated lists below, fixed in data/z156_key.json before any fit. A form is keyed
when at least 80% of its lemmatised occurrences map to one kind (unkeyed lemmas count against). Never used by the model
except as word lore (density f) and for scoring."""
import collections
PROPER = {"PN": "person", "RN": "person", "SN": "place", "GN": "place", "FN": "place", "WN": "place", "TN": "place", "AN": "place", "DN": "religious", "MN": "religious"}
PERSON_N = {("nubanda", "overseer"), ("dam", "spouse"), ("ensik", "ruler"), ("dumu", "child"), ("sipad", "shepherd"), ("dumumunus", "daughter"),
            ("ugula", "overseer"), ("saŋŋa", "official"), ("lugal", "king"), ("dumunita", "son"), ("dubsar", "scribe"), ("šukud", "fisherman"),
            ("gabar", "herder"), ("lungak", "brewer"), ("engar", "farmer"), ("nukirik", "gardener"), ("muhaldim", "cook"), ("šagia", "cup-bearer"),
            ("nagar", "carpenter"), ("saŋapinak", "plowman"), ("agrig", "steward"), ("nusiki", "orphan"), ("il", "worker"), ("ašgab", "leatherworker"),
            ("idu", "doorkeeper"), ("damgar", "merchant"), ("kurušda", "fattener"), ("sukkal", "secretary"), ("gala", "singer"), ("šuʾi", "barber"),
            ("šeš", "brother"), ("simug", "smith"), ("gabkas", "driver"), ("azlag", "fuller"), ("malah", "sailor"), ("maškim", "administrator"),
            ("amagan", "mother"), ("kakaku", "profession"), ("iginudu", "blind"), ("mušendu", "bird-catcher"), ("kuš", "official")}
TX_N = {("šuniŋin", "total"): "total", ("guʾanše", "total"): "total", ("šeba", "ration"): "issued", ("šukur", "ration"): "issued", ("niŋsam", "price"): None}
TX_V = {("šum", "give"): "issued", ("ba", "allot"): "issued", ("de", "carry"): None, ("ŋar", "place"): None, ("bala", "turn"): None,
        ("dab", "seize"): "received", ("tuku", "acquire"): "received", ("šid", "count"): None, ("lal", "small"): "owed", ("kur", "enter"): "received",
        ("e", "leave"): None, ("gi", "turn"): None, ("sa", "pay for"): None}
QUAL_V = {("giggig", "black"), ("sissig", "green"), ("babbar", "white"), ("sag", "good"), ("tur", "small"), ("gal", "big"), ("mah", "great"),
          ("sig", "weak"), ("gibil", "new"), ("niga", "fattened"), ("gid", "long"), ("til", "live"), ("se", "live")}
GOODS_N = {("bappir", "~beer"), ("munu", "malt"), ("šum", "garlic"), ("hašhur", "apple"), ("tu", "soup"), ("kuš", "skin"), ("sa", "bundle"),
           ("ŋeštin", "vine"), ("amar", "young"), ("kunga", "equid"), ("šagdug", "~animals"), ("bardul", "garment"), ("apin", "plow"),
           ("ŋušur", "beam"), ("eš", "rope"), ("niŋduʾa", "string"), ("HA@g", "~cow")}
PLACE_N = {("e", "house"), ("egal", "palace"), ("emi", "household"), ("ŋanun", "storehouse"), ("iri", "city")}
RELIG_N = {("sadug", "offerings"): "cult_term", ("ezem", "festival"): "festival"}
def lemma_kind(pos, cf, gw):
    """(kind, concept or None) for one lemma, or (None, None) if unkeyed."""
    pos = pos or ""
    if pos in PROPER:
        k = PROPER[pos]; return k, {"place": "settlement", "religious": "deity" if pos == "DN" else "festival"}.get(k)
    if pos == "AJ": return "goods", None
    if pos.startswith("V"):
        if (cf, gw) in TX_V: return "transaction", TX_V[(cf, gw)]
        if (cf, gw) in QUAL_V: return "goods", None
        return None, None
    if pos == "N":
        if (cf, gw) in PERSON_N: return "person", None
        if (cf, gw) in TX_N: return "transaction", TX_N[(cf, gw)]
        if (cf, gw) in GOODS_N: return "goods", None
        if (cf, gw) in PLACE_N: return "place", "settlement"
        if (cf, gw) in RELIG_N: return "religious", RELIG_N[(cf, gw)]
    return None, None
def build_key(lem, forms):
    """lem: form -> Counter((pos, cf, gw)); forms: the forms to key. Returns (kind key, concept key)."""
    GK, GC = {}, {}
    for w in forms:
        kc = collections.Counter(); cc = collections.Counter(); n = sum(lem[w].values())
        for (p, cf, gw), m in lem[w].items():
            k, c = lemma_kind(p, cf, gw)
            if k: kc[k] += m; cc[(k, c)] += m
        if kc:
            k, m = kc.most_common(1)[0]
            if m >= 0.8 * n:
                GK[w] = k
                (kk, c), mc = max(((kc_, m_) for kc_, m_ in cc.items() if kc_[0] == k), key=lambda t: t[1])
                if c and mc >= 0.8 * n: GC[w] = c
    return GK, GC
