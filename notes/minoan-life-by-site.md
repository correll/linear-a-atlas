# Sites beyond the inscriptions: what the documents record and what the ground has given (9 Dec 2026)

data/site_context.json (analysis/site_context_data.py) gives, for the 16 findspots with most documents, the setting,
periods, buildings, uninscribed finds, production and storage evidence, cult, destruction and writing, summarised
from the sources listed there. The site panel on the map now shows it. analysis/site_life.py → data/site_life.json
sets the goods named in each site's documents (commodity signs; documents with sides merged) beside it.

| Site | Documents naming goods | Goods most often named | What archaeology shows |
|---|---|---|---|
| Haghia Triada | 101 | grain 40, oil 32, figs 29, people 28, wine 21, cyperus 16, *304 16 | three large storage magazines; 16 copper oxhide ingots; kiln; loom weights |
| Khania | 75 | cyperus 33, figs 23, people 23, grain 9, oil 8, wine 7 | port town; later exports of oil, perfume and wine |
| Phaistos | 11 | wine 5, figs 2 | grape pips in storage vessels; magazines; Old Palace grain pits |
| Knossos | 10 | wine 5, figs 3 | west magazines of pithoi (oil, grain, wine) |
| Zakros | 10 | grain 6, wine 5, olives 3 | seven wine presses; a pithos inscribed with 32 units of wine; copper ingots; loom weights |
| Thera (Akrotiri) | 4 | oil 2, livestock 1, wool 1 (the new tablets THE 7-12) | storage jars; saffron-gathering fresco; loom weights |

What the comparison suggests (observations to test, not results):
- **Wine where the presses are.** Zakros, with seven wine presses, names wine in half of its documents with goods,
  and stored it in quantity (ZA Zb 3: 32 units, about 920 litres with the Linear B unit). Phaistos, where grape pips
  were found in storage jars, names wine most often.
- **Khania and cyperus.** Cyperus, an aromatic sedge that Linear B lists among the ingredients of perfumed oil, is
  the good Khania's documents name most (33 of 75). Khania later exported perfumed oil. The Khania archive may record
  an aromatics and perfume economy; Haghia Triada records it far less (16 of 101).
- **Metal is missing from the clay.** Haghia Triada held 16 copper ingots and Zakros and Arkalochori more, yet metal
  (the talent sign *118, ingot signs) hardly appears in the documents (1 at Knossos). Metal was handled outside these
  records, or under signs we do not recognise.
- **Wool at Akrotiri.** One of the newly added Akrotiri tablets (THE 8, LM IA) carries the wool monogram MA+RU; the
  town's loom weights and textile imagery fit.
- **Cult places write differently.** Peak and mountain sanctuaries (Iouktas, Petsophas, Syme, Kophinas) give stone
  libation tables with the offering formula and no accounts; the one accounting text from a cult building is the
  Knossos ivory handle (Anetaki).

Next: add context for the smaller findspots; test whether each site's goods mix differs from the others beyond
chance (site_economy.json already gives p = 0.0001 for the mix overall), and look for site-specific signs (the local
sign subsets of sign_sites.json) among each site's goods.
