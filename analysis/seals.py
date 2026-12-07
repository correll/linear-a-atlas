"""Seal identities shared between sealed documents, from published concordances.

Each seal: one physical seal or ring whose impressions are identified on documents
at one or more sites. `docs` lists corpus IDs (pyaegean) of inscribed documents it
impressed, where the source names them. Counts are nodules per site as published.
"""
MONTECCHI = ("Montecchi, B., 'Seals and sealings: the so-called replica rings', 12th Intl. Cretological "
             "Congress", "https://flore.unifi.it/retrieve/e398c382-48d3-179a-e053-3705fe0a4cff/Montecchi_12ICCS.pdf")
HALLAGER95 = ("Hallager, E. 1995, 'Four inscribed hanging nodules in the Heraklion Museum', Proc. Danish Inst. Athens",
              "https://tidsskrift.dk/pdia/article/download/15453/14975/")

SEALS = [
    dict(seal="S1", motif="Gold ring: battle or hunt scene", cms="CMS II.6 15 = CMS II.8 279", kind="ring",
         sites={"Haghia Triada": 5, "Knossos": 2}, nodules="HT flat-based; KN single-hole hanging",
         docs=[], note="Hallager 1995 also ties Levi type HT 114 (combat scene) to KN Wa 51; whether that is this ring is not stated.",
         source=MONTECCHI),
    dict(seal="S1b", motif="Oval ring: combat scene (Levi HT 114, Gill Ec)", cms="Levi 1926 type 114", kind="ring",
         sites={"Haghia Triada": 5, "Knossos": 2}, nodules="HT parcel nodules HM 526/1-3, 595, 596; KN Wa 51 and fragment HM 1275",
         docs=["KNWa51"], note="KN Wa 51's incised mark may be AB 73 (MI); its reading as Linear A is uncertain.",
         source=HALLAGER95),
    dict(seal="S2", motif="Gold ring: chariot with two horses", cms="CMS II.6 19 = II.6 260 = V Suppl. 3,2 391", kind="ring",
         sites={"Haghia Triada": 2, "Sklavokambos": 4, "Thera": 3}, nodules="flat-based",
         docs=[], note="Thera = Akrotiri. The same ring stamped nodules at different sites and at somewhat different dates.",
         source=MONTECCHI),
    dict(seal="S3", motif="Gold ring: bull-leaper over bull", cms="CMS II.6 44 = 162 = 255", kind="ring",
         sites={"Haghia Triada": 1, "Sklavokambos": 1, "Gournia": 1}, nodules="flat-based",
         docs=[], note="", source=MONTECCHI),
    dict(seal="S4", motif="Gold ring: bull-leaping (second ring)", cms="CMS II.6 43 = 259 = 161 = II.7 39", kind="ring",
         sites={"Haghia Triada": 3, "Sklavokambos": 2, "Gournia": 1, "Zakros": 1}, nodules="flat-based; noduli at Gournia and Zakros",
         docs=[], note="", source=MONTECCHI),
    dict(seal="S5", motif="Gold ring: two lions", cms="CMS II.7 71 = II.8 298", kind="ring",
         sites={"Haghia Triada": 1, "Zakros": 2, "Knossos": 3}, nodules="HT flat-based (attribution disputed); ZA two-hole hanging; KN mixed",
         docs=[], note="CMS lists the Haghia Triada piece under Zakros; Levi published it as Haghia Triada.",
         source=MONTECCHI),
    dict(seal="S6", motif="Stone seal: bovine", cms="CMS II.6 68 = II.7 45", kind="stone seal",
         sites={"Haghia Triada": 3, "Zakros": 1}, nodules="single-hole hanging",
         docs=["ZAWa36", "HTWa1117", "HTWa1118"],
         note="All named nodules carry the sign RO (AB 02). Same seal and same countermark at two sites. The Zakros findspot is disputed; it may be from Haghia Triada.",
         source=MONTECCHI),
    dict(seal="S7", motif="Stone seal: dog's head", cms="CMS II.5 300 (Levi 1957 type 189)", kind="stone seal",
         sites={"Phaistos": 3}, nodules="hanging nodule PH Wa 52 and two box sealings",
         docs=["PHWa52"], note="Within one site only.", source=HALLAGER95),
    dict(seal="S8", motif="Seal: woman in flounced skirt with goat", cms="Hogarth Zakro type Z 4", kind="seal",
         sites={"Zakros": 4}, nodules="ZA Wa 38 and three similar nodules HM 32/2-4",
         docs=["ZAWa38"], note="Within one site only.", source=HALLAGER95),
]

# extra findspots needed by the seal network (not Linear A findspots)
EXTRA_SITES = {"Sklavokambos": (35.2560, 24.9520, "approx", "Crete")}
